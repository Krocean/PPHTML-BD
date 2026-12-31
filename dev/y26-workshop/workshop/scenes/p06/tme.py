"""6장의 '나'가 화면 어디에 어떤 꼴로 서는지 붓칠로 본다(그리기 없이), 지난 그림 위에"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06']
import numpy as np, p06 as P, k26 as K, bpy, cv2, people
for kv in sys.argv[1:]: k,v=kv.split('='); setattr(P,k,eval(v))
K.start(1280,720,1,threads=1); K.camera(**P.CAM); o=P.shouter(); o.location=P.at(P.MPX,P.MD); o.rotation_euler[2]=P.MR; o.scale=(P.MS,)*3; bpy.context.view_layer.update(); print('등불',K.px(np.array(people.lantern_pos(o))[None])[0].round(1),'FLAME',P.FLAME)
im=cv2.imread(Y+'/film/p06.png'); B=[]
for c in o.children_recursive:
    if c.type!='MESH': continue
    m=c.data; v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); M=np.array(c.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); f=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',f); p=K.px(v)[0]*2; B.append(p/2); nm=c.name.split('.')[1]; col=dict(scarf=(30,30,150),paper=(120,210,255)).get(nm,(12,14,18))
    for q in (p[f.reshape(-1,3)]*16).astype(np.int32): cv2.fillConvexPoly(im,q,col,cv2.LINE_8,4)
b=np.concatenate(B); print('범위',b.min(0).round(),b.max(0).round()); cv2.imwrite(Y+'/look/p06-me.jpg',im[860:1400,900:1700],[1,92])
