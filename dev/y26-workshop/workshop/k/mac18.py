"""mac18: 맥에서 찍은 넘김 영화를 .25초마다 한 줄로.  P k/mac18.py out.jpg a-3 a-4 … [--from 0.8 --step .25 --n 12 --w 300]"""
import sys, cv2, numpy as np; a=sys.argv[1:]; opt=lambda k,d: type(d)(a[a.index(k)+1]) if k in a else d
D='/home/user/PPHTML-BD/dev/y26-check/out/macos-15-log18/'; f0,st,n,w=opt('--from',.8),opt('--step',.25),opt('--n',12),opt('--w',300); cols=opt('--cols',n); names=[x for x in a[1:] if x[0] in 'abc' and '-' in x and not x.startswith('--')]
R=[]
for b in names:
    c=cv2.VideoCapture(D+b+'.mp4'); fps=c.get(5); L=[]; fr=[]
    while True:
        ok,x=c.read()
        if not ok: break
        fr.append(x)
    for i in range(n):
        t=f0+i*st; k=min(len(fr)-1,int(round(t*fps))); x=fr[k]; h=x.shape[0]; x=x[60:60+360] if h==480 else x; y=cv2.resize(x,(w,int(w*x.shape[0]/x.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(y,f'{b} {t:.2f}',(4,14),0,.45,(0,0,0),3); cv2.putText(y,f'{b} {t:.2f}',(4,14),0,.45,(255,255,255),1); L.append(y)
    for i in range(0,n,cols): 
        r=L[i:i+cols]; r+= [r[0]*0]*(cols-len(r)); R.append(np.hstack(r))
cv2.imwrite(a[0],np.vstack(R),[1,88]); print(a[0],np.vstack(R).shape)
