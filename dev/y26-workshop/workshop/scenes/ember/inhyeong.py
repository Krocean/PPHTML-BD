"""inhyeong: 마디가 있는 검은 종이 인형(옆모습)과 무대. c09-run, c09-sun, c10-quit, c11-coin, c12-gate, c12-catch 가 쓴다. (무대와 가위질의 뼈대는 papercut.py 에서 옮겨 왔다)
  bl/bin/python k/cut.py c12-gate [--try 0.3,1.0]       늘 하던 대로 오린다
  bl/bin/python scenes/ember/c12-gate.py 0.3,1.0,…       빠른 시험(블렌더 없이): look/cut/_<이름>-try.jpg (큰 그림), _<이름>-small.jpg (쇼의 크기, 등불빛)
자리: 창의 높이가 100 인 자(왼쪽 아래가 0,0, 위로 +). 넓은 창 150x100, 긴 창 66.7x100, 띠 800x100.
Man(H=키, hair=, top=, leg= …).draw(S, 자세). 자세 = dict(x, y, lean, hunch, head, na=(위팔, 팔꿈치), fa, nl=(넓적다리, 무릎, 발), fl, nt=(손이 닿을 곳) …): 각은 도, 앞으로 +. n = 보는 사람 쪽, f = 먼 쪽"""
import os, sys, math, time
import numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; cv2.setNumThreads(1)
INK, RED, DEEP, AMBER, CREAM, GOLD, LIT, BLUE = (.030, .014, .008), (.88, .055, .03), (.42, .02, .015), (1., .66, .26), (1., .86, .60), (1., .58, .07), (1., .97, .90), (.08, .25, .74)
GAP = .85; pi = math.pi; rad = math.radians; sin, cos = math.sin, math.cos
A = lambda *v: np.array(v, float)
haze = lambda k: tuple(np.array(INK) * (1 - k) + np.array((.86, .60, .34)) * k)
# ---------------------------------------------------------------- 때
def ease(x, a=0., b=1.): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def lin(x, a=0., b=1.): return min(max((x - a) / (b - a), 0), 1)
def keys(t, *k):
    if t <= k[0][0]: return np.asarray(k[0][1], float) * 1.
    for (a, p), (b, q) in zip(k, k[1:]):
        if t <= b: return np.asarray(p, float) + (np.asarray(q, float) - np.asarray(p, float)) * ease(t, a, b)
    return np.asarray(k[-1][1], float) * 1.
