#!/bin/bash
# 열쇠는 그대로 두고 후처리와 잇기만 다시:  again.sh 폴더 "장면들"
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/t10; D=$1; t0=$(date +%s); for s in $2; do $Y/bl/bin/python t10.py --shot $s --dir $D --out $Y/look/t10 --keymul 1 --keep 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; done
$Y/bl/bin/python t10.py --shot _mix --dir $D --out $Y/look/t10 --keymul 1 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; echo "$(( $(date +%s) - t0 ))초"
