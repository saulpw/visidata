---
name: vd-explore
description: Launch VisiData with a command server and interactively explore data files. Use when the user wants to open, browse, analyze, or explore a data file with VisiData, or when you need to inspect data interactively.
argument-hint: [file-to-open]
---

# Data Exploration

This skill launches VisiData in a visible terminal window with a command server.
Send commands and read screen state for interactive data exploration with the user.
The user watches VisiData in real time as commands are sent while you drive.

## Sending Commands

Use `vdx` to communicate with the vd server.

Usage:
   vdx [<options>] [<commands...>]

Without arguments, shows current state.

Options:
   - `-q`  be quiet (omit state; no output if no error)
   - `-n`  do not sync (append commands but do not wait for all commands before returning state)
   - `-a ARGS` / `--args ARGS`  extra args to pass to vd on launch (e.g. `"-p file.vdx"`)
   - `-w` / `--wait`  wait for command queue to drain (useful after `-p` replay)

Each command is a command longname optionally followed by `:input`:

   vdx open-file:foo.csv go-col-regex:dob type-date addcol-expr:"age=datetime.now()-dob" type-date sort-desc

These commands act on your vd instance in sequence.  For instance, this particular set of commands returns the oldest N people in foo.csv

`vdx` loads `./visidatarc` when present.  To get this skill's settings (browser User-Agent, `correlation-matrix`) from elsewhere, pass it explicitly:

   vdx -a "--config <repo>/dev/skills/vd-explore/visidatarc" open-file:foo.csv

To replay a .vdx script interactively:

   vdx -a "-p foo.vdx" -w

## Headless verification (no display / cbox / CI)

By default `vdx` opens vd in a visible terminal (`$VD_LAUNCH_CMD`), which isn't
available without a display (cbox, CI). To verify layout/cursor/pane behavior
headlessly, run vd yourself in a fixed-size tmux pane with a command-server
socket, then drive it with `vdx -s`:

   SOCK=/tmp/vd.sock
   tmux new-session -d -s vd -x 80 -y 25 "vd --quitguard=False --server-socket=$SOCK file.csv"
   # poll until the socket exists, then:
   vdx -s $SOCK go-rightmost hide-col go-left-page

The command server renders the *real* draw loop into an 80x25 screen buffer, so
column widths, horizontal scrolling, and split panes are genuinely exercised —
unlike `--batch --play`, which has no screen and skips all layout. This is the
way to reproduce and confirm fixes for layout/navigation bugs (e.g. go-left-page
stuck on a hidden column, split-pane active-pane state).

Read precise internal state with `exec-python` writing to the status line, which
is appended below the screen output:

   vdx -s $SOCK exec-python:'vd.status(f"cvci={sheet.cursorVisibleColIndex} col={sheet.cursorCol.name} pane={vd.activePane}")'

To test an uncommitted working tree, launch with `PYTHONPATH=<repo> <repo>/bin/vd`
and drive with `<repo>/bin/vdx`. Restart the vd process after editing source —
the running server holds the old code.

## Workflow

- OODA.  Help the human Observe and Orient, so they can Decide, and then you can help them Act.

- Call attention to surprising results or things that seem off.

- **Sample large datasets before exploring.** If the sheet has more than a command's maxrows (default 1M), do `random-rows:maxrows` to get a sample for broad exploration; return to the full dataset only for targeted queries on filtered subsets.  Needed especially for describe-all and freq-rows.

- **Type columns immediately after opening.** When cell values show `#` or `%` on the right side, the column needs typing. `#` means int, `%` means float. Navigate to those columns and run `type-int` or `type-float` before doing any analysis. Untyped columns cause wrong sorts, broken aggregators, and misleading results.

- **Understand the data model first.** Before building computed columns or category mappings, explore the structure: what fields exist, how tables relate to each other, what values look like. Wrong assumptions compound into wrong analysis.

- **Checkpoint with save-sheet.** After significant transformations (computed columns, joins, filtered views), save the sheet: `save-sheet:YYYYMMDD-short-meaningful-slug.jsonl`. This prevents rebuilding everything after a crash or wrong turn.

- **Save analysis scripts.** After an exploration session, extract the vdx commands into an annotated `meaningful-slug.vdx` file with dead ends pruned. Comments start with `#` on a new line. This makes analyses reproducible and reviewable.

- **Prefer VisiData commands over `exec-python`.** Use `freq-col` for group-by, `memo-aggregate` for storing computed values as referenceable variables, `unfurl-col` for normalizing lists into rows, and joins for combining sheets. Reserve `exec-python` for helper functions that genuinely can't be expressed as VisiData operations.

- **Never use python/jq scripts to explore data.** Use VisiData commands for everything — opening files, inspecting structure, checking values. If you need to understand JSON shape, open it in VisiData and dive in.

- **Run .vdx scripts yourself to verify.** After editing a .vdx, run `vdx -a "-p foo.vdx" -w` to check the results. Don't tell the user to run it — close the loop yourself.

## Common VisiData Commands

### Navigation

- `next-row` / `prev-row` : Move cursor down/up one row
- `next-page` / `prev-page` : Page down/up
- `go-top` / `go-bottom` : Jump to first/last row
- `go-row-number:N` / `go-col-number:N` : Jump to row/column N (0-based)
- `go-leftmost` / `go-rightmost` : Jump to first/last column

