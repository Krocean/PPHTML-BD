"""peek.py <shot> <장 번호들> : 이어 놓은 장(fr/*.npz)을 바로 본다 -> look/t07-peek.jpg"""
import sys, numpy as np, cv2, glob; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0]=[Y+'k']; n=sys.argv[1]; ks=[int(x) for x in sys.argv[3:]]; T=sys.argv[2]; import k26 as K
D=glob.glob(f'{Y}film/{T}-480-*/fr')[0]; g=[]
for k in ks: d=np.load(f'{D}/{n}-{k:05d}.npz'); im=K.finish(d['rgb'].astype(np.float32),ev=0.,bloom=.12,vignette=.25); im=np.uint8(np.clip(im,0,1)*255+.5) if im.dtype!=np.uint8 else im; im=im[...,::-1] if im.ndim==3 else im; g.append(cv2.putText(np.ascontiguousarray(im),f'{k/15:.2f}',(6,18),0,.5,(255,255,255),1))
c=4
while len(g)%c: g.append(np.zeros_like(g[0]))
cv2.imwrite(Y+'look/t07-peek.jpg',np.vstack([np.hstack(g[j:j+c]) for j in range(0,len(g),c)]),[1,90])
