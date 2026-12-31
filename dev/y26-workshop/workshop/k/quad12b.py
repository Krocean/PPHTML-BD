import numpy as np, sys
from PIL import Image, ImageDraw
src=np.array([[-8.694,-8.246],[-3.326,-8.246],[-3.326,-9.694],[-8.694,-9.694]],float); dst=np.array([[202,462],[515,577],[448,681],[108,535]],float)
def H(a,b):
    M=[]
    for (x,y),(u,v) in zip(a,b): M+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(M))[2][-1].reshape(3,3)
h=H(src,dst); hi=np.linalg.inv(h); ap=lambda h,P:(lambda q:q[:,:2]/q[:,2:])(np.c_[np.asarray(P,float),np.ones(len(P))]@h.T)
im=Image.open('film/p12.png').convert('RGB').resize((1280,720),Image.LANCZOS); d=ImageDraw.Draw(im)
for i,a in enumerate(sys.argv[2:]):
    u,v,slope,w,k=map(float,a.split(',')); c=ap(hi,[[u,v]])[0]; e=ap(hi,[[u+1,v+slope]])[0]-c; e/=np.linalg.norm(e); n=np.array([-e[1],e[0]]); 
    if ap(h,[c+n*.01])[0][1]>v: n=-n
    hh=w/k; q=ap(h,[c-e*w/2+n*hh/2,c+e*w/2+n*hh/2,c+e*w/2-n*hh/2,c-e*w/2-n*hh/2]); d.line([tuple(p) for p in q]+[tuple(q[0])],fill=[(255,0,0),(0,120,255),(0,150,0)][i%3],width=3); print(a,np.round(q).astype(int).tolist())
im.save(sys.argv[1],quality=88)
