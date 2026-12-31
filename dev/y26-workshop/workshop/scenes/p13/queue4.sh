Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/p13
until [ log-s.txt -nt log-d.txt ] && grep -q '^real' log-s.txt; do sleep 1; done
(time $Y/bl/bin/python $Y/k/peek.py x13-turn.py near 2.36,2.39,2.42,2.46,2.52,2.62 --w 480 --spp 6 --cols 3 --ev -.9 --out $Y/look/x13-turn-peek2.jpg) > log-x2.txt 2>&1
(time $Y/bl/bin/python $Y/k/peek.py x13-turn.py in .3,.47,.67,1.33 --w 480 --spp 6 --cols 2 --ev -.8) > log-x.txt 2>&1
(time $Y/bl/bin/python l13.py --spp 6) > log-l13.txt 2>&1
