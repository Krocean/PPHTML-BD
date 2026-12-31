import sys, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k']
import k26 as K
i=sys.argv[1]; x0,x1=[int(v) for v in sys.argv[2].split(',')]; L=np.load(f'{Y}/scenes/p07/strip/{i}.npz'); r=L['rgb'].astype('f4')[:,x0:x1]; b=(np.clip(K.finish(r,bloom=0,vignette=0),0,1)*255).astype('u1')[...,::-1]; cv2.imwrite(f'{Y}/look/r3-strip{i}.jpg',b,[1,93]); print(b.shape)
