"""frames.py <영화> <초,초,...> <나올 그림> [폭] [열]: 영화에서 몇 장을 뽑아 한 장에"""
import sys, cv2, numpy as np; f,ts,out=sys.argv[1:4]; w=int(sys.argv[4]) if len(sys.argv)>4 else 960; c=int(sys.argv[5]) if len(sys.argv)>5 else 2; v=cv2.VideoCapture(f); fps=v.get(5); I=[]
for t in map(float,ts.split(',')):
    v.set(cv2.CAP_PROP_POS_FRAMES,round(t*fps)); ok,b=v.read()
    if not ok: print('없음',t); continue
    b=cv2.resize(b,(w,round(b.shape[0]*w/b.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(b,f'{t:.2f}',(6,18),0,.55,(0,255,255),1); I.append(b)
I+= [np.zeros_like(I[0])]*(-len(I)%c); cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,92]); print(fps,len(I))
