"""여는 영화: 이미 그린 빛(fr/*.npz)의 색만 다시 입힌다. 눈가의 회색 살을 어둠과 불빛으로, 눈동자는 불씨로, 바늘의 번짐은 매끈하게, 등은 살창 등으로"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k']
import numpy as np, cv2, math, numba as nb
A = [np.load(f'{Y}/scenes/i01/where-{a}.npz') for a in (0, 134, 268)]; EYE, CAM, HANDS, ON = (np.concatenate([a[k] for a in A]) for k in ('eye', 'cam', 'hands', 'on'))
RW = .0664                                                          # 눈동자의 반지름(눈동자까지의 배율로 나눈 것). 0.9초의 그림에서 잰 값으로 맞춘다
st = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def iris(i): x, y, s, d = EYE[i]; return x, y, s * RW
def _rays(M, at, amount, length, tint, n=48, decay=.965):
    """k26.rays 와 같은 셈"""
    h, w = M.shape[:2]; m = cv2.resize(M, (w // 2, h // 2), interpolation=cv2.INTER_AREA); hh, ww = m.shape[:2]; cx, cy = at[0] / 2, at[1] / 2; y, x = np.mgrid[0:hh, 0:ww].astype(np.float32)
    N = 512; q = (1 - length) ** (1 / N); d = (decay ** n * (1 - length)) ** (1 / N); out = m
    for j in range(9): s = q ** (2 ** j); out = out + d ** (2 ** j) * cv2.remap(out, ((x - cx) * s + cx).astype(np.float32), ((y - cy) * s + cy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out = out * ((1 - decay ** n) / (1 - decay) / n / ((1 - d ** N) / (1 - d))); return cv2.resize(out.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * amount * np.array(tint, np.float32)
def _soft(M, sg):
    """보이는 눈동자만큼만 둘레가 붉게 물든다(눈꺼풀이 덮은 쪽은 어둡다)"""
    h, w = M.shape[:2]; m = cv2.resize(M, (w // 8, h // 8), interpolation=cv2.INTER_AREA); m = cv2.copyMakeBorder(m, 60, 60, 60, 60, cv2.BORDER_CONSTANT); m = cv2.GaussianBlur(m, (0, 0), max(sg / 8, .5)) * .6 + cv2.GaussianBlur(m, (0, 0), max(sg / 3.6, .5)) * .8; return cv2.resize(m[60:-60, 60:-60], (w, h), interpolation=cv2.INTER_CUBIC)
def _motes(L, i, k):
    """눈에서 튀어 올라 흩어지는 불티. 자리는 눈동자의 반지름을 자로 쓴다: 카메라가 물러나면 같이 작아진다"""
    T = i / 60; r = np.random.default_rng(11); n = 190; q = r.random((n, 9)); born = .30 + 1.0 * q[:, 0]; life = .45 + .75 * q[:, 1]; x, y, R = iris(i); R *= k; h, w = L.shape[:2]; gone = 1 - st(T, 1.30, 1.52)
    if gone <= 0: return
    for j in np.nonzero((T > born) & (T < born + life))[0]:
        a = (T - born[j]) / life[j]; t = T - born[j]; th = q[j, 2] * 6.283; v = .9 + 2.6 * q[j, 3] ** 2; go = (1 - math.exp(-1.7 * t)) / 1.7; far = q[j, 4] > .93; big = 1. + 2.2 * far
        X = x * k + R * (math.cos(th) * (.94 + v * go) + .10 * math.sin(5 * t + q[j, 5] * 6.283)) * big ** .4; Yy = y * k + R * (math.sin(th) * (.80 + v * go * .8) - 1.15 * t * t - .35 * t); s = k * (1.0 + 1.9 * q[j, 6] ** 3) * (6.5 if far else 1.) * (.55 + .45 * R / k / 180)
        I = (.42 if far else 13.) * (1 - a) ** 1.6 * min(1, a / .08) * (.6 + .4 * math.sin(q[j, 7] * 40 + T * 31)) * gone * (.4 + q[j, 8]); m = int(s * 3 + 2); x0, y0 = int(X), int(Yy)
        if x0 < m or y0 < m or x0 >= w - m or y0 >= h - m: continue
        yy, xx = np.mgrid[y0 - m:y0 + m + 1, x0 - m:x0 + m + 1].astype(np.float32); d = ((xx + .5 - X) ** 2 + (yy + .5 - Yy) ** 2) / s / s; g = np.clip(1.35 - d, 0, 1) * .8 if far else np.exp(-d * 1.1); L[y0 - m:y0 + m + 1, x0 - m:x0 + m + 1] += (g * I)[..., None] * np.array((1., .40 - .22 * a, .10 - .07 * a), np.float32)
def eye(L, i):
    T = i / 60
    if i > 128: return L
    h, w = L.shape[:2]; k = w / 1280; x, y, R = iris(i); x, y, R = x * k, y * k, R * k; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(xx + .5 - x, yy + .5 - y) / R; lum = L.max(2); sat = 1 - L.min(2) / np.maximum(lum, 1e-5); late = float(st(T, 1.24, 1.34))
    inside = st(r, 1.16, 1.02); gray = st(sat, .93, .80) * st(lum, 1.6, .5) * (1 - inside); fire = st(lum, .9, 2.2) * (1 - inside)
    fall = 1 / (1 + (r / 1.62) ** 5); keep = np.maximum(fall, late * np.maximum(1 - .86 * gray, fire)); keep = np.maximum(keep, inside); soft = 1 / (1 + (r / 1.5) ** 2.4)
    out = L * keep[..., None]; warm = (lum * (.55 + 1.3 * soft) * (1 - inside))[..., None] * np.array((1., .34, .085), np.float32) * (.20 + .80 * soft)[..., None]; g = (gray * (1 - .35 * late))[..., None]; out = out * (1 - g) + warm * g
    on = float(st(T, .16, .62)) * (1 - float(st(T, 1.42, 1.66)))
    if on > 0:                                                      # 끊긴 곳 없이 화면 끝까지 잦아드는 빛살과, 눈가에 번진 불빛
        M = np.where(((lum > 2.2) & (r < 1.12))[..., None], np.minimum(L, 4.), 0).astype(np.float32); out = out + _rays(M, (x, y), .125 * on, .84, (1, .50, .16)) + _soft(M, R * .55) * (.031 * on * (1 - .8 * inside))[..., None] * np.array((1., .42, .12), np.float32)
    near = st(np.hypot((xx + .5 - x) / .46, (yy + .5 - y) / .235) / R, 1.12, .98); pupil = near * np.maximum(st(sat, .87, .76), st(lum, .30, .12)); d = np.clip((lum - .10) / 2.2, 0, 1) ** .8 * near * st(sat, .87, .76); show = 1 - float(st(T, 1.36, 1.52)); out = out * (1 - pupil * .82)[..., None] + (d * show)[..., None] * np.array((2.6, .92, .10), np.float32)
    hot = float(st(T, 1.40, 1.66)) * (1 - float(st(T, 1.98, 2.14)))
    if hot > 0:                                                     # 멀어질수록 고리는 한 점의 불이 된다
        q = np.clip(r / 1.02, 0, 1); body = (7.5 * np.exp(-(q / .40) ** 2) + 1.25 - .55 * q ** 4) * (.72 + .28 * np.clip(lum / 7, 0, 1.3)); ember = body[..., None] * np.stack([np.ones_like(q), .10 + .46 * np.exp(-(q / .46) ** 2), .008 + .17 * np.exp(-(q / .36) ** 2)], -1).astype(np.float32); m = (np.exp(-(r / 1.03) ** 10) * hot * np.maximum(st(lum, .10, .9) ** .5, st(T, 1.46, 1.58) * st(r, .85, .6)))[..., None]; out = out * (1 - m) + ember * m + ((.75 * np.exp(-r / .9) + .10 * np.exp(-r / 2.6)) * hot)[..., None] * np.array((1., .30, .05), np.float32) + (np.exp(-np.abs(yy - y) / (R * .07 + 1.1 * k)) * np.exp(-np.abs(xx - x) / (R * 3.)) * .9 * hot)[..., None] * np.array((1., .42, .12), np.float32)
    out = out.astype(np.float32); _motes(out, i, k); return out
# ---------------------------------------------------------------- 바늘
@nb.njit(cache=True, fastmath=True)
def _blade(X, Y, P, ok, ang, L_, w0, w1, tail, soft, g, f):
    t = math.radians(ang); st_, ct = math.sin(t), math.cos(t); h, w = X.shape
    for a in range(h):
        for b in range(w):
            if not ok[a, b]: continue
            x, y = X[a, b], Y[a, b]; u = x * st_ + y * ct
            if u < -tail or u > L_ * 1.02: continue
            v = abs(x * ct - y * st_); aa = P[a, b] * soft
            if u < 0: hw = w0 * .8
            else: c = min(max((L_ - u) / (.10 * L_), 0.), 1.); hw = (w0 + (w1 - w0) * min(u / L_, 1.)) * c ** .7
            if hw <= 0: continue
            g[a, b] += f * min(max((hw - v) / aa + .5, 0.), 1.) * min(max((L_ - u) / aa + .5, 0.), 1.)
def _hands(H, X, Y, P, ok, m, soft):
    T = np.ones(X.shape, np.float32); E = np.zeros((*X.shape, 3), np.float32)
    for ang, om, L_, w0, w1, tail, c0, c1, c2, e, _, _ in H:
        if L_ <= .05 or e <= 0: continue
        n = int(np.clip(math.ceil(abs(om) * .010 / .9), 1, 40)); g = np.zeros(X.shape, np.float32)
        for i in range(n): _blade(X, Y, P, ok, ang + om * .010 * ((i + .5) / n - .5), L_, w0, w1, tail, 1., g, 1. / n)
        if abs(om) > 120:
            g *= min(1., .35 + 1.6 / max(n, 1)); sw = min(abs(om) * .075, 330.)
            for i in range(m): _blade(X, Y, P, ok, ang - np.sign(om) * sw * (i + .5) / m, L_, w0, w1, 0., soft, g, (1 - i / m) ** 2 / m * min(abs(om) / 700., 1.) * .9)
        al = np.clip(g, 0, 1); T *= 1 - al; E = E * (1 - al)[..., None] + (g * e)[..., None] * np.array((c0, c1, c2), np.float32)
    return T, E
def rot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def px(p, i, w=1600):
    c = CAM[i]; q = (np.asarray(p, float) - c[:3]) @ rot(c[3:7]); f = c[7] / 36 * w; return w / 2 + q[0] / -q[2] * f, w * 9 / 32 - q[1] / -q[2] * f, f / -q[2]
CX0, R0 = -3.81, 5.
def dial(L, i):
    """서른 번 겹쳐 그려 살처럼 갈라진 바늘의 꼬리를 걷어 내고 매끈하게 다시 그린다"""
    H = HANDS[i]; on = float(ON[i])
    if on <= 0 or np.abs(H[:, 1]).max() < 120: return L
    h, w = L.shape[:2]; c = CAM[i]; f = c[7] / 36 * w; y, x = np.mgrid[0:h, 0:w].astype(np.float32); q = np.stack([(x + .5 - w / 2) / f, -(y + .5 - h / 2) / f, -np.ones_like(x)], -1) @ rot(c[3:7]).T.astype(np.float32); s = (-1.47 - c[1]) / np.where(np.abs(q[..., 1]) < 1e-6, 1e-6, q[..., 1]); X = (c[0] + q[..., 0] * s - CX0).astype(np.float32); Z = (c[2] + q[..., 2] * s - R0).astype(np.float32); ok = (s > .05) & (X * X + Z * Z < 14.6)
    yy, xx = np.nonzero(ok)
    if len(yy) < 9: return L
    a, b = slice(yy.min(), yy.max() + 1), slice(xx.min(), xx.max() + 1); P = np.maximum(s[a, b] / f, 1e-5).astype(np.float32) * .8; g = (np.ascontiguousarray(X[a, b]), np.ascontiguousarray(Z[a, b]), np.ascontiguousarray(P), np.ascontiguousarray(ok[a, b])); hz = math.exp(-float(np.median(s[ok])) / 420)
    T0, E0 = _hands(H, *g, 30, 2.5); T1, E1 = _hands(H, *g, 420, 6.); t0, t1 = 1 - on * (1 - T0), 1 - on * (1 - T1); out = L.copy(); base = np.maximum(out[a, b] - on * hz * E0, 0) / np.maximum(t0, .3)[..., None]; new = base * t1[..., None] + on * hz * E1; m = np.clip((np.hypot(g[0], g[1]) - .27) / .05, 0, 1)[..., None]; out[a, b] = out[a, b] * (1 - m) + new * m; return out
# ---------------------------------------------------------------- 등
_P = {}
def _plate(i):
    """5.35초부터 1초에 걸쳐 등불이 밝아진다(i01.py 의 rest): 그 전에는 옛 판의 등, 뒤에는 새 판의 등"""
    import film as FL
    for k, f in (('old', 'p01-light.old.npz'), ('new', 'p01-light.npz')):
        if k not in _P: _P[k] = np.load(f'{Y}/film/{f}')['rgb'].astype(np.float32)
    w = float(FL.ease(i / 60, 5.35, 6.35)); return _P['old'] if w <= 0 else _P['new'] if w >= 1 else _P['old'] * (1 - w) + _P['new'] * w
def lamp(L, i, ref=None):
    """마지막에 사람이 든 등: 장의 그림에 있는 살창 등을 그대로 옮겨 온다(자리와 크기는 카메라를 따라)"""
    if i < 250: return L
    _P['p'] = _plate(i)
    n = len(CAM) - 1; h, w = L.shape[:2]; out = L
    for z, rad, sf in ((1, LR * .92, 3.), (-1, LR * 1.5, 7.)):
        p = LAMP * np.array([1, 1, z]); X, Yy, s = px(p, i, w); X0, Y0, s0 = px(p, n, 2560); g = s / s0; m = int(rad * s * 2.6 + 6)
        x0, y0 = int(X), int(Yy)
        if x0 < m or y0 < m or x0 >= w - m or y0 >= h - m: continue
        yy, xx = np.mgrid[y0 - m:y0 + m, x0 - m:x0 + m].astype(np.float32); new = cv2.remap(cv2.GaussianBlur(_P['p'][int(Y0) - 160:int(Y0) + 160, int(X0) - 160:int(X0) + 160].astype(np.float32), (0, 0), max(.45 / g, .3)), ((xx + .5 - X) / g + X0 - int(X0) + 160 - .5).astype(np.float32), ((yy + .5 - Yy) / g + Y0 - int(Y0) + 160 - .5).astype(np.float32), cv2.INTER_LINEAR); d = np.hypot((xx + .5 - X), (yy + .5 - Yy) * (1. if z > 0 else .62)) / (rad * s); a = st(d, 1.18, .84)[..., None]; B = out[y0 - m:y0 + m, x0 - m:x0 + m]; ring = (d > 1.35) & (d < 1.9); lift = np.maximum(np.median(B[ring], 0) - np.median(new[ring], 0), 0) if ring.any() else 0.; new = new + lift * st(new.max(2), .9, .15)[..., None]
        if out is L: out = L.copy()
        out[y0 - m:y0 + m, x0 - m:x0 + m] = out[y0 - m:y0 + m, x0 - m:x0 + m] * (1 - a) + new * a
    return out
LAMP, LR = np.array([-8.0212, -5.7431, .7356]), .22                # scenes/i01/lampat.py 가 잰 자리
def grade(i, L): return lamp(dial(eye(L, i), i), i)
