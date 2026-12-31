"""blurtest.py 열쇠이름… : 왼쪽 그린 그대로, 오른쪽 움직임 흐림 → look/t06-zoom.jpg"""
import sys, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/scenes/t06',Y+'/scenes/t04']
import numpy as np, cv2, blur
D=Y+'/film/t06-480-6-15/keys/'; R=[]
t=lambda q: np.uint8(np.clip(q.astype('f4')*1.1,0,1)**.45*255)[...,::-1].copy()
for n in sys.argv[1:]:
    d=dict(np.load(D+n+'.npz')); m=d['m'].astype('f4'); a=d['a'].astype('f4') if 'a' in d else np.ones(d['z'].shape,'f4'); z=d['z'].astype('f4'); c=time.time(); r,al=blur.smear(d['rgb'].astype('f4'),(m[...,:2]+m[...,2:])*.5,.15,a=a,z=z); print(n,'sec',round(time.time()-c,2)); sk=np.array([.22,.17,.30],'f4')
    R.append(np.hstack([t(d['rgb'].astype('f4')*1+sk*(1-a[...,None])),t(r+sk*(1-al[...,None]))]))
cv2.imwrite(Y+'/look/t06-zoom.jpg',np.vstack(R),[1,90])
