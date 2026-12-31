"""두쫀쿠의 모양(순수 numpy): 고운 코코아 가루가 앉은 얇고 말랑한 갈색 마시멜로, 그 속을 꽉 채운 피스타치오 크림과 짧게 부서진 카다이프, 다진 피스타치오 조금, 숫자 5.
공 하나 = 반지름 1, 가운데 원점, 자른 면이 -y 를 본다. 자른 면은 가운데보다 SP 만큼 앞에 있다: 반 조금 넘게 남은 공이라 가까이서 비스듬히 봐도 겉모습이 온전한 원이다."""
import numpy as np, math, people
from scipy import ndimage as ndi
nz = people.noise
PHI = math.radians(28.); CP, SP = math.cos(PHI), math.sin(PHI)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rin(th, seed=0):
    """마시멜로와 속의 경계: 두께가 느리게 달라지고, 몇 군데는 늘어난 마시멜로가 속 위로 넘어와 있다"""
    q = np.stack([np.cos(th), np.sin(th), 0 * th + seed * 3.1], -1); return CP - .070 * (1 + .20 * nz(q, .9) + .12 * nz(q, 2.4)) - .022 * ss(.5, 1.7, nz(q, 2.9, (3, 1, 0)))
def squash(z): return np.where(z < -.90, -.90 - (-.90 - z) * .5, z)
def shell(seed=0, nt=1100):
    """껍질: 뒤 꼭지 -> 겉 -> 둥근 모서리 -> 자른 면(탄력 때문에 도톰하게 부풀어 나온 띠) -> 안쪽 벽. 겉은 매끈하고 크게만 우묵불룩하다"""
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False); e, e2 = .046, .020; pe = np.pi / 2 + PHI - e * 1.05; ri = rin(th, seed); R_, D_, C_ = [], [], []
    def add(r, d, c): R_.append(np.broadcast_to(r, (nt,)).astype(float)); D_.append(np.broadcast_to(d, (nt,)).astype(float)); C_.append(np.broadcast_to(c, (nt,)).astype(float))
    for p in np.r_[np.linspace(.02, 1.05, 50), np.linspace(1.05, pe, 250)[1:]]: add(math.sin(p), -math.cos(p), 0.)
    f = SP + .004; bz = lambda a, b, c, t: (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c; ring = np.stack([np.cos(th), np.sin(th), 0 * th + seed], -1); puff = .019 * (1 + .30 * nz(ring, 1.2, (2, 0, 5)) + .10 * nz(ring, 3.4, (2, 0, 5)))
    for t in np.linspace(0, 1, 22)[1:]: add(bz(math.sin(pe), CP + .010, CP - e, t), bz(-math.cos(pe), f + .004, f, t), .75 * t)
    for q in np.linspace(0, 1, 56)[1:]: add((CP - e) + (ri + e2 - (CP - e)) * q, f + puff * math.sin(math.pi * (.12 + .88 * q)) ** .8 - puff * math.sin(math.pi * .12) ** .8 * (1 - q), .75 + .25 * q)
    for t in np.linspace(0, 1, 12)[1:]: add(bz(ri + e2, ri, ri, t), bz(f, f, f - e2, t), 1.)
    for q in np.linspace(0, 1, 16)[1:]: add(ri - .012 * q, f - e2 - .30 * q ** 1.5, 1.)
    RH, D, C = map(np.array, (R_, D_, C_)); P = np.stack([RH * np.cos(th), -D, RH * np.sin(th)], -1); N = P / np.maximum(np.linalg.norm(P, axis=-1, keepdims=True), 1e-6); o = (seed * 1.7, seed * .9, seed * 2.3)
    big = .011 * nz(N, .75, o) + .0055 * nz(N, 1.9, o); soft = .0022 * nz(N, 4.4, o) + .0008 * nz(N, 11., o); dent = -.007 * ss(1.0, 1.9, nz(N, 2.7, (o[0], 7, o[2]))); dust = .0040 * ss(.85, 1.8, nz(N, 7.5, (o[0], 3, 9))) + .0017 * ss(.55, 1.6, nz(N, 17., (2, o[1], 5))) + .0004 * nz(N, 34., (o[2], 8, 1)); h = big + (soft + dent) * (1 - .8 * C) + dust * (1 - ss(.02, .55, C));                       # 가루가 뭉쳐 앉은 자리
    P = P * (1 + h[..., None]); P[..., 1] -= (.0030 * nz(P * [1, .3, 1], 2.4, o) + .0008 * nz(P * [1, .3, 1], 7., o)) * C; P[..., 2] = squash(P[..., 2])
    ns = len(P); i = np.arange(ns - 1)[:, None] * nt; j = np.arange(nt)[None]; k = (j + 1) % nt; Fc = np.stack(np.broadcast_arrays(i + j, i + k, i + nt + k, i + nt + j), -1).reshape(-1, 4)
    return P.reshape(-1, 3), Fc, dict(cut=C.ravel())
def relief(x, z, seed=0):
    """속의 큰 굴곡: 가운데가 조금 부풀고(쫀득한 껍질이 오므라들며 밀어낸다) 완만하게 울퉁불퉁하다"""
    P = np.stack([x, z, 0 * x + seed * 1.1], -1); return .030 * (1 - (x * x + z * z) / .62) + .010 * nz(P, 1.3, (3, 0, 5)) + .006 * nz(P, 3.1, (1, 4, 2))
class Region:
    """속이 차는 자리: 안팎(sd, 안쪽이 +)과 안으로 미는 방향을 격자로 적어 둔다. inside(x, z) -> 참/거짓"""
    def __init__(s, inside, box, h=.004):
        s.h, s.x0, s.z0 = h, box[0] - 6 * h, box[1] - 6 * h; nx, nz_ = int((box[2] - s.x0) / h) + 7, int((box[3] - s.z0) / h) + 7; X, Z = np.meshgrid(s.x0 + h * np.arange(nx), s.z0 + h * np.arange(nz_)); m = inside(X, Z); s.box = box; s.D = ((ndi.distance_transform_edt(m) - ndi.distance_transform_edt(~m)) * h).astype('f4'); q = ndi.gaussian_filter(s.D, 2.); s.gz, s.gx = np.gradient(q, h); s.area = float(m.sum()) * h * h
    def at(s, A, x, z): return ndi.map_coordinates(A, [(z - s.z0) / s.h, (x - s.x0) / s.h], order=1, mode='nearest')
    def sd(s, x, z): return s.at(s.D, x, z)
    def push(s, x, z, m=.01, e=.03):
        """가장자리에 너무 가까운 점을 안쪽으로 부드럽게 민다"""
        d = s.sd(x, z); w = np.maximum(m + e * np.exp(np.clip((d - m) / e - 1, -9, 0)) - d, 0) * (d < m + e); g = np.stack([s.at(s.gx, x, z), s.at(s.gz, x, z)], -1); g /= np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-4); return x + w * g[..., 0], z + w * g[..., 1]
    def drop(s, rg, n, m=0.):
        o = np.zeros((0, 2))
        while len(o) < n: q = np.stack([rg.uniform(s.box[0], s.box[2], 4 * n), rg.uniform(s.box[1], s.box[3], 4 * n)], 1); o = np.concatenate([o, q[s.sd(q[:, 0], q[:, 1]) > m]])
        return o[:n]
