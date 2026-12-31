"""3장 2월: 한밤의 하프파이프를 축에서 들여다본다. 눈 벽이 원의 아래 절반, 선수가 지나온 빛이 위 절반. 원의 바닥에 등불을 든 '나'."""
import sys, os, math, inspect, hashlib; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [Y26 + '/k', Y26 + '/assets', HERE]
import k26 as K, people, numpy as np, bpy, store
from mathutils import Matrix, Vector
nz = people.noise
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
CIRCLE = (640, 352, 292); FLAME = (659, 568); STAND = (645, 619); QUIET = [(430, 170, 850, 400)]          # STAND: 발자국이 이어지는 자리를 재던 점
LOOK = dict(ev=.35, bloom=.15, vignette=.22); START = dict(world=(.0010, .0021, .0052), bounces=5); PERIOD = None
LENS = 24.; F = LENS / 36 * 1280; R = 7.; YT = F * R / CIRCLE[2]; EYE = -4.5; HOR = CIRCLE[1] - F * EYE / YT; END = 96.; LIP = .06; HEAD = math.radians(51.)      # 파이프의 반지름 7 m(22피트 벽), 빛의 고리가 놓인 자리 y, 눈높이(바닥에서 2.5 m), 지평선 px, 파이프 끝, 턱 높이, 쉬는 그림에서 선수의 자리(각)
CAM = dict(loc=(0, 0, EYE), look=(0, 10, EYE), lens=LENS, shift=(0, (HOR - 360) / 1280))
# ---------------------------------------------------------------- 눈
def m_snow(name='snow', bump=1., powder=0.):
    """눈: 다져진 알갱이, 얼음이 비치는 자리(어둡고 푸르고 매끈), 바람에 쌓인 가루, 빛의 고리 둘레는 속까지 물든다"""
    n = K.N(name); c = n.coord(); t = lambda s, d=4, r=.6, dis=0.: n('TexNoise', Vector=c, Scale=s, Detail=d, Roughness=r, Distortion=dis).outputs[0]; at = lambda k: n('Attribute', attribute_name=k).outputs['Fac']; dt, cut, lay, berm = at('dt'), at('cut'), at('lay'), at('berm'); head = n('Value'); head.outputs[0].default_value = HEAD; head.name = 'head'; past = n.map(n.math('SUBTRACT', at('thu'), head.outputs[0]), 0., .05)
    a, b, m, g, f = t(.42, 6, .62, .6), t(2.6, 6, .65), t(8.5, 5, .7), t(30, 4, .7), t(150, 3, .75); ice = n.map(n.math('ADD', a, n.math('MULTIPLY', n.math('SUBTRACT', b, .5), .35)), .60, .72); ice = n.math('MAXIMUM', ice, n.math('MULTIPLY', cut, .20)); ice = n.math('MULTIPLY', ice, 1 - powder)
    col = n.mix(n.map(b, .35, .65), (.60, .70, .82), (.84, .88, .93)); col = n.mix(n.map(m, .56, .72, 0, .55), col, (.92, .94, .96)); col = n.mix(n.math('MULTIPLY', ice, .85), col, (.17, .37, .62)); col = n.mix(n.math('MULTIPLY', lay, .75), col, (.14, .32, .56)); col = n.mix(n.map(g, .30, .48, .35, 0), col, (.30, .42, .58)); col = n.mix(n.math('MULTIPLY', at('word'), .88), col, (.030, .095, .235)); col = n.mix(n.math('MULTIPLY', berm, .75), col, (.96, .975, 1.))
    rough = n.map(ice, 0., 1., .72, .34); h = n.math('ADD', n.math('ADD', n.math('MULTIPLY', m, 1.1), n.math('MULTIPLY', g, .85)), n.math('MULTIPLY', f, .30)); h = n.math('ADD', h, n.math('MULTIPLY', b, .9)); st = n.math('SUBTRACT', 1., n.math('MULTIPLY', ice, .72))
    ex = lambda L: n.math('POWER', 2.718, n.math('MULTIPLY', dt, -1 / L)); gl = n.map(m, .3, .7, .62, 1.3); e1 = n('Emission', Color=(1., .37, .09, 1), Strength=n.math('MULTIPLY', n.math('MULTIPLY', n.math('MULTIPLY', ex(.17), 2.6), gl), past)); e2 = n('Emission', Color=(1., .19, .055, 1), Strength=n.math('MULTIPLY', n.math('MULTIPLY', n.math('MULTIPLY', ex(.95), .32), gl), past)); e3 = n('Emission', Color=(.035, .19, .56, 1), Strength=n.math('MULTIPLY', n.math('ADD', n.math('ADD', .35, n.math('MULTIPLY', ice, 1.2)), n.math('MULTIPLY', berm, 2.6)), .010))
    p = n.bsdf(Base_Color=col, Roughness=rough, Specular_IOR_Level=.38, Coat_Weight=n.math('MULTIPLY', ice, .22), Coat_Roughness=.28, Sheen_Weight=.12, Normal=n.bump(h, n.math('MULTIPLY', st, .85 * bump), .055)); r = n.out(n('AddShader', [p, n('AddShader', [n('AddShader', [e1, e2]), e3])])); r.cycles.emission_sampling = 'NONE'; return r
def strip(nu, nv): i = np.arange(nv - 1)[:, None] * nu; j = np.arange(nu - 1)[None]; return np.stack(np.broadcast_arrays(i + j, i + j + 1, i + nu + j + 1, i + nu + j), -1).reshape(-1, 4)
def tracks(P, a, y, seed=4):
    """보드 자국: 이쪽 턱에서 저쪽 턱으로 넘나드는 S 자와, 파이프를 따라 곧게 미끄러진 줄. 모두 소실점으로 모인다. a = 바닥에서 벽을 따라 잰 길이"""
    rg = np.random.default_rng(seed); h = np.zeros_like(a); m = np.zeros_like(a); bm = np.zeros_like(a)
    nr = ss(3, 18, y) * .70 + .30
    clear = 1 - (1 - ss(11.5, 16, y)) * ss(.5, -1.5, a)               # 왼쪽 비탈 앞쪽은 자국 없이 비운다(금처럼 보인다)
    def cut(c, dc, w, dp, on=1.):
        on = on * clear; w, dp = w * nr, dp * nr * .8; d = (a - c) / np.sqrt(1 + dc ** 2); g = np.exp(-(d / w) ** 2) * on; b = np.exp(-((d - w * 2.1) / (w * 1.3)) ** 2) * on; np.add(h, -dp * g + dp * .8 * b, out=h); np.maximum(m, g, out=m); np.maximum(bm, b, out=bm)
    for i in range(8): A = rg.uniform(6.5, 10.6); lam = rg.uniform(26, 44); ph = rg.uniform(0, 6.28); w = 2 * np.pi / lam; c0 = rg.uniform(-.6, .6); cut(c0 + A * np.sin(w * y + ph), A * w * np.cos(w * y + ph), rg.uniform(.030, .055), rg.uniform(.045, .085))
    for i in range(20): c0 = rg.uniform(-8.5, 8.5); k = rg.normal(0, .022); w = 2 * np.pi / rg.uniform(40, 90); A = rg.uniform(.2, .9); ph = rg.uniform(0, 6.28); cut(c0 + k * (y - 20) + A * np.sin(w * y + ph), k + A * w * np.cos(w * y + ph), rg.uniform(.024, .045), rg.uniform(.035, .065), ss(-.6, .3, nz(np.stack([y * .1, 0 * y + i * 3.1, 0 * y], -1), .3)))
    return h, m, bm
