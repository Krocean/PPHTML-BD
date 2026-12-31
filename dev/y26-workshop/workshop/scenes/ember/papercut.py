"""papercut: 검은 종이를 손으로 오린 옆모습 그림자 인형과 무대(평면). 장면 파일은 draw(S, t) 하나만 쓰고 papercut.play(이름, 초, draw) 를 부른다.
  bl/bin/python k/cut.py c04-dino [--try 0.3,1.0]      늘 하던 대로 오린다(cut.py 의 shot 자리에 이 그림이 들어간다): film/cut/<이름>/, look/cut/<이름>.jpg
  bl/bin/python scenes/ember/c04-dino.py 0.3,1.0,…      빠른 시험(블렌더 없이 몇 초): look/cut/_<이름>-try.jpg (위 = 큰 그림, 아래 = 쇼의 크기 440x293 으로 등불에 비친 모습)
자리: 창의 높이가 100 인 자(가로 0..150, 세로 0..100, 위로 +). 그림 = 빛이 지나가는 만큼(0 검은 종이, 1 빛).
S.cut(꼴, 종이, gap=빛 틈의 굵기, join=[(x,y,r)] 틈을 내지 않을 이음매, fillet=오목한 곳을 둥글게, soft=막에서 먼 그림자의 흐림). 꼴 = 여러 모서리들의 목록(합쳐서 한 장으로 오린다)."""
import os, sys, math, time
import numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; cv2.setNumThreads(1)
INK, RED, DEEP, AMBER, CREAM, GOLD, LIT = (.030, .014, .008), (.88, .055, .03), (.42, .02, .015), (1., .66, .26), (1., .86, .60), (1., .58, .07), (1., .97, .90)
GAP = .82                                                                                    # 빛 틈(창 높이의 %). cut.py 의 6.5px 보다 조금 가늘다
sin, cos, pi = math.sin, math.cos, math.pi
rad = math.radians
A = lambda *v: np.array(v, float)
haze = lambda k: tuple(np.array(INK) * (1 - k) + np.array((.86, .60, .34)) * k)              # 먼 종이: k 0..1 옅게
# ---------------------------------------------------------------- 때
def ease(x, a=0., b=1.): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def lin(x, a=0., b=1.): return min(max((x - a) / (b - a), 0), 1)
def keys(t, *k):
    """(때, 값) 들을 부드럽게 잇는다. 값은 수, 배열"""
    if t <= k[0][0]: return np.asarray(k[0][1], float) * 1.
    for (a, p), (b, q) in zip(k, k[1:]):
        if t <= b: return np.asarray(p, float) + (np.asarray(q, float) - np.asarray(p, float)) * ease(t, a, b)
    return np.asarray(k[-1][1], float) * 1.
def pop(t, a, d, s=1.7): u = min(max((t - a) / d, 0), 1); v = u - 1; return 1 + (s + 1) * v ** 3 + s * v * v if u > 0 else 0.
def damp(t, a, f=3., tau=.16): return 0. if t < a else math.exp(-(t - a) / tau) * math.cos(2 * pi * f * (t - a))
# ---------------------------------------------------------------- 꼴
def rot(P, a, o=(0, 0)): c, s = cos(a), sin(a); q = np.asarray(P, float) - o; return np.stack([q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c], -1) + o
def put(P, at=(0, 0), a=0., s=1., flip=False):
    """자기 자리의 점들 -> 놓을 곳(각 a 는 라디안, flip 은 왼쪽을 보게)"""
    q = np.asarray(P, float)[..., :2] * s; q = q * (-1, 1) if flip else q; return rot(q, a) + at
def curve(P, n=9, closed=True):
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
def path(J, r=.3, n=14):
    """뼈마디 J 를 잇고 마디를 둥글린다 -> 점들, 자리(0..마디 수-1)"""
    J = np.asarray(J, float); P, U = [], []
    for i in range(len(J) - 1):
        a = r if i > 0 else 0.; b = 1 - r if i < len(J) - 2 else 1.; u = np.linspace(a, b, n); P.append(J[i] + (J[i + 1] - J[i]) * u[:, None]); U.append(i + u)
        if i < len(J) - 2: v = np.linspace(0, 1, 9)[1:-1, None]; p, q = J[i] + (J[i + 1] - J[i]) * (1 - r), J[i + 1] + (J[i + 2] - J[i + 1]) * r; P.append((1 - v) ** 2 * p + 2 * v * (1 - v) * J[i + 1] + v ** 2 * q); U.append(i + 1 - r + 2 * r * v[:, 0])
    return np.vstack(P), np.concatenate(U)
