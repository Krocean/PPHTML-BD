"""뒤 그림: 붉은 관중과 조명탑의 빛망울. 화면 자리(1280x720 px)에 맞춰 그린다. 오른쪽 위 조용한 자리는 어둡게 비운다"""
import numpy as np, math, cv2
import numba as nb
BG = (-640, -480, 2560, 1280)                                                          # 그림이 덮는 화면 자리 x0, y0, w, h
@nb.njit(cache=True, fastmath=True)
def _discs(im, x, y, r, c, a, ring, sq):
    h, w = im.shape[:2]
    for i in range(len(x)):
        R = r[i]; k = int(R + 2)
        for v in range(max(0, int(y[i]) - k), min(h, int(y[i]) + k + 2)):
            for u in range(max(0, int(x[i]) - k), min(w, int(x[i]) + k + 2)):
                dx = u + .5 - x[i]; dy = (v + .5 - y[i]) / sq[i]; d = math.sqrt(dx * dx + dy * dy); m = R - d + .5
                if m <= 0: continue
                m = min(m, 1.); q = d / R; g = 1. + ring * max(0., (q - .70) / .30) ** 2 - .10 * (1 - q)
                if a[i] < 0:
                    for j in range(3): im[v, u, j] += m * g * c[i, j]
                else:
                    for j in range(3): im[v, u, j] = im[v, u, j] * (1 - a[i] * m) + m * a[i] * g * c[i, j]
def hush(x, y):
    """조용한 자리에서 0, 바깥에서 1"""
    s = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); return 1 - s((x - 640) / 110) * s((520 - y) / 95)
# ---------------------------------------------------------------- 사람: 머리, 어깨, 팔 (얼굴은 없다). 자리의 단위는 머리 반지름, y 는 아래로
@nb.njit(cache=True, fastmath=True)
def _cap(px, py, ax, ay, bx, by, r0, r1):
    dx, dy = bx - ax, by - ay; t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-9); t = min(max(t, 0.), 1.); return math.hypot(px - ax - t * dx, py - ay - t * dy) - (r0 + (r1 - r0) * t)
