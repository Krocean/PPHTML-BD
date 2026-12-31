"""코스피 롤러코스터: 한 해를 꿰는 장면 넷. 기둥은 주식 차트의 봉(빨강 = 오른 날, 파랑 = 내린 날), 그 위를 달리는 길. 모두가 함께 탄다(놀리지 않는다)
  P coaster.py c02 | c04 | c07 | c12  [--try]
2월 25일 6,083.86 → 3월 4일 하루 -12.06% → 3월 5일 +9.63% · 6월 22일 9,114.55 → 6월 23일 8,203.84 · 11월 25일 4,697.51 (1월의 그 자리)"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, bpy
from scipy.interpolate import PchipInterpolator
from mathutils import Matrix
RED, BLUE = (1., .10, .045), (.10, .30, 1.)
def box(c, s): c = np.array(c, float); s = np.array(s, float) / 2; return c + s * np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]), np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
def merge(L):
    V, F, n = [], [], 0
    for v, f in L: V.append(v); F.append(np.asarray(f) + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)
class Track:
    """점들을 지나는 길. s: 길이(m)"""
    def __init__(s, pts):
        p = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; f = PchipInterpolator(d, p); u = np.linspace(0, d[-1], 900); q = f(u); k = np.exp(-.5 * (np.arange(-24, 25) / 9.) ** 2); k /= k.sum(); q = np.stack([np.convolve(np.pad(q[:, i], 24, mode='reflect', reflect_type='odd'), k, 'valid') for i in range(2)], 1); s.q = q; s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s.len = s.l[-1]
    def at(s, d): d = np.clip(d, 0, s.len); return np.array([np.interp(d, s.l, s.q[:, i]) for i in (0, 1)])
    def frame(s, d): a, b = s.at(d - .05), s.at(d + .05); t = (b - a) / max(np.linalg.norm(b - a), 1e-9); p = s.at(d); return np.array([p[0], 0, p[1]]), np.array([t[0], 0, t[1]])
def rails(T, w=.34, col=(1., .74, .30)):
    d = np.linspace(0, T.len, 150); L = []; P0 = np.array([T.at(x) for x in d]); t = np.gradient(P0, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1)
    def tube(y, r, off):
        c = np.stack([P0[:, 0] + n[:, 0] * off, np.full(len(d), y), P0[:, 1] + n[:, 1] * off], 1); a = np.arange(8) / 8 * 2 * np.pi; N3 = np.stack([n[:, 0], 0 * d, n[:, 1]], 1); V = (c[:, None] + r * (np.cos(a)[None, :, None] * N3[:, None] + np.sin(a)[None, :, None] * np.array([0, 1., 0]))).reshape(-1, 3); i = np.arange(len(d) - 1)[:, None] * 8 + np.arange(8); j = np.arange(len(d) - 1)[:, None] * 8 + (np.arange(8) + 1) % 8; return V, np.concatenate([np.stack([i, i + 8, j], -1).reshape(-1, 3), np.stack([j, i + 8, j + 8], -1).reshape(-1, 3)])
    L = [tube(-w, .035, 0), tube(w, .035, 0), tube(0, .055, -.16)]
    for x in np.arange(.1, T.len, .32): p, f = T.frame(x); up = np.cross([0, 1., 0], f) * -1; v, q = box((0, 0, 0), (.07, 2 * w, .05)); L.append((v @ np.stack([f, [0, 1, 0], up]) + p - up * .05, q))
    return K.mesh('rails', *merge(L), P.clay('rails', col, .4, .25), smooth=False)
def candles(rows, y=.75, w=.46):
    """(x, 시작값, 끝값[, 심지 아래, 심지 위]). 오른 날은 빨강, 내린 날은 파랑"""
    R, B = [], []
    for q in rows:
        x, o, c = q[:3]; a, b = min(o, c), max(o, c); lo, hi = q[3:5] if len(q) > 3 else (a - .22, b + .16); L = R if c > o else B; L.append(box((x, y, (a + b) / 2), (w, .30, max(b - a, .08)))); L.append(box((x, y, (lo + hi) / 2), (.08, .08, hi - lo)))
    if R: K.mesh('up', *merge(R), P.clay('up', RED, .5, .55), smooth=False)
    if B: K.mesh('dn', *merge(B), P.clay('dn', BLUE, .5, .85), smooth=False)
def ME(h):
    """'나': 등불을 들고 열세 장을 걷는 그 사람(남색 긴 외투, 빨간 목도리)"""
    return A.actor('man', h=h, wear='jumper pants scarf', hair='short', top=(.20, .34, .95), bottom=(.30, .34, .60), scarf=(1., .13, .06))
class Train:
    """한 칸에 한 사람, 다섯 칸. 사람은 저마다 다르게 생겼다"""
    def __init__(s, n=5, gap=1.06, col=(1., .26, .08), h=1.95, k=1., me=None):
        s.gap = gap; s.k = k; s.cars = []; s.ppl = []; s.M = {}; hair = ['ponytail', 'short', 'long', 'cap', 'bun', 'curly']; tops = [(1., .84, .22), (.95, .95, .90), (1., .45, .62), (.35, .85, .60), (.40, .72, 1.), (1., .60, .22)]
        for i in range(n):
            body = merge([box((0, 0, .16), (.98, .66, .14)), box((.45, 0, .36), (.09, .66, .36)), box((-.45, 0, .46), (.09, .66, .56)), box((0, -.31, .34), (.96, .05, .30)), box((0, .31, .34), (.96, .05, .30))] + ([box((.60, 0, .30), (.26, .50, .26))] if i == 0 else [])); s.cars.append(K.mesh(f'car{i}', body[0] * k, body[1], P.clay(f'car{i}', col, .35, .12), smooth=False))
            s.ppl.append((ME(h) if i == me else A.actor(['woman', 'man'][i % 2], h=h, wear='tee pants', hair=hair[i % 6], top=tops[i % 6], bottom=(.45, .5, .7)), i))
    def put(s, T, d, look, skip=()):
        """d: 맨 앞 칸의 자리(m). look(i) -> dict(arms=, head=, lean=). skip: 아직 안 탄 사람"""
        for i, c in enumerate(s.cars): p, f = T.frame(d - i * s.gap); up = -np.cross([0, 1., 0], f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = f, (0, 1, 0), up, p; c.matrix_world = Matrix(M.tolist()); s.M[i] = M
        for a, i in s.ppl:
            if i in skip: continue
            a.pose(at=(0, 0, 0), face=90, legs=(88, 5, 88, 0), **look(i)); hip = np.array(a.get('hip')); a.o.matrix_world = Matrix(s.M[i].tolist()) @ Matrix.Translation((-hip[0] - .16 * s.k, -hip[1], -hip[2] + .36 * s.k))
NAME = sys.argv[1]; TRY = '--try' in sys.argv
def up(sw=0.): return dict(r=(168 + sw, 18, 14, 0), l=(172 - sw, 20, 10, 0))
if NAME == 'c02':                                                    # 1월: 덜컹덜컹 오르막. 끝에서 다 같이 두 팔
    DUR = 3.; CUES = [(.2, 'clack'), (.55, 'clack'), (.9, 'clack'), (1.25, 'clack'), (1.6, 'clack'), (2.05, 'cheer')]
    P.stage(wide=8.6, at=(0, 0, 3.0), yaw=-13, pitch=3); T = Track([(-6.5, .55), (-4.4, .75), (-2.9, 1.45), (-1.9, 1.95), (-.9, 2.55), (.2, 3.15), (1.3, 3.75), (2.3, 4.35), (3.4, 4.8), (5.2, 5.0)]); rails(T); tr = Train()
    candles([(-3.7, .05, .62), (-3.0, .45, 1.05), (-2.3, 1.10, .72), (-1.6, .80, 1.62), (-.9, 1.5, 2.05), (-.2, 2.15, 1.70), (.5, 1.85, 2.75), (1.2, 2.6, 3.25), (1.9, 3.1, 3.72), (2.6, 3.65, 4.18), (3.3, 4.1, 4.42)])
    def pose(t):
        n = t / .35; k = math.floor(n) + P.ease((n % 1), .0, .45) if t < 1.75 else 5 + (t - 1.75) / .30 * .62; d = 4.0 + k * .55; j = .02 * math.sin(t * 90) * math.exp(-((n % 1) * .35) / .06) if t < 1.75 else 0
        tr.put(T, d + j, lambda i: (lambda u: dict(arms=dict(r=(60 + 108 * u + 6 * math.sin(t * 14 + i), 16, 60 - 46 * u, 0), l=(62 + 110 * u - 6 * math.sin(t * 15 + i), 18, 58 - 46 * u, 0)), head=(-10 * u - 4, 6 * math.sin(t * 9 + i * 2) * u, 0), lean=(4 - 8 * u, 0), hands='open'))(float(P.ease(t, 1.55 + .07 * (i % 5), 1.95 + .07 * (i % 5)))))
elif NAME == 'c04':                                                  # 3월 4일: 바닥으로. 멈칫. 이튿날 솟구친다
    DUR = 3.4; CUES = [(.35, 'hang'), (.75, 'fall'), (1.45, 'thud'), (2.0, 'launch'), (2.6, 'cheer')]
    P.stage(wide=9.5, at=(.1, 0, 3.1), yaw=-13, pitch=3); T = Track([(-7.5, 4.6), (-4.6, 4.75), (-3.0, 4.8), (-2.15, 4.35), (-1.75, 3.2), (-1.35, 1.7), (-.8, .72), (.1, .55), (.85, .95), (1.35, 2.1), (1.8, 3.35), (2.5, 4.15), (3.6, 4.35), (6.8, 4.4)]); rails(T); tr = Train()
    candles([(-3.55, 3.3, 4.2), (-2.75, 3.6, 4.35), (-1.55, 4.1, .25), (1.62, .3, 3.5), (2.6, 3.2, 3.75), (3.4, 3.5, 3.95)], w=.66)
    def pose(t):
        d = float(P.keys(t, (0, 4.0), (.5, 4.75), (.78, 5.3), (1.12, 7.9), (1.45, 10.3), (1.85, 10.75), (2.05, 11.2), (2.45, 14.2), (2.9, 16.4), (3.4, 17.2))); fall = float(P.ease(t, .55, .8) * (1 - P.ease(t, 1.35, 1.55))); low = float(P.ease(t, 1.4, 1.6) * (1 - P.ease(t, 1.95, 2.1))); joy = float(P.ease(t, 2.05, 2.3))
        def look(i):
            f = float(P.ease(t, .5 + .05 * i, .72 + .05 * i) * (1 - P.ease(t, 1.95, 2.12))); j = float(P.ease(t, 2.05 + .04 * i, 2.3 + .04 * i)); w = math.sin(t * 38 + i) * 2.5 * f; mix = lambda a, b, c: tuple(np.array(a) * (1 - f) * (1 - j) + np.array(b) * f * (1 - j) + np.array(c) * j)
            return dict(arms=dict(r=mix((40, 16, 60, 0), (128 + w, 34, 134, 24), (170 + 7 * math.sin(t * 21 + i), 20, 12, 0)), l=mix((42, 16, 58, 0), (128 - w, 34, 134, 24), (172 + 7 * math.sin(t * 23 + i), 20, 12, 0))), head=(38 * f - 12 * j + 6 * low, 8 * math.sin(t * 17 + i * 2) * j, 0), lean=(34 * f - 7 * j + w * .5, 0), hands='open')
        tr.put(T, d, look)
elif NAME == 'c07':                                                  # 6월 22일: 꼭대기. '나'가 달려와 마지막 칸에 올라탄다. 덜컥. 셋이 돌아본다. 다 같이 내려다본다
    DUR = 2.4; CUES = [(.12, 'clack'), (.40, 'clack'), (.80, 'hop'), (.95, 'stop'), (1.95, 'gulp')]
    P.stage(wide=7.4, at=(-.78, 0, 3.72), yaw=-13, pitch=3); T = Track([(-6.8, 1.0), (-4.6, 2.0), (-3.0, 3.0), (-1.7, 3.85), (-.6, 4.35), (.3, 4.45), (.95, 4.25), (1.4, 3.4), (1.7, 2.2), (1.95, 1.0), (2.1, .2)]); rails(T); tr = Train(n=4, me=3); me = tr.ppl[3][0]
    candles([(-3.45, .3, 1.7), (-2.75, .8, 2.2), (-2.05, 1.7, 2.75), (-1.35, 2.4, 3.3), (-.65, 3.0, 3.75), (.05, 3.45, 4.0), (1.75, 3.9, .1)], w=.52)
    def pose(t):
        d = float(P.keys(t, (0, 6.75), (.20, 7.05), (.24, 7.05), (.46, 7.45), (.50, 7.45), (.80, 7.98), (.90, 8.02), (1.02, 7.96), (1.12, 8.0), (1.88, 8.0), (1.98, 8.14), (2.4, 8.16))); peek = float(P.ease(t, 1.95, 2.15)); back = float(P.ease(t, 1.18, 1.34) * (1 - P.ease(t, 1.78, 1.92))); sit = t >= .86; got = float(P.ease(t, .86, .98) * (1 - P.ease(t, 1.62, 1.86))); sh = math.sin(t * 60) * .8 * peek
        def look(i):
            if i == 3: return dict(arms=dict(r=(40 + 130 * got + 34 * peek, 10 + 12 * got, 70 - 56 * got + 20 * peek, 0), l=(42 + 130 * got + 34 * peek, 10 + 12 * got, 68 - 54 * got + 20 * peek, 0)), head=(4 - 16 * got + 32 * peek, 10 * math.sin(t * 17) * got, 0), lean=(4 + 20 * got + 24 * peek + sh, 0), hands='open' if got > .3 else 'fist')
            return dict(arms=dict(r=(38 + 34 * peek, 10, 72 + 20 * peek, 0), l=(40 + 34 * peek, 10, 70 + 20 * peek, 0)), head=(8 + 34 * peek - 4 * back, sh, 96 * back), lean=(4 + 24 * peek + sh, 0), twist=34 * back, hands='fist')
        tr.put(T, d, look, skip=() if sit else (3,))
        if not sit:
            u = max(t - .58, 0) / .28; s0 = float(P.keys(t, (0, 1.15), (.58, 3.55), (.86, d - 3 * tr.gap))); p, f = T.frame(s0); up = np.array([-f[2], 0, f[0]]); z = .06 + .95 * 4 * u * (1 - u) + .34 * u
            if u <= 0: me.act('run', t + .1, at=(0, 0, 0), face=90, v=4.2, speed=1.25); p = p - np.array([me.get('hip')[0], 0, 0])
            else: me.pose(at=(0, 0, 0), face=90, legs=dict(r=(70, 6, 84, 0), l=(34 + 40 * u, 6, 88, 0)), arms=dict(r=(150, 24, 20, 0), l=(158, 24, 20, 0)), lean=(10, 0), head=(-10, 0, 0), hands='open')
            q = p + up * z; me.o.matrix_world = Matrix.Translation((float(q[0]), 0., float(q[2])))
elif NAME == 'c12':                                                  # 한 해 전체: 코스피가 그린 산. 내려와 멈춘 곳은 1월의 그 높이
    DUR = 1.9; CUES = [(.05, 'rush'), (.95, 'brake'), (1.15, 'stop')]
    K0 = [(1.7, 4953), (2.8, 6084), (3.05, 5094), (3.4, 5700), (4.2, 6500), (5.2, 7385), (5.85, 8048), (6.6, 9064), (6.75, 9115), (6.95, 8204), (8.0, 6595), (10., 6838), (10.5, 5554), (11.8, 4698), (12.0, 4700)]; X = lambda m: (m - 6.85) * 1.22; Z = lambda v: .75 + (v - 4700) / 4415 * 5.0
    P.stage(wide=16.6, at=(.1, 0, 3.75), yaw=-13, pitch=3); T = Track([(-9.6, Z(4800)), (-7.6, Z(4850)), *[(X(m), Z(v)) for m, v in K0], (8.2, Z(4700)), (10.2, Z(4700))]); rails(T, w=.55, col=(1., .72, .28)); tr = Train(n=4, gap=1.55, h=2.75, k=1.5, me=3)
    r = np.random.default_rng(3); C = []; m = 1.55; f = lambda m: np.interp(m, [q[0] for q in K0], [Z(q[1]) for q in K0])
    while m < 12.1: o, c = f(m) - .62, f(m + .30) - .62; C.append((X(m + .15), o, c if abs(c - o) > .12 else o + .16 * (1 if r.random() < .5 else -1), min(o, c) - .16, max(o, c) + .12)); m += .30
    candles(C, w=.27, y=1.1)
    def pose(t):
        L = T.len; i0 = np.argmax(T.q[:, 1]); s0 = T.l[i0]; s1 = float(np.interp(7.6, T.q[:, 0], T.l)); d = float(P.keys(t, (0, s0 - .2), (.25, s0 + 2.2), (.62, s0 + (s1 - s0) * .62), (1.0, s1 - .7), (1.16, s1), (1.24, s1 - .10), (1.32, s1), (1.9, s1))); up_ = float(1 - P.ease(t, .95, 1.2)); jerk = math.exp(-max(t - 1.12, 0) / .10) * (t > 1.12)
        tr.put(T, d, lambda i: dict(arms=dict(r=(60 + 110 * up_, 18, 50 - 36 * up_, 0), l=(62 + 110 * up_, 20, 48 - 34 * up_, 0)), head=(24 * jerk - 8 * up_, 0, 0), lean=(24 * jerk - 6 * up_, 0), hands='open'))
P.write(f'{NAME}-coaster', DUR, pose, only=([.3, .45, .55, .66, .75, .86, 1.0, 1.45, 1.93, 2.35] if NAME == 'c07' else [.1, .6, .9, 1.2, 1.55, 1.9, 2.15, 2.5, 3.3] if NAME == 'c04' else [round(x * DUR, 2) for x in (.02, .25, .45, .62, .8, .97)]) if TRY else None)
