"""6장의 색 나누기 세 가지(약·중·강)를 나란히: look/r3-p06.jpg. 다시 그리지 않고 저장된 빛에 post 만 입힌다"""
import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06']
import numpy as np, cv2, hue, p06 as P, k26 as K, time
hue.start(); L=hue.light(); sea=P.sea; P.sea=lambda rgb,z=None,k=0,c=None: rgb; q=P.post(None,L,0.); P.sea=sea; im=[hue.put(q)]; t=time.time()
for k in (.50,P.SEA,1.): im.append(hue.put(sea(q,L['z'],k)))
print('한 장',round((time.time()-t)/3,2),'s')
for i,n in zip(im,('now','weak .50',f'mid {P.SEA:.2f}','strong 1.0')): cv2.putText(i,n,(560,30),0,.8,(255,255,255),2)
cv2.imwrite(Y+'/look/r3-p06.jpg',np.vstack([np.hstack(im[:2]),np.hstack(im[2:])]),[1,92]); cv2.imwrite(Y+'/look/r3-p06-mid.png',im[2])
