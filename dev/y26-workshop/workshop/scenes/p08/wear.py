"""8장의 두 선수: 관절 자리 -> 몸(부피) -> 옷은 진짜 천처럼 셈해서 입힌다(중력에 늘어지고, 허벅지와 팔에 걸려 주름이 진다).
  parts = made()     [(이름, V, F, 재질이름, 속성)] 두 선수. 원점 = 두 사람 발 사이, +x 화면 오른쪽, 카메라는 -y 쪽. 셈한 값은 wear.npz 에 남긴다
  python wear.py [O|Y|+]     다시 셈한다(하나씩 따로 셈했으면 + 로 합친다)"""
import sys, os, math, time; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', os.path.dirname(os.path.abspath(__file__))]
import numpy as np, numba as nb, people as P, fig
from people import Chain, union, iso, relax, smin, smax, noise, bounds, ik, _n, _rot
from fig import V3, UP, frame, folds, hand, boot, mesh_of
HERE = os.path.dirname(os.path.abspath(__file__))
# ---------------------------------------------------------------- 자세
def joints():
    """경기 뒤의 포옹. 가슴을 붙이고 곧게 서서 꼭 안는다. O(형): 등을 카메라(-y)로, 발끝을 조금 들고 이마를 동생의 어깨에 묻는다. 두 팔은 동생의 허리를 감는다.
    Q(동생): 마주 서서 얼굴을 형의 머리카락에 묻고, 오른손(화면 왼쪽)으로 형의 뒤통수를, 왼팔(화면 오른쪽)로 등을 감싼다"""
    O = dict(g=1.04, gl=1.05, face=V3(0, 1, 0), pel=V3(.004, -.165, .925), wai=V3(.002, -.163, 1.058), che=V3(-.006, -.138, 1.222), nek=V3(-.024, -.084, 1.394), hair='short', seed=1, hem=.048)
    Q = dict(g=1.00, gl=1.08, face=V3(0, -1, 0), pel=V3(-.012, .150, .975), wai=V3(-.008, .140, 1.114), che=V3(.000, .122, 1.284), nek=V3(.006, .088, 1.456), hair='curly', seed=5, hem=.070)
    O['Sl'], O['Sr'] = V3(-.190, -.108, 1.316), V3(.180, -.070, 1.330); Q['Sr'], Q['Sl'] = V3(-.204, .086, 1.432), V3(.224, .056, 1.430); O['Hl'], O['Hr'] = V3(-.092, -.160, .900), V3(.098, -.160, .900); Q['Hr'], Q['Hl'] = V3(-.112, .150, .948), V3(.090, .150, .948)
    O['Al'], O['liftl'], O['Tl'] = V3(-.112, -.185, .086), 0., V3(-.30, 1, 0); O['Ar'], O['liftr'], O['Tr'] = V3(.112, -.262, .118), 18., V3(.10, 1, 0); Q['Ar'], Q['liftr'], Q['Tr'] = V3(-.030, .230, .088), 0., V3(-.10, -1, 0); Q['Al'], Q['liftl'], Q['Tl'] = V3(.215, .130, .088), 0., V3(.42, -1, 0)
    O['hc'], O['RH'] = V3(-.122, .004, 1.540), frame(V3(-.26, .58, -.77), V3(-.25, .70, .60)); Q['hc'], Q['RH'] = V3(.026, .040, 1.652), frame(V3(-.44, -.34, -.92), V3(-.46, -.62, .40)); O['len'], Q['len'] = (.286, .250), (.316, .272)
    for J, th, sh, s in ((O, .425, .410, 1), (Q, .456, .440, -1)):
        for c in 'lr': J['K' + c], _ = ik(J['H' + c], J['A' + c], th, sh, (J['T' + c][0] * .5, s, .1))
    fO, fQ, fH = union(trunk(O)), union(trunk(Q)), union(skull(O, .010))
    def put(J, c, f, p, d, pole, k, curl, sp): W, J['hd' + c], J['hu' + c] = lay(f, p, d, k); J['E' + c], J['W' + c] = ik(J['S' + c], W, *J['len'], pole); J['hc' + c], J['sp' + c], J['hs' + c] = curl, sp, 1 if c == 'r' else -1
    put(Q, 'r', fH, V3(-.125, -.080, 1.530), V3(.42, -.10, .90), V3(-1, -.34, -.92), .016, .50, .42); put(Q, 'l', fO, V3(.050, -.300, 1.072), V3(-.97, 0, -.14), V3(1, -.05, 0), .032, .16, .34)
    put(O, 'r', fQ, V3(.030, .265, 1.170), V3(-.95, 0, .12), V3(.707, .25, -1.707), .026, .2, .4); put(O, 'l', fQ, V3(.010, .270, 1.250), V3(.95, 0, .12), V3(-1, 0, -.55), .026, .2, .4); return O, Q
def skull(J, k=0.):
    """머리통(머리카락 두께 k 를 더해)"""
    H, c = J['RH'], J['hc']; q = lambda *a: tuple(c + H @ np.array(a)); hx = H[:, 0]; return [(Chain([(*q(0, -.030, .026), .074 + k, .082 + k), (*q(0, .018, .026), .072 + k, .079 + k)], hx, 3), .02), (Chain([(*q(0, .030, -.032), .056 + k * .3, .058 + k * .3), (*q(0, .050, -.080), .038, .040)], hx, 4), .035)]
def lay(f, p, d, k=.016, it=14, ln=.085):
    """거리장 f 의 겉면에 손을 얹는다. p: 손바닥 한가운데, d: 손끝 방향, k: 살갗에서 떨어진 만큼 -> (손목, 손끝 방향, 손바닥이 보는 쪽)"""
    p = np.asarray(p, float); e = 1e-3; g = lambda p: _n(np.array([float(f((p + e * np.eye(3)[i])[None].astype('f4'))[0] - f((p - e * np.eye(3)[i])[None].astype('f4'))[0]) for i in range(3)])); d = _n(d)
    for _ in range(it): n = g(p); p = p - (float(f(p[None].astype('f4'))[0]) - k) * n * .8
    n = g(p); w = p - _n(d - (d @ n) * n) * ln
    for _ in range(it): m = g(w); w = w - (float(f(w[None].astype('f4'))[0]) - k * 1.6) * m * .8
    return w, _n(p - w), -n
