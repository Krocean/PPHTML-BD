"""tween: 드문드문 그린 장(열쇠 그림)을 정확한 움직임(Cycles 의 Vector 층)으로 이어 60fps 로 만든다. 부르는 쪽은 film.py
열쇠 그림 k = dict(rgb (h,w,3) 선형, z (h,w), m (h,w,4) = 지금-앞, 뒤-지금 (px, y 아래로 +), a (h,w) 선택)"""
import numpy as np, numba as nb, cv2, math
@nb.njit(cache=True, fastmath=True)
def _far(z, thr):
    """더 가까운 물체와 맞닿은 먼 쪽의 점(색이 섞여 있다)은 쓰지 않는다"""
    h, w = z.shape; o = np.zeros((h, w), np.uint8)
    for i in range(h):
        for j in range(w):
            m = 1e9
            for a in range(max(0, i - 1), min(h, i + 2)):
                for b in range(max(0, j - 1), min(w, j + 2)): m = min(m, z[a, b])
            if z[i, j] > m * (1 + 2 * thr) + .05: o[i, j] = 1
    return o
@nb.njit(cache=True, fastmath=True)
def _raster(px, py, z, su, sv, zb, thr, far):
    """그림의 점 격자를 옮긴 자리(px,py)에 그물로 펴서, 새 화면의 점마다 원래 그림의 어느 자리인지(su,sv)를 구한다"""
    h, w = z.shape; e = 1e-3
    for i in range(h - 1):
        for j in range(w - 1):
            z0, z1, z2, z3 = z[i, j], z[i, j + 1], z[i + 1, j], z[i + 1, j + 1]; lo = min(min(z0, z1), min(z2, z3)); hi = max(max(z0, z1), max(z2, z3)); x0, y0 = px[i, j], py[i, j]; x1, y1 = px[i, j + 1], py[i, j + 1]; x2, y2 = px[i + 1, j], py[i + 1, j]; x3, y3 = px[i + 1, j + 1], py[i + 1, j + 1]
            if hi > lo * (1 + thr) + .02 or max(abs(x1 - x0), abs(x2 - x0), abs(x3 - x0), abs(y1 - y0), abs(y2 - y0), abs(y3 - y0)) > 9. or far[i, j] or far[i, j + 1] or far[i + 1, j] or far[i + 1, j + 1]:
                for q in range(4):                                    # 끊긴 자리: 점마다 제 몫의 반 칸만 옮긴다
                    a, b = i + (q >> 1), j + (q & 1)
                    if far[a, b]: continue
                    X, Y, Z = px[a, b], py[a, b], z[a, b]; xa, xb = (X - .5 - e, X + e) if q & 1 else (X - e, X + .5 + e); ya, yb = (Y - .5 - e, Y + e) if q >> 1 else (Y - e, Y + .5 + e)
                    for y in range(max(0, int(math.ceil(ya))), min(h - 1, int(math.floor(yb))) + 1):
                        for x in range(max(0, int(math.ceil(xa))), min(w - 1, int(math.floor(xb))) + 1):
                            if Z < zb[y, x]: zb[y, x] = Z; su[y, x] = b; sv[y, x] = a
                continue
            for q in range(2):
                if q == 0: ax, ay, bx, by, cx, cy, au, av, bu, bv, cu, cv = x0, y0, x1, y1, x2, y2, 0., 0., 1., 0., 0., 1.
                else: ax, ay, bx, by, cx, cy, au, av, bu, bv, cu, cv = x3, y3, x2, y2, x1, y1, 1., 1., 0., 1., 1., 0.
                d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                if d <= 1e-6: continue
                mx, Mx = max(0, int(math.ceil(min(ax, min(bx, cx)) - e))), min(w - 1, int(math.floor(max(ax, max(bx, cx)) + e))); my, My = max(0, int(math.ceil(min(ay, min(by, cy)) - e))), min(h - 1, int(math.floor(max(ay, max(by, cy)) + e))); inv = 1. / d
                for y in range(my, My + 1):
                    for x in range(mx, Mx + 1):
                        s = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) * inv; t = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) * inv
                        if s < -e or t < -e or s + t > 1 + e: continue
                        if lo < zb[y, x]: zb[y, x] = lo; su[y, x] = j + au + s * (bu - au) + t * (cu - au); sv[y, x] = i + av + s * (bv - av) + t * (cv - av)
