"""렌즈 틀 밀기(shift)와 렌즈 길이(lens)가 바뀔 때 Vector 층이 맞는지 잰다(아주 작은 그림)"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k']
import numpy as np, bpy, k26 as K, film as FL
if len(sys.argv) > 1: import shiftfix; shiftfix.install()
w,h=96,54
def run(name, cam, obj=None):
    K.start(w,h,1,threads=1,animate=True); o=K.mesh('p',[(-500,20,-500),(500,20,-500),(500,20,500),(-500,20,500)],[(0,1,2,3)],K.plain('m',(.5,.5,.5),.8),smooth=False); sc=K.SC(); K.light('SUN',(0,-10,10),e=3)
    def on(x,dg=None):
        f=x.frame_current_final; K.camera(**cam(f)); obj and obj(o,f); bpy.context.view_layer.update()
    bpy.app.handlers.frame_change_pre.append(on); FL._vec(sc,True); sc.frame_set(5); L=FL.shoot(); bpy.app.handlers.frame_change_pre.remove(on)
    P=np.array([[2.,20.,1.]]); q=[]
    for f in (4,5,6): sc.frame_set(f); K.camera(**cam(f)); obj and obj(o,f); bpy.context.view_layer.update(); X=np.array(o.matrix_world)[:3,:3]@P[0]+np.array(o.matrix_world)[:3,3]; a,_=K.px(X[None]); q.append(a[0]*w/1280)
    i=(int(q[1][1]),int(q[1][0])); print(name,'잰 값',np.round(L['m'][i],2),'참값',np.round(np.r_[q[1]-q[0],q[2]-q[1]],2))
base=lambda f,**k: dict(loc=(0,0,0),look=(0,10,0),lens=30,**k)
run('shift',lambda f: base(f,shift=(.02*(f-5),.01*(f-5))))
run('lens',lambda f: {**base(f),'lens':30*1.05**(f-5)})
run('lens+shift',lambda f: {**base(f,shift=(.1+.02*(f-5),.05)),'lens':30*1.05**(f-5)})
def mv(o,f): o.location=(.3*(f-5),0,.2*(f-5))
run('object',lambda f: base(f),mv)
