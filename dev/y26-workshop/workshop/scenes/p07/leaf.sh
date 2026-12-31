#!/bin/bash
# 글자 자리로 솟았던 잎 셋을 낮춘 곳만 다시 그려 끼우고 끝손질한다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; echo -12 > /proc/self/autogroup
bl/bin/python k/patch.py p07 936,486,132,226 754,534,40,90 --spp 64 --soft 10 --threads 4 && bl/bin/python scenes/p07/look7.py; echo LEAFDONE
