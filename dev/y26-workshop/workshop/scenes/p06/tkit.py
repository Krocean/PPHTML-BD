import sys,time,math; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06']
import k26 as K, kit, bpy
K.start(960,300,12,threads=2,world=(.25,.27,.3)); t=time.time(); W=kit.workers(); print('workers',time.time()-t)
bpy.ops.mesh.primitive_plane_add(size=60)
for i,k in enumerate(W): kit.place(W[k],'w%d'%i,(i*1.1-2.75,0,0),yaw=(.5 if i%2 else 2.8)); print(k,len(W[k].vertices))
K.light('AREA',(4,-6,6),(0,0,1),e=700,size=2); K.camera((0,-9,1.5),(0,0,.95),lens=48); L=K.shoot(); K.save(K.finish(L['rgb']),Y+'/look/p06-workers.jpg'); print(time.time()-t)
