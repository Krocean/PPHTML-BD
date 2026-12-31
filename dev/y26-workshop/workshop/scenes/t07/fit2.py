"""그린 공의 빛(LIT)을 새 7장 판의 진짜 공과 맞춘다: fit2.py [빛.npz] → 몫과 look/t07-fit.jpg (위 진짜, 가운데 그린 공(지금 몫), 아래 그린 공(맞춘 몫))"""
import sys, os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/scenes/t07']
import t07 as T, k26 as K, numpy as np, cv2, math, bpy, p07
from scipy.optimize import nnls
W0,H0=480,270; K._room.done=1; K.start(W0,H0,4,threads=1,**{**p07.START,'bounces':4}); K.camera(**p07.CAM); bpy.context.view_layer.update()
if len(sys.argv)>1: d=np.load(sys.argv[1]); rgb,z=d['rgb'].astype('f4'),d['z'].astype('f4')
else:
    rgb=np.load(Y+'/film/p07-light.npz')['rgb'].astype('f4'); z=np.load(Y+'/film/p07-light.npz')['z'].astype('f4'); e=np.linspace(0,1312,9).round().astype(int)
    for i in range(8):
        f=f'{Y}/scenes/p07/strip/{i}.npz'
        if os.path.exists(f): y0=max(0,e[i]-12); L=np.load(f); rgb[e[i]:e[i+1]]=L['rgb'][e[i]-y0:e[i+1]-y0]; z[e[i]:e[i+1]]=L['z'][e[i]-y0:e[i+1]-y0]; print('띠',i,end=' ')
rgb=cv2.resize(rgb,(W0,H0),interpolation=cv2.INTER_AREA); z=cv2.resize(z,(W0,H0),interpolation=cv2.INTER_NEAREST); S=dict(plate=T.plate()); h,w=z.shape
c=T.c7(T.DUR)*w/1280; yy,xx=np.mgrid[0:h,0:w]; m=np.hypot(xx+.5-c[0],yy+.5-c[1])<c[2]*.93; base=dict(T.LIT); keys=[('key',dict(key=1.)),('front',dict(front=1.)),('rim',dict(rim=1.)),('amb',dict(amb=(.10,.10,.10))),('red',dict(red=(.42,.030,.024))),('wet',dict(wet=1.,key=1e-6,front=1e-6,rim=1e-6))]; A=[]; zero=dict(key=0.,front=0.,rim=0.,amb=(0,0,0),red=(0,0,0),wet=0.)
pic=lambda: T.paint_ball(S,rgb,z,T.DUR,1.)[0]; one=pic()
for n,k in [('none',{})]+keys: T.LIT.clear(); T.LIT.update({**zero,**k}); A.append(T.paint_ball(S,np.zeros_like(rgb),np.full_like(z,1e5),T.DUR,1.)[0])
none=A[0]; g=m&(z>38)&(yy<h*.80); bl=lambda i: cv2.GaussianBlur(i,(0,0),3); cols=[bl(a-none)[g].ravel() for a in A[1:]]; y=(bl(rgb)-bl(none))[g].ravel(); wt=1/(np.abs(y)+.12); x,r=nnls(np.stack([q*wt for q in cols],1),y*wt); X=dict(zip([k for k,_ in keys],x)); print({k:round(float(v),3) for k,v in X.items()},'resid',r/math.sqrt(len(y)))
T.LIT.clear(); T.LIT.update(dict(key=X['key'],front=X['front'],rim=X['rim'],amb=tuple(.10*X['amb'] for _ in range(3)),red=tuple(np.array([.42,.030,.024])*X['red']),wet=X['wet'])); two=pic(); print('밝기 진짜',bl(rgb)[g].mean(0).round(3),'지금',bl(one)[g].mean(0).round(3),'맞춘 뒤',bl(two)[g].mean(0).round(3)); f=lambda i: (np.clip(K.finish(i,**p07.LOOK),0,1)*255).astype('u1')[...,::-1]
cv2.imwrite(Y+'/look/t07-fit.jpg',cv2.resize(np.hstack([f(i)[20:250,20:280] for i in (rgb,one,two)]),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),[1,92])
