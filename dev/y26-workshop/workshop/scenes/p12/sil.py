"""그리지 않고 모양만 보기: '나'의 그물을 화면 자리로 옮겨 면마다 한 색으로 칠한다(빛 하나, 화가의 차례). python sil.py out.jpg [turn,turn,...]"""
import sys, os, math, numpy as np, cv2, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import p12 as M, wear12 as W, k26 as K, bpy, people
from mathutils import Matrix
def draw(turn, box=(490, 395, 610, 550), z=8, sun=(-42., 16.)):
    K.start(64, 36, 1, threads=1, **M.START); t = time.time(); me = W.make(1., turn); me.location = M.at(M.ME); me.rotation_euler = (0, 0, math.radians(turn)); bpy.context.view_layer.update(); print('짓기 %.1f' % (time.time() - t)); C = M.Q; F = C['look'] - C['loc']; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); f0 = C['lens'] / 36 * 1280; T = []; a, e = map(math.radians, sun); S = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); COL = dict(coat=(.13, .17, .24), trousers=(.05, .05, .06), shoe=(.5, .48, .44), scarf=(.42, .03, .03), glove=(.62, .42, .30), head=(.62, .42, .30), hair=(.03, .02, .02), beanie=(.12, .11, .10))
    for o in me.children_recursive:
        if o.type != 'MESH': continue
        n = o.name.split('.'); k = n[1] if n[0] == 'me' and len(n) > 1 else 'lamp'; m = o.data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); mw = np.array(o.matrix_world); v = v @ mw[:3, :3].T + mw[:3, 3]; m.calc_loop_triangles(); tr = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', tr); tr = tr.reshape(-1, 3); c = np.array(COL.get(k, (.5, .33, .12))); arm = m.attributes.get('arm'); p = v[tr]; nn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; col = np.repeat(c[None], len(tr), 0)
        if arm is not None: q = np.empty(len(m.vertices), np.float32); arm.data.foreach_get('value', q); q = q[tr].mean(1)[:, None]; col = np.array([.026, .043, .082]) * (1 - q) + np.array([.150, .205, .285]) * q
        view = C['loc'] - p.mean(1); d = np.linalg.norm(view, axis=1); face = (nn * view).sum(1) > 0; li = .95 * np.clip(nn @ S, 0, 1)[:, None] * [1.25, 1.02, .78] + (.30 + .22 * np.clip(nn[:, 2:], -1, 1)) * np.array([.85, .95, 1.15]); T.append((p[face], d[face], (col * li)[face]))
    P = np.concatenate([a for a, _, _ in T]); D = np.concatenate([b for _, b, _ in T]); L = np.concatenate([c for _, _, c in T]); i = np.argsort(-D); P, L = P[i], L[i]; q = P - C['loc']; zz = q @ F; X = (640 + q @ R / zz * f0 - box[0]) * z; Yp = (360 - q @ U / zz * f0 - box[1]) * z; I = np.full(((box[3] - box[1]) * z, (box[2] - box[0]) * z, 3), .80, np.float32); g = np.clip(L, 0, 1) ** (1 / 2.2)
    for x, y, c in zip(X, Yp, g): cv2.fillConvexPoly(I, np.round(np.stack([x, y], 1) * 16).astype(np.int32), tuple(map(float, c[::-1])), cv2.LINE_AA if 0 else 8, 4)
    return cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    A = [float(v) for v in (sys.argv[2] if len(sys.argv) > 2 else '-66').split(',')]; G = []
    for a in A: b = draw(a); s = cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); b[:s.shape[0], -s.shape[1]:] = s; G.append(b)
    cv2.imwrite(sys.argv[1], (np.concatenate(G, 1) * 255).astype(np.uint8), [1, 92])