HEAD = dict(O=(V3(-.122, .004, 1.540), frame(V3(-.26, .58, -.77), V3(-.25, .70, .60))))          # 형의 머리 자리와 방향(머리카락이 눕는 쪽)
# ---------------------------------------------------------------- 몸
def trunk(J, k=0.):
    """옷 속의 몸통(배를 살짝 넣은 채). k: 겉으로 부풀린 두께(m)"""
    g = J['g']; X = _n(np.cross(J['face'], UP)); pel, wai, che, nek = J['pel'], J['wai'], J['che'], J['nek']; up = che * .45 + nek * .55; r = lambda a, b: (a * g + k, b * g + k)
    ps = [(Chain([(*(pel + (pel - wai) * .62), *r(.150, .108)), (*pel, *r(.166, .118)), (*wai, *r(.142, .100)), (*che, *r(.164, .116)), (*up, *r(.150, .098)), (*(nek - _n(nek - che) * .025), *r(.076, .070)), (*(nek + _n(nek - che) * .03), *r(.056, .056))], X, 20), .03)]
    for c in 'lr': ps.append((Chain([(*(nek - UP * .012), *r(.048, .046)), (*(nek * .45 + J['S' + c] * .55 + UP * .012), *r(.046, .052)), (*(J['S' + c] + UP * .002), *r(.050, .054))], J['face'], 6), .035))
    return ps
def arm(J, c, k=0., whole=True):
    """팔 하나: 어깨 - 위팔(세모근, 두갈래근) - 팔꿈치 - 아래팔 - 손목"""
    g = J['g']; S, E, W = J['S' + c], J['E' + c], J['W' + c]; ex = _n(np.cross(E - S, W - E) + 1e-4 * UP); r = lambda a, b: (a * g + k, b * g + k)
    up = Chain([(*S, *r(.052, .055)), (*(S * .78 + E * .22), *r(.053, .058)), (*(S * .48 + E * .52), *r(.045, .051)), (*(S * .2 + E * .8), *r(.039, .042)), (*E, *r(.037, .040))], ex, 12)
    lo = Chain([(*E, *r(.037, .040)), (*(E * .78 + W * .22), *r(.042, .043)), (*(E * .5 + W * .5), *r(.037, .036)), (*(E * .2 + W * .8), *r(.0285, .0245)), (*W, *r(.0265, .0215))], ex, 12, cap=(None, .02)); return [(up, .015), (lo, .020)]
def thigh(J, c, K=None, k=0.):
    gl = J['gl']; H, Kn = J['H' + c], J['K' + c] if K is None else K; f = J['face']; X = _n(np.cross(f, UP)); r = lambda a, b: (a * gl + k, b * gl + k)
    return Chain([(*(H + (H - Kn) * .06), *r(.080, .086)), (*(H * .70 + Kn * .30), *r(.079, .087)), (*(H * .36 + Kn * .64 + f * .004), *r(.066, .073)), (*(H * .12 + Kn * .88 + f * .006), *r(.054, .058)), (*(Kn + f * .008), *r(.052, .055))], X, 14)
def body(J, h=.0085):
    """살이 보이는 데와 양말, 신발, 머리"""
    g, gl, f, seed = J['g'], J['gl'], J['face'], J['seed']; X = _n(np.cross(f, UP)); out = []; bk = -f; leg = []; sock = []; shoe = []
    for c in 'lr':
        Kn, A = J['K' + c], J['A' + c]; leg += [(thigh(J, c), .012), (Chain([(*(Kn + f * .008), .052 * gl, .055 * gl), (*(Kn * .90 + A * .10 + f * .003), .0475 * gl, .050 * gl), (*(Kn * .72 + A * .28 + bk * .012), .050 * gl, .055 * gl), (*(Kn * .60 + A * .40 + bk * .012), .046 * gl, .050 * gl)], X, 10), .012)]
        sock.append((Chain([(*(Kn * .875 + A * .125 + f * .002), .0530 * gl, .0555 * gl), (*(Kn * .84 + A * .16 + bk * .004), .0530 * gl, .0570 * gl), (*(Kn * .68 + A * .32 + bk * .016), .0550 * gl, .0625 * gl), (*(Kn * .42 + A * .58 + bk * .010), .0450 * gl, .0495 * gl), (*(Kn * .16 + A * .84), .0355 * gl, .0400 * gl), (*(A + UP * .004), .0365 * gl, .0425 * gl)], X, 18, disp=lambda v_, th, p, q: .0011 * noise(q, (3., 3., 14.), (seed, 1, 8)) + .0030 * np.exp(-((v_ - .010) / .008) ** 2), flat=(.006, None)), .006)); shoe += boot(A, J['T' + c], J.get('lift' + c, 0.), .98 * gl ** .5)[0]
    for nm, ps, hh, m in (('legs', leg, h, 'skin'), ('socks', sock, h * .8, 'socks'), ('boots', shoe, .0055, 'boots')): v, F = mesh_of(ps, hh); out.append((nm, v, F, m))
    v, F = mesh_of(arm(J, 'l') + arm(J, 'r'), h * .85); out.append(('arms', v, F, 'skin'))
    for c in 'lr': v, F = mesh_of(hand(J['W' + c], J['hd' + c], J['hu' + c], J['hs' + c], J['hc' + c], .92 * g, J['sp' + c]), .0040, band=.02); out.append(('hand' + c, v, F, 'skin'))
    H, c, nek = J['RH'], J['hc'], J['nek']; q = lambda *a: tuple(c + H @ np.array(a)); hx = H[:, 0]; base = nek - UP * .03; neck_ = Chain([(*q(0, -.028, -.035), .049, .056), (*(nek * .5 + (c + H @ V3(0, -.028, -.035)) * .5), .050 * g, .054 * g), (*base, .062 * g, .060 * g)], hx, 8)
    ps = [(Chain([(*q(0, -.020, .026), .072, .080), (*q(0, .018, .026), .071, .078)], hx, 3), .02), (Chain([(*q(0, .030, -.032), .056, .058), (*q(0, .050, -.080), .038, .040)], hx, 4), .035), (Chain([(*q(0, .088, .004), .010, .010), (*q(0, .106, -.026), .012, .012)], hx, 3), .014), (neck_, .03)]
    for s in (1, -1): ps.append((Chain([(*q(s * .077, -.012, .016), .008, .017), (*q(s * .075, -.004, -.026), .007, .010)], hx, 4), .006))
    v, F = mesh_of(ps, .006); out.append(('head', v, F, 'skin')); t, am, fr, low = dict(short=(.0125, .0036, 30., .112), curly=(.0100, .0034, 62., .088))[J['hair']]          # 형: 짧은 갈색 머리. 동생: 짧게 깎은 검은 곱슬
    nf = union([(neck_, .01)])
    def hf(p):
        l = (p - c) @ H; d = np.sqrt((l[:, 0] / (.074 + t)) ** 2 + ((l[:, 1] + .004) / (.100 + t)) ** 2 + ((l[:, 2] - .026) / (.082 + t * 1.25)) ** 2); d = smin((d - 1) * .085, nf(p.astype('f4')) - t * .55, .02) - am * noise(p, (fr, fr, fr), (seed, 3, 3)) * .6 - am * .5 * noise(p, (fr * .4,) * 3, (3, seed, 1))
        line = l[:, 1] * .80 - (l[:, 2] - .052) * .62 - .036 + .004 * noise(p, (45., 45., 45.), (seed, 6, 2)); return np.maximum(smax(d, line, .010), smax(-low - l[:, 2] - l[:, 1] * .35, np.full(len(l), -1., 'f4'), .01)).astype('f4')
    v, F = iso(hf, c - .17, c + .17, .0048, .02); out.append(('hair', relax(v, F, 1), F, 'hair')); return out
