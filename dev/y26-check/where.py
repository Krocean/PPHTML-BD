# where.py recording reference : every second of the reference (windows of 3 s): where in the recording is the same sound? Only sure places are printed, joined to stretches with the same distance
import sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
w,r=load(sys.argv[1]),load(sys.argv[2]); L=3.0
def env(x): q=480; k=len(x)//q; return np.log(np.sqrt((x[:k*q].reshape(k,q)**2).mean(1))+1e-4)
ew,er=env(w),env(r); n=int(L*100); V=np.lib.stride_tricks.sliding_window_view(ew,n); V=V-V.mean(1,keepdims=True); nv=np.sqrt((V*V).sum(1))+1e-6
def spec(x): s=np.abs(np.fft.rfft(x*np.hanning(len(x)),1<<17)); return np.log(s[60:12000]+1e-3)
last=None; out=[]
for t in np.arange(0,len(er)/100-L,.5):
    a=er[int(t*100):int(t*100)+n]; a=a-a.mean(); c=V@a/(nv*(np.sqrt((a*a).sum())+1e-6)); A=spec(r[int((t+.4)*48000):int((t+2.6)*48000)]); best=None
    for j in np.argsort(-c)[:400:8]:
        if (j/100+2.6)*48000>len(w): continue
        q=np.corrcoef(A,spec(w[int((j/100+.4)*48000):int((j/100+2.6)*48000)]))[0,1]
        if best is None or q+c[j]>best[0]: best=(q+c[j],c[j],q,j/100)
    if best and best[1]>.8 and best[2]>.85:
        d=best[3]-t
        if last and abs(d-last[2])<.15: last[1]=t+L; last[2]=d; last[3].append(best[2])
        else:
            last=[t,t+L,d,[best[2]]]; out.append(last)
for a,b,d,q in out: print(f'video {a:.1f}-{b:.1f} s = recording {a+d:.1f}-{b+d:.1f} s (likeness {np.mean(q):.2f})')
