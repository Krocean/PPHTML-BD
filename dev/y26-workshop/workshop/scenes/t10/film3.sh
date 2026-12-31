#!/bin/bash
# 솟는 대목을 마지막 판과 같은 열쇠 밀도로 마저 굽는다(이미 구운 열쇠는 그대로 쓴다)
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/t10; D=$Y/film/t10-try; t0=$(date +%s)
one() { $Y/bl/bin/python t10.py --shot $1 --dir $D --out $Y/look/t10 --keymul 1 --keep 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; echo "$(date +%T) $1 끝"; }
one rise & one in & wait
$Y/bl/bin/python t10.py --shot _mix --dir $D --out $Y/look/t10 --keymul 1 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; echo "$(( $(date +%s) - t0 ))초"
