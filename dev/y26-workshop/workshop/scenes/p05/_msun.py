import sys, os, time; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/k','/tmp/claude-0/s/062179889096/scratchpad/y26/scenes']
import k26 as K, moon, numpy as np, cv2
f='/dev/shm/moonH.npy'
if not os.path.exists(f): np.save(f, moon.height(False))
H=np.load(f)
K.start(1280,720); K.camera((0,0,0),(0,1,0),lens=50); F=50/36*1280; C=np.array([0,1000.,0]); R=1000*np.sin(np.arctan(330/F)); rot=moon.facing(C,tilt=-12)
out=[]
for i,(lo,la,ex,co) in enumerate([(-64,24,1.5,1.7),(-76,22,1.7,2.1),(-84,18,1.8,2.3)]):
    s=(np.sqrt(np.clip(moon.lit(H,moon.unit(lo,la),ex),0,1))*255).astype('u1')
    L,a=moon.disc(1280,720,C,R,rot,sun=1,sunmap=s,contrast=co,gain=.9); im=K.finish(L,bloom=.08,vignette=0); K.save(im,f'_ms{i}.jpg'); out.append(f'_ms{i}.jpg')
K.sheet(out,'_ms.jpg',3,853)
