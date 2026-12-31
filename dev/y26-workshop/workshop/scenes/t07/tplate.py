import sys, time; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t07']; import t07 as T, numpy as np, cv2
t=time.time(); P=T.plate(); print('plate',P.shape,time.time()-t); 
o=[]
for w in (0.2,6,25,80):
    t=time.time(); A=T.ringblur(P,w,30); a=time.time()-t
    n=270; y,x=np.mgrid[0:n,0:n].astype(np.float32); dx=(x-n/2)/(n/2); dy=(y-n/2)/(n/2); r=np.hypot(dx,dy); al=np.arcsin(np.clip(r,0,1)); an=np.arctan2(dx,-dy)%(2*np.pi); im=cv2.remap(np.concatenate([A,A[:,:2]],1),(an*T.NB/(2*np.pi)).astype(np.float32),(al/T.AMX*T.NA).astype(np.float32),cv2.INTER_LINEAR); im[r>1]=0; o.append((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]); print(w,'%.2fs'%a)
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/t07-plate.jpg',np.concatenate(o,1))
