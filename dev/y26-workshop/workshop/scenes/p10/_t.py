import sys,time; sys.path[:0]=['/tmp/claude-0/s/062179889096/scratchpad/y26/k','/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import k26 as K, people, numpy as np, bpy
K.start(320,180,8,threads=2)
t=time.time(); d=people.dancers(35,7.9,0.); print('dancers',time.time()-t)
for o in d.children: print(o.name,len(o.data.vertices),len(o.data.polygons))
t=time.time(); m=people.me('stand'); print('me',time.time()-t, people.lantern_pos(m))
for o in m.children_recursive: print(o.name,o.type,len(getattr(o.data,'vertices',[])) if o.data and o.type=='MESH' else '')
print(bpy.app.version_string)
