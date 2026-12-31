import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/t10',Y+'/scenes/t11']
import numpy as np, cv2, k26 as K, film as FL, t10 as T
LK=FL._looks(vars(T)); q=lambda n,t: np.load(f'/dev/shm/st-t10-{n}-{t:.3f}-480-post.npz')['rgb'].astype(np.float32); O=q('out',.97); I={1.0:q('in',1.),1.12:q('in',1.12)}; C=[]
for t in (.98,1.0,1.02,1.04,1.06,1.08,1.10,1.12,1.15):
    n=min(I,key=lambda a:abs(a-t)); L=T.mix(t,{'out':dict(rgb=O),'in':dict(rgb=I[n])}); im=(np.clip(K.finish(L.astype(np.float32),**T.look(t,LK)),0,1)[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(im,f'{t:.2f}',(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); C.append(im)
cv2.imwrite(Y+'/scenes/t10/_mix.jpg',np.concatenate([np.concatenate(C[i:i+3],1) for i in (0,3,6)]),[1,88]); print('ok')
