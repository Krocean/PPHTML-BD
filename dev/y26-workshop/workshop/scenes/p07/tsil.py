"""새 '나'를 여러 방향에서 붓칠로 본다(그리기 없이): 위 = 밝은 배경의 검은 그림자, 아래 = 결"""
import sys, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets']
import bpy, numpy as np, people, cv2
R=[]
for n in [int(q) for q in sys.argv[1].split(',')]:
    o=people.me(page=n); bpy.context.view_layer.update(); V=[];F=[];C=[];b=0
    for c in o.children_recursive:
        if c.type!='MESH': continue
        m=c.data; v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); M=np.array(c.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); f=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',f); f=f.reshape(-1,3); V.append(v);F.append(f+b);b+=len(v); nm=c.name.split('.')[1]; col=dict(scarf=(50,50,220),glove=(80,90,110),paper=(120,210,255),ribs=(40,50,70),rims=(40,50,70),head=(150,180,220),skin=(150,180,220),hair=(40,40,40),trousers=(130,120,100),shoe=(60,60,60)).get(nm,(170,170,170)); C.append(np.repeat([col],len(f),0))
    V=np.concatenate(V);F=np.concatenate(F);C=np.concatenate(C).astype(float)
    for mode in (0,1):
        row=[]
        for yaw in (0,30,50,70,90,120,-40,-70):
            a=np.radians(yaw); X=V@np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]).T; w,h,s=230,330,125; P=np.stack([w/2+X[:,0]*s,h-20-X[:,2]*s],1); t=X[F]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; L=np.clip(N@np.array([-.5,-.5,.7]),0,1)*.8+.2; od=np.argsort(-t[:,:,1].mean(1)); im=np.full((h,w,3),(200 if mode==0 else 45),np.uint8); I=(P[F]*16).astype(np.int32)
            for i in od:
                if mode==0 or N[i,1]<.2: cv2.fillConvexPoly(im,I[i],(15,15,15) if mode==0 else tuple(float(q) for q in C[i]*L[i]),cv2.LINE_8,4)
            cv2.putText(im,f'{n} yaw {yaw}',(5,14),0,.42,(0,0,255) if mode==0 else (255,255,255),1); row.append(im)
        R.append(np.hstack(row))
cv2.imwrite(Y+'/look/p07-newme.jpg',np.vstack(R),[1,90])
