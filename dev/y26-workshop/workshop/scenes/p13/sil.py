"""양의 실루엣만 빠르게: 자세와 돌린 각마다 검은 그림자"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path.insert(0, Y+'/assets')
import numpy as np, cv2, animals as A
def draw(p, yaw, s=230, sz=300):
    v=np.asarray(p['v'],float); f=np.asarray(p['f'])[:, :3] if np.asarray(p['f']).shape[1]==3 else np.asarray(p['f']); a=np.radians(yaw); c,sn=np.cos(a),np.sin(a)
    # 앞 = +x. yaw 90 = 화면 오른쪽을 본다, 0 = 우리 쪽, 180 = 등을 보인다
    X=v[:,0]*np.sin(a)+v[:,1]*np.cos(a); Z=v[:,2]; q=np.stack([sz/2+X*s, sz-18-Z*s],1); im=np.full((sz,sz),235,np.uint8)
    for t in (q[f]*16).round().astype(np.int32): cv2.fillConvexPoly(im,t,20,cv2.LINE_AA,4)
    return cv2.putText(im,f'{yaw}',(6,18),0,.5,90,1,cv2.LINE_AA)
l=A.lamb(.1,'stand'); print({k: getattr(x,'shape',type(x).__name__) for k,x in l.items()}, np.unique(l['part'],return_counts=True), 'top', l['v'][:,2].max(), 'x', l['v'][:,0].min(), l['v'][:,0].max())
R=[np.hstack([draw(A.lamb(.1,'stand',neck=n,head=h),y) for y in (-50,30,70,95,115,135,155)]) for n,h in ((0,0),(.35,.25))]
R.append(np.hstack([draw(A.lamb(u,'hop'),95) for u in (.0,.15,.3,.45,.6,.75,.9)]))
cv2.imwrite(Y+'/look/lamb-sil.jpg',np.vstack(R))
