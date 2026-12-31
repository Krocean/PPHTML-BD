# flash.py films… : moments (< 2.5 s) when the picture is one flat colour between two pictures of the show
import sys,cv2,numpy as np
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f); L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        t=c.get(0)/1000; g=im[16:-26,16:-16].astype(np.float32); L.append((t,float(g.mean()),float(g.std())))
    out=[]; i=0
    while i<len(L):
        if L[i][2]<7:
            j=i
            while j+1<len(L) and L[j+1][2]<7: j+=1
            d=L[j][0]-L[i][0]+.07
            if d<2.5 and L[i][0]>16: out.append(f"{L[i][0]:.1f}s {'white' if L[i][1]>200 else 'black' if L[i][1]<14 else 'grey'} {d:.2f}")
            i=j+1
        else: i+=1
    print(f.split('/out/')[-1],'|',', '.join(out) or 'none')
