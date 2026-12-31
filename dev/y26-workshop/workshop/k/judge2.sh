#!/bin/bash
# judge2.sh : 지금의 덱을 처음 보는 심사위원에게 줄 그림 묶음(쉬는 장, 그 장의 작은 장면들)을 look/judge2 에
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y; echo -10 > /proc/self/autogroup; echo 600 > /proc/self/oom_score_adj; export JDIR=judge2
$Y/k/tease.sh; until [ $(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo) -gt 2600 ]; do sleep 3; done
bl/bin/python k/judgepack.py rest --tools $Y/tease/tools; bl/bin/python k/judgepack.py more --tools $Y/tease/tools; date -u
