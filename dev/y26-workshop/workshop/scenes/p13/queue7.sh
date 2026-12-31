Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/p13
until [ ../t12/log-p2.txt -nt queue6.sh ] && grep -q '^real' ../t12/log-p2.txt; do sleep 1; done
(time $Y/bl/bin/python seam.py) > log-seam.txt 2>&1
cd $Y/scenes/t12
(time $Y/bl/bin/python t12.py --spp 6) > log-film.txt 2>&1
