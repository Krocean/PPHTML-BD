import sys, time; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/k','/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p04']
import k26 as K, gate, bpy, math
v=sys.argv[1]; w=int(sys.argv[3]) if len(sys.argv)>3 else 640
K.start(w,w*9//16,16,threads=2,world=(.25,.27,.32)); t=time.time(); S=gate.build(); print('gate',round(time.time()-t,1),'s', sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(K.plain('g',(.2,.2,.2),.9))
K.light('SUN',(0,0,50),(.5,1,-.75),e=3,size=2)
cam={'front':((-10,-70,3),(0,0,10.5),40),'close':((-13,-34,8),(-7,-5,13.6),45),'corner':((-26,-26,9),(-12,-6,14),40),'under':((-6,-19,9.3),(-6,-4,12.6),35),'high':((-30,-60,30),(0,0,12),40)}[v]
K.camera(cam[0],cam[1],lens=cam[2]); L=K.shoot(); K.save(K.finish(L['rgb'],ev=.2,vignette=0),sys.argv[2]); print(L['sec'])
