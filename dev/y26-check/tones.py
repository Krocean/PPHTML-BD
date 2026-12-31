# tones.py recording reference first step count : page by page of the recording (they come every "step" s): which 6 s of the reference have the same tones (mean spectrum), whatever the moment they are struck
import sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['/usr/local/bin/ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
w,r=load(sys.argv[1]),load(sys.argv[2]); first,step,count=float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); N=8192; H=1600
def st(x): k=(len(x)-N)//H; i=np.arange(N)[None]+H*np.arange(k)[:,None]; return np.abs(np.fft.rfft(x[i]*np.hanning(N),axis=1))[:,30:1600]**2
W,R=st(w),st(r); C=np.cumsum(np.vstack([np.zeros((1,R.shape[1])),R]),0); m=60
M=np.log((C[m:]-C[:-m])/m+1e-7); M=M-M.mean(1,keepdims=True); nM=np.sqrt((M*M).sum(1))
for n in range(count):
    t=first+step*n; a=int((t+2)*10); v=np.log(W[a:a+m].mean(0)+1e-7); v=v-v.mean(); c=M@v/(nM*np.sqrt((v*v).sum())); o=np.argsort(-c); b=o[0]; far=[i for i in o if abs(i-b)>120][0]
    print(f'page {n+2}: recording {t+2:.0f}-{t+8:.0f} s = video {b/10:.0f}-{b/10+6:.0f} s, likeness {c[b]:.2f} (the next best place {far/10:.0f} s: {c[far]:.2f})')
