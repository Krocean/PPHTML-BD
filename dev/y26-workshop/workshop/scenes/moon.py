"""한 달: 4장(월식)과 5장(옆빛)이 함께 쓰는 진짜 달.
  겉색 = NASA LROC WAC 모자이크, 큰 높낮이 = LOLA(둘 다 공공영역, NASA SVS CGI Moon Kit; npm globe.gl 2.46.2 의 예제에 든 것).
  LOLA 는 10 km 눈금이라 그보다 잔 것은 여기서 만든다: 지도에서 진짜 크레이터를 찾아 둔덕·계단·가운데 봉우리를 다시 세우고(합치면 LOLA 와 같다),
  3~28 km 작은 크레이터 수만 개, 고원의 거친 결, 바다의 주름 능선을 더한다. 그림자는 달의 둥근 겉을 따라 해 쪽으로 걸어가며 잰다.
     import moon
     L,a = moon.disc(w,h,C,R,rot=moon.ROT,sun=moon.SUN)          옆빛의 달.  L (h,w,3) 선형, a (h,w) 덮는 정도
     L,a = moon.disc(w,h,C,R,rot=..,eclipse=(dx,dy))             월식.       (dx,dy) = 지구 그림자 가운데(달 반지름 단위, 화면 오른쪽·위 +)
     두 빛 사이는 mix=0..1 (0 월식 -> 1 해) 로 섞는다. 카메라는 K.camera 로 놓은 것을 쓴다.
     rgb = moon.under(L['rgb'],L['a'],moonrgb,a,sky)             투명하게 그린 앞 그림 뒤에 하늘과 달을 깐다
  python moon.py --bake   한 번만(1~2분): scenes/p05/moon-m0.png 를 만든다"""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k']
import numpy as np, cv2, numba as nb
from scipy import ndimage as ndi
D5 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p05')
RM = 1737.4
W8, H8 = 8192, 4096
def unit(lon, lat): a, b = np.radians(lon), np.radians(lat); return np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
SUN = unit(-72., 23.)                      # 달의 좌표에서 해가 선 곳(5장). 달 좌표: x = 지구를 보는 쪽, y = 동(위난의 바다 쪽), z = 북
# ------------------------------------------------------------------------------------------------ 높낮이
_rg = np.random.default_rng(11)
_LAT = ndi.gaussian_filter(_rg.standard_normal((64, 64, 64)).astype('f4'), 1.2, mode='wrap'); _LAT /= _LAT.std()
def sphere(w, h):
    lon = (np.arange(w) + .5) / w * 2 * np.pi - np.pi; lat = np.pi / 2 - (np.arange(h) + .5) / h * np.pi; return lon.astype('f4'), lat.astype('f4')
def noise3(w, h, wl, o=0.):
    """구면 위의 잡음. wl: 물결 길이(km)"""
    lon, lat = sphere(w, h); k = RM / wl * 4.2; c = np.cos(lat)[:, None]; X = c * np.cos(lon)[None] * k + 100.7 + o * 9.1; Y = c * np.sin(lon)[None] * k + 100.3 + o * 5.3; Z = np.repeat(np.sin(lat)[:, None] * k + 100.9 + o * 7.7, w, 1); out = np.empty((h, w), 'f4')
    from concurrent.futures import ThreadPoolExecutor
    def f(i): s = slice(i, min(i + 128, h)); out[s] = ndi.map_coordinates(_LAT, [X[s], Y[s], Z[s]], order=1, mode='grid-wrap')
    with ThreadPoolExecutor(3) as e: list(e.map(f, range(0, h, 128)))
    return out
@nb.njit(cache=True, fastmath=True)
def _prof(t, D, dep, hr, tf, pk, terr):
    if t < tf:
        z = -dep; q = t / max(tf, 1e-3)
        if pk > 0: z += pk * math.exp(-(q / .34) ** 2 * 1.4)
        return z
    if t < 1.:
        s = (t - tf) / (1 - tf); e = s ** 1.25
        if terr > 0: e += terr * math.sin(s * 9.4 + 1.2) * s * (1 - s)
        return -dep + (dep + hr) * e
    return hr * t ** -3.4