def flow(t, *k):
    """keys 와 같지만 마디마다 멈추지 않고 흐른다(단조 삼차)"""
    x = A(*[q[0] for q in k]); V = np.array([np.asarray(q[1], float) for q in k]).reshape(len(k), -1); shp = np.shape(k[0][1]); t = min(max(t, x[0]), x[-1]); h = np.diff(x); d = np.diff(V, axis=0) / h[:, None]; m = np.zeros_like(V)
    for i in range(1, len(x) - 1): w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; s = d[i - 1] * d[i] > 0; m[i][s] = (w1 + w2) / (w1 / d[i - 1][s] + w2 / d[i][s])
    i = min(np.searchsorted(x, t, 'right') - 1, len(h) - 1); u = (t - x[i]) / h[i]; r = (2 * u ** 3 - 3 * u ** 2 + 1) * V[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (3 * u ** 2 - 2 * u ** 3) * V[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1]; return r.reshape(shp) if shp else float(r[0])
def damp(t, a, f=3., tau=.16): return 0. if t < a else math.exp(-(t - a) / tau) * math.cos(2 * pi * f * (t - a))
def over(t, a, d, s=1.7): u = min(max((t - a) / d, 0), 1); v = u - 1; return 1 + (s + 1) * v ** 3 + s * v * v if u > 0 else 0.
# ---------------------------------------------------------------- 꼴
def rot(P, a, o=(0, 0)): c, s = cos(a), sin(a); q = np.asarray(P, float) - o; return np.stack([q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c], -1) + o
def put(P, at=(0, 0), a=0., s=1., flip=False): q = np.asarray(P, float)[..., :2] * s; q = q * (-1, 1) if flip else q; return rot(q, a) + at
def curve(P, n=8, closed=True):
    """점들을 지나는 부드러운 선. 점 (x, y, 1) 은 뾰족한 모서리"""
    P = [tuple(p) for p in P]; X = A(*[p[:2] for p in P]); C = [i for i, p in enumerate(P) if len(p) > 2 and p[2]]; N = len(P)
    if not C and closed: idx = [[(i + j) % N for j in range(-1, 3)] for i in range(N)]
    else:
        if closed: X = np.roll(X, -C[0], 0); C = [c - C[0] for c in C] + [N]; X = np.vstack([X, X[:1]])
        else: C = sorted({0, N - 1} | set(C))
        idx = []
        for a, b in zip(C, C[1:]):
            for i in range(a, b): idx.append([i - 1 if i > a else -1, i, i + 1, i + 2 if i + 2 <= b else -1])
    out = []; u = np.linspace(0, 1, n, endpoint=False)[:, None]
    for a, b, c, d in idx:
        p1, p2 = X[b], X[c]; p0 = X[a] if a >= 0 or (closed and not C) else p1 * 2 - p2; p3 = X[d] if d >= 0 or (closed and not C) else p2 * 2 - p1; d1 = max(np.hypot(*(p1 - p0)), 1e-6) ** .5; d2 = max(np.hypot(*(p2 - p1)), 1e-6) ** .5; d3 = max(np.hypot(*(p3 - p2)), 1e-6) ** .5
        m1 = d2 * ((p1 - p0) / d1 - (p2 - p0) / (d1 + d2) + (p2 - p1) / d2); m2 = d2 * ((p2 - p1) / d2 - (p3 - p1) / (d2 + d3) + (p3 - p2) / d3); out.append((2 * u ** 3 - 3 * u ** 2 + 1) * p1 + (u ** 3 - 2 * u ** 2 + u) * m1 + (3 * u ** 2 - 2 * u ** 3) * p2 + (u ** 3 - u ** 2) * m2)
    q = np.vstack(out); return q if closed else np.vstack([q, X[-1:]])
def disc(c, r, n=40, ry=None): a = np.linspace(0, 2 * pi, n, endpoint=False); return np.stack([c[0] + r * np.cos(a), c[1] + (ry or r) * np.sin(a)], 1)
def rect(x0, y0, x1, y1): return A((x0, y0), (x1, y0), (x1, y1), (x0, y1))
def rrect(x0, y0, x1, y1, r, n=7): a = np.linspace(0, pi / 2, n); f = lambda cx, cy, b: np.stack([cx + r * np.cos(a + b), cy + r * np.sin(a + b)], 1); return np.vstack([f(x1 - r, y1 - r, 0), f(x0 + r, y1 - r, pi / 2), f(x0 + r, y0 + r, pi), f(x1 - r, y0 + r, 1.5 * pi)])
def star(c, r, k=.42, n=5, a=pi / 2): q = np.arange(2 * n) * pi / n + a; R = np.where(np.arange(2 * n) % 2, r * k, r); return np.stack([c[0] + R * np.cos(q), c[1] + R * np.sin(q)], 1)
def path(J, r=.3, n=12):
    J = np.asarray(J, float); P, U = [], []
    for i in range(len(J) - 1):
        a = r if i > 0 else 0.; b = 1 - r if i < len(J) - 2 else 1.; u = np.linspace(a, b, n); P.append(J[i] + (J[i + 1] - J[i]) * u[:, None]); U.append(i + u)
        if i < len(J) - 2: v = np.linspace(0, 1, 9)[1:-1, None]; p, q = J[i] + (J[i + 1] - J[i]) * (1 - r), J[i + 1] + (J[i + 2] - J[i + 1]) * r; P.append((1 - v) ** 2 * p + 2 * v * (1 - v) * J[i + 1] + v ** 2 * q); U.append(i + 1 - r + 2 * r * v[:, 0])
    return np.vstack(P), np.concatenate(U)
def smooth(u, K):
    K = np.asarray(K, float); x = K[:, 0]; i = np.clip(np.searchsorted(x, u, 'right') - 1, 0, len(x) - 2); h = np.maximum(x[i + 1] - x[i], 1e-9); v = np.clip((u - x[i]) / h, 0, 1); d = np.gradient(K[:, 1:], x, axis=0) if len(x) > 2 else np.repeat(np.diff(K[:, 1:], axis=0) / (x[1] - x[0]), 2, 0); v = v[:, None]; h = h[:, None]
    return (2 * v ** 3 - 3 * v ** 2 + 1) * K[i, 1:] + (v ** 3 - 2 * v ** 2 + v) * h * d[i] + (3 * v ** 2 - 2 * v ** 3) * K[i + 1, 1:] + (v ** 3 - v ** 2) * h * d[i + 1]
def strip(P, L, R, cap=(True, True)):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); L, R = np.broadcast_to(L, len(P)), np.broadcast_to(R, len(P)); a, b = P + N * L[:, None], P - N * R[:, None]; q = [np.array([a[i], a[i + 1], b[i + 1], b[i]]) for i in range(len(P) - 1)]; m, w = (a + b) / 2, (L + R) / 2
    return q + [disc(m[i], w[i], 22) for i in range(0, len(P), 3) if w[i] > 0 and (0 < i < len(P) - 1)] + ([disc(m[0], w[0])] if cap[0] else []) + ([disc(m[-1], w[-1])] if cap[1] else [])
def limb(J, K, r=.3, cap=(True, True), s=1.):
    """뼈마디 J, 굵기 표 K = [(자리, 왼쪽, 오른쪽)…] 또는 [(자리, 반지름)…]"""
    P, u = path(J, r); K = [k if len(k) > 2 else (k[0], k[1], k[1]) for k in K]; w = np.maximum(smooth(u, K), .01) * s; return strip(P, w[:, 0], w[:, 1], cap)
def ribbon(P, w, n=8, cap=(True, True)):
    """점들을 지나는 띠. w = 굵기(수 또는 처음..끝의 목록)"""
    q = curve(P, n, False); u = np.linspace(0, 1, len(q)); w = np.interp(u, np.linspace(0, 1, len(w)), w) if np.ndim(w) else np.full(len(q), float(w)); return strip(q, w / 2, w / 2, cap)
def ik(a, b, l1, l2, side=1):
    a, b = A(*a), A(*b); d = b - a; L = min(max(np.hypot(*d), abs(l1 - l2) + 1e-3), (l1 + l2) * .9995); d = d / max(np.hypot(*d), 1e-9); k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - k * k, 0)); return a + d * k + A(-d[1], d[0]) * h * side, a + d * L
