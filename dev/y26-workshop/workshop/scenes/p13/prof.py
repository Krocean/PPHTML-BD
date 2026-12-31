"""어디에 시간이 드는지 잰다(CPU 초). python prof.py"""
import sys, time; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import bpy, k26 as K, lantern as M, numpy as np
K.start(320, 180, 8, threads=2, animate=True, **M.START); S = M.build(); M.pose(S, 0.); sc = bpy.context.scene; print('bounces', sc.cycles.max_bounces, 'adaptive', sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold)
def go(n):
    bpy.context.view_layer.update(); a, b = time.process_time(), time.time(); K.shoot(); print(f'{n:28s} CPU {time.process_time() - a:6.1f}  벽시계 {time.time() - b:6.1f}', flush=True)
go('first'); go('again (sync+render)'); n0 = sc.cycles.samples; sc.cycles.samples = 1; go('1 sample (= sync)'); sc.cycles.samples = n0
H = [o for o in bpy.data.objects if o.type in ('CURVES', 'CURVE') or 'fuzz' in o.name or 'fringe' in o.name or 'strand' in o.name]; print('hair objs', [(o.name, o.type) for o in H][:20], len(H))
for o in H: o.hide_render = True
go('no hair'); [setattr(o, 'hide_render', False) for o in H]
blk = K.plain('blk', (.003, .005, .008), .5); m = S['sea'].data.materials[0]; S['sea'].data.materials[0] = blk; go('plain sea'); mb = S['beach'].data.materials[0]; S['beach'].data.materials[0] = blk; go('plain sea+beach')
for c in S['me'].children_recursive:
    if c.type == 'MESH' and c.data.materials: c.data.materials[0] = blk
go('+ plain coat/scarf'); K.SC().camera.data.dof.use_dof = False; go('+ no dof')
