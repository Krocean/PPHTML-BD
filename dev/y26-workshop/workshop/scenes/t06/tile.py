"""tile.py 장번호,… [가로칸] : look/t06.mp4 에서 고른 장 → look/t06-peek.jpg"""
import sys, cv2, numpy as np
Y='/tmp/claude-0/s/062179889096/scratchpad/y26/look/'; c=cv2.VideoCapture(Y+'t06.mp4'); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
P=[]; n=int(sys.argv[2]) if len(sys.argv)>2 else 3
for k in [int(q) for q in sys.argv[1].split(',')]: f=F[k].copy(); cv2.putText(f,f'{k/15:.2f}',(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); P.append(f)
P+=[np.zeros_like(P[0])]*(-len(P)%n); cv2.imwrite(Y+'t06-peek.jpg',np.vstack([np.hstack(P[i:i+n]) for i in range(0,len(P),n)]),[1,90])
