"""상선 프로펠러의 그물(numpy). 축 = y, 보는 사람은 -y(배 뒤). 위에서 시계 방향으로 도는 오른나사: 앞전은 시계 방향 쪽, 배 앞(+y)으로 깊다.
blade() -> V, F, uv(m), attrs / hub() -> 돌림체 / bolts()"""
import numpy as np, math
from scipy.interpolate import PchipInterpolator as PC
D = 10.; R = 5.; RH = .98                                     # 지름, 반지름, 허브 반지름
X = np.array([.18, .3, .4, .5, .6, .7, .8, .9, 1.])
def chord(x): return D * PC(X, [.236, .280, .314, .340, .357, .366, .367, .364, .360])(x) * np.sqrt(np.maximum(1 - x ** 7.5, 0))
def thick(x): return D * PC(X, [.0400, .0300, .0252, .0212, .0174, .0137, .0101, .0068, .0040])(x) * np.minimum(1, np.sqrt(np.maximum(1 - x, 0) / .012))
def pitch(x): return D * PC(X, [.90, .97, 1.0, 1.01, 1.0, .97, .92, .85, .76])(x)
def camber(x): return PC(X, [.012, .022, .027, .028, .027, .024, .020, .015, .010])(x)
def skew(x): return np.radians(PC([.18, .32, .45, .6, .75, .88, 1.], [0, 3.2, 4.2, 1.6, -5.2, -14., -25.])(x))      # 가운데 줄이 도는 쪽(+)으로 나갔다가 끝에서 뒤로 눕는다
def rake(x): return -R * (.075 * (x - .18) + .040 * np.maximum(x - .6, 0) ** 2 / .16)                                 # 뒤(-y)로 눕는다
def section(n):
    """앞전 0 → 뒷전 1. (겉을 한 바퀴) xi (m,), 두께 (+흡입면 / -압력면), m = 2n"""
    b = np.linspace(0, math.pi, n + 1); xi = .5 * (1 - np.cos(b)); th = 5 * (.2969 * np.sqrt(xi) - .1260 * xi - .3516 * xi ** 2 + .2843 * xi ** 3 - .1036 * xi ** 4); te = .055 * np.sqrt(np.clip((1 - xi) / .02, 0, 1)) * (xi > .5); th = np.maximum(th, te)
    cam = 4 * xi * (1 - xi); return np.r_[xi, xi[-2:0:-1]], np.r_[th, -th[-2:0:-1]], np.r_[cam, cam[-2:0:-1]], np.r_[np.ones(n + 1), -np.ones(n - 1)]
def blade(nc=72, nr=170, fil=.34):
    xi, th, cam, side = section(nc); m = len(xi); u = np.linspace(0, 1, nr); x0 = (RH - .05) / R
    d = np.r_[np.linspace(0, fil * 1.05, 22)[:-1], fil * 1.05 + (R - RH - fil * 1.05) * (1 - (1 - np.linspace(0, 1, nr - 21)) ** 1.9)]                     # 허브에서 잰 거리: 뿌리와 끝을 촘촘히
    r = np.minimum(RH - .03 + d * (R - RH + .03) / (R - RH), R - 1e-4); x = r / R; c = chord(x); t = thick(x); f = camber(x) * c; P = pitch(x); ph = np.arctan(P / (2 * math.pi * r)); off = np.where(d < fil, fil - np.sqrt(np.maximum(fil ** 2 - (fil - d) ** 2, 0)), 0) * 1.0
    s = (.5 - xi)[None] * c[:, None]; h = th[None] * t[:, None] + cam[None] * f[:, None]                                                                 # s: 앞전 +, h: 흡입면 +
    ds = np.roll(s, -1, 1) - np.roll(s, 1, 1); dh = np.roll(h, -1, 1) - np.roll(h, 1, 1); L = np.hypot(ds, dh) + 1e-9; s = s + dh / L * off[:, None]; h = h - ds / L * off[:, None]     # 필렛: 겉 바깥으로 민다
    sk = skew(x); a = sk[:, None] + (s * np.cos(ph)[:, None] - h * np.sin(ph)[:, None]) / r[:, None]; y = rake(x)[:, None] + (P * sk / (2 * math.pi))[:, None] + s * np.sin(ph)[:, None] + h * np.cos(ph)[:, None]
    V = np.stack([r[:, None] * np.sin(a), y, r[:, None] * np.cos(a)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nr - 1), np.arange(m), indexing='ij'); q = lambda a, b: a * m + b % m; F = np.stack([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], -1).reshape(-1, 4)
    n0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]); mid = V[F].mean(1); k = len(F) // 2; jj = np.tile(np.arange(m), nr - 1); w = (jj > 10) & (jj < nc - 10); F = F if n0[w][:, 1].mean() > 0 else F[:, ::-1]                       # 흡입면은 +y 를 본다
    rr = np.repeat(r[:, None], m, 1); sd = np.repeat(side[None], nr, 0); edge = np.minimum(np.minimum(xi, 1 - xi)[None] * c[:, None], np.repeat((R - r)[:, None], m, 1)); lead = xi[None] * c[:, None]
    uv = np.stack([(s + sd * 7.).ravel(), rr.ravel()], 1); return V, F, uv, dict(edge=edge.ravel(), lead=lead.ravel(), rad=rr.ravel(), side=sd.ravel(), root=np.repeat(d, m))
