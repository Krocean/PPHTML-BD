import sys, numpy as np, cv2, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/santa']
import k26 as K, santa as M, people
K.start(1280,720,4,threads=2) if not hasattr(M,'_s') else 0; K.camera((0,0,0),(0,10,0),M.LENS)
import bpy; bpy.context.view_layer.update(); R=[]
for f in (16,24,30):
    for on in (0,1):
        L=M.hairline(M.load(M.raw(f)),f/M.FPS); t0=time.time()
        if on: L=M.strandlight(L,f/M.FPS); print(f,'%.1f s'%(time.time()-t0),flush=True)
        im=np.clip(K.finish(L['rgb'].astype(np.float32),**M.LOOK),0,1); R.append((im[90:600,300:1000,::-1]*255).astype(np.uint8))
cv2.imwrite(Y+'/look/santa-raw.jpg',np.vstack([np.hstack(R[i:i+2]) for i in (0,2,4)]),[1,92])
