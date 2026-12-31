"""5장 앞에 서는 철조망 한 겹. 안에서 바깥으로 뜯긴 둥근 구멍, 그 밑의 방금 판 흙더미. 5장과 같은 카메라, 투명 배경
  python fence.py 960 16 [이름]            -> look/p05-<이름>.jpg (5장 위에 얹은 모습), tmp/fence.npz
  python fence.py 2560 96 fence --final    -> film/p05-fence.png (2560x1440 RGBA)
  python fence.py 2560 96 fence --patch 125,300,375,305    -> 그 네모(1280 자)만 다시 그려 두 파일에 끼운다"""
import sys, os, math, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p05']
import numpy as np, cv2, bpy, k26 as K, p05, flora
from people import noise
HOLE = (306, 452, 152, 122); TOP, POST = 262, 545; DF = 3.2; YAW = math.radians(5.); A_, B_ = .0160, .0320; WIRE = .0020                                            # 구멍, 윗대, 기둥, 거리, 마름모 반 너비, 철사 굵기
ease = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
C0 = p05.at(HOLE[0], HOLE[1], DF); EX = np.array([math.cos(YAW), math.sin(YAW), 0.]); EN = np.array([-math.sin(YAW), math.cos(YAW), 0.])                              # 철망 판: 구멍 한가운데, 오른쪽, 바깥(달 쪽)
def on(px, py):
    """화면 점 -> 철망 판 위의 (가로, 세로)"""
    v = p05.ray(px, py); t = (C0 @ EN) / (v @ EN); q = v * t - C0; return np.stack([(q * EX).sum(-1), q[..., 2]], -1)
def plane(s, z, n=0.): s, z, n = np.broadcast_arrays(np.asarray(s, float), z, n); return C0 + s[..., None] * EX + n[..., None] * EN + z[..., None] * np.array([0, 0, 1.])
RX = on(HOLE[0] + HOLE[2], HOLE[1])[0] * .875; RZ = on(HOLE[0], HOLE[1] - HOLE[3])[1] * .895; OFF = (-.027, .021)                                    # 테두리가 들쭉날쭉하고 바깥으로 밀린 만큼 되돌린 값
def rim(th): return 1 + .075 * np.sin(3 * th + .6) + .055 * np.sin(5 * th + 2.1) + .035 * np.sin(9 * th + .4)                                                           # 구멍 둘레의 들쭉날쭉
def rho(s, z): s, z = s - OFF[0], z - OFF[1]; th = np.arctan2(z / RZ, s / RX); return np.hypot(s / RX, z / RZ) / rim(th), th
def warp(s, z):
    """구멍 둘레의 그물은 바깥으로 불룩하고 옆으로 밀렸다 -> (가로, 세로, 바깥으로)"""
    r, th = rho(s, z); w = np.exp(-np.clip(r - 1, 0, 9) / .26); k = 1 + .145 * w * (1 + .38 * np.sin(4 * th + 1.)); return s * k + .007 * np.sin(23 * z + 3 * s) * w, z * k + .005 * np.sin(31 * s + 2.) * w, .17 * w ** 1.5 + .012 * np.sin(3.1 * s + 1.) * np.sin(2.3 * z)
def bend(P0, d, L, rng, n=7):
    """끊긴 끝: 오던 쪽으로 짧고 곧게 나갔다가 바깥으로 조금 젖혀져 끝난다(말리거나 늘어지지 않는다)"""
    d = d / np.linalg.norm(d); e = d + EN * rng.uniform(.15, .60); e /= np.linalg.norm(e); u = np.linspace(0, 1, n)[1:, None]; h = rng.uniform(.005, .021); return P0 + h * (d * (u - .35 * u ** 2) + e * .35 * u ** 2)
def smooth(P, k):
    for _ in range(k): P = np.r_[P[:1], P[:-2] * .25 + P[1:-1] * .5 + P[2:] * .25, P[-1:]]
    return P
