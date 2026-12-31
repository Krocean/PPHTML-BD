#!/bin/bash
# 시험 영화: 메모리가 모자라 꺼지면 이어서 다시 한다. 열쇠 그림은 남긴다(새로 그리려면 먼저 fresh.py <이름> [shot]).  run.sh t07 [--only out ...]
cd /tmp/claude-0/s/062179889096/scratchpad/y26; n=$1; shift
for i in 1 2 3 4 5; do
  bl/bin/python scenes/$n/$n.py --threads 2 --keep "$@" > scenes/$n/film.log 2>&1 && break
  echo "again $i $(date +%T)" >> scenes/$n/again.log; sleep 5
done
echo finished $(date +%T) >> scenes/$n/film.log
