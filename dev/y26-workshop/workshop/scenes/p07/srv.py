"""7장을 한 번만 짓고 시키는 대로 그려 보는 시험대. 할 일은 scenes/p07/cmd.py 에 파이썬으로 적는다(다 하면 cmd.log 에 결과). 6분 놀면 스스로 끝난다"""
import sys, os, time, importlib, traceback, math; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']; HERE=Y+'/scenes/p07'
import numpy as np, cv2, k26 as K, bpy, p07 as P, ball, crowd, kit
t0=time.time(); K.start(960,540,6,threads=2,**P.START); S=P.build(); S['page']=P; P.pose(S,0.); bpy.context.view_layer.update(); r=K.SC().render; r.use_persistent_data=True; LAST={}
def log(*a): print(*a,file=open(HERE+'/cmd.log','a'),flush=True)
def shot(name,box=None,w=960,spp=6,post=True,tag=None):
    """box: 1280x720 자리. 네모만 그려 look/r3-<name>.jpg 로"""
    h=w*9//16; r.resolution_x,r.resolution_y=w,h; K.SC().cycles.samples=spp; k=w/1280; x,y,bw,bh=box or (0,0,1280,720); x0,y0,x1,y1=max(0,round(x*k)),max(0,round(y*k)),min(w,round((x+bw)*k)),min(h,round((y+bh)*k)); r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=(x0+.1)/w,(x1+.1)/w,1-(y1-.1)/h,1-(y0-.1)/h; L=K.shoot(); q=np.zeros((h,w,3),'f4'); z=np.full((h,w),1.,'f4'); q[y0:y1,x0:x1]=L['rgb']; z[y0:y1,x0:x1]=L['z']; LAST[name]=(q,z,(x0,y0,x1,y1)); o=P.post(S,dict(rgb=q,z=z,a=np.ones_like(z)),0.) if post else q; b=(np.clip(K.finish(o.astype('f4'),**P.LOOK),0,1)*255).astype('u1')[y0:y1,x0:x1,::-1].copy(); tag and cv2.putText(b,tag,(6,18),0,.5,(0,255,255),1); cv2.imwrite(f'{Y}/look/r3-{name}.jpg',b,[1,94]); log(name,round(L['sec'],1),'s',b.shape); return b
def sheet(name,I,cols=2):
    h=max(i.shape[0] for i in I); w=max(i.shape[1] for i in I); I=[np.pad(i,((0,h-i.shape[0]),(0,w-i.shape[1]),(0,0))) for i in I]; I+=[np.zeros_like(I[0])]*(-len(I)%cols); cv2.imwrite(f'{Y}/look/r3-{name}.jpg',np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,93])
def size(l,v): setattr(l.data,'shadow_soft_size' if l.data.type=='SPOT' else 'size',v)
def reball():
    """공만 새로 만든다(ball.py, p07.py 를 고친 뒤)"""
    importlib.reload(ball); importlib.reload(P); S['page']=P
    for k in ('skin','thread','drops'): bpy.data.objects.remove(S[k])
    sp=S['spin']; V,Fc,a,thr,dv,df,da=P.skin_data(); P.shell(S,V,Fc,a,thr,dv,df,da); P.only(S['front'],[S['skin'],S['thread'],S['drops'],*S['paper'][:3]]); bpy.context.view_layer.update()
log('준비',round(time.time()-t0,1),'s'); idle=time.time(); C=HERE+'/cmd.py'
while time.time()-idle<360:
    if os.path.exists(C):
        os.replace(C,HERE+'/cmd.now'); t=time.time()
        try: exec(compile(open(HERE+'/cmd.now').read(),'cmd','exec'),globals()); log('다 했다',round(time.time()-t,1),'s')
        except SystemExit: log('끝'); break
        except Exception: log(traceback.format_exc()); log('다 했다(잘못)')
        idle=time.time()
    time.sleep(.4)
log('문 닫음')
