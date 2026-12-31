"""12장의 종이: 섬유가 얽힌 높이 그림(되풀이 무늬)과 우리가 새로 그린 답안지 인쇄. 한 번 만들어 PNG 로 둔다"""
import os, math, numpy as np, cv2, numba as nb
D = os.path.dirname(os.path.abspath(__file__)); FONT = '/tmp/claude-0/s/062179889096/scratchpad/tools/cache/npm_@noonnu__nanum-barun-gothic/fonts__nanumbarungothic-400.ttf'
@nb.njit(cache=True, fastmath=True)
def _lay(H, I, X, Y, Z, R, id_):
    """섬유 한 올을 놓는다: 높은 쪽이 위. 되풀이 무늬(모듈로)"""
    n = H.shape[0]
    for k in range(len(X)):
        r = R[k]; q = int(r + 1.5); x0 = int(math.floor(X[k])); y0 = int(math.floor(Y[k])); z = Z[k]
        for v in range(y0 - q, y0 + q + 1):
            dy = v - Y[k]
            for u in range(x0 - q, x0 + q + 1):
                dx = u - X[k]; d = (dx * dx + dy * dy) / (r * r)
                if d >= 1: continue
                h = z + math.sqrt(1 - d) * r * .55; a = v % n; b = u % n
                if h > H[a, b]: H[a, b] = h; I[a, b] = id_
def fibres(n=2048, count=5200, wide=(3.2, 7.5), length=(220, 760), seed=3, layers=24.):
    """(높이 0..1, 올마다 다른 값 0..1). n px 짜리 되풀이 그림"""
    rg = np.random.default_rng(seed); H = np.zeros((n, n), np.float32); I = np.zeros((n, n), np.float32)
    for i in range(count):
        L = rg.uniform(*length); m = int(L / 1.3); a = rg.uniform(0, 2 * np.pi); w = np.cumsum(rg.normal(0, .02, m)) ; w = np.convolve(np.r_[w[:1].repeat(20), w, w[-1:].repeat(20)], np.ones(41) / 41, 'same')[20:-20]; an = a + w + rg.normal(0, .9) * np.sin(np.linspace(0, rg.uniform(1, 5), m) + rg.uniform(0, 6)) * .5
        x = rg.uniform(0, n) + np.cumsum(np.cos(an)) * 1.3; y = rg.uniform(0, n) + np.cumsum(np.sin(an)) * 1.3; r = rg.uniform(*wide) * (1 + .18 * np.sin(np.linspace(0, rg.uniform(3, 14), m) + rg.uniform(0, 6))) * np.clip(np.minimum(np.arange(m), np.arange(m)[::-1]) / 14, .25, 1)
        z = rg.uniform(0, layers) * (i / count) ** .5 + 3.5 * np.sin(np.linspace(0, L / rg.uniform(60, 140), m) + rg.uniform(0, 6)); _lay(H, I, x, y, z, r, rg.random())
    return H, I
def paper(n=2048):
    f = os.path.join(D, 'fibre.png'); g = os.path.join(D, 'fibreid.png')
    if not os.path.exists(f):
        H, I = fibres(n); h2, _ = fibres(n, 9000, (1.1, 2.4), (60, 260), 9, 10.); H = H / H.max(); h2 = h2 / h2.max(); rg = np.random.default_rng(1); q = rg.standard_normal((n, n)).astype(np.float32); F = np.fft.rfft2(q); k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]) * n; w = lambda a, b: np.fft.irfft2(F * np.exp(-(k / b) ** 2) * (1 - np.exp(-(k / a) ** 2)), (n, n)); s = lambda v: v / v.std()
        o = .62 * H + .20 * h2 + .055 * s(w(3, 14)) + .018 * s(w(40, 160)) + .010 * s(w(200, 700)); o = (o - o.min()) / (o.max() - o.min()); cv2.imwrite(f, (o * 65535).astype(np.uint16)); cv2.imwrite(g, (I * 255).astype(np.uint8))
    return f, g
