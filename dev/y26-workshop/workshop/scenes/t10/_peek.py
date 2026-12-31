"""구운 장을 바로 본다:  P _peek.py 폴더 장번호,장번호 [열 수] -> scenes/t10/_peek.jpg"""
import sys, os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/t10',Y+'/scenes/t11']
import numpy as np, cv2, k26 as K, film as FL, t10 as T, tween as TW
LK=FL._looks(vars(T)); C=[]; D=sys.argv[1]; fps=float(sys.argv[4]) if len(sys.argv)>4 else 15
for i in [int(x) for x in sys.argv[2].split(',')]:
    G={}
    for n in T.SHOTS:
        f=f'{D}/fr/{n}-{i:05d}.npz'
        if os.path.exists(f): d=np.load(f); G[n]=dict(rgb=d['rgb'].astype(np.float32),a=d['a'].astype(np.float32)/255)
    if not G: continue
    t=i/fps; im=TW.fxaa(K.finish(T.mix(t,G).astype(np.float32),**T.look(t,LK))); b=(np.clip(im,0,1)[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(b,f'{t:.2f}',(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); C.append(b)
c=int(sys.argv[3]) if len(sys.argv)>3 else 3; C+=[C[0]*0]*(-len(C)%c); cv2.imwrite(Y+'/scenes/t10/_peek.jpg',np.concatenate([np.concatenate(C[j:j+c],1) for j in range(0,len(C),c)]),[1,90]); print('ok',len(C))
