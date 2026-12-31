#!/bin/sh
# Both checkers' verdicts on one or more site JSON files.
#
#     experiments/construct/cross/run_one.sh site.json [more.json ...]
#
# Needs the Lean 4.19.0 toolchain. It is looked for in $LEAN_BIN, then in
# /tmp/leantc/lean-4.19.0-linux/bin, then on PATH. Builds the project first
# if it has not been built. Exit status 0 means: no file was accepted by
# Python and refused (or not expressible) by Lean, and every fingerprint matched.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
if [ -n "$LEAN_BIN" ]; then PATH="$LEAN_BIN:$PATH"
elif [ -x /tmp/leantc/lean-4.19.0-linux/bin/lean ]; then PATH="/tmp/leantc/lean-4.19.0-linux/bin:$PATH"; fi
export PATH
command -v lean >/dev/null || { echo "no lean on PATH (set LEAN_BIN to the toolchain's bin directory)" >&2; exit 2; }
if [ ! -f "$ROOT/.lake/build/lib/lean/Wcag/Built.olean" ]; then (cd "$ROOT" && lake build >&2); fi
exec python3 -I "$HERE/verdict.py" "$@"
