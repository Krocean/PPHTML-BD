#!/bin/bash
# 장면을 모두 새로 오린다: k/cutall.sh "이름들" (둘씩 나란히)
cd /tmp/claude-0/s/062179889096/scratchpad/y26; export OMP_NUM_THREADS=1
one() { for i in 1 2 3; do until [ $(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo) -gt 1800 ]; do sleep 2; done; o=$(bl/bin/python k/cut.py $1 2>&1 | grep -v "CUEW\|OCIO" | tail -1); [ -f film/cut/$1/done ] && { echo "$(date -u +%H:%M:%S) $o"; return; }; echo "$(date -u +%H:%M:%S) $1 다시 ($i): $o"; done; }
export -f one; echo $1 | tr ' ' '\n' | xargs -P ${2:-2} -I{} bash -c 'one {}'
