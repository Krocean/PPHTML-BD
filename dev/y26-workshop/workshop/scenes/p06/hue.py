"""6장의 색만 바꿔 본다(그림은 다시 그리지 않는다): 저장된 빛(film/p06-light.npz) → look/r3-p06.jpg"""
import sys, os, importlib; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p06']
import numpy as np, cv2, k26 as K, p06 as P, bpy
def light(w=1280,h=720,f='film/p06-light.npz'):
    D=np.load(f'{Y}/{f}'); r=lambda a,i: cv2.resize(a.astype('f4'),(w,h),interpolation=i); return dict(rgb=r(D['rgb'],cv2.INTER_AREA),z=r(D['z'],cv2.INTER_NEAREST),a=r(D['a'],cv2.INTER_AREA))
def start(w=1280,h=720): K.start(w,h,1,threads=1); K.camera(**P.CAM); bpy.context.view_layer.update()
def put(rgb): return (np.clip(K.finish(rgb.astype('f4'),**P.LOOK),0,1)*255).astype('u1')[...,::-1].copy()
if __name__=='__main__':
    start(); L=light(); q=P.post(None,L,0.); np.savez(Y+'/scenes/p06/hue-post.npz',rgb=q.astype('f2'),z=L['z'].astype('f4')); z=L['z']
    lum=q@np.array([.2126,.7152,.0722],'f4'); print('lum pct',np.percentile(lum,[1,5,10,25,50,75,90,95,99]).round(4)); m=np.log(np.clip(z,3,3000)); m=(m-m.min())/(m.max()-m.min()); cv2.imwrite(Y+'/look/r3-p06-z.jpg',np.hstack([put(q),cv2.applyColorMap((m*255).astype('u1'),cv2.COLORMAP_TURBO)]))
    for x,y in ((100,60),(60,300),(200,480),(300,560),(500,420),(560,480),(1100,500),(1200,480),(1250,560),(860,330),(720,300),(1000,200),(640,620),(100,620),(1000,690),(850,60),(1150,60),(1200,640)): print((x,y),'z',round(float(z[y,x]),1),'rgb',q[y-3:y+4,x-3:x+4].mean((0,1)).round(4))
