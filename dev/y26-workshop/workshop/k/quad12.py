import numpy as np, sys
from PIL import Image, ImageDraw
src=np.array([[-8.694,-8.246],[-3.326,-8.246],[-3.326,-9.694],[-8.694,-9.694]],float); dst=np.array([[202,462],[515,577],[448,681],[108,535]],float)
def H(a,b):
    M=[]; 
    for (x,y),(u,v) in zip(a,b): M+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(M))[2][-1].reshape(3,3)
h=H(src,dst); put=lambda P:(lambda q:q[:,:2]/q[:,2:])(np.c_[np.asarray(P,float),np.ones(len(P))]@h.T)
im=Image.open('film/p12.png').convert('RGB').resize((1280,720),Image.LANCZOS); d=ImageDraw.Draw(im)
for x in range(-16,6,2): d.line([tuple(p) for p in put([[x,-9.7],[x,3]])],fill=(0,90,255))
for y in range(-10,4,2): d.line([tuple(p) for p in put([[-16,y],[4,y]])],fill=(0,160,60))
for i,a in enumerate(sys.argv[2:]):
    x0,y0,w,k=map(float,a.split(',')); q=put([[x0,y0+w/k],[x0+w,y0+w/k],[x0+w,y0],[x0,y0]]); d.line([tuple(p) for p in q]+[tuple(q[0])],fill=(255,0,0),width=3); print(a,np.round(q).astype(int).tolist())
im.save(sys.argv[1],quality=88)