@nb.njit(cache=True, fastmath=True)
def _folk(im, X, Y, S, A, H, C, K, hair, long_, hat, W):
    """im (h,w,3). 뒷줄부터 차례로 덮어 그린다. A (n,2,4): 팔마다 팔꿈치 x,y 손 x,y. H (n,): 0 없음 1 머플러 2 작은 태극기. C 옷, K 살빛"""
    h, w = im.shape[:2]
    for i in range(len(X)):
        s = S[i]; sh = W[i]
        for v in range(max(0, int(Y[i] - 9.5 * s)), min(h, int(Y[i] + 8.5 * s))):
            for u in range(max(0, int(X[i] - 6.6 * s)), min(w, int(X[i] + 6.6 * s))):
                px = (u + .5 - X[i]) / s; py = (v + .5 - Y[i]) / s; r = im[v, u, 0]; g = im[v, u, 1]; b = im[v, u, 2]
                d = _cap(px, py, -(sh - .95), 2.62, sh - .95, 2.62, .98, .98); e = max(abs(px) - (sh - .12), max(2.6 - py, py - 30.)); d = min(d, e); m = min(max(.5 - d * s, 0.), 1.)          # 어깨와 몸
                if m > 0: l = min(max(1.08 - (py - 1.7) * .20, .16), 1.) * (1 - .22 * (px / sh) ** 2); r += (C[i, 0] * l - r) * m; g += (C[i, 1] * l - g) * m; b += (C[i, 2] * l - b) * m
                if long_[i] > 0:
                    d = max(abs(px) / 1.12, abs(py - .5) / 1.75); d = (math.hypot(px / 1.12, (py - .45) / 1.8) - 1) * 1.1; m = min(max(.5 - d * s, 0.), 1.); r += (hair[i, 0] - r) * m; g += (hair[i, 1] - g) * m; b += (hair[i, 2] - b) * m
                d = _cap(px, py, 0., .7, 0., 1.75, .40, .46); m = min(max(.5 - d * s, 0.), 1.); r += (K[i, 0] * .5 - r) * m; g += (K[i, 1] * .5 - g) * m; b += (K[i, 2] * .5 - b) * m
                d = (math.hypot(px / .84, py / 1.06) - 1) * .92; m = min(max(.5 - d * s, 0.), 1.)                                                                         # 머리: 위쪽은 머리칼이나 모자
                if m > 0:
                    top = py < -.22 + .30 * px * px or (abs(px) > .62 and py < .25); l = .82 - .30 * py
                    if hat[i] > 0 and py < -.18: c0, c1, c2 = C[i, 0] * 1.15 * l, C[i, 1] * 1.15 * l, C[i, 2] * 1.15 * l
                    elif top: q = .8 + .9 * max(0., -py - .55); c0, c1, c2 = hair[i, 0] * q, hair[i, 1] * q, hair[i, 2] * q
                    else: c0, c1, c2 = K[i, 0] * l, K[i, 1] * l, K[i, 2] * l
                    r += (c0 - r) * m; g += (c1 - g) * m; b += (c2 - b) * m
                for a in range(2):                                                                                                                                      # 팔: 소매와 살
                    sg = -1. if a == 0 else 1.; ex, ey, hx, hy = A[i, a, 0], A[i, a, 1], A[i, a, 2], A[i, a, 3]
                    if ex > 90: continue
                    ax = sg * (sh - .85); ay = 2.45; mx, my = ax + (ex - ax) * .72, ay + (ey - ay) * .72
                    d = min(_cap(px, py, ex, ey, hx, hy, .46, .36), _cap(px, py, mx, my, ex, ey, .46, .46)); d = min(d, math.hypot(px - hx, (py - hy) * .9) - .50); m = min(max(.5 - d * s, 0.), 1.); l = .92 + .10 * max(0., -py) * .3
                    if m > 0: r += (K[i, 0] * l - r) * m; g += (K[i, 1] * l - g) * m; b += (K[i, 2] * l - b) * m
                    d = _cap(px, py, ax, ay, mx, my, .86, .66); m = min(max(.5 - d * s, 0.), 1.)
                    if m > 0: r += (C[i, 0] * 1.02 - r) * m; g += (C[i, 1] * 1.02 - g) * m; b += (C[i, 2] * 1.02 - b) * m
                if H[i] == 1:                                                                                                                                           # 두 손으로 펼친 붉은 머플러(글자 없음): 양끝에 흰 줄, 늘어진 술
                    x0, x1 = A[i, 0, 2], A[i, 1, 2]; q = (px - x0) / (x1 - x0); yc = A[i, 0, 3] * (1 - q) + A[i, 1, 3] * q + 1.0 * q * (1 - q) * 1.6; d = max(abs(py - yc - .1) - .74, max(-q, q - 1) * (x1 - x0)); 
                    for sx in (x0, x1): yh = A[i, 0, 3] if sx == x0 else A[i, 1, 3]; d = min(d, max(abs(px - sx) - .52, max(yh - .5 - py, py - yh - 2.7)))
                    m = min(max(.5 - d * s, 0.), 1.)
                    if m > 0:
                        wh = (abs(q - .12) < .022 or abs(q - .88) < .022) if 0 < q < 1 else (py - (A[i, 0, 3] if q < .5 else A[i, 1, 3])) > 2.35; f = (1.5 if C[i, 0] < .3 else 1.) * (.92 + .16 * math.sin(px * 2.1 + i))
                        c0, c1, c2 = (.70 * f, .64 * f, .60 * f) if wh else (.74 * f, .030 * f, .026 * f); r += (c0 * K[i, 3] - r) * m; g += (c1 * K[i, 3] - g) * m; b += (c2 * K[i, 3] - b) * m
                elif H[i] == 2:                                                                                                                                         # 손에 든 작은 태극기
                    hx, hy = A[i, 1, 2], A[i, 1, 3]; d = _cap(px, py, hx, hy + .6, hx + .25, hy - 4.1, .10, .10); m = min(max(.5 - d * s, 0.), 1.); r += (.45 * K[i, 3] - r) * m; g += (.40 * K[i, 3] - g) * m; b += (.33 * K[i, 3] - b) * m
                    fx, fy = hx + .25 + 2.25, hy - 2.95; qx = (px - fx) * .985 + (py - fy) * .17; qy = (py - fy) * .985 - (px - fx) * .17 + .20 * math.sin(qx * 1.7); d = max(abs(qx) - 2.25, abs(qy) - 1.5); m = min(max(.5 - d * s, 0.), 1.)
                    if m > 0:
                        l = (.90 + .14 * math.sin(qx * 1.7 + 1.)) * K[i, 3]; c0, c1, c2 = .84 * l, .82 * l, .79 * l; rr = math.hypot(qx, qy)
                        if rr < .78:
                            tx, ty = qx * .832 + qy * .555, -qx * .555 + qy * .832                                                                                    # 태극: 기울어진 가름선
                            red = ty < 0
                            if math.hypot(tx + .39, ty) < .39: red = True
                            if math.hypot(tx - .39, ty) < .39: red = False
                            if red: c0, c1, c2 = .74 * l, .030 * l, .035 * l
                            else: c0, c1, c2 = .012 * l, .055 * l, .28 * l
                        else:
                            for ux in (-1., 1.):                                                                                                                   # 네 귀의 괘
                                for uy in (-1., 1.):
                                    n_ = math.hypot(1.42, .92); t_ = (qx * ux * 1.42 + qy * uy * .92) / n_; o_ = (-qx * ux * .92 + qy * uy * 1.42) / n_
                                    if 1.22 < t_ < 1.86 and abs(o_) < .50 and ((t_ - 1.22) % .24) < .16: c0, c1, c2 = .05 * l, .05 * l, .05 * l
                        r += (c0 - r) * m; g += (c1 - g) * m; b += (c2 - b) * m
                im[v, u, 0] = r; im[v, u, 1] = g; im[v, u, 2] = b
