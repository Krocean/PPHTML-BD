#!/bin/bash
# 새 5장이 넘김 6의 첫 두 토막에 저절로 따라오는지: hill 을 먼저, leap 을 다음 프로그램에서 그려 겹친다 → look/r3-t06-05.jpg
cd /tmp/claude-0/s/062179889096/scratchpad/y26; T=0.,.06,.12,.17,.21,.25,.30; bl/bin/python scenes/t06/check05.py $T hill && bl/bin/python scenes/t06/check05.py $T leap; echo CHECKEND