WORD = dict(quad=((950, 376), (1256, 262), (1256, 498), (950, 500)), v=2)                       # 눈에 새긴 말이 앉을 네모(화면 px, 왼쪽 위부터 시계 방향)
def words(a, y):
    """오른쪽 눈벽에 보드 날로 새긴 말 '다시 일어났다' (words.png: East Sea Dokdo, OFL). 화면의 네모 WORD 에 반듯하게 앉도록 벽의 자리마다 글자의 어디인지 거꾸로 찾는다.
    돌려주는 값: 높이, 파인 자리, 밀려난 눈 둔덕, 새기기 전에 다진 자리"""
    import cv2
    A = cv2.imread(os.path.join(HERE, 'words.png'), 0); pad = 260; A = np.pad(A, pad); on = (cv2.GaussianBlur(A, (0, 0), 3.) > 128).astype(np.uint8); D = (cv2.distanceTransform(on, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - on, cv2.DIST_L2, 5)).astype(np.float32) / 2; H_, W_ = A.shape
    th = 1.5 * np.pi + a / R; px = 640 + F * R * np.cos(th) / y; py = HOR - F * (R * np.sin(th) - EYE) / y; w, h = W_ - 2 * pad, H_ - 2 * pad; (x0, t0), (x1, t1), (_, b1), (_, b0) = WORD['quad']; e = (px - x0) / (x1 - x0); top, bot = t0 + (t1 - t0) * e, b0 + (b1 - b0) * e; ok = (a > .5) & (e > -.3) & (e < 1.2); g = (b0 - t0) / (b1 - t1)
    u = np.where(ok, (.62 * e + .38 * e / (g + (1 - g) * np.maximum(e, 0))) * w, -9e3); v = np.where(ok, (py - top) / np.maximum(bot - top, 1.) * h, -9e3)                       # 가로는 원근을 덜어 뒤쪽 글자도 읽히게 한다
    s = lambda du=0., dv=0.: cv2.remap(D, (u + du + pad).astype(np.float32), (v + dv + pad).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-400.)
    P = np.stack([a, y, 0 * a], -1); d = s() + 1.6 * nz(P, 3.1) + .8 * nz(P, 9.); dig = ss(-3., 5.5, d); out = -s(-7., -9.)                                       # 둔덕은 날이 민 쪽(오른쪽 아래)으로 더 크게 쌓인다
    crumb = (.62 + .30 * nz(P, 2.4) + .28 * nz(P, 7.)).clip(.1, 1.6); b = (np.exp(-((-d - 8.5) / 6.) ** 2) * .55 + np.exp(-((out - 9.) / 9.) ** 2) * .75 * (d < -2)) * crumb; pan = ss(-.10, .03, u / w) * ss(1.10, .97, u / w) * ss(-.16, .02, v / h) * ss(1.16, .98, v / h) * ok
    return (-.185 * dig * (1 + .10 * nz(P, 5.)) + .070 * b).astype('f4'), dig.astype('f4'), np.clip(b, 0, 1).astype('f4'), pan.astype('f4')
def rows(n=880):
    """파이프를 따라 놓는 줄: 가까울수록 촘촘하고, 말을 새기는 자리(8~19 m)는 세 배 더 촘촘하다"""
    t = np.linspace(0, 1, 4000); L = math.log((END + 4) / 2.2); y = 2.2 * np.exp(L * t); c = np.cumsum(1 + 2.2 * ss(7.6, 8.8, y) * ss(20.5, 18.5, y)); return np.interp(np.linspace(c[0], c[-1], n), c, y)
def wall():
    """파이프: 파이프를 따라 난 정설 줄무늬(코듀로이)와 기계가 지나간 이음매, 보드 자국, 빛의 고리가 파고든 골, '나'의 발자국"""
    nt = 1300; th = np.linspace(np.pi, 2 * np.pi, nt); y = rows(); nr = len(y); A = (th - 1.5 * np.pi) * R; a, yy = np.broadcast_arrays(A[None], y[:, None])
    def calc():
        P = np.stack([a, yy, 0 * a], -1); wh, wd, wb, pan = words(a, yy); near = (1 - .7 * ss(30, 80, yy)) * (1 - .62 * pan); warp = .10 * nz(P * [1, .25, 1], .10); u = a + warp; keep = 1 - ss(.5, 1.7, nz(P * [1, .5, 1], .22, (3, 3, 0))) * .8
        cord = (.027 * np.abs(np.sin(np.pi * u / .22)) ** .8 + .008 * np.abs(np.sin(np.pi * u / .0733))) * near * keep; q = (u + 40) % 2.9 - 1.45; seam = .060 * np.exp(-(q / .10) ** 2) - .035 * np.exp(-((np.abs(q) - .24) / .12) ** 2); g, m, bm = tracks(P, a, yy); g, m, bm = [q_ * (1 - .92 * pan) for q_ in (g, m, bm)]; bm = bm * (.55 + .45 * nz(P, 2.2)).clip(0, 1); g = g * (1 - .5 * ss(40, 80, yy))
        dg = yy - YT - .05 * nz(P * [1, 0, 0], .30); g2 = np.exp(-(dg / .085) ** 2); g = g - .11 * g2 + .055 * np.exp(-((dg - .22) / .11) ** 2) * (1 + .5 * nz(P, 1.8)) + .035 * np.exp(-((dg + .20) / .09) ** 2) * (1 + .4 * nz(P, 2.3)); m = np.maximum(m, g2 * .6); wob = .075 * nz(P * [1, .35, 1], .08) + .014 * nz(P, .40) + .006 * nz(P, 1.3) + .004 * nz(P, 3.4)
        for i in range(26): fy = 18.6 - i * .60; fx = (STAND[0] - 640) / F * 19 - .52 + (.13 if i % 2 else -.13) + .06 * math.sin(i); U, V = (a - fx) / .10, (yy - fy) / .19; f = np.exp(-(U * U + V * V) ** 2); g = g - .10 * f + .035 * np.exp(-((np.hypot(U, V) - 1.35) / .3) ** 2); m = np.maximum(m, f * .5)
        g = g + wh; m = np.maximum(m, wd * .9); bm = np.maximum(bm, wb)
        stand = np.exp(-((a / 1.1) ** 2 + ((yy - 19.) / .8) ** 2) ** 2); h = (cord + seam) * (1 - g2) + g + wob * (1 - .8 * stand); edge = np.pi / 2 * R - np.abs(a); h = h - .16 * np.exp(-(edge / .12) ** 2) + .05 * nz(P, 1.1) * np.exp(-(edge / .5) ** 2); sh = (1 - np.abs(np.sin(np.pi * u / .22))) ** 1.6 * keep * (1 - g2) * (1 - ss(26, 62, yy)) + .8 * np.exp(-((np.abs(q) - .22) / .10) ** 2); sh = np.maximum(sh * (1 - .6 * pan), wd * 1.75); return dict(h=h.astype('f4'), m=m.astype('f2'), sh=sh.astype('f2'), bm=bm.astype('f2'), wd=wd.astype('f2'))
    C = store.arrays(HERE, 'wall', calc, hashlib.md5((inspect.getsource(wall) + inspect.getsource(tracks) + inspect.getsource(words) + inspect.getsource(rows) + repr((R, YT, END, STAND, WORD))).encode()).hexdigest()); r = R - C['h']; m = C['m'].astype('f4'); V = np.stack([r * np.cos(th)[None], yy, r * np.sin(th)[None] + LIP * ss(1.2, 0, np.pi / 2 * R - np.abs(a))], -1); return K.mesh('wall', V.reshape(-1, 3), strip(nt, nr), m_snow('snow.wall'), attrs=dict(dt=np.abs(yy - YT).ravel(), cut=m.ravel(), lay=C['sh'].astype('f4').ravel() * .50, word=C['wd'].astype('f4').ravel(), berm=C['bm'].astype('f4').ravel(), thu=np.broadcast_to(th[None], yy.shape).ravel()))
