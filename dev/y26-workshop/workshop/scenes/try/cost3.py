import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02']
import bpy, numpy as np, k26 as K, p02, cv2
W = 480; K.start(W, W * 9 // 16, 4, threads=4, **p02.START); S = p02.build(); p02.pose(S, 0.); bpy.context.view_layer.update(); s = K.SC(); C = s.cycles; ref = None; pics = {}
def run(name):
    global ref
    a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); ref = m if ref is None else ref; pics[name] = L['rgb']; print(f'{name:28s} {b:6.1f} CPU s   밝기 {np.round(m / ref, 3).tolist()}', flush=True)
cc = s.cycles_curves; print('모양', cc.shape, cc.subdivisions, [e.identifier for e in cc.bl_rna.properties['shape'].enum_items], 'hair bvh', getattr(C, 'debug_use_hair_bvh', None), getattr(C, 'debug_bvh_type', None), getattr(C, 'bvh_type', None))
hair = [o for o in bpy.data.objects if o.type in ('CURVES', 'CURVE') or any(m.type == 'PARTICLE_SYSTEM' for m in o.modifiers)]
for o in hair: d = o.data; print(' ', o.name, o.type, 'hide' if o.hide_render else '', len(getattr(d, 'curves', [])) if o.type == 'CURVES' else len(d.splines) if o.type == 'CURVE' else '', len(getattr(d, 'points', [])) if o.type == 'CURVES' else '')
run('그대로')
first = cc.shape
for k in [e.identifier for e in cc.bl_rna.properties['shape'].enum_items]:
    if k != first: cc.shape = k; run('모양 ' + k)
cc.shape = first
big = sorted([o for o in hair if not o.hide_render and o.type == 'CURVES'], key=lambda o: -len(o.data.points))[:4]
for o in big: o.hide_render = True; run('숨김 ' + o.name); o.hide_render = False
np.savez('look/cost3.npz', **{k.replace(' ', '_'): v for k, v in pics.items()})
