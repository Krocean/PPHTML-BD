#!/bin/bash
# 열쇠 그림마다 쓴 CPU 초를 적는다 → scenes/t06/clock.log
cd /tmp/claude-0/s/062179889096/scratchpad/y26; last=""; : > scenes/t06/clock.log
while pgrep -f "scenes/t06/t06.py --threads" > /dev/null; do
  k=$(ls -t film/t06-480-6-15/keys | head -1); p=$(pgrep -f "scenes/t06/t06.py --threads 2 --shot" | head -1)
  if [ "$k" != "$last" ] && [ -n "$p" ]; then echo "$(date +%T) $k $(ps -o cputimes= -p $p)" >> scenes/t06/clock.log; last=$k; fi; sleep 1.5
done
