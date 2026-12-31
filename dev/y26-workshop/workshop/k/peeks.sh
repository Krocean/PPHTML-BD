#!/bin/bash
# peeks.sh <목록 파일>: 한 줄에  이름|파일|장면|때,때,때 . 끝난 것은 look/big-<이름>.jpg
cd /tmp/claude-0/s/062179889096/scratchpad/y26; echo -10 > /proc/self/autogroup
while IFS='|' read -r n f s t; do [ -z "$n" ] && continue; bl/bin/python k/peek.py $f $s $t --w 1000 --spp 4 --cols 3 --threads 3 --out look/big-$n.jpg 2>&1 | grep -v "OCIO\|CUEW" | tr '\n' ' '; echo "$(date -u +%H:%M:%S) $n"; done < "$1"
