import sys; sys.path.insert(0,'/tmp/claude-0/s/062179889096/scratchpad/y26/k')
import k26 as K, numpy as np, time, bpy
K.start(640,360,24,threads=3)
cam=K.camera((0,-9,2.2),(0,0,1.6),lens=35,fstop=2.0,focus=9)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=1.4,location=(-1.8,0,1.4)); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(K.lacquer())
bpy.ops.mesh.primitive_plane_add(size=4,location=(1.8,1,2),rotation=(1.57,0,-.3)); bpy.context.object.data.materials.append(K.hanji())
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(K.lacquer('fl'))
K.light('AREA',(1.8,3,2.5),(1.8,0,2),e=300,col=K.kelvin(2200),size=1); K.light('AREA',(-5,-3,6),(-1,0,1),e=600,col=(.5,.7,1),size=2)
L=K.shoot(keep='/dev/shm/k0.exr')
import OpenEXR; print(sorted(OpenEXR.File('/dev/shm/k0.exr',separate_channels=True).channels())[:20])
print('sec',L['sec'],L['rgb'].shape,L['rgb'].mean(), L.get('z') is not None and (L['z'].min(),L['z'].max()))
if 'z' in L:
    P=np.random.default_rng(1).normal(size=(20000,3))*[.5,.5,.8]+[0,0,2]; t=time.time(); K.sparks(L['rgb'],L['z'],P,.01,K.fire(np.random.default_rng(2).random(20000))*6); print('spark',time.time()-t)
K.save(K.finish(L['rgb'],ev=0,bloom=.15),'/tmp/claude-0/s/062179889096/scratchpad/y26/look/k0.jpg')