def _fbm(h, w, cell, seed, oct_=5):
    g = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for k in range(oct_):
        c = cell / 2 ** k
        if c < 2: break
        q = g.random((int(h / c) + 4, int(w / c) + 4)).astype(np.float32); o += a * cv2.resize(q, None, fx=c, fy=c, interpolation=cv2.INTER_CUBIC)[int(c):int(c) + h, int(c):int(c) + w]; t += a; a *= .55
    return o / t
_ss = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
WORDS = (690, 450, 1250, 606)                                                          # 글자가 놓이는 자리: 고르고 조용한 붉은빛
SMOKE = ((150, 480, 372, 23, .02, 5, .40), (684, 486, 380, 21, -.06, 9, .36))           # 붉은 연막: 밑동 x, y, 솟은 높이, 굵기, 기울기, 씨앗, 짙기
def folk(im, hor, x0, y0, q):
    """관중석 두 층. 두 배 크기로 그려 줄인다"""
    h, w = im.shape[:2]; big = cv2.resize(im, (w * 2, h * 2), interpolation=cv2.INTER_LINEAR); g = np.random.default_rng(12); L = [[] for _ in range(12)]
    def tier(ya, yb, sa, sb, dim, half):
        y = ya; k = 0
        while y < yb:
            u = (y - ya) / max(yb - ya, 1); s = sa + (sb - sa) * u; dx = s * 4.45; n = int(w / dx) + 2; x = x0 + (np.arange(n) + .5 * (k % 2) + g.uniform(-.13, .13, n)) * dx; gone = np.abs(((x - 640) / (1 + (hor - y) / 900) + 640) % 372 - 186) < s * 1.5; keep = ~gone & (g.random(n) > .035); x = x[keep]; n = len(x)
            yy = y - (x - 640) ** 2 / 30000 + g.normal(0, s * .16, n); lum = np.exp(g.normal(0, .20, n)) * dim * np.exp(-(hor - y) / 330.) * (.05 + .95 * hush(x, yy)); c = np.empty((n, 3)); t = g.random(n); lo = 0.
            for hi, col in ((.46, (.66, .022, .020)), (.70, (.46, .013, .013)), (.86, (.88, .046, .034)), (.92, (.60, .55, .51)), (.965, (.055, .050, .062)), (1.01, (.30, .010, .012))): m = (t >= lo) & (t < hi); c[m] = col; lo = hi
            sk = np.array([.60, .35, .235]) * g.uniform(.62, 1.12, (n, 1)) * [1, 1, 1]; hr = np.array([.030, .021, .017]) * np.exp(g.normal(0, .5, (n, 1))); p = g.random(n); A = np.full((n, 2, 4), 99.); H = np.zeros(n, np.int64); sh = g.uniform(1.95, 2.42, n)
            for i in range(n):
                r = lambda a, b: g.uniform(a, b)
                if p[i] < .40:                                                                    # 두 팔 번쩍
                    for a, sg in ((0, -1), (1, 1)): A[i, a] = sg * (sh[i] + r(.15, .85)), r(.1, .9), sg * (sh[i] + r(-.35, 1.25)), r(-3.3, -2.0)
                elif p[i] < .54: a = int(g.random() < .5); sg = 2 * a - 1; A[i, a] = sg * (sh[i] + r(.0, .6)), r(-.1, .7), sg * (sh[i] + r(-.5, .7)), r(-3.6, -2.4)          # 한 팔
                elif p[i] < .66: H[i] = 1; b = r(-.25, .25); A[i, 0] = -(sh[i] + .75), .35, -(sh[i] + .55), -2.35 + b; A[i, 1] = sh[i] + .75, .35, sh[i] + .55, -2.35 - b        # 머플러
                elif p[i] < .685: H[i] = 2; A[i, 1] = sh[i] + .4, .4, sh[i] + .25, -1.9                                                                                      # 태극기
                elif p[i] < .77: A[i, 0] = -(sh[i] + .3), 2.6, -.42, 1.25; A[i, 1] = sh[i] + .3, 2.6, .42, 1.25                                                             # 두 손을 입가에 모으고 외친다
            calm = x > 700; H[(x > 628) & (H == 2)] = 0; c[calm] = np.minimum(c[calm], [.70, .05, .045]); hat = (g.random(n) < .16).astype(np.int64); lg = (g.random(n) < .30).astype(np.int64); o = np.argsort(g.random(n)); l_ = lum[:, None]; K_ = np.c_[sk * l_, lum]
            for li, v in zip(L, (x, yy, np.full(n, s), A, H, c * l_, K_, hr * l_, lg, hat, sh, np.zeros(n))): li.append(v[o])
            y += s * half; k += 1
    tier(hor - 446, hor - 206, 7.4, 8.6, .36, 3.6); tier(hor - 168, hor + 14, 9.6, 11.2, .52, 3.75)
    X, Y, S, A, H, C, K_, hr, lg, hat, sh, _ = (np.concatenate(v) for v in L); _folk(big, (X - x0) * 2, (Y - y0) * 2, S * 2, A, H, C, K_, hr, lg, hat, sh); return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
