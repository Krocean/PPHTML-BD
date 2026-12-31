import sys; sys.path.insert(0,'/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p01'); import fire, k26 as K, numpy as np, time, bpy
K.start(560,420,16,threads=3,world=(.002,.0028,.005)); t=time.time(); F=fire.Horse(4.3)
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=60, fill_type='NGON'); bpy.context.object.data.materials.append(K.lacquer('floor',(.0035,.003,.0035),.055))
F.pose(.42,lambda v:np.asarray(v)*4.3,.3); print('build',time.time()-t)
K.light('AREA',(-6,9,12),(0,0,3),e=900,col=(.5,.65,1.),size=8,cam=False); o=[]
for i,(loc,look,lens) in enumerate((((.5,-13,2.6),(0,0,3.1),30),((7.2,-5.5,4.4),(3.2,0,4.6),42))):
    K.camera(loc,look,lens); L=K.shoot(); print(L['sec']); f=f'/tmp/claude-0/s/062179889096/scratchpad/y26/look/horse{i}.png'; K.save(K.finish(L['rgb'],ev=0,bloom=.16),f); o.append(f)
K.sheet(o,'/tmp/claude-0/s/062179889096/scratchpad/y26/look/horse.jpg',2,640)
