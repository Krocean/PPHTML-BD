"""13장의 주인공: 붉은 새끼 양(2027 정미년). 앞 토막 0~2.0초: 불티가 톡톡 떨어진 자리에서 태어나 폴짝 폴짝 폴짝 뛰어 들어와 몸을 턴다.
되풀이 2.0~6.0초: 숨, 귀 털기, 꼬리 파르르, 오른쪽 위의 '나'를 올려다보고 한 번 폴짝, 앞발로 땅을 탁탁(덤벼 봐), 의젓하게 고개. 6.0초의 그림 = 2.0초의 그림(모든 움직임이 시간만의 함수)"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, k26 as K, numpy as np, cv2, bpy; from mathutils import Matrix; from skimage.measure import marching_cubes; sys.path[:0] = [p for p in sys.argv if p.startswith('/')]; import actors as A
# (지금 쓰는 그림은 scenes/p13/lamb13.py 가 그린 film/lamb-low 이다. 소리와 되풀이의 때는 여기서 읽는다)
DUR = 8.0; LOOP = (5.0, 8.0); CUES = [(.26, 'tik'), (.34, 'tik'), (.50, 'pop'), (.82, 'hop'), (1.19, 'hop'), (1.48, 'hop'), (1.58, 'shake'), (2.70, 'baa'), (3.66, 'jump'), (3.97, 'land')]
WIDE, AZ, PIT = 2.62, .650, 7; P.stage(wide=WIDE, at=(.03, 0, AZ), pitch=PIT, size='wide', cool=(1., .58, .40), warm=(1., .84, .56), key=1.5, rim=1.0); e = P.ease; rad = math.radians; sin2 = lambda x: math.sin(2 * math.pi * x)
bump = lambda t, a, b, c: float(e(t, a, b) * (1 - e(t, b, c))); hold = lambda t, a, b, c, d: float(e(t, a, b) * (1 - e(t, c, d)))
REST = -50.; STOMP = (2.72, 3.02)                                                                                                                                      # 몸은 왼쪽 앞을 본다(옆모습 3/4)
# ------------------------------------------------------------------ 움직임: 초 -> 몸의 상태
HOP = [(.50, .86, .72, .36, .255), (.94, 1.22, .36, .12, .19), (1.30, 1.50, .12, .0, .10)]
def state(t):
    q = dict(x=0., lift=0., k=1., s=0., psi=REST, pitch=0., hy=16., hp=0., hr=0., er=0., el=0., tup=0., tsw=0., sh=0., sp=0., paw=0., pp=0., gait=0., br=0., puff=0.); w = (t - 2) % 4 if t >= 2 else t - 2; q['br'] = sin2(w / (4 / 3))
    if t < 2:
        q['br'] *= float(e(t, 1.70, 1.98)); q['x'] = .72; q['psi'] = -74 + (74 + REST) * float(e(t, 1.24, 1.52)); q['k'] = float(e(t, .46, .60)) * (1 + .13 * bump(t, .55, .64, .78)); q['hy'] = 16 * float(e(t, 1.3, 1.6)); q['tup'] = 34 * hold(t, .5, .6, 1.5, 1.7)
        for a, b, x0, x1, h in HOP:
            if t >= a: u = min((t - a) / (b - a), 1); q['x'] = x0 + (x1 - x0) * u; r = (h / .255) ** .5
            else: continue
            if u < 1: q['lift'] = 4 * u * (1 - u) * h; q['s'] += .15 * r * abs(1 - 2 * u); q['pitch'] = -17 * r * (1 - 2 * u); q['hp'] = 9 * r * (1 - 2 * u); q['gait'] = 1 - 2 * u; q['er'] = q['el'] = 44 * r * (2 * u - 1)
            q['s'] -= .23 * r * bump(t, b - .012, b + .040, b + .15); q['hp'] += 13 * r * bump(t, b - .01, b + .05, b + .17); l = max(t - b, 0); f = 52 * r * math.exp(-l * 13) * math.cos(l * 34) * (t >= b); q['er'] += f; q['el'] += f
        q['s'] -= .16 * bump(t, 1.50, 1.56, 1.66) * 0; a = hold(t, 1.55, 1.62, 1.72, 1.90); q['sh'] = a; q['sp'] = (t - 1.55) * 7.5; q['hp'] += 10 * a; q['puff'] = .10 * bump(t, 1.62, 1.84, 1.99); return q
    # ---- 되풀이 토막
    u = max(w - .14, 0); f = 62 * math.exp(-u * 7.5) * math.sin(u * 38) * (u > 0); q['el'] = f; q['hr'] = -5 * bump(w, .10, .22, .50)                          # 귀 털기
    a = hold(w, .50, .60, .92, 1.06); q['tup'] = 46 * hold(w, .46, .58, 2.2, 2.5); q['tsw'] = 42 * a * sin2(w * 8.5); q['hr'] += 0 * a; q['psi'] += 2.2 * a * sin2(w * 8.5 - .1)       # 꼬리 파르르
    lk = hold(w, 1.02, 1.32, 2.30, 2.56); q['psi'] += 27 * lk; q['hy'] += 74 * lk; q['hp'] -= 31 * lk; q['hr'] += 15 * bump(w, 1.30, 1.50, 1.72) - 5 * lk; q['tsw'] += 34 * hold(w, 1.36, 1.44, 2.02, 2.24) * sin2(w * 7.5)        # 올려다보기
    q['s'] -= .20 * bump(w, 1.60, 1.735, 1.79); h, t0, t1 = .25, 1.78, 2.12; u = (w - t0) / (t1 - t0)                                               # 신나서 폴짝
    if 0 < u < 1: q['lift'] = 4 * u * (1 - u) * h; q['s'] += .12 * abs(1 - 2 * u); q['pitch'] = -11 * (1 - 2 * u); q['gait'] = 1 - 2 * u; q['er'] += 40 * (2 * u - 1); q['el'] += 40 * (2 * u - 1)
    l = max(w - t1, 0); f = 46 * math.exp(-l * 13) * math.cos(l * 34) * (w >= t1); q['er'] += f; q['el'] += f; q['s'] -= .19 * bump(w, t1 - .012, t1 + .045, t1 + .17)
    for ti in STOMP:                                                                                                                              # 앞발을 높이 들었다가 내리꽂는다
        q['paw'] += float(e(w, ti - .27, ti - .10)) if w < ti - .10 else max(0., 1 - ((w - ti + .10) / .10) ** 2) if w < ti else 0.; q['s'] -= .085 * bump(w, ti - .015, ti + .03, ti + .13); q['hp'] += 15 * bump(w, ti - .02, ti + .03, ti + .14); f = 26 * math.exp(-max(w - ti, 0) * 14) * math.cos(max(w - ti, 0) * 36) * (w >= ti); q['er'] += f; q['el'] += f
    q['pitch'] -= 11 * q['paw']; q['hp'] -= 9 * q['paw']; q['hy'] += 4 * hold(w, 2.36, 2.52, 3.08, 3.22); q['pp'] = w
    d = hold(w, 3.12, 3.27, 3.66, 3.95); q['pitch'] -= 9 * d; q['hp'] -= 23 * d; q['hy'] -= 24 * d; q['hr'] -= 4 * d; q['s'] += .06 * d; q['puff'] = .08 * d; q['tup'] += 34 * d; return q                       # 고개를 치켜든다: 얼마든지
def lagged(t, lag): u = t - lag; return state(u + 4 if t >= 2 and u < 2 else max(u, 0))
def turn(f): c, s = math.cos(rad(f)), math.sin(rad(f)); return np.array([[-c, s, 0], [-s, -c, 0], [0, 0, 1.]])                                      # 열 = 오른손 쪽, 앞, 위
def body(q, roll=0.):
    """몸 -> 월드: (R, t). x' = R x + t"""
    s, k = q['s'], q['k']; S = np.diag([1 - .55 * s, 1 - .45 * s, 1 + s]); piv = np.array([0, -.02, .42]); R = A.rx(-rad(q['pitch'])) @ A.ry(rad(roll)); W = turn(q['psi']) @ S * k; return W @ R, np.array([q['x'], 0, q['lift']]) + W @ (piv - R @ piv)
