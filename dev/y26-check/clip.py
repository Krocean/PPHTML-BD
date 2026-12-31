# clip.py recordings... : is the sound cut off at the top (flat tops), are there clicks or holes in it?
import sys,subprocess,numpy as np
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    m=np.abs(a).max(1); top=m>.97; n=len(a)
    # flat tops: 6 and more neighbouring samples almost equal at a high level
    d=np.abs(np.diff(a[:,0])); flat=(d<.004)&(np.abs(a[1:,0])>.9); run=0; runs=0
    for i in np.flatnonzero(flat): 
        run=run+1 if i>0 and flat[i-1] else 1
        if run==6: runs+=1
    # short holes inside of sound: 5..60 ms of nothing with sound before and after
    q=240; k=len(a)//q; e=np.sqrt((a[:k*q].reshape(k,-1)**2).mean(1)); s=e<1e-5; holes=[]; i=0
    while i<k:
        if s[i]:
            j=i
            while j<k and s[j]: j+=1
            if i>4 and j<k-4 and j-i<=12 and e[i-3:i].max()>.01 and e[j:j+3].max()>.01: holes.append((round(i*q/48000,1),(j-i)*5))
            i=j
        else: i+=1
    sec=[int(x) for x in np.unique(np.flatnonzero(top)//48000)]
    print(f.split('/')[-2]+'/'+f.split('/')[-1],f'{n/48000:.0f} s; above .97: {top.mean()*100:.3f}% in {len(sec)} seconds; flat tops {runs}; short holes {len(holes)} {holes[:14]}')
