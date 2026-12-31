"""공만 작게 그려 본다(그물은 한 번만 짓고 빛을 바꿔 가며): balltry.py [폭 640] [표본 8] [변형 …] → look/r3-ball-<변형>.jpg, look/r3-ball.jpg"""
import sys, os, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']
import numpy as np, cv2, k26 as K, bpy, p07 as P
A=sys.argv[1:]; W=int(A[0]) if A else 640; N=int(A[1]) if len(A)>1 else 8; VS=A[2:] or ['a']; H=W*9//16; t0=time.time(); BOX=(100,96,610,560)
K.start(W,H,N,threads=2,**P.START); 
if '--full' not in VS: P.lawn=lambda S: [S.__setitem__(k,None) for k in ()]
S=P.build(); P.pose(S,0.); bpy.context.view_layer.update(); print('짓기',round(time.time()-t0,1),flush=True); r=K.SC().render; k=W/1280; x,y,w,h=BOX; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x/1280,(x+w)/1280,1-(y+h)/720,1-y/720; base={q:(S[q].data.energy,S[q].location.copy()) for q in ('key','rim','fill','front','red')}; out=[]
def size(l,v): (setattr(l.data,'shadow_soft_size',v) if l.data.type=='SPOT' else setattr(l.data,'size',v))
def vary(v):
    for q,(e,l) in base.items(): S[q].data.energy=e; S[q].location=l
    size(S['front'],1.3); size(S['key'],3.4)
    if v=='b': size(S['front'],7.); S['front'].data.energy*=1.0; S['fill'].data.energy*=1.5
    if v=='c': size(S['front'],9.); S['front'].location=(46,-52,62); K.aim(S['front'],(0,0,10)); S['front'].data.energy*=.95; S['fill'].data.energy*=1.6
    if v=='d': size(S['front'],9.); S['front'].location=(30,-58,66); K.aim(S['front'],(0,0,10)); S['front'].data.energy*=.85; S['fill'].data.energy*=1.2; S['rim'].data.energy*=1.6
for v in [q for q in VS if q[:2]!='--']:
    vary(v); bpy.context.view_layer.update(); L=K.shoot(); o=K.finish(L['rgb'],**{**P.LOOK,'vignette':0}); b=(np.clip(o,0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(b,v,(6,20),0,.6,(0,255,255),1); cv2.imwrite(f'{Y}/look/r3-ball-{v}.jpg',b,[1,94]); out.append(b); print(v,round(L['sec'],1),'s',b.shape,flush=True)
cv2.imwrite(Y+'/look/r3-ball.jpg',np.vstack([np.hstack(out[i:i+2]+[np.zeros_like(out[0])]*(2-len(out[i:i+2]))) for i in range(0,len(out),2)]),[1,93]); print('모두',round(time.time()-t0,1))
