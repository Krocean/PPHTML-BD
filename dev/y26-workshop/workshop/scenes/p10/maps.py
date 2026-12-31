"""10장의 땅: 바람에 빗겨진 억새밭(결 그림)과 밟아 다진 흙마당(발자국). 한 번 계산해서 저장해 둔다."""
import os, math, numpy as np, numba as nb, cv2
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
X0, X1, Y0, Y1, PPM = -36., 28., -23., 23., 56                      # 밭의 범위(m), 1 m 의 px
SOIL, SPM = 11.8, 88                                                # 흙마당 그림의 반폭(m), 1 m 의 px
G = (math.cos(.85), math.sin(.85))                                # 먼 데서 부는 바람
def flow(x, y):
    """바람의 방향: 고리 둘레에서는 춤을 따라 시계 방향으로 휘돌고, 멀리서는 한쪽으로 분다"""
    r = np.hypot(x, y) + 1e-6; k = np.clip((r - 12) / 22, 0, 1); k = k * k * (3 - 2 * k); s = np.arctan2(y, x) - math.pi / 2 + .42; dx = np.cos(s) * (1 - k) + G[0] * k + .16 * np.sin(.55 * y + .3 * x); dy = np.sin(s) * (1 - k) + G[1] * k + .16 * np.sin(.47 * x - .2 * y + 1.); q = np.hypot(dx, dy); return dx / q, dy / q
def edge(th): return 8.95 + .24 * np.sin(3 * th + .6) + .20 * np.sin(7 * th + 2.) + .16 * np.sin(13 * th + 1.) + .10 * np.sin(29 * th + 4.)
@nb.njit(parallel=True, fastmath=True, cache=True)
def _lic(n, u, v, L):
    h, w = n.shape; o = np.zeros((h, w), np.float32)
    for j in nb.prange(h):
        for i in range(w):
            s = n[j, i]; c = 1.
            for sg in (-1., 1.):
                x = float(i); y = float(j)
                for k in range(L):
                    a = min(max(int(x + .5), 0), w - 1); b = min(max(int(y + .5), 0), h - 1); x += sg * u[b, a]; y += sg * v[b, a]
                    if x < 0 or y < 0 or x > w - 1 or y > h - 1: break
                    g = 1. - k / L; s += g * n[int(y + .5), int(x + .5)]; c += g
            o[j, i] = s / c
    return o
