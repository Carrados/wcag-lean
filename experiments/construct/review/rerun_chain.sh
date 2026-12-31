#!/bin/bash
# Reviewer's re-run of the frozen chain. Outputs go to /tmp/rv, nothing in the repo is overwritten.
set -u
C=/home/claude/wl-review/experiments/construct
cd $C
for site in carrados unremarkable; do
  case $site in
    carrados) orig=/home/claude/carrados-built ;;
    unremarkable) orig=/home/claude/carrados/unremarkable/site ;;
  esac
  echo "== $site check"; python3 -I check.py sites/$site.json 2>&1 | tail -3
  rm -rf /tmp/rv/$site-out
  echo "== $site compile"; python3 -I compile.py sites/$site.json sites/$site-assets /tmp/rv/$site-out 2>&1 | tail -3
  echo "== $site compare"; python3 -I compare.py $orig /tmp/rv/$site-out /tmp/rv/$site-compare.json 2>&1 | tail -5
  echo "== $site harness"; python3 -I harness.py /tmp/rv/$site-out /tmp/rv/$site-harness.json 2>&1 | tail -5
done
echo DONE
