"""13장의 새끼 양(2027 정미년): 해 뜨는 바닷가, '나' 곁의 모래 위에 선 검은 실루엣. 털끝과 귀에만 아침 해가 걸린다. 투명한 바탕의 그림으로 굽는다.
  0~2.0초   물빛이 톡톡 떨어진 자리에서 태어나 폴짝 폴짝 폴짝, 몸을 턴다
  2.0~5.0초 귀를 털고, 곁의 '나'를 올려다보고(갸웃), 폴짝 돌아서서 고개를 들어 해를 본다
  5.0~8.0초 되풀이: 숨, 바람에 눕는 털, 귀 한 번, 꼬리 한 번 (240째 그림 = 150째 그림)
쓰기:  P lamb13.py --try 0.7,1.1,...        몇 순간을 plate p13 위에 얹어 look/lamb-try.jpg
       P lamb13.py [--resume] [--part 0/2]  film/lamb/0000.png.. (540x360, 상자 가운데 (318,636) 180x120)  과  film/lamb-low/ (같은 크기, 상자 가운데 (304,660): 눈 위의 긴 그림자까지)"""
import sys, os, math, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + d for d in ('/k', '/assets', '/scenes/p13')]
import k26 as K, animals as A, sea, numpy as np, cv2, bpy; from mathutils import Matrix
FPS, N, LOOP = 30, 240, (150, 240); REG = (168, 536, 424, 720); BOX = dict(low=(176, 560)); BW, BH = 240, 160; X3 = 2.25                      # REG: 그리는 자리(1280 기준 px), BOX: 잘라 낼 180x120 상자의 왼쪽 위
UNIT = 1.06; HOME, BORN = (300, 691.5), (352, 686)                                                                                       # 어깨 높이(m), 쉬는 자리와 태어나는 자리(px)
rad = math.radians; sin2 = lambda x: math.sin(2 * math.pi * x); e = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0.), 1.))
bump = lambda t, a, b, c: e(t, a, b) * (1 - e(t, b, c)); hold = lambda t, a, b, c, d: e(t, a, b) * (1 - e(t, c, d)); NW, AR = A._NW, A._AR
# ------------------------------------------------------------------ 움직임: 초 -> 몸의 상태. 몸이 향한 쪽 psi: 0 = 우리 쪽, -90 = 화면 왼쪽, 90 = 오른쪽, 180 = 바다
REST, UP, SUNW = -56., 40., 106.; HOP = [(.50, .82, .60, .29, .165), (.93, 1.19, .29, .09, .125), (1.29, 1.48, .09, .0, .065)]; TURN = (3.66, 3.97, .145); LOOKME, LOOKSUN = 74., 124.
def state(t):
    q = dict(x=0., lift=0., k=1., low=0., psi=REST, pitch=0., hy=12., up=0., hp=0., hr=0., er=0., el=0., tup=0., tsw=0., sh=0., sp=0., air=None, br=sin2((t - 2) / 1.5))
    if t < 2:
        q['br'] *= e(t, 1.70, 1.98); q['x'] = .60; q['psi'] = -84 + (84 + REST) * e(t, 1.24, 1.52); q['k'] = e(t, .45, .60) * (1 + .06 * bump(t, .55, .64, .80)); q['hy'] = 12 * e(t, 1.3, 1.6); q['tup'] = 30 * hold(t, .5, .6, 1.5, 1.7)
        for a, b, x0, x1, h in HOP:
            r = (h / .165) ** .5; q['low'] += .150 * r * bump(t, a - .11, a - .035, a + .02) * (a > .6) + .165 * r * bump(t, b - .012, b + .055, b + .20); q['up'] -= 9 * r * bump(t, b, b + .06, b + .2)
            if t >= a: u = min((t - a) / (b - a), 1); q['x'] = x0 + (x1 - x0) * u
            else: continue
            if u < 1: q['lift'] = 4 * u * (1 - u) * h; q['air'] = u; q['pitch'] = 9 * r * (1 - 2 * u); q['hp'] = -7 * r * (1 - 2 * u); q['er'] = q['el'] = 46 * r * (2 * u - 1) + 8
            l = max(t - b, 0); f = 50 * r * math.exp(-l * 12) * math.cos(l * 32) * (t >= b); q['er'] += f; q['el'] += f
        a = hold(t, 1.56, 1.63, 1.74, 1.93); q['sh'] = a; q['sp'] = (t - 1.56) * 7.5; q['up'] -= 16 * a; q['hp'] -= 8 * a; return q
    u = max(t - 2.12, 0); q['el'] = 60 * math.exp(-u * 7.5) * math.sin(u * 38) * (u > 0); q['hr'] = -6 * bump(t, 2.08, 2.20, 2.44)                # 귀 털기
    a0, a1, h = TURN; q['psi'] = REST + UP * e(t, 2.44, 2.76) + (SUNW - REST - UP) * e(t, a0 - .01, a1 - .01); H = (REST + 12) + (LOOKME - REST - 12) * e(t, 2.42, 2.76) + (98 - LOOKME) * e(t, a0, a1) + (LOOKSUN - 98) * e(t, 4.18, 4.84); q['hy'] = H - q['psi']      # 고개의 방향(화면 기준): '나' -> 해
    lk = hold(t, 2.42, 2.76, 3.46, 3.64); q['up'] = 27 * lk + 19 * e(t, 4.18, 4.84); q['hp'] = 17 * lk + 8 * e(t, 4.24, 4.90); q['hr'] += 17 * bump(t, 2.74, 2.98, 3.28) - 4 * lk
    w = hold(t, 2.84, 2.92, 3.36, 3.54); q['tsw'] = 38 * w * sin2(t * 7.5) + 34 * hold(t, 6.90, 7.00, 7.40, 7.56) * sin2(t * 6); q['tup'] = 34 * hold(t, 2.78, 2.90, 3.5, 3.7) + 26 * bump(t, a0, a0 + .17, a1 + .1) + 16 * hold(t, 6.85, 7.0, 7.4, 7.7)
    q['low'] += .150 * bump(t, 3.46, 3.615, 3.68) + .150 * bump(t, a1 - .012, a1 + .055, a1 + .21); u = (t - a0) / (a1 - a0)                         # 폴짝 돌아선다
    if 0 < u < 1: q['lift'] = 4 * u * (1 - u) * h; q['air'] = u; q['pitch'] = 7 * (1 - 2 * u); q['er'] += 40 * (2 * u - 1) + 6; q['el'] += 40 * (2 * u - 1) + 6
    l = max(t - a1, 0); f = 42 * math.exp(-l * 11) * math.cos(l * 32) * (t >= a1); q['er'] += f; q['el'] += f; q['up'] -= 7 * bump(t, a1, a1 + .06, a1 + .2)
    g = e(t, 4.1, 4.8); q['er'] += -6 * g + g * (3.5 * sin2(t / 1.5 + .2) + 2.5 * sin2(t / .75)); q['el'] += 40 * g + g * (3.5 * sin2(t / 1.5 + .05) + 2.5 * sin2(t / .6 + .3)); u = max(t - 6.1, 0); q['el'] -= 60 * math.exp(-u * 7.5) * math.sin(u * 38) * (u > 0); q['hp'] += g * .8 * q['br']; return q