def smooth(u, K):
    """(자리, 값…) 표를 매끈하게 읽는다"""
    K = np.asarray(K, float); x = K[:, 0]; i = np.clip(np.searchsorted(x, u, 'right') - 1, 0, len(x) - 2); h = np.maximum(x[i + 1] - x[i], 1e-9); v = np.clip((u - x[i]) / h, 0, 1); d = np.gradient(K[:, 1:], x, axis=0) if len(x) > 2 else np.repeat(np.diff(K[:, 1:], axis=0) / (x[1] - x[0]), 2, 0); v = v[:, None]; h = h[:, None]
    return (2 * v ** 3 - 3 * v ** 2 + 1) * K[i, 1:] + (v ** 3 - 2 * v ** 2 + v) * h * d[i] + (3 * v ** 2 - 2 * v ** 3) * K[i + 1, 1:] + (v ** 3 - v ** 2) * h * d[i + 1]
def strip(P, L, R, cap=(True, True)):
    """가운데 선 P 를 왼쪽 L, 오른쪽 R 만큼 부풀린 꼴(네모들과 끝의 둥근 마개)"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); L, R = np.broadcast_to(L, len(P)), np.broadcast_to(R, len(P)); a, b = P + N * L[:, None], P - N * R[:, None]; q = [np.array([a[i], a[i + 1], b[i + 1], b[i]]) for i in range(len(P) - 1)]; m, w = (a + b) / 2, (L + R) / 2
    return q + [disc(m[i], w[i], 26) for i in range(0, len(P), 3) if w[i] > 0 and (0 < i < len(P) - 1)] + ([disc(m[0], w[0])] if cap[0] else []) + ([disc(m[-1], w[-1])] if cap[1] else [])
def limb(J, K, r=.3, cap=(True, True), s=1.):
    """뼈마디 J, 굵기 표 K = [(자리, 왼쪽, 오른쪽)…] 또는 [(자리, 반지름)…]"""
    P, u = path(J, r); K = [k if len(k) > 2 else (k[0], k[1], k[1]) for k in K]; w = np.maximum(smooth(u, K), .01) * s; return strip(P, w[:, 0], w[:, 1], cap)
def ik(a, b, l1, l2, side=1):
    """두 마디: a 에서 b 로. side = 마디가 꺾이는 쪽(+1 왼쪽). -> (가운데 마디, 끝)"""
    a, b = A(*a), A(*b); d = b - a; L = min(max(np.hypot(*d), abs(l1 - l2) + 1e-3), (l1 + l2) * .9995); d = d / max(np.hypot(*d), 1e-9); k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - k * k, 0)); return a + d * k + A(-d[1], d[0]) * h * side, a + d * L
def morph(P, Q, k, n=160):
    """꼴 P 에서 꼴 Q 로(둘레를 같은 길이로 나눠 짝짓는다. 첫 점끼리 짝)"""
    def even(X): X = np.vstack([X, X[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; s = np.linspace(0, d[-1], n, endpoint=False); return np.stack([np.interp(s, d, X[:, 0]), np.interp(s, d, X[:, 1])], 1)
    return even(P) * (1 - k) + even(Q) * k
# ---------------------------------------------------------------- 종이
class Sheet:
    def __init__(s, W=960, H=640, ss=1.5): s.w, s.h = round(W * ss), round(H * ss); s.k = s.h / 100.; s.pic = np.ones((s.h, s.w, 3), np.float32); s.ink = np.zeros((s.h, s.w), np.float32); s.pap = s.ink.copy(); s.view()
    def view(s, x=75., y=50., z=1.): s.x, s.y, s.z = x, y, z
    def px(s, P): P = np.asarray(P, float); return np.stack([(P[:, 0] - s.x) * s.z * s.k + s.w / 2, s.h / 2 - (P[:, 1] - s.y) * s.z * s.k], 1)
    def mask(s, shape, pad):
        shape = [shape] if isinstance(shape, np.ndarray) else shape; q = [s.px(p) for p in shape if p is not None and len(p) > 2]
        if not q: return None
        a = np.vstack(q); x0, y0 = np.floor(a.min(0)).astype(int) - pad; x1, y1 = np.ceil(a.max(0)).astype(int) + pad; x0, y0, x1, y1 = max(x0, -pad), max(y0, -pad), min(x1, s.w + pad), min(y1, s.h + pad)
        if x1 - x0 < 2 or y1 - y0 < 2: return None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for p in q: cv2.fillPoly(m, [np.round((p - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        return m, x0, y0
    def cut(s, shape, tone=0., gap=None, join=(), fillet=0., soft=0., holes=(), on='ink', mul=False, a=1.):
        """종이 한 장을 얹는다. tone: 0 검은 종이 | (r,g,b) 색종이 | 'lit' 구멍. gap: 아래 종이와의 사이에 내는 빛 틈(on='ink' 검은 종이에만, 'all' 색종이에도)"""
        gap = GAP if gap is None else gap; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2); u = s.k * s.z; g, f, sf = round(gap * s.k), round(fillet * u), soft * u; r = s.mask(shape, g + f + math.ceil(3 * sf) + 3)
        if r is None: return
        m, x0, y0 = r
        if f > 0: m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, el(f))
        if holes:
            h_ = np.zeros_like(m)
            for p in holes: cv2.fillPoly(h_, [np.round((s.px(p) - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
            m[h_ > 0] = 0
        H, W = m.shape; X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + W, s.w), min(y0 + H, s.h)
        if X1 <= X0 or Y1 <= Y0: return
        w = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; at = np.s_[Y0:Y1, X0:X1]; ink, pic, pap = s.ink[at], s.pic[at], s.pap[at]; tn = np.asarray(LIT if isinstance(tone, str) else INK if np.ndim(tone) == 0 and tone == 0 else tone, np.float32); dark = float(tn.max()) < .3
        if g > 0 and not sf:
            ring = (cv2.dilate(m, el(g)) > 0) & (m == 0)
            for jx, jy, jr in join: c = s.px([(jx, jy)])[0] - (x0, y0); yy, xx = np.ogrid[:H, :W]; ring &= (xx - c[0]) ** 2 + (yy - c[1]) ** 2 > (jr * u) ** 2
            ring = ring[w] & ((ink if on == 'ink' else pap) > .5); pic[ring] = LIT; ink[ring] = 0; pap[ring] = 0
        if not sf and a >= 1 and not mul: i = m[w] > 0; pic[i] = tn; ink[i] = 1. if dark else 0.; pap[i] = 0. if isinstance(tone, str) else 1.; return
        if sf > 4: n = int(sf // 2); b = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (max(W // n, 1), max(H // n, 1)), interpolation=cv2.INTER_AREA), (0, 0), sf / n), (W, H), interpolation=cv2.INTER_LINEAR)
        elif sf: b = cv2.GaussianBlur(m, (0, 0), sf)
        else: b = m
        al = b[w].astype(np.float32) * (a / 255); q = al[..., None]
        pic[:] = pic * (1 - q + q * tn) if mul else pic * (1 - q) + tn * q; ink[:] = ink * (1 - al) + (al if dark else 0); pap[:] = pap * (1 - al) + (0 if isinstance(tone, str) else al)
    def field(s, d, tone=0., soft=0.):
        """거리 그림(sdf, 창 전체 480x320) 의 0 보다 안쪽을 종이로 얹는다"""
        q = cv2.resize(d, (s.w, s.h), interpolation=cv2.INTER_CUBIC) * s.w / 480; al = np.clip(.5 - q, 0, 1).astype(np.float32)
        if soft > 0: al = cv2.GaussianBlur(al, (0, 0), soft * s.k)
        tn = np.asarray(INK if np.ndim(tone) == 0 else tone, np.float32); s.pic[:] = s.pic * (1 - al[..., None]) + tn * al[..., None]; s.ink *= 1 - al; s.pap[:] = np.maximum(s.pap, al)
        if tn.max() < .3: s.ink[:] = np.maximum(s.ink, al)
    def floor(s, y=6., tone=0.): s.cut([np.array([(-20, -20), (-20, y), (30, y + .25), (75, y - .1), (120, y + .2), (170, y), (170, -20)], float)], tone, gap=0)
    def out(s, W, H): return cv2.resize(s.pic, (W, H), interpolation=cv2.INTER_AREA)
def sdf(shape):
    """꼴 -> 테두리까지의 거리(안 -, 밖 +), 480x320"""
    S = Sheet(480, 320, 1); m = np.zeros((320, 480), np.uint8)
    for p in ([shape] if isinstance(shape, np.ndarray) else shape): cv2.fillPoly(m, [np.round(S.px(p) * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
    return cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5) + (m > 0) * .5 - (m == 0) * .5
# ---------------------------------------------------------------- 상영
def lantern(im):
    """쇼에서 보이는 모습(대강): 440x293, 누런 빛, 창살, 흐린 가장자리"""
    W, H = 440, 293; f = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); y, x = np.mgrid[:H, :W].astype(np.float32); u, v = x / W - .5, y / H - .5; a = W / H; l = ((2 * abs(u)) ** 4 + (2 * abs(v)) ** 4) ** .25; in_ = 1 - np.clip((l - .76) / (1.03 - .76), 0, 1); in_ = in_ * in_ * (3 - 2 * in_); g = np.stack([u * a, v]) * 2.6 + .5; b = abs(g - np.floor(g) - .5); sm = lambda z, p, q: np.clip((z - p) / (q - p), 0, 1); lat = 1 - .20 * np.maximum(sm(b[0], .40, .5), sm(b[1], .405, .5) * .8); d = np.hypot(u, v + .06); k = sm(d, .05, .62)[..., None]; hot, rim = np.array([1., .74, .40]), np.array([.80, .33, .09]); L = f * (hot * (1 - k) + rim * k) * (1.1 - .62 * sm(d, 0, .7))[..., None] * lat[..., None] * in_[..., None]; return np.clip(L + np.array([.012, .008, .012]), 0, 1)
def play(name, sec, draw, size=(960, 640)):
    P = sys.modules.get('play')
    if P is not None and 'gather' in getattr(P.write, '__globals__', {}):                    # k/cut.py 가 부른 것
        import bpy; r = bpy.context.scene.render; r.resolution_x, r.resolution_y = 384, 256 if size[0] > size[1] else 576; now = {}
        def shot(rules, m, W, H, opt, bg=None): S = Sheet(W, H); draw(S, now['t']); return S.out(W, H)
        P.write.__globals__['shot'] = shot; return P.write(name, sec, lambda t: now.update(t=t))
    a = [q for q in sys.argv[1:] if q[0] != '-']; ts = [float(x) for x in a[0].split(',')] if a else list(np.linspace(.05, sec - .05, 8)); big, sml = [], []; t0 = time.time(); W, H = size; g8 = lambda L: np.uint8(np.clip(L, 0, 1) ** (1 / 2.2) * 255 + .5)[..., ::-1].copy()
    for t in ts: S = Sheet(W, H); draw(S, t); L = S.out(W, H); big.append(cv2.putText(cv2.resize(g8(L), (600, 400), interpolation=cv2.INTER_AREA), f'{t:.2f}', (8, 20), 0, .55, (40, 40, 200), 1, cv2.LINE_AA)); sml.append(g8(lantern(L)))
    n = 3 if len(ts) <= 9 else 4; fr = lambda q: cv2.copyMakeBorder(q, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(90, 90, 90)); G = lambda C: np.vstack([np.hstack([fr(q) for q in C[i:i + n]] + [np.full((C[0].shape[0] + 4, C[0].shape[1] + 4, 3), 90, np.uint8)] * (n - len(C[i:i + n]))) for i in range(0, len(C), n)]); cv2.imwrite(f'{Y}/look/cut/_{name}-try.jpg', G(big), [1, 90]); cv2.imwrite(f'{Y}/look/cut/_{name}-small.jpg', G(sml), [1, 92]); print(f'{len(ts)}장 {time.time() - t0:.1f}초 -> look/cut/_{name}-try.jpg, _{name}-small.jpg')
# ---------------------------------------------------------------- 사람(옆모습, 오른쪽을 본다. 뼈마디는 키 = 1 인 자로 잰다)
FACE = dict(                                                                                  # 머리 높이 = 1, (0,0) = 목이 붙는 곳. 목 앞에서 얼굴을 타고 올라가 뒤통수로
    man=[(.10, -.04), (.20, .02), (.335, .015), (.40, .055), (.415, .115), (.385, .165), (.415, .205), (.392, .232), (.422, .262), (.398, .305), (.50, .345), (.512, .372), (.425, .475), (.425, .53), (.44, .56), (.425, .66), (.375, .80), (.23, .93), (.02, .985), (-.22, .92), (-.40, .72), (-.435, .50), (-.38, .30), (-.27, .15), (-.20, .0)],
    kid=[(.08, -.03), (.18, .045), (.30, .03), (.375, .065), (.395, .125), (.372, .17), (.402, .205), (.382, .23), (.408, .258), (.388, .300), (.470, .350), (.474, .375), (.408, .44), (.42, .54), (.445, .66), (.40, .81), (.25, .94), (.02, .99), (-.24, .92), (-.42, .72), (-.455, .50), (-.38, .27), (-.25, .13), (-.15, .0)])
HAIR = dict(
    short=[[(.30, .60, 1), (.415, .70), (.47, .82), (.36, .97), (.12, 1.055), (-.18, 1.02), (-.41, .84), (-.49, .58), (-.45, .36), (-.335, .18, 1), (-.20, .30), (.0, .50)]],
    girl=[[(.40, .50, 1), (.475, .60), (.485, .74), (.40, .91), (.20, 1.03), (-.08, 1.05), (-.34, .94), (-.49, .72), (-.50, .48), (-.42, .26), (-.28, .12), (-.1, .3), (.1, .55)]],
    bob=[[(.36, .56, 1), (.455, .62), (.47, .76), (.36, .95), (.10, 1.06), (-.20, 1.03), (-.44, .84), (-.54, .55), (-.55, .28), (-.52, .06, 1), (-.30, .02), (-.02, .05, 1), (.04, .22), (.10, .42), (.2, .56)]])
def tail_(sw=0., L=1.):
    """묶은 머리: 끈 자리에서 뒤로 넘어가 떨어진다. sw = 흔들림"""
    c, _ = path([(-.38, .74), (-.70 - .05 * sw, .84), (-.86 - .22 * sw, .40), (-.80 - .42 * sw, -.05 * L), (-.70 - .62 * sw, -.42 * L)], .42, 8); return strip(c, smooth(np.linspace(0, 1, len(c)), [(0, .075), (.25, .150), (.55, .165), (.8, .115), (1, .012)])[:, 0], smooth(np.linspace(0, 1, len(c)), [(0, .075), (.25, .150), (.55, .150), (.8, .100), (1, .012)])[:, 0])
HAND = dict(                                                                                  # 손목이 (0,0), 손끝이 +x, 엄지는 +y 쪽. 자 = 손 길이
    open=[(-.12, .20), (.12, .25), (.30, .50, 1), (.42, .52), (.44, .40), (.36, .24), (.62, .26), (.92, .16), (1.02, .04), (.90, -.08), (.55, -.20), (.20, -.24), (-.12, -.19)],
    flat=[(-.12, .19), (.15, .24), (.40, .27), (.72, .20), (1.0, .08), (1.02, -.02), (.72, -.13), (.35, -.21), (-.12, -.19)],
    fist=[(-.12, .19), (.10, .27), (.34, .34), (.58, .30), (.70, .10), (.66, -.14), (.48, -.29), (.20, -.30), (-.12, -.19)],
    palm=[(-.12, .19), (.12, .30), (.20, .62), (.33, .66), (.40, .42), (.60, .46), (.98, .42, 1), (1.02, .30), (.74, .22), (1.08, .16, 1), (1.10, .04), (.76, .04), (1.02, -.08, 1), (1.0, -.19), (.60, -.20), (.25, -.27), (-.12, -.19)])
SHOE = dict(shoe=[(-.36, .42), (-.44, .10), (-.42, -.20, 1), (.62, -.20, 1), (.80, -.10), (.74, .08), (.48, .20), (.28, .46)], boot=[(-.40, .75), (-.50, .2), (-.46, -.22, 1), (.72, -.22, 1), (.88, -.08), (.80, .16), (.50, .30), (.34, .75)])
PROP = dict(leg=(.245, .235), ank=.040, spine=(.105, .115, .105), neck=.052, head=.165, arm=(.165, .148), hand=.080, foot=.112, sh=(.0, .070))
BUILD = dict(                                                                                 # 자리(0 엉덩이 아래 .. 1 엉덩이, 2 허리, 3 가슴, 4 목밑, 5 목위), 뒤, 앞
    man=[(0, .078, .064), (1, .083, .066), (2, .064, .064), (3, .070, .078), (3.55, .062, .066), (4, .038, .038), (5, .033, .033)],
    big=[(0, .098, .088), (1, .104, .100), (2, .088, .114), (3, .092, .100), (3.55, .080, .078), (4, .050, .048), (5, .044, .044)],
    girl=[(0, .070, .058), (1, .070, .056), (2, .043, .045), (3, .050, .062), (3.55, .044, .046), (4, .025, .025), (5, .023, .023)])
LEG = dict(man=[(0, .070), (.45, .060), (1, .046, .044), (1.45, .040, .036), (2, .034, .032)], big=[(0, .082), (.45, .072), (1, .056), (1.45, .050), (2, .044)], bare=[(0, .050), (.5, .043), (1, .028), (1.4, .030, .024), (2, .0165)])
ARM = dict(man=[(0, .040), (.5, .037), (1, .030), (1.5, .028), (2, .021)], big=[(0, .050), (.5, .047), (1, .038), (1.5, .034), (2, .026)], girl=[(0, .029), (.5, .027), (1, .022), (1.5, .021), (2, .0155)])
class Man:
    """at = 엉덩이의 자리(창의 자), h = 키, face = +1 오른쪽 / -1 왼쪽. 각은 도, + 는 앞으로"""
    def __init__(s, at, h, face=1, lean=0., bend=0., head=0., neck=None, build='man', hh=1., prop=None):
        s.at, s.h, s.f, s.b = A(*at), h, face, build; s.p = p = {**PROP, **(prop or {})}; up = lambda a, l: A(sin(rad(a)), cos(rad(a))) * l; a = [lean - bend * .5, lean, lean + bend * .5]; s.H = A(0, 0); s.W = s.H + up(a[0], p['spine'][0]); s.C = s.W + up(a[1], p['spine'][1]); s.N = s.C + up(a[2], p['spine'][2]); nk = a[2] * .55 + head * .45 + 8 if neck is None else neck; s.J = s.N + up(nk, p['neck']); s.ha, s.hh, s.a = -rad(head), p['head'] * hh, a; s.S = s.C + (s.N - s.C) * .52 + rot([(p['sh'][0], 0)], -rad(a[2]))[0]
    def w(s, P): return s.at + np.asarray(P, float) * (s.f * s.h, s.h)                          # 몸의 자 -> 창의 자
    def l(s, P): return (np.asarray(P, float) - s.at) / (s.f * s.h, s.h)
    def torso(s, lo=.035, K=None): return [s.w(q) for q in limb([s.H - A(sin(rad(s.a[0])), cos(rad(s.a[0]))) * lo, s.H, s.W, s.C, s.N, s.J], K or BUILD[s.b], .45, (True, False))]
    def on_head(s, P): return s.w(put(P, s.J, s.ha, s.hh))
    def headp(s, face='man', hair='short', tail=None): return [s.on_head(curve(FACE[face]))] + [s.on_head(curve(q)) for q in HAIR.get(hair, [])] + ([s.on_head(q) for q in tail_(*tail)] if tail else [])
    def on_chest(s, P): return s.w(put(P, s.C, -rad(s.a[2])))
    def on_hip(s, P): return s.w(put(P, s.H, -rad(s.a[0])))
    def shoulder(s, dx=0.): return s.w(s.S + A(dx, 0))
    def arm(s, to=None, ang=None, side=-1, hand='open', wrist=0., thumb=1, dx=0., K=None, hs=1., off=(0, 0), palm=None):
        """to = 손목이 갈 곳(창의 자) 또는 ang = (어깨, 팔꿈치) 각: 0 은 아래, + 는 앞으로. -> 꼴, 손목, 팔의 끝각"""
        if palm is not None:                                                                  # 손바닥이 갈 곳
            to = A(*palm)
            for _ in range(3): s.arm(to=to, side=side, hand=hand, wrist=wrist, thumb=thumb, dx=dx, K=K, hs=hs, off=off); to = A(*palm) - (s.palm - s.wr)
        o = s.S + A(dx, 0) + off; u, v = s.p['arm']
        if to is not None: e_, w_ = ik(o, s.l(to), u, v, side)
        else: a, b = rad(ang[0]), rad(ang[0] + ang[1]); e_ = o + A(sin(a), -cos(a)) * u; w_ = e_ + A(sin(b), -cos(b)) * v
        d = w_ - e_; an = math.atan2(d[1], d[0]) + rad(wrist); q = limb([o, e_, w_], K or ARM[s.b], .30); s.e, s.wr, s.wa = s.w(e_), s.w(w_), an; q += [put(curve(np.array([(*p[:2],) for p in HAND[hand]]) * (1, thumb)) if thumb < 0 else curve(HAND[hand]), w_, an, s.p['hand'] * hs)] if hand else []; s.palm = s.w(w_ + A(cos(an), sin(an)) * s.p['hand'] * .55); return [s.w(p) for p in q]
    def leg(s, to, a=0., dx=0., side=1, shoe='shoe', K=None, fs=1.):
        """to = 발목이 갈 곳(창의 자), a = 발의 각(+ 발끝 올림)"""
        o = s.H + A(dx, -.012); k_, f_ = ik(o, s.l(to), *s.p['leg'], side); s.kn = s.w(k_); s.an = s.w(f_); q = limb([o, k_, f_], K or LEG[s.b], .30, (True, False)) + ([put(curve(SHOE[shoe]), f_, rad(a), s.p['foot'] * fs)] if shoe else []); return [s.w(p) for p in q]
    def hang(s, L, a=None): return s.w(A(*L))
# ---------------------------------------------------------------- 뒷모습(객석). (0,0) = 턱, 머리 높이 = 1
sym = lambda P: [(-x, *r) for x, *r in P] + [(x, *r) for x, *r in P[::-1] if abs(x) > 1e-6]   # 왼쪽 절반(목에서 정수리로) -> 온 꼴
BACK = dict(short=sym([(.20, -.30), (.205, .02), (.31, .13), (.37, .32), (.43, .37), (.465, .50), (.41, .60), (.405, .74), (.31, .94), (.0, 1.03)]), bob=sym([(.22, -.30), (.24, -.08), (.44, -.10), (.545, .12), (.53, .45), (.46, .78), (.27, 1.0), (.0, 1.07)]), bun=sym([(.17, -.30), (.17, .0), (.29, .10), (.39, .34), (.41, .62), (.30, .90), (.12, .99), (.0, 1.0)]))
BUST = sym([(.0, -4.4, 1), (1.02, -4.4, 1), (1.10, -2.2), (1.13, -1.25), (1.03, -.76), (.78, -.50), (.40, -.34), (.19, -.17), (.0, -.10)])
BOW = [[(0, -.13), (.16, -.02), (.50, .10, 1), (.55, -.10), (.50, -.32, 1), (.16, -.22)], [(0, -.13), (-.16, -.02), (-.50, .10, 1), (-.55, -.10), (-.50, -.32, 1), (-.16, -.22)]]
