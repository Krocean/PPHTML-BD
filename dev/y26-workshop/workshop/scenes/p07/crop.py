"""한 귀퉁이만 크게 그려 본다: crop.py x0 y0 x1 y1 [가로 1280] [표본 12] -> look/p07-crop.jpg (판 px, 1280 기준)"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/scenes/p07',Y+'/k',Y+'/assets']
import k26 as K, p07 as P, numpy as np, bpy, cv2
x0,y0,x1,y1=map(float,sys.argv[1:5]); W=int(sys.argv[5]) if len(sys.argv)>5 else 1280; N=int(sys.argv[6]) if len(sys.argv)>6 else 12; H=W*9//16
K.start(W,H,N,threads=2,**P.START); S=P.build(); P.pose(S,0.); s=K.SC(); r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1280,x1/1280,1-y1/720,1-y0/720
bpy.context.view_layer.update(); l=np.array(S['me']['lantern'])*P.MS; import math; c,s_=math.cos(P.MR),math.sin(P.MR); w=P.MEAT+[l[0]*c-l[1]*s_,l[0]*s_+l[1]*c,l[2]]; print('lantern px',K.px(w[None])[0].round(1),'want',P.FLAME,'foot',K.px(P.MEAT[None]),'head',K.px((P.MEAT+[0,0,1.72*P.MS])[None])[0].round(0))
L=K.shoot(); im=K.finish(P.post(S,L,0.),**P.LOOK); k=W/1280; im=im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]; K.save(im,Y+'/look/p07-crop.jpg'); print(im.shape, round(L['sec'],1),'s')