def base(x, z, seed=0, lump=1.):
    """크림의 겉 높이(앞쪽이 +): 껍질과 거의 나란하게 꽉 찼다. 군데군데 크림이 올을 덮고 도톰하게 뭉쳐 있다"""
    P = np.stack([x, z, 0 * x + seed * 2.3], -1); return SP - .017 + relief(x, z, seed) + .0055 * nz(P, 4.5) + .0040 * nz(P, 12.) + .0016 * nz(P, 30.) + lump * .0085 * ss(.55, 1.45, nz(P, 5.2, (5, 1, 0)) + .55 * nz(P, 11., (1, 7, 2)))
def walk(p, a, b, L, kap, K, rg, wav=.35, turb=2.2, f=1.9, seed=0):
    """가닥을 한 걸음씩 그린다. p (n,2) 면 위 자리와 깊이는 밖에서, a 면 안의 방향, b 면 밖으로 기운 각"""
    n = len(p); ds = (L / (K - 1))[:, None]; q = p.copy(); out = [q.copy()]; ph = rg.uniform(0, 6.28, n); w = rg.uniform(.6, 1.7, n) * wav
    for j in range(K - 1):
        P3 = np.stack([q[:, 0], q[:, 2], q[:, 1] * 2 + seed], -1); a = a + (kap + turb * nz(P3, f, (2, 4, 6))) * ds[:, 0]; bb = b + w * np.sin(ph + j * 1.05); cb = np.cos(bb); q = q + ds * np.stack([np.cos(a) * cb, np.sin(bb), np.sin(a) * cb], -1); out.append(q.copy())
    return np.stack(out, 1)                                  # x, 깊이(앞 +), z