SP = A._sp('lamb'); _w = lambda b: ((SP.wi == SP.ix[b]) * SP.ww).sum(1)
def young(big=1.17, ear=1.22):
    """어린 양답게: 머리와 귀를 조금 크게 (읽어 온 모델의 쉬는 자세만 손본다)"""
    J = SP.J; h = J['head']; w = np.clip(_w('head') + _w('jaw') + _w('earL') + _w('earR'), 0, 1)[:, None]; SP.v = SP.v + w * (big - 1) * (SP.v - h)
    for b in ('jaw', 'earL', 'earR'): J[b] = h + (J[b] - h) * big
    for b in ('earL', 'earR'): SP.v = SP.v + _w(b)[:, None] * (ear - 1) * (SP.v - J[b])
    F = SP.f; n = np.cross(SP.v[F[:, 1]] - SP.v[F[:, 0]], SP.v[F[:, 2]] - SP.v[F[:, 0]]); W = np.zeros_like(SP.v); [np.add.at(W, F[:, i], n) for i in range(3)]; W /= np.maximum(np.linalg.norm(W, axis=1), 1e-9)[:, None]; m = np.clip((SP.v[:, 2] - .44) / .10, 0, 1) * np.where(SP.part == 0, 1., np.where(SP.part == 1, .55, np.where((SP.part == 3) | (SP.part == 4), .5, 0.)))
    import scipy.sparse as sp; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); G = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(m),) * 2).tocsr(); G = G + G.T; d = np.asarray(G.sum(1)).ravel(); q = np.c_[m, W * m[:, None]]
    for _ in range(14): q = .4 * q + .6 * (G @ q) / d[:, None]
    SP.v = SP.v + q[:, 1:] * .034                                                                                                                  # 몸통의 털을 폭신하게 부풀린다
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
    n = K.N('wool shade'); return n.out(n('BsdfDiffuse', Color=(.30, .235, .215)))
