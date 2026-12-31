"""선으로만 그린 움직임 시험: 렌더 없이 고리, 획, 펜의 자리를 본다. python lines.py out.jpg t1,t2,..."""
import sys, math, importlib.util, numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0] = [Y + d for d in ('k', 'assets', 'scenes/p11', 'scenes/p12', 'scenes/t12')]
sp = importlib.util.spec_from_file_location('t12n', sys.argv[3] if len(sys.argv) > 3 else Y + 'scenes/t12/t12.new.py'); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); import p11 as M, p12 as P
def prof(L=26., d=1.34): r = d / 2; return np.array([(.09 * r, 0), (.215 * r, .1 * d), (.215 * r, .46 * d), (.345 * r, .5 * d), (.42 * r, .75 * d), (.66 * r, 1.62 * d), (.77 * r, 1.7 * d), (.8 * r, 2.6 * d), (r, 2.7 * d), (r, L)])
def cone(img, tip, u, k, proj, col):
    """펜의 옆모습: 마디마다 원을 비추어 볼록하게 싼다"""
    p = prof(); x = np.cross([0, 0, 1.], u); x /= np.linalg.norm(x); y = np.cross(u, x); a = np.linspace(0, 2 * np.pi, 25)[:-1]; O = []
    for r, z in np.concatenate([np.linspace(p[i], p[i + 1], 8 if i == 8 else 3)[:-1] for i in range(len(p) - 1)]): O.append(tip + u * z * k + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * r * k)
    for a_, b_ in zip(O[:-1], O[1:]):
        q, z = proj(np.r_[a_, b_])
        if z.min() > .5: cv2.fillConvexPoly(img, cv2.convexHull((np.clip(q, -9000, 9000) * .5 * 8).astype(np.int32)), col, cv2.LINE_AA, 3)
R = []
for t in map(float, sys.argv[2].split(',')):
    if t < T.TC - 1e-6:
        img = np.full((360, 640, 3), (150, 120, 90), np.uint8); cx, cy, r, camx, camz = T.eye11(M, t); k = r / 20.; d = M.F / k; sh = (640 - cx - camx * k, cy - 360 + (M.ZC - camz) * k)
        def proj(p): z = np.maximum(p[:, 1] + d, 1e-3); return np.stack([640 + (p[:, 0] - camx) / z * M.F - sh[0], 360 - (p[:, 2] - camz) / z * M.F + sh[1]], 1), p[:, 1] + d
        for rr, c in ((20., (150, 170, 190)), (14.8, (190, 140, 100))): a = np.linspace(0, 2 * np.pi, 90); q, _ = proj(np.stack([rr * np.cos(a), 0 * a, M.ZC + rr * np.sin(a)], 1)); cv2.fillPoly(img, [(np.clip(q, -9000, 9000) * .5 * 8).astype(np.int32)], c, cv2.LINE_AA, 3)
        q, _ = proj(np.array([[0, 480., 60.], [0, 480, 110.]])); cv2.line(img, tuple(int(v / 2) for v in q[0]), tuple(int(v / 2) for v in q[1]), (255, 255, 255), 3)
        if t >= T.T0: V = T.ribbon(T.turns(t)); V = V + [0, 0, M.ZC]; q, _ = proj(V.reshape(-1, 3)); q = q.reshape(*V.shape[:2], 2); n = len(q); [cv2.fillConvexPoly(img, (np.clip(np.r_[q[i:i + 8, 0], q[i:i + 8, -1][::-1]], -9000, 9000) * .5 * 8).astype(np.int32), (int(18 + 34 * i / n),) * 3, cv2.LINE_8, 3) for i in range(0, n - 1, 7)]
        tip, u = T.nib(t); cone(img, tip + [0, 0, M.ZC], u, T.PENK, proj, (60, 60, 210))
    else:
        img = np.full((360, 640, 3), (190, 215, 235), np.uint8); loc, yaw, pit, ro = T.eye12(P, t); sy = T.rel(T.elev(t))
        def proj(p): f = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)]); return T.view(loc, yaw, pit, ro, p), (p - loc) @ f
        def flat(a, b, x0, y0, c, fill=True): w = np.linspace(0, 2 * np.pi, 121); q, z = proj(np.stack([x0 + a * np.cos(w), (y0 + b * np.sin(w)) * sy, 0 * w], 1)); q = (np.clip(q, -9000, 9000) * .5 * 8).astype(np.int32); z.min() > .06 and (cv2.fillPoly(img, [q], c, cv2.LINE_AA, 3) if fill else cv2.polylines(img, [q], True, c, 2, cv2.LINE_AA, 3))
        for i in range(-3, 4):
            for j in range(-2, 3): (i or j) and flat(P.A0, P.B0, i * P.PX, j * P.PY, (90, 90, 200), False)
        flat(P.A0, P.B0, 0, 0, (20, 20, 20)); q, z = proj(np.array([P.at(P.ME) * [1, sy, 1], P.at(P.ME) * [1, sy, 1] + [0, 0, 1.72]])); z.min() > .1 and cv2.line(img, tuple(int(v / 2) for v in q[0]), tuple(int(v / 2) for v in q[1]), (30, 90, 30), 8)
        n0 = P.at(P.PEN); C, w = P.arc(n0); v = T.along(t); h, (dx, dy), (ax, ay) = T.lift(t); g = w <= v; q, _ = proj(np.stack([C[g, 0], C[g, 1] * sy, 0 * C[g, 0]], 1)); cv2.polylines(img, [(np.clip(q, -9000, 9000) * 4).astype(np.int32)], False, (120, 40, 40), 5, cv2.LINE_AA, 3)
        c = np.array([np.interp(v, w, C[:, 0]) + dx, (np.interp(v, w, C[:, 1]) + dy) * sy, n0[2] + h]); rx, ry = math.radians(-P.LEAN[1] + ax), math.radians(P.LEAN[0] + ay); u = np.array([math.sin(ry), -math.sin(rx) * math.cos(ry), math.cos(rx) * math.cos(ry)]); cone(img, c, u, 1., proj, (60, 60, 210))
    cv2.putText(img, f'{t:.3f}  r={T.ring(t)[2]:.0f}', (8, 20), 0, .55, (255, 255, 255) if t < T.TC else (40, 40, 40), 2, cv2.LINE_AA); R.append(img)
c = 4; R += [np.zeros_like(R[0])] * (-len(R) % c); cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate([cv2.resize(x, (480, 270), interpolation=cv2.INTER_AREA) for x in R[i:i + c]], 1) for i in range(0, len(R), c)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
