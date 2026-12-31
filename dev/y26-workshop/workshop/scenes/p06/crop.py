"""한 네모만 작게 다시 그려, 이미 그린 빛(film/pNN-light.npz) 위에 끼운 모습을 본다: crop.py p06 x,y,w,h [폭 960] [표본 16] [--save] → look/<이름>-crop.jpg (네모 둘레만), look/<이름>-page.jpg (쪽 전체)"""
import sys, importlib, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0,Y+d) for d in ('/k','/assets','/scenes')]
import numpy as np, cv2, k26 as K
A=[a for a in sys.argv[1:] if a[:2]!='--']; n=A[0]; sys.path.insert(0,f'{Y}/scenes/{n}'); mod=importlib.import_module(n); boxes=[q for q in A[1:] if ',' in q]; rest=[q for q in A[1:] if ',' not in q]; W=int(rest[0]) if rest else 960; spp=int(rest[1]) if len(rest)>1 else 16; H=W*9//16; k=W/1280; t0=time.time()
D=np.load(f'{Y}/film/{n}-light.npz'); rgb=cv2.resize(D['rgb'].astype('f4'),(W,H),interpolation=cv2.INTER_AREA); z=cv2.resize(D['z'].astype('f4'),(W,H),interpolation=cv2.INTER_NEAREST); al=cv2.resize(D['a'].astype('f4'),(W,H),interpolation=cv2.INTER_AREA)
K.start(W,H,spp,threads=2,**getattr(mod,'START',{})); S=mod.build(); S['page']=mod; mod.pose(S,0.); import bpy; bpy.context.view_layer.update(); r=K.SC().render; print('짓기',round(time.time()-t0),flush=True)
for q in boxes:
    x,y,w,h=(float(v) for v in q.split(',')); x0,y0,x1,y1=max(0,round(x*k)),max(0,round(y*k)),min(W,round((x+w)*k)),min(H,round((y+h)*k)); r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,1-y1/H,1-y0/H; L=K.shoot(); rgb[y0:y1,x0:x1]=L['rgb']; z[y0:y1,x0:x1]=L['z']; al[y0:y1,x0:x1]=L['a']; print(q,round(L['sec'],1),'s',flush=True)
r.use_border=r.use_crop_to_border=False; im=mod.post(S,dict(rgb=rgb,z=z,a=al),0.); o=K.finish(im.astype('f4'),**mod.LOOK); b=(np.clip(o,0,1)*255).astype('u1')[...,::-1]; cv2.imwrite(f'{Y}/look/{n}-page.jpg',b,[1,92]); C=[]
for q in boxes: x,y,w,h=(float(v)*k for v in q.split(',')); c=b[max(0,int(y-20*k)):int(y+h+20*k),max(0,int(x-20*k)):int(x+w+20*k)]; s=max(1,min(3,1500/c.shape[1])); C.append(cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC))
m=max(c.shape[1] for c in C); cv2.imwrite(f'{Y}/look/{n}-crop.jpg',np.vstack([np.pad(c,((0,4),(0,m-c.shape[1]),(0,0))) for c in C]),[1,92]); print('모두',round(time.time()-t0),'s')
