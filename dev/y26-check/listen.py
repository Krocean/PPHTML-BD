# listen.py recording [reference]: how loud is it, second by second; and does it sound like the reference (same tones at the same time)?
import sys,subprocess,numpy as np
def load(p,r=16000): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(r),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def db(x,r=16000): n=len(x)//r; return [20*np.log10(np.sqrt((x[i*r:(i+1)*r]**2).mean())+1e-7) for i in range(n)]
a=load(sys.argv[1]); d=db(a); print(f'{len(a)/16000:.1f} s, loudest point {abs(a).max() if len(a) else 0:.3f}')
row=''.join('·' if v<-75 else '▁' if v<-55 else '▂' if v<-45 else '▃' if v<-38 else '▅' if v<-30 else '▆' if v<-24 else '█' for v in d)
for i in range(0,len(row),60): print(f'{i:4d}s {row[i:i+60]}')
print('seconds with sound:',sum(v>-55 for v in d),'of',len(d))
if len(sys.argv)>2:
    b=load(sys.argv[2])
    def spec(x,n=2048,h=800):
        w=np.hanning(n); k=(len(x)-n)//h; S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,n)[::h][:k]*w,axis=1))[:,10:500]; S=np.log(S+1e-4); return S-S.mean(1,keepdims=True)
    A,B=spec(a),spec(b); best=[]
    # pieces of five seconds of the reference: where in the recording do they fit best?
    L=100
    for t in range(0,len(B)-L,L):
        q=B[t:t+L]; 
        if q.std()<.3: continue
        qn=(q-q.mean())/q.std(); sc=[(float(((A[j:j+L]-A[j:j+L].mean())/(A[j:j+L].std()+1e-6)*qn).mean()),j) for j in range(0,len(A)-L,2)]
        if sc: m=max(sc); best.append((t*.05,m[1]*.05,m[0]))
    print('piece of the reference at -> best place in the recording (likeness 0..1):'); print('  '.join(f'{x:.0f}s->{y:.0f}s {z:.2f}' for x,y,z in best))
