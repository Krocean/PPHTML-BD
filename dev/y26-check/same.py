# same.py recording reference : piece by piece (10 s of the reference): where is it in the recording, how alike is its loudness, and are the tones the same?
import sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
w,r=load(sys.argv[1]),load(sys.argv[2])
def env(x): q=480; k=len(x)//q; return np.log(np.sqrt((x[:k*q].reshape(k,q)**2).mean(1))+1e-4)
ew,er=env(w),env(r)
def best(t0,L):
    a=er[int(t0*100):int((t0+L)*100)]; a=a-a.mean(); n=len(a); out=(-9,0)
    c=np.array([ (a*(ew[j:j+n]-ew[j:j+n].mean())).sum()/np.sqrt((a*a).sum()*((ew[j:j+n]-ew[j:j+n].mean())**2).sum()+1e-9) for j in range(0,len(ew)-n)]); j=int(c.argmax()); return c[j],j/100
def spec(x): s=np.abs(np.fft.rfft(x*np.hanning(len(x)),1<<17)); return np.log(s[60:12000]+1e-3)
for t0 in range(0,250,5):
    c,j=best(t0,4)
    A=spec(r[int((t0+.8)*48000):int((t0+3.2)*48000)]); B=spec(w[int((j+.8)*48000):int((j+3.2)*48000)]) if (j+3.2)*48000<len(w) else A*0
    q=np.corrcoef(A,B)[0,1]
    print(f'{t0}s->{j:.1f}s {c:.2f}/{q:.2f}',end='   ' if (t0//5)%6<5 else '\n')
print()