def m_wool():
    """곱슬 털 한 올: 뿌리는 어둡고 끝은 붉은 크림빛. 뒤에서 오는 해가 올을 지나며 가장자리가 달아오른다"""
    n = K.N('wool'); h = n('HairInfo'); u, r = h.outputs['Intercept'], h.outputs['Random']; c = n.mix(n.map(u, .10, .9), (.36, .28, .25), n.mix(r, (.86, .70, .60), (.98, .88, .78))); return n.out(n('MixShader', [.45, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)]))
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
    for w, n, lo, hi in ((fur, 16000, .040, .088), (short, 5200, .007, .015)): n = int(n * thin); I.append(g.choice(len(F), n, p=w * ar / (w * ar).sum())); L.append(g.uniform(lo, hi, n))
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
        for i in range(6): a, b, c, d, _ = RS[40 + 8 * j + i]; g = 1 if i % 2 else -1; fly((x1 + g * .15, -.10, .018), (g * (.32 + .45 * a), -.27 * b, (.40 + .36 * c) * (h / .165) ** .5), b_ + .005, .26, .014)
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
# ------------------------------------------------------------------ 무대: 13장 바다의 카메라와 빛
def zb(x, y): d = sea.shore_y(x) - y; return np.where(d > 0, .035 * np.maximum(d, 0) ** 1.25, .06 * d)
def onsand(X, Yp):
    """화면 px -> 모래 위의 점"""
    d = sea.dirpx(X, Yp); k = np.linspace(8, 40, 12000); P = np.array([0, 0, sea.EYE]) + d * k[:, None]; i = np.argmax(P[:, 2] <= zb(P[:, 0], P[:, 1])); return P[i]
def stage(spp, threads=2, thin=1.):
    k = X3; K._room.done = 1; K.start(int(1280 * k), int(720 * k), spp, threads=threads, world=(.02, .025, .05), bounces=4); S = sea.build(); sea.pose(S, 0., 1.); keep = {S['dome'], S['key'], S['fill'], K.SC().camera}
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
        else: o['sea'] = 1
    S['dome'].visible_camera = False; make(thin); g0, g1 = onsand(*HOME), onsand(*BORN); O['g0'] = g0; dx = g1[0] - g0[0]; SLOPE[:] = [(g1[1] - g0[1]) / dx, (g1[2] - g0[2]) / dx]; O['root'].location = g0; print('쉬는 자리', g0.round(2), '태어나는 자리까지 %.2f m' % dx, flush=True)
    d = np.array(sea.dirpx(640, sea.CIRCLE[1])); O['sun'] = d; l = K.light('SUN', d * 100, (0, 0, 0), e=RIM, col=(1., .40, .15), size=1.6, cam=False); l['sea'] = 1; l.name = 'rim'; f = K.light('SUN', np.array([-55., -80., 60.]), (0, 0, 0), e=FILL, col=(.74, .72, 1.), size=40., cam=False); f['sea'] = 1; f.name = 'sky on the wool'; r = K.SC().render; r.film_transparent = True; r.use_border = r.use_crop_to_border = True; x0, y0, x1, y1 = REG; m = .1 / X3; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + m) / 1280, (x1 + m) / 1280, 1 - (y1 - m) / 720 if y1 < 720 else 0, 1 - (y0 - m) / 720; K.SC().cycles.use_adaptive_sampling = False; return S
