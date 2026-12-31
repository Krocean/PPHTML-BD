"""11장의 먼 풍경: 겹겹의 가을 산(왼쪽에서 드는 낮은 해에 능선이 빛난다)과 물 건너 낮은 둑의 가을 나무들(은행, 단풍, 느티, 소나무, 잎 진 나무)."""
import math, numpy as np, bpy, k26 as K, people, sky11
F32 = np.float32
def _bil(n, x, y): import cv2; m = n.shape[0]; return cv2.remap(n, (x % (m - 1)).astype(F32), (y % (m - 1)).astype(F32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
def ranges(at, HOR, F):
    """산줄기: (가운데 px, 너비 px, 높이 px, 거리 m, 씨). 높이 그물이라 골마다 볕과 그늘이 진다"""
    n = K.N('autumn hill'); c = n.coord('Object'); big = n('TexNoise', Vector=c, Scale=.006, Detail=5, Roughness=.6); w = n('TexNoise', Vector=c, Scale=.045, Detail=5, Roughness=.7); col = n.ramp(n.math('ADD', n.math('MULTIPLY', big.outputs[0], .6), n.math('MULTIPLY', w.outputs[0], .4)), (.36, (.020, .034, .016)), (.46, (.050, .050, .018)), (.54, (.120, .062, .018)), (.64, (.155, .050, .014))); mat = n.out(n.bsdf(Base_Color=col, Roughness=1., Specular_IOR_Level=0.)); out = []; N1, N2 = sky11._noise(41, 512, 1.9), sky11._noise(43, 512, 1.5)
    for i, (px, wd, hh, d, sd) in enumerate(((60, 620, 44, 1500, 1), (1010, 700, 33, 1500, 2), (480, 420, 20, 1100, 3), (1270, 520, 48, 2200, 4), (330, 760, 60, 2900, 5), (-60, 560, 74, 2500, 6), (800, 900, 46, 3900, 7), (1150, 900, 62, 5400, 8), (240, 1100, 84, 7000, 9))):
        k = d / F; nx, ny = 460, 64; u = np.linspace(-1, 1, nx); v = np.linspace(0, 1, ny); U, V = np.meshgrid(u, v); W = wd * k; H = hh * k; dep = W * .34; X = U * W / 2; Y_ = V * dep; s = 512 / (W * .85); r = lambda n, f, o: 1 - np.abs(_bil(n, X * s * f + o * 37. + sd * 91, Y_ * s * f + o * 53. + sd * 17)); a = r(N1, .55, 1); b = r(N1, 1.3, 2); q = r(N2, 2.9, 3); e = _bil(N2, X * s * 6.5 + 9 * sd, Y_ * s * 6.5)
        h = .55 * np.clip(a, -.6, 1) + .30 * np.clip(a + .6, 0, 1.6) * np.clip(b, -.5, 1) + .11 * np.clip(q, -.6, 1) + .028 * e; env = np.clip(1 - np.abs(U) ** 2.6, 0, 1) ** .9 * np.sin(np.pi * np.clip(V * .5 + .02, 0, 1)) ** .75; Z = np.maximum(env * (.42 + .62 * h), 0); Z *= H / max(Z.max(), 1e-3); c0 = at(px, HOR, d); P = np.stack([c0[0] + X, c0[1] + Y_, Z - 1.2], -1).reshape(-1, 3)
        j = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); out.append(K.mesh(f'hill{i}', P, np.stack([j, j + 1, j + nx + 1, j + nx], 1), mat))
    return out
# ---------------------------------------------------------------- 나무
def _tree(kind, rg):
    """한 그루: (그물 점, 네모, 재질 번호 0 줄기 1 잎). 높이 약 1 (나중에 키운다). 줄기 -> 가지 -> 잔가지 끝에 잎 무더기"""
    P = dict(ginkgo=dict(n=15, lo=.20, up=(32, 48), L=lambda h: .30 * math.sin(math.pi * min(max((1.04 - h) / .95, 0), 1)) ** .7, leaf=2600, cr=.055, sz=(.018, .034)), maple=dict(n=13, lo=.24, up=(44, 72), L=lambda h: .44 * math.sin(math.pi * min(max((1.08 - h) / 1.0, 0), 1)) ** .6, leaf=2600, cr=.070, sz=(.016, .032)), pine=dict(n=11, lo=.46, up=(66, 88), L=lambda h: .36 * (1.12 - h) ** .5, leaf=2300, cr=.060, sz=(.014, .026)), bare=dict(n=16, lo=.22, up=(36, 60), L=lambda h: .40 * math.sin(math.pi * min(max((1.06 - h) / .98, 0), 1)) ** .6, leaf=170, cr=.05, sz=(.012, .022)))[kind]
    T = []; tips = []; t = np.linspace(0, 1, 6); bend = np.cumsum(rg.normal(0, .016 if kind != 'pine' else .034, (6, 2)), 0) * t[:, None] * 2; tr = np.c_[bend, t * (.96 if kind != 'maple' else .74)]; T.append(people.tube(tr, .020 * (1 - .82 * t), 6)); at = lambda h: np.array([np.interp(h, tr[:, 2], tr[:, 0]), np.interp(h, tr[:, 2], tr[:, 1]), min(h, tr[-1, 2])]); ga = rg.uniform(0, 6.28)
    for i in range(P['n']):
        h = P['lo'] + (.97 - P['lo']) * (i + rg.uniform(0, .8)) / P['n']; ga += 2.4 + rg.normal(0, .35); a = math.radians(rg.uniform(*P['up'])); L_ = P['L'](h) * rg.uniform(.65, 1.18); p0 = at(h * (.86 if kind == 'maple' else 1.)); d = np.array([math.sin(a) * math.cos(ga), math.sin(a) * math.sin(ga), math.cos(a)]); m = p0 + d * L_ * .5 + [0, 0, -.02]; e = p0 + d * L_ + [0, 0, .05 * L_]; T.append(people.tube(np.array([p0, m, e]), [.0075, .0050, .0022], 4)); tips.append((e, 1.)); tips.append((m + d * L_ * .12, .7))
        for _ in range(4 if kind != 'bare' else 7):
            q = rg.uniform(.35, .95); b = p0 + (e - p0) * q; w = d + rg.normal(0, .62, 3); w /= np.linalg.norm(w); f = b + w * L_ * rg.uniform(.25, .48); T.append(people.tube(np.array([b, (b + f) / 2 + rg.normal(0, .006, 3), f]), [.0040, .0026, .0010], 3)); tips.append((f, .8))
            if kind == 'bare':
                for _ in range(3): z = b + (f - b) * rg.uniform(.4, 1); w2 = w + rg.normal(0, .6, 3); T.append(people.tube(np.array([z, z + w2 / np.linalg.norm(w2) * L_ * rg.uniform(.12, .26)]), [.0020, .0008], 3))
    C = np.array([a for a, _ in tips]); W = np.array([b for _, b in tips]) * rg.uniform(.35, 1.25, len(tips)); W = np.where(rg.random(len(W)) < .12, .1, W); k = P['leaf']; i = rg.choice(len(C), k, p=W / W.sum()); s = P['cr'] * (.6 + .5 * W[i])[:, None]; p = C[i] + rg.normal(0, 1, (k, 3)) * s * ([1, 1, .75] if kind != 'pine' else [1.35, 1.35, .34]); e1 = rg.normal(0, 1, (k, 3)); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(e1, rg.normal(0, 1, (k, 3))); e2 /= np.linalg.norm(e2, axis=1)[:, None]; q = rg.uniform(*P['sz'], k)[:, None]
    V = np.stack([p - e1 * q, p - e2 * q * .8, p + e1 * q, p + e2 * q * .8], 1).reshape(-1, 3); f = np.arange(4 * k).reshape(-1, 4); tv = np.concatenate([a for a, _ in T]); off = np.cumsum([0] + [len(a) for a, _ in T[:-1]]); tf = np.concatenate([b + o for (_, b), o in zip(T, off)]); return np.concatenate([tv, V]), np.concatenate([tf, f + len(tv)]), np.r_[np.zeros(len(tf), np.int32), np.ones(k, np.int32)]
HUE = dict(ginkgo=((.72, .36, .018), (.95, .56, .05)), maple=((.42, .050, .016), (.74, .17, .028)), zelkova=((.40, .13, .025), (.66, .30, .04)), pine=((.020, .045, .016), (.055, .085, .025)), bare=((.30, .13, .04), (.45, .22, .06)), late=((.20, .20, .03), (.48, .40, .05)))
def trees(name, D, seed=9):
    """D: (x, y, 키 m, 무엇) 목록. 원형 열넷을 돌려 가며 놓는다"""
    rg = np.random.default_rng(seed); bark = K.plain('far bark', (.075, .055, .042), .95); M = {}
    for h, (a, b) in HUE.items(): n = K.N('leaf ' + h); r = n('ObjectInfo').outputs['Random']; w = n('TexNoise', Vector=n.coord('Object'), Scale=5., Detail=3); c = n.mix(n.math('ADD', n.math('MULTIPLY', r, .55), n.math('MULTIPLY', w.outputs[0], .55)), a, b); M[h] = n.out(n('MixShader', [.42, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)]))
    kinds = dict(ginkgo=('ginkgo', 4), maple=('maple', 3), zelkova=('maple', 3), pine=('pine', 2), bare=('bare', 3), late=('maple', 1)); X = {}
    for h, (k, m) in kinds.items():
        X[h] = []
        for j in range(m): v, f, mi = _tree(k, rg); o = K.mesh(f'tree {h}{j}', v, f, bark, smooth=False); o.data.materials.append(M[h]); o.data.polygons.foreach_set('material_index', mi); o.location = (0, -400, -50); X[h].append(o)
    out = []
    for i, (x, y, z, H, h) in enumerate(D): o = bpy.data.objects.new(f'{name}.{i}', X[h][int(rg.integers(len(X[h])))].data); K.link(o); o.location = (x, y, z); o.rotation_euler[2] = rg.uniform(0, 6.28); q = H * rg.uniform(.92, 1.10); o.scale = (q * rg.uniform(.9, 1.18), q * rg.uniform(.9, 1.18), q); out.append(o)
    return out
