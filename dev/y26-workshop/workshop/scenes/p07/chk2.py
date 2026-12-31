import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/scenes/p07',Y+'/k',Y+'/assets']
import k26 as K, p07 as P, numpy as np, bpy, cv2
K.start(1280,720,5,threads=2,**{**P.START,'bounces':2}); S={}; P.lawn(S); S['crowd']=P.wall(); K.camera(**{**P.CAM,'fstop':None,'focus':None}); K.light('SUN',(0,0,0),(-.5,.4,-1.),e=4.,name='s'); r=K.SC().render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=600/1280,1.,0.,1-600/720
o=[]
for h in ((),('grass',),('line',)):
    for k in S: S[k].hide_render = k in h
    L=K.shoot(); o.append(K.finish(L['rgb'],ev=0.)); print(h,L['sec'],flush=True)
K.save(np.concatenate(o,0),Y+'/look/p07-chk.jpg')