# ---------------------------------------------------------------- 옷본: 몸보다 넉넉한 겉면을 고른 네모 그물로 뽑아 목·소매·밑단을 자른다
def nets(field, lo, hi, h):
    """겉면을 고른 네모 그물로(칸마다 점 하나)"""
    lo = np.asarray(lo, float); n = np.ceil((np.asarray(hi) - lo) / h).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype('f4'); D = np.concatenate([field(q) for q in np.array_split(g.reshape(-1, 3), 24)]).reshape(n); s = D < 0; C = tuple(m - 1 for m in n); acc = np.zeros((*C, 3)); cnt = np.zeros(C)
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3; i0 = [slice(None)] * 3; i1 = [slice(None)] * 3; i0[a] = slice(0, -1); i1[a] = slice(1, None); A, B = D[tuple(i0)], D[tuple(i1)]; x = (A < 0) != (B < 0); t = np.where(x, A / np.where(x, A - B, 1), 0); P0 = g[tuple(i0)].astype(float).copy(); P0[..., a] += t * h
        for db in (0, 1):
            for dc in (0, 1):
                j = [slice(None)] * 3; j[b] = slice(db, n[b] - 1 + db); j[c] = slice(dc, n[c] - 1 + dc); acc += np.where(x[tuple(j)][..., None], P0[tuple(j)], 0); cnt += x[tuple(j)]
    act = cnt > 0; ids = -np.ones(C, int); ids[act] = np.arange(act.sum()); V = acc[act] / cnt[act][:, None]; F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3; i0 = [slice(None)] * 3; i1 = [slice(None)] * 3; i0[a] = slice(0, -1); i1[a] = slice(1, None); x = s[tuple(i0)] != s[tuple(i1)]; q = np.argwhere(x); q = q[(q[:, b] > 0) & (q[:, c] > 0) & (q[:, b] < n[b] - 1) & (q[:, c] < n[c] - 1)]; e = np.eye(3, dtype=int); f = np.stack([ids[tuple((q - db * e[b] - dc * e[c]).T)] for db, dc in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); f = np.where(s[tuple(q.T)][:, None], f, f[:, ::-1]); F.append(f)
    return V, np.concatenate(F)
def smooth(V, F, it, lam=.5, mu=-.52, fix=None):
    from scipy import sparse
    n = len(V); e = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]); A = sparse.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1); V = V.copy(); w = 1. if fix is None else (~fix)[:, None].astype(float)
    for _ in range(it):
        for l in (lam, mu) if mu else (lam,): V += w * l * (A @ V / d[:, None] - V)
    return V
def cut(V, F, drop):
    """drop(점) 이 참인 쪽을 잘라 낸다. 가장 큰 덩이만 남긴다"""
    from scipy import sparse; from scipy.sparse.csgraph import connected_components as cc
    F = F[~drop(V[F].mean(1))]; e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); _, l = cc(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V)))); k = np.bincount(l[F[:, 0]]).argmax(); F = F[l[F[:, 0]] == k]; u = np.unique(F); m = -np.ones(len(V), int); m[u] = np.arange(len(u)); return V[u], m[F]