@nb.njit(cache=True, fastmath=True)
def craters(H, lon0, lat0, D, fresh, ph, wob):
    h, w = H.shape; R = 1737.4
    for i in range(len(D)):
        d = D[i]; r = d / 2; a = fresh[i]
        if d < 17.: dep = .196 * d ** 1.01 * a; hr = .036 * d ** 1.014 * a; tf = .12 + .3 * (1 - a); pk = 0.; te = 0.
        else: dep = min(1.044 * d ** .301, 3.6) * a; hr = min(.236 * d ** .399, 1.35) * (a ** .7); tf = min(.187 * d ** .249, .78) + .06 * (1 - a); pk = (.42 * dep if d > 26 and a > .45 else 0.) * min(1., (d - 24) / 16.) * (1. if d < 140 else 0.); te = .30 * a
        ext = 2.6 * r; c = math.cos(lat0[i]); y0 = (math.pi / 2 - lat0[i]) / math.pi * h; ry = ext / R / math.pi * h; j0, j1 = max(0, int(y0 - ry)), min(h - 1, int(y0 + ry) + 1)
        p0, p1, p2, p3 = ph[i, 0], ph[i, 1], ph[i, 2], ph[i, 3]; wb = wob[i]
        for j in range(j0, j1 + 1):
            la = math.pi / 2 - (j + .5) / h * math.pi; dy = (la - lat0[i]) * R; cm = max(math.cos((la + lat0[i]) / 2), .03); ch2 = ext * ext - dy * dy
            if ch2 <= 0: continue
            rx = math.sqrt(ch2) / (R * cm) / (2 * math.pi) * w; x0 = (lon0[i] + math.pi) / (2 * math.pi) * w; k0, k1 = int(math.floor(x0 - rx)), int(math.ceil(x0 + rx))
            if k1 - k0 > w: k0, k1 = 0, w - 1
            for k in range(k0, k1 + 1):
                lo = (k + .5) / w * 2 * math.pi - math.pi; dx = (lo - lon0[i]) * R * cm; q = math.sqrt(dx * dx + dy * dy) / r
                if q > 2.6: continue
                if d > 9.: th = math.atan2(dy, dx); q *= 1 + wb * (.030 * math.sin(2 * th + p0) + .026 * math.sin(3 * th + p1) + .020 * math.sin(5 * th + p2) + .012 * math.sin(9 * th + p3) + .008 * math.sin(14 * th + p0 * 3))
                f = 1. if q < 1.9 else max(0., (2.6 - q) / .7); H[j, k % w] += _prof(q, d, dep, hr, tf, pk, te) * f
