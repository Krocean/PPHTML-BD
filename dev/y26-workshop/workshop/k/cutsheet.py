"""cutsheet: 다 오린 장면들을 따뜻한 빛에 비춘 것처럼 한 장에 모은다.  P k/cutsheet.py out.jpg 이름 이름 …  [--n 4]"""
import cv2,numpy as np,os,sys
Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; a=sys.argv[1:]; n=int(a[a.index('--n')+1]) if '--n' in a else 4; a=[x for i,x in enumerate(a) if x!='--n' and (i==0 or a[i-1]!='--n')]; out,N=a[0],a[1:]; rows=[]
for name in N:
    d=f'{Y}/film/cut/{name}'
    if not os.path.exists(d+'/done'): print('아직',name); continue
    m=int(open(d+'/done').read()); L=[]
    for k in np.linspace(m*.08,m-2,n).round().astype(int):
        im=cv2.imread(f'{d}/{k:04d}.png'); h,w=im.shape[:2]; s=min(400/w,266/h); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.full((266,400,3),255,np.uint8); y=(266-im.shape[0])//2; x=(400-im.shape[1])//2; c[y:y+im.shape[0],x:x+im.shape[1]]=im
        c=np.uint8(c*np.array([.45,.78,1.])); cv2.rectangle(c,(0,0),(399,265),(40,60,90),1); L.append(c)
    cv2.putText(L[0],name,(6,16),0,.45,(20,20,20),1,cv2.LINE_AA); rows.append(np.hstack(L))
cv2.imwrite(f'{Y}/{out}' if not out.startswith('/') else out,np.vstack(rows),[1,86]); print(out,len(rows))
