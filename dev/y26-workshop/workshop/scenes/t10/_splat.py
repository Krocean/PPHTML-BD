"""값싼 미리보기: 사람들의 점만 찍어 10장 쪽 카메라 길의 구도를 본다"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t10', Y + '/scenes/p10', Y + '/k', Y + '/assets']
import numpy as np, math, bpy, cv2, k26 as K, t10 as T, p10 as P
K.start(640, 360, 1, threads=1, **P.START); S = P.build(); S['page'] = P; T.in_build(S); out = []; g = np.stack(np.meshgrid(np.linspace(-20, 20, 81), np.linspace(-20, 20, 81)), -1).reshape(-1, 2); g = np.c_[g, 0 * g[:, 0]]
for t in (1.02, 1.12, 1.2, 1.28, 1.36, 1.45, 1.55, 1.7, 1.9, 2.1, 2.3, 2.5):
    T.in_pose(S, t); im = np.zeros((360, 640, 3), np.float32) + .03; zb = np.full((360, 640), 1e9, np.float32); V = [g]; C = [np.full((len(g), 3), .15)]
    for o in bpy.data.objects:
        if o.type != 'MESH' or not (o.name.startswith('ring.') or o.name.startswith('me') or o.parent and 'lantern' in (o.parent.name or '')) or o.name in ('ring',): continue
        n = len(o.data.vertices); v = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; a = o.data.attributes.get('col'); c = np.full((n, 3), .5)
        if a: q = np.zeros(n * 3, np.float32); a.data.foreach_get('vector', q); c = q.reshape(-1, 3)
        V.append(v); C.append(c)
    V, C = np.concatenate(V), np.concatenate(C); q, z = K.px(V); q = q / 2; ok = (z > .05) & (q[:, 0] >= 0) & (q[:, 0] < 639) & (q[:, 1] >= 0) & (q[:, 1] < 359); o_ = np.argsort(-z[ok]); x, y = q[ok][o_].astype(int).T; im[y, x] = np.clip(C[ok][o_], 0, 1) ** .45; h, _ = K.px(np.array([[0, 5000., 0]])); im = (im[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, f'{t:.2f} h{h[0, 1]:.0f}', (6, 18), 0, .5, (255, 255, 255), 1); out.append(im)
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(out[i:i + 4], 1) for i in range(0, 12, 4)]), [1, 85])
