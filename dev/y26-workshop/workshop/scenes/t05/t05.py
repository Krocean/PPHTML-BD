"""넘김 4→5: 지구 그림자가 달에서 벗겨지고, 카메라가 지붕을 넘어 달로 날아오른다. 소나무 언덕이 아래에서 올라오고 늑대가 능선에 선다.
달은 두 장면 위에 한 번만 그린다(mix). 두 카메라는 달을 같은 화면 자리에 두도록 매 순간 고개를 맞춘다(aim)."""
import sys, os, math; _H = os.path.dirname(os.path.abspath(__file__)); Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p04', Y + '/scenes/p05', _H]
import film as FL, k26 as K, numpy as np, cv2, moon, alpha, p04, p05, wolf, gate, flora, people, bpy
from scipy.interpolate import CubicHermiteSpline
DUR = 2.4; F0 = 1280 / 36.
CUES = [(0., 'crowd', .9), (.10, 'shimmer', .6), (.55, 'rush', 1.), (1.0, 'hit', .45), (1.75, 'shimmer', .35)]
def spl(keys, t):
    """열쇠 (초, 값들) 을 매끈하게 잇는다. 처음과 끝은 속도 0"""
    X = np.array([k[0] for k in keys], float); V = np.array([np.atleast_1d(k[1]) for k in keys], float); D = np.zeros_like(V)
    for i in range(1, len(X) - 1): a, b = (V[i] - V[i - 1]) / (X[i] - X[i - 1]), (V[i + 1] - V[i]) / (X[i + 1] - X[i]); D[i] = (a * (X[i + 1] - X[i]) + b * (X[i] - X[i - 1])) / (X[i + 1] - X[i - 1])
    v = CubicHermiteSpline(X, V, D)(min(max(t, X[0]), X[-1])); return v if len(v) > 1 else float(v[0])
_R = {}
def rest():
    """두 장의 쉬는 그림에서 달이 있는 방위각·높이각·화면 자리·겉보기 크기"""
    if not _R:
        c = K.SC().camera; keep = c and (c.location.copy(), c.rotation_quaternion.copy(), c.data.lens, c.data.shift_x, c.data.shift_y, c.data.clip_start, c.data.clip_end)
        for n, m, o, pose in (('a', p04, p04.CAM, lambda: K.camera(tuple(p04.CAM), tuple(p04.CAM + [0, 1, 0]), lens=p04.LENS, shift=(0, (p04.HOR - 360) / 1280), clip=(.1, 20000))), ('b', p05, np.zeros(3), lambda: p05.pose(None, 0.))):
            pose(); m._fit(); pose(); d = m.MC - o; D = np.linalg.norm(d); d = d / D; q = K.px(m.MC[None])[0][0]; _R[n] = dict(az=math.atan2(d[0], d[1]), el=math.asin(d[2]), c=q, rho=math.asin(m.MR / D))
        if keep: c = K.SC().camera; c.location, c.rotation_quaternion, c.data.lens, c.data.shift_x, c.data.shift_y, c.data.clip_start, c.data.clip_end = keep; K.bpy.context.view_layer.update()
    return _R
# ---------------------------------------------------------------- 모두가 함께 쓰는 길
lens = lambda t: spl([(0, 40.), (.85, 30.), (1.45, 37.), (DUR, 50.)], t)
shift = lambda t: spl([(0, (p04.HOR - 360) / 1280), (1.2, 0.), (DUR, 0.)], t)
def circle(t):
    """달의 화면 자리 (x, y, 겉보기 반지름 px)"""
    r = rest(); a, b = r['a'], r['b']; ra, rb = p04.LENS * F0 * math.tan(a['rho']), p05.LENS * F0 * math.tan(b['rho']); return spl([(0, (*a['c'], ra)), (.50, (812, 300, 284)), (1.05, (642, 350, 340)), (1.60, (482, 356, 336)), (DUR, (*b['c'], rb))], t)
def aim(t, az):
    """달(방위각 az)이 circle(t) 에 오도록 고개를 돌린 눈길"""
    r = rest(); u_ = FL.ease(t, 0, DUR, 2.); el = r['a']['el'] * (1 - u_) + r['b']['el'] * u_; f = lens(t) * F0; x, y, _ = circle(t); u = (x - 640) / f; v = -(y - 360) / f + shift(t) * 1280 / f; th = math.asin(math.sin(el) * math.sqrt(1 + u * u + v * v) / math.sqrt(1 + v * v)) - math.atan(v); ps = az - math.atan2(u, math.cos(th) - v * math.sin(th)); return np.array([math.sin(ps) * math.cos(th), math.cos(ps) * math.cos(th), math.sin(th)])
