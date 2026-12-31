"""마른 도크의 그물들(numpy): 배 꼬리, 방향타, 비계, 기둥, 크레인, 도크 벽, 호스"""
import numpy as np, math
from scipy.interpolate import PchipInterpolator as PC
HB = 60.; YF = 40.
def ceil(y): return np.interp(y, [-12, 2, 12, 24, YF], [14.6, 13.7, 12.5, 10.9, 9.35])
def hull(n=130, m=150):
    """(그물, uv=(앞뒤 y, 단면을 따라 잰 길이)). 가운데 가는 스케그 위로 넓은 배 밑이 천장처럼 퍼진다"""
    st = np.concatenate([np.linspace(-11, 1.70, 26), np.linspace(1.72, 12, 50), np.linspace(12, YF, n - 76 + 1)[1:]]); P = []; A = []
    for y in st:
        zc = float(ceil(y)); u = np.clip((y - 1.72) / (YF - 1.72), 0, 1)
        if y <= 1.71: c = np.array([(0, zc - 1.15), (.7, zc - 1.12), (2.2, zc - .80), (5.5, zc - .30), (12., zc), (22., zc + .10), (34., zc + .35), (HB - 1.4, zc + .8), (HB, zc + 2.4), (HB, 40.)])
        else: w0 = .16 + 2.4 * u ** 1.2; w1 = .30 + 3.4 * u; a = 2.6 + 9 * u; c = np.array([(0, 1.5), (w0 * .8, 1.5), (w0, 1.9), (w1, 5.4), (w1 + a * .22, 5.4 + (zc - 5.4) * .62), (w1 + a, zc - .55), (max(15., w1 + a + 2), zc), (24., zc + .12), (34., zc + .35), (HB - 1.4, zc + .8), (HB, zc + 2.4), (HB, 40.)])
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; q = np.linspace(0, L[-1], 900); f = np.stack([PC(L, c[:, 0])(q), PC(L, c[:, 1])(q)], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(f, axis=0).T))]; w = np.linspace(0, 1, m) ** 1.25 * s[-1]; P.append(np.stack([np.interp(w, s, f[:, 0]), np.full(m, y), np.interp(w, s, f[:, 1])], 1)); A.append(np.stack([np.full(m, y), w - np.interp(12., f[:, 0], s)], 1))
    P = np.array(P); A = np.array(A); i, j = np.meshgrid(np.arange(len(st) - 1), np.arange(m - 1), indexing='ij'); F = np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], -1).reshape(-1, 4); V = P.reshape(-1, 3); W = V * [-1, 1, 1]; uv = A.reshape(-1, 2); return np.concatenate([V, W]), np.concatenate([F, F[:, ::-1] + len(V)]), np.concatenate([uv, uv * [1, -1] + [3.7, 0]])
def boss(rev):
    """축을 감싸는 부른 관(스케그 끝에서 허브로)"""
    return rev(np.array([(9., 1.55), (7., 1.62), (4.5, 1.52), (2.6, 1.30), (1.78, 1.14), (1.66, 1.10), (1.64, 1.02), (1.64, .5)]), 96)
def rudder():
    """방향타: 물고기꼴 단면의 10 m 판. 앞뒤 = y(0..7), 두께 = x, 높이 z(0..10)"""
    n = 40; t = np.linspace(0, 1, n); th = .62 * (1.4845 * np.sqrt(t) - .63 * t - 1.758 * t ** 2 + 1.4215 * t ** 3 - .4 * t ** 4) / .5; x = np.r_[th, -th[::-1]]; y = np.r_[7 * (1 - t), 7 * (1 - t[::-1])]; zs = np.array([0, .04, .3, 3., 6., 9.7, 9.96, 10.]); sc = np.array([.90, .97, 1., 1., 1., 1., .97, .9]); V = np.concatenate([np.stack([x * k, 3.5 + (y - 3.5) * (.985 + .015 * k), np.full(2 * n, z)], 1) for z, k in zip(zs, sc)]); m = 2 * n; F = [[a * m + j, a * m + (j + 1) % m, (a + 1) * m + (j + 1) % m, (a + 1) * m + j] for a in range(len(zs) - 1) for j in range(m)]
    F += [[j, j + 1, m - 2 - j, m - 1 - j][::1] for j in range(n - 1)]; o = (len(zs) - 1) * m; F += [[o + m - 1 - j, o + m - 2 - j, o + j + 1, o + j] for j in range(n - 1)]; return V, np.array(F)
