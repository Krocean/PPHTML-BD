import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p05',Y+'/scenes/t06']
import numpy as np, cv2, t06 as T
z=np.zeros((720,1280,3),'f4'); o=np.ones((720,1280,3),'f4'); a0=T.fence(z,0.); a1=T.fence(o,0.); al=1-(a1-a0).mean(2); f=cv2.imread(Y+'/deck/media/p05-f.webp',cv2.IMREAD_UNCHANGED); f=cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA); fa=f[...,3]/255.
print('크기',f.shape,'알파 차이',np.abs(al-fa).mean().round(4),np.percentile(np.abs(al-fa),99).round(3)); s,_=cv2.phaseCorrelate(al.astype('f4'),fa.astype('f4')); print('밀림',np.round(s,3))
cv2.imwrite(Y+'/look/r3-fence.jpg',np.hstack([(al[90:720,:640]*255).astype('u1'),(fa[90:720,:640]*255).astype('u1'),(np.abs(al-fa)[90:720,:640]*255).astype('u1')]),[1,90])