def revolve(prof, n=360):
    """prof (k,2) = (y, r). 축 = y"""
    p = np.asarray(prof, float); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = np.stack([p[:, 1, None] * np.sin(a), np.repeat(p[:, :1], n, 1), p[:, 1, None] * np.cos(a)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(n), indexing='ij'); q = lambda a, b: a * n + b % n; return V, np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 4)
def rounded(pts, r=.03, k=6):
    """꺾인 자리를 둥글린 단면"""
    p = np.asarray(pts, float); out = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); e = min(r, lu * .45, lv * .45); A, C = b + u / lu * e, b + v / lv * e
        for t in np.linspace(0, 1, k): out.append((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C)
    out.append(p[-1]); return np.array(out)
def hub():
    """허브 몸통 + 볼트 테 + 둥근 캡. (y, r) 배 앞 +y"""
    b = np.linspace(1.55, -1.42, 60); body = np.stack([b, 1.06 - .035 * (b - 1.5) ** 2 / 8.5 - .012 * (1.5 - b)], 1); re = body[-1, 1]
    fl = rounded([(-1.42, re), (-1.47, re - .05), (-1.47, re - .09), (-1.52, re - .09), (-1.52, re - .055), (-1.70, re - .055), (-1.70, .735), (-1.735, .715)], .018, 5)
    t = np.linspace(0, math.pi / 2, 60)[1:]; cap = np.stack([-1.735 - .92 * np.sin(t) ** 1.12, .712 * np.cos(t) ** .82], 1); return np.concatenate([body[:-1], fl, cap])
def bolt_ring(n=15, r=.822, y=-1.70, af=.062, h=.075):
    """육각 볼트 머리와 와셔 (15개: 72도마다 같다)"""
    V = []; F = []; o = 0
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n; c = np.array([r * math.sin(a), y, r * math.cos(a)])
        for rad, m, hh, y0, tw in ((af * 1.75, 28, .014, 0, 0), (af * 1.155, 6, h, -.014, i * 1.7)):
            g = np.linspace(0, 2 * math.pi, m, endpoint=False) + tw; ch = .012 if m == 6 else .003
            rings = [(rad, y0 + .0), (rad, y0 - hh + ch), (rad - ch, y0 - hh), (.0001, y0 - hh)]
            W = np.concatenate([np.stack([c[0] + q * np.sin(g), np.full(m, c[1] + yy), c[2] + q * np.cos(g)], 1) for q, yy in rings]); V.append(W)
            for k in range(3): F += [[o + k * m + j, o + (k + 1) * m + j, o + (k + 1) * m + (j + 1) % m, o + k * m + (j + 1) % m] for j in range(m)]
            o += len(W)
    return np.concatenate(V), np.array(F)
