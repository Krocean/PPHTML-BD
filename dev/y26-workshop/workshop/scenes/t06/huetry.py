"""이미 이어 붙인 넘김 6의 그림(선형 rgb)에 색 나누기를 씌워 본다: huetry.py <폴더> <이름-번호 …> [--k .7] → look/r3-t06.jpg"""
import sys, os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06',Y+'/scenes/t06']
import numpy as np, cv2, k26 as K, p06 as P, yard
K_=float(sys.argv[sys.argv.index('--k')+1]) if '--k' in sys.argv else .7; A=[a for a in sys.argv[1:] if a[:2]!='--' and not a.replace('.','').isdigit()]; D=A[0]; R=[]
for n in A[1:]:
    q=np.load(f'{Y}/film/{D}/fr/{n}.npz')['rgb'].astype('f4'); q=cv2.resize(q,(640,360),interpolation=cv2.INTER_AREA); LK=getattr(yard,'LOOK',P.LOOK) if n[:4] in ('land','yard','dive') else P.LOOK; f=lambda v: (np.clip(K.finish(v.astype('f4'),**LK),0,1)*255).astype('u1')[...,::-1]; c=[f(q),f(P.sea(q,None,K_)),f(P.sea(q,None,min(K_*1.4,1.)))]; c[0]=c[0].copy(); cv2.putText(c[0],n,(10,20),0,.5,(255,255,255),1); R.append(np.hstack(c))
cv2.imwrite(Y+'/look/r3-t06.jpg',np.vstack(R),[1,90])
