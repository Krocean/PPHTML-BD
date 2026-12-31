"""저장된 빛(film/p04-light.npz)에 후처리만 다시 입힌 빠른 확인: python purple.py [가로] [이름] [HK=..] [CK=..] -> look/p04-<이름>.jpg"""
import sys, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p04']
import numpy as np, cv2, k26 as K, p04, bpy
w=int(sys.argv[1]) if len(sys.argv)>1 else 1280; nm=sys.argv[2] if len(sys.argv)>2 else 'purple'
for a in sys.argv[3:]: k,v=a.split('='); setattr(p04,k,float(v))
t0=time.time(); h=w*9//16; K.start(w,h,1,threads=2); P=p04.crowd_points(); _,_,E=p04.people_mesh(P); S=dict(lights=p04._lights(E)); p04.pose(S,0.); D=np.load(Y+'/film/p04-light.npz'); L=dict(rgb=cv2.resize(D['rgb'].astype('f4'),(w,h),interpolation=cv2.INTER_AREA),a=cv2.resize(D['a'].astype('f4'),(w,h),interpolation=cv2.INTER_AREA),z=cv2.resize(D['z'].astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST))
o=p04.post(S,L,0.); im=K.finish(o.astype('f4'),**p04.LOOK); K.save(im,f'{Y}/look/p04-{nm}.jpg'); print(round(time.time()-t0,1),'s')
c=im[int(.765*h):int(.99*h),int(.37*w):]; hsv=cv2.cvtColor(np.clip(c,0,1).astype('f4'),cv2.COLOR_RGB2HSV); H,Sx,V=hsv[...,0],hsv[...,1],hsv[...,2]; m=V>.22; W=V*m; q=lambda a,b:float((W*((H>=a)&(H<b)&(Sx>.25))).sum()/W.sum()*100); print('사람들 자리의 빛: 보라(250~310) %.0f%%  분홍(310~345) %.0f%%  빨강·주황(345~50) %.0f%%  흰빛(채도 낮음) %.0f%%  파랑(200~250) %.0f%%'%(q(250,310),q(310,345),q(345,361)+q(0,50),float((W*(Sx<=.25)).sum()/W.sum()*100),q(200,250)))

g=np.clip(c,0,1).astype('f4'); b=cv2.GaussianBlur(g,(0,0),6*w/1280); hs=cv2.cvtColor(b,cv2.COLOR_RGB2HSV); ok=(hs[...,2]>.12)&(hs[...,1]>.3); print('번진 빛의 색상각 가운데값 %.0f도 (목표 #7A35D8 = 265도), 가장 흔한 색 #%02X%02X%02X'%(np.median(hs[...,0][ok]),*[int(255*v) for v in np.median(b[ok],0)]))
if w>=2000: y0,x0=int(.76*h),int(.40*w); cv2.imwrite(f'{Y}/look/p04-{nm}-z.jpg',(np.clip(im[y0:y0+340,x0:x0+860],0,1)*255).astype('u1')[...,::-1],[1,92])
