"""6→7 앞토막: 빛 나무를 켠 것과 끈 것의 CPU 초와 그림 차이 → look/t07-tree.jpg"""
import sys, time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p06',Y+'/scenes/t07',Y+'/scenes/p07']
import t07 as X, p06, k26 as K, numpy as np, bpy, cv2
s=X.SHOTS['out']; st={**p06.START,**s.get('start',{})}; K.start(480,270,12,threads=2,**st); S=p06.build(); S['page']=p06; s.get('build') and s['build'](S); R=[]
for t in (0.,.8):
    I=[]
    for tree in (True,False):
        K.SC().cycles.use_light_tree=tree; s['pose'](S,t); bpy.context.view_layer.update(); c=time.process_time(); L=K.shoot(); q=time.process_time()-c; rgb=s['post'](S,L,t).astype('f4'); im=K.finish(rgb,**p06.LOOK); I.append(im); print(t,'켬' if tree else '끔','cpu',round(q,1),'밝기',np.round(im.mean((0,1))*255,2),flush=True)
    d=np.abs(cv2.GaussianBlur(I[0],(0,0),2)-cv2.GaussianBlur(I[1],(0,0),2)); print('  흐린 뒤 차이 평균',round(float(d.mean()*255),2),'p99',round(float(np.percentile(d,99)*255),1)); R.append(np.hstack([*I,np.clip(d*4,0,1)]))
cv2.imwrite(Y+'/look/t07-tree.jpg',np.uint8(np.clip(np.vstack(R),0,1)*255)[...,::-1],[1,92])
