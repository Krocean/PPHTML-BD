"""emball: 그림자극 열두 편의 웹 벌과 윈도우 벌의 화질(PSNR)과 크기"""
import sys, os; sys.path.insert(0,'/tmp/claude-0/s/062179889096/scratchpad/y26/tools'); import cv2, numpy as np, ember as E
for n in ([int(x) for x in sys.argv[1:]] or E.ORDER):
    pics=[p for _,f,_ in E.plan(n) for p in f]; S={cv2.imread(str(f[0])).shape[1::-1] for _,f,_ in E.plan(n) if f}; w,h=max(S); idx=set(range(5,len(pics),max(1,len(pics)//16))); src={i:E.fit(pics[i],w,h) for i in idx}; t=[]
    for f in (E.OUT/f'e{n:02d}.mp4', E.OUT/'win'/f'e{n:02d}.mp4'):
        if not f.exists(): t.append('없음'); continue
        c=cv2.VideoCapture(str(f)); q=[]; i=0
        while True:
            ok,x=c.read()
            if not ok: break
            if i in src: q.append(10*np.log10(65025/max(((x.astype(np.float32)-src[i])**2).mean(),1e-6)))
            i+=1
        t.append(f'{f.stat().st_size//1024:4d} KB {i:3d}장 {np.mean(q):.1f}/{np.min(q):.1f}')
    print(f'{n:2d}  웹 {t[0]}   윈도우 {t[1]}',flush=True)