def field(o, x, y, tile):
    """되풀이 높이 그림에서 월드 (x,y) 의 값"""
    from scipy import ndimage as ndi
    n = o.shape[0]; return ndi.map_coordinates(o, [(-y / tile % 1) * n - .5, (x / tile % 1) * n - .5], order=1, mode='grid-wrap')
# ---------------------------------------------------------------- 인쇄
class Sheet:
    """답안지의 한 부분을 그린다. 월드 (x0,y0)-(x1,y1) m, res px/m. 잉크 두 판: 옅은 붉은 판(red), 먹판(black)"""
    def __init__(s, x0, y0, x1, y1, res): s.b = (x0, y0, x1, y1); s.res = res; s.w = int((x1 - x0) * res); s.h = int((y1 - y0) * res); s.red = np.zeros((s.h, s.w), np.float32); s.black = np.zeros((s.h, s.w), np.float32)
    def p(s, x, y): return (np.asarray(x) - s.b[0]) * s.res, (s.b[3] - np.asarray(y)) * s.res
    def oval(s, L, cx, cy, a, b, w, v=1.):
        x, y = s.p(cx, cy); r = s.res; x0, x1 = int(x - (a + w) * r - 2), int(x + (a + w) * r + 3); y0, y1 = int(y - (b + w) * r - 2), int(y + (b + w) * r + 3); X0, X1, Y0, Y1 = max(x0, 0), min(x1, s.w), max(y0, 0), min(y1, s.h)
        if X1 <= X0 or Y1 <= Y0: return
        gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); u = (gx + .5 - x) / r; q = (gy + .5 - y) / r; f = np.sqrt((u / a) ** 2 + (q / b) ** 2) + 1e-6; g = np.sqrt((u / a ** 2) ** 2 + (q / b ** 2) ** 2) / f + 1e-6; d = np.abs((f - 1) / g) - w / 2; A = L[Y0:Y1, X0:X1]; np.maximum(A, np.clip(.5 - d * r, 0, 1) * v, out=A)
    def rect(s, L, x0, y0, x1, y1, v=1.):
        X0, Y1 = s.p(x0, y0); X1, Y0 = s.p(x1, y1); gx = np.clip(np.minimum(np.arange(s.w) + 1 - X0, X1 - np.arange(s.w)), 0, 1); gy = np.clip(np.minimum(np.arange(s.h) + 1 - Y0, Y1 - np.arange(s.h)), 0, 1); i = np.nonzero(gx)[0]; j = np.nonzero(gy)[0]
        if len(i) and len(j): A = L[j[0]:j[-1] + 1, i[0]:i[-1] + 1]; np.maximum(A, gy[j[0]:j[-1] + 1, None] * gx[None, i[0]:i[-1] + 1] * v, out=A)
    def text(s, L, t, cx, cy, high, v=1., wide=1., font=FONT, anchor='mm'):
        """cy: 글자 가운데. high: 숫자 높이(m)"""
        from PIL import Image, ImageDraw, ImageFont
        px = high * s.res / .72; f = ImageFont.truetype(font, max(8, int(px))); b = f.getbbox(t, anchor='ls'); w, h = b[2] - b[0] + 8, b[3] - b[1] + 8; im = Image.new('L', (w, h)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), t, 255, f, anchor='ls'); a = np.asarray(im, np.float32) / 255
        if wide != 1: a = cv2.resize(a, (max(1, int(w * wide)), h), interpolation=cv2.INTER_AREA)
        h, w = a.shape; x, y = s.p(cx, cy); x0 = int(x - (w / 2 if anchor[0] == 'm' else 0)); y0 = int(y - h / 2); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, s.w), min(y0 + h, s.h)
        if X1 > X0 and Y1 > Y0: A = L[Y0:Y1, X0:X1]; np.maximum(A, a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * v, out=A)
    def tint(s, L, x0, y0, x1, y1, v=.16, pitch=.62, ang=45.):
        """망점: 월드 간격 pitch 의 점들, 넓이가 v"""
        X0, Y1 = s.p(x0, y0); X1, Y0 = s.p(x1, y1); X0, X1, Y0, Y1 = max(int(X0), 0), min(int(X1), s.w), max(int(Y0), 0), min(int(Y1), s.h)
        if X1 <= X0 or Y1 <= Y0: return
        gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); u, q = gx / s.res + s.b[0], s.b[3] - gy / s.res; c, k = math.cos(math.radians(ang)), math.sin(math.radians(ang)); a = (u * c + q * k) / pitch; b = (-u * k + q * c) / pitch; d = np.hypot(a - np.round(a), b - np.round(b)) * pitch - pitch * math.sqrt(v / math.pi); A = L[Y0:Y1, X0:X1]; np.maximum(A, np.clip(.5 - d * s.res, 0, 1), out=A)
