import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/p11', Y + '/k', Y + '/assets']
import p11 as P, k26 as K, bpy, numpy as np, cv2
K.start(480, 270, 5, threads=2, **P.START); t0 = time.time(); S = P.build(); P.pose(S); bpy.context.view_layer.update(); print('build', round(time.time() - t0, 1), flush=True)
em = [m for m in bpy.data.materials if m.use_nodes and any(n.type == 'EMISSION' or (n.type == 'BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].links or n.inputs['Emission Strength'].default_value > 0)) for n in m.node_tree.nodes)]; print([(m.name, m.cycles.emission_sampling) for m in em], flush=True)
def shot(name):
    c0 = time.process_time(); L = K.shoot(); v = K.finish(P.post(S, L).astype(np.float32), **P.LOOK); np.save(f'/dev/shm/p11-noise-{name}.npy', L['rgb']); print(name, round(L['sec'], 1), 'cpu', round(time.process_time() - c0, 1), flush=True); return (np.clip(v, 0, 1)[..., ::-1] * 255).astype(np.uint8)
A = shot('auto')
for m in em:
    if not m.name.startswith(('flame', 'fire')): m.cycles.emission_sampling = 'NONE'
B = shot('none'); cv2.imwrite(Y + '/look/p11-noise.jpg', np.concatenate([cv2.resize(q[20:240, 70:370], None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC) for q in (A, B)], 1), [1, 92])
