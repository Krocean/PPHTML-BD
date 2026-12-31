# lively.py film out.jpg [step] : a sheet of the film with the share of moving pictures of every step
import sys,subprocess,numpy as np,cv2
f,out=sys.argv[1:3]; step=float(sys.argv[3]) if len(sys.argv)>3 else 3
c=cv2.VideoCapture(f); fps=c.get(5) or 10; cells=[]; prev=None; k=0; mv=[]; big=None; t0=0
while True:
    ok,im=c.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(im,(320,180)),cv2.COLOR_BGR2GRAY).astype(np.int16)
    if prev is not None: mv.append(float((np.abs(g-prev)>6).mean()))
    prev=g; t=c.get(0)/1000
    if big is None: big=cv2.resize(im,(192,108)); t0=t
    if t-t0>=step:
        a=np.array(mv) if mv else np.zeros(1); s=f'{t0:.0f}s {100*(a>.002).mean():.0f}%'
        cv2.rectangle(big,(0,0),(92,15),(0,0,0),-1); cv2.putText(big,s,(2,11),cv2.FONT_HERSHEY_SIMPLEX,.4,(120,255,255) if (a>.002).mean()>.3 else (90,90,255),1,cv2.LINE_AA); cells.append(big); big=None; mv=[]
cols=10; rows=(len(cells)+cols-1)//cols; W=np.zeros((rows*108,cols*192,3),np.uint8)
for i,x in enumerate(cells): W[i//cols*108:i//cols*108+108,i%cols*192:i%cols*192+192]=x
cv2.imwrite(out,W,[1,82]); print(len(cells),'cells',fps,'fps')
