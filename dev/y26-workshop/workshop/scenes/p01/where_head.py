import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y+d) for d in ('/k','/assets','/scenes/p01')]
import numpy as np, animals as A, p01 as P
def proj(X):
    loc=np.array(P.CAM['loc'],float); at=np.array(P.CAM['look'],float); f=at-loc; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); q=np.asarray(X)-loc; z=q@f; F=P.CAM['lens']/36*1600; return np.stack([800+F*(q@r)/z, 450-F*(q@u)/z],1)
p=A.horse(.30); v=p['v']; rest=A.horse(0.,'stand')['v']; head=(rest[:,0]>.80)&(rest[:,2]>1.0)
print('head pts', head.sum(), 'rest x', rest[:,0].min(), rest[:,0].max(), 'z', rest[:,2].max())
for k,du in ((1,-.0165),(.86,-.0165),(.9,-.0165),(.9,-.015),(.92,-.017),(.95,-.018),(1,-.019)):
    P.RUN.update(k=k,du=du); q=proj(P.spot(v,(P.U0+du)%1)); h=q[head]; print(k,du,'head x %d..%d y %d..%d'%(h[:,0].min(),h[:,0].max(),h[:,1].min(),h[:,1].max()),'body x %d..%d y %d..%d'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()))
# 숫자 가장자리: 6의 왼쪽, 둘째 2의 오른쪽 (높이마다)
from shapely.geometry import LineString
for z in (5.5,6,6.5,7,7.5,8):
    a=P.WORD[2].intersection(LineString([(-20,z),(20,z)])).bounds; b=P.WORD[3].intersection(LineString([(-20,z),(20,z)])).bounds
    q=proj([[a[2],-1.3,z],[b[0],-1.3,z]]); print('z',z,'gap x %d..%d at y %d'%(q[0,0],q[1,0],q[0,1]))
