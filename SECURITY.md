# Security Policy

## Supported versions

Only the latest release on PyPI receives security fixes.

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it privately through GitHub: [Report a vulnerability](https://github.com/saulpw/visidata/security/advisories/new).
If you can't use GitHub, email vd@saul.pw with "security" in the subject.

Include the VisiData version, the loader or command involved, and a minimal reproduction.  Synthetic files only; please don't demonstrate against anything you don't own.

You can expect an acknowledgement within a week.  We coordinate a fix and a patch release with you, publish a GitHub security advisory (which assigns a CVE), and credit you in it unless you ask otherwise.

## Scope

VisiData opens files with many third-party loaders.  Opening a data file with default options should never run code from it; if it can, please report it.  Formats that can carry code (Python pickle, the column expressions in a `.vds`) don't run it unless the `allow_code` option is set.  `--allow-code` on the command line applies to every file opened in that session.  Setting it means trusting those files.

These are code by design and out of scope: `.visidatarc` and other config files, plugins, and replaying a command log (`.vd`, `.vdj`, `.vdx`) with `-p`/`--play`.  Opening a command log without replaying it runs nothing.
