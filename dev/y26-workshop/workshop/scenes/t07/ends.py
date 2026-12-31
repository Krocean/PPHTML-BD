"""6→7 의 처음·끝 그림을 두 장면의 쉬는 그림과 견준다 → look/t07-ends.jpg (왼쪽 쉬는 그림 | 넘김 | 차이 x4)"""
import cv2, numpy as np; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/look/'; R=[]
for a,b,n in (('p06-480.jpg','t07-out-0.00.jpg','6장과 처음'),('p07-480.jpg','t07-in-2.40.jpg','7장과 끝')):
    p,q=[cv2.imread(Y+x) for x in (a,b)]; g=lambda i: cv2.GaussianBlur(i,(0,0),2).astype(float); d=g(q)-g(p); A,B=[cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32) for i in (p,q)]; s,_=cv2.phaseCorrelate(A,B,cv2.createHanningWindow((A.shape[1],A.shape[0]),cv2.CV_32F))
    print(n,'밝기',round(p.mean(),1),round(q.mean(),1),'파랑·초록·빨강 차이',d.mean((0,1)).round(2),'흐린 뒤 평균 차이',round(np.abs(d).mean(),2),'p99',round(np.percentile(np.abs(d),99),1),'밀림(px, 480폭)',np.round(s,3))
    R.append(np.hstack([p,q,np.clip(np.abs(d)*4,0,255).astype(np.uint8)]))
cv2.imwrite(Y+'t07-ends.jpg',np.vstack(R),[1,92])
