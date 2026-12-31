#!/bin/bash
# 완성 장면의 줄: queue.txt 에 이름을 적으면 하나씩 굽는다. 40분 동안 비어 있으면 끝난다
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/ember; idle=0
while [ $idle -lt 1200 ]; do
  if pgrep -f "bin/python c1[01]-[a-z]+.py --full" >/dev/null; then sleep 2; continue; fi
  n=$(head -n 1 queue.txt); if [ -z "$n" ]; then idle=$((idle+1)); sleep 2; continue; fi
  idle=0; sed -i 1d queue.txt; echo "$(date +%T) $n"; timeout 5400 $Y/bl/bin/python $n.py --full --fast 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes" | tail -n 5
done