# ------------------------------------------------------------------ 생김새
rng = np.random.default_rng(11); CHEST, FACE = (.40, .145, .065), (.42, .150, .068)
n = K.N('fleece'); at = n('Attribute', attribute_name='ember').outputs['Fac']; pulse = n('Value'); hot = n.mix(at, (1., .13, .030), (1., .46, .10)); base = n.mix(at, (1., .195, .055), (1., .36, .11)); FLEECE = n.out(n.bsdf(Base_Color=base, Roughness=.95, Sheen_Weight=.35, Sheen_Tint=(1., .62, .34), Emission_Color=hot, Emission_Strength=n.math('MULTIPLY', n.math('ADD', .20, n.math('MULTIPLY', at, 1.15)), pulse)))
def puff(c, r, nu=22, nv=15):
    """울퉁불퉁한 털 뭉치 하나"""
    V, F = A.ball((0, 0, 0), 1., nu, nv); D = rng.normal(size=(15, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); d = ((V[:, None] - D[None]) ** 2).sum(-1); V = V * (.93 + .15 * np.maximum(1 - d / .42, 0).max(1) ** 1.3)[:, None]; return V * r + np.asarray(c, float), F
def cluster(C):
    """뭉치들 -> (점, 면, 점마다 뭉치 번호, 틈의 빛)"""
    V, F, I, o = [], [], [], 0
    for i, (c, r) in enumerate(C): v, f = puff(c, r); V.append(v); F += [tuple(j + o for j in g) for g in f]; I += [i] * len(v); o += len(v)
    V, I = np.concatenate(V), np.array(I); c, r = np.array([x[0] for x in C], float), np.array([x[1] for x in C]); d = np.linalg.norm(V[:, None] - c[None], axis=2) - r[None]; d[np.arange(len(V)), I] = 9; return V, F, I, d.min(1)
def wool(name, C):
    V, F, I, d = cluster(C); g = rng.uniform(.65, 1.25, len(C))[I]; em = np.clip(np.exp(-(np.maximum(d, 0) / .030) ** 2) * g * (1.15 - .45 * (V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2])), 0, 1.1); return K.mesh(name, V, F, FLEECE, attrs=dict(ember=em)), V.astype(float), I
