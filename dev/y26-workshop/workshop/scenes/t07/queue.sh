#!/bin/bash
# 남은 시험 그림을 한 줄로 하나씩 그린다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; P="nice -n 5 bl/bin/python"; L=scenes/t07/queue.log; : > $L
while pgrep -f "scenes/t06/t06.py --threads 2 --keep --fps 60" > /dev/null; do sleep 2; done
run() { echo "== $(date -u +%H:%M:%S) $*" >> $L; timeout 900 "$@" 2>&1 | grep -v "CUEW\|OCIO" >> $L; }
run $P scenes/t07/t07.py --only in --at 2.4 --spp 8
run $P scenes/p06/crop.py p07 620,515,150,185 920,480,360,215 960 12
run $P scenes/t06/try.py 1.2,1.267 640 8 dive
run $P scenes/t07/t07.py --only out --at 0 --spp 8
run $P scenes/t07/t07.py --only in --at 1.85 --spp 6
echo "== $(date -u +%H:%M:%S) 끝" >> $L
