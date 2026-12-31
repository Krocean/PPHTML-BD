"""앞뒤를 가리는 움직임 흐림. smear(rgb, m, amount, a=, z=): 빠른 것이 느린 것 앞을 지나면 지나간 만큼만 덮고, 제자리에 선 앞의 것에는 뒤의 움직임이 묻지 않는다.
film.py 의 T.smear 와 인자가 같다(z 는 use() 가 post 를 부를 때 받아 둔다)"""
import numpy as np, cv2, numba as nb, math
@nb.njit(cache=True, fastmath=True, parallel=True)
def _go(q, v, d, z, step, nmax, out):
    h, w, c = q.shape
    for y in nb.prange(h):
        s = np.zeros(c, np.float32)
        for x in range(w):
            dx, dy = d[y, x, 0], d[y, x, 1]; ld = math.sqrt(dx * dx + dy * dy)
            if ld < .7:
                for k in range(c): out[y, x, k] = q[y, x, k]
                continue
            n = min(nmax, int(ld / step) + 2) | 1; lp = math.sqrt(v[y, x, 0] ** 2 + v[y, x, 1] ** 2); own = lp >= .5 * ld; zp = z[y, x]; s[:] = 0.
            for i in range(n):
                f = (i + .5) / n - .5; X = min(max(x + dx * f, 0.), w - 1.001); Y = min(max(y + dy * f, 0.), h - 1.001); j, e = int(Y + .5), int(X + .5); zi = z[j, e]; li = math.sqrt(v[j, e, 0] ** 2 + v[j, e, 1] ** 2)
                ok = not (zi < zp * .97 and li < .5 * lp) if own else (li >= 1.7 * ld * abs(f) and li > 2. * lp and zi <= zp * 1.02)
                if ok:
                    j, e = int(Y), int(X); b, a = Y - j, X - e
                    for k in range(c): s[k] += (q[j, e, k] * (1 - a) + q[j, e + 1, k] * a) * (1 - b) + (q[j + 1, e, k] * (1 - a) + q[j + 1, e + 1, k] * a) * b
                else:
                    for k in range(c): s[k] += q[y, x, k]
            for k in range(c): out[y, x, k] = s[k] / n
def _reach(v, L, s):
    """칸(s px)마다, 나에게까지 닿는 가장 센 움직임"""
    h, w = L.shape; H, W = -(-h // s), -(-w // s); p = ((0, H * s - h), (0, W * s - w)); t = np.pad(L, p, 'edge').reshape(H, s, W, s).swapaxes(1, 2).reshape(H, W, -1); k = t.argmax(2); u = np.pad(v, (*p, (0, 0)), 'edge').reshape(H, s, W, s, 2).swapaxes(1, 2).reshape(H, W, -1, 2); g = np.take_along_axis(u, k[..., None, None], 2)[:, :, 0].copy(); r = np.take_along_axis(t, k[..., None], 2)[..., 0] / 2 / s
    for _ in range(int(math.ceil(r.max())) + 1):
        R, G = r.copy(), g.copy(); P = np.pad(r, 1, 'constant', constant_values=-1e3); Q = np.pad(g, ((1, 1), (1, 1), (0, 0)))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if a or b: c = P[1 + a:1 + a + H, 1 + b:1 + b + W] - math.hypot(a, b); up = c > R; R[up] = c[up]; G[up] = Q[1 + a:1 + a + H, 1 + b:1 + b + W][up]
        if np.array_equal(R, r): break
        r, g = R, G
    return cv2.resize(g.astype(np.float32), (W * s, H * s), interpolation=cv2.INTER_LINEAR)[:h, :w]
Z = [None]
def smear(rgb, m, amount, taps=9, a=None, z=None, most=.075):
    h, w = rgb.shape[:2]; v = (m * amount).astype(np.float32); L = np.hypot(v[..., 0], v[..., 1])
    if L.max() < .7: return rgb if a is None else (rgb, a)
    z = Z[0] if z is None else z; z = np.zeros((h, w), 'f4') if z is None or z.shape != (h, w) else z.astype(np.float32); u = np.dstack([cv2.medianBlur(v[..., i].copy(), 5) for i in (0, 1)]); e = np.hypot(*np.moveaxis(v - u, 2, 0)); odd = (e > .35 * np.maximum(L, np.hypot(u[..., 0], u[..., 1]))) & (np.abs(z - cv2.medianBlur(z, 5)) < .08 * z)
    v = np.where(odd[..., None], u, v); L = np.hypot(v[..., 0], v[..., 1]); k = np.minimum(1, most * w / np.maximum(L, 1e-3)); v = v * k[..., None]; L = L * k; far = _reach(v, L, max(2, round(w / 200))); own = L >= .5 * np.hypot(far[..., 0], far[..., 1]); d = np.where(own[..., None], cv2.blur(v, (3, 3)), far).astype(np.float32); q = np.ascontiguousarray(rgb if a is None else np.dstack([rgb, a])).astype(np.float32); o = np.empty_like(q); _go(q, v, d, z, 1.5 if w < 900 else 2.5, 45, o); return o if a is None else (o[..., :3], o[..., 3])
def use(shots, T):
    """T = film.T"""
    T.smear = smear
    for s in shots.values(): s['post'] = (lambda q: lambda S, L, t: (Z.__setitem__(0, L['z']), q(S, L, t))[1])(s['post'])
    return shots
