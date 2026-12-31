#!/bin/bash
# 이미 구운 열쇠(마지막 판과 같은 밀도, 폭 480)로 60fps 판을 잇는다: 새로 그리는 것은 없다
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/t10; D=$Y/film/t10-60; mkdir -p $D/keys; cp -n $Y/film/t10-try/keys/*.npz $D/keys/; t0=$(date +%s)
one() { for s in "$@"; do $Y/bl/bin/python t10.py --shot $s --dir $D --out $Y/look/t10 --keymul 1 --fps 60 --keep 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; done; }
one out dive & one rise in & wait
$Y/bl/bin/python t10.py --shot _mix --dir $D --out $Y/look/t10 --keymul 1 --fps 60 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; echo "$(( $(date +%s) - t0 ))초"
