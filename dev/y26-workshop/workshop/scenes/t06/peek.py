"""peek.py 장번호[,…] [-|한 장 크게] : 이어 놓은 장(fr/*.npz)을 t06.mix 로 겹쳐 바로 본다 → look/t06-peek.jpg"""
import sys, os, glob; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/scenes/t06']
import numpy as np, cv2, k26 as K, t06 as X, yard, p05, p06, film as FL
D=sorted(glob.glob(f'{Y}/film/t06-480-*/fr'))[0]; g=[]; LK=FL._looks(vars(X)); T=X.SHOTS
for k in [int(q) for q in sys.argv[1].split(',')]:
    t=k/15; G={}
    for n in T:
        a,b=T[n]['t']; f=f'{D}/{n}-{k:05d}.npz'
        if a-1e-6<=t<=b+1e-6 and os.path.exists(f): d=np.load(f); G[n]=dict(rgb=d['rgb'].astype(np.float32),a=d['a'].astype(np.float32)/(255. if d['a'].dtype==np.uint8 else 1.) if 'a' in d.files else np.ones(d['rgb'].shape[:2],np.float32))
    if not G: print(k,'없음'); continue
    im=K.finish(X.mix(t,G),**X.look(t,LK)); im=np.uint8(np.clip(im,0,1)*255+.5) if im.dtype!=np.uint8 else im; g.append(cv2.putText(np.ascontiguousarray(im[...,::-1]),f'{t:.3f} '+'+'.join(G),(6,18),0,.45,(255,255,255),1,cv2.LINE_AA))
c=min(3,len(g)); g+=[np.zeros_like(g[0])]*(-len(g)%c); cv2.imwrite(Y+'/look/t06-peek.jpg',np.vstack([np.hstack(g[j:j+c]) for j in range(0,len(g),c)]),[1,90])