# ---------------------------------------------------------------- 사인펜 자국
def ink(A, B, hole, res=80., seed=21):
    """동그라미를 사인펜으로 겹쳐 칠한 자국. (h,w) 0..1: 짙기, 월드 ±1.18A, ±1.12B. 테두리를 한 바퀴 돌고, 안을 비스듬히 왕복해 채운다"""
    f = os.path.join(D, 'ink.png'); ex, ey = 1.18 * A, 1.12 * B
    if os.path.exists(f) and not os.environ.get('REPRINT'): return f, ex, ey
    w, h = int(2 * ex * res), int(2 * ey * res); rg = np.random.default_rng(seed); den = np.zeros((h, w), np.float32); gy, gx = np.mgrid[0:h, 0:w].astype(np.float32); X = (gx + .5) / res - ex; Yy = ey - (gy + .5) / res; T_ = lambda x, y: ((x + ex) * res, (ey - y) * res)
    H = cv2.imread(paper()[0], -1).astype(np.float32) / 65535; I = cv2.imread(paper()[1], -1).astype(np.float32) / 255; fh = field(H, X, Yy, 21.); fi = field(I, X, Yy, 21.)
    def stroke(x, y, wide, dark):
        im = np.zeros((h, w), np.uint8); p = np.stack(T_(x, y), 1); cv2.polylines(im, [np.round(p * 16).astype(np.int32)], False, 255, max(1, int(wide * res)), cv2.LINE_AA, 4); return im.astype(np.float32) / 255 * dark
    nib = .20 * A
    for g, wd in ((.893, 1.), (.900, .95), (.83, 1.1), (.74, 1.2)):                                         # 테두리를 따라 도는 획: 인쇄된 줄을 군데군데 넘고, 군데군데 못 미친다
        t = np.linspace(rg.uniform(0, 6), rg.uniform(0, 6) + 6.283 + rg.uniform(.1, .7), 260); r = g + .017 * np.sin(2 * t + rg.uniform(0, 6)) + .011 * np.sin(5 * t + rg.uniform(0, 6)) + .005 * np.sin(11 * t + rg.uniform(0, 6)); den += stroke(A * r * np.cos(t), B * r * np.sin(t), nib * wd, .62)
    a = math.radians(62.); d = np.array([math.cos(a), math.sin(a)]); q = np.array([-d[1], d[0]]); s = -1.3 * B
    while s < 1.3 * B:                                                                            # 비스듬히 왕복하는 획
        o = q * s; uu = np.linspace(-2.2 * B, 2.2 * B, 700); P = o + uu[:, None] * d; ins = (P[:, 0] / A) ** 2 + (P[:, 1] / B) ** 2 < (rg.uniform(.86, .925)) ** 2
        if ins.sum() > 4: P = P[ins]; P = P + q * (.05 * np.sin(np.linspace(0, rg.uniform(2, 6), len(P)) + rg.uniform(0, 6)))[:, None]; den += stroke(P[:, 0], P[:, 1], nib * rg.uniform(.85, 1.05), rg.uniform(.45, .8))
        s += nib * rg.uniform(.50, .82)
    rr = np.sqrt((X / A) ** 2 + (Yy / B) ** 2); den = cv2.GaussianBlur(den, (0, 0), .012 * res); den = den * (.80 + .55 * fh)                             # 올의 골에는 덜 묻는다
    wet = np.clip(den * 1.6, 0, 1); far = cv2.distanceTransform((wet < .5).astype(np.uint8), cv2.DIST_L2, 5) / res; c, k = math.cos(.7), math.sin(.7); f2 = field(I, (X * c + Yy * k) * 2.3 + 5., (Yy * c - X * k) * 2.3 + 9., 21.); h2 = field(H, (X * c + Yy * k) * 2.3 + 5., (Yy * c - X * k) * 2.3 + 9., 21.)
    run = np.maximum(.012 + .24 * np.clip((fi - .48) / .52, 0, 1) ** 2.2, .010 + .15 * np.clip((f2 - .42) / .58, 0, 1) ** 1.7); wick = np.clip((run - far) / .028 + .5, 0, 1) * (.45 + .55 * np.clip(np.maximum(fh, h2) * 1.6 - .3, 0, 1)); wick = cv2.GaussianBlur(wick, (0, 0), .008 * res); halo = np.exp(-far / .10) * .50 * (.55 + .9 * h2) + np.exp(-far / .34) * .13                       # 가는 올을 타고 번진 먹과 옅은 물기
    out = np.maximum(np.maximum(np.clip(den, 0, 1.6) / 1.6, wick * .74 * np.exp(-far / .30)), halo * .62); out[rr < hole + .02] = np.maximum(out[rr < hole + .02], .9); cv2.imwrite(f, (np.clip(out, 0, 1) * 255).astype(np.uint8)); return f, ex, ey