@nb.njit(cache=True, fastmath=True)
def _puff(im, x, y, r, c, a, N):
    """둥근 연기 덩이: 위에서 빛을 받고 가장자리는 부스러진다"""
    h, w = im.shape[:2]
    for i in range(len(x)):
        R = r[i]
        for v in range(max(0, int(y[i] - R)), min(h, int(y[i] + R) + 1)):
            for u in range(max(0, int(x[i] - R)), min(w, int(x[i] + R) + 1)):
                dx = (u + .5 - x[i]) / R; dy = (v + .5 - y[i]) / R; d2 = dx * dx + dy * dy + 1.3 * (N[v, u] - .5) * .9
                if d2 >= 1.: continue
                m = (1. - max(d2, 0.)); m = a[i] * m * m * (3 - 2 * m); nz = math.sqrt(max(1. - min(dx * dx + dy * dy, 1.), 0.)); l = max(.16 + .95 * (-.80 * dy + .34 * dx + .30 * nz) + .75 * (N[v, u] - .5), .05)
                for k in range(3): im[v, u, k] += (c[i, k] * l - im[v, u, k]) * m
def smoke(im, x0, y0):
    """붉은 연막: 밑동의 불빛에서 피어올라 굽이치며 넓어지고 흩어진다"""
    h, w = im.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X += x0; Y += y0; im = im.copy(); N = np.clip(_fbm(h, w, 118, 31, 5) * 2.1 - .55, 0, 1).astype(np.float32)
    for bx, by, H, W, dr, sd, A in SMOKE:
        g = np.random.default_rng(sd); n = 74; u = np.sort(g.random(n) ** .8)[::-1]; r = W * (.42 + 2.9 * u ** .85) * g.uniform(.75, 1.2, n); x = bx + dr * H * u + 34 * np.sin(u * 6.5 + sd) * u ** .8 + g.normal(0, 1, n) * W * (.10 + 1.15 * u); y = by - H * u + g.normal(0, 1, n) * W * .3; hot = np.exp(-u / .16)[:, None]; c = np.array([.74, .062, .050]) * (.55 + .60 * g.random((n, 1))) * (.55 + .75 * (1 - u[:, None])) + hot * np.array([1.15, .20, .08]); a = A * (1 - _ss(u, .42, 1.)) * (.60 + .40 * g.random(n)); _puff(im, (x - x0).astype(np.float32), (y - y0).astype(np.float32), r.astype(np.float32), c.astype(np.float32), a.astype(np.float32), N)
        d2 = (X - bx) ** 2 + (Y - by) ** 2; im += (1.1 * np.exp(-d2 / 6. ** 2) + .20 * np.exp(-d2 / 30. ** 2))[..., None] * np.array([1., .34, .16], np.float32)
    return im