def threads(reg, seed=0, dens=1., K=7):
    """카다이프: 노릇하게 볶아 잘게 부순 국수. 짧은 토막이 몇 개씩 나란히 뭉친 채 크림에 반 넘게 박혀 있고, 겉에 얹힌 것은 거의 없다. 돌려주는 값: 선 (n,K,3) = x, 깊이(앞 +), z / 굵기 / 볶인 정도 / 겉에 묻은 크림"""
    rg = np.random.default_rng(seed + 5); A = reg.area / 2.0 * dens; out = []
    for n, lo, hi, L0, L1, sl, r0, r1, bun in ((int(2700 * A), -.0078, -.0010, .050, .145, .09, .0046, .0076, .50), (int(3000 * A), -.0060, .0004, .014, .046, .30, .0038, .0070, .0), (int(80 * A), .0004, .0030, .050, .100, .10, .0050, .0072, 0.)):
        p = reg.drop(rg, n, .010); a = rg.uniform(0, 2 * np.pi, n); m = int(n * bun)
        if m: nb = max(m // 4, 1); c, ca, i = reg.drop(rg, nb, .03), rg.uniform(0, 2 * np.pi, nb), rg.integers(0, nb, m); a[:m] = ca[i] + rg.normal(0, .17, m); u = np.stack([np.cos(ca[i]), np.sin(ca[i])], 1); p[:m] = c[i] + u * rg.normal(0, .022, m)[:, None] + np.stack([-u[:, 1], u[:, 0]], 1) * rg.normal(0, .021, m)[:, None]
        q = np.stack([p[:, 0], 0 * p[:, 0], p[:, 1]], 1); S = walk(q, a, rg.normal(0, sl, n), rg.uniform(L0, L1, n), rg.normal(0, 3.4, n), K, rg, wav=.09, turb=1.6, f=2.1, seed=seed); S = S - (S[:, K // 2] - q)[:, None]; x, z = reg.push(S[..., 0], S[..., 2], .010, .020); d = base(x, z, seed, 0.) + rg.uniform(lo, hi, n)[:, None] + S[..., 1]; out.append([x, d, z, rg.uniform(r0, r1, n)])
    n = int(560 * A); p = reg.drop(rg, n, .02); q = np.stack([p[:, 0], 0 * p[:, 0], p[:, 1]], 1); S = walk(q, rg.uniform(0, 2 * np.pi, n), rg.uniform(.55, 1.3, n), rg.uniform(.022, .034, n), rg.normal(0, 5., n), K, rg, wav=.10, turb=2., seed=seed); x, z = reg.push(S[..., 0], S[..., 2], .010, .020); out.append([x, base(p[:, 0], p[:, 1], seed, 0.)[:, None] - .021 + S[..., 1], z, rg.uniform(.0056, .0086, n)])      # 칼이 지나간 자리에 보이는 토막의 끝
    x, d, z, r = (np.concatenate([o[i] for o in out]) for i in range(4)); n = len(x); d = d - np.maximum(d + r[:, None] - (SP + .013 + relief(x, z, seed) * .7), 0) * .8; P3 = np.stack([x, z, d], -1); R_ = r[:, None] * (1 + .13 * nz(P3, 20., (seed, 2, 0)) + .07 * nz(P3, 52.)); mid = K // 2; toast = np.clip(rg.normal(.47, .30, n) + .17 * nz(np.stack([x[:, mid], z[:, mid], 0 * r], -1), 1.7, (seed, 0, 4)), 0, 1)
    g = np.clip(.52 - (d - base(x, z, seed)) / .017 + .30 * nz(P3, 8., (4, seed, 1)) + .22 * nz(P3, 26., (1, seed, 1)), 0, 1); return dict(P=np.stack([x, d, z], -1).astype('f4'), r=R_.astype('f4'), toast=toast.astype('f4'), g=g.astype('f4'), rd=rg.random(n).astype('f4'))
def tube(P, r, sides=8, seed=0):
    """선 (n,k,3), 굵기 (n,k) -> 점, 네모, 끝 점인가. 양 끝은 뚝 부러진 자리: 평평하고 조금 비스듬하다. P 는 (x, 깊이, z) 이고 돌려주는 점은 (x, -깊이, z)"""
    n, k = P.shape[:2]; T = np.gradient(P, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); a = np.where(np.abs(T[:, :1, 1]) < .9, np.array([[0, 1., 0]]), np.array([[1., 0, 0]])); N = np.empty_like(P); q = np.cross(T[:, 0], a)
    for i in range(k): q = q - (q * T[:, i]).sum(1, keepdims=True) * T[:, i]; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); N[:, i] = q
    B = np.cross(T, N); w = np.arange(sides) * 2 * np.pi / sides; ring = np.cos(w)[:, None] * N[:, :, None] + np.sin(w)[:, None] * B[:, :, None]; V = P[:, :, None] + r[:, :, None, None] * ring; rg = np.random.default_rng(seed + 9); tilt = rg.normal(0, .55, (n, 2, 2)); jag = rg.normal(0, .16, (n, 2, sides))
    for e, i in enumerate((0, k - 1)): V[:, i] += T[:, i, None] * ((np.cos(w) * tilt[:, e, :1] + np.sin(w) * tilt[:, e, 1:] + jag[:, e]) * r[:, i, None])[..., None]
    V = np.concatenate([V, V[:, :1], V[:, -1:]], 1); s = np.arange(sides); e = (s + 1) % sides; b = (np.arange(n)[:, None, None] * (k + 2) + np.arange(k - 1)[None, :, None]) * sides; F = [np.stack([b + s, b + e, b + sides + e, b + sides + s], -1).reshape(-1, 4)]; cp = np.array([[0, 1, 2, 3], [0, 3, 4, 7], [4, 5, 6, 7]])
    for j, c in ((k, cp[:, ::-1]), (k + 1, cp)): F.append(((np.arange(n)[:, None, None] * (k + 2) + j) * sides + c[None]).reshape(-1, 4))
    end = np.zeros((n, k + 2, sides), 'f4'); end[:, k:] = 1; V = V.reshape(-1, 3) * [1, -1, 1]; return V.astype('f4'), np.concatenate(F).astype('i4'), end.ravel()
def along(a, k, sides=8):
    """올마다(n,) 또는 점마다(n,k)의 값을 tube 의 점마다의 값으로"""
    a = np.repeat(a[:, None], k, 1) if a.ndim == 1 else a; return np.repeat(np.concatenate([a, a[:, :1], a[:, -1:]], 1)[:, :, None], sides, 2).ravel().astype('f4')
def cream(reg, H, seed=0, h=.0025, edge=-.018):
    """크림: 올마다 둘레를 타고 올라와 붙는다(박힌 것처럼 보이게). 격자 그물. 돌려주는 값: 점, 네모, 겉 높이를 묻는 함수"""
    x = np.arange(reg.box[0] - .02, reg.box[2] + .02, h); z = np.arange(reg.box[1] - .02, reg.box[3] + .02, h); X, Z = np.meshgrid(x, z); b = base(X, Z, seed); T = np.full(X.shape, -9., 'f4'); P, r = H['P'], H['r']; k = P.shape[1]; u = np.linspace(0, k - 1, k * 7); i = np.minimum(u.astype(int), k - 2); f = (u - i)[None, :, None]; Q = P[:, i] * (1 - f) + P[:, i + 1] * f; rr = r[:, i] * (1 - f[..., 0]) + r[:, i + 1] * f[..., 0]
    ix, iz = np.rint((Q[..., 0] - x[0]) / h).astype(int), np.rint((Q[..., 2] - z[0]) / h).astype(int); ok = (ix >= 0) & (iz >= 0) & (ix < len(x)) & (iz < len(z)); np.maximum.at(T, (iz[ok], ix[ok]), (Q[..., 1] + .40 * rr)[ok]); T = np.minimum(T, b + .0100)
    for ax in (0, 1):                                                 # 포물선 모양으로 번지게(가로 한 번, 세로 한 번)
        o = T.copy()
        for j in range(1, 13):
            c = (j * h) ** 2 / (2 * .013)
            for sg in (j, -j): q = np.roll(T, sg, ax); np.maximum(o, q - c, out=o)
        T = o
    k_ = .0035; e = np.clip(.5 + .5 * (T - b) / k_, 0, 1); D = b * (1 - e) + T * e + k_ * e * (1 - e); D = ndi.gaussian_filter(D, .8); sd = reg.sd(X, Z); keep = sd > edge; D = D + .012 * ss(.022, -.002, sd) - .030 * ss(-.006, -.018, sd); q = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]; nx = len(x); jz, jx = np.nonzero(q); a = jz * nx + jx; F = np.stack([a, a + 1, a + nx + 1, a + nx], 1); used = np.zeros(X.size, bool); used[F.ravel()] = True; new = np.cumsum(used) - 1; V = np.stack([X, -D, squash(Z)], -1).reshape(-1, 3)[used]; hi = np.clip((D - b) / .012, 0, 1).ravel()[used]
    return V.astype('f4'), new[F].astype('i4'), hi.astype('f4'), (lambda x_, z_: ndi.map_coordinates(D, [(z_ - z[0]) / h, (x_ - x[0]) / h], order=1, mode='nearest'))
def nut(seed=0):
    """다진 피스타치오 한 알: 모난 조각"""
    from scipy.spatial import ConvexHull
    rg = np.random.default_rng(seed); p = rg.normal(0, 1, (15, 3)) * [1., .72, .62]; p /= np.linalg.norm(p / [1., .72, .62], axis=1)[:, None]; h = ConvexHull(p); f = h.simplices.copy(); c = p.mean(0); n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); fl = (n * (p[f].mean(1) - c)).sum(1) < 0; f[fl] = f[fl][:, ::-1]; return p, f
