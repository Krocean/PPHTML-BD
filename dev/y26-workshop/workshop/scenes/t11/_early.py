"""빛이 열리는 첫 순간을 저장된 원본으로 겹쳐 본다(3D 를 다시 그리지 않는다): python _early.py "t,t" out.jpg"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/scenes/t11']
import numpy as np, cv2, t11 as g, film as FL, k26 as K
W=480; k=W/1280; load=lambda n,t: np.load(f'/dev/shm/st-t11-{n}-{t:.3f}-{W}-post.npz')['rgb'].astype(np.float32)
def warp(I,t0,t):
    a,b=g.circle(t0),g.circle(t); s=b[2]/a[2]; M=np.array([[s,0,(b[0]-a[0]*s)*k],[0,s,(b[1]-a[1]*s)*k]],np.float32); return cv2.warpAffine(I,M,(I.shape[1],I.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
LK=FL._looks(vars(g)); C=[]
for t in [float(x) for x in sys.argv[1].split(',')]:
    a=.8 if t<.95 else 1.08; G={'out':dict(rgb=warp(load('out',a),a,t))}
    if t>=.9: G['in']=dict(rgb=warp(load('in',1.08 if t<1.17 else 1.25),1.08 if t<1.17 else 1.25,t))
    if t>=1.13: G['world']=dict(rgb=warp(load('world',1.25),1.25,t))
    im=(np.clip(K.finish(g.mix(t,G).astype(np.float32),**g.look(t,LK)),0,1)[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(im,f'{t:.3f} R={g.front(t):.0f}',(6,18),0,.45,(255,255,255),1,cv2.LINE_AA); C.append(im)
C+=[np.zeros_like(C[0])]*(-len(C)%4); cv2.imwrite(sys.argv[2],np.concatenate([np.concatenate(C[i:i+4],1) for i in range(0,len(C),4)]),[1,90])
