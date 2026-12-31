"""이어 붙인 그림을 그대로 본다(겹치기 전): seefr.py <폴더의 전체 자리> <이름-번호 …> → look/r3-t06.jpg"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06',Y+'/scenes/t06']
import numpy as np, cv2, k26 as K, p06 as P; D=sys.argv[1]; R=[]
for n in sys.argv[2:]:
    q=np.load(f'{D}/{n}.npz')['rgb'].astype('f4'); q=cv2.resize(q,(640,360),interpolation=cv2.INTER_AREA); c=(np.clip(K.finish(q,**P.LOOK),0,1)*255).astype('u1')[...,::-1].copy(); cv2.putText(c,n,(10,20),0,.5,(255,255,255),1); R.append(c)
R+=[np.zeros_like(R[0])]*(-len(R)%3); cv2.imwrite(Y+'/look/r3-t06.jpg',np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,90])