def glint(im, x, y, r, c, ray=0., seed=3):
    """부드러운 렌즈 빛망울: 가운데가 밝고 가장자리는 스르르 진다. ray: 안개에 걸려 부채처럼 퍼지는 빛줄기의 길이(px)"""
    h, w = im.shape[:2]; R = int(max(r * 6, ray * 3.4)); x0, x1, y0, y1 = max(0, int(x) - R), min(w, int(x) + R + 1), max(0, int(y) - R), min(h, int(y) + R + 1)
    if x0 >= x1 or y0 >= y1: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); X += .5 - x; Y += .5 - y; d = np.hypot(X, Y); g = np.exp(-(d / (r * .62)) ** 2) + .34 * np.exp(-(d / (r * 1.15)) ** 2) + .050 * np.exp(-d / (r * 1.7))
    if ray:
        q = np.random.default_rng(seed); t = np.arctan2(X, Y); s = np.zeros_like(d)
        for a in np.linspace(-1.75, 1.75, 10): s += q.uniform(.25, 1.) * np.exp(-((t - a - q.normal(0, .08)) / q.uniform(.06, .15)) ** 2)
        g = g + .105 * (s + .30) * np.exp(-d / ray) * _ss(d, r * .5, r * 1.6)
    g *= 1 - _ss(d, .55 * R, R); im[y0:y1, x0:x1] += (g[..., None] * np.asarray(c, np.float32)).astype(np.float32)
