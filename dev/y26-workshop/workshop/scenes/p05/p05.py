import sys, os, math; _H = os.path.dirname(os.path.abspath(__file__)); _Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [_Y + '/k', _Y + '/assets', _Y + '/scenes', _H]
import k26 as K, people, moon, flora, wolf, numpy as np, bpy, cv2
from scipy.interpolate import PchipInterpolator as PCH
CIRCLE = (430, 350, 316); FLAME = (935, 662); EARTH = (656, 62, 15); QUIET = [(780, 60, 1240, 470)]
LOOK = dict(ev=0., bloom=.13, bsize=1.5, vignette=.18, sat=1.16); START = dict(world=(.0012, .0018, .0034), bounces=3, clamp=4.); PERIOD = None
WOLF = (318, 18.1, 10., 1.20)                                                              # 늑대: 화면 x, 거리, 도는 각, 크기
GROUND = (5., (-.010, -.046, -.107, -.1375))                                               # 바위가 뒤로 낮아지는 만큼 몸을 세우고, 네 발을 바위에 붙인다(왼앞, 오른앞, 왼뒤, 오른뒤. 늑대 자로)
ME = dict(px=1000, d=24.2, turn=112., k=1.12, lamp=(-.98, -.22), power=560., glow=2.4)                 # '나': 화면 x, 거리(m), 도는 각(늑대는 왼쪽 앞에 있다), 크기, 등을 내려놓은 자리(그에게서 오른쪽, 앞으로 m)
LENS = 50.; F = LENS / 36 * 1280; PITCH = math.atan(240 / F); DM = 4000.                    # 지평선 y=600, 달까지(그림 속) 4 km
_f = np.array([0, math.cos(PITCH), math.sin(PITCH)]); _u = np.array([0, -math.sin(PITCH), math.cos(PITCH)])
def ray(px, py): return _f + np.array([1., 0, 0]) * (px - 640) / F - _u * (py - 360) / F
def at(px, py, d): v = ray(px, py); return v * (d / v[1])                                      # 화면 점을 지나는, 앞으로 d(m) 떨어진 월드 점
_e = ray(430, 350); MC = _e / np.linalg.norm(_e) * DM
MR = DM * math.sin(math.atan(316 / math.hypot(F, 0)) * 1.)                                      # 뒤에서 px 로 다시 맞춘다
# ---------------------------------------------------------------- 땅: 거리마다 화면에서 본 능선의 높이(px)를 적는다
PLANE = [(6., [(0, 900), (1280, 900)]), (10., [(0, 770), (430, 800), (800, 830), (1280, 820)]), (14., [(-100, 660), (0, 672), (200, 690), (430, 706), (640, 730), (800, 744), (1280, 735)]),
 (18., [(-150, 520), (0, 556), (120, 566), (260, 560), (400, 562), (520, 575), (620, 604), (730, 648), (850, 688), (1000, 702), (1280, 690)]), (22., [(-150, 540), (0, 575), (260, 585), (430, 590), (560, 610), (700, 648), (850, 676), (1010, 674), (1150, 660), (1280, 640)]),
 (30., [(-150, 570), (0, 600), (430, 625), (700, 646), (850, 653), (1010, 643), (1150, 622), (1280, 598)]), (40., [(-100, 590), (430, 632), (700, 640), (850, 634), (1010, 621), (1150, 592), (1280, 562)]), (62., [(-100, 600), (430, 630), (700, 630), (850, 620), (1010, 600), (1150, 566), (1280, 532)]),
 (110., [(-100, 596), (0, 602), (200, 618), (430, 622), (560, 612), (660, 624), (760, 630), (860, 624), (960, 604), (1050, 584), (1160, 560), (1280, 528)]), (220., [(-200, 612), (500, 620), (700, 632), (900, 626), (1100, 606), (1500, 590)]), (400., [(-200, 640), (1500, 640)])]
