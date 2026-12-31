"""keysheet.py <film 폴더> <장면> out.jpg: 다 그린 열쇠 그림을 그대로 늘어놓는다(잇거나 흐리기 전)"""
import sys, glob, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0]=[Y+d for d in ('k','assets','scenes/p11','scenes/p12','scenes/t12')]
import k26 as K, importlib; d,n,out=sys.argv[1:4]; M=importlib.import_module('p12' if n!='out' else 'p11'); C=[]
for f in sorted(glob.glob(f'{Y}film/{d}/keys/{n}-*.npz')):
    q=np.load(f); im=(np.clip(K.finish(q['rgb'].astype(np.float32),**M.LOOK),0,1)[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(im,f[-8:-4],(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); C.append(im)
c=4; C+=[np.zeros_like(C[0])]*(-len(C)%c); cv2.imwrite(out,np.concatenate([np.concatenate(C[i:i+c],1) for i in range(0,len(C),c)]),[cv2.IMWRITE_JPEG_QUALITY,90]); print(len(C))
