#!/bin/bash
# 내 불씨 그림을 하나씩 차례로 굽는다. queue67.txt 의 줄을 위에서부터. hold67 파일이 있으면 다음 것을 시작하지 않고 기다린다. 'end' 줄에서 끝난다. 끊기면 --resume 으로 이어 간다
cd /tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember; i=1
while true; do
  n=$(sed -n "${i}p" queue67.txt)
  if [ -z "$n" ] || [ -e hold67 ]; then sleep 5; continue; fi
  [ "$n" = end ] && break
  for k in 1 2 3 4; do nice -n 6 ../../bl/bin/python $n.py --fast > $n.log 2>&1 && break; sleep 10; done
  echo "$n $(date +%T)" >> done67.txt; i=$((i+1))
done