def wires(seed=5):
    """마름모 철망: 철사마다 지그재그, 이웃 철사와 고리로 맞물린다. 구멍에 닿으면 끊긴다"""
    rng = np.random.default_rng(seed); s0 = on(-40, 400)[0]; s1 = on(POST, 400)[0] - .012; z1 = on(300, TOP)[1] - .004; z0 = -.62; out, tips = [], []; k0, k1 = int(np.floor(s0 / (2 * A_))) - 1, int(np.ceil(s1 / (2 * A_)))
    for k in range(k0, k1 + 1):
        j = np.arange(int((z1 - z0) / B_) + 2); z = z1 - j * B_; sg = np.where((j + k) % 2 == 0, 1., -1.); s = 2 * A_ * k + sg * A_; m = 7; u = np.linspace(0, 1, m, endpoint=False); S_, Z_, N_ = [], [], []
        for i in range(len(j) - 1):
            e = .5 - .5 * np.cos(np.pi * u); e = u * .80 + e * .20; S_.append(s[i] + (s[i + 1] - s[i]) * e); Z_.append(z[i] + (z[i + 1] - z[i]) * u); N_.append((1 if (i + k) % 2 else -1) * WIRE * 1.05 * np.sin(np.pi * u))                 # 앞뒤로 엇갈려 감긴다
        S_, Z_, N_ = np.concatenate(S_), np.concatenate(Z_), np.concatenate(N_); ok = S_ < s1; r, _ = rho(S_, Z_); inn = r < 1; jag = 1 + .0 * r; a, b, c = warp(S_, Z_); P = plane(a, b, c + N_); run = ok & ~inn; e = np.flatnonzero(np.diff(np.r_[0, run.astype(int), 0]))
        for p, q in zip(e[::2], e[1::2]):
            if q - p < 4: continue
            L = P[p:q]
            if q < len(P) and inn[min(q, len(P) - 1)]: t = bend(L[-1], L[-1] - L[-3], rng.uniform(.045, .125), rng); tips.append(t[-1]); L = np.concatenate([L, t])
            if p > 0 and inn[p - 1]: t = bend(L[0], L[0] - L[2], rng.uniform(.035, .095), rng); tips.append(t[-1]); L = np.concatenate([t[::-1], L])
            out.append(L)
    return out, np.array(tips)
def tub(name, lines, r, mat, thin=False, near=None):
    """길이가 서로 다른 선 -> 둥근 철사"""
    n = [len(q) for q in lines]; P = np.concatenate(lines).astype('f4'); h = bpy.data.hair_curves.new(name); h.add_curves(n); h.attributes['position'].data.foreach_set('vector', P.ravel()); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); R = np.concatenate([r * (1 - np.linspace(0, 1, q) ** 2 * .9) if thin else np.full(q, r) for q in n]).astype('f4'); R = R if near is None else R * near(P).astype('f4'); a.data.foreach_set('value', R); o = bpy.data.objects.new(name, h); K.link(o); h.materials.append(mat); return o
def steel(name, col=(.42, .44, .47), rough=.34):
    n = K.N(name); c = n.coord(); a = n('TexNoise', Vector=c, Scale=60, Detail=6, Roughness=.65); b = n('TexNoise', Vector=c, Scale=9, Detail=5, Roughness=.6); rust = n.map(n.math('ADD', b.outputs[0], n.math('MULTIPLY', a.outputs[0], .35)), .74, .92); cc = n.mix(rust, tuple(col), (.10, .042, .018)); return n.out(n.bsdf(Base_Color=cc, Metallic=n.map(rust, 0, 1, .95, .1), Roughness=n.map(a.outputs[0], .3, .7, rough - .1, rough + .18), Normal=n.bump(a.outputs[0], .25, .002)))
def dirt():
    n = K.N('dirt'); c = n.coord(); a = n('TexNoise', Vector=c, Scale=9, Detail=8, Roughness=.65); b = n('TexNoise', Vector=c, Scale=90, Detail=7, Roughness=.7); v = n('TexVoronoi', Vector=c, Scale=46.); col = n.mix(n.map(n.math('ADD', a.outputs[0], n.math('MULTIPLY', b.outputs[0], .5)), .5, 1.05), (.036, .023, .014), (.150, .098, .058)); return n.out(n.bsdf(Base_Color=col, Roughness=.9, Normal=n.bump(n.math('ADD', b.outputs[0], n.math('MULTIPLY', n.map(v.outputs[0], 0, .5), .55)), .85, .012)))
