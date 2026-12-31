"""t07 앞 절반(6장 쪽)의 확인: 도는 날개가 금빛으로 남고 둘레는 새 바다빛인지 → look/r3-t07-out.jpg"""
import sys, os, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06',Y+'/scenes/p07',Y+'/scenes/t07']
import numpy as np, cv2, bpy, k26 as K, p06 as P; t0=time.time(); K.start(480,270,6,threads=2,**{**getattr(P,'START',{}),'bounces':4}); S=P.build(); S['page']=P; import t07 as T; up=bpy.context.view_layer.update; I=[]; print('짓기',round(time.time()-t0),flush=True)
for t in (0.,.20,.40,.60,.80,.95): T.out_pose(S,t); up(); L=K.shoot(); rgb=T.out_post(S,L,t); b=(np.clip(K.finish(rgb.astype('f4'),**P.LOOK),0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(b,f'{t:.2f}',(5,14),0,.42,(0,255,255),1); I.append(b); print(t,round(L['sec']),round(time.time()-t0),flush=True); cv2.imwrite(Y+'/look/r3-t07-out.jpg',np.vstack([np.hstack((I+[np.zeros_like(b)]*(-len(I)%3))[i:i+3]) for i in range(0,len(I),3)]),[1,93])
print('OUTSDONE',flush=True)
