import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p05',Y+'/scenes/t06']
import numpy as np, cv2, t06 as T
z=np.zeros((720,1280,3),'f4'); o=np.ones((720,1280,3),'f4'); a0=T.fence(z,0.); a1=T.fence(o,0.); al=(1-(a1-a0).mean(2)).astype('f4'); f=cv2.imread(Y+'/deck/media/p05-f.webp',-1); f=cv2.resize(f,(632,498),interpolation=cv2.INTER_AREA).astype('f4'); fa=f[...,3]/255
R=cv2.matchTemplate(al,fa,cv2.TM_CCORR_NORMED); _,m,_,p=cv2.minMaxLoc(R); print('맞는 자리',p,'닮음',round(m,4)); x,y=p; d=np.abs(al[y:y+498,x:x+632]-fa); print('알파 차이 평균',d.mean().round(4),'p99',np.percentile(d,99).round(3)); np.save('/dev/shm/_fence_pos.npy',np.array(p))
