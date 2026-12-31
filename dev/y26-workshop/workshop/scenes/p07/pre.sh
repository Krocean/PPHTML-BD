#!/bin/bash
# 다 되기 전에 미리 보기: 있는 띠만 옛 판 위에 얹어 끝손질한다 → look/r3-p07-pre.png
echo -6 > /proc/self/autogroup; cd /tmp/claude-0/s/062179889096/scratchpad/y26
bl/bin/python - <<'P'
import numpy as np, os, sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path.insert(0,Y+'/scenes/p07'); import touch
Q=dict(np.load(Y+'/scenes/p07/p07-light.r2.npz')); X=Q['rgb'].astype('f4'); z=Q['z']; e=np.linspace(0,1312,9).round().astype(int)
for i in range(8):
    f=f'{Y}/scenes/p07/strip/{i}.npz'
    if os.path.exists(f): y0=max(0,e[i]-12); L=np.load(f); X[e[i]:e[i+1]]=L['rgb'][e[i]-y0:e[i+1]-y0]; z[e[i]:e[i+1]]=L['z'][e[i]-y0:e[i+1]-y0]
np.savez(Y+'/scenes/p07/pre-light.npz',rgb=np.minimum(touch.touch(X),6e4).astype(np.float16),z=z,a=Q['a'])
P
bl/bin/python scenes/p07/look7.py scenes/p07/pre-light.npz look/r3-p07-pre.png; echo PREDONE
