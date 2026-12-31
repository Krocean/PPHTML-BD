"""넘김 7 의 가운데(원반이 공이 되는 0.95~1.24초)를 480px 로: cross.py out | in | mix → look/r3-t07-cross.jpg"""
import sys, os, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06',Y+'/scenes/p07',Y+'/scenes/t07']
import numpy as np, cv2, bpy, k26 as K; t0=time.time(); W=sys.argv[1]; TT=(.96,1.04,1.10,1.16,1.22,1.30); O=Y+'/scenes/t07/cross-%s-%.2f.npy'
if W=='out':
    import p06 as P; K.start(480,270,6,threads=3,**{**getattr(P,'START',{}),'bounces':4}); S=P.build(); S['page']=P; import t07 as T; print('짓기',round(time.time()-t0),flush=True)
    for t in TT:
        if t<T.TB: T.out_pose(S,t); bpy.context.view_layer.update(); L=K.shoot(); np.save(O%('out',t),np.asarray(T.out_post(S,L,t)).astype('f4')); print('out',t,round(L['sec']),round(time.time()-t0),flush=True)
if W=='in':
    import p07 as P; K.start(480,270,6,threads=3,**{**getattr(P,'START',{}),'bounces':4}); S=P.build(); S['page']=P; import t07 as T; T.in_build(S); print('짓기',round(time.time()-t0),flush=True)
    for t in TT:
        if t>=T.TA: T.in_pose(S,t); bpy.context.view_layer.update(); L=K.shoot(); np.save(O%('in',t),np.asarray(T.in_post(S,L,t)).astype('f4')); print('in',t,round(L['sec']),round(time.time()-t0),flush=True)
if W=='mix':
    import p06, p07, t07 as T; I=[]
    for t in TT:
        G={n:dict(rgb=np.load(O%(n,t))) for n in ('out','in') if os.path.exists(O%(n,t))}; r=T.mix(t,G); u=float(np.clip((t-T.LOOKT[0])/(T.LOOKT[1]-T.LOOKT[0]),0,1)); f=lambda P: K.finish(r.astype('f4').copy(),**P.LOOK); b=(np.clip(f(p06)*(1-u)+f(p07)*u,0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(b,f'{t:.2f}',(5,14),0,.42,(0,255,255),1); I.append(b)
    cv2.imwrite(Y+'/look/r3-t07-cross.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,93])
print(W,'CROSSDONE',flush=True); os._exit(0)
