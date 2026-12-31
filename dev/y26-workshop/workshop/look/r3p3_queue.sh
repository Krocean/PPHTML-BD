#!/bin/bash
# paper3 (c09..c12) 의 장면을 하나씩 끝까지 오린다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; export OMP_NUM_THREADS=1
exec 7>/dev/shm/r3p3.lock; flock 7
for n in $*; do nice -n 5 bl/bin/python k/cut.py $n > look/cut/_$n.log 2>&1; echo "$(date -u +%H:%M:%S) $(tail -1 look/cut/_$n.log)" >> look/r3p3_done.log; done
