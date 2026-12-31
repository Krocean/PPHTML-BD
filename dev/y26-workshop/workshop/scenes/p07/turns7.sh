#!/bin/bash
# t07 뒤 절반의 확인: 메모리가 모자라 꺼지면 다시 줄을 선다
cd /tmp/claude-0/s/062179889096/scratchpad/y26; for t in 1 2 3 4; do k/slot.sh bl/bin/python scenes/p07/turns.py 5 --no8 && break; echo "다시 $t"; sleep 5; done
