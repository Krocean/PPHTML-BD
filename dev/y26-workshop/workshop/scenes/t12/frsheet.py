"""frsheet.py <film 폴더> out.jpg 첫장 끝장 [칸]: 이어 붙이고 흐린 뒤의 진짜 영화 장들을 하나도 빼지 않고 늘어놓는다"""
import sys, os, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0]=[Y+d for d in ('k','assets','scenes/p11','scenes/p12','scenes/t12')]
import k26 as K, tween as TW, p11, p12; d,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); c=int(sys.argv[5]) if len(sys.argv)>5 else 4; C=[]
base=dict(ev=0., bloom=.1, thresh=1., bsize=1., vignette=.25, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.)
for i in range(a,b+1):
    im=None
    for n,M in (('back',p12),('in',p12),('out',p11)):
        f=f'{Y}film/{d}/fr/{n}-{i:05d}.npz'
        if os.path.exists(f): im=(np.clip(TW.fxaa(K.finish(np.load(f)['rgb'].astype(np.float32),**{**base,**M.LOOK})),0,1)[...,::-1]*255).astype(np.uint8).copy(); break
    if im is None: im=np.zeros((270,480,3),np.uint8)
    cv2.putText(im,f'{i}  {i/60:.3f}',(6,18),0,.5,(255,255,255),2,cv2.LINE_AA); cv2.putText(im,f'{i}  {i/60:.3f}',(6,18),0,.5,(40,40,220),1,cv2.LINE_AA); C.append(im)
C+=[np.zeros_like(C[0])]*(-len(C)%c); cv2.imwrite(out,np.concatenate([np.concatenate(C[i:i+c],1) for i in range(0,len(C),c)]),[cv2.IMWRITE_JPEG_QUALITY,90]); print(len(C))
