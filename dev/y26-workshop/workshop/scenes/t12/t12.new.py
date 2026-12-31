"""11→12 사인펜이 하늘에 답을 칠한다: 어마어마하게 큰 사인펜 촉이 돌 ㅇ 앞에 내려와 그 속을 빙글빙글 칠한다. 하늘도 로켓도 까만 획 밑으로 사라지고,
그 까만 속으로 뛰어들었다가 빠져나오면 답안지 위의 까만 동그라미다. 세계가 바뀌는 자리는 온 화면이 까만 그 한순간뿐(번짐도 겹침도 없다).
펜은 오른쪽 테두리의 마지막 획을 마저 긋고, 살짝 들렸다가 톡 내려앉는다. 검은 동그라미의 속이 깊어지며 별이 떠오른다"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p11', 'scenes/p12', 'scenes/t12')]
import film as FL, k26 as K, numpy as np, cv2, bpy
DUR = 2.4; TC = .60; TP = 1.62; T0 = .083; TF = .55; TS = 1.16                  # 세계가 바뀌는 때, 펜이 톡 앉는 때, 촉이 하늘에 닿는 때, 다 칠한 때, 종이의 마지막 획이 멎는 때
CUES = [(.02, 'rush', .4), (T0, 'hit', .7), (.10, 'ink', 1.), (.32, 'ink', 1.), (.52, 'dive', .7), (.80, 'ink', .6), (TP, 'hit', .5), (1.85, 'shimmer', .4)]
R0 = (468., 322., 232. * 14.8 / 20.); RB = (640., 360., 960.); R1 = (850., 396., 200.)                       # 고리 안쪽 테두리 → 온 화면이 까맣다 → 답안지의 동그라미 (가운데와 반지름, px)
clip01 = lambda v: min(max(v, 0.), 1.); INK = np.array([.0036, .0032, .0050], np.float32)
def dive(t, k=4.4): u = clip01((t - .03) / (TC - .03)); return (math.exp(k * u) - 1 - k * u) / (math.exp(k) - 1 - k)      # 멎어 있다가 빨려 든다
def back(t, a, p): return 1 - (1 - clip01((t - TC) / a)) ** p                                                             # 튕기듯 빠져나와 스르르 멎는다
def ring(t):
    if t < TC: u = dive(t); r = R0[2] * (RB[2] / R0[2]) ** u; s = (1 / R0[2] - 1 / r) / (1 / R0[2] - 1 / RB[2]); return R0[0] + (RB[0] - R0[0]) * s, R0[1] + (RB[1] - R0[1]) * s, r
    u = back(t, 1.55, 5.); w = back(t, 1.62, 3.4); return RB[0] + (R1[0] - RB[0]) * w, RB[1] + (R1[1] - RB[1]) * w, RB[2] * (R1[2] / RB[2]) ** u
# ---------------------------------------------------------------- 11장: 칠하는 길 (고리 면의 m, 가운데가 원점. 왼쪽으로 도는 나선이 테두리에서 한 바퀴 더 돈다)
WD, STEP, RIM, TURNS, DOME = 5.9, 4.25, 12.45, 3.70, .25
PHI0 = math.radians(72.) - 2 * math.pi * 3.6                                             # 다 칠한 순간(TF) 촉은 위쪽에 있어, 뛰어드는 화면의 위로 빠져나간다
def turns(t): e = 3.6 / (TF - T0) * .92; return 3.6 * (max(t - T0, 0.) / (TF - T0)) ** .92 if t < TF else 3.6 + e * .012 * (1 - math.exp(-(t - TF) / .012))
def road(q):
    """돈 바퀴 수 -> 획의 가운데 (x, z), 굵기의 비율"""
    q = np.asarray(q, float); r = -.7 * np.log(np.exp(-(.55 + STEP * q) / .7) + math.exp(-RIM / .7)); f = PHI0 + 2 * np.pi * q; k = np.minimum(q / .6, 1.); return np.stack([r * np.cos(f) * 1.012 + .30 * k * np.sin(2.3 * q + .6), r * np.sin(f) * .992 + .26 * k * np.sin(3.1 * q + 2.)], -1), 1 + .05 * np.sin(7.3 * q) + .035 * np.sin(17. * q + 1.) - .22 * np.exp(-q / .12)
def ribbon(now, n=1100, m=17):
    """now 바퀴까지 그은 획의 그물. 아직 긋지 않은 데는 촉 밑에 모여 있다. 새 획은 늘 먼젓것 위에(카메라 쪽에) 얹힌다"""
    g = _f.get('rib')
    if g is None:
        q = np.linspace(0, TURNS, n); C, w = road(q); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; s = np.sign(np.linspace(-1, 1, m)) * np.abs(np.linspace(-1, 1, m)) ** .55; g = _f['rib'] = (q, C, np.stack([-t[:, 1], t[:, 0]], 1), w * WD / 2, L, s)
    q, C, N, w, L, s = g; ln = float(np.interp(now, q, L)); c = np.array([np.interp(now, q, C[:, 0]), np.interp(now, q, C[:, 1])]); h = WD / 2; on = L <= ln + .55 * h; cap = np.sqrt(np.clip(1 - np.clip(1 - (ln + .55 * h - L) / h, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip(1 - (L + .5 * h) / h, 0, 1) ** 2, 0, 1)); W = (w * cap)[:, None] * s; P = C[:, None] + N[:, None] * W[..., None]; y = -(.15 + (DOME + .012) * q)[:, None] - DOME * (1 - np.abs(s) ** 8) * np.minimum(cap * 2, 1)[:, None]; V = np.stack([P[..., 0], y, P[..., 1]], -1); V[~on] = [c[0], -(.15 + (DOME + .012) * now), c[1]]; return V
def blot(now, k=40):
    """촉이 처음 닿은 자리에 번지는 먹: 나선의 한가운데를 메운다"""
    C, _ = road(np.array([0., .25])); a = np.arange(k) / k * 2 * np.pi; r = 2.3 * min(max(now, 0.) / .16, 1.) ** .6 * (1 + .06 * np.sin(3 * a + 1) + .04 * np.sin(7 * a)); c = C.mean(0); q = np.array([0., .7, .93, 1.]); h = np.array([.12, .12, .07, 0.]); return np.stack([c[0] + r[None] * q[:, None] * np.cos(a), -(.02 + np.repeat(h[:, None], k, 1)), c[1] + r[None] * q[:, None] * np.sin(a)], -1).reshape(-1, 3)
def sheet(now): return np.concatenate([ribbon(now).reshape(-1, 3), blot(now)])
_f = {}; PENK = 14. / 1.34; AXIS = np.array([.50, -.80, .33]) / np.linalg.norm([.50, -.80, .33]); ARM = 70.                 # 펜의 배율(12장 펜과 같은 펜), 몸통이 뻗는 쪽(오른쪽 위, 우리 어깨 너머), 손이 쥔 데까지의 길이
def nib(t):
    """(촉끝, 몸통의 방향). 손은 거의 그대로 있고 촉만 돈다"""
    q = turns(t); C, _ = road(q); C = np.asarray(C); T = np.array([C[0], -(.15 + (DOME + .012) * q) - .2, C[1]]); H = AXIS * ARM + .26 * T; u = H - T; u /= np.linalg.norm(u)
    if t < T0: T = T + u * 96. * (1 - (max(t, 0.) / T0) ** 1.25)
    return T, u
def eye11(M, t): cx, cy, r = ring(t); d = M.F * 14.8 / r; e = M.F * 14.8 / RB[2]; s = (M.D - d) / (M.D - e); return cx, cy, r * 20. / 14.8, M.CAMX * (1 - s), M.HC + (M.ZC - M.HC) * s
def m_ink():
    n = K.N('marker ink'); a = n('Attribute', attribute_name='uvw').outputs['Vector']; g = n('TexNoise', Vector=n('Mapping', [a, None, None, (.16, 3.4, 1.)]), Scale=1., Detail=5, Roughness=.62).outputs[0]; return n.out(n.bsdf(Base_Color=(.0036, .0032, .0050), Roughness=n.map(g, .3, .7, .24, .42), Specular_IOR_Level=.5, Normal=n.bump(g, .55, .16)))
def out_build(S):
    import p12; V = ribbon(TURNS); n, m = V.shape[:2]; L = _f['rib'][4]; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); a = np.stack(np.broadcast_arrays(L[:, None], np.linspace(-1, 1, m)[None] * WD / 2, (np.arange(n) / n * 40)[:, None]), -1).reshape(-1, 3); k = 40; j = np.arange(k); b = (j + 1) % k; o = (np.arange(3) * k)[:, None]; F = np.concatenate([np.stack([i, i + 1, i + m + 1, i + m], 1), np.stack([j + o, b + o, b + o + k, j + o + k], -1).reshape(-1, 4) + n * m]); S['ink'] = K.mesh('ink strokes', sheet(TURNS), F, m_ink(), attrs=dict(uvw=np.concatenate([a, np.zeros((4 * k, 3))]).astype(np.float32))); S['ink'].location = (0, 0, S['page'].ZC); S['pen'] = p12.pen((0, 0, 0), 26., p12.PEND, (0., 0.)); S['pen'].rotation_mode = 'QUATERNION'
def out_pose(S, t):
    from mathutils import Matrix; M = S['page']; M.pose(S, 0.)
    if t > 1e-6: M.frame(*eye11(M, t))
    z = S['tail']; S['launch'].location = (z[0], z[1], z[2] + 34. * max(t, 0.) ** 1.25); K.move(S['ink'], sheet(turns(t))); T, u = nib(t); x = np.cross([0, 0, 1.], u); x /= np.linalg.norm(x); m = np.eye(4); m[:3, :3] = np.stack([x, np.cross(u, x), u], 1) * PENK; m[:3, 3] = T + [0, 0, M.ZC]; S['pen'].matrix_basis = Matrix(m.tolist())
def out_post(S, L, t):
    rgb = S['page'].post(S, L, t); k = clip01((t - .50) / .075); k = k * k * (3 - 2 * k); return (rgb * (1 - k) + INK * k * (L['z'] < 90)[..., None] + rgb * k * (L['z'] >= 90)[..., None]).astype(np.float32)
# ---------------------------------------------------------------- 12장
def rel(e): return math.sin(math.radians(30.313)) / math.sin(math.radians(e))                    # 종이를 세로로 눌러 어느 높이에서 보아도 동그라미로 보이게
def elev(t): return 30.313 + 47. * (1 - clip01((t - TC) / 1.72)) ** 2.7
def roll(t): return -.24 * (1 - clip01((t - TC) / 1.6)) ** 2.6
def eye(e, dist): a = math.radians(e); return np.array([-.041 * dist / 14.294, -math.cos(a) * dist, math.sin(a) * dist])
def view(loc, yaw, pitch, roll, P, lens=18.):
    f = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)]); r = np.array([math.cos(yaw), -math.sin(yaw), 0.]); u = np.cross(r, f); r, u = r * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - r * math.sin(roll); q = P - loc; z = np.maximum(q @ f, .05); F = lens / 36 * 1280; return np.stack([640 + q @ r / z * F, 360 - q @ u / z * F], 1)
def path(M):
    """때마다의 카메라: 동그라미가 ring(t) 에 놓이도록 거꾸로 풀어 둔 표"""
    if 'path' in _f: return _f['path']
    from scipy.optimize import least_squares; from scipy.interpolate import CubicSpline
    C = M.Q; d = C['look'] - C['loc']; d /= np.linalg.norm(d); x = np.array([math.atan2(d[0], d[1]), math.asin(d[2]), math.log(np.linalg.norm(C['loc']))]); th = np.linspace(0, 2 * np.pi, 41)[:-1]; T = np.linspace(DUR, TC, 100); X = []
    for t in T:
        e = elev(t); P = np.stack([M.A0 * np.cos(th), M.B0 * rel(e) * np.sin(th), 0 * th], 1); g = ring(max(t, TC)); ro = roll(t)
        def f(v): c = K.circle_fit(view(eye(e, math.exp(v[2])), v[0], v[1], ro, P)); return [(c[0] - g[0]) / 100, (c[1] - g[1]) / 100, (c[2] - g[2]) / 100]
        x = least_squares(f, x, xtol=1e-12, ftol=1e-12).x; X.append(x)
    _f['path'] = CubicSpline(T[::-1], np.array(X)[::-1]); return _f['path']
def eye12(M, t): yaw, pit, ld = path(M)(min(max(t, TC), DUR)); return eye(elev(t), math.exp(ld)), yaw, pit, roll(t)
def along(t): return 1 - .76 * (1 - clip01((t - TC) / (TS - TC))) ** 2.2                                                 # 마지막 획: 테두리를 타고 올라와 스르르 멎는다 (0..1)
def lift(t):
    """펜촉의 높이(m)와 비킨 거리, 기운 각에 더할 것(도: 앞뒤, 옆): 획을 마치고 살짝 들렸다가 톡, 비스듬히 기댄다"""
    u = clip01((t - TS - .02) / (TP - TS - .02)); a = t - TP; h = 1.35 * math.sin(math.pi * u ** .72) if 0 < u < 1 else .17 * math.exp(-a * 11) * abs(math.sin(a * 15)) if a >= 0 else 0.; s = math.sin(math.pi * u) if u < 1 else 0.; w = math.exp(-max(a, 0) * 6.5) * math.cos(max(a, 0) * 17) if a >= 0 else 1.; g = (1 - clip01((t - TC) / (TS - TC))) ** 1.5; return h, (.55 * s, .12 * s), (5. * g - 2.5 * s, -(4.2 * min(u * 1.6, 1.) * w if u > 0 else 0.))
def in_build(S):
    o = bpy.data.objects; M = S['page']; S['flat'] = [S[n] for n in ('paper', 'wall', 'rimfuzz', 'fuzz', 'edge', 'stroke')] + [o['rimfuzz ink']]; S['nib0'] = np.array(S['pen'].location); S['rot0'] = tuple(S['pen'].rotation_euler); S['me0'] = np.array(S['me'].location); m = S['stroke'].data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); C, u = M.arc(S['nib0']); k = len(v) // 3 // 13; S['ink0'] = v.reshape(k, 13, 3).astype(float); S['inku'] = np.r_[u, 1 + np.arange(1, k - len(u) + 1) * 1e-3]; S['road'] = (C, u)
def in_pose(S, t):
    M = S['page']; M.pose(S, 0.); end = t >= DUR - 1e-6; sy = 1. if end else rel(elev(t)); Q = np.array([1, sy, 1])
    for x in S['flat']: x.scale = (1, sy, 1)
    S['me'].location = tuple(S['me0'] * Q)
    if not end: loc, yaw, pit, ro = eye12(M, t); f = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)]); a = t - TP; loc = loc + np.array([0, 0, .022 * math.exp(-13 * a) * math.sin(55 * a) if a > 0 else 0.]); K.camera(tuple(loc), tuple(loc + f * 10), lens=18., roll=ro, clip=(.1, 20000))
    C, u = S['road']; v = 1. if end else along(t); c = np.array([np.interp(v, u, C[:, 0]), np.interp(v, u, C[:, 1])]); V = S['ink0'].copy()
    if v < 1 - 1e-6: g = S['inku'] > v; z = np.interp(v, u, S['ink0'][:len(u), 6, 2]); V[g] = [c[0], c[1], z]
    K.move(S['stroke'], V.reshape(-1, 3)); h, (dx, dy), (ax, ay) = (0., (0., 0.), (0., 0.)) if end else lift(t); n = np.array([c[0] + dx, (c[1] + dy) * sy, S['nib0'][2] + h]) if not end else S['nib0']; r = S['rot0']; S['pen'].location = tuple(n); S['pen'].rotation_euler = (r[0] + math.radians(ax), r[1] + math.radians(ay), r[2])
def inside(S, L):
    """먹 동그라미 안쪽(구멍 너머)을 보는 자리"""
    M = S['page']; c = np.array(K.SC().camera.location, np.float32); d = K.where(np.ones_like(L['z'])) - c; s = -c[2] / np.where(np.abs(d[..., 2]) < 1e-6, -1e-6, d[..., 2]); X = c[0] + d[..., 0] * s; Yy = (c[1] + d[..., 1] * s) / S['flat'][0].scale[1]; q = np.hypot(X / M.A0, Yy / M.B0) / M.HOLE; return np.clip((1.004 - q) / .012 + .5, 0, 1) * (s > 0) * (L['z'] > s * 1.0001), q
def in_post(S, L, t):
    M = S['page']; o = float(FL.ease(t, 1.50, 2.24, 1.7)); rgb = M.post(S, L, t, clock=float(FL.ease(t, 1.7, DUR, 1.6)), way=o, star=o)
    if o < .999: m, q = inside(S, L); dep = np.clip((o * 1.5 - .5 * np.clip(q, 0, 1) ** 2), 0, 1); rgb = rgb * (1 - m * (1 - dep))[..., None] + (INK * (m * (1 - dep))[..., None])
    a = t - TP
    if 0 < a < .6:                                                          # 펜이 톡 앉으며 이는 종이 먼지
        g = np.random.default_rng(5); n = 240; w = g.uniform(0, 6.283, n); v = g.uniform(.2, 1., n) ** 1.6 * 4.6; f = g.uniform(.2, 1., n); r0 = .40 + v * (1 - math.exp(-5 * a)) * .42; P = S['nib0'] * [1, S['flat'][0].scale[1], 1] + np.stack([np.cos(w) * r0, np.sin(w) * r0, .05 + f * 1.9 * a - 2.8 * a * a * f], 1); P[:, 2] = np.maximum(P[:, 2], .02); c = np.array([1., .86, .66]) * (g.uniform(.15, 1., n) ** 2 * .40 * (1 - a / .6) ** 1.5 * min(a / .03, 1.))[:, None]; rgb = K.sparks(rgb.astype(np.float32), L['z'], P, .012 * (.5 + f), c, soft=.6)
    return rgb
def look(t, LK): return LK['out'] if t < TC - 1e-6 else LK['in']                   # 온 화면이 까만 순간에 바꾼다
SHOTS = {'in': dict(scene='p12', t=(TC, DUR), pose=in_pose, build=in_build, post=in_post, key=30), 'out': dict(scene='p11', t=(0, TC), pose=out_pose, build=out_build, post=out_post, key=60, steady=False)}
if __name__ == '__main__': FL.main(globals())
