Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/p12
until grep -q '^real' ../t12/log-film.txt; do sleep 1; done
export REPRINT=1; $Y/bl/bin/python -c "
import sys; sys.path[:0]=['$Y/'+d for d in ('k','assets','scenes/p12')]
import p12 as M; M.prints(); M.box()" > log-print.txt 2>&1; unset REPRINT
(time $Y/bl/bin/python p12.py --w 640 --spp 10 --out $Y/look/p12-c.jpg --guide) > log-c.txt 2>&1