def border(F):
    e = np.sort(np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.unique(q[c == 1])
# ---------------------------------------------------------------- 천 셈: 잘게 나눈 시간마다 실의 길이를 맞춘다(XPBD). 몸은 거리장이라 뚫리지 않는다
@nb.njit(cache=True, fastmath=True)
def _sample(G, o, n0, n1, n2, lx, ly, lz, h, x, y, z):
    """거리장의 값과 기울기. 상자 밖이면 9"""
    u, v, w = (x - lx) / h, (y - ly) / h, (z - lz) / h
    if u < 0 or v < 0 or w < 0 or u >= n0 - 1 or v >= n1 - 1 or w >= n2 - 1: return 9., 0., 0., 0.
    i, j, k = int(u), int(v), int(w); a, b, c = u - i, v - j, w - k; q = o + (i * n1 + j) * n2 + k; s1 = n2; s0 = n1 * n2
    d000, d001, d010, d011 = G[q], G[q + 1], G[q + s1], G[q + s1 + 1]; d100, d101, d110, d111 = G[q + s0], G[q + s0 + 1], G[q + s0 + s1], G[q + s0 + s1 + 1]
    e00, e01, e10, e11 = d000 + (d100 - d000) * a, d001 + (d101 - d001) * a, d010 + (d110 - d010) * a, d011 + (d111 - d011) * a; f0, f1 = e00 + (e10 - e00) * b, e01 + (e11 - e01) * b
    gx = ((d100 - d000) * (1 - b) * (1 - c) + (d101 - d001) * (1 - b) * c + (d110 - d010) * b * (1 - c) + (d111 - d011) * b * c) / h; gy = ((e10 - e00) * (1 - c) + (e11 - e01) * c) / h; gz = (f1 - f0) / h; return f0 + (f1 - f0) * c, gx, gy, gz
@nb.njit(cache=True, fastmath=True)
def _self(X, W, home, gap, h):
    """제 천끼리 뚫지 않게: 옷본에서 먼 점끼리 gap 안으로 오면 떼어 놓는다"""
    n = len(X); lo0, lo1, lo2 = X[:, 0].min(), X[:, 1].min(), X[:, 2].min(); c = gap; m = 1 << 15; head = np.full(m, -1, np.int64); nxt = np.full(n, -1, np.int64); key = lambda a, b, d: ((a * 73856093) ^ (b * 19349663) ^ (d * 83492791)) & (m - 1)
    I = np.empty((n, 3), np.int64)
    for i in range(n): I[i, 0], I[i, 1], I[i, 2] = int((X[i, 0] - lo0) / c), int((X[i, 1] - lo1) / c), int((X[i, 2] - lo2) / c); k = key(I[i, 0], I[i, 1], I[i, 2]); nxt[i] = head[k]; head[k] = i
    for i in range(n):
        for a in range(-1, 2):
            for b in range(-1, 2):
                for d in range(-1, 2):
                    j = head[key(I[i, 0] + a, I[i, 1] + b, I[i, 2] + d)]
                    while j >= 0:
                        if j > i:
                            x, y, z = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; r2 = x * x + y * y + z * z
                            if r2 < gap * gap and r2 > 1e-14:
                                hx, hy, hz = home[i, 0] - home[j, 0], home[i, 1] - home[j, 1], home[i, 2] - home[j, 2]
                                if hx * hx + hy * hy + hz * hz > 6.5 * h * h:
                                    r = math.sqrt(r2); w = W[i] + W[j]
                                    if w > 0: q = .5 * (gap - r) / r / w; X[i, 0] += W[i] * q * x; X[i, 1] += W[i] * q * y; X[i, 2] += W[i] * q * z; X[j, 0] -= W[j] * q * x; X[j, 1] -= W[j] * q * y; X[j, 2] -= W[j] * q * z
                        j = nxt[j]
@nb.njit(cache=True, fastmath=True)
def _run(X, V, W, E, L, A, G, off, dim, lo, gh, thick, mu, M0, M1, steps, dt, grav, damp, home, gap, h, every):
    """M0, M1: 부딪히는 몸마다 (3,4) 로컬 -> 월드, 이 토막의 처음과 끝"""
    n = len(X); m = len(E); nc = len(off); P = np.empty_like(X); R = np.empty((nc, 3, 4)); Rp = np.empty((nc, 3, 4))
    for s in range(steps):
        t = (s + 1.) / steps; tp = s / steps
        for c in range(nc):
            for i in range(3):
                for j in range(4): R[c, i, j] = M0[c, i, j] + (M1[c, i, j] - M0[c, i, j]) * t; Rp[c, i, j] = M0[c, i, j] + (M1[c, i, j] - M0[c, i, j]) * tp
        k = 1. - damp * dt
        for i in range(n):
            P[i, 0], P[i, 1], P[i, 2] = X[i, 0], X[i, 1], X[i, 2]
            if W[i] > 0: V[i, 2] += grav * dt; X[i, 0] += V[i, 0] * k * dt; X[i, 1] += V[i, 1] * k * dt; X[i, 2] += V[i, 2] * k * dt
        for q in range(m):
            i, j = E[q, 0], E[q, 1]; w = W[i] + W[j]
            if w == 0: continue
            x, y, z = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; r = math.sqrt(x * x + y * y + z * z) + 1e-12; a = A[q]
            if a < 0:                                                    # 굽힘: 접히는 쪽만 버틴다
                if r > L[q]: continue
                a = -a
            g = (r - L[q]) / r / (w + a); X[i, 0] -= W[i] * g * x; X[i, 1] -= W[i] * g * y; X[i, 2] -= W[i] * g * z; X[j, 0] += W[j] * g * x; X[j, 1] += W[j] * g * y; X[j, 2] += W[j] * g * z
        if every and s % every == 0: _self(X, W, home, gap, h)
        for i in range(n):
            if W[i] == 0: continue
            for c in range(nc):
                r = R[c]; x, y, z = X[i, 0] - r[0, 3], X[i, 1] - r[1, 3], X[i, 2] - r[2, 3]; a, b, d_ = r[0, 0] * x + r[1, 0] * y + r[2, 0] * z, r[0, 1] * x + r[1, 1] * y + r[2, 1] * z, r[0, 2] * x + r[1, 2] * y + r[2, 2] * z
                d, gx, gy, gz = _sample(G, off[c], dim[c, 0], dim[c, 1], dim[c, 2], lo[c, 0], lo[c, 1], lo[c, 2], gh, a, b, d_)
                if d < thick[c]:
                    l = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9; gx, gy, gz = gx / l, gy / l, gz / l; nx, ny, nz = r[0, 0] * gx + r[0, 1] * gy + r[0, 2] * gz, r[1, 0] * gx + r[1, 1] * gy + r[1, 2] * gz, r[2, 0] * gx + r[2, 1] * gy + r[2, 2] * gz; pen = min(thick[c] - d, .004); X[i, 0] += nx * pen; X[i, 1] += ny * pen; X[i, 2] += nz * pen
                    p = Rp[c]; ox, oy, oz = X[i, 0] - (p[0, 0] * a + p[0, 1] * b + p[0, 2] * d_ + p[0, 3]) , X[i, 1] - (p[1, 0] * a + p[1, 1] * b + p[1, 2] * d_ + p[1, 3]), X[i, 2] - (p[2, 0] * a + p[2, 1] * b + p[2, 2] * d_ + p[2, 3])      # 몸이 이 걸음에 옮겨 간 만큼
                    bx, by, bz = r[0, 0] * a + r[0, 1] * b + r[0, 2] * d_ + r[0, 3] - (p[0, 0] * a + p[0, 1] * b + p[0, 2] * d_ + p[0, 3]), r[1, 0] * a + r[1, 1] * b + r[1, 2] * d_ + r[1, 3] - (p[1, 0] * a + p[1, 1] * b + p[1, 2] * d_ + p[1, 3]), r[2, 0] * a + r[2, 1] * b + r[2, 2] * d_ + r[2, 3] - (p[2, 0] * a + p[2, 1] * b + p[2, 2] * d_ + p[2, 3])
                    dx, dy, dz = X[i, 0] - P[i, 0] - bx, X[i, 1] - P[i, 1] - by, X[i, 2] - P[i, 2] - bz; e = dx * nx + dy * ny + dz * nz; dx -= e * nx; dy -= e * ny; dz -= e * nz; f = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; k_ = 1. if f < mu[c] * pen * 3 else mu[c] * pen / f; X[i, 0] -= k_ * dx; X[i, 1] -= k_ * dy; X[i, 2] -= k_ * dz
        for i in range(n):
            for j in range(3): V[i, j] = (X[i, j] - P[i, j]) / dt
            v = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2)
            if v > 4.: V[i, 0] *= 4. / v; V[i, 1] *= 4. / v; V[i, 2] *= 4. / v