def cam(t, az, loc): loc = np.asarray(loc, float); return K.camera(tuple(loc), tuple(loc + aim(t, az)), lens=lens(t), shift=(0, shift(t)), clip=(.1, 20000))
mixc = lambda a, b, u: np.array(a, 'f4') * (1 - u) + np.array(b, 'f4') * u
cool = lambda t: FL.ease(t, .28, 1.05, 1.9)                                                  # 붉은 밤이 푸른 밤으로
tall = lambda t: 1 + 1.3 * (1 - FL.ease(t, 1.20, 2.15, 1.8))                                 # 높이 날 때는 산도 높게 선다. 쉬는 그림에서는 1
fade = lambda t: FL.ease(t, .96, 1.30, 1.6)                                                  # 4장에서 5장으로 넘어가는 정도
def dew(t, w, h):
    """안개의 빛깔 (h,w,3): 달 둘레가 밝다"""
    x, y, q = circle(t); Yy, X = np.mgrid[0:h, 0:w].astype('f4') * (1280 / w); m = np.exp(-(np.hypot(X - x, Yy - y) / (1.25 * q)) ** 2)[..., None]; c = np.array(K.SC().camera.location, 'f4'); D = K.where(np.ones((h, w), 'f4')) - c; H = np.hypot(D[..., 0], D[..., 1]); el = D[..., 2] / H; r = np.clip((c[2] + 4) / np.maximum(-el, 1e-3), 8, 2500); P = np.stack([np.arctan2(D[..., 0], D[..., 1]) * 1.5 + .02 * t, np.log(r) * 1.25, 0 * r + .25 * t], -1); n = people.noise(P, 1., (3, 1, 4)) + .55 * people.noise(P, 2.3, (1, 6, 2)) + .3 * people.noise(P, 5.2, (4, 2, 1)); m = m + (.26 * n * np.clip(-el * 90, 0, 1) * np.exp(-r / 1400.))[..., None] * (.35 + m); return (np.array([.016, .0208, .0298], 'f4') * (1 + 2.5 * m)) * mixc((1.9, .52, .28), (1., 1., 1.), cool(t))