def nuts(reg, top, seed=0, n=85):
    """다진 피스타치오: 크림에 반 넘게 박힌 조각들을 한 그물로. 돌려주는 값: 점, 세모, 조각마다의 난수"""
    rg = np.random.default_rng(seed + 40); p = reg.drop(rg, n, .03); s = np.exp(rg.normal(-3.75, .26, n)).clip(.015, .034); fine = np.arange(n) >= n // 3; s = np.where(fine, rg.uniform(.0060, .0130, n), s); V, F, q = [], [], []; k = 0
    for i in range(n):
        v, f = worn(*nut(int(rg.integers(0, 40))), i); a, b, c = rg.uniform(0, 6.28, 3); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c); M = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]); d = float(top(np.array([p[i, 0]]), np.array([p[i, 1]]))[0]) - .10 * s[i]; w = v @ M.T * s[i]; V.append(np.stack([p[i, 0] + w[:, 0], -d + w[:, 1], squash(p[i, 1] + w[:, 2])], 1)); F.append(f + k); k += len(v); q.append(np.full(len(v), rg.random()))
    return np.concatenate(V).astype('f4'), np.concatenate(F).astype('i4'), np.concatenate(q).astype('f4')
def worn(v, f, seed=0, lv=3):
    """모난 조각을 잘게 나누어 모서리를 무디게 하고 깨진 결을 준다"""
    v = np.asarray(v, float)
    for _ in range(lv):
        m = len(f); u, i = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0, return_inverse=True); i = i.reshape(-1) + len(v); a, b, c = i[:m], i[m:2 * m], i[2 * m:]; v = np.concatenate([v, (v[u[:, 0]] + v[u[:, 1]]) / 2]); f = np.concatenate([np.stack(t, 1) for t in ((f[:, 0], a, c), (a, f[:, 1], b), (c, b, f[:, 2]), (a, b, c))])
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); N = len(v); cnt = np.maximum(np.bincount(e.ravel(), minlength=N), 1)[:, None]
    for _ in range(3): w = np.stack([np.bincount(np.r_[e[:, 0], e[:, 1]], np.r_[v[e[:, 1], k], v[e[:, 0], k]], N) for k in range(3)], 1) / cnt; v = v * .45 + w * .55
    p = v + seed * np.array([3.7, 1.9, 5.3]); return v * (1.05 + .055 * nz(p, 1.3) + .038 * nz(p, 3.3, (3, 1, 2)) + .018 * nz(p, 8., (1, 5, 2)))[:, None], f
