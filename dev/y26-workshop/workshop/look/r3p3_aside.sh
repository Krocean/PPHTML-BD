#!/bin/bash
# 제 대기열(r3p3.lock)의 차례를 기다렸다가 한 장면을 옆 자리에 오린다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; export OMP_NUM_THREADS=1
exec 7>/dev/shm/r3p3.lock; flock 7
nice -n 5 bl/bin/python look/r3p3_aside.py $1 > look/cut/_$1.log 2>&1; echo "$(date -u +%H:%M:%S) aside $(tail -1 look/cut/_$1.log)" >> look/r3p3_done.log
