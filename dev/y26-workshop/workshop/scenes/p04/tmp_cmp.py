import sys, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/scenes/p04',Y+'/k',Y+'/assets',Y+'/scenes']; F=[int(x) for x in sys.argv[1:]]; sys.argv=['seven.py','--fast']
import seven as M, k26 as K, cv2, numpy as np; K._room.done=1; M.build(); fc,fa=M.floor(); B=M.over(fc,fa,M.back()); R=[]
for f in F:
    v=M.fast(f/M.FPS); t=time.time(); p=time.process_time(); c,a=M.shot(f/M.FPS, 2 if v>7 else 1); print(f,'빠르기',round(v,1),round(time.time()-t,2),'s 셈',round(time.process_time()-p,2),flush=True); q=cv2.imread(f'{Y}/film/c04-seven/{f:04d}.png',-1).astype('f4')/255; old=M.over(q[...,2::-1],q[...,3],B); new=M.over(c,a,B); R.append(np.hstack([old,new]))
cv2.imwrite(Y+'/look/c04-seven-fastcmp.jpg',(np.vstack(R)[...,::-1]*255).astype('u1'),[1,92]); print('끝')
