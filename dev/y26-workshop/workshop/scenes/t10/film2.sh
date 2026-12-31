#!/bin/bash
# 빠른 판: 9장 쪽과 10장 쪽을 나란히 굽고 겹친다(열쇠 밀도는 마지막 판과 같다. 느긋한 'in' 만 절반).  film2.sh 결과폴더 ["다시 그릴 장면들"]
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/t10; D=$1; mkdir -p $D; O=${3:-$Y/look/t10}; t0=$(date +%s); W=${2:-out dive rise in}
one() { for s in "$@"; do case " $W " in *" $s "*) ;; *) continue;; esac; k=1; [ $s = in ] && k=.5; $Y/bl/bin/python t10.py --shot $s --dir $D --out $O --keymul $k --keep 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; echo "$(date +%T) $s 끝"; done; }
one out dive & one rise in & wait
$Y/bl/bin/python t10.py --shot _mix --dir $D --out $O --keymul 1 2>&1 | grep -v -i "cuew\|color_man\|deprec\|use_nodes"; echo "$(( $(date +%s) - t0 ))초"