def _norm(a, s=2.2): a = (a - a.mean()) / (a.std() * s); return np.clip(a * .5 + .5, 0, 1).astype(np.float32)
def grass():
    """(h,w) 결: 잎이 바람에 빗겨진 줄. 행 0 = 아래(y0)"""
    f = os.path.join(HERE, 'grass.jpg')
    if os.path.exists(f): return cv2.imread(f, 0).astype(np.float32) / 255
    w, h = int((X1 - X0) * PPM), int((Y1 - Y0) * PPM); y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = flow(X0 + (x + .5) / PPM, Y0 + (y + .5) / PPM); u, v = u.astype(np.float32), v.astype(np.float32); rg = np.random.default_rng(3); n = rg.random((h, w), np.float32)
    a = _norm(_lic(n, u, v, 26)); m = cv2.resize(rg.random((h // 5, w // 5), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); b = _norm(_lic(m, u, v, 46)); c = _norm(cv2.GaussianBlur(cv2.resize(rg.random((h // 30, w // 30), np.float32), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 14)); o = np.clip(.46 * a + .40 * b + .22 * c - .04, 0, 1); cv2.imwrite(f, (o * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); return grass()
def soil(R):
    """흙마당 (n,n,2): 높이, 밝기. 가운데 = 고리 가운데, 행 0 = 아래"""
    f = os.path.join(HERE, 'soil.png')
    if os.path.exists(f): a = cv2.imread(f, cv2.IMREAD_UNCHANGED); return a[..., :2].astype(np.float32) / 255
    n = int(2 * SOIL * SPM); rg = np.random.default_rng(12); N = lambda s: ndi.zoom(rg.standard_normal((int(n / s) + 4,) * 2).astype(np.float32), s * 1.02, order=3)[:n, :n]; nz = lambda s: (lambda a: a / a.std())(N(s)); y, x = np.mgrid[0:n, 0:n].astype(np.float32); X = (x + .5) / SPM - SOIL; Yy = (y + .5) / SPM - SOIL; r = np.hypot(X, Yy)
    h = .05 * nz(90) + .05 * nz(34) + .055 * nz(11) + .05 * nz(4) + .035 * nz(1.6); alb = .5 + .030 * nz(130) + .022 * nz(40) + .020 * nz(12) + .020 * nz(3)
    foot = np.zeros((n, n), np.float32); rim = np.zeros((n, n), np.float32)
    def step(px, py, a, L=.25, W=.092, d=1.):                       # 발자국 하나: 앞꿈치와 뒤꿈치
        c, s = math.cos(a), math.sin(a); q = int(.30 * SPM); cx, cy = (px + SOIL) * SPM, (py + SOIL) * SPM; i0, j0 = int(cx) - q, int(cy) - q
        if i0 < 0 or j0 < 0 or i0 + 2 * q >= n or j0 + 2 * q >= n: return
        v, u = np.mgrid[0:2 * q, 0:2 * q].astype(np.float32); u = (u + i0 + .5 - cx) / SPM; v = (v + j0 + .5 - cy) / SPM; p = u * c + v * s; t = -u * s + v * c; k = np.minimum(np.hypot((p - .045) / (L * .33), t / (W * .52)), np.hypot((p + .078) / (L * .20), t / (W * .40))); m = np.clip((1.12 - k) / .30, 0, 1); e = np.exp(-((k - 1.28) / .20) ** 2); S = (slice(j0, j0 + 2 * q), slice(i0, i0 + 2 * q)); foot[S] = np.maximum(foot[S] * (1 - .55 * m), m * d); rim[S] = np.maximum(rim[S] * (1 - m), e * d * .6)
    for _ in range(5200): a = rg.uniform(0, 2 * math.pi); q = R + rg.normal(-.05, .30); step(q * math.cos(a), q * math.sin(a), a - math.pi / 2 + rg.normal(0, .30), d=rg.uniform(.35, 1.))
    for _ in range(520): q = R * rg.uniform(.12, 1.) ** .6 * 1.1; a = rg.uniform(0, 2 * math.pi); b = rg.uniform(0, 2 * math.pi); [step(q * math.cos(a) + .34 * i * math.cos(b) + (.09 if i % 2 else -.09) * -math.sin(b), q * math.sin(a) + .34 * i * math.sin(b) + (.09 if i % 2 else -.09) * math.cos(b), b + rg.normal(0, .08), d=rg.uniform(.2, .55)) for i in range(rg.integers(2, 7))]
    for i in range(34):                                             # '나'가 걸어 들어온 발자국 한 줄 (왼쪽 아래에서 가운데로)
        q = .75 + i * .36; a = 3.95 + .16 * math.sin(q * .5); step(q * math.cos(a) + (.085 if i % 2 else -.085) * math.sin(a), q * math.sin(a) - (.085 if i % 2 else -.085) * math.cos(a), a + math.pi, .29, .105, 1.35)
    th = np.arctan2(Yy, X); arcs = _norm(ndi.map_coordinates(rg.standard_normal((460, 400)).astype(np.float32), [np.clip(r * 34, 0, 459), (th / (2 * math.pi) % 1) * 399], order=1, mode='wrap')) - .5; tr = np.exp(-(np.abs(r - R + .05) / np.where(r < R, 1.25, .75)) ** 2.4)
    h = .75 * h + (tr * .75 + .22 * np.clip(r / R, 0, 1)) * .10 * arcs - .10 * tr - .34 * foot + .20 * rim; alb = alb + tr * .10 + (tr * .8 + .45 * np.clip(r / R, 0, 1)) * .11 * arcs - .15 * foot + .11 * rim - .10 * np.clip((r - 9.2) / 1.6, 0, 1) + .05 * np.exp(-(r / 2.2) ** 2)
    peb = np.zeros((n, n), np.float32)
    for _ in range(2600): q = 11 * math.sqrt(rg.random()); a = rg.uniform(0, 6.28); cv2.circle(peb, (int((q * math.cos(a) + SOIL) * SPM), int((q * math.sin(a) + SOIL) * SPM)), int(rg.integers(1, 4)), float(rg.uniform(.4, 1.)), -1, cv2.LINE_AA)
    peb = cv2.GaussianBlur(peb, (0, 0), .9); h += .20 * peb; alb += .16 * peb; o = np.stack([np.clip(h * .5 + .5, 0, 1), np.clip(alb, 0, 1), 0 * h], -1); cv2.imwrite(f, (o * 255).round().astype(np.uint8)); return soil(R)
if __name__ == '__main__':
    import time; t = time.time(); g = grass(); print(g.shape, time.time() - t); t = time.time(); s = soil(7.4); print(s.shape, time.time() - t)