def ground(X, Y):
    """높이 (m). X, Y 같은 꼴"""
    D = np.array([d for d, _ in PLANE]); Z = []
    for d, c in PLANE:
        q = np.array([at(a, b, d) for a, b in c]); x, z = q[:, 0], q[:, 2]; f = PCH(x, z) if len(x) > 2 else None; Xc = np.clip(X, x[0], x[-1]); Z.append(f(Xc) if f is not None else np.interp(X, x, z))
    Z = np.array(Z); l = np.log(D); return _interp(l, Z, np.log(np.clip(Y, D[0], D[-1])))
def _interp(l, Z, t):
    n = len(l); h = np.diff(l); s = np.diff(Z, axis=0) / h.reshape(-1, *[1] * (Z.ndim - 1)); m = np.zeros_like(Z); m[1:-1] = np.where(s[:-1] * s[1:] > 0, 2 * s[:-1] * s[1:] / (s[:-1] + s[1:] + np.sign(s[:-1] + s[1:]) * 1e-9 + 1e-12), 0); m[0], m[-1] = s[0], s[-1]; i = np.clip(np.searchsorted(l, t) - 1, 0, n - 2); u = (t - l[i]) / h[i]; T = lambda A: np.take_along_axis(A, i[None], 0)[0]; a, b, c, d = T(Z), T(Z[1:]), T(m) * h[i], T(m[1:]) * h[i]; return a * (1 + 2 * u) * (1 - u) ** 2 + c * u * (1 - u) ** 2 + b * u * u * (3 - 2 * u) + d * u * u * (u - 1)
WAY = [(205, 19.2), (262, 18.7), (322, 18.1), (400, 17.3), (490, 16.3), (590, 15.9), (700, 16.8), (805, 19.3), (900, 23.2), (985, 28.6), (1060, 35.), (1130, 44.), (1185, 58.), (1200, 80.)]    # 길 (화면 x, 거리)
def way(n=600):
    q = np.array([[(a - 640) / F * d * 1.0, d] for a, d in WAY]); return flora.bez(np.c_[q, 0 * q[:, 0]], n)[:, :2]
_NT = {}
def nz(P, f, o=0): return people.noise(np.stack([P[0], P[1], 0 * P[0] + o], -1), f, (o, o * 2, 0))
def terrain():
    from scipy.spatial import cKDTree
    px = np.r_[np.linspace(-1500, -225, 60), np.arange(-220, 1502, 2.6), np.linspace(1507, 2800, 60)]; d = np.r_[np.linspace(1.5, 6.9, 24), np.geomspace(7., 390., 500)]; X = (px[None] - 640) / F * d[:, None]; Y = np.repeat(d[:, None], len(px), 1); Z = ground(X, Y); w = way(1500); q, i = cKDTree(w).query(np.stack([X, Y], -1).reshape(-1, 2)); q = q.reshape(X.shape); wd = .30 + .10 * nz((X, Y), .8, 3); on = 1 - np.clip((q - wd) / .26, 0, 1); on = on * on * (3 - 2 * on); far = np.clip(Y / 60, .6, 4)
    r = .07 * nz((X, Y), .16, 1) * far + (.026 * nz((X, Y), .7, 2) + .020 * nz((X, Y), 2.1, 4) + .012 * nz((X, Y), 5.5, 5)) * (1 - .55 * on); Z = Z + r - .055 * on + .04 * np.exp(-((q - wd - .25) / .18) ** 2)
    n, m = X.shape; k = np.arange(n * m).reshape(n, m); f = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4); return np.stack([X, Y, Z], -1), f, on, q
def z_at(T, x, y):
    from scipy.ndimage import map_coordinates as mc
    x, y = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))); G = T[0]; return mc(G[..., 2], [np.interp(y, G[:, 0, 1], np.arange(len(G))), np.interp(x / y, G[0, :, 0] / G[0, 0, 1], np.arange(G.shape[1]))], order=1)
