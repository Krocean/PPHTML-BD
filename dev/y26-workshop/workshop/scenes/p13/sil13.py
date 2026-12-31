"""그리지 않고 모양만 보기(13장): 그물을 화면 자리로 옮겨 면마다 한 색. python sil13.py out.jpg"""
import sys, os, math, numpy as np, cv2, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import lantern as M, k26 as K, bpy, people
def draw(z=1.):
    K.start(64, 36, 1, threads=1, **M.START); t = time.time(); S = M.build(); M.pose(S, 0.); bpy.context.view_layer.update(); print('짓기 %.1f' % (time.time() - t), S.get('눌림')); cam = K.SC().camera; T = []; COL = dict(coat=(.10, .13, .20), scarf=(.45, .03, .03), trousers=(.05, .05, .06)); lo = np.array([-.75, -.35, 1.15]); lo /= np.linalg.norm(lo)
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or o.name in ('sky', 'sea', 'beach'): continue
        n = o.name.split('.'); k = n[1] if n[0] == 'me' and len(n) > 1 else n[0].split()[0]; m = o.data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); mw = np.array(o.matrix_world); v = v @ mw[:3, :3].T + mw[:3, 3]; m.calc_loop_triangles(); tr = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', tr); tr = tr.reshape(-1, 3); c = np.array(COL.get(k, dict(mitten=(.66, .61, .5), paper=(.9, .7, .4)).get(k, (.20, .10, .05)))); p = v[tr]; nn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; C = np.array(cam.location); view = C - p.mean(1); d = np.linalg.norm(view, axis=1); fl = np.sign((nn * view).sum(1)); face = fl > 0; li = .75 * np.clip(nn @ lo, 0, 1)[:, None] * [.8, .95, 1.2] + .5 * np.clip(-nn[:, 2:], 0, 1) * [1.4, .8, .3] + .22; q, zz = K.px(v); ok = face & (zz[tr].min(1) > .05); T.append((q[tr][ok], d[ok], (c * li)[ok]))
    P = np.concatenate([a for a, _, _ in T]); D = np.concatenate([b for _, b, _ in T]); L = np.concatenate([c for _, _, c in T]); i = np.argsort(-D); I = np.full((720, 1280, 3), .06, np.float32); g = np.clip(L, 0, 1) ** (1 / 2.2)
    for a, c in zip(P[i], g[i]):
        if a[:, 0].min() < 1290 and a[:, 0].max() > -10 and a[:, 1].min() < 730 and a[:, 1].max() > -10: cv2.fillConvexPoly(I, np.round(a * 16).astype(np.int32), tuple(map(float, c[::-1])), 8, 4)
    return I
I = draw(); cv2.imwrite(sys.argv[1], (I[:, :860] * 255).astype(np.uint8), [1, 92])
