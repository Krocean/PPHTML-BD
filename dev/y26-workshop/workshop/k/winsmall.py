"""winsmall: 산타(색|가림)와 일곱 사람 무대의 윈도우용 AV1 벌 -> deck/media/win/santa.mp4, win/c04-seven.mp4     P k/winsmall.py [--crf 42]"""
import sys, subprocess, tempfile; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path.insert(0,Y+'/tools'); import cv2, numpy as np, media as M; from pathlib import Path
CRF=float(sys.argv[sys.argv.index('--crf')+1]) if '--crf' in sys.argv else 42.; OUT=Path(Y+'/deck/media/win')
def pieces(P, at, out, fps, crf, threads=3):
    h,w=P[0].shape[:2]; at=sorted(set(at))+[len(P)]
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        for i,(a,b) in enumerate(zip(at,at[1:])):
            q=subprocess.Popen([*M.CALM,'nice','-n','10','ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',*M.coded('win',crf,'4',threads,1),'-movflags','+faststart','-map_metadata','-1','-fflags','+bitexact',f'{d}/{i:02d}.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
            for x in P[a:b]: q.stdin.write(x.tobytes())
            q.stdin.close(); assert q.wait()==0
        open(f'{d}/list','w').write(''.join(f"file '{d}/{i:02d}.mp4'\n" for i in range(len(at)-1))); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/list','-c','copy','-movflags','+faststart','-map_metadata','-1','-fflags','+bitexact',str(out)],check=True)
def q(P,f):
    c=cv2.VideoCapture(str(f)); r=[]; i=0
    while True:
        ok,x=c.read()
        if not ok: break
        r.append(10*np.log10(65025/max(((x.astype(np.float32)-P[i])**2).mean(),1e-6))); i+=1
    return f'{Path(f).stat().st_size//1024} KB, {i}장, PSNR {np.mean(r):.2f}/{np.min(r):.2f}'
S=Path(Y+'/scenes/santa'); g=lambda d: sorted(x for x in d.iterdir() if x.suffix.lower() in ('.png','.jpg')); A=[np.concatenate([cv2.imread(str(c)),cv2.cvtColor(cv2.imread(str(m),0),cv2.COLOR_GRAY2BGR)],1) for c,m in zip(g(S/'color'),g(S/'mask'))]
pieces(A,[0],OUT/'santa.mp4',60,CRF); print('산타 웹',q(A,OUT.parent/'santa.mp4'),'| 윈도우',q(A,OUT/'santa.mp4'),flush=True)
L=sorted(Path(Y+'/film/c04-seven/v2').glob('[0-9]*.png')); rgba=lambda f: cv2.imread(str(f),cv2.IMREAD_UNCHANGED).astype(np.float32)/255; sg=Path(Y+'/film/c04-seven/v2/stage.png'); G=rgba(sg) if sg.exists() else None; B=[]
for i,f in enumerate(L):
    z=rgba(f); a=z[...,3:]; c=z[...,:3]*a
    if G is not None: u=min(1,i/30/.55); u=u*u*(3-2*u); b=G[...,3:]*u; c=c+G[...,:3]*b*(1-a); a=a+b*(1-a)
    B.append(np.uint8(np.clip(np.concatenate([c,np.repeat(a,3,2)],1),0,1)*255+.5))
pieces(B,[0,36],OUT/'c04-seven.mp4',30,CRF); print('일곱 웹',q(B,OUT.parent/'c04-seven.mp4'),'| 윈도우',q(B,OUT/'c04-seven.mp4'))