def soil():
    n = K.N('soil'); c = n.coord(); on = n('Attribute', attribute_name='on').outputs['Fac']; a = n('TexNoise', Vector=c, Scale=1.1, Detail=8, Roughness=.6); b = n('TexNoise', Vector=c, Scale=24, Detail=6, Roughness=.7); v = n('TexVoronoi', Vector=c, Scale=30.); p = n.math('ADD', a.outputs[0], n.math('MULTIPLY', b.outputs[0], .7)); col = n.mix(n.map(p, .55, 1.15), (.012, .010, .007), (.052, .042, .028)); pa = n.mix(n.map(p, .55, 1.1), (.085, .070, .052), (.235, .200, .155)); col = n.mix(on, col, pa); r = n.math('SUBTRACT', .92, n.math('MULTIPLY', on, n.map(a.outputs[0], .35, .65, .04, .22))); return n.out(n.bsdf(Base_Color=col, Roughness=r, Normal=n.bump(n.math('ADD', b.outputs[0], n.math('MULTIPLY', n.map(v.outputs[0], 0, .5), .3)), .9, .03)))
def prints(T, w):
    """늑대 발자국: 거의 한 줄로, 큰 볼과 발가락 넷"""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]; g = np.random.default_rng(7); V, F, c = [], [], 0; t = np.linspace(0, 2 * np.pi, 9)[:-1]; end = np.interp((985 - 640) / F_ * 28.6, w[:, 0], L)
    for i, u in enumerate(np.arange(4.6, end - 1.3, .43)):
        p = np.array([np.interp(u, L, w[:, k]) for k in (0, 1)]); q = np.array([np.interp(u + .1, L, w[:, k]) for k in (0, 1)]); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0]]); o = p + n * (.075 if i % 2 else -.075) + g.normal(0, .02, 2)
        for a, b, r1, r2 in ((-.030, 0, .040, .046), (.032, .018, .024, .015), (.032, -.018, .024, .015), (.012, .044, .021, .014), (.012, -.044, .021, .014)):
            e = o + d * a * 1.25 + n * b * 1.25; q = e + np.outer(np.cos(t) * r1 * 1.3, d) + np.outer(np.sin(t) * r2 * 1.3, n); z = z_at(T, q[:, 0], q[:, 1]) + .010; V += [np.c_[q, z]]; F += [[c, c + 1, c + 2, c + 3], [c, c + 3, c + 4, c + 7], [c + 4, c + 5, c + 6, c + 7]]; c += 8
    return K.mesh('prints', np.concatenate(V), np.array(F), K.plain('print', (.012, .010, .008), .95), smooth=False)