def heap(X, Yv):
    """흙더미의 높이(m, 눈높이 0). X = 철망 판의 가로, Yv = 카메라에서의 거리"""
    cx = lambda px: on(px, 600)[0]; f = DF + X * math.sin(YAW); d = Yv - f; base = -.255 + 0 * X; q = lambda x0, y0, w, l, h: h * np.exp(-((X - x0) / w) ** 2 - ((d - y0) / l) ** 2)
    z = base + q(cx(196), -.20, .165, .25, .118) + q(cx(436), -.17, .150, .24, .138) + q(cx(300), -.42, .24, .20, .050) + q(cx(110), -.12, .16, .24, .060) + q(cx(318), .36, .26, .24, .09)                                       # 양옆으로 갈라 쌓인 흙, 바깥으로 튄 흙
    z = z - q(cx(312), .0, .095, .34, .135); P = np.stack([X, Yv, 0 * X], -1); n1, n2, n3, n4 = noise(P, 5., (1, 2, 3)), noise(P, 13., (4, 5, 6)), noise(P, 34., (7, 8, 9)), noise(P, 80., (3, 1, 7)); k = np.clip((z - base) / .07, 0, 1)
    return z + k * (.014 * n1 + .013 * np.abs(n2) + .0085 * np.abs(n3) + .0040 * n4) + .008 * n1
CUT = lambda h: round(h * .68)
def full(L, w):
    """잘라 그린 것을 온 화면의 제자리에 놓는다"""
    h = w * 9 // 16; o = dict(L)
    for k in ('rgb', 'a', 'z'):
        if k in L and L[k].shape[:2] != (h, w): A = np.full((h, w) + L[k].shape[2:], 1e5 if k == 'z' else 0, 'f4'); q = L[k]; A[h - q.shape[0]:, :q.shape[1]] = q; o[k] = A
    return o