RIM, FILL = 7., .62
# ------------------------------------------------------------------ 그림자와 색: 13장 그림 위에 얹었을 때 그대로 보이도록 색과 비침을 거꾸로 푼다
def plate():
    """13장 그림의 빛(번짐과 가장자리 어둠까지 입힌 것)을 그리는 자리만큼"""
    f = f'{Y}/scenes/p13/lamb-bg.npz'; src = f'{Y}/film/p13-light.npz'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(src):
        L = np.load(src)['rgb'].astype(np.float32); h, w = L.shape[:2]; k = sea.LOOK; L = K.bloom(L, k['bloom'], k['thresh']); y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) ** 2 * 1.6 + (y / h - .5) ** 2) / .65; v = (1 - k['vignette'] * np.clip(r, 0, 1) ** 1.3 * 1.6).clip(.02, 1); x0, y0, x1, y1 = [q * w // 1280 for q in REG]; s = (int((REG[2] - REG[0]) * X3), int((REG[3] - REG[1]) * X3)); np.savez(f, bg=cv2.resize((L * v[..., None])[y0:y1, x0:x1], s, interpolation=cv2.INTER_CUBIC), v=cv2.resize(v[y0:y1, x0:x1], s))
    d = np.load(f); return np.maximum(d['bg'], 0), d['v']
def screen(P):
    """월드 점 -> 그리는 자리 안의 px(3배)"""
    c, s = math.cos(sea.PITCH), math.sin(sea.PITCH); Q = P - np.array([0, 0, sea.EYE]); f = Q[:, 1] * c + Q[:, 2] * s; u = -Q[:, 1] * s + Q[:, 2] * c; return np.stack([(640 + Q[:, 0] / f * sea.F - REG[0]) * X3, (360 - u / f * sea.F - REG[1]) * X3], 1)
KEY = np.array([.78, .50, .16], np.float32)                                                                                                        # 해가 차지하는 몫: 그늘에는 푸른 하늘빛만 남는다
def shadow(h, w):
    """모래와 눈에 눕는 그림자 0..1: 그물을 햇빛을 따라 땅에 눕혀 칠하고, 높은 데서 온 것일수록 흐리게(해의 크기)"""
    bpy.context.view_layer.update(); d = O['sun']; M = np.zeros((h, w), np.float32); lay = {}
    for o in [O['skin']]:
        n = len(o.data.vertices); V = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', V); W = V.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; s = np.zeros(n)
        for _ in range(12): s = .5 * s + .5 * np.maximum((W[:, 2] - zb(W[:, 0] - d[0] * s, W[:, 1] - d[1] * s)) / d[2], 0)
        G = W - d * s[:, None]; G[:, 2] = zb(G[:, 0], G[:, 1]); q = screen(G); f = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 3); z = s[f].mean(1); near = G[f][:, :, 1].min(1) > 9.
        for a, b in ((0, .5), (.5, 1.2), (1.2, 2.4), (2.4, 99.)):
            m = (z >= a) & (z < b) & near
            if m.any(): lay.setdefault((a, b), []).append(q[f[m]])
    for (a, b), T in lay.items():
        m = np.zeros((h, w), np.uint8); T = np.concatenate(T); T = T[(np.abs(T).max((1, 2)) < 4000)]; [cv2.fillConvexPoly(m, t, 255, cv2.LINE_AA, 4) for t in (T * 16).round().astype(np.int32)]; sg = min(.5 * (a + min(b, 4.)) * .019 * 64 * X3, 40) + 1.2; M = 1 - (1 - M) * (1 - cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), sigmaX=sg, sigmaY=sg * .45))
    y = np.mgrid[0:h, 0:w][0] / X3 + REG[1]; x = np.mgrid[0:h, 0:w][1] / X3 + REG[0]; sand = np.clip((y - (686 - (x - 318) * .125)) / 2.2, 0, 1); return M * sand * .92                                                              # 물 위에는 눕지 않는다
def compose(L, M, BG, vig):
    """(화면값 rgb 0..1 로 얹힌 그림, 넣을 색 c, 비침 a)"""
    rgb, a = L['rgb'], np.clip(L['a'], 0, 1); rgb = rgb * vig[..., None]; hot = np.clip(rgb - .9, 0, 6); glow = cv2.GaussianBlur(hot, (0, 0), 3.2) * .22 + cv2.GaussianBlur(hot, (0, 0), 9.) * .16 + cv2.GaussianBlur(rgb, (0, 0), 7.) * np.array([.045, .030, .022], np.float32)
    P = BG * (1 - M[..., None] * KEY) * (1 - a[..., None]) + rgb + glow; k = {q: sea.LOOK[q] for q in ('ev',)}; I, B = K.tone(P.astype(np.float32), **k), K.tone(BG.astype(np.float32), **k); D = I - B; need = np.maximum(D / np.maximum(1 - B, 1e-3), -D / np.maximum(B, 1e-3)).max(-1); al = np.clip(np.maximum(a, need * 1.12 + .004), 0, 1); al = np.where((np.abs(D).max(-1) < .0045) & (a < .01), 0, al); c = np.clip(B + D / np.maximum(al, 1e-3)[..., None], 0, 1); return I, c, al
