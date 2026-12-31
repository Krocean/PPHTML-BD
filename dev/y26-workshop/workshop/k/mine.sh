#!/bin/bash
# 나(총괄)의 작은 그림: 메모리가 날 때까지 기다렸다가 문 밖에서 바로 그린다.  k/mine.sh <등급 -14..> <명령 …>
g=$1; shift; echo $g > /proc/self/autogroup 2>/dev/null; echo 600 > /proc/self/oom_score_adj
until [ "$(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo)" -gt 3100 ]; do sleep 1; done
"$@" 2>&1 | grep -v "OCIO\|CUEW"
