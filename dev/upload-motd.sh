#!/bin/bash

# Usage: $0 [-n] [motd-<version> ...]
#    uploads the named files from motd/ (default: all of motd/motd-*) to motd.visidata.org, publicly readable
#    -n: dry run; show what would be uploaded
#    requires: awscli with a profile named motd-visidata-org (setup: dev/checklists/release.md, motd step)

set -eu -o pipefail

cd "$(dirname "$0")/../motd"

dryrun=()
if [ "${1:-}" = "-n" ]; then
    dryrun=(--dryrun)
    shift
fi

if [ $# -eq 0 ]; then
    set -- motd-*
fi

includes=()
for f in "$@"; do
    f="$(basename "$f")"
    [[ "$f" == motd-* ]] || { echo "not a motd file: $f"; exit 1; }
    [ -s "$f" ] || { echo "missing or empty: motd/$f"; exit 1; }
    includes+=(--include "$f")
done

aws --profile motd-visidata-org s3 cp . s3://motd.visidata.org/ \
    --recursive --exclude '*' "${includes[@]}" \
    --acl public-read --content-type 'text/plain; charset=utf-8' \
    ${dryrun[@]+"${dryrun[@]}"}
