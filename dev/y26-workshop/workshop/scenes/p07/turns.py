"""7장이 바뀐 뒤 두 넘김이 저절로 따라오는지: t08 의 앞(차오르는 공)과 t07 의 뒤(돌며 떨어져 멎는 공)를 480px 로. 그린 공의 빛(LIT)도 다시 맞춘다 → look/r3-turns8.jpg, look/r3-turns7.jpg"""
import sys, os, time, math; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07',Y+'/scenes/t09',Y+'/scenes/t08',Y+'/scenes/t07']
import numpy as np, cv2, bpy, k26 as K, p07 as P; t0=time.time(); N=int(sys.argv[1]) if len(sys.argv)>1 else 6
K.start(480,270,N,threads=2,**{**P.START,'bounces':4}); S=P.build(); S['page']=P; P.pose(S,0.); up=bpy.context.view_layer.update; up(); print('짓기',round(time.time()-t0),flush=True); LK={**P.LOOK}
def pic(rgb,tag): b=(np.clip(K.finish(rgb.astype('f4'),**LK),0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(b,tag,(5,14),0,.42,(0,255,255),1); return b
def sheet(n,I,c=3): I=I+[np.zeros_like(I[0])]*(-len(I)%c); cv2.imwrite(f'{Y}/look/r3-{n}.jpg',np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,93])
r=K.SC().render; L=K.shoot(480,270,12); np.savez(Y+'/scenes/t07/rest3.npz',rgb=L['rgb'],z=L['z']); rest=pic(P.post(S,L,0.),'rest p07'); print('쉬는 그림',round(time.time()-t0),flush=True); K.SC().cycles.samples=N
if '--no8' not in sys.argv:
    import t08 as T8; T8.drops(S); I=[rest]
    for t in (0.,.12,.22,.36,.55): T8.out_pose(S,t); up(); L=K.shoot(); I.append(pic(T8.out_post(S,L,t),f't08 {t:.2f}')); print('t08',t,round(L['sec']),round(time.time()-t0),flush=True); sheet('turns8',I)
    S['ball'].location=tuple(P.BALL); S['ball'].scale=(1,1,1); S['spin'].rotation_euler=(0,0,0)
    for k,p in S['base'].items(): S[k].matrix_basis=p
    P.pose(S,0.); up()
import t07 as T; T.in_build(S); I=[rest]; RAW=[]
for t in (1.25,1.55,1.72,1.86,1.95,2.05,2.2,2.4): T.in_pose(S,t); up(); L=K.shoot(); np.savez(f'{Y}/scenes/t07/r3-{t:.2f}.npz',rgb=L['rgb'],z=L['z']); I.append(pic(T.in_post(S,L,t),f't07 {t:.2f}')); print('t07',t,round(L['sec']),round(time.time()-t0),flush=True); sheet('turns7',I)
print('TURNSDONE',flush=True)
