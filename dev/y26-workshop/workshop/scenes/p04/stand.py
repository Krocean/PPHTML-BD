"""이미 그린 일곱 사람(film/c04-seven/*.png)을 .85배로 줄여 새 무대에 세운다. 발밑 그림자와 바닥에 비친 모습을 더한다"""
import numpy as np, cv2, os; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'
OLD, BOX, KS, FY = (672, 452, 1016, 608), (672, 440, 1016, 668), .85, 602.; XC = 845.; W, H = (BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2; EDGE = 606.2                 # 옛 네모, 새 네모, 배율, 앞줄의 발, 바닥판의 앞 끝
Q = np.load(Y + '/scenes/p04/feet.npz') if os.path.exists(Y + '/scenes/p04/feet.npz') else None
new = lambda x, y: (XC + KS * (np.asarray(x) - XC), FY + KS * (np.asarray(y) - 592.))
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); PX, PY = xx / 2 + BOX[0] + .25, yy / 2 + BOX[1] + .25
sm = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))
def stage_rgba():
    p = Y + '/film/c04-seven/v2/stage.png'
    if os.path.exists(p) and '--shm' not in os.sys.argv: q = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype('f4') / 255; return q[..., 2::-1], q[..., 3]
    q = np.load('/dev/shm/p04-stage-rgba.npz'); c, a = q['c'], q['a']; pm = cv2.resize(c * a[..., None], (W, H), interpolation=cv2.INTER_CUBIC); a = np.clip(cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); return np.clip(pm / np.maximum(a, 1e-3)[..., None], 0, 1), a
def people(f):
    q = cv2.imread(f'{Y}/film/c04-seven/{f:04d}.png', cv2.IMREAD_UNCHANGED).astype('f4') / 255; a = q[..., 3]; pm = q[..., 2::-1] * a[..., None]; w, h = round(a.shape[1] * KS), round(a.shape[0] * KS); pm = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); x0, y0 = new(OLD[0], OLD[1]); x, y = round((float(x0) - BOX[0]) * 2), round((float(y0) - BOX[1]) * 2); C, A = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'); C[y:y + h, x:x + w] = pm; A[y:y + h, x:x + w] = a; return C, A
def shade(f):
    """발밑에 닿은 그림자와, 문빛을 등진 몸이 앞으로 드리우는 그늘 (가림의 정도)"""
    if Q is None: return np.zeros((H, W), 'f4')
    T = np.ones((H, W), 'f4'); y0 = int((575 - BOX[1]) * 2); X, Yv = PX[y0:], PY[y0:]
    for i in range(7):
        on = 1 - sm(Q['mid'][f, i, 2], 33.5, 37.5); mx = new(Q['mid'][f, i, 0], 0)[0]; ft = Q['feet'][f, i]; fy = max(new(0, ft[:, 1])[1]); lift = ft[:, 4].min() - .085; up = np.exp(-max(lift, 0) / .25)
        d = (mx - XC) * .010; s = np.maximum(Yv - fy, 0); w = 5.2 + .34 * s; T[y0:] *= 1 - .50 * on * up * np.exp(-((X - mx - d * s) / w) ** 2) * sm(Yv, fy - 1.6, fy + .8) * np.exp(-s / 13.)
        for j in range(2):
            gx, gy, tx, ty, h = ft[j]; (gx, gy), (tx, ty) = new(gx, gy), new(tx, ty); c = max(h - .085, 0.); cx, cy = (gx + tx) / 2, max(gy, ty) + .1; rx = abs(tx - gx) / 2 + 2.9 + 8 * c; ry = 1.15 + 2.5 * c; T[y0:] *= 1 - .74 * on * np.exp(-c / .16) * np.exp(-((X - cx) / rx) ** 2 - ((Yv - cy) / ry) ** 2)
    e = 1 - sm(PY, EDGE - .4, EDGE + .5); return (1 - T) * e
def mirror(C, A, f):
    """검은 바닥판에 어렴풋이 비친 다리: 발마다 그 위의 그림을 뒤집어 붙인다"""
    if Q is None: return 0 * C, 0 * A
    M, N = np.zeros_like(C), np.zeros_like(A); n = 22
    for i in np.argsort(Q['mid'][f, :, 2])[::-1]:
        for j in range(2):
            gx, gy, tx, ty, h = Q['feet'][f, i, j]
            if h > .15: continue
            (gx, gy), (tx, ty) = new(gx, gy), new(tx, ty); x = (gx + tx) / 2; y = max(gy, ty) + .9; X0, Y0 = int((x - 7 - BOX[0]) * 2), int((y - BOX[1]) * 2)
            if Y0 + n > H or X0 < 0 or X0 + 28 > W: continue
            w = (np.exp(-((np.arange(28) - 13.5) / 8.) ** 4)[None] * np.exp(-np.arange(n) / 8.)[:, None]).astype('f4'); a = A[Y0 - n:Y0, X0:X0 + 28][::-1] * w; c = C[Y0 - n:Y0, X0:X0 + 28][::-1] * w[..., None]; sl = (slice(Y0, Y0 + n), slice(X0, X0 + 28)); M[sl] = c + M[sl] * (1 - a[..., None]); N[sl] = a + N[sl] * (1 - a)
    e = (1 - sm(PY, EDGE - .4, EDGE + .5)) * .34; return cv2.GaussianBlur(M, (0, 0), 1.) * e[..., None], cv2.GaussianBlur(N, (0, 0), 1.) * e
def _n3(x, y, z):
    from people import noise
    return noise(np.stack([x, y, 0 * x + z], -1), 1., (3, 1, 2))
_g = lambda q: cv2.resize(q.astype('f4'), (W, H), interpolation=cv2.INTER_LINEAR)
def smoke(f):
    """사람들 뒤에서 천천히 피어오르는 연기 (가림). 36장째부터 120장 만에 이음매 없이 되돌아온다"""
    x, y = PX[::8, ::8], PY[::8, ::8]
    def at(t): u = t / 30.; return .62 * _n3((x - 5.0 * u) / 30., (y + 6.5 * u) / 17., .32 * u) + .38 * _n3((x + 7.0 * u) / 13., (y + 9.0 * u) / 8.5, .5 * u + 9)
    w = np.clip((f - 36) / 120., 0, 1); n = at(f) if w <= 0 else ((1 - w) * at(f) + w * at(f - 120)) / np.hypot(1 - w, w); m = np.exp(-((x - XC) / 92.) ** 4 - (np.maximum(572. - y, 0) / 27.) ** 2) * (1 - sm(y, 600., 606.)); return _g(np.clip(.30 + .62 * n, 0, 1) * m) * .42 * sm(f, 4., 22.)
SMOKE = np.array([.60, .46, .84], 'f4')
def one(f):
    """-> 곧은 색과 가림"""
    C, A = people(f); s = shade(f); M, N = mirror(C, A, f); a = N + s * (1 - N); g = smoke(f); pm = M + SMOKE * (g * (1 - a))[..., None]; a = a + g * (1 - a); pm = C + pm * (1 - A[..., None]); A2 = A + a * (1 - A); return np.clip(pm / np.maximum(A2, 1e-3)[..., None], 0, 1), np.clip(A2, 0, 1) * sm(f / 16.5, 0, 1)          # 의자도 무대가 켜지는 만큼만 드러난다(빛의 바다 위에 의자만 떠 있지 않게)
