Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y
(time $Y/bl/bin/python k/peek.py scenes/t12/t12.py out .6,.73,.87 --w 480 --spp 6 --cols 3 --out $Y/look/t12-t-stain.jpg) > scenes/t12/log-p5.txt 2>&1
(time $Y/bl/bin/python k/peek.py scenes/t12/t12.py in .74,1.0,1.7 --w 640 --spp 8 --cols 3 --out $Y/look/t12-t-new.jpg) > scenes/t12/log-p6.txt 2>&1