def zero(seed=0): return Region(lambda x, z: np.hypot(x, z) < rin(np.arctan2(z, x), seed) - .003, (-.88, -.88, .88, .88))
def stuff(reg, seed=0, dens=1., h=.0025, n=110):
    """속 한 벌: 올, 크림, 알갱이"""
    H = threads(reg, seed, dens); k = H['P'].shape[1]; H['P'][..., 2] = squash(H['P'][..., 2]); v, f, e = tube(H['P'], H['r'], seed=seed); cv, cf, hi, top = cream(reg, H, seed, h); nv, nf, nq = nuts(reg, top, seed, n); return dict(tv=v, tf=f, te=e, tt=along(H['toast'], k), tg=along(H['g'], k), tr=along(H['rd'], k), cv=cv, cf=cf, ch=hi, nv=nv, nf=nf, nq=nq)
BAND = .088
def five():
    """숫자 5 (높이 2, 가운데 원점): 같은 과자를 숫자 틀로 찍었다. 바깥 도형과 속이 차는 자리"""
    from shapely.geometry import LineString
    a = np.radians(np.linspace(140, -142, 60)); arc = np.stack([-.03 + .485 * np.cos(a), -.255 + .495 * np.sin(a)], 1); w = .262
    top = LineString([(-.33, .738), (.43, .738)]).buffer(w, resolution=24); leg = LineString([(-.33, .738), (-.385, .08)]).buffer(w * .96, resolution=24); bowl = LineString(arc).buffer(w, resolution=24); g = top.union(leg).union(bowl).buffer(.03).buffer(-.05).buffer(.02); return g, g.buffer(-BAND)
