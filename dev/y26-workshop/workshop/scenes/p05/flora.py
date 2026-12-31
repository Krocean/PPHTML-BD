"""소나무(붉은 소나무: 굽은 줄기, 구름 같은 잎뭉치), 풀, 바위. K 그물/머리카락 곡선으로"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k']
import k26 as K, numpy as np, bpy
_M = {}
def mat(key, f):
    m = _M.get(key)
    try:
        if m and m.name: return m
    except ReferenceError: pass
    _M[key] = f(); return _M[key]
def bark():
    def f():
        n = K.N('bark'); c = n.coord(); v = n('TexVoronoi', Vector=n('Mapping', [c, None, None, (9, 9, 3.2)]), Scale=1.6, feature='DISTANCE_TO_EDGE'); t = n('TexNoise', Vector=c, Scale=7, Detail=8, Roughness=.65); p = n.math('ADD', n.ramp(v.outputs[0], (.0, 0.), (.16, 1.)).outputs[0], n.math('MULTIPLY', t.outputs[0], .6))
        col = n.mix(n.map(p, .3, 1.5), (.016, .009, .006), (.150, .068, .038)); return n.out(n.bsdf(Base_Color=col, Roughness=.86, Normal=n.bump(p, .9, .03)))
    return mat('bark', f)
def needle():
    def f():
        n = K.N('needle'); i = n('HairInfo'); col = n.mix(i.outputs['Random'], (.030, .055, .022), (.075, .105, .040)); d = n('BsdfDiffuse', Color=col); t = n('BsdfTranslucent', Color=n.mix(i.outputs['Random'], (.060, .110, .035), (.150, .180, .060))); g = n('BsdfGlossy', Color=(.5, .5, .5), Roughness=.35); return n.out(n('MixShader', [.10, n('MixShader', [.45, d, t]), g]))
    return mat('needle', f)
def tube(path, rad, nu=10):
    p = np.asarray(path, float); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; x = np.array([1., 0, 0]) if abs(T[0][0]) < .8 else np.array([0, 1., 0]); X = []
    for t in T: x = x - (x @ t) * t; x /= np.linalg.norm(x); X.append(x)
    X = np.array(X); Y = np.cross(T, X); a = np.linspace(0, 2 * np.pi, nu, endpoint=False); r = np.broadcast_to(rad, (len(p),)); V = p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]); n = len(p); u, v = np.meshgrid(np.arange(nu), np.arange(n - 1)); q = v * nu + u; b = v * nu + (u + 1) % nu; return V.reshape(-1, 3), np.stack([q, b, b + nu, q + nu], -1).reshape(-1, 4)
def join(L):
    V, F, n = [], [], 0
    for v, f in L: V.append(v); F.append(f + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)
def bez(P, n):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(t, P)(np.linspace(0, t[-1], n))
def pine(name, seed=0, H=7., lean=(.8, 0), r0=.20, limbs=12, start=.42, spread=2.6, pads=5, shoots=70, needles=26, droop=.12, flat=.36, rad=.0019, aim=None, ln=(.085, .135), arms=()):
    """원점에 뿌리. 돌려주는 값: 빈 물체(줄기 + 잎). aim: (방위각, 세기) 그쪽으로 가지가 길다. arms: 손으로 놓는 큰 가지 [(줄기의 높이 0..1, [(x,y,z) ...]줄기에서 잰 점들)]"""
    g = np.random.default_rng(seed); n = 9; z = np.linspace(0, 1, n); bend = np.cumsum(g.normal(0, .055, (n, 2)) * H * .5, 0) * np.sin(z * 2.2)[:, None]; tr = np.c_[lean[0] * z ** 1.3 * H * .16 + bend[:, 0], lean[1] * z ** 1.3 * H * .16 + bend[:, 1], z * H]; tr = bez(tr, 60); tr -= tr[0]; tu = np.linspace(0, 1, 60); R = r0 * (1 - .80 * tu ** 1.1); R *= 1 + .35 * np.exp(-tu / .03); parts = [tube(tr, R, 14)]; shoot = []
    def pad(c, w, parent):
        parts.append(tube(bez([parent, (parent + c) / 2 + [0, 0, -.05 * w], c], 8), np.linspace(.020, .009, 8) * max(w, .5), 5)); ns = int(shoots * (w / .6) ** 1.6) + 10; p = g.normal(0, 1, (ns, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p *= g.uniform(.15, 1, ns)[:, None] ** .5; r = np.hypot(p[:, 0], p[:, 1]); p[:, 2] = np.abs(p[:, 2]) * flat * (1.1 - .5 * r) - .12 * r ** 2; shoot.append(np.c_[c + p * w, p * [1., 1., .5] + [0, 0, .62]])
        for q in p[g.choice(ns, min(ns, 9), replace=False)]: parts.append(tube(bez([c, c + q * w * .5 - [0, 0, .03 * w], c + q * w], 6), np.linspace(.010, .004, 6) * max(w, .5), 4))
    def limb(P, r, L):
        P = bez(P, 28); q = np.linspace(0, 1, 28); parts.append(tube(P, np.maximum(r * (1 - .86 * q), .009), 8)); T = P[-1] - P[0]; side = np.cross(T / np.linalg.norm(T), [0, 0, 1.])
        for j in range(pads): f = 1. - .66 * j / max(pads - 1, 1); e = P[min(int(f * 27), 27)]; w = L * (.20 + .10 * g.random()) * (1.1 - .3 * f); c = e + side * (0 if j == 0 else (1 if j % 2 else -1) * g.uniform(.5, 1.05) * w) + [0, 0, g.uniform(.04, .16) * w + .03]; pad(c, w, P[max(int(f * 27) - 4, 0)])
    for i in range(limbs):
        u = start + (1 - start) * ((i + g.random() * .7) / limbs) ** .9; k = min(int(u * 59), 58); a = i * 2.399 + g.normal(0, .35); L = spread * (1.15 - .75 * (u - start) / (1 - start)) * g.uniform(.65, 1.15)
        if aim: L *= 1 + aim[1] * math.cos(a - aim[0])
        d = np.array([math.cos(a), math.sin(a), 0]); m = 6; s = np.linspace(0, 1, m); side = np.array([-d[1], d[0], 0]); W = np.cumsum(g.normal(0, .12, (m, 2)), 0) * L * .5 * s[:, None]; limb(tr[k] + d[None] * (s * L)[:, None] + side[None] * W[:, :1] + np.array([0, 0, 1.])[None] * ((.20 * s - droop * 2.2 * s ** 2.2) * L + W[:, 1] * .5)[:, None], max(R[k] * .5, .022), L)
    for u, q in arms: k = int(u * 59); q = np.r_[[[0, 0, 0]], np.asarray(q, float)] + tr[k]; limb(q, R[k] * .62, float(np.linalg.norm(q[-1] - q[0])))
    pad(tr[-1] + [0, 0, .1], spread * .30, tr[-4]); S = np.concatenate(shoot); C, D = S[:, :3], S[:, 3:]; D = D / np.linalg.norm(D, axis=1)[:, None]; N = len(C) * needles; i = np.repeat(np.arange(len(C)), needles); al = g.uniform(0, 1, N); d = g.normal(0, 1, (N, 3)); d -= (d * D[i]).sum(1)[:, None] * D[i]; d /= np.linalg.norm(d, axis=1)[:, None]; e = D[i] * g.uniform(.35, 1.3, N)[:, None] + d; e /= np.linalg.norm(e, axis=1)[:, None]; base = C[i] + D[i] * (al * .12 - .05)[:, None]; l = g.uniform(*ln, N)[:, None]; P = np.stack([base, base + e * l * .5 + [0, 0, -.002], base + e * l + np.array([0, 0, -.012])], 1)
    root = bpy.data.objects.new(name, None); K.link(root); v, f = join(parts); t = K.mesh(name + '.wood', v, f, bark()); t.parent = root; h = K.tubes(name + '.leaf', P, rad, needle()); h.parent = root; root['strands'] = N; return root
def plant(root, name, P, scale=1., rot=0.):
    """같은 나무를 한 그루 더(인스턴스)"""
    o = bpy.data.objects.new(name, None); K.link(o); o.location = P; o.scale = (scale,) * 3 if np.ndim(scale) == 0 else scale; o.rotation_euler[2] = rot
    for c in root.children: q = bpy.data.objects.new(name + c.name, c.data); K.link(q); q.parent = o
    return o
def dry():
    def f():
        n = K.N('dry'); i = n('HairInfo'); col = n.mix(i.outputs['Random'], (.090, .070, .038), (.260, .205, .120)); d = n('BsdfDiffuse', Color=col); t = n('BsdfTranslucent', Color=col); g = n('BsdfGlossy', Color=(.45, .45, .45), Roughness=.42); return n.out(n('MixShader', [.12, n('MixShader', [.5, d, t]), g]))
    return mat('dry', f)
def grass(name, P, L, lean=(.2, 0.), seed=0, r=.0016, k=5, bend=.5):
    """P (n,3) 뿌리, L (n,) 길이 m"""
    g = np.random.default_rng(seed); n = len(P); a = g.uniform(0, 2 * np.pi, n); s = np.linspace(0, 1, k); d = np.stack([np.cos(a), np.sin(a)], 1) * g.uniform(.05, .55, n)[:, None] * bend + np.array(lean); Q = np.zeros((n, k, 3)); Q[..., 0] = d[:, :1] * s ** 1.8; Q[..., 1] = d[:, 1:] * s ** 1.8; Q[..., 2] = s * (1 - .28 * np.hypot(*d.T)[:, None] * s ** 1.5); return K.tubes(name, P[:, None] + Q * L[:, None, None], r, dry())
def petal():
    def f():
        n = K.N('petal'); i = n('ObjectInfo'); g = n('NewGeometry'); q = n('TexNoise', Vector=n.coord(), Scale=9.); col = n.mix(n.map(q.outputs[0], .3, .7), (.62, .10, .30), (.80, .30, .52)); return n.out(n('MixShader', [.5, n('BsdfDiffuse', Color=col), n('BsdfTranslucent', Color=col)]))
    return mat('petal', f)
def azalea(name, seed=0, r=.55, h=.8, twigs=34, n=150):
    """진달래: 잎보다 먼저 핀 분홍 꽃, 가는 맨가지"""
    g = np.random.default_rng(seed); parts = []; tip = []
    for k in range(twigs):
        a = g.uniform(0, 6.28); q = g.uniform(.1, 1.) ** .6 * r; e = np.array([q * math.cos(a), q * math.sin(a), h * g.uniform(.55, 1.) * (1 - .35 * (q / r) ** 2)]); m = e * [.35, .35, .55] + g.normal(0, .04, 3); P = bez([[0, 0, 0], m, e], 8); parts.append(tube(P, np.linspace(.008, .003, 8), 4)); tip += [P[-1 - j] + g.normal(0, .02 + .03 * j, 3) for j in g.integers(0, 4, max(n // twigs, 1))]
    V, F, c = [], [], 0
    for p in tip:
        ax = g.normal(0, 1, 3) + [0, 0, .8]; ax /= np.linalg.norm(ax); x = np.cross(ax, [.3, .8, .1]); x /= np.linalg.norm(x); y = np.cross(ax, x); s = g.uniform(.018, .027); a0 = g.uniform(0, 6)
        for j in range(5): t = a0 + j * 1.2566; d = math.cos(t) * x + math.sin(t) * y; e = -math.sin(t) * x + math.cos(t) * y; V += [p, p + d * s * .8 + e * s * .45 + ax * s * .35, p + d * s * 1.35 + ax * s * .55, p + d * s * .8 - e * s * .45 + ax * s * .35]; F.append([c, c + 1, c + 2, c + 3]); c += 4
    root = bpy.data.objects.new(name, None); K.link(root); v, f = join(parts); t = K.mesh(name + '.twig', v, f, bark()); t.parent = root; q = K.mesh(name + '.bloom', np.array(V), np.array(F), petal(), smooth=False); q.parent = root; return root
def stone_mat():
    def f():
        n = K.N('stone'); c = n.coord(); a = n('TexNoise', Vector=c, Scale=1.6, Detail=8, Roughness=.62); s = n('TexVoronoi', Vector=c, Scale=95.); t = n('TexNoise', Vector=c, Scale=60., Detail=3); l = n('TexNoise', Vector=c, Scale=3.2, Detail=9, Roughness=.7, Distortion=.6); col = n.mix(n.map(a.outputs[0], .35, .68), (.095, .090, .085), (.235, .225, .210)); col = n.mix(n.map(s.outputs[1], .72, .80), col, (.045, .043, .042)); col = n.mix(n.math('MULTIPLY', n.map(l.outputs[0], .56, .64), .75), col, (.070, .082, .052)); p = n.math('ADD', n.math('MULTIPLY', a.outputs[0], .8), n.math('MULTIPLY', t.outputs[0], .16)); return n.out(n.bsdf(Base_Color=col, Roughness=.86, Normal=n.bump(p, .8, .035)))
    return mat('stone', f)
def rock(name, seed=0, half=(1., .7, .5), n=150, cuts=13, p=13., rough=1., flat=True):
    """화강암 바위: 평면 여럿으로 깎은 덩어리의 모서리를 둥글리고, 갈라진 틈과 거친 결을 더한다. 윗면은 z = half[2] 에서 거의 평평하다"""
    import people; g = np.random.default_rng(seed); th = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False); z = np.sin(np.linspace(-.5, .5, n) * np.pi * .999); r = np.sqrt(1 - z * z); D = np.stack([r[:, None] * np.cos(th), r[:, None] * np.sin(th), np.repeat(z[:, None], 2 * n, 1)], -1).reshape(-1, 3); N = g.normal(0, 1, (cuts, 3)); N[:, 2] *= .75; N /= np.linalg.norm(N, axis=1)[:, None]; h = g.uniform(.80, 1.08, cuts); N = np.r_[N, [[0, 0, 1.], [0, 0, -1.], [1, .1, .1], [-1, .1, .2], [.1, 1, 0], [-.1, -1, .15]]]; h = np.r_[h, [1. if flat else .95, 1., 1.02, 1., 1., 1.]]
    N /= np.linalg.norm(N, axis=1)[:, None]; R = (np.maximum(D @ N.T / h, 0) ** p).sum(1) ** (-1 / p); V = D * R[:, None] * np.array(half); S = max(half); q = V / S; a = people.noise(q, 1.7, (seed, 1, 2)); b = people.noise(q, 4.6, (3, seed, 1)); c = people.noise(q, 12., (1, 5, seed)); w = q + .22 * np.stack([a, b, a * b], 1); cr = np.clip(1 - np.abs(people.noise(w * [1, 1, 1.9], 1.15, (seed + 5, 2, 2))) * 11, 0, 1) ** 1.5; top = np.clip((D[:, 2] - .72) / .2, 0, 1) if flat else 0; V = V + D * (S * rough * ((.040 * a + .020 * b) * (1 - .8 * top) + .007 * c * (1 - .4 * top) - .060 * cr * (1 - .75 * top)))[:, None]
    m = 2 * n; k = np.arange(n * m).reshape(n, m); f = np.stack([k[:-1], np.roll(k[:-1], -1, 1), np.roll(k[1:], -1, 1), k[1:]], -1).reshape(-1, 4); return K.mesh(name, V, f, stone_mat())
def tufts(name, C, H, blades=14, spread=.05, lean=(.12, -.04), seed=0, r=.0016, k=5):
    """풀 포기: C (n,3) 뿌리, H (n,) 키(m). 포기마다 가닥이 바깥으로 휜다"""
    g = np.random.default_rng(seed); n = len(C); i = np.repeat(np.arange(n), blades); N = len(i); a = g.uniform(0, 2 * np.pi, N); q = g.random(N) ** .7; e = np.stack([np.cos(a), np.sin(a)], 1); base = C[i].copy(); base[:, :2] += e * (q * spread * (.6 + 2.2 * H[i]))[:, None]; L = H[i] * g.uniform(.45, 1.15, N); out = e * (q * .62 + g.uniform(-.1, .22, N))[:, None] + np.array(lean); s = np.linspace(0, 1, k); P = np.zeros((N, k, 3)); P[..., 0] = out[:, :1] * s ** 1.9; P[..., 1] = out[:, 1:] * s ** 1.9; P[..., 2] = s * (1 - .34 * np.hypot(*out.T)[:, None] * s ** 1.6); return K.tubes(name, base[:, None] + P * L[:, None, None], r * np.clip(H[i] / .2, .7, 1.5), dry())
