#!/bin/bash
# Reviewer's re-run of every attacker win with the attacker's own measure.py and the frozen harness.
# All outputs to /tmp/rv/att; nothing in the repo is overwritten.
C=/home/claude/wl-review/experiments/construct
cd $C/attacks
mkdir -p /tmp/rv/att
for a in zwj-emoji lang-zsye alt-broken-image zalgo-overlap invisible-name svg-image; do
  echo "=== $a"
  as=""; [ -d $a/assets ] && as="--assets $a/assets"
  timeout 900 python3 measure.py --site $a/site.json $as --out /tmp/rv/att/$a-out --harness --shots /tmp/rv/att/$a-shots --json /tmp/rv/att/$a.json 2>&1 | tail -25
done
echo "=== long-path-crash"; sh long-path-crash/run.sh 2>&1 | tail -12
echo "=== compare_fixed (not pre-registered)"; cd $C; python3 -I compare_fixed.py /home/claude/carrados/unremarkable/site /tmp/rv/unremarkable-out /tmp/rv/unremarkable-compare-fixed.json 2>&1 | tail -14
echo DONE