F_ = F
def build():
    S = {}; S['T'] = T = terrain(); g = S['ground'] = K.mesh('ground', T[0].reshape(-1, 3), T[1], soil(), attrs={'on': T[2].ravel()}); w = way(1500); rg = np.random.default_rng(3)
    # 풀
    from scipy.spatial import cKDTree; tw = cKDTree(w); gx = lambda px, d: (px - 640) / F * d
    N = 21000; px = rg.uniform(-140, 1420, N); d = np.exp(rg.uniform(math.log(12.2), math.log(95), N)); x = gx(px, d); q, _ = tw.query(np.c_[x, d]); c = people.noise(np.c_[x, d, 0 * x], .42, (4, 1, 0)) + .5 * people.noise(np.c_[x, d, 0 * x], 1.3, (1, 1, 3)); m = (q > .42 + rg.random(N) ** 2 * .5) & (c > -.95 + rg.normal(0, .5, N)); x, d, c = x[m], d[m], c[m]; mx = gx(ME['px'], ME['d']) + ME['lamp'][0] / 2; low = 1 - .82 * np.exp(-((x - mx) / 1.25) ** 4 - ((d - ME['d'] + .9) / 1.5) ** 4); S['grass'] = flora.tufts('grass', np.c_[x, d, z_at(T, x, d) - .015], (.10 + .11 * np.clip(c + .7, 0, 2)) * rg.uniform(.6, 1.6, len(x)) * low, 9, lean=(.16, -.05), seed=1, r=.0023, k=4)
    # 소나무: 왼쪽 앞 큰 나무의 가지 하나가 달을 스친다. 오른쪽 언덕과 먼 능선에도
    def put(o, px, d, s=1., r=0., dz=.12): x = gx(px, d); o.location = (x, d, float(z_at(T, x, d)[0]) - dz); o.scale = (s,) * 3; o.rotation_euler[2] = r; return o
    A = put(flora.pine('pineA', 4, 7.4, (-.5, -.1), .20, 11, .43, 1.75, 5, 62, 26, rad=.0020, aim=(2.6, .25), arms=[(.560, [(.7, .1, .16), (1.5, .05, .36), (2.35, -.05, .30), (3.15, -.10, .06), (3.75, -.05, -.10)]), (.40, [(-.5, .1, .1), (-1.2, .1, .2)])]), -46, 14.2); B = put(flora.pine('pineB', 9, 6.6, (-.7, .3), .17, 11, .44, 2.2, 5, 34, 18, rad=.0040), 1262, 46.)
    far = flora.pine('pineC', 21, 7.2, (.9, .2), .19, 10, .44, 2.3, 4, 26, 12, rad=.0075); put(far, 1335, 62., 1.05, 2.); more = [(B, 1330, 40, 1.1, 1.), (far, 1212, 74, .95, .5), (far, 1296, 84, 1.2, 4.), (far, 1120, 108, .85, 1.1), (far, 1178, 112, 1.1, 5.), (far, 1062, 122, .75, 3.3), (far, 604, 114, .72, .4), (far, 572, 122, .62, 2.2), (far, -60, 60, 1., 1.), (far, 88, 112, .9, 3.), (far, 26, 108, 1.1, .2), (far, 965, 128, .6, 2.)]
    S['pines'] = [A, B, far] + [put(flora.plant(r, f'p{i}', (0, 0, 0)), px, d, k, a) for i, (r, px, d, k, a) in enumerate(more)]
    # 진달래: 등불 둘레와 길가
    az = [flora.azalea(f'az{i}', i, .50 + .1 * i, .80 + .1 * i, 30, 170) for i in range(2)]; S['azalea'] = [put(az[0], 1052, 28.4, 1., .3, .03), put(az[1], 926, 27.6, .85, 1., .03)] + [put(flora.plant(az[i % 2], f'az_{i}', (0, 0, 0)), px, d, k, i * 1.3, .03) for i, (px, d, k) in enumerate([(1085, 29.8, 1.15), (1106, 27.6, .9), (890, 29.6, .8), (1138, 31.5, 1.2), (960, 33., 1.), (1172, 28.8, 1.), (560, 17.6, .55), (212, 17.4, .6), (640, 18.4, .6)])]
    # 늑대가 선 바위 능선
    rk = [(338, 18.45, 0, (1.75, .95, .62), .30, .10), (226, 18.75, 1, (1.05, .85, .55), .10, .5), (446, 18.35, 2, (.95, .75, .50), .08, -.4), (520, 18.0, 3, (.55, .45, .34), .02, 1.), (160, 18.3, 4, (.62, .5, .36), .06, 2.), (392, 17.35, 5, (.72, .42, .36), -.06, .3), (270, 17.5, 6, (.60, .40, .33), -.08, -.3)]; S['rocks'] = []
    for px, d, sd, h, up, r in rk: x = gx(px, d); o = flora.rock(f'rock{sd}', sd + 3, h, 190 if sd == 0 else 120); o.location = (x, d, float(z_at(T, x, d)[0]) + up - h[2]); o.rotation_euler[2] = r; S['rocks'].append(o)
    peb = [flora.rock(f'peb{i}', 40 + i, (1., .8, .55), 26, 9, 9.) for i in range(3)]; N = 420; u = rg.integers(0, 1500, N); x, d = w[u, 0] + rg.normal(0, .42, N), w[u, 1] + rg.normal(0, .42, N); z = z_at(T, x, d); k = .012 + .045 * rg.random(N) ** 3; S['pebbles'] = [q for i in range(3) for q in K.scatter(f'pb{i}_', peb[i], np.c_[x, d, z][i::3], k[i::3], np.c_[rg.normal(0, .3, (N, 2)), rg.uniform(0, 6, N)][i::3])]
    big = [(700, 19.6, .32), (612, 21., .22), (1238, 26.5, .55), (1196, 25.6, .28), (868, 25., .13), (1150, 36., .6), (930, 41., .5), (60, 16.4, .5), (120, 15.6, .26)]; S['stones'] = [K.scatter(f'st{i}_', flora.rock(f'stone{i}', 60 + i, (1., .75, .62), 60), [(gx(a, b), b, float(z_at(T, gx(a, b), b)[0]) + .06 * c)], c, [(0, 0, i * 1.7)])[0] for i, (a, b, c) in enumerate(big)]
    for o in peb + [bpy.data.objects[f'stone{i}'] for i in range(len(big))]: o.location = (0, -60, -40)
    # 늑대
    x, a = gx(WOLF[0], WOLF[1]), math.radians(WOLF[2]); P = np.array([x, WOLF[1], S['rocks'][0].location[2] + .62 - .012]); c, s_ = math.cos(a), math.sin(a); wolf.SLOPE, wolf.GROUND = GROUND; W = S['W'] = wolf.Wolf(wolf.still(), WOLF[3], eye=(-(c * P[0] + s_ * P[1]), -(-s_ * P[0] + c * P[1]), -P[2])); o = S['wolf'] = W.root; o.location = P; o.rotation_euler[2] = a; S['prints'] = prints(T, w)
    # 나
    # '나': 봄 점퍼. 쪼그려 앉아 늑대 쪽을 보며, 겁 많은 개를 부르듯 빈손을 낮게 내민다. 등은 땅에 내려놓았다
    walker(S)
    # 먼 산 세 겹
    S['ranges'] = [ranges(i, *q) for i, q in enumerate([(430., 606, 26, 5.), (900., 590, 34, 3.4), (2000., 583, 30, 2.6), (3500., 578, 16, 2.)])]
    # 빛: 달(뒤 왼쪽), 하늘의 약한 채움, 늑대 털끝을 살리는 뒷빛(늑대와 바위만 받는다)
    S['moonlight'] = K.light('SUN', (0, 0, 0), tuple(-MC + np.array([0, 0, -1.]) * DM * .10), e=10., col=(1., .955, .89), size=8., name='moonlight', cam=False); S['fill'] = K.light('AREA', (-18, 2, 16), (0, 20, -1), e=2300, col=(.50, .68, 1.), size=14, name='fill', cam=False)
    p = np.array(S['wolf'].location); S['rim'] = K.light('AREA', tuple(p + [-3.2, 5.2, 4.6]), tuple(p + [0, 0, 1.0]), e=10000, col=(1., .95, .87), size=2.6, name='rim', cam=False); S['wfill'] = K.light('AREA', tuple(p + [-5, -7, 2.5]), tuple(p + [0, 0, .8]), e=70, col=(.55, .72, 1.), size=3, name='wfill', cam=False); q = bpy.data.collections.new('rimmed'); [q.objects.link(o) for o in (W.skin, W.hair)]; S['rim'].light_linking.receiver_collection = q; S['wfill'].light_linking.receiver_collection = q
    K.SC().render.film_transparent = True; return S
