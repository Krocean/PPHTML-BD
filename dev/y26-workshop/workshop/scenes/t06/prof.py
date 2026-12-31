"""마지막 화질에서 한 장을 잇는 데 드는 CPU 초(그림은 480 열쇠를 키워 쓴다)"""
import sys, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p06',Y+'/scenes/t06',Y+'/scenes/p05',Y+'/scenes/t04']
import t06 as X, k26 as K, film as FL, numpy as np, cv2, bpy, p06, p05, yard
W,H=(int(sys.argv[1]) if len(sys.argv)>1 else 1600),0; H=W*9//16; K.start(W,H,1,threads=2); D=Y+'/film/t06-480-6-15/keys/'; R=lambda q: cv2.resize(q.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)
def clock(n,f,*a,**k): c=time.process_time(); w=time.time(); r=f(*a,**k); print(f'{n:28s} cpu {time.process_time()-c:6.2f}  벽 {time.time()-w:6.2f}',flush=True); return r
d=dict(np.load(D+'yard-0002.npz')); L=dict(rgb=R(d['rgb']),z=R(d['z']),a=R(d['a']),sec=0.)
for t in (.2,.6): K.camera(**X.way.place(X.way.cam(t))); clock(f'하늘 {t}',X.sky,W,H,t); out=clock(f'조선소 후처리 {t}',X.yard_post,{},L,t)
K.camera(**X.way.place(X.way.cam(1.1))); clock('조선소 후처리 1.1',X.yard_post,{},L,1.1)
m=R((d['m'][...,:2]+d['m'][...,2:])*.5)*W/480; clock('흐림',X.blur.smear,out,m,.3,a=L['a'],z=L['z']); clock('흐림 둘째',X.blur.smear,out,m,.3,a=L['a'],z=L['z'])
clock('철망 .2',X.fence,out,.2); clock('기둥·겹치기 1.36',X.mix,1.36,dict(dive=dict(rgb=out,a=L['a']),hull=dict(rgb=out,a=L['a'])))
S=dict(page=p06); K.camera(**X.way.place(X.way.cam(1.5))); clock('6장 후처리 1.5',lambda: X.streaks(p06.post(S,dict(L),1.5-X.DUR),np.minimum(L['z'],3000.).astype('f4'),1.5)) if True else 0
clock('마감',K.finish,out,**X.look(.6,FL._looks(vars(X))))
