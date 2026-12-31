"""안쪽·바깥에서 드는 시간(CPU 초). python prof2.py"""
import sys, time, importlib; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import bpy, k26 as K, lantern as M, numpy as np, cv2; X = importlib.import_module('x13-turn')
K.start(320, 180, 8, threads=2, animate=True, **M.START); S = M.build(); S['page'] = M; sc = bpy.context.scene; I = []
def go(n):
    bpy.context.view_layer.update(); a, b = time.process_time(), time.time(); L = K.shoot(); print(f'{n:28s} CPU {time.process_time() - a:6.1f}  벽시계 {time.time() - b:6.1f}', flush=True); I.append(K.finish(L['rgb'], **M.LOOK))
M.pose(S, 0.); go('outside first'); go('outside again'); X.in_pose(S, 1.6); go('inside')
c = sc.cycles; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; go('inside bounces 4'); M.pose(S, 0.); go('outside bounces 4'); X.in_pose(S, 1.6)
S['wax'].data.materials[0] = K.plain('w', (.8, .56, .27), .5); go('inside plain wax')
for w in S['wood']: w.data.materials[0] = K.plain('wd', (.05, .02, .008), .4)
go('+ plain wood'); cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/p13-t-prof.jpg', (np.clip(np.concatenate([np.concatenate(I[:4], 1), np.concatenate((I[4:] + [I[0] * 0] * 4)[:4], 1)]), 0, 1)[..., ::-1] * 255).astype(np.uint8))
