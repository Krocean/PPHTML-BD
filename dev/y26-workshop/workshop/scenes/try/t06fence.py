"""6번 넘김 울타리 번짐만 빠르게 본다(뒤는 저장된 5월 배경 대신 평평한 회색)"""
import sys, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/'+d for d in ('k','assets','scenes','scenes/t06','scenes/p05')]
import t06 as M
C=[]
for t in (.13,.20,.27,.33):
    im=np.full((900,1600,3),.55,np.float32); im[:, :, 2]*=1.1; o=M.fence(im,t); o=np.clip(o,0,1)**(1/2.2); C.append((o[...,::-1]*255).astype(np.uint8))
cv2.imwrite(Y+'/look/t06-fence.jpg',np.vstack([np.hstack(C[:2]),np.hstack(C[2:])]),[1,90])