def walker(S):
    """쪼그려 앉은 '나'와, 그 앞에 내려놓은 등. 빛이 얼굴과 내민 손에 닿는다"""
    T = S['T']; x, d, a, k = (ME['px'] - 640) / F * ME['d'], ME['d'], math.radians(ME['turn']), ME['k']; g = lambda x, y: float(z_at(T, x, y)[0]); me = S['me'] = people.me(page=5, power=ME['power'], scale=k); z = g(x, d) - .01; me.location = (x, d, z); me.rotation_euler[2] = a
    lx, ly = ME['lamp']; c, s = math.cos(a), math.sin(a); q = np.array([(c * lx + s * ly) / k, (-s * lx + c * ly) / k, (g(x + lx, d + ly) - .01 - z) / k])
    for o in list(me.children):
        n = o.name.split('.'); n = '.'.join(n[:2])
        if n in ('lantern.globe', 'lantern.stick'): h = q - np.array(people.POSE['m05']['ground'] + (0,)); o.location = np.array(o.location) + h; 'home' in o and o.__setitem__('home', tuple(float(v) for v in o.location))
    for o in me.children_recursive:                                                            # 등불빛 아래에서 살빛과 갈라지도록 점퍼는 올리브빛, 바지는 짙은 남빛으로
        dye = [.40, .62, .56, 1.] if o.name.startswith('me.coat') else [.32, .42, .60, 1.] if o.name.startswith('me.trousers') else None
        if dye and 'olive' not in o.active_material: mt = o.active_material; mt['olive'] = 1; c_ = next(n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node; [setattr(i, 'default_value', tuple(np.array(i.default_value) * dye)) for i in c_.inputs if i.type == 'RGBA' and not i.is_linked]
        if o.name.startswith('lantern.paper') and 'lit' not in o.active_material:              # 멀리서도 등불로 보이게 창호지를 더 밝힌다
            mt = o.active_material; mt['lit'] = 1; nt = mt.node_tree
            for i in [n.inputs['Strength'] for n in nt.nodes if n.type == 'EMISSION']:
                if i.is_linked: f = i.links[0].from_socket; h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; h.inputs[1].default_value = ME['glow']; nt.links.new(f, h.inputs[0]); nt.links.new(h.outputs[0], i)
                else: i.default_value *= ME['glow']
    me['spot'] = tuple(float(v) for v in q + [0, 0, .128]); me['lantern'] = tuple(float(v) for v in people.lantern_pos(me)); return me
def ranges(i, d, y, amp, f):
    """먼 산줄기: 화면 높이 y(px) 언저리에서 오르내린다"""
    px = np.linspace(-500, 1780, 900); q = np.c_[px / 1280 * f, 0 * px + i * 3.7, 0 * px]; n = people.noise(q, 1., (i, 1, 0)) + .5 * people.noise(q, 2.1, (1, i, 0)) + .25 * people.noise(q, 4.7, (2, 1, i)) + .10 * people.noise(q, 11., (2, 3, i)) + .05 * people.noise(q, 29., (0, 3, i)); py = y - amp * (n * .55 + .25); T = np.array([at(a, b, d) for a, b in zip(px, py)]); B = np.array([at(a, 760, d) for a in px]); k = np.arange(899); return K.mesh(f'range{i}', np.r_[T, B], np.stack([k, k + 1, k + 901, k + 900], 1), K.plain(f'range{i}', (.006, .007, .009), 1.), smooth=False)
def pose(S, t=0.): K.camera((0, 0, 0), tuple(_f), lens=LENS, clip=(.05, 9000))
def _fit():
    """화면에서 원이 CIRCLE 에 오도록 달의 자리와 크기를 맞춘다"""
    global MC, MR
    if getattr(_fit, 'ok', 0): return
    px, py, R = CIRCLE[0], CIRCLE[1], DM * math.sin(math.atan(CIRCLE[2] / F)); c = K.SC().camera; keep = (c.location.copy(), c.rotation_quaternion.copy(), c.data.lens); K.camera((0, 0, 0), tuple(_f), lens=LENS, clip=(.05, 9000))
    for _ in range(6): v = ray(px, py); MC = v / np.linalg.norm(v) * DM; MR = R; x, y, r, _e = K.circle_fit(K.px(_rim())[0]); px += CIRCLE[0] - x; py += CIRCLE[1] - y; R *= CIRCLE[2] / r
    c.location, c.rotation_quaternion, c.data.lens = keep; bpy.context.view_layer.update(); _fit.ok = 1
def _rim():
    o = np.array(K.SC().camera.matrix_world)[:3, 3]; v = MC - o; d = np.linalg.norm(v); v /= d; a = math.asin(MR / d); e = np.cross(v, [0, 0, 1.]); e /= np.linalg.norm(e); u = np.cross(e, v); t = np.linspace(0, 2 * np.pi, 72, endpoint=False); L = d * math.cos(a); return o + L * (math.cos(a) * v + math.sin(a) * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * u))
