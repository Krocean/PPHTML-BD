"""번짐: 종이의 올을 타고 먹이 스미는 데 걸리는 시간의 지도. 올 위에서는 빠르고 빈 자리에서는 더디다(빛의 길처럼 푼다).
  inner() 고리 안쪽 테두리 → 가운데,  outer() 고리 안쪽 테두리 → 바깥. 자리는 고리 안쪽 반지름을 1 로 잰 값"""
import os, math, numpy as np, numba as nb, cv2
D = os.path.dirname(os.path.abspath(__file__)); _m = {}
@nb.njit(cache=True, fastmath=True)
def sweep(T, F, fix, n):
    """아이코날 방정식 |grad T| = F 를 네 방향으로 쓸어 가며 푼다"""
    h, w = T.shape
    for it in range(n):
        for d in range(4):
            ys = range(h) if d & 1 else range(h - 1, -1, -1); xs = range(w) if d & 2 else range(w - 1, -1, -1)
            for i in ys:
                for j in xs:
                    if fix[i, j]: continue
                    a = min(T[i, j - 1] if j > 0 else 1e9, T[i, j + 1] if j < w - 1 else 1e9); b = min(T[i - 1, j] if i > 0 else 1e9, T[i + 1, j] if i < h - 1 else 1e9); f = F[i, j]
                    t = min(a, b) + f if abs(a - b) >= f else .5 * (a + b + math.sqrt(2 * f * f - (a - b) ** 2))
                    if t < T[i, j]: T[i, j] = t
    return T
def fibres(h, w, px, n, L, seed, turn=.5):
    """닥 섬유: 굽이치는 가는 올 (0..1). px = 1 이 몇 px 인지, L = 길이의 범위"""
    g = np.random.default_rng(seed); A = np.zeros((h, w), np.uint8)
    for i in range(n):
        k = 22; a = g.uniform(0, 2 * np.pi) + np.cumsum(g.normal(0, .16, k)) + g.normal(0, turn) * np.linspace(0, 1, k); p = g.uniform(0, 1, 2) * [w, h] + np.cumsum(np.stack([np.cos(a), np.sin(a)], 1) * g.uniform(*L) * px / k, 0); cv2.polylines(A, [np.round(p * 16).astype(np.int32)], False, int(g.uniform(60, 255)), 1 + (g.random() < .25), cv2.LINE_AA, 4)
    return cv2.GaussianBlur(A.astype(np.float32) / 255, (0, 0), .7)
def cloud(h, w, c, seed, oct=5):
    g = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.; t = 0
    for k in range(oct): o += a * cv2.resize(g.random((max(int(h / c * 2 ** k), 2), max(int(w / c * 2 ** k), 2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .55
    return o / t - .5
def _make(kind):
    f = os.path.join(D, f'bleed-{kind}.npy')
    if os.path.exists(f) and not os.environ.get('REBLEED'): return np.load(f)
    if kind == 'inner': px, h, w, n, L = 520, 1064, 1064, 5200, (.05, .42)
    else: px, h, w, n, L = 170, 1088, 1904, 15000, (.10, .95)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = (x + .5 - w / 2) / px; y = (y + .5 - h / 2) / px; r = np.hypot(x, y); a = np.arctan2(y, x); q = fibres(h, w, px, n, L, 5 if kind == 'inner' else 9); c = cloud(h, w, px * .55, 3); s = .42 + 2.3 * q ** 1.2 + 1.1 * c; s = np.maximum(s, .12) * (1 + .22 * np.sin(-a) + .12 * np.sin(3 * a + 1.) + .08 * np.sin(7 * a + 2.)); fix = r >= 1 if kind == 'inner' else r <= 1.; T = np.where(fix, 0, 1e9).astype(np.float64); T = sweep(T, (1 / (s * px)).astype(np.float64), fix, 5); T = (T / np.percentile(T[~fix], 99.7)).astype(np.float32); np.save(f, T.astype(np.float16)); return T
def at(kind, x, y, r):
    """화면 점의 스미는 시간(0..1). x, y 는 고리 가운데에서 잰 px, r 은 고리 안쪽 반지름 px"""
    if kind not in _m: _m[kind] = _make(kind).astype(np.float32)
    T = _m[kind]; h, w = T.shape; px = 520 if kind == 'inner' else 170; return cv2.remap(T, (x / r * px + w / 2 - .5).astype(np.float32), (y / r * px + h / 2 - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
if __name__ == '__main__':
    import time; os.environ['REBLEED'] = '1'; t = time.time(); A, B = _make('inner'), _make('outer'); print(A.shape, B.shape, round(time.time() - t, 1), 's'); cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/t12-t-bleed.jpg', np.concatenate([cv2.resize(np.float32(A) * 255, (540, 540)), cv2.resize(np.float32(B).clip(0, 1) * 255, (945, 540))], 1))
