#!/bin/bash
# 내 긴 일(시험 영화, 완성 장면)이 돌고 있으면 잠깐 멈추고 짧은 시험을 한 번 돌린 뒤 다시 잇는다:  try1011.sh 파일.py [--try ...]
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; P=$(pgrep -f "scenes/t1[01]/t1[01].py|bin/python t1[01].py|bin/python stills.py t1[01]|bin/python crop.py p1[01]|bin/python p1[01].py|bin/python c1[01]-[a-z]+.py --full")
[ -n "$P" ] && kill -STOP $P; trap '[ -n "$P" ] && kill -CONT $P' EXIT
cd ${D:-$Y/scenes/ember} && timeout ${T:-110} $Y/bl/bin/python "$@" 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes" | tail -n 14
