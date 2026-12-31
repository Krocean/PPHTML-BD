"""값싼 미리보기: 11장 쪽 '세상만 뒤집힌다'의 구도를 점으로 본다"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t11', Y + '/scenes/p10', Y + '/scenes/p11', Y + '/k', Y + '/assets']
import numpy as np, math, bpy, cv2, k26 as K, t11 as T, p11 as P
K.start(640, 360, 1, threads=1, **P.START); S = P.build(); S['page'] = P; out = []; gx, gy = np.meshgrid(np.arange(-200, 220, 1.8), np.arange(-100, 46, 1.8)); g = np.stack([gx.ravel(), gy.ravel(), 0 * gx.ravel()], 1); sx, sy = np.meshgrid(np.arange(-900, 900, 14.), np.geomspace(48, 4800, 90)); sea = np.stack([sx.ravel() * (1 + sy.ravel() / 900), sy.ravel(), 0 * sx.ravel() - .6], 1)
COL = dict(folk=(.9, .5, .3), tree=(1., .7, .1), me=(1., .2, .2), ring=(.8, .8, .8), smoke=(1, 1, 1), isle=(.2, .5, .3), curb=(.6, .6, .5))
for t in (1.15, 1.25, 1.35, 1.45, 1.5, 1.55, 1.6, 1.65, 1.7, 1.78, 1.86, 1.95):
    S['fast'] = t > 1.2; T.world_pose(S, t); im = np.zeros((360, 640, 3), np.float32) + [.25, .45, .8]; V = [g, sea]; C = [np.full((len(g), 3), .45), np.full((len(sea), 3), [.1, .3, .5])]
    for o in bpy.data.objects:
        k = next((k for k in COL if o.name.startswith(k)), None)
        if o.type != 'MESH' or k is None or o.location.y < -300: continue
        n = len(o.data.vertices); v = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3)[::3 if k in ('ring', 'smoke') else 1] @ M[:3, :3].T + M[:3, 3]; V.append(v); C.append(np.full((len(v), 3), COL[k]))
    V, C = np.concatenate(V), np.concatenate(C); q, z = K.px(V); q = q / 2; ok = (z > .05) & (q[:, 0] >= 0) & (q[:, 0] < 639) & (q[:, 1] >= 0) & (q[:, 1] < 359); o_ = np.argsort(-z[ok]); x, y = q[ok][o_].astype(int).T; im[y, x] = np.array(C)[ok][o_]; h, _ = K.px(np.array([[0, 4900., 0]])); im = (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); c = T.circle(t); cv2.circle(im, (int(c[0] / 2), int(c[1] / 2)), int(c[2] * .74 / 2), (200, 120, 60), -1); cv2.putText(im, f'{t:.2f} h{h[0, 1]:.0f} tilt{math.degrees(T.tilt(t)):.0f}', (6, 18), 0, .5, (255, 255, 255), 1); out.append(im)
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(out[i:i + 4], 1) for i in range(0, 12, 4)]), [1, 85])
