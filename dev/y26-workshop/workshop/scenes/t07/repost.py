"""저장해 둔 빛(out3-*.npz)으로 t07 앞 절반의 끝손질만 다시 해 본다(그리지 않는다) → look/r3-t07-out3.jpg"""
import sys, glob; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06',Y+'/scenes/p07',Y+'/scenes/t07']
import numpy as np, cv2, bpy, k26 as K, p06 as P; K._room.done=1; K.start(480,270,1,threads=1); import t07 as T
E_=lambda n: (lambda o: (K.link(o),o)[1])(bpy.data.objects.new(n,None)); S=dict(page=P,spin=E_('spin'),me=E_('me'),prop=E_('prop'),arc=[K.light('POINT',p,e=e,name=f'arc{i}') for i,(p,e) in enumerate(P.ARC)]); S['prop'].location=tuple(P.AX); C={}; T._back=lambda t,shape: C.get(round(t,3)); I=[]
for f in sorted(glob.glob(Y+'/scenes/t07/out3-*.npz')):
    t=float(f[-8:-4]); d=np.load(f); T.out_pose(S,t); bpy.context.view_layer.update()
    if d['crgb'].ndim==3: C[round(t,3)]=(d['crgb'].astype('f4'),d['cz'].astype('f4'))
    r=T.out_post(S,dict(rgb=d['rgb'].astype('f4'),z=d['z'].astype('f4')),t); b=(np.clip(K.finish(r.astype('f4'),**P.LOOK),0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(b,f'{t:.2f}',(5,14),0,.42,(0,255,255),1); I.append(b)
cv2.imwrite(Y+'/look/r3-t07-out3.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,93]); print('REPOST',len(I))
