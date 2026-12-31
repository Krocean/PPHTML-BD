"""장면을 한 번 만들어 두고 명령 파일을 받아 돌리는 작업대.  python srv.py p05   명령: /dev/shm/srv-p05.cmd (파이썬), 끝나면 .out"""
import sys, os, time, importlib, traceback, io, contextlib
Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; nm=sys.argv[1]; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',f'{Y}/scenes/{nm}']
import k26 as K, numpy as np, bpy, cv2, math
m=importlib.import_module(nm)
def rebuild(*mods):
    global S
    [importlib.reload(sys.modules[q]) for q in mods]; importlib.reload(m); K.start(640,360,16,threads=2,**m.START); t=time.time(); c=time.process_time(); S=m.build(); print('build',round(time.time()-t,1),'cpu',round(time.process_time()-c,1),flush=True)
rebuild()
def shot(out,w=640,spp=16,box=None,t=0.,cam=None,fin=True,look=None):
    """box=(x0,y0,x1,y1) px(1280 기준) 만 그린다"""
    sc=K.SC(); h=w*9//16; sc.render.resolution_x,sc.render.resolution_y=w,h; sc.cycles.samples=spp; m.pose(S,t); cam and K.camera(**cam); r=sc.render; r.use_border=bool(box); r.use_crop_to_border=False
    if box: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=box[0]/1280,box[2]/1280,1-box[3]/720,1-box[1]/720
    bpy.context.view_layer.update(); c0=time.process_time(); L=K.shoot(); c1=time.process_time(); rgb=m.post(S,L,t).astype(np.float32); c2=time.process_time(); img=K.finish(rgb,**{**m.LOOK,**(look or {})}); k=w/1280
    if box: img=img[int(box[1]*k):int(box[3]*k),int(box[0]*k):int(box[2]*k)]
    K.save(img,out); r.use_border=False; print(out,img.shape,round(L['sec'],1),'s  cpu',round(c1-c0,1),'post',round(c2-c1,1)); return L,rgb
G=globals(); _CMD=f'/dev/shm/srv-{nm}.cmd'; _OUT=f'/dev/shm/srv-{nm}.out'
open(_OUT,'w').write('ready\n')
def _go(_src):
    _b=io.StringIO(); _t=time.time()
    with contextlib.redirect_stdout(_b):
        try: exec(compile(_src,'cmd','exec'),G)
        except Exception: traceback.print_exc(file=_b)
    open(_OUT+'.tmp','w').write(_b.getvalue()+f'[{time.time()-_t:.1f}s]\n'); os.replace(_OUT+'.tmp',_OUT)
while True:
    if os.path.exists(_CMD):
        time.sleep(.05); _s=open(_CMD).read(); os.remove(_CMD)
        if _s.strip()=='quit': break
        _go(_s)
    time.sleep(.15)
