# the recorder on the Mac took "all left, then all right" (blocks of N) for "left, right, left, right": put it back in order and compare again
import sys,subprocess,numpy as np
O='out/macos-15-ear1/new1.m4a'; R='2026_2027.mp4'
sr=int(subprocess.run(['/usr/bin/env','ffprobe','-v','error','-show_entries','stream=sample_rate','-of','csv=p=0',O],capture_output=True,text=True).stdout.split()[0])
def load(p,ch): 
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32); return x.reshape(-1,ch) if ch>1 else x
a=load(O,2); r=load(R,1); print('rate',sr,'frames',len(a))
def back(x,N,o):
    x=x[o:]; k=len(x)//N; b=x[:k*N].reshape(k,2*N); return b[:,:N].reshape(-1),b[:,N:].reshape(-1)   # left, right
def peaks(x,n=9):
    w=np.hanning(len(x)); s=np.abs(np.fft.rfft(x*w,1<<18)); f=np.fft.rfftfreq(1<<18,1/sr); k=(f>60)&(f<3000); s=s[k]; f=f[k]; out=[]
    for i in np.argsort(-s):
        if all(abs(np.log2(f[i]/g))>.03 for g in out): out.append(f[i])
        if len(out)>=n: break
    return ' '.join(f'{q:.1f}' for q in sorted(out))
for t0,j in ((186,86.76),(206,106.81),(216,116.81),(226,126.83)):
    x=a[int((j+4)*sr):int((j+5.4)*sr)]; best=None
    for N in (256,512,1024):
        for o in range(0,N,1 if N<=512 else 2):
            L,Q=back(x,N,o); q=float(np.abs(np.diff(L)).mean()+np.abs(np.diff(Q)).mean())
            if best is None or q<best[0]: best=(q,N,o)
    L,Q=back(x,*best[1:]); raw=float(np.abs(np.diff(x[:,0])).mean()+np.abs(np.diff(x[:,1])).mean())
    print(f'video {t0} s: blocks of {best[1]} from {best[2]}, roughness {best[0]:.4f} (as recorded {raw:.4f})'); print('   video     ',peaks(r[int((t0+4)*sr):int((t0+5.4)*sr)])); print('   Mac       ',peaks((L+Q)/2)); print('   (recorded)',peaks(x.mean(1)))