def paint(hor, seed=4):
    x0, y0, w, h = BG; rg = np.random.default_rng(seed); im = np.zeros((h, w, 3), np.float32); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X += x0; Y += y0; e = np.maximum(hor - Y, 0); q = hush(X, Y)
    im += (np.exp(-e / 150.) * .020 * (.25 + .75 * q) + .0016)[..., None] * np.array([1., .16, .12]); im += np.array([.0009, .0011, .0020]); im = folk(im.astype(np.float32), hor, x0, y0, q)
    # 층 사이의 난간과 전광 띠: 부드러운 붉은 빛 한 줄
    yb = hor - 188 - (X - 640) ** 2 / 28000; band = np.exp(-((Y - yb) / 12.) ** 4); im = im * (1 - .9 * band)[..., None] + (band * (.05 + .95 * q) * (.115 + .05 * np.sin(X / 61.) * np.sin(X / 23.)))[..., None] * np.array([1., .055, .040])
    im = smoke(im.astype(np.float32), x0, y0); im += (np.exp(-np.abs(Y - hor) / 26.) * .05 * (.35 + .65 * q))[..., None] * np.array([1., .34, .26])
    # 글자 자리: 관중이 고른 붉은빛으로 녹는다
    a, b, c, d = WORDS; k = _ss(X, a - 74, a + 26) * (1 - _ss(X, c + 10, c + 170)) * _ss(Y, b - 150, b - 14); soft = np.stack([cv2.GaussianBlur(im[..., i], (0, 0), 46) for i in range(3)], 2); y_ = int(b - y0), int(hor - y0); m = im[y_[0]:y_[1], a - x0:c - x0].mean((0, 1)); m = np.array([m[0], m[0] * .046, m[0] * .038], np.float32) * .74
    flat = .45 * soft * [1, .7, .7] + .55 * m * (.80 + .30 * _ss(Y, b - 60, hor))[..., None]; im = (im * (1 - k)[..., None] + k[..., None] * flat).astype(np.float32)
    # 휴대전화 불빛 몇 개: 작고 부드럽게
    n = 46; px = rg.uniform(x0, x0 + w, n); py = hor - rg.uniform(20, 430, n); k = hush(px, py) * (1 - ((px > a - 60) & (px < c + 80) & (py > b - 60)))
    for i in range(n): glint(im, px[i] - x0, py[i] - y0, rg.uniform(4.2, 7.), np.array([.80, .87, 1.] if rg.random() < .5 else [1., .74, .46]) * .55 * math.exp(rg.normal(0, .5)) * k[i])
    # 조명탑: 등 하나하나가 부드럽게 번지고, 합쳐져 가운데가 하얗게 밝다. 빛줄기가 살짝 퍼진다
    for bx, by, nx, ny, s, e_, tilt in TOWERS:
        for i in range(nx):
            for j in range(ny): u, v = i - (nx - 1) / 2, j - (ny - 1) / 2; c = np.array([1., .95, .87] if rg.random() < .7 else [.88, .94, 1.]) * e_ * .40 * math.exp(rg.normal(0, .30) - .10 * (u * u + v * v)); glint(im, bx + u * s + v * tilt - x0, by + v * s * .92 + u * tilt * .5 - y0, s * .62, c)
        glint(im, bx - x0, by - y0, s * 2.1, np.array([.95, .97, 1.]) * e_ * .30, ray=s * 5. if bx > 0 else 0.)          # 화면 밖 왼쪽 탑은 빛줄기를 내지 않는다('6월' 자리)
    return im.astype(np.float32)
TOWERS = ((-150, -30, 6, 4, 25, 5.5, 2.), (598, 34, 5, 3, 22, 7., -2.))                    # 왼쪽 탑은 화면 밖(왼쪽 위)에 있다: 그 자리에 '6월'이 놓인다
