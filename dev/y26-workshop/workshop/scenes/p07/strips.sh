#!/bin/bash
# 판을 다 그릴 때까지: 메모리가 모자라 꺼지면 다시 줄을 선다(띠는 남아 있다)
cd /tmp/claude-0/s/062179889096/scratchpad/y26; for t in 1 2 3 4 5 6; do k/slot.sh bl/bin/python scenes/p07/strips.py "$@" && break; echo "다시 $t"; sleep 3; done