def grid_of(parts, h=.008, pad=.05):
    """몸의 부피를 거리장 상자로"""
    f = union(parts); lo, hi = bounds([c for c, _ in parts], pad); n = np.ceil((hi - lo) / h).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype('f4').reshape(-1, 3); return np.concatenate([f(q) for q in np.array_split(g, 20)]).astype(np.float64), lo, n
def springs(V, F, grow, shear, bend):
    """실(변), 어긋남(대각선), 굽힘(한 칸 건너)"""
    e = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); e = np.unique(e, axis=0); d = np.concatenate([F[:, [0, 2]], F[:, [1, 3]]]); adj = {}
    for f in F:
        for i in range(4): adj.setdefault((min(f[i], f[(i + 1) % 4]), max(f[i], f[(i + 1) % 4])), []).append((f[i], f[(i - 1) % 4], f[(i + 1) % 4], f[(i + 2) % 4]))
    b = []
    for q in adj.values():
        if len(q) == 2: (a1, p1, b1, r1), (a2, p2, b2, r2) = q; b += [(p1, r2), (r1, p2)] if a1 == b2 else [(p1, p2), (r1, r2)]
    b = np.array(b); ln = lambda e: np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); E = np.concatenate([e, d, b]); L = np.r_[ln(e), ln(d), ln(b)] * (1 + grow); A = np.r_[np.zeros(len(e)), np.full(len(d), shear), -np.full(len(b), bend)]; o = np.random.default_rng(1).permutation(len(E)); return E[o].astype(np.int64), L[o], A[o]