# ---------------------------------------------------------------- 종이
class Sheet:
    def __init__(s, W=960, H=640, ss=2): s.w, s.h = W * ss, H * ss; s.k = s.h / 100.; s.pic = np.ones((s.h, s.w, 3), np.float32); s.ink = np.zeros((s.h, s.w), np.uint8); s.lit = np.array(LIT, np.float32); s.W = 100. * W / H; s.gap = GAP; s.ox = s.oy = 0.; s.z = 1.
    def px(s, P): P = np.asarray(P, float); return np.stack([((P[:, 0] - s.ox) * s.z) * s.k, s.h - ((P[:, 1] - s.oy) * s.z) * s.k], 1)
    def box(s, shapes, pad):
        q = [s.px(p) for S_ in shapes for p in ([S_] if isinstance(S_, np.ndarray) else S_) if p is not None and len(p) > 2]
        if not q: return None
        a = np.vstack(q); x0, y0 = np.floor(a.min(0)).astype(int) - pad; x1, y1 = np.ceil(a.max(0)).astype(int) + pad; x0, y0, x1, y1 = max(x0, -pad), max(y0, -pad), min(x1, s.w + pad), min(y1, s.h + pad); return (x0, y0, x1, y1) if x1 - x0 > 2 and y1 - y0 > 2 else None
    def mask(s, shape, b, fillet=0., holes=()):
        x0, y0, x1, y1 = b; m = np.zeros((y1 - y0, x1 - x0), np.uint8); shape = [shape] if isinstance(shape, np.ndarray) else shape
        for p in shape:
            if p is not None and len(p) > 2: cv2.fillPoly(m, [np.round((s.px(p) - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        f = round(fillet * s.k * s.z)
        if f > 1: d = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) <= f; m = np.where(cv2.distanceTransform(d.astype(np.uint8), cv2.DIST_L2, 5) > f, 255, 0).astype(np.uint8) | m
        for p in ([holes] if isinstance(holes, np.ndarray) else holes): cv2.fillPoly(m, [np.round((s.px(p) - (x0, y0)) * 16).astype(np.int32)], 0, cv2.LINE_8, 4)
        return m
    def group(s, parts, gap=None):
        """한 몸: parts = [(꼴, dict(tone=, gap=안쪽 틈, join=[(x,y,r)], fillet=, holes=))]. 몸 둘레에는 다른 검은 종이와의 틈, 몸 안에는 gap 을 준 조각 둘레에만 틈"""
        g = s.gap if gap is None else gap; G = round(g * s.k); parts = [(q, o) for q, o in parts if q is not None and len(q)]; b = s.box([q for q, _ in parts], G + round(max([o.get('fillet', 0) for _, o in parts] + [0]) * s.k * s.z) + 4)
        if b is None: return
        x0, y0, x1, y1 = b; M = [s.mask(q, b, o.get('fillet', 0.), o.get('holes', ())) for q, o in parts]; X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, s.w), min(y1, s.h)
        if X1 <= X0 or Y1 <= Y0: return
        w = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; at = np.s_[Y0:Y1, X0:X1]; pic, ink = s.pic[at], s.ink[at]; own = np.zeros_like(M[0]); lit = s.lit if s.lit.ndim == 1 else None
        L = lambda r: lit if lit is not None else s.lit[at][r]
        if G > 0: U = np.maximum.reduce(M); ring = ((cv2.dilate(U, EL(G)) > 0) & (U == 0))[w] & (ink > 0); pic[ring] = L(ring); ink[ring] = 0
        for (q, o), m in zip(parts, M):
            gi = round(o.get('gap', 0.) * s.k); tn = o.get('tone', 0.); tn = np.asarray(INK if np.ndim(tn) == 0 else tn, np.float32)
            if gi > 0:
                ring = (cv2.dilate(m, EL(gi)) > 0) & (m == 0) & (own > 0)
                for jx, jy, jr in o.get('join', ()): c = s.px([(jx, jy)])[0] - (x0, y0); yy, xx = np.ogrid[:m.shape[0], :m.shape[1]]; ring &= (xx - c[0]) ** 2 + (yy - c[1]) ** 2 > (jr * s.k * s.z) ** 2
                own[ring] = 0; ring = ring[w]; pic[ring] = L(ring); ink[ring] = 0
            m = m > 0; own[m] = 255; m = m[w]; pic[m] = tn; ink[m] = 1 if float(tn.max()) < .3 or o.get('solid') else 0
    def cut(s, shape, tone=0., gap=0., fillet=0., holes=(), a=1., mul=False, soft=0.):
        """종이 한 장(인형이 아닌 것). mul: 비치는 종이(밑의 것과 곱한다)"""
        G, sf = round(gap * s.k), soft * s.k; b = s.box([shape] if isinstance(shape, np.ndarray) else [shape], G + round(fillet * s.k * s.z) + math.ceil(3 * sf) + 4)
        if b is None: return
        x0, y0, x1, y1 = b; m = s.mask(shape, b, fillet, holes); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, s.w), min(y1, s.h)
        if X1 <= X0 or Y1 <= Y0: return
        w = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; at = np.s_[Y0:Y1, X0:X1]; pic, ink = s.pic[at], s.ink[at]; tn = np.asarray(INK if np.ndim(tone) == 0 else tone, np.float32)
        if G > 0: ring = ((cv2.dilate(m, EL(G)) > 0) & (m == 0))[w] & (ink > 0); pic[ring] = s.lit if s.lit.ndim == 1 else s.lit[at][ring]; ink[ring] = 0
        if sf or a < 1 or mul: q = (cv2.GaussianBlur(m, (0, 0), sf) if sf else m)[w].astype(np.float32)[..., None] / 255 * a; pic[:] = pic * (1 - q + q * tn) if mul else pic * (1 - q) + tn * q
        else: q = m[w] > 0; pic[q] = tn; ink[q] = 1 if float(tn.max()) < .3 else 0
    def halo(s, c, r, tone, a=1.):
        """둥글게 번지는 빛깔(밑의 것과 곱한다)"""
        (cx, cy), R = s.px([c])[0], r * s.k * s.z; x0, y0, x1, y1 = max(int(cx - R), 0), max(int(cy - R), 0), min(int(cx + R) + 1, s.w), min(int(cy + R) + 1, s.h)
        if x1 - x0 < 2 or y1 - y0 < 2: return
        y, x = np.ogrid[y0:y1, x0:x1]; q = np.clip(1 - np.hypot(x - cx, y - cy) / R, 0, 1).astype(np.float32); q = (q * q * (3 - 2 * q) * a)[..., None]; s.pic[y0:y1, x0:x1] *= 1 - q + q * np.asarray(tone, np.float32)
    def out(s, W, H): return cv2.resize(s.pic, (W, H), interpolation=cv2.INTER_AREA)
_E = {}
def EL(n):
    if n not in _E: _E[n] = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
    return _E[n]
# ---------------------------------------------------------------- 머리(턱 0, 정수리 1, 앞이 +x)
FACE = [(.02, 1.), (.22, .975), (.36, .885), (.42, .77), (.42, .665), (.385, .585), (.43, .495), (.515, .425), (.53, .385), (.485, .352), (.415, .345), (.445, .30), (.435, .262), (.392, .245), (.43, .212), (.40, .160), (.412, .10), (.385, .03), (.31, -.01), (.20, .0), (.08, .05), (-.02, .06), (-.22, .10), (-.35, .22), (-.43, .40), (-.465, .60), (-.42, .80), (-.28, .94), (-.12, .995)]
KIDF = [(.02, 1.), (.24, .97), (.39, .86), (.45, .70), (.445, .56), (.41, .47), (.45, .405), (.505, .36), (.50, .325), (.435, .30), (.455, .26), (.44, .225), (.41, .205), (.435, .175), (.41, .12), (.40, .06), (.34, .0), (.22, -.02), (.08, .02), (-.02, .04), (-.22, .10), (-.36, .22), (-.45, .40), (-.485, .60), (-.44, .80), (-.30, .94), (-.12, .995)]
CAPSH = [(.40, .69, 1), (.475, .80), (.43, .95), (.26, 1.06), (.0, 1.10), (-.28, 1.05), (-.47, .88), (-.53, .65), (-.50, .42), (-.42, .24), (-.33, .12, 1), (-.18, .30), (.0, .55), (.2, .62)]
def tail(p0, a, L, w, bend=0., n=5):
    """머리채: p0 에서 각 a(도, 아래 = -90, 뒤 = 180)로 L 만큼, bend 만큼 휘며"""
    q = [np.array(p0, float)]; 
    for i in range(n): b = rad(a + bend * (i / (n - 1) - .3)); q.append(q[-1] + L / n * A(cos(b), sin(b)))
    return ribbon(q, w, 6)
def head(kind, sway=0., kid=False):
    """-> 꼴들(머리 자). sway: 머리채가 날리는 각(도, + 위로)"""
    F = [curve(KIDF if kid else FACE, 6)]; H = [curve(CAPSH, 6)]
    if kind == 'bald': return F
    if kind == 'short': return F + H + [curve([(.30, 1.0), (.42, 1.10, 1), (.10, 1.12), (.0, 1.0)], 6)]
    if kind == 'messy': return F + H + [A(a, b, c) for a, b, c in (((.34, .90), (.62, .98), (.20, 1.06)), ((.26, 1.0), (.40, 1.24), (.02, 1.08)), ((.05, 1.05), (.02, 1.30), (-.20, 1.06)), ((-.12, 1.06), (-.32, 1.26), (-.36, 1.0)), ((-.34, 1.0), (-.64, 1.10), (-.50, .82)), ((-.48, .80), (-.72, .72), (-.50, .58)))]
    if kind == 'ponytail': return F + H + tail((-.40, .84), 176 - sway, .95, [.16, .30, .32, .24, .05], 75) + [disc((-.47, .86), .10)]
    if kind == 'bob': return F + [curve([(.40, .69, 1), (.475, .82), (.40, 1.0), (.10, 1.10), (-.28, 1.07), (-.52, .88), (-.61, .58), (-.64 - sway * .004, .25), (-.60 - sway * .009, -.02, 1), (-.36, .02), (-.18, .16), (-.05, .40), (.12, .60)], 6)]
    if kind == 'long': return F + [curve([(.40, .69, 1), (.475, .82), (.40, 1.0), (.10, 1.10), (-.28, 1.07), (-.52, .88), (-.60, .55), (-.62, .20), (-.66 - sway * .01, -.25), (-.58 - sway * .016, -.62, 1), (-.34 - sway * .008, -.45), (-.20, -.05), (-.10, .30), (.12, .60)], 6)]
    if kind == 'bun': return F + H + [disc((-.36, 1.08), .23, ry=.21)]
    if kind == 'perm': return F + [disc(c, r) for *c, r in ((.30, .92, .17), (.12, 1.05, .19), (-.12, 1.08, .20), (-.34, .98, .20), (-.48, .78, .20), (-.52, .55, .19), (-.46, .34, .17), (-.1, .7, .4))]
    if kind == 'apple': return F + H + tail((-.02, 1.05), 100 - sway, .42, [.10, .26, .34, .10], 0, 4)             # 정수리에 묶은 아이의 사과머리
    if kind == 'twin': return F + H + tail((-.44, .55), 215 - sway, .62, [.14, .30, .28, .05], 50)
    if kind == 'cap': return F + [curve([(.44, .66, 1), (.455, .82), (.36, 1.02), (.08, 1.13), (-.24, 1.09), (-.46, .92), (-.51, .66, 1), (-.2, .62), (.2, .62)], 6), curve([(.34, .77), (.60, .76), (.82, .69), (.92, .61), (.90, .575), (.66, .63), (.40, .645)], 5), disc((-.03, 1.13), .045), curve([(-.40, .75), (-.50, .5), (-.44, .28), (-.34, .14, 1), (-.2, .4)], 5)]
    if kind == 'back': return F + [curve([(.40, .72, 1), (.44, .86), (.34, 1.03), (.08, 1.12), (-.24, 1.09), (-.46, .92), (-.50, .64, 1), (-.2, .62), (.2, .66)], 6), curve([(-.40, .78), (-.60, .72), (-.84, .56), (-.86, .50), (-.62, .56), (-.42, .60)], 5)]            # 챙을 뒤로 돌린 모자
    if kind == 'police': return F + [curve([(-.50, .62, 1), (-.52, .80), (-.64, .93), (-.58, 1.04), (-.20, 1.12), (.22, 1.24), (.52, 1.25), (.62, 1.12), (.50, .90), (.445, .66, 1)], 6), curve([(.36, .73), (.56, .70), (.74, .60), (.80, .52), (.76, .49), (.58, .58), (.40, .62)], 5), curve([(-.40, .7), (-.49, .5), (-.44, .28), (-.34, .14, 1), (-.2, .4)], 5)]
    if kind == 'helmet': return F + [curve([(.47, .70, 1), (.55, .88), (.42, 1.12), (.12, 1.25), (-.22, 1.24), (-.52, 1.08), (-.69, .78), (-.69, .46), (-.60, .16), (-.46, .0, 1), (-.18, .02), (.0, .10), (.07, .30), (.12, .55), (.28, .66)], 7), curve([(.40, .86), (.62, .87), (.80, .80), (.86, .72), (.80, .70), (.62, .74), (.44, .72)], 5)]
    raise SystemExit(kind)
# ---------------------------------------------------------------- 손(손목 0, 손끝 +x, 키 자), 신
HAND = dict(fist=[curve([(-.015, -.020), (.020, -.031), (.050, -.028), (.062, .0), (.050, .027), (.018, .030), (-.015, .020)], 6)],
            open=[curve([(-.015, -.019), (.030, -.029), (.072, -.024), (.106, -.010), (.108, .003), (.072, .015), (.045, .021), (-.015, .019)], 6), *ribbon([(.012, .010), (.042, .034), (.066, .044)], [.026, .022, .012], 5)],
            spread=[disc((.032, 0), .029)] + [q for a, l in ((-27, .088), (-9, .100), (9, .098), (26, .086)) for q in ribbon([(.03 * cos(rad(a)), .03 * sin(rad(a)) * 1.2), (l * cos(rad(a)), l * sin(rad(a)))], [.020, .012], 4)] + ribbon([(.008, .012), (.032, .044), (.046, .062)], [.024, .020, .012], 5),
            flat=ribbon([(-.015, 0), (.03, .0), (.075, .001), (.108, .002)], [.040, .046, .038, .016], 5), none=[])
SHOE = [(-.030, .034), (-.044, .004), (-.050, -.034), (-.040, -.046, 1), (.020, -.045), (.060, -.047), (.112, -.045, 1), (.124, -.032), (.108, -.012), (.070, .002), (.036, .022), (.028, .036)]
BOOT = [(-.034, .060), (-.046, .010), (-.052, -.034), (-.042, -.047, 1), (.020, -.046), (.114, -.046, 1), (.126, -.030), (.108, -.006), (.066, .006), (.040, .030), (.036, .060)]
TOP = dict(shirt=[(0, .078, .066), (1, .084, .070), (2, .064, .066), (2.6, .070, .080), (3.2, .075, .075), (3.7, .054, .048), (4, .036, .034)], jacket=[(0, .096, .088), (1, .092, .084), (2, .076, .076), (2.6, .080, .088), (3.2, .083, .082), (3.7, .060, .054), (4, .040, .038)],
           pad=[(0, .112, .108), (1, .116, .110), (2, .104, .106), (3, .110, .112), (3.6, .080, .078), (4, .052, .052)], girl=[(0, .080, .062), (1, .086, .066), (2, .056, .056), (2.6, .060, .078), (3.2, .066, .066), (3.7, .046, .042), (4, .032, .030)], kid=[(0, .100, .094), (1, .100, .098), (2, .092, .098), (3, .088, .086), (3.6, .062, .058), (4, .042, .040)])
LEG = dict(pants=[(0, .076, .088), (.35, .068, .074), (1, .052, .054), (1.4, .050, .056), (2, .046, .048)], slim=[(0, .068, .080), (.5, .056, .062), (1, .043, .043), (1.35, .037, .053), (2, .030, .031)], bare=[(0, .068, .080), (.5, .054, .060), (1, .040, .040), (1.35, .033, .051), (1.75, .025, .033), (2, .025, .027)], kid=[(0, .080, .088), (.5, .070, .074), (1, .058, .058), (2, .052, .052)], wide=[(0, .080, .092), (.5, .078, .084), (1, .072, .074), (2, .068, .072)])
ARM = dict(jacket=[(0, .054, .056), (.5, .046, .048), (1, .041, .044), (1.6, .037, .039), (2, .034, .035)], bare=[(0, .048, .048), (.5, .039, .041), (1, .031, .032), (1.35, .033, .032), (2, .021, .021)], pad=[(0, .068, .068), (.5, .062, .064), (1, .055, .057), (1.5, .054, .054), (2, .043, .043)], kid=[(0, .056, .056), (1, .045, .045), (2, .036, .036)], tee=[(0, .054, .056), (.55, .054, .056), (.62, .040, .040), (1, .031, .032), (1.35, .033, .032), (2, .021, .021)])
# 몸의 마디(키의 몫): 발목 높이, 정강이, 넓적다리, 등(엉덩이-허리-가슴-목), 목, 머리, 위팔, 아래팔
GROWN = dict(ank=.046, shin=.222, thigh=.235, back=(.100, .120, .098), neck=.026, head=.172, up=.158, fore=.146, ha=1.); CHILD = dict(ank=.050, shin=.165, thigh=.172, back=(.090, .100, .085), neck=.012, head=.262, up=.130, fore=.115, ha=1.05)
dn = lambda a: A(sin(rad(a)), -cos(rad(a))); uw = lambda a: A(sin(rad(a)), cos(rad(a)))
REST = dict(x=0., y=0., hipy=None, lift=0., pel=0., lean=0., hunch=0., head=0., na=(8, 12), fa=(-6, 14), nl=(4, 6, 0), fl=(-6, 4, 0), nh='fist', fh='fist', nw=0., fw=0., sway=0., nt=None, ft=None, np=None, fp=None, ne=1, fe=1, shx=0., reach=1.)
def mix(p, q, u):
    """두 자세 사이. 수와 수의 묶음은 섞고, 나머지는 반에서 바꾼다"""
    o = {}
    for k in {**p, **q}:
        a, b = p.get(k, REST.get(k)), q.get(k, REST.get(k))
        o[k] = (a if u < .5 else b) if a is None or b is None or isinstance(a, (str, bool)) or isinstance(b, (str, bool)) else tuple(np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u) if np.ndim(a) else a * (1 - u) + b * u
    return o
def seq(t, *k, f=ease):
    """(때, 자세) 들을 잇는다"""
    if t <= k[0][0]: return dict(k[0][1])
    for (a, p), (b, q) in zip(k, k[1:]):
        if t <= b: return mix(p, q, f(t, a, b))
    return dict(k[-1][1])
class Man:
    def __init__(s, H=66., hair='short', top='jacket', leg='pants', arm=None, kid=False, flip=False, shoe='shoe', headk=1., tone=None, **o):
        s.H, s.hair, s.kid, s.flip, s.o, s.tone = H, hair, kid, flip, o, tone or {}; s.B = dict(CHILD if kid else GROWN); s.B['head'] *= headk; s.T, s.L, s.R = TOP[top], LEG[leg], ARM[arm or (top if top in ARM else 'jacket')]; s.shoe = SHOE if shoe == 'shoe' else BOOT if shoe == 'boot' else []
    turn = None                                                                                # 종이 인형을 돌릴 때: 1 = 오른쪽, 0 = 옆날, -1 = 왼쪽
    def fx(s): f = s.turn if s.turn is not None else -1. if s.flip else 1.; return f if abs(f) > .06 else .06 if f >= 0 else -.06
    def W(s, q): q = np.asarray(q, float); return q * (s.fx(), 1) + (s.X, 0)
    def foot(s, ank, a): return put(curve(s.shoe, 5), ank, rad(a), s.H) if s.shoe else None
    def solve(s, pose):
        """마디의 자리(몸의 자: x 는 앞, y 는 위). 손과 발의 목표는 무대의 자리"""
        p = {**REST, **pose}; B, H = s.B, s.H; s.X = p['x']; loc = lambda q: A((q[0] - s.X) / s.fx(), q[1]); J = {}; th, sh = B['thigh'] * H, B['shin'] * H; low = 0.
        for k in 'nf':
            a, kn, *ft = p[k + 'l']; ft = ft[0] if ft else 0.; K_ = dn(a) * th; An = K_ + dn(a - kn) * sh; J[k + 'leg'] = [A(0, 0), K_, An]; J[k + 'fa'] = ft; low = min(low, An[1] + min((rot(np.array([q[:2] for q in SHOE]) * H, rad(ft)))[:, 1]))
        hy = (-low if p['hipy'] is None else p['hipy'] * H) + p['y'] + p['lift']; hip = A(p['shx'], hy); J['hip'] = hip
        for k in 'nf':
            tg = p[k + 'p']
            if tg is not None: kn, an = ik(hip, loc(tg[:2]) + rot([(0, B['ank'] * H)], rad(J[k + 'fa']))[0], th, sh, 1); J[k + 'leg'] = [hip, kn, an]
            else: J[k + 'leg'] = [q + hip for q in J[k + 'leg']]
        b = np.array(B['back']) * H; a0, a1, a2 = p['pel'], p['lean'], p['lean'] + p['hunch']; P0 = hip; P1 = P0 + uw((a0 + a1) / 2) * b[0]; P2 = P1 + uw(a1) * b[1]; P3 = P2 + uw(a2) * b[2]; J['back'] = [P0 - uw(a0) * .050 * H, P0, P1, P2, P3]; J['a2'] = a2
        S0 = P2 + uw(a2) * b[2] * .52; J['sh'] = S0; na = a2 * .55 + p['head'] * .45; pv = P3 + uw(na) * (B['neck'] * H + .12 * B['head'] * H); J['pv'] = pv; J['ha'] = p['head']
        for k in 'nf':
            o = S0 + (A(.012, .004) * H if k == 'f' else 0); tg = p[k + 't']; u, f = B['up'] * H * p['reach'], B['fore'] * H * p['reach']
            if tg is not None: e, w = ik(o, loc(tg), u, f, p[k + 'e']); d = w - e; an = math.degrees(math.atan2(d[1], d[0]))
            else: a, el = p[k + 'a'][:2]; e = o + dn(a) * u; w = e + dn(a + el) * f; an = a + el - 90
            J[k + 'arm'] = [o, e, w]; J[k + 'hand'] = an + p[k + 'w']
        s.J, s.p = J, p; return J
    def at(s, k, i=-1): return s.W(s.J[k][i] if isinstance(s.J[k], list) else s.J[k])
    def headpt(s, q): return s.W(put([q], s.J['pv'] - rot([(-.04 * s.B['head'] * s.H, .14 * s.B['head'] * s.H)], rad(-s.J['ha']))[0], rad(-s.J['ha']), s.B['head'] * s.H)[0])
    def chest(s, q, a=0.): return s.W(put([q], s.J['back'][3], rad(-s.J['a2'] + a), s.H)[0])
    def on_head(s, shapes): return [np.array([s.headpt(q) for q in P]) for P in ([shapes] if isinstance(shapes, np.ndarray) else shapes)]
    def on_chest(s, shapes, a=0.): return [np.array([s.chest(q, a) for q in P]) for P in ([shapes] if isinstance(shapes, np.ndarray) else shapes)]
    def on_hand(s, k, shapes, a=0.): J = s.J; return [s.W(put(P, J[k + 'arm'][2], rad(J[k + 'hand'] + a), s.H)) for P in ([shapes] if isinstance(shapes, np.ndarray) else shapes)]
    def legs(s, k):
        J, H = s.J, s.H; q = limb(J[k + 'leg'], s.L, .16, s=H); f = s.foot(J[k + 'leg'][2], J[k + 'fa']); q = q + ([f] if f is not None else [])
        if s.o.get('shorts'): w = s.o['shorts']; h, kn = J[k + 'leg'][0], J[k + 'leg'][1]; d = (kn - h) / np.hypot(*(kn - h)); n = A(-d[1], d[0]); e = h + (kn - h) * w; q = q + [np.array([h + n * .078 * H, e + n * .080 * H, e - n * .084 * H, h - n * .092 * H]), disc(h, .088 * H)]
        return [s.W(x) for x in q]
    def arms(s, k, hand=True):
        J, H = s.J, s.H; q = limb(J[k + 'arm'], s.R, .14, s=H); h = HAND[s.p[k + 'h']] if hand else []; return [s.W(x) for x in q] + [s.W(put(x * (1, -1 if k == 'n' and s.o.get('thumb') else 1), J[k + 'arm'][2], rad(J[k + 'hand']), H * s.B['ha'])) for x in h]
    def trunk(s):
        J, H = s.J, s.H; q = limb(J['back'], s.T, .30, s=H) + limb([J['back'][4] - (J['pv'] - J['back'][4]) * .5, J['pv']], [(0, .044), (1, .036 if not s.kid else .034)], .3, s=H); q = [s.W(x) for x in q]
        if s.o.get('skirt'): L, w = s.o['skirt']; q.append(s.skirt(L, w))
        return q
    def skirt(s, L, w):
        """치마: 두 넓적다리를 감싸는 종 모양"""
        J, H = s.J, s.H; h = J['hip']; f = lambda k: h + (J[k + 'leg'][1] - h) * min(L, 1.) + (J[k + 'leg'][2] - J[k + 'leg'][1]) * max(L - 1, 0); a, b = sorted((f('n'), f('f')), key=lambda q: q[0]); up_ = uw(s.p['pel']); n = A(up_[1], -up_[0])
        return s.W(np.vstack([curve([h + up_ * .06 * H - n * .070 * H, h - n * .098 * H, (h + a) / 2 - n * (.075 + w * .5) * H, a - n * (.045 + w) * H], 6, False), curve([b + n * (.045 + w) * H, (h + b) / 2 + n * (.072 + w * .5) * H, h + n * .080 * H, h + up_ * .06 * H + n * .060 * H], 6, False)]))
    def headq(s): return s.on_head(head(s.hair, s.p['sway'], s.kid))
    def parts(s, pose=None, back=(), front=(), under=(), hold=(), arm=True):
        """앞뒤 차례대로의 조각. back: 몸보다 뒤의 물건, front: 몸 위(팔 아래)의 물건, hold: 팔보다 앞의 물건. 저마다 (꼴, 옵션)"""
        if pose is not None: s.solve(pose)
        H, J = s.H, s.J; g = s.o.get('gap', GAP); tn = s.tone; h_, sh = s.W(J['hip']), s.W(J['sh']); P = []
        P += [(s.arms('f'), dict(fillet=.010 * H, tone=tn.get('arm', 0.)))] if arm else []
        P += [(s.legs('f'), dict(fillet=.014 * H, tone=tn.get('leg', 0.)))] + list(back)
        P += [(s.trunk(), dict(fillet=.022 * H, tone=tn.get('top', 0.))), (s.headq(), dict(tone=0.))] + list(under)
        P += [(s.legs('n'), dict(fillet=.014 * H, gap=g, join=[(*h_, .135 * H)], tone=tn.get('leg', 0.)))] + list(front)
        P += [(s.arms('n'), dict(fillet=.010 * H, gap=g, join=[(*(sh + (0, .012 * H)), .058 * H)], tone=tn.get('arm', 0.)))] if arm else []
        return P + list(hold)
    def draw(s, S, pose=None, **k): S.group(s.parts(pose, **k))
# ---------------------------------------------------------------- 몸짓
RUN = np.array([(0, 34, 18, 12), (.06, 24, 32, 0), (.12, 10, 36, 0), (.18, -8, 24, -8), (.25, -30, 14, -40), (.31, -34, 32, -72), (.38, -22, 72, -100), (.46, 2, 108, -110), (.54, 28, 122, -92), (.62, 52, 112, -62), (.70, 70, 92, -30), (.78, 72, 66, -4), (.86, 60, 38, 10), (.93, 46, 22, 16), (1., 34, 18, 12)])
def _cyc(u, col): x = np.r_[RUN[:-1, 0] - 1, RUN[:-1, 0], RUN[:-1, 0] + 1, 2.]; v = np.r_[RUN[:-1, col], RUN[:-1, col], RUN[:-1, col], RUN[0, col]]; return float(smooth(np.array([u % 1.]), np.stack([x, v], 1))[0, 0])
def run(ph, amp=1., lean=13., air=.050, arm=1., **k):
    """달리기 한 바퀴(두 걸음) = ph 0..1. amp: 걸음의 크기"""
    def leg(u): h, kn, f = _cyc(u, 1), _cyc(u, 2), _cyc(u, 3); m = 8; return (m + (h - m) * amp, max(kn * (.35 + .65 * amp), 4), f * (.3 + .7 * amp))
    n, f = leg(ph), leg(ph + .5); c = cos(2 * pi * (ph - .03)); fl = (max(0, sin(2 * pi * ((ph * 2) % 1. - .5) * 1.0)) if (ph * 2) % 1 > .5 else 0.)
    sw = lambda c_: (-8 - 46 * c_ * arm, 92 + 10 * c_ - 14 * max(c_, 0))                                                            # 팔: 뒤로 갈 때(+) 팔꿈치가 높이 빠진다
    d = dict(nl=n, fl=f, lift=air * fl * 66, lean=lean, pel=lean * .3, hunch=2, head=lean * .25, na=sw(c), fa=sw(-c)); d.update(k); return d
def walk(ph, amp=1., lean=2., **k):
    c = cos(2 * pi * ph); leg = lambda u: (lambda h, kn, f: (h * amp, max(kn * amp, 3), f * amp))(*[float(smooth(np.array([u % 1.]), WALK[:, [0, i]])[0, 0]) for i in (1, 2, 3)]); return {**dict(nl=leg(ph), fl=leg(ph + .5), lean=lean, pel=lean * .4, head=0, na=(-20 * c * amp, 14), fa=(20 * c * amp, 14)), **k}
WALK = np.array([(0, 24, 4, 16), (.1, 16, 14, 0), (.25, 2, 8, 0), (.4, -12, 6, -6), (.5, -20, 14, -22), (.6, -14, 42, -50), (.72, 10, 58, -34), (.85, 26, 30, 4), (.95, 26, 6, 16), (1., 24, 4, 16)])
# ---------------------------------------------------------------- 상영
def glow(im, size, hot=((1., .74, .40), (.80, .33, .09))):
    """쇼에서 보이는 모습(대강): 440x293 · 276x414 · 1180x148, 누런 빛, 창살, 흐린 가장자리"""
    W, H = size; f = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); y, x = np.mgrid[:H, :W].astype(np.float32); u, v = x / W - .5, y / H - .5; a = W / H; m = max(1., a * .5); l = np.maximum(1 - np.minimum(x, W - x) / (H * .16 * min(m, 1.4)), 1 - np.minimum(y, H - y) / (H * .12)); in_ = 1 - np.clip(l, 0, 1) ** 2.2; g = np.stack([u * a, v]) * 2.6 + .5; b = abs(g - np.floor(g) - .5); sm = lambda z, p, q: np.clip((z - p) / (q - p), 0, 1); lat = 1 - .20 * np.maximum(sm(b[0], .40, .5), sm(b[1], .405, .5) * .8); d = np.hypot(u, v + .06); k = sm(d, .05, .62)[..., None]; h0, h1 = np.array(hot[0]), np.array(hot[1]); L = f * (h0 * (1 - k) + h1 * k) * (1.1 - .62 * sm(d, 0, .7))[..., None] * lat[..., None] * in_[..., None]; return np.clip(L + np.array([.012, .008, .012]), 0, 1)
