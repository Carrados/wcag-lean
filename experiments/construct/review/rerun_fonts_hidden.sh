#!/bin/bash
# Reviewer: the same compiled attack pages, with two fonts hidden from Chrome through fontconfig.
# Needs /tmp/rv/att/<name>-out from rerun_attacks.sh.
H=$(cd "$(dirname "$0")" && pwd)
for n in zwj-emoji:/single/ lang-zsye:/ zalgo-overlap:/; do
  a=${n%%:*}
  FONTCONFIG_FILE=$H/fonts-without-emoji-or-loma.conf python3 -I $H/own_measure.py /tmp/rv/att/$a-out ${n#*:}
done
