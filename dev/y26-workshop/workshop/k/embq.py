"""embq: 그림자극 영화의 화질 견주기. P k/embq.py N 파일… (원본 그림과의 PSNR, 그리고 한 곳을 크게)"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/062179889096/scratchpad/y26/tools'); import cv2, numpy as np, ember as E
n=int(sys.argv[1]); pics=[p for _,f,_ in E.plan(n) for p in f]; S={cv2.imread(str(f[0])).shape[1::-1] for _,f,_ in E.plan(n) if f}; w,h=max(S); idx=list(range(5,len(pics),max(1,len(pics)//24))); src={i:E.fit(pics[i],w,h) for i in idx}; out=[]
for f in sys.argv[2:]:
    c=cv2.VideoCapture(f); q=[]; i=0; keep={}
    while True:
        ok,x=c.read()
        if not ok: break
        if i in src: e=((x.astype(np.float32)-src[i])**2).mean(); q.append(10*np.log10(65025/max(e,1e-6))); keep[i]=x
        i+=1
    import os; print(f'{os.path.basename(f):16s} {os.path.getsize(f)//1024} KB  PSNR 평균 {np.mean(q):.2f} 가장 낮음 {np.min(q):.2f}'); out.append(keep)
j=idx[int(np.argmin([0]*len(idx)))+len(idx)//2]; W=min(w,640); H=min(h,430); x0=(w-W)//2; y0=(h-H)//2
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/embq.jpg',np.hstack([src[j][y0:y0+H,x0:x0+W]]+[k[j][y0:y0+H,x0:x0+W] for k in out]),[1,93])
