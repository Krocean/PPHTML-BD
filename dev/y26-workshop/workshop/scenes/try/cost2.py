"""1월 장면에서 무엇이 비싼가: 같은 자리를 조금씩 바꿔 그리며 CPU 초를 잰다"""
import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02']
import bpy, numpy as np, k26 as K, p02
W = 480; K.start(W, W * 9 // 16, 4, threads=4, **p02.START); S = p02.build(); p02.pose(S, 0.); bpy.context.view_layer.update(); C = K.SC().cycles; ref = None
def run(name):
    global ref
    a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); ref = m if ref is None else ref; print(f'{name:28s} {b:6.1f} CPU s   밝기 {np.round(m / ref, 3).tolist()}', flush=True)
run('그대로(처음)'); run('그대로')
hair = [o for o in bpy.data.objects if o.type in ('CURVES', 'CURVE') or any(m.type == 'PARTICLE_SYSTEM' for m in o.modifiers)]; print('머리카락 꼴', len(hair), [o.name for o in hair][:8], '물체', len(bpy.data.objects), '빛', [(o.name, o.data.type) for o in bpy.data.objects if o.type == 'LIGHT'])
hid = [o for o in hair if not o.hide_render]
for o in hid: o.hide_render = True
run('실 숨김')
for o in hid: o.hide_render = False
sss = []
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and (n.inputs['Subsurface Weight'].default_value > 0 or n.inputs['Subsurface Weight'].is_linked): sss.append((m.name, n, n.subsurface_method, n.inputs['Subsurface Weight'].default_value))
print('속 번짐', [(a, c, round(d, 2)) for a, _, c, d in sss])
for _, n, c, d in sss: n.subsurface_method = 'BURLEY'
run('속 번짐 BURLEY')
for _, n, c, d in sss: n.subsurface_method = c
C.max_bounces = 3; run('튕김 3'); C.max_bounces = 5
C.use_light_tree = False; run('빛 나무 끔'); C.use_light_tree = True
