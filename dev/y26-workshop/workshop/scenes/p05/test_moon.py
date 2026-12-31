import sys; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/k','/tmp/claude-0/s/062179889096/scratchpad/y26/scenes']
import k26 as K, moon, numpy as np, time, cv2
K.start(1280,720); cam=K.camera((0,0,0),(0,1,0),lens=50); f=50/36*1280; C=np.array([0,1000.,0]); R=1000*np.sin(np.arctan(316/f))
mode=sys.argv[1]; t=time.time()
rot=moon.facing(C,tilt=float(sys.argv[3]) if len(sys.argv)>3 else 0.)
if mode=='sun': L,a=moon.disc(1280,720,C,R,rot,sun=moon.SUN)
else: L,a=moon.disc(1280,720,C,R,rot,eclipse=(.55,-.75),mix=0.)
print(time.time()-t)
img=K.finish(L,ev=0.,bloom=.06,vignette=0); K.save(img,sys.argv[2])