NAMED = [(-43.3, -11.2, 86, 1.), (9.6, -20.1, 96, 1.), (8.1, -38., 31, 1.), (23.7, -47.4, 40, 1.), (51.6, -9.3, 101, .35), (29.7, -4., 83, .4), (33.9, 1.2, 55, 1.), (30.7, 1.5, 39, .9), (14.5, -11.3, 58, 1.), (-9.3, -1.9, 153, .3), (-13.7, -3.2, 119, .5), (-18.2, -1.9, 96, .85), (-11.2, 4.1, 129, .5), (-5.5, 4.8, 150, .25), (-11.4, 26.4, 100, 1.), (-13.2, 24., 98, .75), (-18., 23.6, 100, .55), (-8.9, 60.9, 132, .95), (-25.3, 60.4, 177, .8), (-16.4, 61.6, 147, .4), (-58.4, -14.4, 225, .6), (-50., -6.2, 163, .5), (-49.5, -21.7, 145, .7), (-41.1, 6., 126, .5), (-41.8, 14., 114, .7), (-28., 3.3, 70, .95), (-33., .7, 128, .55), (-28.4, -1., 112, .45), (-25.5, -1.9, 118, .5), (-29.8, -13.5, 97, .35), (-17.5, -39.9, 110, .4), (-20.7, -22.2, 61, 1.), (31.8, 29.9, 95, .5), (46.7, 44.4, 87, .7), (46.7, 39.1, 69, .7), (53.9, 57., 123, .5), (50.2, 17.4, 87, .95), (44.3, 16.3, 67, 1.), (27.7, 56., 125, .6), (21.3, 46., 64, .8), (16.1, 46.8, 28, 1.), (-29.7, 32.2, 87, .85), (-40.3, 43.3, 87, .7), (-42.9, 42., 78, .7), (14.5, 9.1, 39, 1.), (16.3, 16., 27, 1.), (15.4, 23.7, 43, .9), (21.8, 17.9, 16, 1.), (25.8, -21., 30, 1.), (26.7, -13.1, 33, 1.), (20.5, -20.6, 20, 1.), (23.3, -29.2, 28, 1.), (3.3, -22.8, 48, .9), (-.3, -26.6, 39, .95), (-5.7, -2.1, 41, .95), (4.2, 3.6, 26, .9), (4.1, 10.5, 46, .8), (1.8, 10.2, 34, .8), (-1.9, 17.5, 52, .8), (-14.1, -17.7, 0, 0), (-21.2, -.6, 0, 0)]
NAMED = [n for n in NAMED if n[2]]
def height(verbose=True, w=W8, h=H8):
    """달의 높낮이 (h,w) km. 40초쯤"""
    import time; t0 = time.time(); say = lambda *a: verbose and print('%5.1f' % (time.time() - t0), *a, flush=True)
    lo = cv2.imread(D5 + '/moon-lola.jpg', 0).astype('f4') * (19.87 / 255) - 9.115; lh, lw = lo.shape; wrap = lambda a, p: np.concatenate([a[:, -p:], a, a[:, :p]], 1); un = lambda a, p: a[:, p:-p]
    s1, s3 = [un(cv2.GaussianBlur(wrap(lo, 24), (0, 0), s), 24) for s in (.75, 2.6)]; g = np.hypot(*np.gradient(s3)); lo = s3 + (s1 - s3) * np.clip((g - .05) / .16, 0, 1)      # 바다의 8비트 계단을 편다
    # ---- 진짜 크레이터 찾기 (메르카토르: 어디서나 모양이 둥글다)
    U = 2; mw = lw * U; k = mw / (2 * np.pi); ph1 = math.radians(74); ym = math.log(math.tan(math.pi / 4 + ph1 / 2)); mh = int(2 * ym * k); yy = ym - (np.arange(mh) + .5) / k; la = 2 * np.arctan(np.exp(yy)) - np.pi / 2; xs = np.tile(((np.arange(mw) + .5) / U - .5).astype('f4'), (mh, 1)); ys = np.repeat(((np.pi / 2 - la) / np.pi * lh - .5).astype('f4')[:, None], mw, 1); P = 96
    M = cv2.remap(wrap(lo, 4), xs + 4, ys, cv2.INTER_CUBIC); M = wrap(M, P); cand = []
    for r in 2.7 * 1.13 ** np.arange(21):
        n = int(math.ceil(r * 1.55)); q = np.hypot(*np.mgrid[-n:n + 1, -n:n + 1]) / r; tf = .55; T = np.where(q < tf, -1., np.where(q < 1, -1 + 1.35 * ((np.minimum(q, 1) - tf) / (1 - tf)) ** 1.2, .35 * np.maximum(q, .5) ** -3.4)).astype('f4'); T = cv2.GaussianBlur(T, (0, 0), 1.5)
        m = cv2.matchTemplate(M, T, cv2.TM_CCOEFF_NORMED); pk = (m == ndi.maximum_filter(m, int(max(3, r * .8)))) & (m > .60); j, i = np.nonzero(pk)
        for a, b in zip(j, i):
            y, x = a + n, b + n - P
            if 0 <= x < mw: ph = M[a:a + 2 * n + 1, b:b + 2 * n + 1]; amp = float(((ph - ph.mean()) * (T - T.mean())).sum() / ((T - T.mean()) ** 2).sum()); cand.append((m[a, b] + .012 * math.log(r), x, y, r, amp))
    cand.sort(reverse=True); keep = []; A = np.zeros((0, 3))
    for s, x, y, r, amp in cand:
        if len(A):
            d = np.hypot(np.minimum(np.abs(A[:, 0] - x), mw - np.abs(A[:, 0] - x)), A[:, 1] - y); rr = np.maximum(A[:, 2], r); sm = np.minimum(A[:, 2], r)
            if ((d < rr * .55) & (sm / rr > .45)).any(): continue
        A = np.r_[A, [[x, y, r]]]; keep.append((x, y, r, amp))
    q = np.array(keep); lon = (q[:, 0] + .5) / k - np.pi; lat = la[np.clip(q[:, 1].astype(int), 0, mh - 1)]; D = 2 * q[:, 2] / k * np.cos(lat) * RM; dep = np.where(D < 17, .23 * D, 1.044 * D ** .301); fr = np.clip(q[:, 3] * 1.55 / dep, .12, 1.); ok = (q[:, 3] > .10) & (D > 13)
    nm = np.array(NAMED); nl, nb_ = np.radians(nm[:, 1]), np.radians(nm[:, 0]); near = np.zeros(len(D), bool)
    for a, b, d in zip(nl, nb_, nm[:, 2]): near |= (np.hypot((lon - a) * np.cos(b), lat - b) * RM < d * .28) & (D > d * .5) & (D < d * 1.8)
    ok &= ~near; lon, lat, D, fr = np.r_[nl, lon[ok]], np.r_[nb_, lat[ok]], np.r_[nm[:, 2], D[ok]], np.r_[nm[:, 3], fr[ok]]; say('found', len(D), 'real craters')
    rg = np.random.default_rng(5); o = np.argsort(-D); lon, lat, D, fr = lon[o], lat[o], D[o], fr[o]; S = np.zeros((h, w), 'f4'); craters(S, lon, lat, D.astype(float), fr, rg.uniform(0, 6.28, (len(D), 4)), np.full(len(D), 1.))
    sl = cv2.resize(S, (lw, lh), interpolation=cv2.INTER_AREA); sl = un(cv2.GaussianBlur(wrap(sl, 24), (0, 0), .75), 24); res = lo - sl; p = 8; q = wrap(res, p); q = np.concatenate([q[:p][::-1], q, q[-p:][::-1]]); f = w / lw; mx = (((np.arange(w) + .5) / f - .5) + p).astype('f4'); my = (((np.arange(h) + .5) / f - .5) + p).astype('f4'); H = cv2.remap(q, np.tile(mx, (h, 1)), np.repeat(my[:, None], w, 1), cv2.INTER_CUBIC) + S; del S; say('LOLA + rims')
    # ---- 바다/고원, 작은 크레이터 수만 개
    al = albedo(w // 4, h // 4); g = cv2.GaussianBlur(al, (0, 0), 5); land = np.clip((g - .30) / .16, 0, 1); land = land * land * (3 - 2 * land); N = 420000; u = rg.uniform(-1, 1, N); la = np.arcsin(u); lo_ = rg.uniform(-np.pi, np.pi, N); D = 3.0 * rg.uniform(0, 1, N) ** (-1 / 1.95); m = land[np.clip(((np.pi / 2 - la) / np.pi * land.shape[0]).astype(int), 0, land.shape[0] - 1), np.clip(((lo_ + np.pi) / 2 / np.pi * land.shape[1]).astype(int), 0, land.shape[1] - 1)]
    ok = (D < 30) & (rg.random(N) < .055 + .60 * m); lo_, la, D, m = lo_[ok], la[ok], D[ok], m[ok]; fr = np.where(rg.random(len(D)) < .16, rg.uniform(.75, 1., len(D)), rg.beta(1.5, 3.2, len(D)) * .8 + .06); o = np.argsort(-D); craters(H, lo_[o], la[o], D[o], fr[o], rg.uniform(0, 6.28, (len(D), 4)), np.full(len(D), 1.7)); say('small craters', len(D))
    # ---- 색 지도의 밝은 점 = 젊은 크레이터
    A = albedo(w, h); hp = cv2.GaussianBlur(A, (0, 0), 1.3) - cv2.GaussianBlur(A, (0, 0), 6); pk = (hp == cv2.dilate(hp, np.ones((7, 7)))) & (hp > .055); j, i = np.nonzero(pk); lt = np.pi / 2 - (j + .5) / h * np.pi; ok = np.abs(lt) < 1.18; j, i, lt = j[ok], i[ok], lt[ok]; D = 2.2 + 26 * np.clip(hp[j, i] - .05, 0, .3) ** .9; craters(H, (i + .5) / w * 2 * np.pi - np.pi, lt, D, np.full(len(D), .8), rg.uniform(0, 6.28, (len(D), 4)), np.full(len(D), 1.)); say('bright craters', len(D)); del hp, A
    land = cv2.resize(land, (w, h), interpolation=cv2.INTER_LINEAR)
    for wl, am, hw in ((64, .15, w // 2), (30, .11, w // 2), (14, .075, w), (7, .040, w)): n = noise3(hw, hw // 2, wl, wl); n = n if hw == w else cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR); H += n * am * (.10 + .90 * land)
    n = noise3(w // 2, h // 2, 210, 3.); n2 = noise3(w // 2, h // 2, 60, 5.); r = np.clip(1 - np.abs(n + .25 * n2) * 7, 0, 1) ** 1.6; H += cv2.resize(r, (w, h), interpolation=cv2.INTER_LINEAR) * .17 * (1 - land); say('roughness'); return H
def albedo(w, h):
    """겉색의 밝기 0..1 (보이는 대로의 값)"""
    a = cv2.imread(D5 + '/moon-color.jpg', 0); return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype('f4') / 255
# ------------------------------------------------------------------------------------------------ 빛과 그림자
@nb.njit(cache=True, fastmath=True, parallel=True)
def _light(H, sx, sy, sz, ex, pen, out):
    """해 쪽 기울기(법선·해)와 그림자. ex: 높낮이를 키우는 배, pen: 그림자 가장자리의 너비(해의 크기, 라디안)"""
    h, w = H.shape; R = 1737.4
    for j in nb.prange(1, h - 1):
        la = math.pi / 2 - (j + .5) / h * math.pi; cl, sl = math.cos(la), math.sin(la); my = math.pi / h * R; mx = 2 * math.pi / w * R * max(cl, .02)
        for i in range(w):
            lo = (i + .5) / w * 2 * math.pi - math.pi; co, so = math.cos(lo), math.sin(lo); ux, uy, uz = cl * co, cl * so, sl; mu = ux * sx + uy * sy + uz * sz
            if mu < -.06: out[j, i] = 0.; continue
            ax, ay = -so, co; nx, ny, nz = -sl * co, -sl * so, cl; se = sx * ax + sy * ay; sn = sx * nx + sy * ny + sz * nz                      # 해의 동·북 성분
            gx = (H[j, (i + 1) % w] - H[j, i - 1]) / (2 * mx) * ex; gy = (H[j - 1, i] - H[j + 1, i]) / (2 * my) * ex; m = (mu - gx * se - gy * sn) / math.sqrt(1 + gx * gx + gy * gy)
            if m <= 0: out[j, i] = 0.; continue
            hr = math.sqrt(max(se * se + sn * sn, 1e-9)); e = math.asin(min(max(mu, -1.), 1.)); v = 1.
            if e < .50:
                de, dn = se / hr, sn / hr; h0 = H[j, i] * ex; best = -9.; s = 1.2
                while s < 420.:
                    jj = j - dn * s / my; ii = i + de * s / mx; j0 = int(jj)
                    if j0 < 1 or j0 >= h - 2: break
                    i0 = int(math.floor(ii)); fy, fx = jj - j0, ii - i0; a0, a1 = i0 % w, (i0 + 1) % w; q = (H[j0, a0] * (1 - fx) + H[j0, a1] * fx) * (1 - fy) + (H[j0 + 1, a0] * (1 - fx) + H[j0 + 1, a1] * fx) * fy
                    a = (q * ex - h0 - s * s / (2 * R)) / s
                    if a > best: best = a
                    if (11. * ex - h0 - s * s / (2 * R)) / s < best: break
                    s *= 1.075 if s > 12 else 1.; s += .9 if s <= 12 else 0.
                x = (math.tan(e) - best) / pen + .5; v = min(max(x, 0.), 1.); v = v * v * (3 - 2 * v)
            out[j, i] = m * v
    return out
def lit(H, sun, ex=1.7, pen=.020): out = np.zeros_like(H); return _light(H, *[float(x) for x in sun], ex, pen, out)
_C = {}
def maps(sun=None, H=None):
    """겉색(uint8 bgr, 가로 11469)과 해빛 지도 m0(uint8, 제곱근으로 눌러 담음)"""
    if 'c' not in _C: _C['c'] = cv2.imread(D5 + '/moon-color.jpg', cv2.IMREAD_REDUCED_COLOR_2)
    if sun is None or np.allclose(sun, SUN):
        if 's' not in _C: _C['s'] = cv2.imread(D5 + '/moon-m0.png', 0)
        return _C['c'], _C['s']
    key = tuple(np.round(sun, 5))
    if key not in _C:
        if '_H' not in _C: _C['_H'] = height(False) if H is None else H
        [_C.pop(q) for q in [q for q in _C if isinstance(q, tuple)]]; _C[key] = (np.sqrt(np.clip(lit(_C['_H'], sun), 0, 1)) * 255).astype('u1')
    return _C['c'], _C[key]
def rotz(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def facing(C, cam=None, tilt=0., lon=0., lat=0.):
    """달의 회전(달 좌표 -> 월드): 앞면이 카메라를 본다. tilt: 화면에서 시계 반대 방향으로 기울이는 각도, lon·lat: 카메라 쪽을 보는 달의 자리(칭동)"""
    import k26 as K; c = cam or K.SC().camera; M = np.array(c.matrix_world); v = M[:3, 3] - np.asarray(C, float); v /= np.linalg.norm(v); up = M[:3, 1]; r = np.cross(up, v); r /= np.linalg.norm(r); up = np.cross(v, r); a = math.radians(tilt); u = up * math.cos(a) - r * math.sin(a); r = np.cross(u, v)
    F = np.stack([v, r, u], 1); lo, la = math.radians(lon), math.radians(lat); cz, sz, cy, sy = math.cos(lo), math.sin(lo), math.cos(la), math.sin(la); return F @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, sz, 0], [-sz, cz, 0], [0, 0, 1]])
def _sample(img, lon, lat, k):
    h, w = img.shape[:2]; x = (lon + np.pi) / (2 * np.pi) * w - .5; y = (np.pi / 2 - lat) / np.pi * h - .5; return cv2.remap(img, x.astype('f4'), y.astype('f4'), cv2.INTER_LINEAR if k else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def disc(w, h, C, R, rot, sun=None, eclipse=None, mix=1., ss=3, gain=1., contrast=2.1, earth=.030, cam=None, sunmap=None, soft=.13, dmax=9.):
    """달을 화면에 그린다(선형 빛, 덮는 정도). C 가운데, R 반지름(월드). rot: facing(...) 이 준 행렬. earth: 어두운 쪽을 밝히는 지구빛, soft: 명암 경계 띠의 부드러움, dmax: 지구 그림자의 빛을 어디까지 쓰나(넘김용)"""
    import k26 as K; c = cam or K.SC().camera; M = np.array(c.matrix_world); f = c.data.lens / 36 * w; o = M[:3, 3]; q, z = K.px(np.array([C]), c); k = w / K.W; d = np.linalg.norm(np.asarray(C) - o); rp = R / math.sqrt(max(d * d - R * R, 1e-6)) * f * 1.25 + 4; cx, cy = q[0] * k; out = np.zeros((h, w, 3), 'f4'); al = np.zeros((h, w), 'f4')
    x0, x1, y0, y1 = max(0, int(cx - rp)), min(w, int(cx + rp) + 1), max(0, int(cy - rp)), min(h, int(cy + rp) + 1)
    if x1 <= x0 or y1 <= y0: return out, al
    col, s8 = maps(sun if sunmap is None else None) if sunmap is None else (maps()[0], sunmap); n = max(1, ss); oc = o - np.asarray(C, float); cc = oc @ oc - R * R; E = eclipse if eclipse is not None else (1.2, -.9)
    for ya in range(y0, y1, 64):                                          # 띠로 나눠 셈한다(메모리를 아낀다)
        yb = min(ya + 64, y1); Y, X = np.mgrid[0:(yb - ya) * n, 0:(x1 - x0) * n].astype('f4'); X = x0 + (X + .5) / n; Y = ya + (Y + .5) / n
        u = (X - w / 2) / f + c.data.shift_x * 36 / c.data.lens; v = -(Y - h / 2) / f + c.data.shift_y * 36 / c.data.lens; il = 1 / np.sqrt(u * u + v * v + 1); dx, dy, dz = [(u * M[a, 0] + v * M[a, 1] - M[a, 2]) * il for a in range(3)]; b = dx * oc[0] + dy * oc[1] + dz * oc[2]; t = -b - np.sqrt(np.maximum(b * b - cc, 0)); P = [(oc[a] + t * e) / R for a, e in enumerate((dx, dy, dz))]; il = 1 / np.sqrt(P[0] ** 2 + P[1] ** 2 + P[2] ** 2); P = [q * il for q in P]; mu = np.clip(-(P[0] * dx + P[1] * dy + P[2] * dz), 0, 1)
        m = [P[0] * rot[0, a] + P[1] * rot[1, a] + P[2] * rot[2, a] for a in range(3)]; lon = np.arctan2(m[1], m[0]); lat = np.arcsin(np.clip(m[2], -1, 1)); A = _sample(col, lon, lat, 1)[..., ::-1].astype('f4') / 255; g = A @ np.array([.3, .59, .11], 'f4'); tint = A / np.maximum(g, .02)[..., None]; tint = 1 + (tint - 1) * 1.7; L = np.zeros(A.shape, 'f4')
        if mix > 0:
            q = _sample(s8, lon, lat, 1).astype('f4') / 255; m0 = q * q; alb = (np.clip(g, 0, 1) / .66) ** contrast; I = alb * 1.9 * m0 / (np.sqrt(m0 * mu) * .55 + m0 * .45 + mu * .45 + .05); I = I * (1 + soft) * m0 / (m0 + soft); L += mix * (I[..., None] * tint * np.array([1.0, .965, .905], 'f4') + (earth * (.12 + alb) * (.78 + .22 * mu) + earth * .75 * (1 - mu) ** 5)[..., None] * np.array([.50, .72, 1.08], 'f4'))
        if mix < 1:
            alb = (np.clip(g, 0, 1) / .66) ** (contrast * 1.12); vx, vy = _screen(P, C, c); L += (1 - mix) * umbra(vx, vy, E, dmax=dmax) * alb[..., None] * (.82 + .18 * mu)[..., None] * (1 + (tint - 1) * .5)
        a = limb(x0, x1, ya, yb, w, h, f, c, M, oc, R, EDGE * max(k, 1.)); out[ya:yb, x0:x1] = cv2.resize((L * gain).astype('f4'), (x1 - x0, yb - ya), interpolation=cv2.INTER_AREA).reshape(yb - ya, x1 - x0, 3) * a[..., None]; al[ya:yb, x0:x1] = a
    return out, al
EDGE = 1.7                                 # 테두리를 녹이는 너비(px, 1280 기준)
def limb(x0, x1, y0, y1, w, h, f, c, M, oc, R, wd):
    """덮는 정도: 화면의 점에서 달의 테두리까지 거리(px)로 잰다. 눈에 고르게 보이도록 어두운 쪽을 천천히 올린다"""
    Y, X = np.mgrid[y0:y1, x0:x1].astype('f8'); u = (X + .5 - w / 2) / f + c.data.shift_x * 36 / c.data.lens; v = -(Y + .5 - h / 2) / f + c.data.shift_y * 36 / c.data.lens; n2 = u * u + v * v + 1; o = oc @ M[:3, :3]; b = (u * o[0] + v * o[1] - o[2]) / np.sqrt(n2); q = np.sqrt(np.maximum(oc @ oc - b * b, 0)); d = np.linalg.norm(oc); s = np.clip((R - q) / d * f * np.sqrt(n2) / wd + .5, 0, 1); return ((s * s * (3 - 2 * s)) ** 1.5).astype('f4')
def _screen(P, C, c):
    """달 겉의 점을 카메라에서 본 원판 좌표(-1..1, 오른쪽·위 +)로"""
    M = np.array(c.matrix_world); v = M[:3, 3] - np.asarray(C, float); v /= np.linalg.norm(v); r = np.cross(M[:3, 1], v); r /= np.linalg.norm(r); u = np.cross(v, r); return P[0] * r[0] + P[1] * r[1] + P[2] * r[2], P[0] * u[0] + P[1] * u[1] + P[2] * u[2]
def umbra(x, y, E, Re=2.62, dmax=9.):
    """지구 그림자 속의 빛: 가운데는 검붉고, 가장자리로 갈수록 구리·주황, 맨 끝은 오존의 청록 띠, 밖은 은빛"""
    d = np.minimum(np.hypot(x - E[0], y - E[1]) / Re, dmax); k = np.array([[0, .040, .0045, .0012], [.30, .085, .0100, .0022], [.55, .20, .028, .0050], [.74, .42, .082, .0140], [.86, .70, .200, .0440], [.925, .92, .430, .1500], [.965, .86, .72, .47], [.99, .92, 1.02, .98], [1.02, 1.9, 1.95, 1.95], [1.10, 5., 4.9, 4.6]], 'f4'); return np.stack([np.interp(d, k[:, 0], k[:, i]) for i in (1, 2, 3)], -1).astype('f4')
def under(rgb, a, m, ma, sky):
    """앞(미리 곱한 색 rgb, 덮는 정도 a) 뒤에 달(m, ma), 그 뒤에 하늘"""
    b = sky * (1 - ma[..., None]) + m; return rgb + b * (1 - np.clip(a, 0, 1))[..., None]
def bake():
    H = height(); print('height', H.min(), H.max()); s = lit(H, SUN); cv2.imwrite(D5 + '/moon-m0.png', (np.sqrt(np.clip(s, 0, 1)) * 255).astype('u1'), [cv2.IMWRITE_PNG_COMPRESSION, 7]); print('m0', os.path.getsize(D5 + '/moon-m0.png') / 1e6, 'MB'); return H
if __name__ == '__main__':
    import time; t = time.time(); bake() if '--bake' in sys.argv else None; print(round(time.time() - t, 1), 's')
