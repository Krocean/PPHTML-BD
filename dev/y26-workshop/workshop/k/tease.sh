#!/bin/bash
# tease.sh ["<때들>" <그림 이름> [더]] : 내 시험용 사본(tease/)을 지금의 deck, tools 로 맞추고 묶은 뒤, 때들을 찍는다
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; echo -14 > /proc/self/autogroup; export NODE_OPTIONS="--require $Y/k/up.cjs"
cp -r $Y/deck/src/. $Y/tease/deck/src/; for f in $Y/deck/media/*.*; do cp -u --remove-destination $f $Y/tease/deck/media/; done; mkdir -p $Y/tease/deck/media/win; cp -u $Y/deck/media/win/*.mp4 $Y/tease/deck/media/win/; cp $Y/deck/deck.json $Y/tease/deck/; cp -u $Y/tools/*.mjs $Y/tools/*.py $Y/tools/*.cjs $Y/tease/tools/; cp -ru $Y/tools/kit/. $Y/tease/tools/kit/
cd $Y/tease/tools && node deck.mjs build ../deck 2>&1 | tail -3
[ -n "$1" ] && timeout -k 5 300 node deck.mjs shot ../deck "$1" ../../look/$2 "${@:3}" 2>&1 | tail -5