def edge(al, h, w):
    """상자의 네 가장자리에서 비침을 0 으로 푼다"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); s = lambda u, m: np.clip(u / m, 0, 1); f = s(x, 14) * s(w - 1 - x, 14) * s(y, 14) * s(h - 1 - y, 9); return al * f * f * (3 - 2 * f)
def cut(c, al, name):
    x, y = BOX[name]; x, y = int((x - REG[0]) * X3), int((y - REG[1]) * X3); w, h = int(BW * X3), int(BH * X3); a = al[y:y + h, x:x + w]
    if name == 'low': yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s = lambda u, m: np.clip(u / m, 0, 1); f = s(xx, 14) * s(w - 1 - xx, 14) * s(yy, 14); a = a * f * f * (3 - 2 * f)                                          # 아래 변은 화면의 끝이라 풀지 않는다
    else: a = edge(a, h, w)
    q = np.zeros((h, w, 4), np.uint8); q[..., :3] = (c[y:y + h, x:x + w, ::-1] * 255 + np.random.default_rng(1).random((h, w, 1)) - .5).round().clip(0, 255); q[..., 3] = (a * 255).round(); q[q[..., 3] == 0] = 0; return q
if __name__ == '__main__':
    arg = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d; tr = arg('--try', ''); t0 = time.time(); stage(arg('--spp', 8 if tr else 11), thin=arg('--thin', 1.)); BG, vig = plate(); h, w = BG.shape[:2]; print('짓기 %.1f초' % (time.time() - t0), flush=True)
    if tr:
        T = []
        for t in map(float, tr.split(',')): pose(t); bpy.context.view_layer.update(); L = K.shoot(); s = time.time(); M = shadow(h, w); I, c, al = compose(L, M, BG, vig); print(t, '%.1f초' % L['sec'], '그림자 %.1f' % (time.time() - s), L['a'].shape, (h, w), flush=True); I = (I[..., ::-1] * 255).round().astype(np.uint8).copy(); cv2.putText(I, f'{t:.2f}', (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); T.append(I)
        n = arg('--cols', 3); T += [np.zeros_like(T[0])] * (-len(T) % n); cv2.imwrite(arg('--out', f'{Y}/look/lamb-try.jpg'), np.vstack([np.hstack(T[i:i + n]) for i in range(0, len(T), n)]), [1, 92]); sys.exit()
    a, b = map(int, arg('--part', '0/1').split('/')); [os.makedirs(f'{Y}/film/{n}', exist_ok=True) for n in ('lamb', 'lamb-low')]
    half = '--half' in sys.argv; fast = '--fastloop' in sys.argv                                                                                 # --fastloop: 되풀이 토막은 한 장 걸러 그리고 사이는 두 장을 섞는다. --half: 섞어 둔 장을 제대로 그린다
    for i in range(N * a // b, N * (a + 1) // b):
        if (fast and i >= LOOP[0] and i % 2) or (half and not (i >= LOOP[0] and i % 2)): continue
        f = f'{Y}/film/lamb/{i:04d}.png'
        if '--resume' in sys.argv and os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(__file__): continue
        t = i / FPS; pose(t); bpy.context.view_layer.update(); K.SC().cycles.seed = i % 90 + 1; L = K.shoot(); M = shadow(h, w); I, c, al = compose(L, M, BG, vig); cv2.imwrite(f'{Y}/film/lamb-low/{i:04d}.png', cut(c, al, 'low')); open(f, 'w').close()
        if i % 10 == 0: print(i, '%.1f초' % L['sec'], '모두 %.0f초' % (time.time() - t0), flush=True)
    if fast:
        for n in ('lamb-low',):
            for i in range(LOOP[0] + 1, N, 2): p, q = [cv2.imread(f'{Y}/film/{n}/{j:04d}.png', -1).astype(np.float32) for j in (i - 1, i + 1 if i + 1 < N else LOOP[0])]; a_ = (p[..., 3:] + q[..., 3:]) / 2; m = np.where(a_ > 0, (p[..., :3] * p[..., 3:] + q[..., :3] * q[..., 3:]) / np.maximum(2 * a_, 1e-3), 0); cv2.imwrite(f'{Y}/film/{n}/{i:04d}.png', np.concatenate([m, a_], 2).round().clip(0, 255).astype(np.uint8))
        print('사이 그림을 섞었다', flush=True)
