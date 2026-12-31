import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p04']
import seven as S7, cv2, numpy as np
c,a=S7.floor(); B=S7.back(); o=S7.over(c,a,B); cv2.imwrite(Y+'/look/c04-stage.jpg',(np.vstack([B,o])*255).astype('u1')[...,::-1],[1,93]); print(o.shape)
