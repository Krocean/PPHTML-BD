"""짓기만 해 본다(그리지 않는다): 잘못이 없는지"""
import sys,time; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']
import k26 as K, p07 as P, bpy; P.lawn=lambda S: None; P.jumper=lambda: bpy.data.objects.new('me',None); 
def jm(): o=bpy.data.objects.new('me',None); K.link(o); return o
P.jumper=jm; t=time.time(); K.start(320,180,1,threads=1,**P.START); S=P.build(); P.pose(S,0.); print('짓기',round(time.time()-t,1),{k:(len(S[k].data.vertices) if hasattr(S[k].data,'vertices') else len(S[k].data.curves)) for k in ('skin','thread','drops')},[a.name for a in S['drops'].data.attributes][:14],[a.name for a in S['skin'].data.attributes][:14])
