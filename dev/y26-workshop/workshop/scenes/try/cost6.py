import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02', Y + '/scenes/t02']
import bpy, numpy as np, cv2, k26 as K, p02, t02
W = 320; K.start(W, W * 9 // 16, 4, threads=4, **p02.START); S = p02.build(); S['page'] = p02; s = t02.SHOTS['in']; s['build'](S); s['pose'](S, 1.25); bpy.context.view_layer.update(); C = K.SC().cycles; ref = None; out = []
def run(name):
    global ref
    C.samples = 4; a = time.process_time(); L = K.shoot(); b = time.process_time() - a; m = L['rgb'].mean(axis=(0, 1)); ref = m if ref is None else ref; print(f'{name:28s} {b:6.1f} CPU s  밝기 {np.round(m / ref, 3).tolist()}', flush=True)
    q = (np.clip(K.finish(L['rgb'].astype(np.float32), **p02.LOOK), 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(q, name.encode('ascii', 'ignore').decode() + f' {b:.0f}', (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); out.append(cv2.resize(q, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
b0 = (C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces); print('bounces', b0, 'transparent', C.transparent_max_bounces)
run('as is')
C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces = 2, 2, 1, 1; run('b2')
C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces = 1, 1, 1, 1; run('b1')
C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces = b0
t = bpy.data.objects['threads']; n = K.N('plain'); ra = n('Attribute', attribute_name='toast').outputs['Fac']; m = n.out(n.bsdf(Base_Color=(.62, .34, .09), Roughness=.5)); keep = [q.material for q in t.material_slots]
for q in t.material_slots: q.link = 'OBJECT'; q.material = m
run('plain')
t.hide_render = True; run('no threads')
cv2.imwrite(Y + '/look/cost6.jpg', np.vstack([np.hstack(out[:2]), np.hstack(out[2:4])]))