def shore(CAMX, D0, F, seed=17):
    """물 건너 낮은 둑과 그 위의 나무들. 돌고리 뒤쪽은 낮고 성기다"""
    rg = np.random.default_rng(seed); x = np.linspace(-620, 660, 640); N = sky11._noise(47, 512, 1.4); l = lambda f, o: _bil(N, x[None] * f + o, x[None] * 0 + o)[0]; y0 = 246 + 16 * l(.22, 3) + 5 * l(1.1, 40); hh = np.maximum(1.5 + .55 * l(.35, 90) + .22 * l(2.2, 130), .5); prof = ((0., -.9), (1.2, .1), (4., .75), (10., 1.), (60., 1.06), (75., -.9)); V = np.concatenate([np.stack([x, y0 + a, np.where(b < 0, b, b * hh)], 1) for a, b in prof]); nx = len(x); j = (np.arange(len(prof) - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); n = K.N('dry grass'); c = n.coord('Object'); a = n('TexNoise', Vector=n('Mapping', [c, None, None, (1., 1., .2)]), Scale=.35, Detail=6, Roughness=.7); m = n.out(n.bsdf(Base_Color=n.ramp(a.outputs[0], (.34, (.050, .050, .018)), (.50, (.165, .115, .040)), (.66, (.330, .215, .085))), Roughness=1., Specular_IOR_Level=0.)); bank = K.mesh('bank', V, np.stack([j, j + 1, j + nx + 1, j + nx], 1), m)
    D = []; gx = lambda px, d: CAMX + (px - 640) * d / F; clumps = [(-30, 70, 16, 1.), (70, 45, 9, 1.05), (165, 60, 12, .9), (262, 30, 4, .75), (640, 40, 5, .62), (722, 40, 8, .8), (815, 45, 9, .72), (905, 40, 8, .85), (985, 45, 10, .95), (1080, 55, 13, 1.05), (1175, 50, 12, 1.12), (1262, 45, 12, 1.2), (1340, 60, 10, 1.1)]
    for px, wd, k, sc in clumps:
        main = rg.choice(['ginkgo', 'maple', 'zelkova'], p=[.40, .28, .32])
        for _ in range(k): q = px + rg.normal(0, wd * .5); d = rg.uniform(330, 385); X = gx(q, d); h = main if rg.random() < .5 else rg.choice(['ginkgo', 'maple', 'zelkova', 'pine', 'bare', 'late'], p=[.20, .16, .20, .16, .19, .09]); H = sc * rg.uniform(6., 10.5) * (1.12 if h == 'ginkgo' else .92 if h == 'maple' else 1.); D.append((X, d - D0, float(np.interp(X, x, hh)) - .15, H, str(h)))
    for _ in range(150): q = rg.uniform(-60, 1340); d = rg.uniform(322, 380); X = gx(q, d); D.append((X, d - D0, float(np.interp(X, x, hh)) - .35, rg.uniform(1.4, 3.2), str(rg.choice(['zelkova', 'late', 'maple', 'pine'], p=[.38, .32, .14, .16]))))          # 나무 밑의 떨기
    return bank, trees('grove', D)