def mist(F, a, Z, amt, dist, col, height, base, start, f, t=0., far=None):
    """땅에 깔린 안개(덮는 정도까지 함께). 모두 깊이로 계산한다. f = 뭉치의 잦기(1/m), 멀수록 고르게. far=(시작 m, 거리 m) 을 주면 먼 땅과 산의 발치가 안개에 잠긴다"""
    if amt < .004: return F, a
    h, w = Z.shape; z = np.where(a > .5, Z, 3000.).astype('f4'); q = cv2.resize(z, (w // 2, h // 2), interpolation=cv2.INTER_NEAREST); P = K.where(q).astype('f4') * f; P[..., 2] = t * .3; n = people.noise(P, 1., (3, 1, 2)) + .5 * people.noise(P, 2.3, (1, 4, 2)) + .25 * people.noise(P, 5.1, (2, 2, 5)); n = 1 + (.42 * n - .20) * np.exp(-(q / 170.) ** 2); n = cv2.resize(np.clip(n, .12, 1.25).astype('f4'), (w, h), interpolation=cv2.INTER_LINEAR); one = np.ones((h, w, 1), 'f4')
    H = lambda L, c: K.haze(L, z, dist, c, height=height, base=base, start=start, amount=np.clip(amt * n, 0, .985)); F, a = H(F, col), 1 - (1 - a) * H(one, (0., 0., 0.))[..., 0]
    if far: W_ = K.where(z); g = W_[..., 0] / np.maximum(W_[..., 1], 1.); q = np.stack([g * 2.6, 0 * g + t * .10, 0 * g], -1); b = people.noise(q, 1., (5, 1, 3)) + .5 * people.noise(q, 2.7, (2, 4, 1)) + .3 * people.noise(q, 7., (1, 2, 6)); low = np.exp(-np.maximum(W_[..., 2] + 2 - z * .0065 * b, 0) / (z * .0115)); low = np.where(z > 400, low, 1.); G = lambda L, c: K.haze(L, z, far[1], c, start=far[0], amount=amt * low); F, a = G(F, col), 1 - (1 - a) * G(one, (0., 0., 0.))[..., 0]
    return F, a
_CR = []
def crests():
    """5장의 먼 산줄기(p05.ranges 와 같은 식)의 꼭대기 점들. 넓게 날 때 끝이 드러나지 않게 더 길게"""
    if not _CR:
        px = np.linspace(-1700, 2900, 1800)
        for i, (d, y, amp, f) in enumerate([(430., 606, 26, 5.), (900., 590, 34, 3.4), (2000., 583, 30, 2.6), (3500., 578, 16, 2.)]): q = np.c_[px / 1280 * f, 0 * px + i * 3.7, 0 * px]; n = people.noise(q, 1., (i, 1, 0)) + .5 * people.noise(q, 2.1, (1, i, 0)) + .25 * people.noise(q, 4.7, (2, 1, i)) + .10 * people.noise(q, 11., (2, 3, i)) + .05 * people.noise(q, 29., (0, 3, i)); py = y - amp * (n * .55 + .25); v = p05._f + np.array([1., 0, 0]) * ((px - 640) / p05.F)[:, None] - p05._u * ((py - 360) / p05.F)[:, None]; _CR.append(v * (d / v[:, 1])[:, None])
    return _CR
def far(t, w, h, thin=1.):
    """궁궐 뒤에 미리 세워 두는 5장의 먼 산과 엷은 안개: (미리 곱한 빛, 덮는 정도). 달은 처음부터 이 산 너머로 진다"""
    cam(t, rest()['b']['az'], loc5(t)); k = w / 1280; cz = K.SC().camera.location.z; up = FL.ease(t, .16, .62, 1.7); Z = np.full((h, w), 4000., 'f4'); cov = np.zeros((h, w), 'f4'); xs = np.arange(w, dtype='f4')
    for T in reversed(crests()):
        P = T * [1, 1, tall(t)]; dz = P[:, 2] - cz; P[:, 2] = cz + np.maximum(dz, 0) * up + np.minimum(dz, 0); q, zz = K.px(P); q = q * k; ok = zz > 1; q, zz = q[ok], zz[ok]; g = np.r_[q, [[q[-1, 0], 4 * h], [q[0, 0], 4 * h]]]; m = np.zeros((h, w), 'u1'); cv2.fillPoly(m, [np.round(np.clip(g, -3e4, 3e4) * 256).astype('i4')], 255, cv2.LINE_AA, 8); m = m.astype('f4') / 255; Z = np.where(m > .5, np.interp(xs, q[:, 0], zz).astype('f4')[None], Z); cov = np.maximum(cov, m)
    Z = np.where(cov > .5, cv2.GaussianBlur(Z, (3, 3), 0), Z); u = FL.ease(t, .16, .60, 1.6) * thin; F, a = p05.fore(None, dict(rgb=np.zeros((h, w, 3), 'f4'), z=Z, a=cov), t, u); F = F * mixc((1.9, .52, .28), (1., 1., 1.), cool(t)); return mist(F, a, Z, .96 * (1 - FL.ease(t, 1.32, 2.12, 1.7)) * u, 3.4, dew(t, w, h), 1.7, -3.6, 9., .045, t, (40., 60.))
# ---------------------------------------------------------------- 4장: 응원봉의 바다를 스치고 지붕을 넘는다
def hall(name, W, D, z, M):
    """문 뒤에 이어지는 전각과 행각: 기왓골, 흰 마루, 불 켜진 창"""
    R = gate.Roof(W, D, z, .45, .2, W - 1.5, D - 1.4, None, .44, .12); A = gate.Acc()
    for sd in range(4):
        L = W if sd % 2 == 0 else D; dm = (lambda x: np.where(np.abs(x) < W - D, D, L - np.abs(x))) if sd % 2 == 0 else (lambda x: L - np.abs(x)); x, h, _ = gate._ribs(-L + .02, L - .02); m = 8; v = np.linspace(0, 1, m)[:, None]; e = np.maximum(dm(x), .02)[None]; G = R.pt(sd, np.repeat(x[None], m, 0), v * e); G[..., 2] += h * np.clip(e / .5, 0, 1); A.grid('tile', G); xs = np.linspace(-L, L, 30); q = R.pt(sd, xs, 0.); A.grid('drip', np.stack([q - [0, 0, .24], q])); A.grid('soffit', np.stack([R.pt(sd, np.clip(xs, -L + 1.4, L - 1.4), 1.5) - [0, 0, .7], q - [0, 0, .24]]))
    for sx in (-1, 1):
        for sy in (-1, 1): d = np.linspace(D, .15, 16); p = R.pt(0, W - d, d); p[:, 0] = (W + .2 - d * 1.03) * sx; p[:, 1] = -(D + .2 - d * 1.03) * -sy; R.ridge(A, p, .34, .26)
    gate.main_ridge(A, R); A.box('red', (0, 0, z / 2), (2 * W - 3., 2 * D - 2.8, z)); n = max(2, int(W / 1.5))
    for i in range(n): xx = (i + .5) / n * (2 * W - 3.4) - (W - 1.7); [A.box('paper', (xx, sy * (D - 1.36), z * .46), ((2 * W - 3.4) / n * .72, .1, z * .62)) for sy in (-1, 1)]
    r = bpy.data.objects.new(name, None); K.link(r); A.out(M, r, ('tile', 'lime')); return r
def palace(S):
    M = S['mats']; M['paper'] = K.glow('paper', (1., .46, .14), .9); M['paper'].cycles.emission_sampling = 'NONE'; n = K.N('yard'); c = n.coord(); e = n('TexNoise', Vector=c, Scale=.10, Detail=9, Roughness=.62); b = n('TexNoise', Vector=c, Scale=2.4, Detail=6); yard = n.out(n.bsdf(Base_Color=n.mix(n.map(e.outputs[0], .36, .66), (.026, .024, .021), (.050, .046, .040)), Roughness=.96, Specular_IOR_Level=.06, Normal=n.bump(b.outputs[0], .5, .06)))
    xs, ys = np.linspace(-2600, 2600, 27), np.r_[14., 60, 120, 200, 320, 500, 800, 1300, 2000, 3200]; X, Y_ = np.meshgrid(xs, ys); i = np.arange(len(ys) - 1)[:, None] * len(xs) + np.arange(len(xs) - 1)[None]; i = i.ravel(); S['yard'] = K.mesh('yard', np.stack([X.ravel(), Y_.ravel(), 0 * X.ravel() + .04], 1), np.stack([i, i + 1, i + 1 + len(xs), i + len(xs)], 1), yard, smooth=False)          # 문 뒤의 마당: 윤기 없는 마사토. 지평선까지 이어져 안개에 잠긴다
    S['eodo'] = K.mesh('eodo', np.array([(-3.4, 14, .10), (3.4, 14, .10), (3.4, 55, .10), (-3.4, 55, .10), (-3.4, 70, .10), (3.4, 70, .10), (3.4, 114, .10), (-3.4, 114, .10), (-3.4, 130, .10), (3.4, 130, .10), (3.4, 187, .10), (-3.4, 187, .10)]), np.array([[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]]), gate.paint('eodo', (.105, .099, .091), .85, .4, .15), smooth=False)          # 가운데 길(어도)
    H = hall('hall', 9., 5., 3.4, M); C = hall('corr', 26., 2.5, 2.5, M); g = np.random.default_rng(12); out = []
    def put(src, x, y, s, r=0.): o = src if not out or (src is C and not any(q[0] is C for q in out)) else flora.plant(src, f'pal{len(out)}', (0, 0, 0)); out.append((src, o)); o.location = (x, y, 0); o.scale = (s,) * 3; o.rotation_euler[2] = r
    put(H, 0, 62, 1.25); put(C, 40, 62, .92); put(C, -40, 62, .92); [put(C, sx * 64, y, .92, math.pi / 2) for sx in (-1, 1) for y in (88, 134, 182)]; put(H, 0, 122, 1.3); put(C, 40, 122, .92); put(C, -40, 122, .92); put(H, 0, 196, 1.42); put(C, 40, 236, .92); put(C, -40, 236, .92)
    for i in range(44):
        for _ in range(30):
            x, y = g.uniform(-190, 190), g.uniform(40, 420)
            if abs(x) > 72 or y > 262: break
        put(H, x, y, g.uniform(.46, .60), 0. if g.random() < .6 else math.pi / 2)
    for i in range(60): x, y = g.uniform(-170, 170), g.uniform(48, 400); o = flora.plant(S['pines'][i % 2], f'pq{i}', (x if abs(x) > 30 else x + 90, y, -.4)); o.scale = (g.uniform(.38, .56),) * 3
def loc4(t): return spl([(0, p04.CAM), (.48, (-14.8, -90., 10.5)), (.92, (-8., -16., 24.6)), (1.35, (-2., 74., 36.)), (1.6, (-1., 110., 40.))], t)
def out_pose(S, t):
    p04.pose(S, 0.); cam(t, rest()['a']['az'], loc4(t)); u = cool(t); a = S['lamp0']; S['hills'].location.z = -70. * FL.ease(t, .1, .7, 1.6)
    S['moonlight'].data.color = tuple(mixc((1., .20, .06), (.80, .90, 1.), u)); S['moonlight'].data.energy = a[0] * (1 + .9 * u); S['rim'].data.color = tuple(mixc((1., .34, .17), (.78, .88, 1.), u)); S['rim'].data.energy = a[1] * (1 + 1.4 * u)
    n = S['mirror_moon'].data.materials[0].node_tree.nodes['Emission']; n.inputs['Strength'].default_value = .85 * (1 - FL.ease(t, .12, .85, 1.6))                 # 돌바닥에 비친 붉은 달도 함께 사그라든다
def out_build(S):
    P = S['lights'][0]; r = np.hypot(P[:, 0] - p04.CX, P[:, 1] - p04.CY - 20); S['glow'] = lambda t: 1 + 2.6 * np.exp(-((r - 15 - 190 * max(t, 0)) / 13) ** 2) * min(max(t, 0) / .06, 1.)              # 누르면 빛의 물결이 앞에서 문 쪽으로 달려간다
    S['lamp0'] = (S['moonlight'].data.energy, S['rim'].data.energy); palace(S)
def out_post(S, L, t):
    F, a = p04.fore(S, L, t); v = FL.ease(t, .90, 1.24, 1.5); F, S['A'] = mist(F, a, L['z'], .96 * FL.ease(t, .12, .60, 1.6) + .025 * v, 20. * (1 - .86 * v), dew(t, *a.shape[::-1]), 3.4 + 1.6 * v, -.5, 122. - 114 * v, .021, t); return F            # 넘어가기 직전에 안개가 궁궐을 먼 데서부터 삼킨다
# ---------------------------------------------------------------- 5장: 언덕이 올라온다
def loc5(t): return spl([(.8, (-1.6, -14., 21.)), (1.35, (-.8, -6.5, 8.2)), (1.85, (-.15, -1.3, 1.45)), (DUR, (0., 0., 0.))], t)
WALK = 2.15; STRIDE = 1.75 * p05.WOLF[3]
def step(t):
    """늑대: 쉬는 자리까지 남은 거리 (m)"""
    return WALK * (1 - FL.settle(t, 1.25, 2.18, 2.2))
def in_build(S): S['lamp0'] = S['moonlight'].data.energy; S['w0'] = np.array(S['wolf'].location); S['wa'] = S['wolf'].rotation_euler[2]
def in_pose(S, t):
    p05.pose(S, 0.); cam(t, rest()['b']['az'], loc5(t)); S['moonlight'].data.energy = S['lamp0'] * (.28 + .72 * FL.ease(t, 1.25, 2.1, 1.6)); s = step(t); a = S['wa']; [setattr(o.scale, 'z', tall(t)) for o in S['ranges']]; up = -.62 * FL.ease(s, .55, 2.0, 1.6); S['wolf'].location = tuple(S['w0'] + [-s * math.cos(a), -s * math.sin(a), up])
    if S.get('fast'): return
    u = FL.ease(t, 1.92, DUR, 1.7); w = FL.ease(t, 1.80, 2.16, 1.6); g = wolf.A.wolf((.25 - s / STRIDE) % 1., 'trot'); S['W'].set(wolf.still(.1, 1.) if t >= DUR - 1e-6 else wolf.mix(g, wolf.still(.1, u), w))
def in_post(S, L, t):
    F, a = p05.fore(S, L, t); F, S['A'] = mist(F, a, L['z'], .96 * (1 - FL.ease(t, 1.32, 2.12, 1.7)), 3.4, dew(t, *a.shape[::-1]), 1.7, -3.6, 9., .045, t, (40., 60.)); return F
SHOTS = alpha.use({'out': dict(row=1, scene='p04', t=(0., 1.34), pose=out_pose, build=out_build, post=out_post, cut=lambda S, L, t: S['A'], key=24), 'in': dict(row=1, scene='p05', t=(.96, DUR), pose=in_pose, build=in_build, post=in_post, cut=lambda S, L, t: S['A'], key=18)})
# ---------------------------------------------------------------- 달과 하늘, 그리고 겹치기
def shadow(t):
    """지구 그림자의 가운데: 오른쪽 아래로 물러난다"""
    e = np.array(p04.ECL); n = np.linalg.norm(e); return e / n * (n + (1 + 2.62 + .42 - n) * FL.ease(t, .02, 1.50, 1.7))
def back(t, w, h):
    r = rest(); x, y, q = circle(t); cam(t, r['b']['az'], (0, 0, 0)); f = lens(t) * F0; rho = math.atan(q / f); az, u_ = r['b']['az'], FL.ease(t, 0, DUR, 2.); el = r['a']['el'] * (1 - u_) + r['b']['el'] * u_; C = np.array([math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)]) * 4000.; R = 4000. * math.sin(rho); rot = moon.facing(C, tilt=p04.TILT); k = w / 1280; E = shadow(t); ss = 2 if w > 700 else 3
    Yy, Xx = np.mgrid[0:h, 0:w].astype('f4') / k; X, Y_ = (Xx - x) / q, -(Yy - y) / q; d = np.hypot(X - E[0], Y_ - E[1]) / 2.62; go = FL.ease(t, 0, .24, 1.5); lo = .982 - .062 * go; s = np.clip((d - lo) / .085, 0, 1); s = (s * s * (3 - 2 * s))[..., None]
    ma = None; L = np.zeros((h, w, 3), 'f4')
    if s.min() < 1: A, ma = moon.disc(w, h, C, R, rot, eclipse=tuple(E), mix=0., gain=2.0, ss=ss, dmax=1.1 - .17 * go); L += A * (1 - s)
    if s.max() > 0: A, ma = moon.disc(w, h, C, R, rot, sun=moon.SUN, gain=1.22, ss=ss); L += A * s + np.minimum(A, .6) * (np.exp(-((d - lo - .075) / .032) ** 2) * go * (1 - FL.ease(t, 1.0, 1.4)))[..., None] * np.array([.95, 1.25, 1.30], 'f4')      # 그림자의 가장자리에 옅은 청록 빛
    hy = K.px(np.array([[math.sin(az), math.cos(az), 0.]]) * 1e6)[0][0][1]; cut = np.clip((hy - Yy) * k + .5, 0, 1); ma = ma * cut; L = L * cut[..., None]                                  # 달은 언제나 지평선 뒤에서 잘린다
    z4 = f / (p04.LENS * F0); u = cool(t); o = np.zeros((h, w, 3), 'f4')
    if u < 1: sk, g = p04.heaven(w, h, hy, z4); o += (1 - u) * p04.veil(sk, g, L, ma)
    if u > 0: o += u * (p05.heaven(w, h, rot, (x, y, q), FL.ease(t, .7, 1.8, 2.)) * (1 - ma[..., None]) + L)
    v = (circle(t + .008)[:2] - circle(t - .008)[:2]) / .016 / 60 * k
    c_, a_ = (0, 0) if t <= .04 or t >= 1.9 else far(t, w, h, 1 - fade(t)); q_ = FL.ease(t, .04, .24) * (1 - FL.ease(t, 1.42, 1.88)); o = o if t <= .04 or t >= 1.9 else o * (1 - a_[..., None] * q_) + c_ * q_
    if np.hypot(*v) > 1.5: o = FL.T.smear(o, np.broadcast_to(v.astype('f4'), (h, w, 2)).copy(), .55)
    return o
def mix(t, G):
    h, w = next(iter(G.values()))['a'].shape if G else (270, 480); o = back(t, w, h); u = fade(t) if 'in' in G else 0.; u = 1. if 'out' not in G else u; F = np.zeros((h, w, 3), 'f4'); A = np.zeros((h, w, 1), 'f4')
    for n, k in (('out', 1 - u), ('in', u)):
        if n in G and k > 0: F += G[n]['rgb'] * k; A += G[n]['a'][..., None] * k
    return o * (1 - A) + F
if __name__ == '__main__': FL.main(globals())
