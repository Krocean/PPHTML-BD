import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t10', Y + '/scenes/p10', Y + '/scenes/p09', Y + '/k', Y + '/assets']
import t10 as T, k26 as K, bpy, numpy as np, p10 as P
K.start(480, 270, 1, threads=1, **P.START); S = P.build(); S['page'] = P; T.in_build(S); S['fast'] = True; bpy.context.view_layer.update()
parts = {}
for o in S['me'].children_recursive:
    if o.type != 'MESH': continue
    v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; parts.setdefault(o.name.split('.0')[0], []).append(v)
print('lamp', S['lamp']); parts = {k: np.concatenate(v) for k, v in parts.items()}
for k, v in parts.items(): print(k, len(v), 'min', np.round(v.min(0), 2), 'max', np.round(v.max(0), 2))
for t in [float(x) for x in sys.argv[1].split(',')]:
    T.in_pose(S, t); c = np.array(K.SC().camera.location); print('t', t, 'cam', np.round(c, 2), end=' ')
    for k in ('me.hair', 'me.skin', 'me.glove', 'me.top', 'me.shoe'):
        if k in parts: q, z = K.px(parts[k][::max(len(parts[k]) // 400, 1)]); f = z > .02; print(k[3:], (np.round(q[f].min(0)).astype(int).tolist(), np.round(q[f].max(0)).astype(int).tolist()) if f.any() else '-', 'near', round(float(np.linalg.norm(parts[k] - c, axis=1).min()), 2), end=' | ')
    print()