def scaffold(x0, x1, y0, y1, z1, bay=1.8, lift=1.95, seed=0, brace=True):
    """비계: 관 (n,2,3) 과 발판 상자 (k,6), 사다리"""
    rg = np.random.default_rng(seed); X = np.linspace(x0, x1, max(2, round((x1 - x0) / bay) + 1)); Y = np.linspace(y0, y1, max(2, round((y1 - y0) / 1.3) + 1)); Z = np.arange(.18, z1, lift); T = []; B = []
    for x in X:
        for y in Y: T.append([(x, y, 0), (x + rg.normal(0, .01), y, Z[-1] + 1.15 + rg.uniform(0, .5))])
    for z in Z:
        for y in Y: T.append([(X[0] - .15, y, z), (X[-1] + .15, y, z)]); T.append([(X[0], y, z + 1.0), (X[-1], y, z + 1.0)]) if z > 1 else None
        for x in X: T.append([(x, Y[0] - .15, z), (x, Y[-1] + .15, z)]); T.append([(x, Y[0], z + 1.0), (x, Y[-1], z + 1.0)]) if z > 1 else None
        if z > 1:
            for i in range(len(X) - 1):
                for q in np.arange(Y[0] + .14, Y[-1] - .05, .27):
                    if rg.random() < .93: B.append(((X[i] + X[i + 1]) / 2, q, z + .045, X[i + 1] - X[i] - .02, .24, .045))
            B.append(((X[0] + X[-1]) / 2, Y[0] - .01, z + .13, X[-1] - X[0], .025, .15))
    if brace:
        for k, z in enumerate(Z[:-1]):
            for i in range(len(X) - 1):
                if (i + k) % 2 == 0: T.append([(X[i], Y[0] - .04, z), (X[i + 1], Y[0] - .04, z + lift)])
    return np.array([t for t in T if t is not None], float), np.array(B)
def ladder(x, y, z0, z1, yaw=0., w=.40):
    d = np.array([math.cos(yaw), math.sin(yaw), 0]) * w / 2; c = np.array([x, y, 0]); T = [[c - d + [0, 0, z0], c - d + [0, 0, z1]], [c + d + [0, 0, z0], c + d + [0, 0, z1]]]
    for z in np.arange(z0 + .25, z1, .3): T.append([c - d + [0, 0, z], c + d + [0, 0, z]])
    return np.array(T)
def goliath(x, y, span, h, k=1.):
    """골리앗 크레인: 다리 둘(하나는 A 자)과 거대한 도리. 상자들"""
    B = [(x, y, h + 5 * k, span + 26 * k, 7 * k, 10 * k), (x + span / 2, y, h / 2, 7 * k, 9 * k, h), (x - span * .18, y, h - 4 * k, 10 * k, 8 * k, 8 * k)]; V = []; return np.array(B), [((x - span / 2, y, h), (x - span / 2 - 11 * k, y, 0)), ((x - span / 2, y, h), (x - span / 2 + 11 * k, y, 0))]
def hose(pts, n=200, seed=0, wob=.10, r=.035):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, L[-1], n); q = CubicSpline(L, p)(t); rg = np.random.default_rng(seed); ph = rg.uniform(0, 6, 4); q[:, 0] += wob * (np.sin(t * 1.3 + ph[0]) + .5 * np.sin(t * 2.9 + ph[1])); q[:, 1] += wob * (np.sin(t * 1.1 + ph[2]) + .5 * np.sin(t * 2.3 + ph[3])); return np.c_[q, np.full(n, r)]
