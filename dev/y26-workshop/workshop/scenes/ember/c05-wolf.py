"""5장(4월): 동물원 늑대가 철망 밑을 파고 빠져나와, 탐조등이 훑는 밤길을 성큼성큼 걷고, 제집에 엎드려 긴 주둥이를 가지런한 앞발에 얹고 꼬리로 몸을 감고 잔다. 빨강 = 제집의 지붕"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
DUR = 4.4; TS, TH = 1.16, 2.86; CUES = [(.04, 'dig'), (.42, 'leap'), (.92, 'free'), (1.45, 'trot'), (2.05, 'beam'), (TH, 'home'), (3.55, 'sigh')]
S = 47.; GY = 13.; RN = np.random.default_rng(5)
def tufts(line, amp, flow, step=.045, seed=1, w=2.1):
    """윤곽을 따라 털끝을 세운다(고르지 않게). flow: 털이 눕는 쪽"""
    g = np.random.default_rng(seed); q = path(line, 6); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; o = []; x = step * .3; f = np.asarray(flow, float)
    while x < d[-1]:
        h = step * w * g.uniform(.6, 1.15); p = lambda s: A_(np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])); a, b = p(x - h / 2), p(x + h / 2); m = (a + b) / 2; k = amp * g.uniform(.45, 1.35) * math.sin(math.pi * np.clip(.12 + .88 * x / d[-1], 0, 1)) ** .4; e = f + g.normal(0, .10, 2); i = a - (b - a) * .1; o.append(P(curve([(*i, 1), tuple(m + e * k * .45 - (b - a) * .02), (*(m + e * k), 1), tuple(m + e * k * .40 + (b - a) * .30), (*b, 1)], 3))); x += step * g.uniform(.65, 1.5)
    return o
# ---- 늑대: 어깨 높이 1. 앞이 +x, 발밑이 y 0
BODY = [(.44, 1.045), (.24, .975), (.02, .900), (-.22, .895), (-.42, .880), (-.57, .795), (-.640, .660), (-.600, .520), (-.44, .490), (-.27, .580), (-.05, .555), (.18, .500), (.38, .445), (.57, .500), (.70, .640), (.73, .800), (.62, .990)]
HEAD = [(.80, -.115), (.815, -.045), (.77, .005), (.56, .055), (.36, .100), (.235, .200), (.185, .265, 1), (.150, .600, 1), (-.005, .330, 1), (-.035, .315, 1), (-.115, .585, 1), (-.225, .230, 1), (-.36, .100), (-.42, -.120), (-.28, -.330), (-.05, -.330), (.16, -.285), (.45, -.260), (.655, -.235), (.735, -.190), (.70, -.165)]
class Wolf:
    def pose(s, x, y=GY, dy=0., pitch=0., neck=(38, .40), head=-4., tail=(200, -14, 0.), feet=None, S=S):
        """x 몸 가운데, dy 웅크림(어깨 높이 단위), pitch 앞이 들림, neck (각도, 길이), head 고개 각도(+ 위), tail (뿌리 각도, 굽음, 물결). feet: 네 발 (앞 가까운, 앞 먼, 뒤 가까운, 뒤 먼) = (x, y, 접힘)"""
        s.S = S; s.o = A_(x, y); s.pt_ = pitch; s.dy = dy; s.m = lambda q: s.o + S * (rot(np.asarray(q, float), pitch, (0, .75)) + (0, dy)); s.nb = s.m((.52, .84)); s.hb = s.nb + S * neck[1] * A_(math.cos(rad(neck[0] + pitch)), math.sin(rad(neck[0] + pitch))); s.ha = head; s.na_ = neck[0] + pitch; s.tl = tail; s.feet = feet; return s
    def body(s):
        o = [P(s.m(curve(BODY, 6)))]; mv = lambda T_: [(q[0], s.m(q[1])) for q in T_]
        o += mv(tufts([(.12, .93), (.34, 1.01), (.52, 1.02)], .085, (-.75, .62), .05, 3)) + mv(tufts([(.72, .66), (.60, .51), (.44, .45)], .085, (-.62, -.62), .055, 4)) + mv(tufts([(.10, .545), (-.10, .582), (-.24, .606)], .060, (-.96, -.22), .06, 5)) + mv(tufts([(-.60, .76), (-.645, .62), (-.58, .50)], .060, (-.80, -.62), .05, 6)); return o
    def neck(s):
        a, b = s.nb, s.hb; d = (b - a) / np.linalg.norm(b - a); n = A_(-d[1], d[0]); r = s.S * np.array([.285, .245, .200, .158]); u = [0, .35, .7, 1.05]; L = [a + (b - a) * k for k in u]; o = [T(L, r)]; w = lambda k, z: a + (b - a) * k + n * z * s.S
        fl = -d * .75; o += tufts([w(-.05, .27), w(.35, .235), w(.75, .185), w(1.0, .15)], .085 * s.S, fl + n * .62, .052 * s.S, 7) + tufts([w(-.12, -.262), w(.12, -.258), w(.45, -.222), w(.95, -.150)], .120 * s.S, fl - n * .55, .062 * s.S, 8); return o
    def head(s, k=.44): return [P(s.hb + rot(curve(HEAD, 5) * s.S * k, s.ha))]
    def eye(s, k=.44): return [P(s.hb + rot(curve([(.215, .055, 1), (.275, .092), (.335, .055, 1), (.270, .045)], 4) * s.S * k, s.ha))]
    def tail(s):
        a, cu, wv = s.tl; p = [s.m((-.55, .79))]; n = 9; L = .66 * s.S / (n - 1); g = a + s.pt_
        for i in range(n - 1): p.append(p[-1] + L * A_(math.cos(rad(g)), math.sin(rad(g)))); g += cu + wv * math.sin(i * .8)
        p = np.array(p); q = path(p, 4); u = np.linspace(0, 1, len(q)); r = np.interp(u, [0, .18, .45, .72, .92, 1], [.050, .075, .108, .112, .060, .012]) * s.S; d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], 1); e = lambda z, i0, i1: [tuple(v) for v in (q + nn * (r * z)[:, None])[i0:i1:4]]; f = d[len(d) // 2]
        return [T(q, r)] + tufts(e(.9, 5, 30), .075 * s.S, f * .85 - nn[16] * -.45, .055 * s.S, 9) + tufts(e(-.9, 5, 30), .085 * s.S, f * .85 - nn[16] * .45, .055 * s.S, 10)
    def leg(s, i):
        x, y, fold = s.feet[i]; S = s.S; F = A_(x, y)
        if i < 2:                                                                                                                  # 앞다리: 어깨 - 팔꿈치 - 앞무릎 - 발
            R = s.m((.47 if i == 0 else .53, .66)); W = F + S * (A_(-.02, .205) + rot((0, 0), 0)) + S * A_(-.10 * fold, .02 * fold); W = F + S * rot((0, .20), 26 * fold); a, b = .215, .265; v = W - R; D = np.linalg.norm(v); D_ = min(D, (a + b) * S * .998); d = v / max(D, 1e-6); h = (a * a * S * S - b * b * S * S + D_ * D_) / (2 * D_); z = math.sqrt(max((a * S) ** 2 - h * h, 0)); E = R + d * h + A_(d[1], -d[0]) * z; W = R + d * D_; F = W + (F - W)
            return [T([R, E], S * np.array([.120, .082])), along([E, lerp(E, W, .45), W], ((0, .080 * S), (.45, .056 * S), (1, .042 * S)), 10), T([W, lerp(W, F, .75) + (0, .02 * S), F + (0, .026 * S)], S * np.array([.044, .036, .034])), P(F + S * rot(curve([(-.050, .0, 1), (-.050, .050), (.010, .085), (.085, .070), (.128, .030), (.125, .0, 1)], 4), -52 * fold))]
        R = s.m((-.43 if i == 2 else -.37, .715)); W = F + S * rot((-.075, .245), 30 * fold); a, b = .270, .290; v = W - R; D = np.linalg.norm(v); D_ = min(D, (a + b) * S * .998); d = v / max(D, 1e-6); h = ((a * S) ** 2 - (b * S) ** 2 + D_ * D_) / (2 * D_); z = math.sqrt(max((a * S) ** 2 - h * h, 0)); E = R + d * h + A_(-d[1], d[0]) * z; W = R + d * D_       # 뒷다리: 엉덩이 - 무릎(앞) - 뒤꿈치(뒤) - 발
        return [T([R, lerp(R, E, .55), E], S * np.array([.150, .140, .088])), along([E, lerp(E, W, .4), W], ((0, .088 * S), (.4, .060 * S), (1, .040 * S)), 10), T([W, lerp(W, F, .8) + (0, .015 * S), F + (0, .026 * S)], S * np.array([.042, .034, .034])), P(F + S * rot(curve([(-.045, .0, 1), (-.045, .050), (.015, .082), (.090, .068), (.130, .030), (.127, .0, 1)], 4), -52 * fold))]
    def draw(s, c, gap=.6, eye=True):
        f1 = s.leg(1); f3 = s.leg(3); c.put(s.tail()); c.put(f1); c.put(f3); c.put(s.leg(0), gap=gap, over=f1); c.put(s.leg(2), gap=gap, over=f3); c.put(s.body() + s.neck() + s.head()); eye and c.put(s.eye(), tuple(LIGHT), paper=False); return s
W = Wolf()
def gait(ph, T0=.5, amp=.33, lift=.13):
    """걸음 한 바퀴(0..1): 앞 절반은 땅을 뒤로 민다, 뒤 절반은 들어 앞으로"""
    ph %= 1
    if ph < .52: u = ph / .52; return amp * (1 - 2 * u), 0., 0.
    u = (ph - .52) / .48; return amp * (-1 + 2 * ease(u)), lift * math.sin(math.pi * u) ** .9, math.sin(math.pi * min(u * 1.25, 1))
PER = .60; V = 2 * .33 * S / (.52 * PER)
def world(t): return float(keys(t, (0, 50.), (.36, 55., 's'), (.92, 93., 's'), (TS, 99.))) + V * max(0, (lambda q: q * q / .5 if q < .25 else q - .125)(max(t - TS, 0.)))
def ground(X): return GY - 7.5 * np.exp(-((np.asarray(X, float) - 70) / 27.) ** 4)
def pose(t):
    X_ = world(t); k = 1 - ease(t, .34, 1.02); w = ease(t, TS - .05, TS + .28); ph = (t - TS) / PER + .30; sx = float(keys(t, (0, 54), (.9, 64), (TS + .4, 63), (3.2, 68))); cx = X_ - sx; g = float(ground(X_ + 10)); st = lambda dx: float(ground(X_ + dx * S)); wr = math.sin(t * 19) * k; ft = []
    for i, (hx, o, fw) in enumerate(((.47, .0, .30), (.53, .5, .30), (-.47, .5, -.1), (-.41, .0, -.1))):
        a, l, f = gait(ph + o + .03 * (i > 1)); dig = math.sin(t * 17 + (0 if i % 2 else 2.4)); X1 = hx + fw * k + (.10 * dig * k if i < 2 else .06 * dig * k); ft.append((sx + S * lerp(X1, hx + a, w), st(lerp(X1, hx + a, w)) + S * lerp((.05 * max(dig, 0) * k), l, w), float(lerp(.45 * max(dig, 0) * k, f, w))))
    proud = ease(t, .80, 1.02) * (1 - ease(t, TS + .02, TS + .4)); b = math.sin(4 * math.pi * ph); sh = math.sin(t * 44) * math.exp(-((t - .98) / .07) ** 2)
    W.pose(sx, GY + (g - GY) * .7, dy=-.395 * k + .012 * b * w, pitch=float(keys(t, (0, 5), (.35, 9), (.70, 13), (1.0, 2), (1.3, 0))) + 1.4 * wr + .8 * math.sin(2 * math.pi * ph) * w, neck=(float(keys(t, (0, -4), (.4, 6), (.72, 26), (1.0, 62), (TS + .1, 58), (TS + .45, 14))) + 3 * sh * 4 + 2 * b * w, .42), head=float(keys(t, (0, -14), (.4, -4), (.72, 8), (1.0, 10), (TS + .1, 6), (TS + .45, -9))) + 14 * sh + 2.2 * b * w, tail=(float(keys(t, (0, 176), (.7, 186), (1.0, 214), (TS + .35, 224), (3.0, 222))) + 4 * wr, float(keys(t, (0, 2), (1.0, 6), (TS + .35, -4.5))) + 2.2 * math.sin(2 * math.pi * ph - 1.) * w, 3 * math.sin(2 * math.pi * ph * 1.0) * w), feet=ft); return cx
CL = [(RN.uniform(80, 92), RN.uniform(-2.2, 1.6), RN.uniform(.45, 1.), RN.uniform(.55, 1.6), t0 + RN.uniform(0, .06)) for t0 in np.repeat([-.22, -.06, .10, .26, .42], 7)]
def night(t):
    n = ease(t, .70, 1.45); B0 = lerp((1., .93, .78), (.30, .170, .068), n); fr = lambda a: tuple(INK * (1 - a) + np.asarray(B0, np.float32) * a); c = Cv(B0); cx = pose(t); sc = lambda q: np.asarray(q, float) - (cx, 0)
    # 탐조등 둘
    on = ease(t, 1.30, 1.62)
    if on > 0:
        for (bx, a0, a1, w0) in ((12, 74, 34, 1.9), (139, 104, 150, 2.05)):
            a = lerp(a0, a1, .5 - .5 * math.cos(w0 * 2 * (t - 1.3))); o = A_(bx, 22); e = o + 170 * A_(math.cos(rad(a)), math.sin(rad(a))); n_ = A_(-math.sin(rad(a)), math.cos(rad(a))); c.light([P([o + n_ * 1.6, e + n_ * 27, e - n_ * 27, o - n_ * 1.6])], a=.92 * on, fall=(o, 118, 2.4), blur=.35)
    # 아주 옅은 집들
    hz = fr(.86)
    for i in range(9):
        X0 = 118 + i * 47 - (cx - 40) * .42 + 8 * math.sin(i * 2.2); w = 13 + 3 * math.sin(i * 1.7); h = 22 + 5 * math.sin(i * 2.9)
        if n > .02 and -30 < X0 < 180: c.put([P([(X0 - w, 9), (X0 - w, h), (X0 - w - 3, h), (X0, h + 14), (X0 + w + 3, h), (X0 + w, h), (X0 + w, 9)])], tuple(np.asarray(B0) * (1 - .20 * n) + np.asarray(hz) * .20 * n) if n < 1 else hz, paper=False)
    # 철망: 밑이 뜯겨 들렸다
    if cx < 125:
        L = []; hole = lambda x, y: ((x - 74) / 37) ** 2 + ((y - 8) / 41) ** 2 < 1
        for s_ in (1, -1):
            for x0 in np.arange(-130, 260, 10.5):
                y = np.linspace(10, 93, 24); x = x0 + s_ * (y - 10) * .72; k = (x > -40) & (x < 121) & ~hole(x, y); j = np.flatnonzero(np.diff(np.r_[0, k.astype(int), 0])); L += [T(sc(np.stack([x[a:b], y[a:b]], 1)), .42) for a, b in zip(j[::2], j[1::2]) if b - a > 1]
        for a in np.linspace(.12, .88, 9): p = A_(74 + 37 * math.cos(a * math.pi), 8 + 41 * math.sin(a * math.pi)); u = np.linspace(0, 1, 8); q = 5 + 2 * math.sin(a * 20); L.append(T(sc(p + np.stack([(u * q) * -math.cos(a * math.pi) * .5 + 1.4 * np.sin(u * 5 + a * 9) * u, -u * q * .7 + 1.2 * u * u], 1)), .42))
        c.put(L + [T(sc([(-60, 93), (121, 93)]), 1.0), T(sc([(121, 4), (121, 96)]), 1.5), T(sc([(-33, 4), (-33, 96)]), 1.5)], fr(.10), paper=True)
    # 땅(파낸 구덩이)과 튀는 흙
    x = np.linspace(-4, 154, 130); X_ = x + cx; top = ground(X_) + .35 * np.sin(X_ * .5) + .25 * np.sin(X_ * 1.3) + 5.5 * np.exp(-((X_ - 28) / 9.) ** 2); W.draw(c, gap=.65 * ease(t, .55, .95)); c.put([P(np.concatenate([np.stack([x, top], 1), [(154, -4), (-4, -4)]]))]); gs = []
    for i in range(60):
        X0 = 130 + i * 13.7 + 5 * math.sin(i * 3.1) - cx
        if -5 < X0 < 155: h = 2.2 + 2.2 * abs(math.sin(i * 1.9)); gs += [P([(X0 + q * 1.1 - .5, GY - .4), (X0 + q * 1.9 - .9, GY + h * (1 - .25 * abs(q))), (X0 + q * 1.1 + .5, GY - .4)]) for q in (-1, 0, 1)]
    for X0, vx, vz, r, t0 in CL:
        a = t - t0
        if 0 < a < .7: p = A_(X0 - cx + 24 * vx * a, 9 + 78 * vz * a - 150 * a * a); p[1] > 7 and gs.append(P(p + r * curve([(-1, 0), (-.3, .9), (.8, .6), (1, -.3), (.1, -.9)], 3)))
    c.put(gs); return c
# ---- 제집에서 잔다: 옆으로 엎드려 긴 주둥이를 가지런한 앞발 위에 얹었다. 머리는 온전히 빛 앞에 있다
BK = [(30, 9, 1), (27.4, 18), (28.6, 29), (35, 40), (46, 47.5), (58, 50.6), (70, 50.4), (79, 47.2), (86, 41.5), (92, 34), (96, 24), (95, 9, 1)]
SH = [(.795, -.140), (.838, -.085), (.832, -.030), (.785, -.004), (.60, .030), (.42, .072), (.315, .150), (.215, .235), (.110, .280, 1), (-.030, .470), (-.270, .665, 1), (-.255, .450), (-.150, .215, 1), (-.25, .13), (-.36, -.02), (-.35, -.18), (-.22, -.285), (.0, -.290), (.25, -.272), (.50, -.255), (.70, -.238), (.775, -.196), (.735, -.176)]
EAR2 = [(.175, .252, 1), (.085, .410), (-.075, .585, 1), (-.100, .420), (-.03, .250, 1)]
def home(t):
    c = Cv((.26, .145, .056)); c.lit = np.array([1., .93, .74], np.float32); br = math.sin(2 * math.pi * (t - TH - .3) / 1.7); FY = 11.; g = np.random.default_rng(4)
    y = lambda p, k=1.: np.asarray(p, float) + np.stack([0 * np.asarray(p, float)[..., 0], np.clip((np.asarray(p, float)[..., 1] - 15) / 34, 0, 1) * np.clip((100 - np.asarray(p, float)[..., 0]) / 30, 0, 1) * 2.2 * br * k], -1); Yp = lambda pc: [(q[0], y(q[1]), *q[2:]) for q in pc]
    c.put([P([(75, 93), (14, 55), (14, 6), (136, 6), (136, 55)])], (1., .90, .66), paper=False)                      # 환한 집 안
    c.put([box(15.5, 4, 21.5, 58), box(128.5, 4, 134.5, 58)]); c.put([P([(75, 97.5), (3, 54.5), (6.6, 47.5), (75, 88.4), (143.4, 47.5), (147, 54.5)])], RED, rim=.5); st = []
    for i in range(70): x = g.uniform(22, 128); a = g.uniform(-28, 28) + (90 if g.random() < .12 else 0); l = g.uniform(4, 9); p = A_(x, FY + g.uniform(-1., 1.8)); st.append(T([p - l / 2 * A_(math.cos(rad(a)), math.sin(rad(a))), p + l / 2 * A_(math.cos(rad(a)), math.sin(rad(a)))], .45))
    c.put([box(-4, -4, 154, FY)] + st)
    # 앞다리 둘을 가지런히 앞으로 뻗었다
    paw = lambda x, z: [T([(84, z), (104, z - .2), (x - 5, z)], (4.0, 3.2, 2.9)), P(curve([(x - 8, z - 3.4, 1), (x - 8, z + 2.6), (x - 3.4, z + 3.5), (x + 1.6, z + 2.5), (x + 3.6, z - .4), (x + 2.8, z - 3.4, 1)], 5))]; toe = lambda x, z: [T([(x + d, z + 1.6), (x + d + .5, z - 1.2)], .26) for d in (-1.0, 1.2)]
    fz = paw(122.5, 15.6); c.put(fz); c.put(toe(122.5, 15.6), (1., .90, .66), paper=False)
    # 몸통과 등의 털, 목덜미의 두툼한 털
    cv = curve(BK, 7); rim_ = lambda i0, i1, k=1.: [tuple(cv[i] + k * A_(d[1], -d[0]) / np.linalg.norm(d)) for i in range(i0, i1, 3) for d in [cv[i + 1] - cv[i - 1]]]      # 윤곽의 조금 안쪽
    mane = []                                                                                  # 두툼한 목털: 어깨에서 귀 뒤까지 다섯 갈래(고르지 않게)
    for i, l in zip((36, 40, 43, 47, 51), (4.2, 7.0, 5.0, 7.6, 5.6)): d = cv[i + 2] - cv[i - 2]; d = d / np.linalg.norm(d); n = A_(-d[1], d[0]); a_, b_, e_ = cv[i] - d * 2.7 - n * 1.4, cv[i] + d * 3.4 - n * 1.4, cv[i] - d * l * .95 + n * l * .40; mane.append(P(curve([(*a_, 1), tuple(lerp(a_, e_, .55) + n * .25), (*e_, 1), tuple(lerp(b_, e_, .50) + n * 1.15), (*b_, 1)], 5)))
    bod = Yp([P(cv)] + tufts(rim_(21, 37)[::2], 2.6, (-.92, .26), 2.6, 12) + mane); c.put(bod)
    th = Yp([P(curve([(40, 9, 1), (38, 20), (42, 30), (52, 35), (64, 32.5), (71, 24), (70, 9, 1)], 6))]); c.put(th, gap=.95, over=bod, free=[((40, 22), 8)])                                          # 접은 뒷다리
    nz = paw(117.0, 14.2); c.put(nz, gap=.8, over=fz + bod); c.put(toe(117.0, 14.2), (1., .90, .66), paper=False)
    # 머리: 이마에서 코까지 긴 옆선, 반쯤 누운 귀, 감은 눈
    K_ = 31.; tw = 9 * math.exp(-((t - 3.62) / .06) ** 2) * math.sin((t - 3.5) * 52); hb = A_(91.0, 27.6 + .45 * br); H_ = lambda p, a=0.: hb + rot(np.asarray(p, float) * K_, -4.5 + .5 * br + a); er = np.array([q[:2] for q in SH[8:13]]); sh_ = list(SH); w_ = rot(er, tw, (0, .25))
    for i in range(1, 4): sh_[8 + i] = (*w_[i], *SH[8 + i][2:])
    hp = [P(H_(curve(EAR2, 5))), P(H_(curve(sh_, 6)))]; rf = [(q[0], H_(np.asarray(q[1]) / 1.)) for q in tufts([(-.14, .20), (-.29, .11), (-.37, -.03), (-.35, -.18), (-.22, -.28)], .20, (-.84, -.30), .150, 23)]; c.put(hp + rf, gap=1.15, over=bod + nz, free=[])
    c.put([T(H_(path([(.175, .070), (.225, .038), (.290, .034), (.345, .062)])), np.interp(np.linspace(0, 1, 19), [0, .5, 1], [.30, .62, .30]))], tuple(LIGHT), paper=False)                      # 감은 눈
    c.put([T(H_(path([(.745, -.176), (.60, -.170), (.44, -.150), (.33, -.110)])), np.interp(np.linspace(0, 1, 19), [0, .6, 1], [.34, .30, .12]))], tuple(LIGHT), paper=False)                 # 다문 입의 긴 선
    # 꼬리: 엉덩이에서 앞으로 돌아와 몸을 감는다
    k = back(t, TH + .30, TH + .80, 1.2); tip = lerp((47, 12), (87, 15.5), k); mid = lerp((43, 13), (71, 16.0), k); L = path([(33.5, 32), (31, 23), (35, 16.5), lerp((40, 13.5), (52, 15.4), k), mid, tip], 8); u = np.linspace(0, 1, len(L)); r = np.interp(u, [0, .22, .55, .80, .94, 1.], [3.6, 5.6, 7.0, 6.0, 2.8, .4]); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n_ = np.stack([-d[:, 1], d[:, 0]], 1)
    tl = [T(L, r)] + tufts([tuple(v) for v in (L + n_ * (r * .78)[:, None])[12:40:3]], 5.2, (.84, .48), 3.8, 16); c.put(tl, gap=1.15, over=bod + th, free=[((33.5, 31), 6.5)]); c.put([box(-4, -4, 154, FY)] + st[::3]); return c
def draw(t):
    q = ease(t, TH - .02, TH + .26)
    if q <= 0: return night(t)
    b = home(t)
    if q >= 1: return b
    a = night(t); s = int(round(q * a.w)); a.im[:, :a.w - s] = a.im[:, s:].copy(); a.im[:, a.w - s:] = b.im[:, :s]; return a                   # 등이 한 칸 돈다
if __name__ == '__main__': write('c05-wolf', DUR, draw)
