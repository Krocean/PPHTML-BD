import sys; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t06']; import t06 as T, numpy as np, cv2
o=[]
for t in (0.,.1,.22,.34,.46,.56,.66,.74,.82,.90,.98,1.06):
    c,e=T.iris(480,270,t); cx,cy,r=T.c(t)*480/1280; r=r*(1-.24*float(T.sm(t,.30,.98))); y,x=np.mgrid[0:270,0:480]; m=np.clip(r-np.hypot(x-cx,y-cy),0,1)*.8; im=(m*(1-c)+e*.9); im=(np.clip(im,0,1)*255).astype(np.uint8); im=cv2.putText(im,'%.2f'%t,(6,20),0,.5,255,1); o.append(im)
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/t06-iris.jpg',np.concatenate([np.concatenate(o[i:i+4],1) for i in (0,4,8)]))
