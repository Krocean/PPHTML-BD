f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/lamb13.py'; s = open(f).read(); i = s.index('import sys, os, math, time;'); j = s.index('# ------------------------------------------------------------------ 무대: 13장'); head, tail = s[:i], s[j:]
mid = r'''import sys, os, math, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + d for d in ('/k', '/assets', '/scenes/p13')]
import k26 as K, animals as A, sea, numpy as np, cv2, bpy; from mathutils import Matrix
FPS, N, LOOP = 30, 240, (150, 240); REG = (207, 576, 408, 720); BOX = dict(lamb=(228, 576), low=(210, 600)); X3 = 3                      # REG: 그리는 자리(1280 기준 px), BOX: 잘라 낼 180x120 상자의 왼쪽 위
UNIT = .72; HOME, BORN = (316, 690.5), (359, 685.5)                                                                                       # 어깨 높이(m), 쉬는 자리와 태어나는 자리(px)
rad = math.radians; sin2 = lambda x: math.sin(2 * math.pi * x); e = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0.), 1.))
bump = lambda t, a, b, c: e(t, a, b) * (1 - e(t, b, c)); hold = lambda t, a, b, c, d: e(t, a, b) * (1 - e(t, c, d)); NW, AR = A._NW, A._AR
# ------------------------------------------------------------------ 움직임: 초 -> 몸의 상태. 몸이 향한 쪽 psi: 0 = 우리 쪽, -90 = 화면 왼쪽, 90 = 오른쪽, 180 = 바다
REST, UP, SUNW = -56., 26., 106.; HOP = [(.50, .84, .62, .30, .215), (.95, 1.21, .30, .09, .150), (1.31, 1.50, .09, .0, .075)]; TURN = (3.66, 3.98, .17); LOOKME, LOOKSUN = 64., 146.
def state(t):
    q = dict(x=0., lift=0., k=1., low=0., psi=REST, pitch=0., hy=12., up=0., hp=0., hr=0., er=0., el=0., tup=0., tsw=0., sh=0., sp=0., air=None, br=sin2((t - 2) / 1.5))
    if t < 2:
        q['br'] *= e(t, 1.70, 1.98); q['x'] = .62; q['psi'] = -84 + (84 + REST) * e(t, 1.24, 1.52); q['k'] = e(t, .45, .60) * (1 + .12 * bump(t, .55, .64, .80)); q['hy'] = 12 * e(t, 1.3, 1.6); q['tup'] = 30 * hold(t, .5, .6, 1.5, 1.7)
        for a, b, x0, x1, h in HOP:
            r = (h / .215) ** .5; q['low'] += .150 * r * bump(t, a - .11, a - .035, a + .02) * (a > .6) + .165 * r * bump(t, b - .012, b + .055, b + .20); q['up'] -= 9 * r * bump(t, b, b + .06, b + .2)
            if t >= a: u = min((t - a) / (b - a), 1); q['x'] = x0 + (x1 - x0) * u
            else: continue
            if u < 1: q['lift'] = 4 * u * (1 - u) * h; q['air'] = u; q['pitch'] = 9 * r * (1 - 2 * u); q['hp'] = -7 * r * (1 - 2 * u); q['er'] = q['el'] = 46 * r * (2 * u - 1) + 8
            l = max(t - b, 0); f = 50 * r * math.exp(-l * 12) * math.cos(l * 32) * (t >= b); q['er'] += f; q['el'] += f
        a = hold(t, 1.56, 1.63, 1.74, 1.93); q['sh'] = a; q['sp'] = (t - 1.56) * 7.5; q['up'] -= 16 * a; q['hp'] -= 8 * a; return q
    u = max(t - 2.12, 0); q['el'] = 60 * math.exp(-u * 7.5) * math.sin(u * 38) * (u > 0); q['hr'] = -6 * bump(t, 2.08, 2.20, 2.44)                # 귀 털기
    a0, a1, h = TURN; q['psi'] = REST + UP * e(t, 2.44, 2.76) + (SUNW - REST - UP) * e(t, a0 - .01, a1 - .01); H = (REST + 12) + (LOOKME - REST - 12) * e(t, 2.42, 2.76) + (98 - LOOKME) * e(t, a0, a1) + (LOOKSUN - 98) * e(t, 4.18, 4.84); q['hy'] = H - q['psi']      # 고개의 방향(화면 기준): '나' -> 해
    lk = hold(t, 2.42, 2.76, 3.46, 3.64); q['up'] = 17 * lk + 15 * e(t, 4.18, 4.84); q['hp'] = 26 * lk + 13 * e(t, 4.24, 4.90); q['hr'] += 17 * bump(t, 2.74, 2.98, 3.28) - 4 * lk
    w = hold(t, 2.84, 2.92, 3.36, 3.54); q['tsw'] = 38 * w * sin2(t * 7.5) + 34 * hold(t, 6.90, 7.00, 7.40, 7.56) * sin2(t * 6); q['tup'] = 34 * hold(t, 2.78, 2.90, 3.5, 3.7) + 26 * bump(t, a0, a0 + .17, a1 + .1) + 16 * hold(t, 6.85, 7.0, 7.4, 7.7)
    q['low'] += .150 * bump(t, 3.46, 3.615, 3.68) + .150 * bump(t, a1 - .012, a1 + .055, a1 + .21); u = (t - a0) / (a1 - a0)                         # 폴짝 돌아선다
    if 0 < u < 1: q['lift'] = 4 * u * (1 - u) * h; q['air'] = u; q['pitch'] = 7 * (1 - 2 * u); q['er'] += 40 * (2 * u - 1) + 6; q['el'] += 40 * (2 * u - 1) + 6
    l = max(t - a1, 0); f = 42 * math.exp(-l * 11) * math.cos(l * 32) * (t >= a1); q['er'] += f; q['el'] += f; q['up'] -= 7 * bump(t, a1, a1 + .06, a1 + .2)
    g = e(t, 4.1, 4.8); q['er'] += g * (3.5 * sin2(t / 1.5 + .2) + 2.5 * sin2(t / .75)); q['el'] += g * (3.5 * sin2(t / 1.5 + .05) + 2.5 * sin2(t / .6 + .3)); u = max(t - 6.1, 0); q['el'] += 52 * math.exp(-u * 7.5) * math.sin(u * 38) * (u > 0); q['hp'] += g * .8 * q['br']; return q
SP = A._sp('lamb'); _w = lambda b: ((SP.wi == SP.ix[b]) * SP.ww).sum(1)
def young(big=1.17, ear=1.22):
    """어린 양답게: 머리와 귀를 조금 크게 (읽어 온 모델의 쉬는 자세만 손본다)"""
    J = SP.J; h = J['head']; w = np.clip(_w('head') + _w('jaw') + _w('earL') + _w('earR'), 0, 1)[:, None]; SP.v = SP.v + w * (big - 1) * (SP.v - h)
    for b in ('jaw', 'earL', 'earR'): J[b] = h + (J[b] - h) * big
    for b in ('earL', 'earR'): SP.v = SP.v + _w(b)[:, None] * (ear - 1) * (SP.v - J[b])
    SP.eye = h + (SP.eye - h) * big; SP.nose = h + (SP.nose - h) * big
young()
def quad(q):
    """상태 -> 뼈마디 -> 그물(어깨 높이 1, 앞 = +x). 발은 땅에 박히고, 뜨면 접힌다"""
    r = A._rad; p = A._merge(A._q0(), z=-.008 + .004 * q['br'] - q['low'], pitch=r(q['pitch'] - 30 * q['low']), flex=r(1. + 26 * q['low'] + .6 * q['br']), neck=r(3. + 1.2 * q['br'] + q['up'] - 40 * q['low']) * NW, necky=r(.68 * q['hy']) * NW, heady=r(.32 * q['hy']), headr=r(q['hr']), head=r(-3. + q['hp'] + 30 * q['low']), tail=r([4 - q['tup'], 4 - .8 * q['tup'], 3 - .5 * q['tup']]), taily=r([.7 * q['tsw'], q['tsw'], 1.2 * q['tsw']]), ear=r([4., 4.]), eary=r([10 - .8 * q['el'], 10 - .8 * q['er']]))
    if q['sh'] > 0: a = q['sh']; p['headr'] = r(24 * a * sin2(q['sp'] + .2)); p['heady'] = p['heady'] + r(14 * a * sin2(q['sp'] + .42)); p['eary'] = r([10 + 58 * a * sin2(q['sp'] + .05), 10 - 58 * a * sin2(q['sp'] + .05)]); p['taily'] = r(np.array([.7, 1., 1.2]) * 40 * a * sin2(q['sp'] - .3))
    p = A._standing(SP, p, (.030, -.030, .030, -.045))
    if q['air'] is not None: u = q['air']; leg = A._pose(SP, A._G['lamb']['hop'], .32 + .58 * u)['leg']; w = .74 * min(1., math.sin(math.pi * u) * 1.7); p['leg'] = p['leg'] * (1 - w) + leg * w
    return A._out('lamb', p, 0., 'stand')
SLOPE = [0., 0.]                                                                                                                                  # 물가를 따라 옮겨 갈 때의 앞뒤·높이 기울기
def turn(f): c, s = math.cos(rad(f)), math.sin(rad(f)); return np.array([[s, c, 0], [-c, s, 0], [0, 0, 1.]])                                        # 열 = 앞, 왼손 쪽, 위
def body(t):
    """t 초의 그물 (m, 쉬는 자리가 원점)"""
    q = state(t); V = quad(q)['v'].copy()
    if q['sh'] > 0:                                                                                                                              # 부르르: 몸통이 길이를 따라 비틀린다. 발은 그대로
        a = np.radians(15 * q['sh']) * np.sin(2 * np.pi * (q['sp'] - .34 * (V[:, 0] + .1))) * np.clip((V[:, 2] - .10) / .45, 0, 1); c, s = np.cos(a), np.sin(a); y, z = V[:, 1].copy(), V[:, 2] - .74; V[:, 1], V[:, 2] = c * y - s * z, s * y + c * z + .74
    V = (V - [-.02, 0, 0]) * UNIT * q['k']; W = V @ turn(q['psi']).T; x = q['x']; return W + [x, SLOPE[0] * x, SLOPE[1] * x + q['lift']], q
# ------------------------------------------------------------------ 재질: 앞은 그늘, 가장자리는 해
def m_core():
    n = K.N('wool shade'); return n.out(n('BsdfDiffuse', Color=(.0075, .0046, .0052)))
def m_wool():
    """곱슬 털 한 올: 뿌리는 어둡고 끝은 붉은 크림빛. 뒤에서 오는 해가 올을 지나며 가장자리가 달아오른다"""
    n = K.N('wool'); h = n('HairInfo'); u, r = h.outputs['Intercept'], h.outputs['Random']; c = n.mix(n.map(u, .25, 1.), (.012, .0065, .0065), n.mix(r, (.62, .27, .14), (.95, .52, .30))); return n.out(n('MixShader', [.62, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)]))
def m_skin(name='skin', col=(.012, .0068, .0062), spec=.30):
    n = K.N(name); return n.out(n.bsdf(Base_Color=col, Roughness=.50, Specular_IOR_Level=spec, Sheen_Weight=.55, Sheen_Roughness=.35, Sheen_Tint=(1., .62, .40, 1)))
def m_ear():
    """얇은 귀: 해가 비쳐 붉다"""
    n = K.N('ear'); return n.out(n('MixShader', [.72, n('BsdfDiffuse', Color=(.05, .022, .016)), n('BsdfTranslucent', Color=(.95, .17, .060))]))
# ------------------------------------------------------------------ 생김새
KP = 8; O = {}; RS = np.random.default_rng(3).random((200, 5)); NSP = 34
def ball(nu=16, nv=11):
    p = np.linspace(0, np.pi, nv)[1:-1]; a = np.arange(nu) / nu * 2 * np.pi; V = np.concatenate([np.stack([np.sin(p)[:, None] * np.cos(a), np.sin(p)[:, None] * np.sin(a), np.repeat(np.cos(p)[:, None], nu, 1)], -1).reshape(-1, 3), [[0, 0, 1], [0, 0, -1]]]); m = nv - 2; i = np.arange(nu); j = (i + 1) % nu; F = [np.stack([r * nu + i, r * nu + nu + i, r * nu + nu + j], 1) for r in range(m - 1)] + [np.stack([r * nu + i, r * nu + nu + j, r * nu + j], 1) for r in range(m - 1)] + [np.stack([0 * i + m * nu, i, j], 1), np.stack([0 * i + m * nu + 1, (m - 1) * nu + j, (m - 1) * nu + i], 1)]; return V, np.concatenate(F)
def make(thin=1.):
    """양 한 마리를 짓는다. thin: 털 수의 비율(시험은 적게)"""
    V, _ = body(5.); F = SP.f.astype(np.int32); part = SP.part[F[:, 0]]; o = O['skin'] = K.mesh('lamb', V, F, m_core()); o.data.materials.append(m_skin()); o.data.materials.append(m_ear()); o.data.polygons.foreach_set('material_index', np.array([0, 0, 1, 1, 1, 1, 2], np.int32)[part]); R = SP.v; g = np.random.default_rng(5); T = R[F]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); zm = T[..., 2].mean(1); xm = T[..., 0].mean(1)
    fur = np.where(part <= 1, 1., 0.) + np.where((part == 2) & (zm > 1.16) & (xm < .44), 1.1, 0) + np.where(((part == 3) | (part == 4)) & (zm > .46), .8, 0); short = np.where(part == 2, .5, 0) + np.where(part == 6, .8, 0) + np.where(((part == 3) | (part == 4)) & (zm <= .46), .45, 0); I, L = [], []
    for w, n, lo, hi in ((fur, 15000, .034, .072), (short, 5200, .007, .015)): n = int(n * thin); I.append(g.choice(len(F), n, p=w * ar / (w * ar).sum())); L.append(g.uniform(lo, hi, n))
    I, L = np.concatenate(I), np.concatenate(L)[:, None, None]; m = len(I); s = np.linspace(0, 1, KP)[None, :, None]; f = g.uniform(0, 6.283, (m, 1, 1)); om = 6.283 * g.uniform(.8, 1.6, (m, 1, 1)) * np.sign(g.random((m, 1, 1)) - .5); rc = np.where(L > .03, g.uniform(.006, .013, (m, 1, 1)), 0.); d = np.c_[g.normal(0, .34, (m, 2)), np.ones(m)]; d /= np.linalg.norm(d, axis=1)[:, None]
    loc = d[:, None] * L * s * (1 - .2 * s); loc[..., :1] += rc * s ** .6 * (np.cos(f + om * s) - np.cos(f)); loc[..., 1:2] += rc * s ** .6 * (np.sin(f + om * s) - np.sin(f)); O.update(I=F[I], b=g.dirichlet((1, 1, 1), m), loc=loc, L=L[:, :, 0], n=m, ph=g.uniform(0, 1, m), amp=g.uniform(.5, 1.3, m) * np.where(L[:, 0, 0] > .03, 1, .12)); O['hair'] = K.tubes('wool', np.random.default_rng(0).random((m, KP, 3)), np.where(L[:, 0, 0] > .03, .0026, .0017), m_wool())
    O['eye'] = [K.mesh(f'eye{i}', *ball(12, 9), m_skin('eye', (.003, .002, .002), 1.)) for i in (0, 1)]; v0, f0 = ball(); g = K.glow('spark', (1., .46, .13), 3.4); O['spk'] = [K.mesh(f'spark{i}', v0, f0, g) for i in range(NSP)]; root = bpy.data.objects.new('lamb root', None); K.link(root); O['root'] = root
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVES') and o.get('sea') is None: o.parent = root
def place(o, R, t): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; o.matrix_basis = Matrix(m.tolist())
def setv(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def frame(z): z = z / np.linalg.norm(z); y = np.cross(z, [1., .01, 0]); y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z], 1)
def sparks(t):
    """물방울과 모래알: 시간만의 함수로 (자리 m, 빠르기, 크기)"""
    L = []; G = 3.1
    def fly(p, v, t0, life, r, g=G):
        u = t - t0
        if 0 <= u < life: x = np.array(p, float) + np.array(v, float) * u + np.array([0, 0, -.5 * g * u * u]); x = x if x[2] > .010 else x * (1, 1, 0) + (0, 0, .010); L.append((x + (0, SLOPE[0] * x[0], SLOPE[1] * x[0]), np.array(v, float) + np.array([0, 0, -g * u]), .55 * r * min(1, 5 * u / life + .3) * (1 - (u / life) ** 3)))
    X0 = HOP[0][2]
    for i in range(7):                                                                                                                           # 오른쪽 위(물에 비친 해)에서 톡톡
        a, b, c, d, _ = RS[i]; t1 = .20 + .042 * i; T = .24; x1 = X0 + .19 * (a - .5); p0 = np.array([x1 + .24 + .09 * b, .0, .82 + .10 * c]); v = (np.array([x1, -.05 + .1 * d, .013]) - p0) / T; v[2] += .5 * G * T; fly(p0, v, t1 - T, T, .024); fly((x1, -.05 + .1 * d, .013), ((a - .5) * .45, 0, .55 + .27 * b), t1, .17, .018)
    for i in range(14): a, b, c, d, _ = RS[20 + i]; q = 2 * math.pi * i / 14; fly((X0, 0, .10), (math.cos(q) * (.45 + .45 * a), math.sin(q) * .45, .6 + .85 * b), .470 + .03 * c, .34, .024)       # 톡 태어난다
    for j, (b_, x1, h) in enumerate([(b, x, h) for _, b, _, x, h in HOP] + [(TURN[1], 0., TURN[2])]):
        for i in range(6): a, b, c, d, _ = RS[40 + 8 * j + i]; g = 1 if i % 2 else -1; fly((x1 + g * .15, -.10, .018), (g * (.32 + .45 * a), -.27 * b, (.40 + .36 * c) * (h / .215) ** .5), b_ + .005, .26, .014)
    for i in range(16): a, b, c, d, f = RS[90 + i]; q = 2 * math.pi * (i * .382); w = turn(REST) @ np.array([.2, math.cos(q), 0]); s = turn(REST) @ np.array([-.22 + .60 * a, math.cos(q) * .16, 0]); fly((s[0], s[1], .55 + .14 * math.sin(q)), (w[0] * (.9 + .45 * b), w[1], math.sin(q) * .8 + .5), 1.580 + .17 * c, .215, .015)      # 부르르: 털에서 물방울이 튄다
    return L
def pose(t):
    V, q = body(t); setv(O['skin'], V); T = V[O['I']]; r0 = (T * O['b'][..., None]).sum(1); a = T[:, 1] - T[:, 0]; n = np.cross(a, T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]; k = q['k']; X = r0[:, None] + np.einsum('mij,mkj->mki', np.stack([a, np.cross(n, a), n], 2), O['loc']) * UNIT * k
    s = np.linspace(0, 1, KP)[None, :]; ph = O['ph']; g = .55 + .45 * np.sin(2 * np.pi * (t / 3. + r0[:, 0] * .7 + r0[:, 2] * .3)); fl = np.sin(2 * np.pi * (t * 5 / 3. + ph)) * .30 + np.sin(2 * np.pi * (t * 8 / 3. + ph * 3)) * .16; w = (O['amp'] * (g + fl))[:, None] * s ** 1.7 * .021 * min(k, 1.); X = X + np.stack([-w, -.25 * w, -.20 * w - .20 * O['L'] * UNIT * k * s ** 2], -1)      # 바람: 바다에서 불어와 올 끝을 왼쪽으로 눕힌다 (3초마다 되풀이). 털의 무게로 조금 처진다
    h = O['hair'].data; h.attributes['position'].data.foreach_set('vector', X.astype(np.float32).ravel()); h.update_tag(); O['q'] = q; S = sparks(t); ey = SP.eyeball
    wk = 1 - .9 * max(bump(t, 2.30, 2.35, 2.41), bump(t, 5.64, 5.69, 5.75))
    for i, o in enumerate(O['eye']): o.hide_render = True                                                                                         # 눈알은 그물에 들어 있다
    for i, o in enumerate(O['spk']):
        o.hide_render = i >= len(S)
        if i < len(S): x, v, r = S[i]; sp = np.linalg.norm(v); place(o, frame(v if sp > 1e-6 else np.array([0, 0, 1.])) @ np.diag([r, r, r * (1 + min(.75 * sp, 1.6))]), x)
'''
tail = tail.replace("dx = (g1[0] - g0[0]) / SIZE; SLOPE[:] = [(g1[1] - g0[1]) / SIZE / dx, (g1[2] - g0[2]) / SIZE / dx]; s = dx / .72; O['root'].location = g0; O['root'].scale = (SIZE,) * 3; print('쉬는 자리', g0.round(2), '태어나는 자리까지 %.2f 칸 (배율 %.2f)' % (dx, s), flush=True)", "dx = g1[0] - g0[0]; SLOPE[:] = [(g1[1] - g0[1]) / dx, (g1[2] - g0[2]) / dx]; O['root'].location = g0; print('쉬는 자리', g0.round(2), '태어나는 자리까지 %.2f m' % dx, flush=True)")
tail = tail.replace("for o in [O['fleece'], O['core'], O['cap'], O['face'], *[a for a, _ in O['ear']], *O['tail'], *O['leg'].values(), *O['hoof'].values()]:", "for o in [O['skin']]:")
assert 'SIZE' not in tail and "O['fleece']" not in tail
open(f, 'w').write(head + mid + tail)
