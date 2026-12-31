#!/bin/bash
# 5장이 바뀐 뒤: 넘김 6의 첫 두 토막(hill, leap)만 새 5장으로 다시 그려 이어 붙인다 → look/t06-r3.mp4. 먼저 옛 열쇠를 keep/old-05 로 옮겨 둔다. 도중에 멈추면 다시 돌리면 이어서 그린다(--no-move)
cd /tmp/claude-0/s/062179889096/scratchpad/y26; export OMP_NUM_THREADS=2; D=/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t06/keep/t06-1600-8-60; O=/tmp/claude-0/s/062179889096/scratchpad/y26/look/t06-r3; echo -12 > /proc/self/autogroup
if [ "$1" != "--no-move" ]; then mkdir -p scenes/t06/keep/old-05/keys scenes/t06/keep/old-05/fr; mv scenes/t06/keep/t06-1600-8-60/keys/hill-* scenes/t06/keep/t06-1600-8-60/keys/leap-* scenes/t06/keep/old-05/keys/; mv scenes/t06/keep/t06-1600-8-60/fr/hill-* scenes/t06/keep/t06-1600-8-60/fr/leap-* scenes/t06/keep/old-05/fr/; fi
for s in hill leap; do bl/bin/python scenes/t06/t06.py --final --resume --spp 8 --shot $s --stage keys --dir $D --out $O || exit 1; NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=1 bl/bin/python scenes/t06/t06.py --final --spp 8 --shot $s --stage fr --slice 0/1 --dir $D --out $O || exit 1; done
bl/bin/python scenes/t06/t06.py --final --spp 8 --shot _mix --dir $D --out $O && echo REDODONE
