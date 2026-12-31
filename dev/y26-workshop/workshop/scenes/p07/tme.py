"""7장의 '나'가 화면 어디에 어떤 꼴로 뜨는지 붓칠로 본다(그리기 없이), 지난 그림 위에"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']
import numpy as np, p07 as P, k26 as K, bpy, cv2, people, math
K.start(1280,720,1,threads=1); K.camera(**P.CAM); o=P.jumper(); R=[]
im0=cv2.imread(Y+'/film/p07.png')
for a in sys.argv[1:]:
    yaw,ms,dx,up=[float(q) for q in a.split(',')]; o.rotation_euler[2]=math.radians(yaw); o.scale=(ms,)*3; o.location=tuple(P.MEAT+[dx,0,up]); bpy.context.view_layer.update(); im=im0.copy(); B=[]; Q=[]
    print(a,'등불',K.px(np.array(people.lantern_pos(o))[None])[0].round(1))
    for c in o.children_recursive:
        if c.type!='MESH': continue
        m=c.data; v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); M=np.array(c.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); f=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',f); f=f.reshape(-1,3); p=K.px(v)[0]*2; B.append(p/2); nm=c.name.split('.')[1]; col=np.array(dict(scarf=(40,40,200),paper=(120,210,255),skin=(120,150,190),head=(120,150,190),glove=(120,150,190),hair=(20,20,22),shoe=(40,40,44),trousers=(110,90,70),coat=(215,215,215)).get(nm,(30,40,60)),float); t=v[f]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; L=np.clip(N@np.array([.5,-.6,.62]),0,1)*.75+.25; Q+=[(t[i,:,1].mean(),p[f[i]],col*L[i]) for i in np.where(N[:,1]<.25)[0]]
    Q.sort(key=lambda q:-q[0])
    for _,q,c in Q: cv2.fillConvexPoly(im,(q*16).astype(np.int32),tuple(float(x) for x in c),cv2.LINE_8,4)
    b=np.concatenate(B); print('범위',b.min(0).round(),b.max(0).round()); cv2.putText(im,a,(1130,960),0,.8,(255,255,255),2); R.append(im[920:1440,1120:1760])
cv2.imwrite(Y+'/look/p07-me.jpg',np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R)-len(R)%3 or 1,3)]),[1,92])