def simulate(V, F, fix, hard, plan, h, grow=0., shear=1.5, bend=12., gap=.0075, damp=1.5, dt=1 / 900., every=2, name='cloth', grav=-9.81, seed=0, stir=.006):
    """V, F: 옷본. fix: 붙들린 점. hard: [(부피 부품들, 두께, 마찰)]. plan: [(초, [몸마다 4x4 행렬])] 첫 줄은 시작 자리"""
    N_ = np.zeros_like(V); q = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); [np.add.at(N_, F[:, i], q) for i in range(4)]; nz = noise(V.astype('f4'), (16., 16., 9.), (seed, 3, 1)) + .7 * noise(V.astype('f4'), (30., 30., 18.), (seed, 8, 5)); X = V.astype(np.float64) + _n1(N_) * (stir * nz * ~fix)[:, None]; W = np.where(fix, 0., 1.)          # 옷본을 살짝 구겨 놓고 시작한다: 남는 천이 고르게 부풀지 않고 주름으로 접힌다
    E, L, A = springs(V, F, grow, shear, bend); gs = [p if isinstance(p, tuple) else grid_of(p) for p, _, _ in hard]; off = np.r_[0, np.cumsum([len(g[0]) for g in gs])][:-1].astype(np.int64); G = np.concatenate([g[0] for g in gs]); dim = np.array([g[2] for g in gs], np.int64); lo = np.array([g[1] for g in gs]); th, mu = np.array([p[1] for p in hard]), np.array([p[2] for p in hard]); Vv = np.zeros_like(X); m34 = lambda M: np.array([np.array(q)[:3] for q in M], float); t0 = time.time(); a = m34(plan[0][1])
    for sec, M in plan[1:]:
        b = m34(M); n = max(1, int(round(sec / dt))); k = max(1, n // 40 if np.abs(a - b).max() > 1e-9 else 1); c0 = a
        for i in range(k): c1 = a + (b - a) * (i + 1) / k; _run(X, Vv, W, E, L, A, G, off, dim, lo, .008, th, mu, c0, c1, n // k, dt, grav, damp, V.astype(np.float64), gap, h, every); c0 = c1
        a = b
    print(f'  {name}: 점 {len(V)}, 실 {len(E)}, {time.time() - t0:.1f}초, 움직임 {np.linalg.norm(X - V, axis=1).mean() * 100:.1f}cm, 남은 빠르기 {np.linalg.norm(Vv, axis=1).mean() * 100:.1f}cm/s', flush=True); return X
def turn_about(p, a, b):
    """점 p 를 축으로 방향 a 를 b 로 돌리는 행렬"""
    a, b = _n(a), _n(b); v = np.cross(a, b); c = float(a @ b); K_ = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K_ + K_ @ K_ / (1 + c + 1e-9); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.asarray(p) - R @ np.asarray(p); return M
def shift(v): M = np.eye(4); M[:3, 3] = v; return M
def snap(V, F, planes):
    """잘린 가장자리를 평면에 딱 붙인다: 밑단이 톱니지지 않는다. planes: [(점, 방향, 닿는 반지름)]"""
    V = V.copy(); b = border(F); on = np.zeros(len(b), int) - 1; best = np.full(len(b), 9.)
    for i, (e, d, r) in enumerate(planes): k = np.abs((V[b] - e) @ d) + np.where(np.linalg.norm(V[b] - e, axis=1) < r, 0, 5.); m = k < best; best[m] = k[m]; on[m] = i
    for i, (e, d, r) in enumerate(planes): j = b[(on == i) & (best < .03)]; V[j] -= ((V[j] - e) @ d)[:, None] * d
    fix = np.zeros(len(V), bool); fix[b] = True; return smooth(V, F, 4, fix=fix)
def hips(J, k=0.):
    g = J['g']; pel, wai = J['pel'], J['wai']; ax = _n(wai - pel); X = _n(np.cross(J['face'], UP)); return Chain([(*(pel + ax * .13), .148 * g + k, .104 * g + k), (*(pel + ax * .02), .174 * g + k, .130 * g + k), (*(pel - ax * .070), .168 * g + k, .130 * g + k)], X, 10, cap=(.02, .05)), ax, X
def shorts(J, h=.0105, length=.68, rest=1.):
    """반바지: 다리를 거의 곧게 내린 채 입혀 놓고, 허벅지가 제자리로 움직이며 천을 끌고 간다"""
    g, gl = J['g'], J['gl']; pel, wai = J['pel'], J['wai']; hp, ax, X = hips(J); parts = [(hp, .03)]; legs = []; hems = []; top = pel + (wai - pel) * .52
    for c in 'lr':
        H, Kn = J['H' + c], J['K' + c]; d1 = _n(Kn - H); s_ = 1 if (H - pel) @ X > 0 else -1; d0 = _n(d1 * .30 - ax * .70 + X * s_ * .10); L = np.linalg.norm(Kn - H); e = H + d0 * L * length; o = X * s_
        parts.append((Chain([(*(H - d0 * .01 + o * .004), .092 * gl, .108 * gl), (*(H * .5 + e * .5 + o * .008), .093 * gl, .102 * gl), (*(e + o * .010), .094 * gl, .100 * gl), (*(e + d0 * .05 + o * .010), .094 * gl, .100 * gl)], X, 14), .014)); hems.append((e, d0)); legs.append((c, H, d0, d1, L))
    f = union(parts); lo, hi = bounds([p for p, _ in parts], .0); V, F = nets(f, lo, hi, h); V = smooth(V, F, 6)
    def drop(p): out = (p - top) @ ax > 0; q = np.stack([(p - e) @ d for e, d in hems], 1); near = np.stack([np.linalg.norm(p - e, axis=1) for e, d in hems], 1).argmin(1); return out | (q[np.arange(len(p)), near] > 0)
    V, F = cut(V, F, drop); V = snap(V, F, [(top, ax, .4)] + [(e, d, .15) for e, d in hems]); fix = (V - top) @ ax > -.022; I = np.eye(4); hard = [(trunk(J), .004, .5)]; t_ = (0., .35, .7, 1.); mv = [[I] for _ in t_]
    for c, H, d0, d1, L in legs:
        hard.append(([(thigh(J, c), .01)], .004, .45))
        for i, u in enumerate(t_): mv[i].append(turn_about(H, d1, _n(d0 * (1 - u) + d1 * u)))
    R = simulate(V, F, fix, hard, [(0, mv[0]), (.25, mv[1]), (.25, mv[2]), (.25, mv[3]), (rest, mv[3])], h, grow=.040, bend=40., name='shorts', seed=J['seed'] + 9); return V, R, F
def shell(V, F, top, ax, h=.008, pad=.03):
    """셈이 끝난 천(반바지)의 겉을 거리장으로: 윗옷이 그 위에 걸친다"""
    from scipy.spatial import cKDTree
    n = np.zeros_like(V); q = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); [np.add.at(n, F[:, i], q) for i in range(4)]; n = _n1(n); c, m = V[F].mean(1), _n1(q); P_, N_ = np.r_[V, c], np.r_[n, m]; o = P_.mean(0); rad = P_ - o - ((P_ - o) @ ax)[:, None] * ax
    if ((N_ * rad).sum(1) > 0).mean() < .5: N_ = -N_
    T = cKDTree(P_); lo, hi = V.min(0) - pad, V.max(0) + pad; k = np.ceil((hi - lo) / h).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(k[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); d, i = T.query(g, k=5); w = 1 / (d + 1e-4); s_ = (((g[:, None] - P_[i]) * N_[i]).sum(-1) * w).sum(1) / w.sum(1); s_ = np.where(np.abs(d[:, 0]) > .03, np.sign(s_) * d[:, 0], s_); s_ = np.where((s_ < -.035) | ((g - top) @ ax > .004), 9., s_); return s_.astype(np.float64), lo, k
def _n1(v): return v / np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]
def limb(J, c): return arm(J, c) + hand(J['W' + c], J['hd' + c], J['hu' + c], J['hs' + c], J['hc' + c], .92 * J['g'], J['sp' + c])
def gap_of(J, parts):
    """상대의 팔·손(살갗)이나 머리와 제 몸통 사이의 틈, 그것이 다가오는 쪽"""
    f = union(trunk(J)); q = []
    for ch, _ in parts: q.append(np.c_[ch.c, np.minimum(ch.a, ch.b)])
    q = np.concatenate(q); d = f(q[:, :3].astype('f4')) - q[:, 3]; i = np.argsort(d)[:12]; e = 1e-3; G = np.stack([(f((q[i, :3] + e * np.eye(3)[k]).astype('f4')) - f((q[i, :3] - e * np.eye(3)[k]).astype('f4'))) / (2 * e) for k in range(3)], 1); return d.min(), _n(G.mean(0))
def number(V, c_, che, J, hi=.216, up=.032, du=-.018):
    """등번호 10: 옷본에서 숫자의 가장자리까지의 거리(m, + 안쪽). 등을 따라 둥글게 잰다"""
    import cv2
    k = 2000.; w, m = .30, .06; W_, H_ = int((w + 2 * m) * k), int((hi + 2 * m) * k); im = np.zeros((H_, W_), np.uint8); s_ = .047; X0 = m + (w - .254) / 2; T = m; p = lambda *q: np.array([[int(x * k), int(y * k)] for x, y in q], np.int32)
    [cv2.fillPoly(im, [q], 255) for q in (p((X0 + .042, T), (X0 + .042 + s_, T), (X0 + .042 + s_, T + hi), (X0 + .042, T + hi)), p((X0 + .050, T), (X0, T + .044), (X0, T + .092), (X0 + .050, T + .060)))]; x0 = X0 + .042 + s_ + .030; x1 = X0 + .254
    def rr(a, b, c, d, r, v): cv2.rectangle(im, (int((a + r) * k), int(c * k)), (int((b - r) * k), int(d * k)), v, -1); cv2.rectangle(im, (int(a * k), int((c + r) * k)), (int(b * k), int((d - r) * k)), v, -1); [cv2.circle(im, (int(x * k), int(y * k)), int(r * k), v, -1) for x in (a + r, b - r) for y in (c + r, d - r)]
    rr(x0, x1, T, T + hi, .056, 255); rr(x0 + s_, x1 - s_, T + s_, T + hi - s_, (x1 - x0 - 2 * s_) / 2 * .98, 0); D = (cv2.distanceTransform(im, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - im, cv2.DIST_L2, 5)) / k
    f = J['face']; x, y = V[:, 0] - c_[:, 0], (V[:, 1] - c_[:, 1]) * f[1]; ph = np.arctan2(x / .19, -y / .145); u = .172 * ph + du; v = che[2] + up + hi / 2 - V[:, 2]; r = cv2.remap(D.astype(np.float32), ((u + w / 2 + m) * k).astype(np.float32)[None], ((v + m) * k).astype(np.float32)[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0]; return np.where(np.abs(ph) < 1.5, r, -.05)
def marks(J, V, hem, ax, nek, an, col, own, cuts):
    """옷본에 무늬를 찍는다: 빨간 옷의 노란 테, 줄무늬와 등번호"""
    pel, wai, che = J['pel'], J['wai'], J['che']
    if J['hair'] == 'curly':                                       # 빨간 옷의 노란 줄: 목둘레와 소매 끝
        st = np.where(((V - col) @ an > -.019) & (np.linalg.norm(V - col, axis=1) < .12), 1., -1.)
        for e, d in cuts: st = np.maximum(st, np.where((np.linalg.norm(V - e, axis=1) < .13), np.clip(((V - e) @ d + .022) / .006, -1, 1), -1.))
    else:                                                          # 세로줄: 몸통은 등뼈 둘레의 각으로, 소매는 팔 둘레로
        A_ = np.stack([hem - ax * .1, pel, wai, che, nek, nek + an * .1]); c_ = np.stack([np.interp(V[:, 2], A_[:, 2], A_[:, i]) for i in (0, 1)], 1); st = np.sin(7 * np.arctan2((V[:, 1] - c_[:, 1]) * .82, V[:, 0] - c_[:, 0])); num = number(V, c_, che, J)
        for (c, S, d0, d1), (e, _) in zip(own, cuts): q = V - S; k = q @ d0; ra = np.linalg.norm(q - k[:, None] * d0, axis=1); e1 = _n(np.cross(d0, UP)); e2 = np.cross(d0, e1); st = np.where((k > .012) & (ra < .115), np.sin(3 * np.arctan2(q @ e2, q @ e1) + .8), st)
        st = np.stack([st, num], 1)
    return st
def jersey(J, o, sh, h=.0092, rest=1.0, sleeve=.62, stamp=False):
    """윗옷: 팔을 조금 내린 채 입혀 놓고, 팔이 제자리로 올라가며 천을 끌고, 상대의 가슴과 팔이 다가와 천을 누른다"""
    g = J['g']; pel, wai, che, nek = J['pel'], J['wai'], J['che'], J['nek']; ax = _n(wai - pel); X = _n(np.cross(J['face'], UP)); upc = che * .45 + nek * .55; an = _n(nek - che); hem = pel - ax * J['hem']; col = nek - an * .004; r = lambda a, b: (a * g, b * g)
    ps = [(Chain([(*(hem - ax * .05), *r(.190, .152)), (*hem, *r(.190, .152)), (*pel, *r(.188, .150)), (*wai, *r(.176, .138)), (*che, *r(.186, .140)), (*upc, *r(.168, .114)), (*(nek - an * .040), *r(.094, .080)), (*nek, *r(.068, .066)), (*(nek + an * .04), *r(.064, .064))], X, 24), .03)]; own = []; cuts = []
    for c in 'lr':
        S, E = J['S' + c], J['E' + c]; d1 = _n(E - S); s_ = 1 if (S - nek) @ X > 0 else -1; o_ = X * s_; d0 = _n(d1 * .45 - an * .45 + o_ * .55 + J['face'] * .10); L = np.linalg.norm(E - S); e = S + d0 * L * sleeve; ex = _n(np.cross(d0, J['face']) + 1e-3 * UP)
        ps.append((Chain([(*(nek - UP * .010), *r(.058, .056)), (*(nek * .45 + S * .55 + UP * .012), *r(.056, .062)), (*(S + UP * .002), *r(.062, .068))], J['face'], 6), .035)); ps.append((Chain([(*(S - d0 * .03), *r(.072, .078)), (*(S + d0 * L * .3), *r(.074, .080)), (*e, *r(.074, .080)), (*(e + d0 * .05), *r(.074, .080))], ex, 12), .035)); own.append((c, S, d0, d1)); cuts.append((e, d0))
    f = union(ps); lo, hi = bounds([p for p, _ in ps], .0); V, F = nets(f, lo, hi, h); V = smooth(V, F, 6)
    def drop(p): z = np.linalg.norm(p - col, axis=1) < .13; out = ((p - hem) @ ax < 0) | (((p - col) @ an > 0) & z); 
    def drop(p):
        out = ((p - hem) @ ax < 0) | (((p - col) @ an > 0) & (np.linalg.norm(p - col, axis=1) < .13))
        for e, d in cuts: out |= ((p - e) @ d > 0) & (np.linalg.norm(p - e, axis=1) < .16)
        return out
    V, F = cut(V, F, drop); V = snap(V, F, [(hem, ax, .4), (col, an, .11)] + [(e, d, .13) for e, d in cuts]); fix = ((V - col) @ an > -.016) & (np.linalg.norm(V - col, axis=1) < .11); I = np.eye(4); R = None
    if stamp: return V, R, F, marks(J, V, hem, ax, nek, an, col, own, cuts)          # 무늬만 다시 찍는다
    hard = [(trunk(J), .004, .5), (shell(*sh, pel + (wai - pel) * .52, ax), .004, .3)]; A0, A1, A2, A3 = [I, I], [I, I], [I, I], [I, I]
    for c, S, d0, d1 in own: hard.append((arm(J, c)[:1], .004, .45)); [M.append(turn_about(S, d1, _n(d0 * (1 - u) + d1 * u))) for M, u in ((A0, 0.), (A1, .5), (A2, 1.), (A3, 1.))]
    hard.append((trunk(o, .006), .004, .3)); away = J['face'] * .13; [M.append(shift(away * k)) for M, k in ((A0, 1.), (A1, 1.), (A2, .45), (A3, 0.))]
    for nm, q in [(c, limb(o, c)) for c in 'lr'] + ([('head', skull(o, .008))] if o['hc'][2] < J['hc'][2] else []): d, n = gap_of(J, q); print('   틈', nm, round(d * 1000, 1), 'mm', n.round(2)); hard.append((q, .0035, .5)); [M.append(shift(n * .12 * k)) for M, k in ((A0, 1.), (A1, 1.), (A2, .6), (A3, 0.))]
    R = simulate(V, F, fix, hard, [(0, A0), (.30, A1), (.30, A2), (.40, A3), (rest, A3)], h, grow=.055, bend=45., dt=1 / 1100., name='jersey', seed=J['seed'], gap=.0068)
    return V, R, F, marks(J, V, hem, ax, nek, an, col, own, cuts)
# ---------------------------------------------------------------- 둘을 만들어 남긴다
def make(only='OY'):
    O, Q = joints(); out = []
    for n, J, o in (('O.', O, Q), ('Y.', Q, O)):
        if n[0] not in only: continue
        _, A, Fa = shorts(J); _, B, Fb, st = jersey(J, o, (A, Fa)); out += [(n + 'jersey', B, Fb, 'jersey' + n[0], st), (n + 'shorts', A, Fa, 'shorts' + n[0], None)] + [(n + a, v, f, (m + 'O' if n[0] == 'O' else m) if m == 'skin' else m + n[0], None) for a, v, f, m in body(J)]
    return out
def again():
    """천은 셈해 둔 그대로 두고, 몸(머리카락, 손)과 옷의 무늬만 다시 만든다"""
    O, Q = joints(); old = {n: (v, F, m, st) for n, v, F, m, st in made()}; out = []
    for n, J, o in (('O.', O, Q), ('Y.', Q, O)):
        V, _, F, st = jersey(J, o, None, stamp=True); v = old[n + 'jersey'][0]; assert len(V) == len(v); out += [(n + 'jersey', v, F, 'jersey' + n[0], st), (n + 'shorts', *old[n + 'shorts'])] + [(n + a, v_, f, m + n[0], None) for a, v_, f, m in body(J)]
    keep(out, os.path.join(HERE, 'wear.npz')); return out
def keep(p, f):
    d = dict(n=len(p))
    for i, (n, v, F, m, st) in enumerate(p):
        d[f'n{i}'], d[f'v{i}'], d[f'f{i}'], d[f'm{i}'] = n, np.asarray(v, 'f4'), np.asarray(F, np.uint32), m
        if st is not None: d[f's{i}'] = np.asarray(st, 'f4')
    np.savez_compressed(f + '.tmp.npz', **d); os.replace(f + '.tmp.npz', f)
def made(f=os.path.join(HERE, 'wear.npz')):
    if not os.path.exists(f): keep(make(), f)
    z = np.load(f, allow_pickle=False); return [(str(z[f'n{i}']), z[f'v{i}'].astype('f4'), z[f'f{i}'].astype(np.int64), str(z[f'm{i}']), z[f's{i}'].astype('f4') if f's{i}' in z else None) for i in range(int(z['n']))]
if __name__ == '__main__':
    t = time.time(); only = sys.argv[1] if len(sys.argv) > 1 else 'OY'; f = os.path.join(HERE, 'wear.npz' if only == 'OY' else f'wear-{only}.npz')
    if only == '=': p = again()
    elif only == '+':                                                # 따로 셈한 둘을 합친다
        p = [q for c in 'OY' for q in made(os.path.join(HERE, f'wear-{c}.npz'))]; keep(p, os.path.join(HERE, 'wear.npz'))
    else: p = make(only); keep(p, f)
    print('모두', round(time.time() - t, 1), '초', sum(len(q[1]) for q in p), '점')
