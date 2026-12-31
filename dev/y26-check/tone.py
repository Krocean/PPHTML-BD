import sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def peaks(x,n=9):
    w=np.hanning(len(x)); s=np.abs(np.fft.rfft(x*w,1<<18)); f=np.fft.rfftfreq(1<<18,1/48000); k=(f>60)&(f<3000); s=s[k]; f=f[k]; out=[]
    for i in np.argsort(-s):
        if all(abs(np.log2(f[i]/g))>.03 for g,_ in out): out.append((f[i],s[i]))
        if len(out)>=n: break
    return ' '.join(f'{a:.1f}' for a,b in sorted(out))
R='2026_2027.mp4'; O='out/'
r,w,m=load(R),load(O+'windows-ear1-trial-yes/a.m4a'),load(O+'macos-15-ear1/new1.m4a')
# envelopes, to find how far they are apart exactly
def env(x): q=480; k=len(x)//q; return np.sqrt((x[:k*q].reshape(k,q)**2).mean(1))
er,ew,em=env(r),env(w),env(m)
def off(e,t0,L,guess,span=6):
    a=np.log(er[int(t0*100):int((t0+L)*100)]+1e-4); a=a-a.mean(); best=(-9,0)
    for j in range(int((t0-guess-span)*100),int((t0-guess+span)*100)):
        if j<0 or j+len(a)>len(e): continue
        b=np.log(e[j:j+len(a)]+1e-4); b=b-b.mean(); c=(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9); best=max(best,(c,j/100))
    return best
for t0 in (186,196,206,216,226,236):
    cw,jw=off(ew,t0,10,84); cm,jm=off(em,t0,10,97)
    print(f'video {t0} s: Windows at {jw:.2f} (likeness {cw:.2f}), Mac at {jm:.2f} ({cm:.2f})')
    for name,x,j in (('video',r,t0),('Windows',w,jw),('Mac',m,jm)): print(f'   {name:8s}',peaks(x[int((j+4)*48000):int((j+5.4)*48000)]))