def build(w, spp):
    h = w * 9 // 16; K._room(w // 2); K.start(w, h, spp, threads=2, world=(.0012, .0018, .0034), bounces=3, clamp=4.); K.SC().render.film_transparent = True; R = K.SC().render; R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = 0., .50, 0., CUT(h) / h;                # 철망이 있는 왼쪽 아래만 그려 메모리를 셋에 하나로 줄인다
    K.camera((0, 0, 0), tuple(p05._f), lens=p05.LENS, clip=(.05, 100)); rng = np.random.default_rng(3); st = steel('wire', (.21, .22, .235), .20); pipe = steel('pipe', (.24, .25, .27), .24)
    L, tips = wires(); K.SC().cycles_curves.shape = 'THICK'; tub('mesh', L, WIRE, st, near=lambda P: 1 + .55 * np.exp(-np.clip(rho((P - C0) @ EX, P[:, 2] - C0[2])[0] - 1, 0, 9) / .16)); z1 = on(300, TOP)[1]; s1 = on(POST, 400)[0]; s0 = on(-60, 400)[0]
    tub('rail', [plane(np.linspace(s0 - .1, s1, 40), z1 + .002 + .0016 * np.sin(np.linspace(0, 9, 40)))], .0125, pipe); tub('post', [plane(np.full(12, s1), np.linspace(-.62, z1 + .045, 12))], .0165, pipe)
    V, F_ = ball(plane(s1, z1 + .047), .0205); K.mesh('cap', V, F_, pipe); band = []
    for z in np.arange(-.20, z1 - .02, .17): t = np.linspace(0, 2 * np.pi, 20); q = plane(s1 + .0195 * np.cos(t), np.full(20, z), .0195 * np.sin(t)); [band.append(q + (0, 0, o)) for o in (-.004, 0, .004)]
    for s in np.arange(s0, s1 - .02, .118): t = np.linspace(0, 2.4 * np.pi, 22); q = plane(s + .004 * t, z1 - .003 + .0165 * np.sin(t) * 1., .0165 * np.cos(t)); band.append(q)                                              # 기둥을 조인 띠, 윗대에 묶은 철사
    tub('ties', band, .0021, st)
    # 철사 끝에 걸린 늑대 털
    pa = np.arctan2(tips[:, 2] - C0[2], (tips - C0) @ EX); rr = rho((tips - C0) @ EX, tips[:, 2] - C0[2])[0]; fur = []                 # 테두리 가까운 끝에만
    for g, m, keep in ((.50, 52, 0), (2.70, 70, 0), (-2.45, 44, 26)):                                # 달 앞의 털뭉치는 낙서로 보여서 걷었다. 뒤에 뿌릴 흙과 풀의 자리가 바뀌지 않게 난수만 그대로 쓴다
        p = tips[np.argmin(np.abs((pa - g + np.pi) % (2 * np.pi) - np.pi) + 9. * (rr < .96))]
        for j_ in range(m): d = np.array([rng.normal(.42, .30), rng.normal(.1, .3), rng.normal(-.80, .30)]); d /= np.linalg.norm(d); L_ = .016 + .046 * rng.random() ** 1.7; u = np.linspace(0, 1, 11)[:, None]; q_ = (p + EX * rng.normal(0, .0075) + np.array([0, 0, 1.]) * rng.normal(0, .0065) + d * L_ * u + np.array([rng.normal(.55, .17), 0, rng.normal(.42, .13)]) * L_ * u ** 2 + np.array([0, 0, .06]) * L_ * np.sin(u * 7 + rng.uniform(0, 1))); j_ < keep and fur.append(q_)
    n = K.N('fur'); tub('fur', fur, .00072, n.out(n('MixShader', [.55, n.bsdf(Base_Color=(.62, .58, .53), Roughness=.5), n('BsdfTranslucent', Color=(.80, .74, .66, 1))])), True)
    # 흙더미, 튄 흙덩이, 뿌리와 풀
    gx, gy = 420, 300; X, Yv = np.meshgrid(np.linspace(on(-60, 600)[0], on(620, 600)[0], gx), np.linspace(2.15, 4.3, gy)); Zv = heap(X, Yv); xw = C0[0] + X * math.cos(YAW); V = np.stack([xw, Yv, Zv], -1).reshape(-1, 3); i = np.arange((gy - 1) * gx).reshape(gy - 1, gx)[:, :-1].ravel(); dm = dirt()
    keep = np.exp(-((X - on(312, 600)[0]) / .40) ** 6)[..., None].reshape(-1); F_ = np.stack([i, i + 1, i + gx + 1, i + gx], 1); F_ = F_[(Zv.reshape(-1)[F_].max(1) > -.232) | (np.abs(X.reshape(-1)[F_].mean(1) - on(300, 600)[0]) < .36)]; K.mesh('heap', V.astype('f4'), F_.astype(np.int32), dm, True)
    cl = []; [cl.append(clod(q)) for q in range(5)]; cl = [K.mesh(f'clod{q}', v, f, dm, True) for q, (v, f) in enumerate(cl)]; [setattr(o, 'location', (0, -50, 0)) for o in cl]
    for q, o in enumerate(cl):
        m = 190; x = rng.normal(on(312, 600)[0], .24, m); d = DF + rng.normal(-.20, .24, m); z = heap(x, d); r = .0030 + .0155 * rng.random(m) ** 3.4; P = np.stack([C0[0] + x * math.cos(YAW), d, z + r * .35], 1); K.scatter(f'clods{q}', o, P, r, rng.uniform(0, 6.28, (m, 3)))
    B, Lb = [], []; tuft = lambda px, dd, n, L0: [(B.append((x, y, float(heap(np.array([x]), np.array([y]))[0]) - .004)), Lb.append(L0 * rng.uniform(.45, 1.15))) for x, y in zip(rng.normal(on(px, 600)[0], .030, n), rng.normal(DF + dd, .035, n))]
    for px, dd, n, L0 in ((532, .02, 60, .15), (556, -.05, 46, .11), (92, .03, 60, .13), (48, -.02, 70, .16), (8, .05, 60, .15), (150, .10, 26, .08), (478, .09, 30, .09), (512, -.10, 34, .10)): tuft(px, dd, n, L0)
    B = np.array(B); B[:, 0] = C0[0] + B[:, 0] * math.cos(YAW); flora.grass('weeds', B, np.array(Lb), lean=(.10, -.05), seed=4, r=.0011, k=5)
    MC = np.array([p05.ray(*p05.CIRCLE[:2])]).ravel(); MC /= np.linalg.norm(MC); K.light('SUN', (0, 0, 0), tuple(-MC + np.array([0, 0, -1.]) * .10), e=9., col=(1., .955, .89), size=8., name='moonlight', cam=False)
    c = C0 + (0, 0, -.05); K.light('AREA', tuple(c + (-1.15, 2.5, 1.25)), tuple(c), e=62, col=(1., .95, .87), size=.62, name='rimL', cam=False); K.light('AREA', tuple(c + (1.5, 2.4, .9)), tuple(c), e=20, col=(.86, .93, 1.), size=.5, name='rimR', cam=False); K.light('AREA', (-3.5, -2.5, 3.2), tuple(c), e=4, col=(.42, .58, 1.), size=3.5, name='fill', cam=False)
    K.light('AREA', tuple(c + (-1.9, -.7, 1.35)), tuple(c + (.05, -.2, -.25)), e=19, col=(1., .90, .78), size=.8, name='soil', cam=False)                                  # 흙의 결을 비스듬히 훑는 옅은 빛
