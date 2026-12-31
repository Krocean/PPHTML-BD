"""말이 화면의 어디에 얼마나 크게 오는지 숫자로 본다(그리지 않는다)"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p01',Y+'/scenes/p02',Y+'/scenes/t02']
import t02 as T, numpy as np, animals as A, p01 as P, film as FL, cv2
S=[]
for t in (.3,.46,.54,.62,.7,.8,.9,1.0,1.06,1.1,1.14):
    k=FL.rush(t,.30,T.HIT+.02,2.2); C=np.array([-1.2-.5*k,-33.5+4.2*k,2.3+.7*k]); L=np.array([.35-2.0*k,0,6.05-.55*k]); f=640*(25.5-1.5*k)/36
    w=L-C; w/=np.linalg.norm(w); r=np.cross(w,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,w)
    ph=float(np.interp(t,[0,.26,.54,.90,1.26],[.0,.10,.34,.52,.74])); h=A.horse(ph,'leap'); v=T.leap(t)(h['v']); d=v-C; z=d@w; ok=z>.3; x=320+f*(d@r)/np.maximum(z,.3); y=180-f*(d@u)/np.maximum(z,.3)
    q=np.stack([x,y],1); im=np.full((360,640),30,np.uint8); th=np.linspace(0,2*np.pi,90)
    for R in (P.R,P.R-P.SW):
        c=np.stack([P.CX0+R*np.cos(th),0*th-1.3,P.R+R*np.sin(th)],1)-C; zz=c@w; cv2.polylines(im,[np.stack([320+f*(c@r)/zz,180-f*(c@u)/zz],1).astype(np.int32)],True,120,1,cv2.LINE_AA)
    F=h['f']; m=ok[F].all(1); F=F[m]; o=np.argsort(-z[F].mean(1)); n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); g=(70+170*np.abs(n@-w)).astype(int)
    for i in o: cv2.fillConvexPoly(im,np.clip(q[F[i]],-5000,5000).astype(np.int32),int(g[i]))
    cv2.putText(im,f'{t:.2f}',(8,20),0,.6,255,1,cv2.LINE_AA); S.append(im)
    if ok.any(): print(t,'y',round(T.where(t)[1],1),'box x',int(2*x[ok].min()),int(2*x[ok].max()),'y',int(2*y[ok].min()),int(2*y[ok].max()),'near',round(float(z.min()),1),flush=True)
S+=[np.zeros_like(S[0])]*(-len(S)%4); cv2.imwrite(Y+'/look/t02-box.jpg',np.concatenate([np.concatenate(S[i:i+4],1) for i in range(0,len(S),4)]))