OPEN = (-117., -5.7)                                                             # 마지막 획이 지나는 각(도)
def ring(A, B, hole, res=176., seed=9):
    """사인펜으로 여러 번 돌려 그린 가는 테두리. (파일, ex, ey): 월드 ±1.18A, ±1.12B 의 두 판. R = 종이가 비치는 정도의 제곱근(0 = 새까맣다), G = 종이에 번진 물기.
    획 하나는 펠트의 올 여남은 가닥이다: 가닥마다 짙기가 다르고, 빠르게 돈 획은 가닥이 끊겨 종이가 줄줄이 비친다. 두세 획은 동그라미를 벗어났다가 돌아온다.
    B = 마지막 획(OPEN 도 사이)을 아직 긋지 않았을 때의 R: 12장으로 들어오는 영화에서 펜이 지나간 데까지만 고리가 완성된다"""
    f = os.path.join(D, 'ring4.png'); ex, ey = 1.18 * A, 1.12 * B
    if os.path.exists(f) and not os.environ.get('RERING'): return f, ex, ey
    w, h = int(2 * ex * res), int(2 * ey * res); g = np.random.default_rng(seed); gy, gx = np.mgrid[0:h, 0:w].astype(np.float32); X = (gx + .5) / res - ex; Yy = ey - (gy + .5) / res; fh = field(cv2.imread(paper()[0], -1).astype(np.float32) / 65535, X, Yy, 21.); clear = np.ones((h, w), np.float32); yet = np.ones((h, w), np.float32); TH = np.degrees(np.arctan2(Yy / B, X / A)); jit = np.random.default_rng(77); soft = lambda n, k: np.interp(np.linspace(0, k, n), np.arange(k + 1), g.random(k + 1))
    def felt(a0, a1, rad, wd, dark, dry, taper=(.02, .02), wob=.0035):
        """a0→a1 도(동그라미의 각), rad(u) 반지름(1 = 인쇄된 줄), wd 굵기(m), dry 0..1 마른 정도"""
        n = max(80, int(abs(a1 - a0) * 3.4)); u = np.linspace(0, 1, n); th = np.radians(a0 + (a1 - a0) * u); r = np.array([rad(q) for q in u]) + wob * (np.sin(2 * th + g.uniform(0, 6)) + .6 * np.sin(5 * th + g.uniform(0, 6)) + .3 * np.sin(13 * th + g.uniform(0, 6))); C = np.stack([A * r * np.cos(th), B * r * np.sin(th)], 1); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.stack([-t[:, 1], t[:, 0]], 1); L = np.zeros((h, w), np.uint8); nb = max(5, int(wd * res / 1.35)); fat = np.sqrt(np.clip(u / taper[0], 0, 1)) * np.sqrt(np.clip((1 - u) / taper[1], 0, 1)) * (1 + .10 * np.sin(9 * th + g.uniform(0, 6)))
        for j in g.permutation(nb):
            v = (j / (nb - 1) - .5) * wd; P = C + N * (v * fat)[:, None]; k = 1 - dry * np.clip(1.5 * soft(n, max(3, n // 60)) * (.35 + .9 * g.random()) + .5 * soft(n, max(6, n // 16)) - .35 + .35 * (abs(2 * j / (nb - 1) - 1) > .8), 0, 1); q = np.round(np.stack([(P[:, 0] + ex) * res, (ey - P[:, 1]) * res], 1) * 16).astype(np.int32); s0 = int(n * g.uniform(0, .02)); s1 = n - int(n * g.uniform(0, .03) * (1 + 2 * dry))
            for i in range(s0, s1 - 1, 5):
                a = float(k[min(i + 2, n - 1)])
                if a > .06: cv2.polylines(L, [q[i:min(i + 6, s1)]], False, int(255 * a), 2, cv2.LINE_AA, 4)
        a = cv2.GaussianBlur(L, (0, 0), .45).astype(np.float32) / 255; a = np.clip(a * (1 + dry * .9 * (fh * 1.9 - 1.0)), 0, 1); clear[:] *= 1 - dark * a; o = np.clip((TH - (OPEN[0] + jit.uniform(-7, 9))) / 5., 0, 1) * np.clip((OPEN[1] + 4. - TH) / 3., 0, 1); yet[:] *= 1 - dark * a * (1 - o)
    off = lambda th: .006 * np.cos(np.radians(th - 60.))                                      # 손이 오른쪽 위로 조금 비켜 돌았다: 왼쪽 아래에는 인쇄된 붉은 줄이 가늘게 남는다
    for q0, a0, span, wd, dark, dry in ((.984, 100, 388, .165, .985, .12), (.996, -70, 372, .150, .975, .30), (.990, 205, 380, .170, .985, .18), (1.003, 20, 350, .125, .95, .46), (.980, -160, 372, .180, .99, .10)): felt(a0, a0 + span, lambda u, q0=q0, a0=a0, span=span: q0 + off(a0 + span * u) + .006 * (u - .5), wd, dark, dry)
    bow = lambda lo, hi, p=.5: (lambda u: lo + (hi - lo) * np.sin(np.pi * u ** p) ** 1.25)
    felt(70, 162, bow(1.000, 1.050), .150, .985, .30, (.04, .12), .002); felt(-158, -92, bow(.992, 1.028, .7), .075, .98, .36, (.05, .16), .002); felt(-70, -20, bow(1.002, 1.038, .8), .085, .985, .30, (.04, .16), .002); felt(14, 72, bow(1.000, 1.034, .6), .080, .98, .34, (.05, .18), .002); felt(-62, -34, bow(1.006, 1.056, .9), .050, .97, .42, (.06, .30), .002)        # 비어 나온 획들
    rr = np.sqrt((X / A) ** 2 + (Yy / B) ** 2); th = np.arctan2(Yy / B, X / A); fill = np.clip((.984 + .004 * np.sin(3 * th + 1.) - rr) / .006, 0, 1); clear *= 1 - .985 * fill; yet *= 1 - .985 * fill                      # 안쪽은 다 칠했다
    wet = 1 - clear; far = cv2.distanceTransform((wet < .55).astype(np.uint8), cv2.DIST_L2, 5) / res; n1 = cv2.GaussianBlur(fh, (0, 0), 2.); halo = np.exp(-far / .030) * .55 * np.clip(.2 + 1.5 * n1, 0, 1.2) + np.exp(-far / .13) * .20 * np.clip(.4 + 1.2 * n1, 0, 1.2); clear = np.minimum(clear, 1 - .55 * np.exp(-far / .012) * np.clip(n1 * 1.8 - .3, 0, 1))          # 젖은 가장자리가 올 틈으로 한 발짝 번진다
    k = np.interp(th, np.linspace(-np.pi, np.pi, 720), _loop(g, 720, (9, 23, 61, 140), (1., .8, .6, .5))); torn = np.clip((hole + .0045 * np.clip(k, 0, 2.2) + .0008 - rr) / .0016 + .5, 0, 1); clear = clear * (1 - torn) + torn; yet = np.maximum(yet * (1 - torn) + torn, clear); halo = halo * (1 - torn)                                     # 뜯긴 자리: 먹이 밴 겉장이 조금 벗겨져 속의 흰 올이 드러난다
    out = np.stack([np.sqrt(np.clip(yet, 0, 1)), np.clip(halo, 0, 1), np.sqrt(np.clip(clear, 0, 1))], -1); e = np.minimum(np.minimum(gx, w - 1 - gx), np.minimum(gy, h - 1 - gy)) < 3; out[e] = [1, 0, 1]; cv2.imwrite(f, (out * 255).round().astype(np.uint8)); return f, ex, ey
def _loop(g, n, freq, amp):
    """한 바퀴를 도는 울퉁불퉁한 값(처음과 끝이 이어진다): 평균 0, 대략 ±1"""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); o = np.zeros(n)
    for f, a in zip(freq, amp):
        for m in range(max(1, f - f // 3), f + f // 3 + 1): o += a * g.normal() * np.cos(m * t + g.uniform(0, 6.283)) / math.sqrt(2 * (f // 3) + 1)
    return o / np.std(o)
# ---------------------------------------------------------------- 우주
def cosmos(w=3072):
    """하늘 한 바퀴의 은하수(정거원통, 선형 빛의 제곱근을 8비트로). 띠의 북극 = POLE"""
    f = os.path.join(D, 'cosmos.png')
    if os.path.exists(f) and not os.environ.get('RESKY'): return f
    import people; N = people.noise; h = w // 2; lon = (np.arange(w) + .5) / w * 2 * np.pi - np.pi; lat = np.pi / 2 - (np.arange(h) + .5) / h * np.pi; lo, la = np.meshgrid(lon, lat); P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1).astype(np.float32); p = POLE / np.linalg.norm(POLE); b = np.degrees(np.arcsin(np.clip(P @ p, -1, 1))); c = CORE - (CORE @ p) * p; c /= np.linalg.norm(c); ln = np.degrees(np.arctan2(P @ np.cross(p, c), P @ c))
    def fbm(f0, o, n=6, g=.55): return sum(g ** i * N(P, f0 * 2.03 ** i, (o + i, o * 2 + i, i)) for i in range(n))
    a, d, e, k = fbm(2.2, 1, 7, .58), fbm(5.0, 5, 7, .62), fbm(11., 9, 6, .6), fbm(24., 3, 5, .6); b2 = b + .75 * a + .25 * d; core = np.exp(-(ln / 16.) ** 2); lum = (.62 + .75 * core) * np.exp(-(b2 / (3.3 + 1.5 * core)) ** 2) + .26 * np.exp(-(b2 / 8.) ** 2) + .045 * np.exp(-(b / 19.) ** 2)
    lane = 1.5 * np.exp(-((b2 - .55 + .5 * a) / (.75 + .35 * core)) ** 2) * np.clip(.62 + .5 * d + .25 * e, 0, 1.3) + 1.25 * np.clip(.62 * d + .40 * e + .18 * k - .55, 0, 1) * np.exp(-(b / 5.5) ** 2); ext = np.exp(-1.9 * np.clip(lane, 0, 1.8)); dens = lum * ext * np.clip(.86 + .16 * d + .14 * e + .10 * k, .2, 1.9); red = np.clip(1 - ext, 0, 1)[..., None]
    c0 = np.exp(-(b2 / 5.) ** 2)[..., None]; base = np.array([1., .86, .72]) * c0 + np.array([.34, .50, 1.]) * (1 - c0); col = 1.15 * dens[..., None] * (base * (1 - .5 * red) + np.array([.78, .34, .20]) * .5 * red); ha = np.clip(fbm(13., 14, 5) - 1.9, 0, .7) * np.exp(-(b / 3.2) ** 2); col += ha[..., None] * np.array([1.0, .20, .36]) * .5
    cv2.imwrite(f, (np.sqrt(np.clip(col / 2., 0, 1)) * 255).astype(np.uint8)[..., ::-1]); return f
POLE = np.array([.62, .30, .42]); CORE = np.array([.05, .86, -.52])                       # p12.py 가 화면에 맞춰 다시 정한다