def ball(c, r, n=18, m=12):
    th, ph = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.linspace(.05, np.pi - .05, m)); V = np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph) * .8], -1).reshape(-1, 3) * r + c; i = np.arange((m - 1) * n); j = np.where(i % n == n - 1, i - n + 1, i + 1); return V.astype('f4'), np.stack([i, i + n, j + n, j], 1).astype(np.int32)
def clod(seed): v, f = ball(np.zeros(3), 1., 22, 15); v = v * (1 + .42 * noise(v.astype(float), 1.5, (seed, 2, 3)) + .20 * noise(v.astype(float), 4., (1, seed, 5)))[:, None]; return v.astype('f4'), f
def soft(L): k = L['a'].shape[1] / 1280; return K.blur(np.minimum(L['rgb'], 2.6), .62 * k), K.blur(np.clip(L['a'], 0, 1), .62 * k)                                                  # 바로 코앞이라 초점 밖
def grade(L):
    """아주 살짝 흐리게(바로 코앞이라 초점 밖) -> 화면값 RGB(곧은 알파), 알파"""
    h, w = L['a'].shape; k = w / 1280; F, a = soft(L); C = F / np.maximum(a, 1e-3)[..., None]; y, x = np.mgrid[0:h, 0:w].astype('f4'); r = ((x / w - .5) ** 2 * 1.6 + (y / h - .5) ** 2) / .65; C = C * (1 - p05.LOOK['vignette'] * np.clip(r, 0, 1) ** 1.3 * 1.6)[..., None]; G = K.blur(np.minimum(np.maximum(C - .9, 0), 6) * a[..., None], 5. * k) * .13; c = K.tone(C.astype('f4'), 0., sat=p05.LOOK['sat']); g = np.clip(K.tone(G.astype('f4'), 0., sat=1.1) - K.tone(np.zeros((1, 1, 3), 'f4'))[0, 0], 0, 1); ga = g.max(2) * (1 - a); A2 = a + ga
    c = (c * a[..., None] + g * (1 - a)[..., None]) / np.maximum(A2, 1e-4)[..., None]; return np.clip(c, 0, 1), np.clip(A2, 0, 1)
