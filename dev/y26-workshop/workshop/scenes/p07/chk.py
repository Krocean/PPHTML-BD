import sys; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/scenes/p07',Y+'/k',Y+'/assets']
import k26 as K, p07 as P, numpy as np, bpy
K.start(640,360,4,threads=1,**P.START); S={}; P.lawn(S); P.K.camera(**P.CAM); bpy.context.view_layer.update()
o=S['grass']; v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); q,z=K.px(v)
g=(q[:,0]>950)&(q[:,0]<1270)&(q[:,1]<655)&(z<33)&(q[:,1]>560); print('verts above 655 nearer than 33:',g.sum()); 
print(np.histogram(z[g],bins=[0,8,12,16,20,22,24,26,28,30,33]))
m=len(v)//len(np.unique(np.arange(len(v))//21)); print(len(v)/52000)
a=P.across(v[g]); print('across',np.percentile(a,[0,10,50,90,100])); print('z height',np.percentile(v[g][:,2],[0,50,100]))
a=P.across(v); g=(q[:,0]>950)&(q[:,0]<1270)&(q[:,1]<712)&(q[:,1]>655)&(z<33)&(a<4.6)&(z>0); print('front verts',g.sum()); print(np.histogram(z[g],bins=[0,4,6,8,10,12,14,16,18,20,22,24,26,28,33])); print('across',np.percentile(a[g],[0,10,50,90,100]).round(1))
i=np.flatnonzero(g); b=np.unique(i//24); print(len(b)); 
for k in b[:12]: s=v[k*24:k*24+24]; print(k, s[0].round(2), 'h',s[:,2].max().round(2),'q',q[k*24:k*24+24].min(0).round(0),'z',z[k*24].round(1), 'clearlim', P.clear(s[:1].astype(float),np.array([3.])).round(2))
