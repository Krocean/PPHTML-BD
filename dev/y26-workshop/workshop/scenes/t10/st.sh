#!/bin/bash
# t10 의 몇 순간 그리기: 내 긴 일(불씨 줄)을 잠깐 멈추고 하나만 돌린다.  st.sh "0,.3" [stills.py 의 나머지 인자]
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/t10; t0=$(date +%s)
P=$(pgrep -f "bin/python c1[01]-[a-z]+.py --full"); [ -n "$P" ] && kill -STOP $P; trap '[ -n "$P" ] && kill -CONT $P' EXIT
timeout ${T:-1500} $Y/bl/bin/python $Y/scenes/t11/stills.py t10 "$@" 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes" | tail -n 30; echo "$(( $(date +%s) - t0 ))초"
