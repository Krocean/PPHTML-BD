#!/bin/bash
# beamtry.sh : 시험용 사본에서만 등불의 빛줄기를 세게 해 보고 열 장을 찍는다
Y=/tmp/claude-0/s/062179889096/scratchpad/y26; echo -10 > /proc/self/autogroup; echo 600 > /proc/self/oom_score_adj
$Y/k/tease.sh >/dev/null; cd $Y/tease; python3 - <<'P'
p='deck/src/lantern.js'; s=open(p).read()
a="lattice: .20, glow: .15, edge: .76"; assert a in s; s=s.replace(a, "lattice: .20, glow: .42, edge: .76")
a="lattice: .24, glow: .10, edge: .86"; assert a in s; s=s.replace(a, "lattice: .24, glow: .22, edge: .86")
a="lattice: .18, glow: .10, edge: .84"; assert a in s; s=s.replace(a, "lattice: .18, glow: .30, edge: .84")
open(p,'w').write(s)
P
cd tools; node deck.mjs build ../deck >/dev/null 2>&1; timeout -k 5 160 node deck.mjs shot ../deck "1>2@5.2;2>3@3.9;3>4@5.2;4>5@5.6;5>6@5;6>7@3.8;7>8@4.8;8>9@5;9>10@5;10>11@5;11>12@6.4" ../../look/beam.jpg --cols 3 --cell 760 --w 1280 2>&1 | tail -2
