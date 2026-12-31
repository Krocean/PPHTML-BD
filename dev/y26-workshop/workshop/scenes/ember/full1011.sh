#!/bin/bash
# 완성 장면을 차례로 하나씩:  full1011.sh c11-gotgam c10-quit ...   (내 시험 영화가 끝나기를 기다렸다가)
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/ember
for n in "$@"; do while pgrep -f "bin/python t1[01].py|bin/python stills.py t1[01]|bin/python c1[01]-[a-z]+.py --full" >/dev/null; do sleep 2; done; echo "$(date +%T) $n"; timeout 5400 $Y/bl/bin/python $n.py --full --fast 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes" | tail -n 5; done; echo "$(date +%T) 끝"