def patch(w, spp, box, M=14, soft_=8.):
    """네모 (x, y, 너비, 높이; 1280 자) 만 다시 그려 film/p05-fence.png 와 tmp/fence-light.npz 에 끼운다"""
    h = w * 9 // 16; k = w / 1280; x0, y0, x1, y1 = [int(round(v * k)) for v in (box[0], box[1], box[0] + box[2], box[1] + box[3])]; m = int(M * k); X0, Y0, X1, Y1 = max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, w), min(y1 + m, h); R = K.SC().render; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = (X0 + .1) / w, (X1 + .1) / w, 1 - (Y1 - .1) / h, 1 - (Y0 - .1) / h; q = K.shoot(); assert q['a'].shape == (Y1 - Y0, X1 - X0), (q['a'].shape, Y1 - Y0, X1 - X0); L = dict(rgb=np.zeros((h, w, 3), 'f4'), a=np.zeros((h, w), 'f4')); L['rgb'][Y0:Y1, X0:X1] = q['rgb']; L['a'][Y0:Y1, X0:X1] = q['a']; c, a = grade(L); F, A2 = soft(L)
    e = lambda n0, n1, n: np.clip((np.minimum(np.arange(n) - n0, n1 - 1 - np.arange(n)) + .5) / (soft_ * k), 0, 1); g = np.minimum(e(y0, y1, h)[:, None], e(x0, x1, w)[None]).astype('f4'); g = g * g * (3 - 2 * g); f = Y + '/film/p05-fence.png'; o = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype('f4') / 255; assert o.shape[:2] == (h, w); a0 = o[..., 3]; pm = o[..., 2::-1] * a0[..., None]; pm = pm + (c * a[..., None] - pm) * g[..., None]; a1 = a0 + (a - a0) * g; cc = np.where(a1[..., None] > 1e-3, pm / np.maximum(a1, 1e-3)[..., None], c); cv2.imwrite(f, (np.clip(np.dstack([cc[..., ::-1], a1]), 0, 1) * 255 + .5).astype('u1'))
    f = Y + '/scenes/p05/tmp/fence-light.npz'; d = np.load(f); lh, lw = d['a'].shape; z = lambda v: cv2.resize(v.astype('f4'), (lw, lh), interpolation=cv2.INTER_AREA); gl = z(g); np.savez_compressed(f, rgb=(d['rgb'].astype('f4') * (1 - gl[..., None]) + z(F) * gl[..., None]).astype('f2'), a=(d['a'].astype('f4') * (1 - gl) + z(A2) * gl).astype('f2')); print('끼움', box, round(q['sec']), 's', flush=True)
if __name__ == '__main__':
    if '--patch' in sys.argv: build(int(sys.argv[1]), int(sys.argv[2])); patch(int(sys.argv[1]), int(sys.argv[2]), [float(v) for v in sys.argv[sys.argv.index('--patch') + 1].split(',')]); sys.exit()
    w, spp = int(sys.argv[1]), int(sys.argv[2]); nm = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3][0] != '-' else 'fence'; t = time.time(); build(w, spp); print('만들기', round(time.time() - t, 1), 's', flush=True); L = full(K.shoot(), w); print('그리기', round(L['sec'], 1), 's', flush=True); c, a = grade(L)
    if '--final' in sys.argv: cv2.imwrite(Y + '/film/p05-fence.png', (np.dstack([c[..., ::-1], a]) * 255 + .5).astype('u1'))
    F, A2 = soft(L); q = max(w // 1280, 1); z = lambda v: cv2.resize(v.astype('f4'), (w // q, w * 9 // 16 // q), interpolation=cv2.INTER_AREA); np.savez_compressed(Y + '/scenes/p05/tmp/fence-light.npz', rgb=z(F).astype('f2'), a=z(A2).astype('f2'))                    # 넘김(t05)이 쓰는 빛
    bg = next(cv2.imread(q) for q in (Y + '/film/p05.png', Y + '/deck/media/p05.webp', Y + '/look/p05.jpg') if os.path.exists(q)); bg = cv2.resize(bg, (w, w * 9 // 16), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 255; im = bg * (1 - a[..., None]) + c * a[..., None]; K.save(im.astype('f4'), f'{Y}/look/p05-{nm}.jpg'); np.savez_compressed(Y + '/scenes/p05/tmp/fence.npz', c=c.astype('f2'), a=a.astype('f2')); import resource; print('끝', round(time.time() - t, 1), 's', '가장 많이 쓴 메모리', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'MB')