SIZE = dict(wide=(960, 640), tall=(640, 960), band=(2048, 256)); SHOW = dict(wide=(440, 293), tall=(276, 414), band=(1180, 148))
g8 = lambda L: np.uint8(np.clip(L, 0, 1) ** (1 / 2.2) * 255 + .5)[..., ::-1].copy()
def play(name, sec, draw, size='wide', ss=2):
    P = sys.modules.get('play'); W, H = SIZE[size]
    if P is not None and 'gather' in getattr(P.write, '__globals__', {}):                    # k/cut.py 가 부른 것: 자세를 정하고(t) 이 그림을 shot 의 자리에 넣는다
        import bpy; r = bpy.context.scene.render; r.resolution_x, r.resolution_y = dict(wide=(384, 256), tall=(256, 384), band=(1024, 128))[size]; now = {}
        def shot(rules, m, w, h, opt, bg=None): S = Sheet(w, h, ss); draw(S, now['t']); return S.out(w, h)
        P.write.__globals__['shot'] = shot; return P.write(name, sec, lambda t: now.update(t=t))
    a = [q for q in sys.argv[1:] if q[0] != '-']; ts = [float(x) for x in a[0].split(',')] if a and a[0][0] != 'n' else list(np.linspace(.0, sec - 1 / 30, int(a[0][1:]) if a else 9)); big, sml = [], []; t0 = time.time(); bw = dict(wide=600, tall=330, band=1600)[size]; n = dict(wide=3, tall=5, band=1)[size]
    for t in ts: S = Sheet(W, H, ss); draw(S, t); L = S.out(W, H); big.append(cv2.putText(cv2.resize(g8(L), (bw, round(bw * H / W)), interpolation=cv2.INTER_AREA), f'{t:.2f}', (8, 20), 0, .55, (40, 40, 200), 1, cv2.LINE_AA)); sml.append(g8(glow(L, SHOW[size])))
    fr = lambda q: cv2.copyMakeBorder(q, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(90, 90, 90)); G = lambda C: np.vstack([np.hstack([fr(q) for q in C[i:i + n]] + [np.full((C[0].shape[0] + 4, C[0].shape[1] + 4, 3), 90, np.uint8)] * (n - len(C[i:i + n]))) for i in range(0, len(C), n)])
    cv2.imwrite(f'{Y}/look/cut/_{name}-try.jpg', G(big), [1, 90]); cv2.imwrite(f'{Y}/look/cut/_{name}-small.jpg', G(sml), [1, 92]); print(f'{len(ts)}장 {time.time() - t0:.1f}초 -> look/cut/_{name}-try.jpg, _{name}-small.jpg')