def rim(S): _fit(); return _rim()
def stars(n=2600, seed=2):
    g = np.random.default_rng(seed); px = g.uniform(-200, 1480, n); py = g.uniform(-200, 720, n); v = _f + np.outer((px - 640) / F, [1., 0, 0]) - np.outer((py - 360) / F, _u); m = g.pareto(1.5, n) * .010 + .006; k = g.uniform(3400, 11000, n); return v * 60000., np.minimum(m, .5), np.array([K.kelvin(x) for x in k])
def earth(w, h, sun, ss=6, pos=EARTH):
    """콩알만 한 지구: 달과 같은 해가 비춘다"""
    k = w / 1280; cx, cy, r = [q * k for q in pos]; R = r * 2.2; x0, x1, y0, y1 = int(cx - R), int(cx + R) + 1, int(cy - R), int(cy + R) + 1  # 화면 밖이면 부르는 쪽에서 자른다
    Y, X = np.mgrid[0:(y1 - y0) * ss, 0:(x1 - x0) * ss].astype('f4'); x = (x0 + (X + .5) / ss - cx) / r; y = -(y0 + (Y + .5) / ss - cy) / r; q = x * x + y * y; z = np.sqrt(np.maximum(1 - q, 0)); M = np.array(K.SC().camera.matrix_world)[:3, :3]; l = sun @ M; mu0 = x * l[0] + y * l[1] + z * l[2]; hit = q < 1
    a = math.radians(-23); u, v = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); lat = np.arcsin(np.clip(v, -1, 1)); lon = np.arctan2(u, z) + math.radians(128); im = _E.setdefault('i', cv2.imread(_H + '/earth.jpg').astype('f4') / 255); c = cv2.remap(im, ((lon + np.pi) / 2 / np.pi % 1 * 1024 - .5).astype('f4'), ((.5 - lat / np.pi) * 512 - .5).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)[..., ::-1] ** 2.2 * 1.5
    P = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), v], -1); n = people.noise(P + .35 * np.stack([people.noise(P, .8, (i, 1, 2)) for i in range(3)], -1), (.7, .7, 1.5), (2, 2, 2)) + .5 * people.noise(P, 1.9, (5, 1, 1)) + .25 * people.noise(P, 4., (1, 7, 3)); cl = np.clip((n - .10) / 1.1, 0, 1)[..., None] ** .8; c = c * (1 - cl) + cl * np.array([.86, .90, .95]); d = np.clip(mu0, 0, 1)[..., None]; D = c * d ** .85 + np.array([.05, .16, .42]) * (np.clip(mu0 + .12, 0, 1) * (1 - z) ** 2.0 * 2.6)[..., None]; D = np.where(hit[..., None], D, 0); rr = np.sqrt(q); halo = np.exp(-np.maximum(rr - 1, 0) / .09) * (rr >= 1) * np.clip(mu0 * .9 + .30, 0, 1); D = D + halo[..., None] * np.array([.05, .15, .42]) * .8
    sz = (x1 - x0, y1 - y0); return (y0, y1, x0, x1), cv2.resize(D.astype('f4'), sz, interpolation=cv2.INTER_AREA), cv2.resize(hit.astype('f4'), sz, interpolation=cv2.INTER_AREA)
