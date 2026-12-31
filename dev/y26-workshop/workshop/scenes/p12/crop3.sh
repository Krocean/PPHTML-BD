#!/bin/bash
# crop3.sh 이름 배율폭 표본 자리...: 12장의 한 자리를 크게(빠른 그물)
cd /tmp/claude-0/s/062179889096/scratchpad/y26; o=$1; w=$2; s=$3; shift 3; QUICK=1 k/slot.sh bl/bin/python scenes/p12/peek.py scenes/p12 p12 look/$o.jpg $w $s "$@" 2>&1 | grep -v "^Fra\|^Saved\|CUEW" | tail -12
