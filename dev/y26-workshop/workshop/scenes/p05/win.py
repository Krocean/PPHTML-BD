"""장면을 한 번 만들어 전체(작게)와 작은 창들을 그리고 스스로 꺼진다.  python win.py p05 640 8 [x0,y0,x1,y1@폭x표본 ...]  -> look/p05-t.jpg, look/p05-w0.jpg ..."""
import sys, os, time, importlib, resource; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; nm=sys.argv[1]; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',f'{Y}/scenes/{nm}']
import k26 as K, numpy as np, bpy, cv2
m=importlib.import_module(nm); rss=lambda: round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2); t=time.time(); K.start(640,360,8,threads=2,**m.START); S=m.build(); print('build',round(time.time()-t,1),'s',rss(),'GB',flush=True)
def shot(out,w,spp,box=None):
    sc=K.SC(); sc.render.resolution_x,sc.render.resolution_y=w,w*9//16; sc.cycles.samples=spp; m.pose(S,0.); r=sc.render; r.use_border=bool(box); r.use_crop_to_border=False
    if box: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=box[0]/1280,box[2]/1280,1-box[3]/720,1-box[1]/720
    bpy.context.view_layer.update(); c=time.process_time(); L=K.shoot(); c=time.process_time()-c; img=K.finish(m.post(S,L,0.).astype(np.float32),**m.LOOK); k=w/1280
    if box: img=img[int(box[1]*k):int(box[3]*k),int(box[0]*k):int(box[2]*k)]
    K.save(img,out); print(out,img.shape,round(L['sec'],1),'s cpu',round(c,1),rss(),'GB',flush=True); return img
w,spp=int(sys.argv[2]),int(sys.argv[3])
if w:
    img=shot(f'{Y}/look/{nm}-t.jpg',w,spp); k=w/1280; print('circle',[round(float(x),2) for x in K.circle_fit(K.px(m.rim(S))[0])],'want',m.CIRCLE)
    for q in m.QUIET: z=img[int(q[1]*k):int(q[3]*k),int(q[0]*k):int(q[2]*k)]; print('quiet',q,'mean',round(float(z.mean()),4),'p95',round(float(np.percentile(z,95)),4))
for i,a in enumerate(sys.argv[4:]): b,q=a.split('@'); W,s=q.split('x'); shot(f'{Y}/look/{nm}-w{i}.jpg',int(W),int(s),tuple(float(x) for x in b.split(',')))