def deck():
    """벽 위의 턱: 안쪽 모서리에서 바깥으로 이어지는 눈밭"""
    out = []
    for sd in (-1, 1): x = R - .02 + .05 * (1.035 ** np.arange(170) - 1) / .035; y = 1.5 * ((END + 6) / 1.5) ** np.linspace(0, 1, 330); X, Yy = np.meshgrid(x, y); P = np.stack([X * sd, Yy, 0 * X], -1); h = .012 * np.abs(np.sin(np.pi * X / .2)) + .05 * nz(P, .12) + .02 * nz(P, .8) + .02 * (X - R); out.append(K.mesh('deck', np.stack([X * sd, Yy, LIP + .02 + h * ss(0, .6, X - R)], -1).reshape(-1, 3), strip(len(x), len(y)), m_snow('snow.deck'), attrs=dict(dt=0 * X.ravel() + 9, cut=0 * X.ravel(), lay=0 * X.ravel())))
    return out
def rails(S):
    """턱 위의 난간: 가는 막대와 줄, 바람에 날리는 작은 삼각 깃발"""
    rg = np.random.default_rng(6); V, Fc, mi, col = [], [], [], []; nv = 0
    def add(v, f, m): nonlocal nv; V.append(np.asarray(v, float)); Fc.extend([[i + nv for i in q] for q in f]); mi.extend([m] * len(f)); nv += len(v)
    for sd in (-1, 1):                      # 바람은 양쪽 모두 왼쪽에서 오른쪽으로 분다. 오른쪽은 말뚝 간격, 기울기, 깃발이 다르고 드나드는 틈이 하나 있다
        lf = sd < 0; x0 = sd * (7.62 if lf else 7.78); ys = np.arange(19.6, END, 2.6) if lf else 21.7 + np.cumsum(np.r_[0, rg.uniform(2.5, 4.1, 24)]); ys = ys[ys < END]; gate = -1 if lf else 2
        for i, y in enumerate(ys):
            z = LIP + .02; w = .022; hp = 1.15 if lf else 1.15 + rg.uniform(-.10, .16); tx, ty = (0., 0.) if lf else rg.normal(0, .06, 2); add([(x0 + a * w + tx * q, y + b * w + ty * q, z - .3 + (hp + .3) * q) for q in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 0)
            if i + 1 < len(ys) and i != gate:
                gp = ys[i + 1] - y; sag = .07 if lf else rg.uniform(.05, .20)
                for h in (1.08, .62): u = np.linspace(0, 1, 7); q = np.stack([x0 + 0 * u, y + gp * u, z + h - sag * np.sin(np.pi * u)], 1); add(np.concatenate([q - [0, 0, .009], q + [0, 0, .009]]), [[j, j + 1, j + 8, j + 7] for j in range(6)], 0)
                for j in range(5 if lf else 4):
                    ph = rg.uniform(0, 6.28); u_ = (.28 + j * .5) / 2.6 if lf else (j + .6 + rg.uniform(-.12, .12)) / 4.2; yy = y + gp * u_; zz = z + 1.08 - sag * math.sin(math.pi * u_); s_ = rg.uniform(.08, .24); lng = .36 if lf else rg.uniform(.30, .46)
                    if lf or rg.random() > .16: add([(x0, yy - .15, zz), (x0, yy + .15, zz), (x0 + s_, yy + .10 * math.sin(ph), zz - lng)], [[0, 1, 2]], 1 + (i * 5 + j) % 3 if lf else (2, 1, 2, 3)[(i + j) % 4])
        for y, h, wi, m_, lean in (((31., 3.4, .78, 1, .0), (43., 3.4, .78, 1, .02), (62., 3.4, .78, 1, -.01)) if lf else ((27.2, 3.9, .70, 2, .05), (37.5, 3.0, .95, 1, -.03), (55., 3.6, .80, 2, .03), (70., 3.2, .8, 1, 0.))):                      # 세로로 긴 깃발
            x = sd * (7.95 if lf else 8.15); add([(x + a * .028 + lean * h * q, y + b * .028, LIP - .2 + (h + .2) * q) for q in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 0); u = np.linspace(0, 1, 16); wd = wi * np.sin(np.pi * np.clip(.12 + u * .80, 0, 1)) ** .55; bx = x + .03 + lean * (.7 + (h - .7) * u); add(np.concatenate([np.stack([bx, y + 0 * u, LIP + .7 + (h - .7) * u], 1), np.stack([bx + wd * (1 + .06 * np.sin(9 * u + y)), y + (.16 if lf else .30) * np.sin(5 * u + y), LIP + .7 + (h - .7) * u - .10 * u - .05 * np.sin(7 * u + y)], 1)]), [[j, j + 1, j + 17, j + 16] for j in range(15)], m_)
    cloth = lambda nm, c: (lambda n: n.out(n('MixShader', [.45, n.bsdf(Base_Color=c, Roughness=.7), n('BsdfTranslucent', Color=c)])))(K.N(nm)); o = K.mesh('rails', np.concatenate(V), Fc, K.plain('pole', (.10, .11, .12), .5, .4), smooth=False)
    for nm, c in (('flag.a', (.72, .16, .025)), ('flag.b', (.62, .64, .66)), ('flag.c', (.03, .10, .30))): o.data.materials.append(cloth(nm, c))
    o.data.polygons.foreach_set('material_index', np.array(mi, np.int32)); S['rails'] = o
def alps():
    """파이프 끝 너머: 밤 골짜기와 겹겹의 능선"""
    u = np.linspace(-1.25, 1.25, 1000); d = np.linspace(0, 1, 260); U, D = np.meshgrid(u, d); y = 260 * (4200 / 260) ** D; X = U * y; P = np.stack([X / 1000, y / 1000, 0 * X], -1); rid = sum((1 - np.abs(nz(P, .40 * 2 ** i, (i, 2 * i, 1)) * .8).clip(0, 1)) ** 2 * .5 ** i for i in range(6)); env = (.24 + .85 * np.abs(U + .03) ** 1.1) * ss(420, 1500, y) + .95 * ss(1700, 3300, y) + .22 * np.exp(-((y - 1150) / 260) ** 2); Z = -14 - 34 * ss(260, 600, y) + (rid * 235) * env * (y / 1800) ** .75
    n = K.N('alps'); g = n('NewGeometry'); s = n('SeparateXYZ', [g.outputs['Normal']]); t = n('TexNoise', Vector=n.coord(), Scale=.012, Detail=8, Roughness=.7).outputs[0]; f = n.map(n.math('ADD', s.outputs[2], n.math('MULTIPLY', n.math('SUBTRACT', t, .5), .9)), .52, .80); m = n.out(n.bsdf(Base_Color=n.mix(f, (.034, .042, .056), (.60, .68, .80)), Roughness=.85)); return K.mesh('alps', np.stack([X, y, Z], -1).reshape(-1, 3), strip(len(u), len(d)), m)
def village():
    """골짜기의 불빛 몇 점: 자리와 세기"""
    rg = np.random.default_rng(21); n = 34; a = np.r_[rg.normal(-.012, .030, 22), rg.normal(.055, .014, 12)]; y = 1400.; e = np.r_[rg.uniform(-.004, .020, 22) + np.abs(a[:22]) * .35, rg.uniform(.006, .034, 12)]; y = 205.; return np.stack([a * y, 0 * a + y, EYE + e * y], 1), rg.pareto(1.6, n).clip(.2, 4)      # 눈길 위의 가까운 점에 놓아 산에는 안 가리고 파이프에는 가린다
def tower(x, y, h=18., name='tower', seed=0, cols=5, rws=3, aim=(0, 24, -5)):
    """조명탑: 위로 좁아지는 격자 철탑과 디딤대, 파이프 쪽으로 숙인 등판. 등은 하나하나 밝기와 빛깔이 다르고 한둘은 꺼져 간다"""
    rg = np.random.default_rng(60 + seed); e = bpy.data.objects.new(name, None); K.link(e); e.location = (x, y, 0); st = K.plain('steel', (.20, .215, .235), .5, .30); V, Fc = [], []
    def bar(a, b, w): a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); u = np.cross(t, [.3, .2, .9]); u /= np.linalg.norm(u); v = np.cross(t, u); k = len(V) * 8; V.append(np.array([p + w * (i * u + j * v) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])); Fc.extend([[k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i] for i in range(4)])
    ww = lambda z: .95 - .50 * z / h; C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); zs = np.r_[np.arange(0, h - 1., 1.55), h - .5]
    for i, j in C4: bar((i * ww(0), j * ww(0), -1.), (i * ww(h), j * ww(h), h), .055)
    for q in range(len(zs) - 1):
        z0, z1 = zs[q], zs[q + 1]
        for c_ in range(4): (i, j), (k, l) = C4[c_], C4[(c_ + 1) % 4]; bar((i * ww(z0), j * ww(z0), z0), (k * ww(z1), l * ww(z1), z1), .028); bar((k * ww(z0), l * ww(z0), z0), (i * ww(z1), j * ww(z1), z1), .028); bar((i * ww(z1), j * ww(z1), z1), (k * ww(z1), l * ww(z1), z1), .032)
    for i in (-1, 1): bar((.10 * i + ww(0) + .12, -.05, 0), (.10 * i + ww(h) + .12, -.05, h), .018)                      # 사다리
    # 디딤대와 손잡이
    zd = h - 1.55
    for j in (-.8, .8): bar((-1.7, j, zd), (1.7, j, zd), .05); bar((-1.7, j, zd + .95), (1.7, j, zd + .95), .022)
    for i in np.linspace(-1.7, 1.7, 6): bar((i, -.8, zd), (i, .8, zd), .03); bar((i, -.8, zd), (i, -.8, zd + .95), .02); bar((i, .8, zd), (i, .8, zd + .95), .02)
    # 등판: 아래로 숙이고 파이프 쪽으로 돌린다. 등마다 통과 테두리
    c0 = np.array([0, -.55, h + .55]); n = np.array(aim, float) - np.array([x, y, 0]) - c0; n /= np.linalg.norm(n); n = n + np.array([0, -.30, .18]); n /= np.linalg.norm(n); ex = np.cross([0, 0, 1.], n); ex /= np.linalg.norm(ex); ex = -ex if ex[0] < 0 else ex; ez = np.cross(n, ex); ez = -ez if ez[2] < 0 else ez; at = lambda u, v, d=0.: c0 + ex * u + ez * v + n * d; dx, dz = .86, .84; W_, H_ = (cols - 1) * dx / 2, (rws - 1) * dz / 2
    for r_ in range(rws): bar(at(-W_ - .35, r_ * dz - H_, -.30), at(W_ + .35, r_ * dz - H_, -.30), .05)
    for q in (-W_ * .55, W_ * .55): bar(at(q, -H_ - .3, -.36), at(q, H_ + .3, -.36), .06); bar(at(q, 0, -.36), (np.sign(q) * ww(h) * .8, .1, h - .3), .05)
    m = 20; t = np.linspace(0, 2 * np.pi, m, endpoint=False); D, G, B, Wm, HV, HF = [], [], [], [], [], []; lit = rg.uniform(.42, 1.12, cols * rws); lit[rg.permutation(cols * rws)[:3]] = (.015, .16, .30); disc = lambda c, rr, d=0.: c + (np.cos(t)[:, None] * ex + np.sin(t)[:, None] * ez) * rr + n * d
    for i in range(cols * rws):
        c = at((i % cols) * dx - W_ + rg.normal(0, .015), (i // cols) * dz - H_ + rg.normal(0, .015)); k = len(D) * (3 * m); D.append(np.concatenate([disc(c, .035), disc(c, .12), disc(c, .235)])); G.append(list(range(k, k + m))); G += [[k + q * m + j, k + q * m + (j + 1) % m, k + (q + 1) * m + (j + 1) % m, k + (q + 1) * m + j] for q in range(2) for j in range(m)]; B.append(lit[i] * np.repeat([1.6, 1.0, .22], m)); Wm.append(np.full(3 * m, rg.random() ** 2.5))
        k = len(HV) * (3 * m); HV.append(np.concatenate([disc(c, .27, .05), disc(c, .27, -.10), disc(c, .13, -.32)])); HF += [[k + q * m + j, k + q * m + (j + 1) % m, k + (q + 1) * m + (j + 1) % m, k + (q + 1) * m + j] for q in range(2) for j in range(m)] + [list(range(k + 2 * m, k + 3 * m))]
    o = K.mesh(name + '.mast', np.concatenate(V), np.array(Fc), st, smooth=False); o.parent = e; g = K.mesh(name + '.cans', np.concatenate(HV), HF, st, smooth=False); g.parent = e; q = K.N('lamp'); a_ = lambda nm: q('Attribute', attribute_name=nm).outputs['Fac']; lamp = q.out(q('Emission', Color=q.mix(a_('wm'), (.76, .88, 1.), (1., .88, .66)), Strength=q.math('MULTIPLY', a_('lit'), 17.))); lamp.cycles.emission_sampling = 'NONE'
    l = K.mesh(name + '.lamps', np.concatenate(D), G, lamp, smooth=False, attrs=dict(lit=np.concatenate(B), wm=np.concatenate(Wm))); l.parent = e; l.visible_diffuse = l.visible_glossy = False; l.visible_shadow = False; e['lamp'] = tuple(float(v) for v in np.array([x, y, 0]) + c0 + n * .1); e['lit'] = [float(lit[i::cols].mean()) for i in range(cols)]; e['ex'] = tuple(float(v) for v in ex * dx); return e
BEAMS = dict(towerL=((-3.4, 25., -6., .066, .95), (-.6, 31., -7., .050, .60), (3.2, 27., -5., .085, .75), (6.6, 38., -2., .060, .42)), towerR=((5.0, 30., -5., .058, .55), (1.6, 27., -7., .080, .85), (-2.8, 35., -6., .052, .50)))                       # 빛줄기마다: 겨눈 자리(x, y, z), 벌어짐, 세기
def shafts(S, rgb, Z, D, co):
    """조명탑에서 눈가루 속으로 내려오는 빛줄기: 시선이 줄기를 지나는 두께만큼 밝고, 멀어질수록 넓고 옅다. 바람에 쓸린 눈가루의 결이 비친다"""
    import cv2
    on = S['flood0'].data.energy / 1.9e5 if 'flood0' in S else 1.                                       # 넘김에서 조명이 잦아들면 빛줄기도 함께 잦아든다
    h, w = Z.shape; s = max(1, round(w / 640)); d = D[s // 2::s, s // 2::s].astype(np.float32); ln = np.linalg.norm(d, axis=2); u = d / ln[..., None]; dd = np.linalg.norm(D, axis=2); rg = np.random.default_rng(12); up = lambda m: cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    for e in S['towers']:
        p0 = np.array(e['lamp']); ex = np.array(e['ex']); lit = list(e['lit']); nb = len(BEAMS[e.name])
        for j, (ax, ay, az, sp, am) in enumerate(BEAMS[e.name]):
            q = p0 + ex * ((j + .5) / nb - .5) * len(lit); a = np.array([ax, ay, az]) - q; a /= np.linalg.norm(a); w0 = co - q; b = u @ a.astype(np.float32); d0 = u @ w0.astype(np.float32); e0 = float(a @ w0); den = np.maximum(1 - b * b, .02); sr = (b * e0 - d0) / den; sa = (e0 - b * d0) / den; C = w0.astype(np.float32) + u * sr[..., None] - a.astype(np.float32) * sa[..., None]; rr = np.linalg.norm(C, axis=2); rho = .38 + np.maximum(sa, 0) * sp; P = co.astype(np.float32) + u * sr[..., None]; tex = (.78 + .34 * nz(P * [1, 1, .55], .30, (j, 0, 3)) + .20 * nz(P * [1, 1, .5], .95, (0, j, 1))).clip(.12, 1.8)
            v = on * am * .115 * (.38 / rho) ** .72 * np.exp(-1.35 * (rr / rho) ** 2) / np.sqrt(den) * ss(-.1, .5, sa) * np.exp(-np.maximum(sa, 0) / 19.) * ss(0, 3, sr) * tex; vis = ss(-1.5, 2.5, Z * dd - up(sr)); rgb += (up(v) * vis)[..., None].astype(np.float32) * np.array([.52, .74, 1.], np.float32)
            n = 520; t_ = 1.6 + 25 * rg.random(n) ** .8; f = np.cross(a, [0, 0, 1.]); f /= np.linalg.norm(f); g = np.cross(a, f); an = rg.uniform(0, 6.28, n); ra = (.38 + t_ * sp) * np.sqrt(rg.random(n)) * .95; Q = q + a * t_[:, None] + (f * np.cos(an)[:, None] + g * np.sin(an)[:, None]) * ra[:, None]; K.sparks(rgb, Z, Q, .012, (np.array([.70, .86, 1.]) * (on * am * np.exp(-t_ / 12.) * rg.pareto(1.8, n).clip(.05, 7) * .42)[:, None]).astype(np.float32), soft=.5)
# ---------------------------------------------------------------- 빛의 고리
def past(th, head=HEAD):
    """고리 위의 각 -> 선수가 지나간 뒤로 돌아간 각(아직 안 지나갔으면 음수). head 는 HEAD+2π(시작) 에서 HEAD(원이 닫힘) 로 준다"""
    return HEAD + (th - HEAD) % (2 * np.pi) - head
GAP = (.31, .40, .62, .36)                                                               # 뒤쪽으로 비우는 각(시작, 끝), 앞쪽으로 비우는 각(시작, 끝)
def aloft(head): return 1 - ss(0., 2.1, np.asarray(head, float) - HEAD)                    # 0 벽을 탄다 -> 1 하늘에 떠 있다(쉬는 그림)
def clearing(th, head=HEAD):
    """선수 둘레는 어두운 하늘로 남긴다(1 그대로, 0 빛 없음)"""
    lead = (np.asarray(th, float) - head) % (2 * np.pi); return 1 - aloft(head) * (1 - ss(GAP[0], GAP[1], lead) * ss(GAP[3], GAP[2], 2 * np.pi - lead))
def bright(th, head=HEAD):
    a = past(th, head); u = np.maximum(a, 0); lit = (.34 + .66 * np.exp(-u / 2.0) + .5 * np.exp(-u / .25)) * (a >= 0) * (1 - ss(0, .7, head - HEAD) * (1 - ss(0, .35, 2 * np.pi + HEAD - head - u))); return lit * clearing(th, head)
def ring_light():
    """눈을 실제로 물들이는 빛의 고리(카메라에는 안 보인다)"""
    nt, nu = 240, 6; th = np.linspace(0, 2 * np.pi, nt, endpoint=False); ph = np.linspace(0, 2 * np.pi, nu, endpoint=False); T, U = np.meshgrid(th, ph, indexing='ij'); r = R - .16 + .035 * np.cos(U); V = np.stack([r * np.cos(T), YT + .035 * np.sin(U), r * np.sin(T)], -1).reshape(-1, 3); f = np.array([[i * nu + j, i * nu + (j + 1) % nu, ((i + 1) % nt) * nu + (j + 1) % nu, ((i + 1) % nt) * nu + j] for i in range(nt) for j in range(nu)])
    n = K.N('ring.light'); b = n('Attribute', attribute_name='b').outputs['Fac']; o = K.mesh('ring.light', V, f, n.out(n('Emission', Color=(1., .33, .07, 1), Strength=n.math('MULTIPLY', b, 21.))), attrs=dict(b=np.repeat(bright(th), nu))); o.visible_camera = False; o.visible_glossy = True; o.visible_shadow = False; return o
def draw_ring(S, head):
    """선수가 지나간 데까지만 고리를 켠다: 눈을 물들이는 빛, 눈 속의 빛"""
    if S.get('lit') == head: return
    o = S['ring']; th = np.repeat(np.linspace(0, 2 * np.pi, 240, endpoint=False), 6); o.data.attributes['b'].data.foreach_set('value', bright(th, head).astype('f4')); o.data.update_tag(); S['wall'].active_material.node_tree.nodes['head'].outputs[0].default_value = head; S['lit'] = head
def rider():
    import rider as RD; return store.cached(HERE, 'rider-r3', RD.build, 'air')
def fans(S):
    """턱 위에서 올려다보는 사람 몇: 크기를 알려 주는 콩알"""
    rg = np.random.default_rng(8); m = people.m_crowd(); kinds = []; S['fans'] = []
    for i, k in enumerate((0, 1, 4, 2, 3, 1, 0, 4)): V, F_, c, w, _ = people._fan(np.random.default_rng(80 + i), k); o = people.mesh(f'fan.{i}', V, F_, m, None, dict(col=c, coat=w)); o.hide_render = True; kinds.append(o)
    for sd, ys in ((-1, (23.2, 24.1, 27.5, 31.0, 31.8, 40.5, 43., 52., 53., 66., 71.)), (1, (22.6, 28.8, 29.6, 30.3, 35.5, 41.8, 47., 48., 60., 63., 75.))):
        for y in ys: X = sd * rg.uniform(7.95, 8.5); o = bpy.data.objects.new('fan', kinds[rg.integers(8)].data); K.link(o); o.location = (X, y, LIP + .03); o.rotation_euler = (0, 0, math.atan2(-(sd * 3.5 - X), (YT - y)) + rg.normal(0, .25)); o.scale = (rg.uniform(.94, 1.05),) * 3; S['fans'].append(o)
def build():
    S = dict(wall=wall(), deck=deck(), alps=alps(), ring=ring_light()); S['towers'] = [tower(-17., 44, 18., 'towerL', 1, 5, 3, (0, 22, -5)), tower(18.6, 47.5, 19.4, 'towerR', 6, 4, 4, (-2, 26, -5))]; rails(S); fans(S); pose_cam()
    S['me'] = store.cached(HERE, 'me-p03', lambda: people.me(page=3, power=60.)); S['me'].location = ((STAND[0] - 640) / F * 19 - .52, 18.78, -R); bpy.context.view_layer.update(); q, _ = K.px((np.array(S['me'].matrix_world) @ np.r_[np.array(S['me']['lantern']), 1.])[None, :3]); print('  등불 자리 %.1f %.1f' % tuple(q[0])); S['rider'] = rider(); lights(S); return S
def linked(o, recv=None, block=None):
    """빛 하나를 이것들에게만 비추거나(recv), 이것들만 그림자를 만들게(block) 한다"""
    for a, L in (('receiver_collection', recv), ('blocker_collection', block)):
        if L is not None: g = bpy.data.collections.new(o.name + a[:4]); [g.objects.link(x) for x in L]; setattr(o.light_linking, a, g)
    return o
def lights(S):
    for o in [o for o in bpy.context.scene.objects if o.type == 'LIGHT' and o.parent is None]: bpy.data.objects.remove(o)
    for i, sd in enumerate((-1, 1)):                      # 저 끝 위에서 벽을 비스듬히 스치는 빛: 왼쪽 등이 오른쪽 벽을, 오른쪽 등이 왼쪽 벽을
        S[f'flood{i}'] = K.light('SPOT', (sd * 9.5, 78, 9.), (-sd * 6.4, 31, -3.2), e=(1.9e5, 6.2e4)[i], col=(.60, .79, 1.), size=.7, spot=21, blend=1., name=f'flood{i}', cam=False)
    S['deep'] = K.light('SPOT', (0, 130, 26), (0, 84, -6), e=1.75e5, col=(.42, .64, 1.), size=1.5, spot=60, blend=.9, name='deep', cam=False); S['moon'] = linked(K.light('SUN', (-50, 12, 34), (0, 0, 0), e=.75, col=(.45, .62, 1.), size=3., name='moon'), recv=[S['alps'], *S['deck']]); S['rim'] = linked(K.light('SPOT', (10.5, 31, 13), (4.4, YT, 5.0), e=6.0e4, col=(.80, .90, 1.), size=.6, spot=30, blend=.7, name='riderlight', cam=False), recv=[S['rider'], *S['rider'].children_recursive]); fig = [S['rider'], *S['rider'].children_recursive]; S['warm'] = linked(K.light('SPOT', (-3.2, 27.5, 9.5), (3.9, YT, 5.2), e=1.9e4, col=(1., .50, .18), size=.8, spot=34, blend=.7, name='riderwarm', cam=False), recv=fig); S['lift'] = linked(K.light('SPOT', (1.5, 7., -6.), (4., YT, 4.3), e=5.0e3, col=(1., .90, .78), size=1.5, spot=30, blend=.8, name='riderlift', cam=False), recv=fig); S['sky'] = K.light('AREA', (0, 14, 16), (0, 18, -7), e=60., col=(.26, .46, 1.), size=26., size_y=30., name='sky', cam=False)
    S['word'] = linked(K.light('AREA', (6.95, 13.2, 2.4), (6.55, 13.2, -2.4), e=520., col=(1., .88, .70), size=10., size_y=.14, name='word', cam=False), recv=[S['wall']], block=[S['wall']])                       # 턱에 숨은 긴 등: 새긴 말의 골을 위에서 비스듬히 훑는다
    for i, sd in enumerate((-1, 1)): S[f'deck{i}'] = linked(K.light('SPOT', (sd * 17, 60, 17), (sd * 7.6, 30, .5), e=2.4e4, col=(.72, .86, 1.), size=.6, spot=46, blend=.9, name=f'deck{i}', cam=False), recv=[*S['deck'], S['rails'], *S['fans']])       # 턱 위의 사람과 깃발을 뒤에서 떼어 낸다
    mast = [c for e in S['towers'] for c in e.children_recursive if not c.name.endswith('.lamps')]; S['mast'] = linked(K.light('SUN', (40, -6, 14), (0, 44, 6), e=.10, col=(.50, .68, 1.), size=4., name='mast'), recv=mast)                       # 어둠 속에 보일 듯한 철탑: 달빛은 옆에서, 등판 아래쪽은 새어 나온 빛을 받는다
    for e in S['towers']: q = e.location; sd = 1 if q[0] > 0 else -1; S['spill' + e.name[-1]] = linked(K.light('SPOT', (q[0] - sd * 5., q[1] - 9., e['lamp'][2] + 5.), (q[0], q[1], e['lamp'][2] - 5.), e=1500., col=(.72, .86, 1.), size=.5, spot=52, blend=1., name='spill' + e.name[-1], cam=False), recv=[c for c in e.children_recursive if not c.name.endswith('.lamps')])
    for c in S['me'].children_recursive:
        if c.type == 'LIGHT': c.data.energy = 150.
AT = (806., 186.); TILT = -3.                                                             # 쉬는 그림에서 보드 가운데가 앉는 자리(화면 px), 보드 기울기(도)
def ride(S, a=HEAD, size=2.6):
    """선수를 고리 위 각 a 에 놓는다. 벽에서는 보드가 바깥을 보고 시계 방향으로 돌고, 꼭대기를 넘으며 마저 돌아 바로 선 채 고리 안쪽 하늘에 뜬다"""
    w = float(aloft(a)); r_ = people._rot; turn = math.degrees(a) + 90. + w * (TILT - math.degrees(HEAD) - 90.); M = r_('z', -12. * w) @ r_('y', -turn) @ r_('x', -16. + 8. * w) @ r_('z', 28. * w) @ np.diag([-1., -1., 1.]); p = np.array([math.cos(a) * (R - .1), YT - .1, math.sin(a) * (R - .1)]); q = np.array([(AT[0] - 640) / F * YT, YT - .1, EYE + (HOR - AT[1]) / F * YT]); p = p + w * (q - np.array([math.cos(HEAD) * (R - .1), YT - .1, math.sin(HEAD) * (R - .1)])); S['at'] = p; near = 1 - w * 1.2 / YT; p = np.array([0, 0, EYE]) + (p - [0, 0, EYE]) * near; size *= near; m = Matrix.Identity(4)       # 하늘에 뜬 만큼 카메라 쪽으로 당긴다(화면 자리와 크기는 그대로): 눈보라와 고리의 가닥이 몸 앞이 아니라 뒤로 지나간다
    for i in range(3):
        for k in range(3): m[i][k] = float(M[i, k]) * size
        m[i][3] = float(p[i])
    S['rider'].matrix_world = m
def pose_cam(): K.camera(**CAM)
def pose(S, t=0.): pose_cam(); S['head'] = HEAD; draw_ring(S, HEAD); ride(S, HEAD)
def rim(S): t = np.linspace(0, 2 * np.pi, 180, endpoint=False); return np.stack([R * np.cos(t), 0 * t + YT, R * np.sin(t)], 1)
def glints(rgb, Z, S, n=22000):
    """눈 알갱이의 반짝임: 벽의 정해진 자리에 박힌 거울 조각. 그 자리에 닿은 빛의 색으로 빛나고, 눈이 움직이면 깜빡인다"""
    h, w = Z.shape
    if 'glint' not in S:
        o = S['wall']; v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); rg = np.random.default_rng(5); q = np.repeat(np.gradient(np.log(v[::1300, 1])), 1300) / v[:, 1] ** .3 * (v[:, 1] > 6); i = rg.choice(len(v), n, p=q / q.sum()); d = v[i] * [1, 0, 1]; S['glint'] = (v[i] - d / np.linalg.norm(d, axis=1)[:, None] * .012, rg.normal(0, 1, (n, 3)), rg.pareto(1.05, n).clip(0, 60) * .55, rg.random(n))
    P, ax, am, ph = S['glint']; c = np.array(bpy.context.scene.camera.location); e = P - c; e /= np.linalg.norm(e, axis=1)[:, None]; tw = np.clip(np.cos(2 * np.pi * (ph + (e * ax).sum(1) * 5.)), 0, 1) ** 6; q, z = K.px(P); x, y = (q[:, 0] * w / 1280).astype(int), (q[:, 1] * w / 1280).astype(int); ok = (x >= 0) & (y >= 0) & (x < w) & (y < h) & (z > 1); L = np.zeros((n, 3), np.float32); L[ok] = rgb[y[ok], x[ok]]; lum = L.max(1, keepdims=True); col = (L * .55 + lum * .45 * np.array([.8, .92, 1.])) * (am * tw * 3.2)[:, None] * np.minimum(lum / .25, 1.6) ** 1.2; K.sparks(rgb, Z, P[ok], .003, col[ok].astype(np.float32), soft=.25)
def post(S, L, t=0.):
    rgb, Z = L['rgb'].astype(np.float32).copy(), L['z']; h, w = Z.shape; k = w / 1280; rg = np.random.default_rng(1); hd = S.get('head', HEAD); far = Z > 9e4; near = K.haze(rgb, Z, 150, (.0062, .0125, .0270), start=24, amount=.50); mt = (Z > 240) & ~far; rgb = np.where(far[..., None], rgb, np.where(mt[..., None], K.haze(rgb * 1.6, Z, 4200, (.012, .026, .056), start=300), near))
    W1 = K.where(np.ones((h, w), np.float32)); co = np.array(bpy.context.scene.camera.location, np.float32); D = W1 - co; el = np.clip(D[..., 2] / np.maximum(np.hypot(D[..., 0] * .2, D[..., 1]), 1e-3) * F, 0, 999); rgb += (far * (np.exp(-el / 46) * 2.6 + np.exp(-el / 170)))[..., None] * np.array([.0034, .0070, .0140], np.float32)
    # 별. 글자가 앉는 가운데는 40% 솎는다
    n = 5200; u = np.stack([rg.uniform(-.9, .9, n), np.ones(n), rg.uniform(-.05, .6, n)], 1); m_ = .030 * rg.pareto(1.5, n).clip(0, 60); px, py = 640 + F * u[:, 0], HOR - F * u[:, 2]; mid = ss(360, 420, px) * ss(920, 860, px) * ss(180, 230, py) * ss(440, 390, py); keep = rg.random(n) > .42 * mid; K.sparks(rgb, Z, u[keep] * 60000, 0, (np.array([.75, .87, 1.]) * (m_ * (1 - .35 * mid))[keep, None]).astype(np.float32), soft=1.)
    vp, vi = village(); K.sparks(rgb, Z, vp, 0, (np.array([1., .58, .25]) * vi[:, None] * 5.).astype(np.float32), soft=20.); K.sparks(rgb, Z, vp, 1.6, (np.array([1., .42, .14]) * vi[:, None] * 4.).astype(np.float32), soft=20.)
    shafts(S, rgb, Z, D, co); glints(rgb, Z, S)
    # 빛의 고리 둘레의 눈안개
    tt = (YT - co[1]) / np.where(np.abs(D[..., 1]) < 1e-5, 1e-5, D[..., 1]); X, Zz = co[0] + D[..., 0] * tt, co[2] + D[..., 2] * tt; r_ = np.hypot(X, Zz); a = np.arctan2(Zz, X); d = (r_ - R) / R * 292; q = np.stack([np.cos(a) * 2, np.sin(a) * 2, np.clip(d, -400, 400) / 90], -1); lead = (HEAD - a) % (2 * np.pi) if hd <= HEAD + 1e-6 else (hd - a) % (2 * np.pi)
    fly = float(aloft(hd)); glow = np.maximum(bright(a, hd), 1.5 * (1 - fly) * np.exp(-lead / .12)); air = (np.exp(-np.abs(d) / 16) * .050 + np.exp(-np.abs(d) / 62) * .018) * glow * (1 + .35 * nz(q, .8)).clip(.2, 2) * np.where(Z > tt * 1.02, 1., .35) * (tt > 0); rgb += (air[..., None] * np.array([1., .36, .10], np.float32)).astype(np.float32)
    # 궤적: 타는 심지 하나와 그 둘레를 감는 실오라기들
    m = int(2700 * k) + 500; nf = 46; T = np.linspace(0, 2 * np.pi, m, endpoint=False)[None] + rg.uniform(0, .01, (nf, 1)); c, s = np.cos(T), np.sin(T); q = np.stack([c, s, 0 * T], -1); core = 7; ag = np.maximum(past(T, hd), 0); amp = np.r_[np.full(core, .012), np.abs(rg.normal(0, .13, nf - core)) + .02][:, None] * (.55 + .45 * np.clip(ag / 2., 0, 1)); of = rg.uniform(0, 9, (nf, 1, 1)); dr = amp * nz(q + of, .9); dy = amp * nz(q + of + 5, .8)
    up = ss(-.15, .25, s); r = R + dr * up - (np.abs(dr) * .25 + .02) * (1 - up); P = np.stack([r * c, YT + dy * (1 + 1.2 * (1 - up)), r * s], -1).reshape(-1, 3); b = bright(T, hd) * (1 + 1.4 * (1 - up)) * np.r_[np.full(core, 1.15), rg.uniform(.05, .42, nf - core)][:, None] * (.72 + .30 * nz(q * 3 + of, 1.6)).clip(.08, 2); col = K.fire(np.clip(ag / 6.5 + rg.uniform(0, .22, (nf, 1)) - .10, 0, .60).ravel()) * (b.ravel() * 1.35)[:, None]; on = b.ravel() > 0; K.sparks(rgb, Z, P[on], .010, col[on].astype(np.float32), soft=.5)
    # 궤적에서 떨어지는 빛 알갱이
    n = 9000; T = HEAD + 2 * np.pi * rg.uniform(0, 1, n) ** 1.6; c, s = np.cos(T), np.sin(T); ag = past(T, hd); g = np.abs(rg.normal(0, .34, n)) * (.4 + np.maximum(ag, 0) / 6.28); P = np.stack([(R + rg.normal(0, .10, n) + g * .35) * c, YT + rg.normal(0, .28, n), (R + rg.normal(0, .10, n) + g * .35) * s - g * .55], 1); on = ag >= 0; K.sparks(rgb, Z, P[on], .006, (K.fire(rg.uniform(.05, .62, n)) * (bright(T, hd) * .20 * rg.pareto(1.7, n).clip(0, 12))[:, None])[on].astype(np.float32), soft=.4)
    # 선수 뒤로 부채처럼 흩어지는 눈. 벽을 탈 때는 안쪽으로, 날 때는 바깥으로
    at = S.get('at'); o = np.array([math.cos(hd), math.sin(hd)]) * R; o = o if at is None else o + fly * (np.array([at[0], at[2]]) - o); bk = np.array([-math.sin(hd), math.cos(hd)]); ou = np.array([math.cos(hd), math.sin(hd)]) * (2 * float(ss(-.25, .25, math.sin(hd))) - 1); pw = S.get('spray', 1.)
    for n, sz, am, wide in ((1500, .34, .75, .30), (34000, .009, .060, .36)):
        ag = rg.uniform(.02, 1, n) ** 1.25; th = rg.normal(.36, wide, n); sp = rg.uniform(1.2, 7.2, n) * ag; v = (np.cos(th)[:, None] * bk + np.sin(th)[:, None] * ou) * sp[:, None]; P = np.stack([o[0] + v[:, 0] + rg.normal(0, .08, n), YT - .1 + rg.normal(0, .35, n) * (.3 + ag), o[1] + v[:, 1] - 1.2 * ag ** 2 + rg.normal(0, .08, n)], 1); wm = np.exp(-ag * 3.0)[:, None]; q = rg.pareto(2.2, n).clip(0, 7) if n > 2000 else rg.uniform(.4, 1.2, n); col = (np.array([.60, .79, 1.]) * (1 - wm) + np.array([1., .55, .22]) * wm) * (q * am * pw * (1 - ag) ** .8)[:, None]; K.sparks(rgb, Z, P, sz * (.5 + 1.6 * ag), col.astype(np.float32), soft=.5)
    return rgb
if __name__ == '__main__': K.page(globals())