DZ = .055; BC, BR = np.array([0, -.010, .475 - DZ]), np.array([.190, .250, .165]); C = []
for i in range(34):                                                                                                                              # 몸통: 달걀꼴 위에 고르게
    z = 1 - 2 * (i + .5) / 34; a = i * 2.39996; d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
    if z > -.80: C.append((BC + BR * d, .108 + .022 * rng.random() + .012 * (z > .3)))
C += [((x, y, z - DZ), r) for (x, y, z), r in [((g * .105, .225, .545), .095) for g in (1, -1)] + [((0, .285, .455), .10), ((0, .235, .645), .10), ((0, .265, .555), .11)] + [((g * .128, .165, .375), .090) for g in (1, -1)] + [((g * .140, -.180, .385), .102) for g in (1, -1)]]
fleece, FV, FI = wool('fleece', C); c0 = np.array([c for c, _ in C]); out = np.linalg.norm((c0 - BC) / BR, axis=1); LAG = np.where(c0[:, 2] > .56 - DZ, .018, .009)[FI]; YL = (c0[:, 1])[FI]; POPT = .535 + .15 * rng.random(len(c0)); CC = c0[FI]
def pop(t): u = np.clip((t - POPT) / .13, 0, 1); return np.where(u >= 1, 1., u * (2.4 - 1.4 * u)) if t < .9 else np.ones(len(c0))
core = K.mesh('core', *A.ball(tuple(BC), tuple(BR * 1.04), 24, 16), P.clay('core', (1., .34, .08), glow=.7)); CV = np.empty(len(core.data.vertices) * 3, np.float32); core.data.vertices.foreach_get('co', CV); CV = CV.reshape(-1, 3).astype(float)
# 머리: 둥근 이마와 짧고 둥근 주둥이를 하나로 녹인다
def sdf_mesh(name, fn, lo, hi, step, mat): g = [np.arange(a, b, step) for a, b in zip(lo, hi)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1); v, f, _, _ = marching_cubes(fn(X), 0., spacing=(step,) * 3); return K.mesh(name, v + np.array(lo), f[:, ::-1].astype(np.int32), mat)
def ell(X, c, r): q = (X - np.array(c)) / np.array(r); m = np.linalg.norm(q, axis=-1); return (m - 1) * min(r)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
face = sdf_mesh('face', lambda X: smin(ell(X, (0, .0, .0), (.148, .150, .152)), ell(X, (0, .128, -.050), (.098, .112, .086)), .085), (-.2, -.2, -.2), (.2, .3, .2), .0125, P.clay('face', FACE, rough=.8, glow=.10))
nose = K.mesh('nose', *A.ball((0, .236, -.022), (.034, .012, .020), 16, 10), P.clay('nose', (.95, .40, .28), glow=.12)); eye = [K.mesh(f'eye{g}', *A.ball((g * .094, .117, .024), (.0215, .0165, .0250), 14, 10), P.clay('eye', (1., .95, .80), glow=3.2)) for g in (1, -1)]
capw, _, _ = wool('cap', [((0, .035, .150), .092), ((.082, .0, .135), .080), ((-.082, .0, .135), .080), ((0, -.075, .150), .100), ((.098, -.080, .080), .088), ((-.098, -.080, .080), .088), ((0, .108, .128), .060), ((.105, -.110, -.010), .090), ((-.105, -.110, -.010), .090), ((0, -.130, .040), .115), ((.050, .085, .150), .058), ((-.050, .085, .150), .058)])
def leaf(name, c, r, mat): V, F = A.ball((0, 0, 0), 1., 18, 13); V = V[:, [2, 1, 0]] * (1, 1, 1); u = V[:, 0]; V[:, 2] *= np.clip(1.12 - .42 * (u * .5 + .5) ** 2, .2, 2); return K.mesh(name, V * np.array(r) + np.array(c), F, mat)
EAR = [(leaf(f'ear{g}', (.128, 0, 0), (.142, .025, .066), P.clay('ear', FACE, rough=.8, glow=.10)), leaf(f'ein{g}', (.132, .014, -.002), (.102, .016, .041), P.clay('ein', (1., .44, .30), glow=.30)), g) for g in (1, -1)]
v0, f0 = A.ball((0, 0, 0), 1., 16, 11); TAIL = [K.mesh(f'tail{i}', *puff((0, 0, 0), r, 16, 11), FLEECE, attrs=dict(ember=np.zeros(16 * 11 if False else len(puff((0, 0, 0), r, 16, 11)[0])))) for i, r in enumerate((.068, .074, .068, .052))]
# 다리와 발굽
HIP = {('f', 1): (.112, .150, .300), ('f', -1): (-.112, .150, .300), ('b', 1): (.125, -.172, .300), ('b', -1): (-.125, -.172, .300)}; FOOT = {k: np.array([v[0] * 1.03, v[1] + (.015 if k[0] == 'f' else -.020), .034]) for k, v in HIP.items()}; NR, NS = 12, 14
LEGF = A._faces(NR, NS); leg = {k: K.mesh(f'leg{k[0]}{k[1]}', np.zeros((NR * NS, 3)) + np.random.rand(NR * NS, 3) * .01, LEGF, P.clay('leg', CHEST, rough=.8, glow=.08)) for k in HIP}; hoof = {k: K.mesh(f'hoof{k[0]}{k[1]}', *A.ball((0, .006, -.004), (.062, .070, .038), 16, 9), P.clay('hoof', (1., .42, .16), glow=.42)) for k in HIP}
SPK = [K.mesh(f'spark{i}', v0, f0, P.clay('spark', (1., .50, .15), glow=3.2)) for i in range(34)]; RS = np.random.default_rng(3).random((200, 5))
def place(o, R, t): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; o.matrix_world = Matrix(m.tolist())
def setv(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def shake(t, y): q = lagged(t, 0.); a = q['sh']; return 17 * a * sin2(q['sp'] + .30 * (y - .1) / .3)
# ------------------------------------------------------------------ 불티: 시간만의 함수로 (자리, 빠르기, 크기)
def sparks(t):
    L = []; G = 3.4
    def fly(p, v, t0, life, r, g=G):
        u = t - t0
        if 0 <= u < life: x = np.array(p, float) + np.array(v, float) * u + np.array([0, 0, -.5 * g * u * u]); L.append((x if x[2] > .012 else x * (1, 1, 0) + (0, 0, .012), np.array(v, float) + np.array([0, 0, -g * u]), r * min(1, 5 * u / life + .3) * (1 - (u / life) ** 3)))
    if t < 2:
        for i in range(7):                                                                                                                       # 오른쪽 위에서 물가로 톡톡
            a, b, c, d, _ = RS[i]; t1 = .20 + .042 * i; T = .24; x1 = .72 + .16 * (a - .5) * 1.4; p0 = np.array([x1 + .26 + .10 * b, .0, 1.02 + .10 * c]); v = (np.array([x1, -.05 + .1 * d, .015]) - p0) / T; v[2] += .5 * G * T; fly(p0, v, t1 - T, T, .026); fly((x1, -.05 + .1 * d, .015), ((a - .5) * .5, 0, .62 + .3 * b), t1, .17, .020)
        for i in range(12): a, b, c, d, _ = RS[20 + i]; q = 2 * math.pi * i / 12; fly((.72, 0, .10), (math.cos(q) * (.5 + .5 * a), math.sin(q) * .5, .7 + .9 * b), .475 + .03 * c, .34, .026)       # 펑
        for j, (_, b_, _, x1, h) in enumerate(HOP):
            for i in range(6): a, b, c, d, _ = RS[40 + 8 * j + i]; g = 1 if i % 2 else -1; fly((x1 + g * .14, -.12, .02), (g * (.35 + .5 * a), -.3 * b, (.45 + .4 * c) * (h / .255) ** .5), b_ + .005, .26, .020)
        for i in range(20): a, b, c, d, f = RS[70 + i]; q = 2 * math.pi * (i * .382); y = -.25 + .75 * a; z = .50 + .26 * math.sin(q); s = turn(REST) @ np.array([math.cos(q) * .30, y, 0]); w = turn(REST) @ np.array([math.cos(q), .2, 0]); fly((s[0], s[1], z), (w[0] * (1.0 + .5 * b), w[1], math.sin(q) * .9 + .55), 1.575 + .17 * c, .215, .021)      # 부르르: 털에서 튄다
        return L
    w = (t - 2) % 4; t0_ = t - w
    for i in range(6): a, b, c, d, _ = RS[100 + i]; g = 1 if i % 2 else -1; fly((g * .16, -.12, .02), (g * (.3 + .45 * a), -.25 * b, .42 + .35 * c), t0_ + 2.125, .30, .020)                                   # 폴짝 뒤
    for j in range(2):                                                                                                                           # 앞발이 땅을 칠 때
        for i in range(11): a, b, c, d, _ = RS[110 + 11 * j + i]; p = turn(REST) @ np.array([.12, .17, .02]); q = 2 * math.pi * i / 11; fly(p, (math.cos(q) * (.55 + .6 * a), math.sin(q) * .5 - .1, .55 + .75 * b), t0_ + STOMP[j], .30, .023)
    for i in range(4): a, b, c, d, _ = RS[136 + i]; p = turn(REST - 8) @ np.array([0, .62, .86 - DZ]); v = turn(REST - 8) @ np.array([(a - .5) * .5, .50 + .3 * b, .25 + .3 * c]); fly(p, v, t0_ + 3.22 + .02 * i, .30, .016, g=.4)                                                        # 콧김
    return L
def embers(t):
    """등에서 늘 천천히 오르는 작은 불씨 다섯(4초에 꼭 맞게 되풀이)"""
    L = []
    for i in range(5):
        a, b, c, d, _ = RS[150 + i]; w = (t - 2 - i * .8 - .13) % 4; life = 1.15
        if w < life and t - w > 1.0 and (t - w >= 2 or t < 2 or True): u = w / life; p = turn(REST) @ np.array([(a - .5) * .28, -.28 + .42 * b, 0]); L.append((np.array([p[0] + .05 * math.sin(6 * u + i), p[1], .70 + .52 * u]), np.array([0, 0, .5]), .0145 * math.sin(math.pi * u) ** .6))
    return L
def pose(t):
    q = lagged(t, 0.); R, T0 = body(q); up = np.array([0, 0, 1.]); pf = 1 + q['puff'] + .012 * q['br']; pulse.outputs[0].default_value = float((1 + .16 * q['br'] + .9 * q['sh'] + .35 * bump(t, .5, .62, 1.0)) * min(q['k'] * 1.0, 1))
    g = pop(t)[FI][:, None]; FP = FV if t >= .9 else BC + (CC - BC) * (.62 + .38 * np.minimum(g, 1)) + (FV - CC) * np.maximum(g, .02); W = np.zeros_like(FV)                                                                                                                         # 털: 뭉치마다 조금 늦게 따라온다
    for lg in (.009, .018): m = LAG == lg; Rq, Tq = body(lagged(t, lg if t > .7 else 0.)); W[m] = FP[m] @ Rq.T + Tq
    if q['sh'] > 0:
        a = np.radians([shake(t, y) for y in np.unique(YL)]); k = np.searchsorted(np.unique(YL), YL); B = turn(q['psi']); piv = T0 + R @ np.array([0, 0, .40]); L = (W - piv) @ B; c, s = np.cos(a[k]), np.sin(a[k]); W = np.stack([c * L[:, 0] + s * L[:, 2], L[:, 1], -s * L[:, 0] + c * L[:, 2]], 1) @ B.T + piv
    cen = T0 + R @ BC; W = cen + (W - cen) * pf; setv(fleece, W); setv(core, CV @ R.T + T0); k = q['k']
    # 머리
    sq = 1 + .5 * q['s']; H = turn(q['psi'] + q['hy'] + 20 * q['sh'] * sin2(q['sp'] + .42)) @ A.rx(-rad(q['hp'] + .35 * q['pitch'])) @ A.ry(rad(q['hr'] + 24 * q['sh'] * sin2(q['sp'] + .2))) * k * 1.12; neck = T0 + R @ np.array([0, .215, .590 - DZ + .010 * q['br'] + .12 * q['puff']]); hc = neck + H @ np.array([0, .150, .128 * sq])
    for o in (face, nose): place(o, H, hc)
    place(capw, H * (1 if t >= .9 else .55 + .45 * float(np.clip((t - .56) / .14, 0, 1)) + .20 * bump(t, .62, .70, .82)), hc)
    wk = 1 - .92 * max(bump(t, 2.86, 2.91, 2.97), bump(t, 5.44, 5.49, 5.55))
    for o in eye: c = np.array([0, 0, .024]); place(o, H @ np.diag([1, 1, wk]), hc + H @ (c * (1 - wk)))
    for o, i_, g in EAR:                                                                                                                          # 옆으로 쫑긋, 끝은 살짝 처짐
        a = (q['er'] if g > 0 else q['el']) + 60 * q['sh'] * sin2(q['sp'] + .05 * g); E = H @ np.diag([g, 1, 1]) @ A.rz(rad(-14)) @ A.ry(rad(17 - .8 * a)); p = hc + H @ np.array([g * .128, -.030, .058]); place(o, E, p); place(i_, E, p)
    # 꼬리
    p = np.array([0, -.275, .560 - DZ]); d = rad(-38 + q['tup']); a = rad(q['tsw'] + 40 * q['sh'] * sin2(q['sp'] - .3))
    for i, o in enumerate(TAIL): u = 1 + .45 * i; D = np.array([math.sin(a * u), -math.cos(a * u) * math.cos(d), math.sin(d - .10 * i)]); p = p + D * (.030 if i == 0 else .062); place(o, R, T0 + R @ p)
    # 다리: 무릎을 살짝 굽힌 두 마디
    gnd = q['lift'] <= .002; B = turn(q['psi'])
    for key, o in leg.items():
        f, g = key; h = T0 + R @ np.array(HIP[key]); y = FOOT[key].copy(); y[:2] *= 1 - .3 * q['s']
        if not gnd: s = q['gait']; tuck = min(1., q['lift'] / .10); y = y + np.array([0, (.085 * -s if f == 'f' else .11 * -s) * tuck, .045 * tuck])
        pt = 0.
        if f == 'f' and g > 0 and q['paw'] > .001:                                                                                                  # 앞으로 뻗어 탁, 뒤로 긁는다
            c = q['paw']; y = y + (np.array([.150, .435, .275]) - y) * c + np.array([0, .03 * math.sin(math.pi * c), 0]); pt = 48 * c
        ft = np.array([q['x'], 0, q['lift']]) + B @ (y * k); mid, end = A.ik(h, ft, (.152 * k), (.152 * k), B @ np.array([.10 * g, 1. if f == 'b' else .8, 0]) * (1 if f == 'f' else -1)); u = np.linspace(0, 1, NR)[:, None]; cc = (1 - u) ** 2 * h + 2 * u * (1 - u) * (mid * 1.25 - (h + end) * .125) + u * u * end
        r = np.interp(u[:, 0], (0, .3, .75, .97, 1), (.074, .066, .056, .056, .01)) * k; setv(o, A._rings(cc, r, r, NS, X=B[:, 0], Yv=B[:, 1])); place(hoof[key], B @ A.rx(rad(pt)) * k, end + np.array([0, 0, 0]))
    S = sparks(t) + embers(t)
    for i, o in enumerate(SPK):
        o.hide_render = i >= len(S)
        if i < len(S): x, v, r = S[i]; sp = np.linalg.norm(v); place(o, A._frame(v / max(sp, 1e-6), (0, 1, .01)) @ np.diag([r, r, r * (1 + min(.75 * sp, 1.6))]), x)
def finish(c3, t):
    """불티와 틈의 번짐, 둘레의 온기, 젖은 모래에 어린 그림자. 네 가장자리는 새까맣게 풀어 준다(더하기로 얹을 그림)"""
    H, W = c3.shape[:2]; c3 = c3.astype(np.float32); hot = np.clip(c3 - .75, 0, 2.5); c3 = c3 + cv2.GaussianBlur(hot, (0, 0), W * .007) * np.array([.42, .20, .10], np.float32) + cv2.GaussianBlur(hot, (0, 0), W * .024) * np.array([.40, .13, .05], np.float32) + cv2.GaussianBlur(c3, (0, 0), W * .040) * np.array([.13, .060, .035], np.float32)
    py = H / 2 + AZ * math.cos(rad(PIT)) / WIDE * W + .020 * H; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.maximum(yy - py, 0); m = cv2.remap(c3, xx + 1.2 * np.sin(yy * 1.7) * W / 384, 2 * py - yy, cv2.INTER_LINEAR, borderValue=0); m = cv2.GaussianBlur(m, (0, 0), sigmaX=W * .006, sigmaY=W * .003) * (np.exp(-d / (H * .11)) * (yy > py) * .26)[..., None]
    f = lambda u, w: np.clip(u / w, 0, 1); s = f(xx, W * .05) * f(W - 1 - xx, W * .05) * f(yy, H * .05) * f(H - 1 - yy, H * .05); s = s * s * (3 - 2 * s); return (c3 + m) * s[..., None]
P.write('c13-lamb', DUR, pose, only=[.24, .57, .60, .64, .70, .90, 1.10, 1.66, 2.0, 2.6, 3.4, 3.95, 4.62, 4.74, 5.4] if '--try' in sys.argv else None, cols=5 if '--try' in sys.argv else 6, after=finish)
