import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p01']
import numpy as np, cv2, p01 as P
C=np.array(P.CAM['loc'],float); T=np.array(P.CAM['look'],float); f=T-C; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); F=P.CAM['lens']/36*1280
def px(X): d=X-C; z=d@f; return np.stack([640+d@r/z*F, 360-d@u/z*F],1)
im=cv2.imread(Y+'/look/'+sys.argv[1]); im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_CUBIC)
for y,c in ((-1.3,(0,255,0)),(1.3,(255,160,0))):
    for g in P.WORD:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            for ring in [q.exterior,*q.interiors]:
                a=np.array(ring.coords); X=np.stack([a[:,0],np.full(len(a),y),a[:,1]],1); cv2.polylines(im,[px(X).round().astype(np.int32)],True,c,1,cv2.LINE_AA)
cv2.imwrite(Y+'/look/outline.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,90])
m=P.nacre_maps(); cv2.imwrite(Y+'/look/nacre-map.jpg',cv2.resize((m[::-1,:,0]*255).astype(np.uint8),(1280,int(1280*m.shape[0]/m.shape[1])),interpolation=cv2.INTER_AREA))
