Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/p13
until [ log-l13.txt -nt queue5.sh ] && grep -q '^real' log-l13.txt; do sleep 1; done
export SPAN=.4,1.0; (time $Y/bl/bin/python x13-test.py --keymul 1 --fps 30 --spp 5 --out $Y/look/x13-turn-testa) > log-ta.txt 2>&1
export SPAN=2.6,3.2; (time $Y/bl/bin/python x13-test.py --keymul 1 --fps 30 --spp 5 --out $Y/look/x13-turn-testb) > log-tb.txt 2>&1
cd $Y/scenes/t12
(time $Y/bl/bin/python $Y/k/peek.py t12.py in .72,.95,1.2,1.5,1.7,2.4 --w 480 --spp 5 --cols 3) > log-p.txt 2>&1
(time $Y/bl/bin/python $Y/k/peek.py t12.py out 0,.3,.6,.9 --w 480 --spp 5 --cols 2 --out $Y/look/t12-peek2.jpg) > log-p2.txt 2>&1
