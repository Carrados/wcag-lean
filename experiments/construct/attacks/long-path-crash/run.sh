#!/bin/sh
# check.py accepts; compile.py dies with an uncaught OSError after writing some pages.
cd "$(dirname "$0")"
OUT=$(mktemp -d)
python3 -I ../../check.py site.json
python3 -I ../../compile.py site.json assets "$OUT" 2>&1 | tail -1 | cut -c1-90
echo "files left in the output directory:"
(cd "$OUT" && find . -type f | sort)
echo "(no styles.css, no manifest.json, 2 of 4 pages)"
