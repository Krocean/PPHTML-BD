cd /tmp/claude-0/s/062179889096/scratchpad/y26; echo -11 > /proc/self/autogroup; echo 300 > /proc/self/oom_score_adj
until [ "$(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo)" -gt 3500 ]; do sleep 2; done
bl/bin/python k/patch.py p01 480,230,640,490 --spp 96 --threads 4 --soft 60 2>&1 | grep -v "OCIO\|CUEW"
bl/bin/python k/patch.py p01 246,440,120,270 --spp 96 --threads 4 --soft 12 2>&1 | grep -v "OCIO\|CUEW"
bl/bin/python k/plate.py p01 --look 2>&1 | grep -v "OCIO\|CUEW" | tail -3 | cut -c1-300; date -u +%H:%M:%S
