"""t07 앞 절반을 영화와 똑같은 순서(날개를 뺀 배경 'clean' 을 먼저)로 확인한다 → look/r3-t07-start.jpg"""
import sys, os, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06',Y+'/scenes/p07',Y+'/scenes/t07']
import numpy as np, cv2, bpy, k26 as K, p06 as P; t0=time.time(); K.start(480,270,5,threads=3,**{**getattr(P,'START',{}),'bounces':4}); S=P.build(); S['page']=P; import t07 as T; up=bpy.context.view_layer.update; I=[]; kids=[o for o in S['spin'].children_recursive]; keep=[o.visible_camera for o in kids]; C={}; T._back=lambda t,shape: C.get(round(t,3)); print('짓기',round(time.time()-t0),flush=True)
for t in (0.,.12,.20):
    T.out_pose(S,t); bpy.context.view_layer.update()
    if t<T.TK-1e-4: [setattr(o,'visible_camera',False) for o in kids]; L=K.shoot(); C[round(t,3)]=(L['rgb'].astype('f4'),np.minimum(L['z'].astype('f4'),6e4)); [setattr(o,'visible_camera',v) for o,v in zip(kids,keep)]
    L=K.shoot(); np.savez(f'{Y}/scenes/t07/out3-{t:.2f}.npz',rgb=L['rgb'],z=L['z'],crgb=C.get(round(t,3),(0,0))[0],cz=C.get(round(t,3),(0,0))[1]); rgb=T.out_post(S,L,t); b=(np.clip(K.finish(rgb.astype('f4'),**P.LOOK),0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(b,f'{t:.2f}',(5,14),0,.42,(0,255,255),1); I.append(b); print(t,round(L['sec']),round(time.time()-t0),flush=True); cv2.imwrite(Y+'/look/r3-t07-start.jpg',np.vstack([np.hstack((I+[np.zeros_like(b)]*(-len(I)%3))[i:i+3]) for i in range(0,len(I),3)]),[1,93])
print('STARTDONE',flush=True)
