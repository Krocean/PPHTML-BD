import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02']
import bpy, numpy as np, k26 as K, p02
W = 480; K.start(W, W * 9 // 16, 4, threads=4, **p02.START); S = p02.build(); p02.pose(S, 0.); bpy.context.view_layer.update(); s = K.SC(); C = s.cycles; ref = None; pics = {}; cc = s.cycles_curves
def run(name):
    global ref
    a = time.process_time(); w = time.time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); ref = m if ref is None else ref; pics[name] = L['rgb']; print(f'{name:28s} {b:6.1f} CPU s {time.time() - w:5.1f} s  밝기 {np.round(m / ref, 3).tolist()}', flush=True)
print({k: getattr(C, k) for k in dir(C) if 'bvh' in k or 'spatial' in k or 'embree' in k.lower()})
run('그대로')
C.debug_use_compact_bvh = False; run('compact 끔'); C.debug_use_spatial_splits = True; run('+ 공간 나누기'); C.debug_use_spatial_splits = False
cc.subdivisions = 1; run('나눔 1'); cc.shape = 'THICK_LINEAR'; run('THICK_LINEAR, compact 끔'); cc.shape = 'RIBBONS'; cc.subdivisions = 2
t = bpy.data.objects['threads']; r = [a.name for a in t.data.attributes]; print(r, len(t.data.curves))
np.savez('look/cost4.npz', **{k.replace(' ', '_'): v for k, v in pics.items()})
