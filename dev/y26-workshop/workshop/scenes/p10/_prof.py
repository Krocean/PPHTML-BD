import sys,time; import p10 as P, k26 as K, bpy
K.start(480,270,12,threads=3,**P.START); S=P.build(); P.pose(S,0.); bpy.context.view_layer.update()
def go(n): a=time.process_time(); b=time.time(); L=K.shoot(); print('%-22s cpu %.1f wall %.1f'%(n,time.process_time()-a,time.time()-b),flush=True)
go('all'); c=K.SC().cycles; c.use_denoising=False; go('no denoise'); 
for k in ('plume','tuft'): S[k].hide_render=True
go('- plumes tufts'); c.max_bounces=1; c.diffuse_bounces=1; go('bounce 1')
for o in S['ring'].children: o.hide_render=True
go('- dancers')
for o in S['me'].children_recursive: o.hide_render=True
go('- me'); c.samples=1; go('1 spp')