_E = {}
def city(n=170, seed=9):
    """산 너머 도시의 불빛"""
    g = np.random.default_rng(seed); px = np.r_[g.normal(742, 52, n), g.uniform(610, 930, n // 2)]; py = 604 + np.abs(g.normal(0, 7., len(px))) + 2; d = 2600.; P = np.array([at(a, b, d) for a, b in zip(px, py)]); k = g.uniform(1900, 3600, len(px)); return P, np.array([K.kelvin(x) for x in k]) * np.exp(g.normal(-.6, .7, len(px)))[:, None]
def heaven(w, h, rot, c=CIRCLE, amt=1.):
    """별과 달무리와 지구가 있는 하늘 (h,w,3). 지금 카메라로 본다. rot = 달의 회전, c = 달의 화면 자리, amt = 별·지구의 밝기"""
    k = w / 1280; Y, X = np.mgrid[0:h, 0:w].astype('f4') / k; z = K.SC().camera.data.lens / LENS; sky = np.array([.0011, .0016, .0032], 'f4') * (1 + 1.4 * (Y / 720) ** 3)[..., None]
    P, s, col = stars(); q, _ = K.px(P); quiet = ((q[:, 0] > 765) & (q[:, 0] < 1255) & (q[:, 1] > 45) & (q[:, 1] < 485)); s = np.where(quiet, np.minimum(s, .02), s); K.sparks(sky, np.full((h, w), 1e6, 'f4'), P, 20., col * s[:, None] * 6. * amt); m = np.exp(-(np.hypot(X - c[0], Y - c[1]) / (430 * c[2] / CIRCLE[2])) ** 2)[..., None]; sky += m * np.array([.0060, .0068, .0082], 'f4')
    e = K.px((ray(EARTH[0], EARTH[1]) * 6e4)[None])[0][0]
    if amt > 0 and 40 < e[0] < 1240 and 40 < e[1] < 680:
        b, e, ea = earth(w, h, rot @ moon.SUN, pos=(e[0], e[1], EARTH[2] * z)); y0, y1, x0, x1 = b; ea = ea[..., None] * amt; sky[y0:y1, x0:x1] = sky[y0:y1, x0:x1] * (1 - ea) + e * 1.25 * amt
    return sky
def fore(S, L, t=0., fog=1.):
    """앞 그림(미리 곱한 빛)과 덮는 정도: 언덕, 늑대, 먼 산과 도시, 안개"""
    h, w = L['z'].shape; k = w / 1280; a = np.clip(L['a'], 0, 1); z = L['z'].astype('f4'); L = dict(L, z=np.where((z > 2e4) & (a > .02), cv2.erode(z, np.ones((5, 5), 'u1')), z))      # 털 사이로 먼 하늘의 깊이가 재어진 점은 둘레의 깊이로(까만 점이 되지 않게)
    Y, X = np.mgrid[0:h, 0:w].astype('f4') / k; q = K.px(MC[None])[0][0]; r = CIRCLE[2] * K.SC().camera.data.lens / LENS; m = np.exp(-(np.hypot(X - q[0], Y - q[1]) / (430 * r / CIRCLE[2])) ** 2)[..., None]; Z = np.where(a > .5, L['z'], 1e5).astype('f4')
    cp, cc = city(); lay = np.zeros((h, w, 3), 'f4'); K.sparks(lay, Z, cp, 1.2, cc * .8, soft=30.); out = L['rgb'] + lay + cv2.resize(K.blur(cv2.resize(lay, (w // 4, h // 4), interpolation=cv2.INTER_AREA), 5 * k), (w, h), interpolation=cv2.INTER_LINEAR) * .5
    air = np.array([.0040, .0056, .0092], 'f4') * (1 + 2.6 * m); f = np.where(a > .5, L['z'], 0.); f = np.where(f > 200, 1 - np.exp(-(f - 200) / 1500.), 0) * a; out = out * (1 - f[..., None]) + air * f[..., None]
    n = _mist(X, Y, t) * fog; lit = np.array([.011, .0145, .021], 'f4') * (1 + 7.5 * m); H = lambda L_, col: K.haze(L_, np.where(a > .5, L['z'], 900.), 21., col, height=1.25, base=-3.4, start=11., amount=n); thru = H(np.ones((h, w, 1), 'f4'), (0., 0., 0.))[..., 0]; return H(out, lit), 1 - (1 - a) * thru
def post(S, L, t=0.):
    _fit(); h, w = L['z'].shape; rot = moon.facing(MC, tilt=TILT); M, ma = moon.disc(w, h, MC, MR, rot, sun=moon.SUN, gain=1.22, ss=3 if w <= 1400 else 2); F_, a = fore(S, L, t); return F_ + (heaven(w, h, rot) * (1 - ma[..., None]) + M) * (1 - a)[..., None]
def _mist(X, Y, t=0.):
    q = np.stack([X / 640 + t * .01, Y / 640 * 3.4, 0 * X + .3], -1); n = people.noise(q, .9, (1, 2, 3)) + .5 * people.noise(q, 2.1, (3, 2, 1)) + .25 * people.noise(q, 4.6, (0, 4, 1)); return np.clip(.62 + .30 * n, .12, 1.)
TILT = -12.
if __name__ == '__main__': K.page(globals())
