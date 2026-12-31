import cv2, sys, numpy as np
D=sys.argv[1]; out=sys.argv[2]; T=[float(q) for q in sys.argv[3].split(',')]; names=sys.argv[4].split(','); R=[]
for n in names:
    c=cv2.VideoCapture(f'{D}/{n}.mp4'); fr=[]; ts=[]
    while True:
        t=c.get(cv2.CAP_PROP_POS_MSEC)/1000; ok,f=c.read()
        if not ok: break
        ts.append(t); fr.append(cv2.resize(f[96:672],(256,144),interpolation=cv2.INTER_AREA))
    row=[]
    for t in T:
        i=int(np.argmin(np.abs(np.array(ts)-t))) if ts else 0; q=fr[i].copy() if fr else np.zeros((144,256,3),np.uint8); cv2.putText(q,f'{n} {ts[i] if ts else 0:.2f}',(4,140),0,.42,(0,255,255),1,cv2.LINE_AA); row.append(q)
    R.append(np.hstack(row))
cv2.imwrite(out,np.vstack(R),[1,88])
