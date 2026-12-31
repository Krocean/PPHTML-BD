"""작은 열쇠(크기<100%)에서 alpha.py 가 투명도를 저장하는지: film.py 95줄과 같은 순서를 흉내 낸다"""
import sys, os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/'+sys.argv[1]]
import numpy as np, film as FL
FL.shoot=lambda: dict(rgb=np.zeros((63,112,3),'f4'),z=np.ones((63,112),'f4'),m=np.zeros((63,112,4),'f4'),a=np.full((63,112),.5,'f4'),sec=0.)
import alpha; alpha.use({}); f='/dev/shm/_alphatest.npz'
def key(pc):
    L=FL.shoot(); CM,i={},0
    if pc<100: FL._grow(L,160,90)
    FL.np.savez(f,rgb=L['rgb'],z=L['z'],m=L['m']); d=np.load(f); print(sys.argv[1],pc,'%',{k:d[k].shape for k in d})
key(100); key(70); os.remove(f)
