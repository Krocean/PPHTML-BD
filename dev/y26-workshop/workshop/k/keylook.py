"""keylook: 굽는 중인 마지막 화질 열쇠 그림을 다듬어(post 없이) 실물 크기로 본다.  P k/keylook.py <keys 폴더> name-0003 [name-0010 ...] [--crop x,y,w,h] --out look/x.jpg"""
import sys, argparse, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y+d) for d in ('/k','/assets','/scenes')]
import k26 as K
a=argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('names',nargs='+'); a.add_argument('--crop'); a.add_argument('--ev',type=float,default=0.); a.add_argument('--w',type=int,default=0); a.add_argument('--cols',type=int,default=2); a.add_argument('--out',required=True); a=a.parse_args()
C=[]
for n in a.names:
    z=np.load(f'{a.dir}/{n}.npz'); im=np.clip(K.finish(z['rgb'].astype(np.float32),ev=a.ev),0,1); im=(im[...,::-1]*255).round().astype(np.uint8)
    if a.crop: x,y,w,h=map(int,a.crop.split(',')); im=im[y:y+h,x:x+w]
    if a.w: im=cv2.resize(im,(a.w,round(im.shape[0]*a.w/im.shape[1])),interpolation=cv2.INTER_AREA)
    im=im.copy(); cv2.putText(im,n,(10,26),0,.7,(0,255,255),1,cv2.LINE_AA); C.append(im)
while len(C)%a.cols: C.append(np.zeros_like(C[0]))
cv2.imwrite(a.out,np.vstack([np.hstack(C[i:i+a.cols]) for i in range(0,len(C),a.cols)]),[1,92])
