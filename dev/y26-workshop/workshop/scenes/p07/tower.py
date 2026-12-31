"""조명탑을 옮긴 모습을 이미 그린 빛(film/p07-light.npz) 위에서 미리 본다: tower.py bx by [bx by …]"""
import sys, os, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']
import numpy as np, cv2, k26 as K, crowd, p07, bpy
D=np.load(Y+'/film/p07-light.npz'); w,h=1280,720; rgb=cv2.resize(D['rgb'].astype('f4'),(w,h),interpolation=cv2.INTER_AREA); z=cv2.resize(D['z'].astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST); K.start(w,h,1,threads=1); K.camera(**p07.CAM); bpy.context.view_layer.update(); far=(z>280).astype('f4'); far=cv2.GaussianBlur(far,(0,0),.7)[...,None]
old=np.load(Y+'/scenes/p07/crowd.npz')['im'].astype('f4'); x0,y0,_,_=crowd.BG; c=lambda im: im[-y0:-y0+h,-x0:-x0+w]; print('본디와 차이', float(np.abs(cv2.GaussianBlur(c(old),(0,0),1.)-rgb)[(z>280)].mean()))
C=[]; A=[float(q) for q in sys.argv[1:]]; T0=crowd.TOWERS
for i in range(0,len(A),2):
    crowd.TOWERS=((A[i],A[i+1],*T0[0][2:]),T0[1]); im=crowd.paint(p07.HOR); d=cv2.GaussianBlur(c(im),(0,0),1.5)-cv2.GaussianBlur(c(old),(0,0),1.5); L=dict(rgb=np.maximum(rgb+d*far,0),z=z); p07.RAY=(A[i],A[i+1]); o=K.finish(p07.post(None,L,0.),**p07.LOOK); b=(np.clip(o,0,1)*255).astype('u1')[...,::-1].copy(); cv2.rectangle(b,(44,22),(132,80),(0,255,255),1); C.append(b[:430,:860])
cv2.imwrite(Y+'/look/p07-tower.jpg',np.vstack(C),[1,90])
