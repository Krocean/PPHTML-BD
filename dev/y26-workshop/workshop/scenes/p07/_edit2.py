f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/crowd.py'; s=open(f).read()
# --- 연막: 뭉게뭉게 솟는 덩이
i=s.index('SMOKE = (('); j=s.index('def folk(im, hor'); s=s[:i]+'''SMOKE = ((104, 470, 340, 19, .20, 5, .62), (676, 478, 372, 17, -.12, 9, .50))           # 붉은 연막: 밑동 x, y, 솟은 높이, 굵기, 기울기, 씨앗, 짙기
'''+s[j:]
i=s.index('def smoke(im, x0, y0):'); j=s.index('def glint(im'); s=s[:i]+'''@nb.njit(cache=True, fastmath=True)
def _puff(im, x, y, r, c, a, N):
    """둥근 연기 덩이: 위에서 빛을 받고 가장자리는 부스러진다"""
    h, w = im.shape[:2]
    for i in range(len(x)):
        R = r[i]
        for v in range(max(0, int(y[i] - R)), min(h, int(y[i] + R) + 1)):
            for u in range(max(0, int(x[i] - R)), min(w, int(x[i] + R) + 1)):
                dx = (u + .5 - x[i]) / R; dy = (v + .5 - y[i]) / R; d2 = dx * dx + dy * dy + 1.3 * (N[v, u] - .5) * .9
                if d2 >= 1.: continue
                m = (1. - max(d2, 0.)); m = a[i] * m * m * (3 - 2 * m); nz = math.sqrt(max(1. - min(dx * dx + dy * dy, 1.), 0.)); l = max(.30 + .55 * (-.72 * dy + .30 * dx + .50 * nz) + .35 * (N[v, u] - .5), .06)
                for k in range(3): im[v, u, k] += (c[i, k] * l - im[v, u, k]) * m
def smoke(im, x0, y0):
    """붉은 연막: 밑동의 불빛에서 피어올라 굽이치며 넓어지고 흩어진다"""
    h, w = im.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X += x0; Y += y0; im = im.copy(); N = np.clip(_fbm(h, w, 74, 31, 5) * 1.5 - .25, 0, 1).astype(np.float32)
    for bx, by, H, W, dr, sd, A in SMOKE:
        g = np.random.default_rng(sd); n = 170; u = np.sort(g.random(n) ** .8)[::-1]; r = W * (.42 + 2.9 * u ** .85) * g.uniform(.75, 1.2, n); x = bx + dr * H * u + 34 * np.sin(u * 6.5 + sd) * u ** .8 + g.normal(0, 1, n) * W * (.10 + 1.15 * u); y = by - H * u + g.normal(0, 1, n) * W * .3; hot = np.exp(-u / .16)[:, None]; c = np.array([.56, .026, .024]) * (.62 + .30 * g.random((n, 1))) * (.55 + .75 * (1 - u[:, None])) + hot * np.array([1.15, .20, .08]); a = A * (1 - _ss(u, .50, 1.)) * (.55 + .45 * g.random(n)); _puff(im, (x - x0).astype(np.float32), (y - y0).astype(np.float32), r.astype(np.float32), c.astype(np.float32), a.astype(np.float32), N)
        d2 = (X - bx) ** 2 + (Y - by) ** 2; im += (1.1 * np.exp(-d2 / 6. ** 2) + .20 * np.exp(-d2 / 30. ** 2))[..., None] * np.array([1., .34, .16], np.float32)
    return im
'''+s[j:]
# --- 빛망울: 네모 경계 없이, 빛줄기는 부채처럼
i=s.index('def glint(im'); j=s.index('def paint(hor'); s=s[:i]+'''def glint(im, x, y, r, c, ray=0., seed=3):
    """부드러운 렌즈 빛망울: 가운데가 밝고 가장자리는 스르르 진다. ray: 안개에 걸려 부채처럼 퍼지는 빛줄기의 길이(px)"""
    h, w = im.shape[:2]; R = int(max(r * 6, ray * 3.4)); x0, x1, y0, y1 = max(0, int(x) - R), min(w, int(x) + R + 1), max(0, int(y) - R), min(h, int(y) + R + 1)
    if x0 >= x1 or y0 >= y1: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); X += .5 - x; Y += .5 - y; d = np.hypot(X, Y); g = np.exp(-(d / (r * .62)) ** 2) + .34 * np.exp(-(d / (r * 1.15)) ** 2) + .050 * np.exp(-d / (r * 1.7))
    if ray:
        q = np.random.default_rng(seed); t = np.arctan2(X, Y); s = np.zeros_like(d)
        for a in np.linspace(-1.75, 1.75, 11): s += q.uniform(.35, 1.) * np.exp(-((t - a - q.normal(0, .07)) / q.uniform(.045, .10)) ** 2)
        g = g + .20 * (s + .22) * np.exp(-d / ray) * _ss(d, r * .5, r * 1.6)
    g *= 1 - _ss(d, .55 * R, R); im[y0:y1, x0:x1] += (g[..., None] * np.asarray(c, np.float32)).astype(np.float32)
'''+s[j:]
# --- 밝기와 글자 자리
a="tier(hor - 452, hor - 208, 5.9, 6.8, .40, 3.55); tier(hor - 176, hor + 10, 7.5, 8.9, .80, 3.75)"; assert s.count(a)==1; s=s.replace(a,"tier(hor - 452, hor - 208, 5.9, 6.8, .33, 3.55); tier(hor - 176, hor + 10, 7.5, 8.9, .50, 3.75)")
i=s.index("    a, b, c, d = WORDS;"); j=s.index("    # 휴대전화 불빛 몇 개"); s=s[:i]+'''    a, b, c, d = WORDS; k = _ss(X, a - 70, a + 40) * (1 - _ss(X, c + 10, c + 170)) * _ss(Y, b - 150, b + 4); soft = np.stack([cv2.GaussianBlur(im[..., i], (0, 0), 46) for i in range(3)], 2); y_ = int(b - y0), int(hor - y0); m = im[y_[0]:y_[1], a - x0:c - x0].mean((0, 1)); m = np.array([m[0], m[0] * .046, m[0] * .038], np.float32) * .74
    flat = .45 * soft * [1, .7, .7] + .55 * m * (.80 + .30 * _ss(Y, b - 60, hor))[..., None]; im = (im * (1 - .95 * k)[..., None] + (.95 * k)[..., None] * flat).astype(np.float32)
'''+s[j:]
i=s.index("    for bx, by, nx, ny, s, e_, tilt in TOWERS:\n        for i in range(nx):"); j=s.index("    return im.astype(np.float32)\n",i); s=s[:i]+'''    for bx, by, nx, ny, s, e_, tilt in TOWERS:
        for i in range(nx):
            for j in range(ny): u, v = i - (nx - 1) / 2, j - (ny - 1) / 2; c = np.array([1., .95, .87] if rg.random() < .7 else [.88, .94, 1.]) * e_ * .50 * math.exp(rg.normal(0, .25)); glint(im, bx + u * s + v * tilt - x0, by + v * s * .92 + u * tilt * .5 - y0, s * .50, c)
        glint(im, bx - x0, by - y0, s * 1.9, np.array([.95, .97, 1.]) * e_ * .22, ray=s * 5.5)
'''+s[j:]
open(f+'.new','w').write(s); import os; os.replace(f+'.new',f)
