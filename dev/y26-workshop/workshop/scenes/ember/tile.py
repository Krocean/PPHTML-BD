"""tile.py 이름 초[,초…] → look/<이름>-check.jpg : 끝난 불씨 그림에서 고른 장면들"""
import sys, cv2, numpy as np; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; n=sys.argv[1]; C=[]
for t in sys.argv[2].split(','): i=round(float(t)*30); f=cv2.imread(f'{Y}/film/ember/{n}/{i:04d}.png'); q=f[:, :f.shape[1]//2].copy(); cv2.putText(q,t,(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); C.append(q)
c=4; C+=[np.zeros_like(C[0])]*(-len(C)%c); cv2.imwrite(f'{Y}/look/{n}-check.jpg', np.concatenate([np.concatenate(C[k:k+c],1) for k in range(0,len(C),c)]),[1,88])
