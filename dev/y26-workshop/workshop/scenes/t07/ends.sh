#!/bin/bash
# 6→7 넘김의 처음·끝 순간과 두 장면의 쉬는 그림을 같은 폭·표본으로 차례로 그린다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; P=bl/bin/python; N=12
timeout 900 $P scenes/p06/p06.py --w 480 --spp $N --out look/p06-480.jpg --q 97 2>&1 | grep -v "CUEW\|OCIO"
timeout 900 $P scenes/t07/t07.py --only out --at 0 --spp $N 2>&1 | grep -v "CUEW\|OCIO"
timeout 900 $P scenes/t07/t07.py --only in --at 2.4 --spp $N 2>&1 | grep -v "CUEW\|OCIO"
timeout 900 $P scenes/p07/p07.py --w 480 --spp $N --out look/p07-480.jpg --q 97 2>&1 | grep -v "CUEW\|OCIO"
ls -la --time-style=+%H:%M:%S look/p06-480.jpg look/t07-out-0.00.jpg look/t07-in-2.40.jpg look/p07-480.jpg | awk '{print $6,$7}'; date
