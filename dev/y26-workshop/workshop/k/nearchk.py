import sys, importlib; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y+d) for d in ('/k','/assets','/scenes','/scenes/i01','/scenes/p01')]
import numpy as np, k26 as K; g=importlib.import_module('i01'); s=g.SHOTS['b']; mod=importlib.import_module('p01')
K.start(320,180,1,threads=1); S=mod.build(); S['page']=mod; s.get('build') and s['build'](S)
q=[]
for i in range(4,73,2):
    t=1.+i/20; s['pose'](S,t); q.append((i,round(float(S['F'].near),3))); print(*q[-1],flush=True)
