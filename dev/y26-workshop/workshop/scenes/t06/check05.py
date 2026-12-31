"""새 5장(늑대, 지구, 철망)으로 넘김 6의 첫 0.33초를 480px 로 겹쳐 본다: hill 과 leap 을 같은 순간에 그려 t06.mix 로 섞는다 → look/r3-t06-05.jpg (첫 칸은 5장 판 + 철망 p05-f.webp)"""
import sys, os, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p05',Y+'/scenes/t06']
import numpy as np, cv2, bpy, k26 as K; t0=time.time(); W,H=480,270; TT=[float(q) for q in sys.argv[1].split(',')] if len(sys.argv)>1 else [0.,.06,.12,.16,.20,.25,.30]; N=6
import t06 as T, p05, leap; LK=p05.LOOK; HILL={}; LEAP={}
def put(b,t): b=b.copy(); cv2.putText(b,t,(5,14),0,.42,(0,255,255),1); return b
import pickle; PK='/dev/shm/_t06hill.pkl'; WHAT=sys.argv[2] if len(sys.argv)>2 else 'hill'
if WHAT=='hill':
  K.start(W,H,N,threads=3,**p05.START); S=p05.build(); S['page']=p05; T.alone(S); up=lambda: bpy.context.view_layer.update(); post=T.out_post; print('짓기',round(time.time()-t0),flush=True)
  for t in TT: T.out_pose(S,t); up(); L=K.shoot(); HILL[t]=np.asarray(post(S,L,t)); print('hill',t,round(L['sec']),round(time.time()-t0),flush=True)
  pickle.dump(HILL,open(PK,'wb')); print('HILLDONE',flush=True); os._exit(0)
HILL=pickle.load(open(PK,'rb')); up=lambda: bpy.context.view_layer.update(); K.start(W,H,N,threads=3,**leap.START); S=leap.build(); S['page']=leap; print('leap 짓기',round(time.time()-t0),flush=True)
for t in TT: leap.pose(S,t); up(); L=K.shoot(); r=leap.post(S,L,t); LEAP[t]=dict(rgb=r,a=S['al'].copy()); print('leap',t,round(L['sec']),round(time.time()-t0),flush=True)
a=cv2.imread(Y+'/deck/media/p05.webp').astype('f4'); f=cv2.imread(Y+'/deck/media/p05-f.webp',cv2.IMREAD_UNCHANGED).astype('f4'); kk=a.shape[1]/1280; f=cv2.resize(f,(round(632*kk),round(498*kk)),interpolation=cv2.INTER_AREA); al=f[...,3:]/255; y0=a.shape[0]-f.shape[0]; ref=a.copy(); ref[y0:,:f.shape[1]]=a[y0:,:f.shape[1]]*(1-al)+f[...,:3]; ref2=cv2.resize(ref,(W,H),interpolation=cv2.INTER_AREA).clip(0,255).astype('u1'); I=[put(ref2,'p05 + p05-f')]
for t in TT: L=T.mix(t,dict(hill=dict(rgb=HILL[t],a=None),leap=LEAP[t])); I.append(put((np.clip(K.finish(L.astype('f4'),**LK),0,1)*255).astype('u1')[...,::-1],f'{t:.2f}'))
I+=[np.zeros_like(I[0])]*(-len(I)%3); cv2.imwrite(Y+'/look/r3-t06-05.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,93]); print('CHECKDONE',flush=True)