@nb.njit(cache=True, fastmath=True)
def _edge(z, m, thr):
    """물체 가장자리의 점은 움직임 값이 뒤쪽과 섞여 있다: 같은 물체 안쪽 점의 움직임으로 바꾼다.
    털·철망처럼 한두 점 너비라 안쪽이 없는 것은, 섞인 값이 '뒤쪽'과 '가까운 물체 안쪽'의 사이에 있으면 그 물체의 움직임으로 본다(칸을 점점 크게 잡아 가장 가까운 안쪽 점을 찾는다)"""
    h, w = z.shape; E = np.zeros((h, w), np.uint8); o = m.copy(); V = 6; Hh, Ww = h // 2 + 2, w // 2 + 2; zn = np.full((V, Hh, Ww), 1e9, np.float32); zf = np.full((V, Hh, Ww), -1., np.float32); pn = np.zeros((V, Hh, Ww), np.int32); pf = np.zeros((V, Hh, Ww), np.int32)
    for i in range(h):
        for j in range(w):
            a, b = 1e9, 0.
            for y in range(max(0, i - 1), min(h, i + 2)):
                for x in range(max(0, j - 1), min(w, j + 2)): a = min(a, z[y, x]); b = max(b, z[y, x])
            if b > a * (1 + 1.5 * thr) + .03: E[i, j] = 1
            else:
                for v in range(V):
                    y, x = i >> (v + 1), j >> (v + 1)
                    if z[i, j] < zn[v, y, x]: zn[v, y, x] = z[i, j]; pn[v, y, x] = i * w + j
                    if z[i, j] > zf[v, y, x]: zf[v, y, x] = z[i, j]; pf[v, y, x] = i * w + j
    for i in range(h):
        for j in range(w):
            if not E[i, j]: continue
            best = 1e9; by = bx = -1; Z = z[i, j]
            for y in range(max(0, i - 3), min(h, i + 4)):
                for x in range(max(0, j - 3), min(w, j + 4)):
                    if E[y, x] or abs(z[y, x] - Z) > Z * thr * 1.5 + .05: continue
                    d = (y - i) ** 2 + (x - j) ** 2
                    if d < best: best = d; by = y; bx = x
            if by >= 0: o[i, j] = m[by, bx]; continue
            gy = gx = -1
            for v in range(1, V):
                best = 1e9; cy, cx = i >> (v + 1), j >> (v + 1)
                for y in range(max(0, cy - 1), min((h - 1 >> (v + 1)) + 1, cy + 2)):
                    for x in range(max(0, cx - 1), min((w - 1 >> (v + 1)) + 1, cx + 2)):
                        if zf[v, y, x] < Z * 1.3 + .1: continue
                        p = pf[v, y, x]; d = (p // w - i) ** 2 + (p % w - j) ** 2
                        if d < best: best = d; gy = p // w; gx = p % w
                if gy >= 0: break
            for v in range(1, V):
                best = 1e9; cy, cx = i >> (v + 1), j >> (v + 1)
                for y in range(max(0, cy - 1), min((h - 1 >> (v + 1)) + 1, cy + 2)):
                    for x in range(max(0, cx - 1), min((w - 1 >> (v + 1)) + 1, cx + 2)):
                        if abs(zn[v, y, x] - Z) > Z * .15 + .05: continue
                        p = pn[v, y, x]; d = (p // w - i) ** 2 + (p % w - j) ** 2
                        if d < best: best = d; by = p // w; bx = p % w
                if by >= 0: break
            if by < 0 or gy < 0: continue
            l2 = 0.; dt = 0.; rr = 0.
            for c in range(4): q = m[by, bx, c] - m[gy, gx, c]; e = m[i, j, c] - m[gy, gx, c]; l2 += q * q; dt += q * e; rr += e * e
            if l2 < 1.: continue
            t = dt / l2
            if t > .02 and t < 1.6 and rr - t * dt < (.25 * math.sqrt(l2) + 1.5) ** 2:
                for c in range(4): o[i, j, c] = m[by, bx, c]
    return o
def path(k, a):
    """열쇠 그림에서 a(-1..1) 만큼 앞뒤로 간 움직임 (h,w,2): 앞·지금·뒤 세 자리를 지나는 곡선"""
    p, n = k['m'][..., :2], k['m'][..., 2:]; return (n + p) * (a * .5) + (n - p) * (a * a * .5)
_c = lambda x: np.log2(1 + 4 * np.maximum(x, 0)) / 14; _i = lambda x: (np.exp2(14 * x) - 1) / 4                # 로그로 눌러 섞는다: 반짝임이 튀지 않는다
def _rim(su, sv, w, h):
    """그림의 가장자리로 갈수록 0: 다가가거나 물러날 때 이웃 그림의 네모 테두리가 보이지 않게"""
    q = np.clip(np.minimum(np.minimum(su, w - 1 - su), np.minimum(sv, h - 1 - sv)) / (.09 * w), 0, 1); return (q * q * (3 - 2 * q) * .998 + .002).astype(np.float32)
def warp(k, a, thr=.03):
    """열쇠 그림을 a 만큼 옮긴 그림: rgb, z(빈 곳 1e9), 그 점의 움직임 m, a"""
    h, w = k['z'].shape
    if abs(a) < 1e-6: return dict(rgb=k['rgb'], z=k['z'], m=k['m'], a=k.get('a'), e=1.)
    f = path(k, a); y, x = np.mgrid[0:h, 0:w].astype(np.float32); su = np.zeros((h, w), np.float32); sv = su.copy(); zb = np.full((h, w), 1e9, np.float32); _raster(x + f[..., 0], y + f[..., 1], k['z'], su, sv, zb, thr, _far(k['z'], thr)); hole = zb > 9e8
    c = np.clip(cv2.remap(k['c'] if 'c' in k else _c(k['rgb']), su, sv, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1); c[hole] = 0; m = cv2.remap(k['m'], su, sv, cv2.INTER_NEAREST); r = dict(rgb=c, z=zb, m=m, packed=True, e=_rim(su, sv, w, h))
    if k.get('a') is not None: r['a'] = np.where(hole, 0, cv2.remap(k['a'], su, sv, cv2.INTER_LINEAR))
    return r
def _drift(za, zb):
    """두 열쇠 사이에 카메라가 다가가거나 돌아서 생긴 깊이의 차이 za - zb = d + za (p x + q y + s). 움직이지 않는 것들이 다수라고 보고 튼튼하게 맞춘다"""
    h, w = za.shape; n = max(1, int(math.sqrt(h * w / 7000))); Y, X = np.mgrid[0:h:n, 0:w:n]; a, b = za[::n, ::n].astype(np.float64), zb[::n, ::n].astype(np.float64); ok = (a < 9e8) & (b < 9e8) & (a > 1e-3) & (np.abs(a - b) < .6 * a)
    if ok.sum() < 150: return None
    a, b = a[ok], b[ok]; X, Y = X[ok] / w - .5, Y[ok] / h - .5; M = np.stack([1 / a, X, Y, np.ones_like(a)], 1); y = (a - b) / a; k = np.ones(len(a))
    for _ in range(12): q = np.linalg.lstsq(M * k[:, None], y * k, rcond=1e-9)[0]; r = np.abs(y - M @ q); k = 1 / np.sqrt(np.maximum(r, .002))
    return q if np.median(r) < .04 else None
def _fill(no, c, z, m, al=None):
    """둘 다 못 본 곳(가까운 것이 비켜난 자리, 털 사이의 점들): 둘레에 보이는 것 가운데 먼 쪽의 빛·깊이·움직임·덮는 정도로 함께 메운다. 깊이를 끝없이 멀다고 두면 안개가 그 점들을 까맣게 칠한다"""
    ok = (~no).astype(np.float32); zc = np.where(no, 0, np.minimum(z, 1e5)).astype(np.float32); far = cv2.dilate(zc, np.ones((9, 9), np.uint8)); W = ok * ((zc / np.maximum(far, 1e-3)) ** 4 + 1e-3)
    Q = np.dstack([c, zc[..., None], np.where(no[..., None], 0, m), *([] if al is None else [al[..., None]])]).astype(np.float32) * W[..., None]; q, r, n, P = Q, W, ok, []
    while min(q.shape[:2]) > 4 and len(P) < 9: P.append((q, r, n)); q, r, n = cv2.pyrDown(q), cv2.pyrDown(r), cv2.pyrDown(n)
    cur = q / np.maximum(r, 1e-9)[..., None]
    for q, r, n in reversed(P): cur = cv2.pyrUp(cur, dstsize=(q.shape[1], q.shape[0])); e = np.clip(n * 1.6, 0, 1)[..., None]; cur = np.where(n[..., None] > 1e-3, q / np.maximum(r, 1e-9)[..., None] * e + cur * (1 - e), cur)
    g = lambda a, b: np.where(no if a.ndim == 2 else no[..., None], b, a).astype(np.float32)
    return g(c, cur[..., :3]), g(z, cur[..., 3]), g(m, cur[..., 4:8]), None if al is None else np.clip(g(al, cur[..., 8]), 0, 1)
def between(A, B, u, thr=.03):
    """A(앞 열쇠)와 B(뒤 열쇠) 사이 u 0..1 의 그림"""
    if u < 1e-6: return dict(A, m=A['m'])
    if u > 1 - 1e-6: return dict(B, m=B['m'])
    for k in (A, B):
        if 'c' not in k: k['c'] = _c(k['rgb'])
    a, b = warp(A, u, thr), warp(B, u - 1, thr); za, zb = a['z'], b['z']; q = _drift(za, zb)
    if q is not None:                                                # 둘 다 '지금'의 깊이로 옮겨 놓고 앞뒤를 가린다(그러지 않으면 빠르게 다가갈 때 이웃 그림이 네모나게 튀어나온다)
        h, w = za.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); s = np.clip(q[1] * (x / w - .5) + q[2] * (y / h - .5) + q[3], -.6, .6).astype(np.float32); da = q[0] + za * s; full = (zb + q[0]) / (1 - s); za = np.where(za < 9e8, np.maximum(za - u * da, 1e-3), za).astype(np.float32); zb = np.where(zb < 9e8, np.maximum(zb + (1 - u) * (full - zb), 1e-3), zb).astype(np.float32)
    both = (za < 9e8) & (zb < 9e8); wa = np.where(both, a['e'], za < 9e8) * (1 - u); wb = np.where(both, b['e'], zb < 9e8) * u; near = .06; wa = np.where((zb < 9e8) & (za > zb * (1 + near) + .05), 0, wa); wb = np.where((za < 9e8) & (zb > za * (1 + near) + .05), 0, wb)
    # 거울처럼 비친 것, 새로 드러난 것: 두 그림이 많이 다르면 가까운 때의 것을 더 믿는다
    d = np.abs(a['rgb'] - b['rgb']).max(2); s = np.clip(cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.5) / .10 - .35, 0, 1); g = 1 + 5 * s; mx = np.maximum(wa, wb); no = mx < 1e-9; mx = np.maximum(mx, 1e-9); ka, kb = np.power(np.maximum(wa, 0) / mx, g), np.power(np.maximum(wb, 0) / mx, g); t = np.maximum(ka + kb, 1e-9); wa, wb = (ka / t).astype(np.float32), (kb / t).astype(np.float32)
    c = a['rgb'] * wa[..., None] + b['rgb'] * wb[..., None]; z = np.where(wa >= wb, za, zb); m = np.where((wa >= wb)[..., None], a['m'], b['m']); al = None
    if A.get('a') is not None: al = (a['a'] * wa + b['a'] * wb).astype(np.float32)
    if no.any(): c, z, m, al = _fill(no, c, z, m, al)
    r = dict(rgb=_i(np.clip(c, 0, 1)).astype(np.float32), z=z.astype(np.float32), m=m.astype(np.float32))
    if al is not None: r['a'] = al
    return r
def steady(K, i, reach=2, thr=.03):
    """열쇠 그림 i 의 잡음을 이웃 열쇠들로 눌러 준다(움직임을 따라 겹쳐 평균). 이웃 하나 건너는 앞뒤 움직임만 알기에 한 칸씩 간다"""
    k = K[i]; c = _c(k['rgb']); lo = cv2.erode(c, np.ones((3, 3))); hi = cv2.dilate(c, np.ones((3, 3))); mu = cv2.GaussianBlur(c, (0, 0), 1.6); sd = np.sqrt(np.maximum(cv2.GaussianBlur(c * c, (0, 0), 1.6) - mu * mu, 0)) + .006; S, W = c.copy(), np.ones(c.shape[:2], np.float32)
    for d in (-1, 1):
        j = i + d
        if not 0 <= j < len(K) or K[j] is None: continue
        r = warp(dict(K[j], c=_c(K[j]['rgb'])), -d, thr); ok = (r['z'] < 9e8) & (np.abs(r['z'] - k['z']) < k['z'] * .04 + .03); x = np.clip(r['rgb'], mu - 1.6 * sd, mu + 1.6 * sd); w = ok * .85; S += x * w[..., None]; W += w
    return dict(k, rgb=_i(np.clip(S / W[..., None], 0, 1)).astype(np.float32))
@nb.njit(cache=True, fastmath=True, parallel=True)
def _recon(C, V, N, Z, O):
    """움직임 흐림(McGuire 2012 의 거르개): 점마다 둘레에서 가장 빠른 움직임 N 을 따라 더듬어, 앞에서 번진 것·뒤에 가려진 것·함께 번진 것을 가려 섞는다. V, N 은 셔터가 열린 동안의 움직임의 반(px)"""
    h, w, q = C.shape
    for y in nb.prange(h):
        for x in range(w):
            nx, ny = N[y, x, 0], N[y, x, 1]; R = math.sqrt(nx * nx + ny * ny)
            if R < .35:
                for c in range(q): O[y, x, c] = C[y, x, c]
                continue
            vx = math.sqrt(V[y, x, 0] ** 2 + V[y, x, 1] ** 2); zx = Z[y, x]; ext = .03 * zx + .02; S = int(min(61, max(4, math.ceil(2 * R / (1.5 if R < 12 else 2.1)))))
            g = 52.9829189 * ((.06711056 * x + .00583715 * y) % 1.); jit = ((g % 1.) - .5) * (.0 if R < 3 else .9); W = 1. / max(vx, .7) * (2. * R / S) * .5 + 1e-4; r0 = C[y, x, 0] * W; r1 = C[y, x, 1] * W; r2 = C[y, x, 2] * W; r3 = C[y, x, 3] * W
            for i in range(S):
                t = -1. + 2. * (i + .5 + jit) / S; X = x + nx * t; Y = y + ny * t
                if X < 0: X = 0.
                if Y < 0: Y = 0.
                if X > w - 1.001: X = w - 1.001
                if Y > h - 1.001: Y = h - 1.001
                ix, iy = int(X), int(Y); fx, fy = X - ix, Y - iy; px, py = ix + (1 if fx > .5 else 0), iy + (1 if fy > .5 else 0); zy = Z[py, px]; vy = math.sqrt(V[py, px, 0] ** 2 + V[py, px, 1] ** 2); d = abs(t) * R
                f = min(1., max(0., 1. - (zy - zx) / ext)); b = min(1., max(0., 1. - (zx - zy) / ext)); ey, ex = max(vy, .5), max(vx, .5)
                a = f * max(0., 1. - d / ey) + b * max(0., 1. - d / ex); u = min(1., max(0., (d - .95 * ey) / (.1 * ey))); e = min(1., max(0., (d - .95 * ex) / (.1 * ex))); a += 2. * (1. - u * u * (3 - 2 * u)) * (1. - e * e * (3 - 2 * e))
                if a <= 0.: continue
                k0, k1, k2, k3 = (1 - fx) * (1 - fy) * a, fx * (1 - fy) * a, (1 - fx) * fy * a, fx * fy * a; W += a
                r0 += C[iy, ix, 0] * k0 + C[iy, ix + 1, 0] * k1 + C[iy + 1, ix, 0] * k2 + C[iy + 1, ix + 1, 0] * k3; r1 += C[iy, ix, 1] * k0 + C[iy, ix + 1, 1] * k1 + C[iy + 1, ix, 1] * k2 + C[iy + 1, ix + 1, 1] * k3
                r2 += C[iy, ix, 2] * k0 + C[iy, ix + 1, 2] * k1 + C[iy + 1, ix, 2] * k2 + C[iy + 1, ix + 1, 2] * k3; r3 += C[iy, ix, 3] * k0 + C[iy, ix + 1, 3] * k1 + C[iy + 1, ix, 3] * k2 + C[iy + 1, ix + 1, 3] * k3
            O[y, x, 0] = r0 / W; O[y, x, 1] = r1 / W; O[y, x, 2] = r2 / W; O[y, x, 3] = r3 / W
def smear(rgb, m, amount, taps=9, a=None, z=None, most=110.):
    """움직임 흐림: m = 한 칸 동안의 움직임(px). amount = 그 가운데 셔터가 열린 몫. z(깊이)가 있으면 움직이는 물체의 둘레까지 제대로 번진다"""
    v = np.nan_to_num(m * amount).astype(np.float32); n = np.abs(v).max(2)
    if n.max() < .7: return rgb if a is None else (rgb, a)
    v = cv2.blur(v, (3, 3)); L = np.hypot(v[..., 0], v[..., 1]); v *= np.minimum(1, most * (rgb.shape[1] / 1600) / np.maximum(L, 1e-3))[..., None]; L = np.hypot(v[..., 0], v[..., 1]); h, w = L.shape
    if z is None: z = np.ones((h, w), np.float32)
    K = int(min(np.percentile(L, 99.5), most) * .5) * 2 + 1; W = (L * L + 1e-6) ** 2; N = v.copy()
    if K > 2: b = cv2.blur(np.dstack([v * W[..., None], W]), (K, K)); N = b[..., :2] / np.maximum(b[..., 2:], 1e-12); N = cv2.blur(N, (3, 3))       # 둘레 K 안에서 가장 빠른 것의 움직임
    C = np.dstack([rgb, a if a is not None else np.ones((h, w), np.float32)]).astype(np.float32); O = np.empty_like(C); _recon(C, v * .5, (N * .5).astype(np.float32), np.minimum(z, 1e5).astype(np.float32), O)
    return O[..., :3] if a is None else (O[..., :3], O[..., 3])

@nb.njit(cache=True, fastmath=True)
def _fxaa(a, l, o):
    h, w = l.shape
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            m, n, s, e, q = l[y, x], l[y - 1, x], l[y + 1, x], l[y, x + 1], l[y, x - 1]; hi = max(m, n, s, e, q); lo = min(m, n, s, e, q)
            if hi - lo < max(.045, hi * .11): continue
            nw, ne, sw, se = l[y - 1, x - 1], l[y - 1, x + 1], l[y + 1, x - 1], l[y + 1, x + 1]; dx = -((nw + ne) - (sw + se)); dy = (nw + sw) - (ne + se); r = 1. / (min(abs(dx), abs(dy)) + max((nw + ne + sw + se) * .03, .004)); dx = min(6., max(-6., dx * r)); dy = min(6., max(-6., dy * r))
            for c in range(3):
                A = 0.
                for f in (-1. / 6, 1. / 6):
                    X = min(max(x + dx * f, 0.), w - 1.001); Y = min(max(y + dy * f, 0.), h - 1.001); i, j = int(Y), int(X); u, v = X - j, Y - i; A += .5 * ((a[i, j, c] * (1 - u) + a[i, j + 1, c] * u) * (1 - v) + (a[i + 1, j, c] * (1 - u) + a[i + 1, j + 1, c] * u) * v)
                o[y, x, c] = A
    return o
def fxaa(img): l = (img @ np.array([.299, .587, .114], np.float32)).astype(np.float32); return _fxaa(img.astype(np.float32), l, img.astype(np.float32).copy())
