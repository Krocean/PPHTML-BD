Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/p13
until [ log-s.txt -nt queue3.sh ] && grep -q '^real' log-s.txt; do sleep 1; done
(time $Y/bl/bin/python l13.py --spp 6) > log-l13.txt 2>&1
cd $Y/scenes/t12
(time $Y/bl/bin/python $Y/k/peek.py t12.py in .72,.95,1.2,1.5,1.7,2.4 --w 480 --spp 5 --cols 3) > log-p.txt 2>&1
(time $Y/bl/bin/python $Y/k/peek.py t12.py out 0,.3,.6,.9 --w 480 --spp 5 --cols 2 --out $Y/look/t12-peek2.jpg) > log-p2.txt 2>&1
