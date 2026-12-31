#!/bin/bash
# 넘김 6의 색만 바꾼다: 이미 그린 열쇠(scenes/t06/keep)에서 배와 쉬는 자리를 다시 잇고 겹쳐 look/t06-r3.mp4 로 굽는다. 새로 그리는 것은 없다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=1; D=/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t06/keep/t06-1600-8-60; O=/tmp/claude-0/s/062179889096/scratchpad/y26/look/t06-r3
bl/bin/python scenes/t06/t06.py --final --spp 8 --shot hull --stage fr --slice 0/1 --dir $D --out $O && bl/bin/python scenes/t06/t06.py --final --spp 8 --shot rest --stage fr --slice 0/1 --dir $D --out $O && bl/bin/python scenes/t06/t06.py --final --spp 8 --shot _mix --dir $D --out $O && echo ALLDONE
