#!/bin/bash
# 내 대기열의 그리기를 잠깐 세우고(한꺼번에 하나만) 시험을 돌린 다음 다시 잇는다
P=$(pgrep -f "^bl/bin/python (k/cut.py c(09|10|11|12)-|look/r3p3_aside.py )"); M=""
for p in $P; do grep -q r3p3 /proc/$(ps -o ppid= -p $p | tr -d ' ')/cmdline 2>/dev/null && M="$M $p"; done
[ -n "$M" ] && kill -STOP $M; trap '[ -n "$M" ] && kill -CONT $M' EXIT; "$@"