### Sorting and Filtering
- `sort-asc` / `sort-desc` : Sort by current column
- `search-col:REGEX` : Search current column for regex
- `search-cols:REGEX` : Search all visible columns
- `select-expr:EXPR` : Select rows matching Python expression
- `unselect-rows` : Clear selection of all rows
- `dup-selected` : Push new sheet with only selected rows

### Analysis
- `freq-col` : Frequency table for current column (auto-keys the grouped-by column, maxrows=200k)
- `describe-all` : Summary statistics for all columns (maxrows=20k)
- `addcol-expr:EXPR` : Add computed column (Python expression, column names are variables)
- `setcol-expr:EXPR` : Set current column for selected rows to expression result
- `exec-python:STMT` : Execute a Python statement (e.g., define helper functions for use in later expressions)
- `aggregate-col:sum` : Set aggregator on current column (used with `freq-col` to get sums, not just counts)
- `memo-aggregate:sum` : Compute aggregator over current column and store result in `vd.memory` as `colname_aggname` (e.g. `w_sum`). These values are available in expressions.
- `unfurl-col` : Expand a column of lists into one row per element (e.g. a row with `[common, magic, rare]` becomes 3 rows)

### Column Operations
- `type-int` / `type-float` / `type-str` / `type-date` : Set column type.  When cells in a column have # or % on the right side, use type-int or type-float respectively to type the column properly.
- `key-col` : Toggle key column (if already keyed, this UNKEYS it). JSON dict sheets auto-key the `key` column.
- `key-col-off` : Explicitly unkey current column
- `hide-col` : Hide current column
- `resize-col-max` : Auto-resize column width
- `resize-col-input:WIDTH` : Set visible column width to WIDTH

### Sheet Management
- `open-row` : Dive into current row
- `quit-sheet` : Close current sheet, go back
- `quit-all` : Quit all sheets (exit VisiData). Use this instead of chaining quit-sheets.
- `jump-sheet:SHEETNAME` : push sheet named SHEETNAME on sheet stack.
- `cancel-sheet` : Cancel running threads on current sheet

### Joining Sheets
- `join-sheets-top2:inner` : (inner) join top 2 sheets on sheet stack
- Joins match on **key columns by position** (not by name). Both sheets must have the **same number** of key columns.
- The current sheet is the "left" side; `vd.sheets[1]` (below it) is the "right" side.
- To set up a join: ensure both sheets have key columns set (`key-col`), then arrange the stack so the two sheets to join are on top (use `jump-sheet-N` or `jump-input` to reorder).
- Join types: `inner` (matching keys only), `outer` (all left rows), `full` (all rows), `extend` (left rows + right columns), `merge` (latest truthy value wins)

### Correlation Analysis

Use `correlation-matrix` to find relationships between numeric columns (requires numpy; provided by `visidata/experimental/corr_matrix.py`, loaded by this skill's `visidatarc`). It pushes a `corr_pairs` sheet with C1, C2, correlation columns (samples up to 50k rows automatically).

To view as a matrix: key C1, set aggregator on correlation (`aggregate-col:max`), cursor on C2, then `pivot`.

When to use: early in exploration to identify which numeric dimensions move together, and — more interestingly — which events are outliers against those correlations. For example, if deaths and property damage correlate at r=0.26, events with high deaths but zero damage are the surprising ones worth investigating.

### Discovering Commands
- `help-commands` : Push a sheet of all available commands. Use `search-col` to find commands by name (e.g., search for "pivot").

### Saving
- `save-sheet:FILENAME` : Save current sheet to file

## Tips

- The user sees the exact screen written by vdx. **Never copy tables of data into your response.** Instead, curate the VisiData view to show them what matters: hide/reorder columns, resize widths, select relevant rows and filter with `dup-selected`, toggle multiline with `toggle-multiline`, etc. Then comment on what's interesting about what they're seeing.

- **Never guess at truncated values.** If a column shows `17900000…`, do not assume the remaining digits. Widen the column or check the cursor row to see the full value before reporting it.

- For commands that depend on the cursor row/col, change to that row/col in the same vdx command.

   vdx go-col-regex:age type-int sort-desc
   vdx go-col-regex:year freq-col dive-row

- For operations that may be async, use `vdx -s` and check for progress. If stalling, suggest `cancel-sheet` and try a different approach.
- VisiData expressions use Python syntax with column names as variables (e.g., `price * quantity`).

- **Read the `sheets:` line after every vdx call.** New sheets push onto the stack without changing the visible top sheet. If a command "looks like nothing happened," check the stack — it likely opened a new sheet you haven't navigated to yet. Don't re-run or work around; just `jump-sheet`/`open-row` to it.

- **Index sheets are lazy.** Sheets listed in a parser/directory index (e.g. html `table_N`, dir listing) aren't materialized until you `open-row` on them. `jump-sheet:NAME` will fail with "no sheet named …" until then.

- **Rename columns with spaces or special chars before using in expressions.** `select-expr`/`addcol-expr` parse as Python, and `Credited as_Actor` isn't a valid identifier — the expression silently evaluates to a falsy/empty result with no error. Use `rename-col:Actor` first.

- **Use `open-file:URL` for http(s) URLs.** There is no separate `open-url` command.