def five_skin(g, depth=.90, h=.0115):
    """5 의 껍질: 앞뒤 모서리가 둥글고 옆구리가 도톰하게 부푼 두꺼운 과자. 앞에서 속이 찰 자리를 파냈다. 돌려주는 값: 점, 세모, 자른 면인가"""
    from shapely import contains_xy, prepare; from skimage.measure import marching_cubes
    prepare(g); rg = Region(lambda x, z: contains_xy(g, x.ravel(), z.ravel()).reshape(x.shape), (-.80, -1.12, .84, 1.12), .005); x, z, y = np.arange(-.84, .88, h), np.arange(-1.16, 1.16, h), np.arange(-.09, depth + .10, h); X, Z = np.meshgrid(x, z, indexing='ij'); s = rg.sd(X.ravel(), Z.ravel()).reshape(X.shape)[..., None]; Y = y[None, None]; P = np.stack(np.broadcast_arrays(X[..., None], Y, Z[..., None]), -1)
    q = np.stack([X, Z, 0 * X], -1); s = s + (.010 * nz(q, .8, (4, 0, 1)) + .005 * nz(q, 2.1, (1, 6, 0)))[..., None]; a = s + .050 * np.maximum(np.sin(np.pi * np.clip(Y / depth, 0, 1)), 0) ** .75; puff = .019 * np.maximum(np.sin(np.pi * np.clip((s - .012) / (BAND - .012), 0, 1)), 0) ** .8; f = Y + puff; k = depth - Y
    def both(a, b, r): return np.where((a < r) & (b < r), r - np.hypot(np.minimum(a - r, 0), np.minimum(b - r, 0)), np.minimum(a, b))
    wob = (.010 * nz(q, 2.4, (0, 3, 2)))[..., None]; hole = np.minimum(s - BAND - wob, .26 - Y); t = both(both(a, f, .070), k, .17); m = np.clip(.5 + .5 * (t + hole) / .016, 0, 1); t = -hole * m + t * (1 - m) - .016 * m * (1 - m); t = t + .0050 * nz(P, 1.3, (2, 7, 1)) + .0014 * nz(P, 4.4, (1, 2, 8)) + (.0045 * ss(.75, 1.7, nz(P, 7.5, (4, 3, 9))) + .0022 * nz(P, 15., (4, 8, 1))) * ss(.03, .10, Y); v, fc, _, _ = marching_cubes(t.astype('f4'), 0., spacing=(h, h, h)); v = v + [x[0], z[0], y[0]]; v = v[:, [0, 2, 1]]
    if np.einsum('ij,ij->i', v[fc[:, 0]], np.cross(v[fc[:, 1]], v[fc[:, 2]])).sum() < 0: fc = fc[:, ::-1]
    d = rg.sd(v[:, 0], v[:, 2]); return v.astype('f4'), fc.astype('i4'), (ss(-.005, .050, d) * ss(.075, .030, v[:, 1])).astype('f4')
