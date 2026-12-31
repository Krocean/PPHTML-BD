"""13장 B 「첫 해」: 새해 첫 아침의 동해. 해 ㅇ, 수평선 ㅡ, 물에 비친 해 ㅇ = 응.
  python sea.py --out look.jpg --guide [--u 1.0]     u 0 = 해 뜨기 전 푸른 어둠, 1 = 완성된 '응'"""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', os.path.dirname(os.path.abspath(__file__))]
import k26 as K, people, sky13, numpy as np, bpy, cv2
CIRCLE = (640, 290, 86); MIRROR = (640, 520, 86); HORIZON = 404; FLAME = (444, 604); QUIET = [(60, 60, 500, 330), (780, 60, 1220, 330)]
LOOK = dict(ev=0., bloom=.10, vignette=.28, thresh=1.4); START = dict(world=(.02, .025, .05), bounces=4); PERIOD = 6.; U = 1.
LENS = 35.; F = LENS / 36 * 1280; EYE = 4.2; PITCH = math.atan((HORIZON - 360) / F)   # 수평선이 y=404: 카메라가 조금 위를 본다
CAM = dict(loc=(0., 0., EYE), look=(0., math.cos(PITCH), EYE + math.sin(PITCH)), lens=LENS)
def dirpx(x, y):
    """화면 px -> 카메라에서 나가는 방향 (n,3), 앞 = +y"""
    u = (np.asarray(x, float) - 640) / F; v = -(np.asarray(y, float) - 360) / F; c, s = math.cos(PITCH), math.sin(PITCH); d = np.stack([u, c - v * s, s + v * c], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)
def ground_px(x, y): d = dirpx(x, y); k = EYE / -d[..., 2]; return d[..., :2] * k[..., None]
# ---------------------------------------------------------------- 하늘
def sky_mat():
    """하늘 두 장을 u 로 섞고, 해 둘레의 빛무리를 더한다"""
    n = K.N('sky'); uv = n('TexCoord').outputs['UV']; T = []
    for k, im in zip(('dawn', 'day'), sky13.maps()): t = n('TexImage', [uv]); i = bpy.data.images.new(k, im.shape[1], im.shape[0], float_buffer=True, alpha=False); i.colorspace_settings.name = 'Non-Color'; q = np.ones((*im.shape[:2], 4), np.float32); q[..., :3] = im; i.pixels.foreach_set(q[::-1].ravel()); i.update(); t.image = i; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; T.append(t)
    u = n('Value'); u.label = 'u'; g = n('NewGeometry'); d = n('VectorMath', [g.outputs['Incoming']]); d.operation = 'NORMALIZE'; sd = n('CombineXYZ', [0., 1., 0.]); sd.label = 'sun'; dot = n('VectorMath', [d, sd]); dot.operation = 'DOT_PRODUCT'; px = n.math('MULTIPLY', n.math('ARCCOSINE', n.math('MINIMUM', n.math('ABSOLUTE', dot.outputs['Value']), 1.)), F)
    gl = n('Value'); gl.label = 'glow'; e = lambda r, c: n('Emission', Color=c, Strength=n.math('MULTIPLY', n.math('EXPONENT', n.math('DIVIDE', px, -r)), gl)); base = n('Emission', Color=n.mix(u, T[0].outputs[0], T[1].outputs[0]), Strength=1.); m = n.out(n('AddShader', [n('AddShader', [base, e(150., (.42, .088, .024))]), e(300., (.055, .014, .008))])); m.cycles.emission_sampling = 'NONE'; return m, dict(u=u, sun=sd, glow=gl)
def sun_mat():
    """안개를 지나온 붉은 해: 가장자리가 또렷하고 아래로 갈수록 붉다"""
    n = K.N('sun'); s = n('SeparateXYZ', [n('TexCoord').outputs['Object']]); k = n.map(s.outputs[2], -1., 1.); g = n('Value'); g.label = 'power'; return n.out(n('Emission', Color=n.ramp(k, (0., (1.5 / 2.2, .062 / 2.2, .006 / 2.2)), (.5, (1.85 / 2.2, .135 / 2.2, .014 / 2.2)), (1., (2.15 / 2.2, .235 / 2.2, .028 / 2.2))), Strength=n.math('MULTIPLY', g, 2.2))), g
# ---------------------------------------------------------------- 독도: 왼쪽 서도(뾰족하고 가파른 고깔), 오른쪽 동도(낮고 넓고 봉우리 둘), 사이에 촛대바위와 삼형제굴바위
DOK = 3200.                                                                  # 앞바다까지의 거리(m). 높이와 자리는 화면 px (1280 기준)
SEO = (936., .94, [(0, 0), (2, 5), (6, 10), (11, 16), (16, 25), (21, 33), (25, 43), (29, 50), (33, 59), (36, 65), (38.5, 67.5), (41, 65), (44, 58), (47, 51.5), (50.5, 45), (54, 39), (57, 33.5), (59.5, 29.2), (61, 28.6), (62.6, 31.5), (64.6, 36.), (65.8, 36.4), (67.4, 33), (69.5, 26.5), (72, 19.5), (76, 12.5), (80, 7), (82.5, 3.5), (84, 0)])      # 오른쪽(북쪽) 어깨에 탕건봉
DONG = (1035., .94, [(0, 0), (1.5, 9), (4, 19), (7, 28), (10, 33.5), (14, 37.8), (18, 39.6), (23, 39.4), (28, 37.0), (33, 33.8), (38, 32.4), (43, 33.6), (48, 36.8), (53, 37.2), (58, 34.6), (63, 30.0), (68, 23.5), (73, 17), (78, 11), (82, 5.5), (85, 0)])                  # 98.6m: 서도(168.5m)의 0.59
ROCKS = [(1018.6, 14.5, 1.75), (928.0, 3.0, 3.4), (1131.5, 2.2, 2.4)]                                     # 촛대바위(가늘고 곧게)와 물가의 작은 바위: 자리 x, 높이, 반너비
def crag(x0, sx, prof, seed, st=.70):
    """옆모습(px)에서 바위섬의 높이 그물을 세운다: 골이 진 비탈, 깎인 벼랑, 들쭉날쭉한 마루. -> 월드 점 (n,m,3)"""
    from scipy.interpolate import PchipInterpolator
    px, ph = np.array(prof, float).T; px = px * sx; a = np.arange(-3, px[-1] + 3, st); b = np.arange(-44, 44.1, 1.0); A_, B_ = np.meshgrid(a, b); N = people.noise; o = (seed, 2, 5); P3 = lambda f, g=1.: np.stack([A_ * f, B_ * f * g, 0 * A_], -1); warp = 1.5 * N(P3(.03), 1., o) + .6 * N(P3(.09), 1., o); q = PchipInterpolator(px, ph, extrapolate=False); H = np.nan_to_num(q(A_ + warp * np.clip(np.abs(B_) / 6, 0, 1)))
    wid = 6. + .50 * H; s = np.clip(np.abs(B_) / wid, 0, 1); body = (1 - s ** 1.5); gul = np.abs(N(np.stack([A_ * .034, B_ * .020, H * .006], -1), 1., (1, seed, 3))); gul2 = np.abs(N(np.stack([A_ * .085, B_ * .05, H * .02], -1), 1., (4, seed, 1))); h = H * body * (1 - .17 * np.clip(1 - gul * 2.2, 0, 1) * np.clip(s * 3 + .25, 0, 1)) - 1.7 * np.clip(1 - gul2 * 2., 0, 1) * np.clip(H / 14, 0, 1)
    h = h + np.clip(H / 9, 0, 1) * (.70 * N(P3(.12), 1., (2, 2, seed)) + 1.5 * (.55 - np.abs(N(P3(.075), 1., (5, 1, seed)))) + .95 * (.55 - np.abs(N(P3(.19), 1., (3, 6, seed))))) + .45 * np.sin(h * 1.15 + 1.6 * N(P3(.05), 1., o)) * np.clip(H / 12, 0, 1); h = np.where(H * body > .4, np.maximum(h, .3), -1.2); y = DOK + B_ * DOK / F * .9; return np.stack([(x0 + A_ - 640) / F * y, y, h * y / F], -1)
def dokdo(S):
    n = K.N('dokdo'); c = n.coord('Object'); g = n('NewGeometry'); t = n('TexNoise', Vector=n('Mapping', [c, None, None, (1., 1., .35)]), Scale=.045, Detail=8, Roughness=.68).outputs[0]; nm = n.bump(t, .9, 9.); d = n('VectorMath', [nm, tuple(np.array([-.80, .56, .20]) / np.linalg.norm([-.80, .56, .20]))]); d.operation = 'DOT_PRODUCT'; fc = n('LayerWeight', Blend=.5).outputs['Facing']; rim = n.math('MULTIPLY', n.math('POWER', n.map(d.outputs['Value'], .16, .90), 1.25), n.map(fc, .34, .86, .06, 1.)); v = n('Value'); v.label = 'sunrise'
    dr = v.outputs[0].driver_add('default_value').driver; w = dr.variables.new(); w.name = 'e'; w.targets[0].id_type = 'LIGHT'; w.targets[0].id = S['key'].data; w.targets[0].data_path = 'energy'; dr.expression = 'e * 0.38'                     # 아침 해(key)가 켜지는 만큼 해 쪽 모서리가 붉어진다
    lp = n.math('MULTIPLY', n('LightPath').outputs['Is Glossy Ray'], .52); m = n.out(n('MixShader', [lp, n('AddShader', [n('BsdfDiffuse', Color=n.mix(n.map(t, .35, .65), (.10, .095, .11), (.46, .42, .42)), Normal=nm), n('Emission', Color=n.mix(n.map(t, .3, .7), (.75, .085, .020), (1., .19, .045)), Strength=n.math('MULTIPLY', rim, v))]), n('BsdfTransparent')]))                    # 물에 비친 섬은 옅게(반쯤 비친다)
    m.cycles.emission_sampling = 'NONE'; O = []
    for i, q in enumerate((SEO, DONG)): P = crag(*q, i * 7 + 3); O.append(K.mesh(('seodo', 'dongdo')[i], P.reshape(-1, 3), grid_faces(*P.shape[:2]), m, smooth=False))
    for i, (x, h, r) in enumerate(ROCKS):                                                                  # 물 위로 솟은 바위: 울퉁불퉁한 기둥
        z = np.linspace(-.6, 1, 22); a = np.arange(28) / 28 * 2 * np.pi; Z, T = np.meshgrid(z, a, indexing='ij'); k = np.clip(1 - np.maximum(Z, 0) ** (4.5 if h > 8 else 1.5), 0, 1) ** .62 * (1 + (.16 if h > 8 else .30) * people.noise(np.stack([np.cos(T) * .3, np.sin(T) * .3, Z * h * .06], -1), 1., (i, 3, 1))) + .02; y = DOK + r * k * np.sin(T) * DOK / F - 12; X_ = x + r * k * np.cos(T) + .12 * r * people.noise(np.stack([Z * h * .05, 0 * Z, 0 * Z], -1), 1., (i, 1, 2)) * np.clip(Z * 2, 0, 1); O.append(K.mesh('rock', np.stack([(X_ - 640) / F * y, y, Z * h * y / F], -1).reshape(-1, 3), (lambda i_, j: np.stack([i_, j, j + 28, i_ + 28], 1))((np.arange(21)[:, None] * 28 + np.arange(28)).ravel(), (np.arange(21)[:, None] * 28 + (np.arange(28) + 1) % 28).ravel()), m))
    from shapely.geometry import Polygon; k = DOK / F; cave = lambda c, w, h: [(c - w, -1), (c - w, h * .55), (c - w * .45, h * .92), (c + w * .3, h), (c + w, h * .5), (c + w * .95, -1)]
    three = Polygon([(-6.6, -2), (-6.9, 2.3), (-5.9, 5.8), (-4.2, 8.6), (-2.6, 9.0), (-1.2, 7.7), (.4, 9.9), (1.9, 9.6), (3.2, 7.4), (4.6, 7.0), (5.9, 4.6), (6.7, 2.2), (6.5, -2)], [cave(-4.1, 1.05, 3.6), cave(-.1, 1.2, 4.6), cave(3.7, 1.0, 3.3)]); gate = Polygon([(-4.4, -2), (-4.6, 4.2), (-3.3, 6.9), (-.9, 7.7), (1.6, 7.1), (3.5, 5.2), (4.3, 2.4), (4.1, -2)], [cave(.1, 1.75, 4.5)])
    for name, p, x in (('three brothers', three, 1026.6), ('gate', gate, 1119.6)): o = K.shape(name, p, 7., .35, 2, m); o.scale = (k, k, k); o.location = ((x - 640) / F * (DOK - 30), DOK - 30, 0); O.append(o)       # 삼형제굴바위(작은 굴 셋), 독립문바위(동도 바깥 끝의 문)
    [setattr(o, 'visible_shadow', False) for o in O]; S['dokdo'] = O
# ---------------------------------------------------------------- 물
RG = np.random.default_rng(4); NW = 84; _k = np.exp(RG.uniform(math.log(.10), math.log(9.), NW)); _t = RG.normal(math.pi * .5, .75, NW); _p = RG.uniform(0, 6.283, NW)
KX, KY = _k * np.cos(_t), _k * np.sin(_t); OM = np.maximum(1, np.round(np.sqrt(9.81 * _k) * PERIOD / 2 / np.pi)) * 2 * np.pi / PERIOD   # 6초마다 되풀이
SL = .0052 * np.clip(_k / .5, .35, 1.) ** .25 * RG.uniform(.5, 1.4, NW) / math.sqrt(NW / 24.)                                   # 물결마다 기울기
def waves(x, y, t, cell):
    """물의 높이와 기울기. cell: 그 자리 그물 칸의 크기(그보다 잔 물결은 지운다)"""
    z = np.zeros_like(x); q = np.clip((y - 34.) / 80., 0, 1); calm = .30 + .70 * q * q * (3 - 2 * q)                 # 물에 비친 해의 아랫부분은 잔잔해서 동그라미가 깨지지 않는다
    for kx, ky, k, om, p, s in zip(KX, KY, _k, OM, _p, SL): z += s / k * np.exp(-(k * cell * .55) ** 2) * np.sin(kx * x + ky * y - om * t + p)
    return z * calm
def sea_grid(nu=560, nv=460):
    """화면에 맞춘 그물: 수평선까지 고르게"""
    v = np.r_[np.linspace(404.12, 412, 60), 412 + (740 - 412) * np.linspace(0, 1, nv - 60)[1:] ** 1.15]; u = np.linspace(-160, 1440, nu); X, V = np.meshgrid(u, v); g = ground_px(X, V); r = np.hypot(g[..., 0], g[..., 1]); k = np.minimum(1, 26000. / r)[..., None]; g = g * k; cell = np.maximum(np.abs(np.gradient(g[..., 1], axis=0)), np.abs(np.gradient(g[..., 0], axis=1)))
    return g[..., 0], g[..., 1], cell
def shore_y(x): return 19.2 + 1.5 * np.sin(x * .16 + .6) + .55 * np.sin(x * .43 + 2.) + .018 * x                             # 물가의 줄
def grid_faces(nv, nu): a = np.arange(nu - 1); b = np.arange(nv - 1)[:, None] * nu; f = np.stack([a + b, a + b + 1, a + b + 1 + nu, a + b + nu], -1).reshape(-1, 4); return f
def build():
    S = {}; m, S['sky'] = sky_mat(); w, h = 121, 47; az = np.radians(np.linspace(-75, 75, w)); el = np.radians(np.linspace(42, -4, h)); A, E = np.meshgrid(az, el); V = np.stack([np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), np.sin(E)], -1) * 30000.; uv = np.stack(np.meshgrid(np.linspace(0, 1, w), np.linspace(1, 0, h)), -1)
    o = K.mesh('sky', V.reshape(-1, 3), grid_faces(h, w), m, uv=uv.reshape(-1, 2)); o.visible_shadow = False; o.visible_diffuse = False; S['dome'] = o
    m, S['sunp'] = sun_mat(); t = np.linspace(0, 2 * np.pi, 257)[:-1]; o = K.mesh('sun', np.r_[[[0, 0, 0]], np.stack([np.cos(t), 0 * t, np.sin(t)], 1)], np.stack([0 * t, 1 + np.arange(256), 1 + (np.arange(256) + 1) % 256], 1).astype(int), m); o.visible_shadow = False; o.visible_diffuse = False; m.cycles.emission_sampling = 'NONE'; S['disc'] = o
    x, y, cell = sea_grid(); S['grid'] = (x, y, cell); n = K.N('water'); wa = n.bsdf(Base_Color=(.006, .012, .020), Roughness=.035, IOR=1.33, Specular_IOR_Level=.62); S['sea'] = K.mesh('sea', np.stack([x, y, 0 * x], -1).reshape(-1, 3), grid_faces(*x.shape)[:, ::-1], n.out(wa))
    # 모래밭: 젖은 자리는 거울 같고, 위로 갈수록 마른 모래에 눈
    gx, gy = np.meshgrid(np.linspace(-26, 26, 420), np.linspace(4, 24, 260)); d = shore_y(gx) - gy; z = np.where(d > 0, .035 * np.maximum(d, 0) ** 1.25, .06 * d) + .012 * people.noise(np.stack([gx, gy, 0 * gx], -1), (.5, .5, 1)) * np.clip(d / 2, 0, 1) + .01 * people.noise(np.stack([gx, gy, 0 * gx], -1), (2.4, 2.4, 1), (3, 1, 1)) * np.clip(d - 1.6, 0, 1)
    b = K.N('beach'); c = b.coord('Object'); dd = b('Attribute', attribute_name='wet'); q = b('TexNoise', Vector=c, Scale=1.1, Detail=8, Roughness=.62).outputs[0]; snow = b.map(b.math('ADD', b.math('MULTIPLY', dd.outputs['Fac'], .34), b.math('MULTIPLY', q, 1.5)), 1.35, 1.62); wet = b.map(b.math('ADD', dd.outputs['Fac'], b.math('MULTIPLY', q, 1.2)), .9, 2.4); f = b('TexNoise', Vector=c, Scale=60, Detail=3).outputs[0]
    col = b.mix(wet, (.020, .017, .018), (.085, .068, .055)); col = b.mix(snow, col, (.62, .66, .74)); ro = b.mix(snow, b.mix(wet, (.07,) * 3, (.75,) * 3), (.7,) * 3); S['beach'] = K.mesh('beach', np.stack([gx, gy, z], -1).reshape(-1, 3), grid_faces(*gx.shape), b.out(b.bsdf(Base_Color=col, Roughness=ro, Normal=b.bump(b.math('ADD', q, b.math('MULTIPLY', f, .25)), .35, .02))), attrs=dict(wet=d.ravel()))
    p = ground_px(MEPX[0], MEPX[1]); i = np.arange(14); q = np.concatenate([np.stack([i, i + 1, i + 16, i + 15], 1) + 30 * j for j in range(len(GULLS))]); S['gulls'] = K.mesh('gulls', gulls(0.), q, K.plain('gull', (.012, .008, .010), .9), smooth=False); S['gulls'].visible_shadow = False; S['me'] = people.me(page=13, power=.001); S['me'].location = (p[0], p[1], .035 * max(shore_y(p[0]) - p[1], 0) ** 1.25); S['me'].rotation_euler = (0, 0, -math.atan2(0 - p[0], 400.)); S['key'] = K.light('SUN', (0, 100, 8), (0, 0, 0), e=1., col=(1., .36, .13), size=2.2); S['key'].visible_glossy = False; S['fill'] = K.light('AREA', (0, -14, 16), (0, 14, 0), e=140, col=(.32, .42, .85), size=18); r = S['rim'] = K.light('SUN', (0, 100, 8), (0, 0, 0), e=0., col=(1., .40, .15), size=2.2, name='rim', cam=False); r.visible_glossy = False; g = bpy.data.collections.new('나만'); [g.objects.link(o) for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES') and not any(m and 'scarf' in m.name for m in o.data.materials)]; r.light_linking.receiver_collection = r.light_linking.blocker_collection = g; d = r.data.driver_add('energy').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'k'; v.targets[0].id_type = 'LIGHT'; v.targets[0].id = S['key'].data; v.targets[0].data_path = 'energy'; d.expression = 'k * %.4f' % (RIM / 2.6); dokdo(S); return S                       # rim: '나'의 가장자리에만 도는 해돋이 빛(붉은 양과 같은 빛). 세기는 늘 해(key)를 따른다
GULLS = np.array([[846, 236, 26, .0], [893, 262, 17, 2.1], [997, 331, 13, 4.0], [1043, 344, 10, 1.2], [1076, 338, 12, 3.0], [922, 352, 11, 5.2]])     # 화면 x, y, 날개폭(px), 때
def gull(sp, t, ph):
    """갈매기 한 마리: 날개 끝이 처진 얇은 M. (n,3) 옆 x, 위 z"""
    f = .5 + .5 * math.sin(2 * math.pi * t / PERIOD * 2 + ph); u = np.linspace(-1, 1, 15); a = np.abs(u); z = sp * .5 * (.62 * a * (1 - .95 * a) * (.65 + .75 * f) - .30 * a ** 2 * (1 - f)); c = sp * (.10 * (1 - a ** 1.6) + .012); return np.concatenate([np.stack([u * sp * .5, 0 * u, z + c * .5], 1), np.stack([u * sp * .5 * .985, 0 * u, z - c * .5 - sp * .012 * (a < .1)], 1)])
def gulls(t):
    V = []
    for x, y, w, ph in GULLS: D = 420. * 14 / w; c = np.array([0, 0, EYE]) + dirpx(x + 9 * math.sin(2 * math.pi * t / PERIOD + ph), y + 4 * math.cos(2 * math.pi * t / PERIOD + ph * 2)) * D; V.append(gull(w * D / F, t, ph) + c)
    return np.concatenate(V)
MEPX = (404, 668); RIM = 34.                                                 # RIM: '나'의 테두리 빛의 세기. 매끈한 옷은 털과 달리 바로 뒤의 해를 받지 못해, 해가 있는 오른쪽으로 조금 비켜 비춘다
def sun_at(u):
    """해의 가운데 화면 y: 수평선 아래에서 떠오른다"""
    return HORIZON + 96 + (CIRCLE[1] - HORIZON - 96) * (u * u * (3 - 2 * u))
def pose(S, t=0., u=None):
    u = U if u is None else u; K.camera(**CAM, clip=(.5, 60000)); y = sun_at(u); d = dirpx(640, y); R = 24000.; S['disc'].location = d * R + [0, 0, EYE]; S['disc'].scale = (R * CIRCLE[2] / F,) * 3; S['disc'].rotation_euler = (math.asin(d[2]), 0, 0); b = min(max((u - .25) / .75, 0), 1)
    S['sky']['u'].outputs[0].default_value = b ** 1.2; S['sky']['glow'].outputs[0].default_value = .05 + .95 * b; [setattr(S['sky']['sun'].inputs[i], 'default_value', float(d[i])) for i in range(3)]; S['sunp'].outputs[0].default_value = .5 + .5 * b; up = min(max((HORIZON + 86 - y) / 172., 0), 1); S['key'].data.energy = 2.6 * up; S['key'].location = d * 100; K.aim(S['key'], (0, 0, 0)); S['rim'].location = (d + [.62, 0, .34]) * 100; K.aim(S['rim'], (0, 0, 0)); S['fill'].data.energy = 60 + 60 * b
    x, yy, cell = S['grid']; K.move(S['sea'], np.stack([x, yy, waves(x, yy, t, cell)], -1).reshape(-1, 3)); K.move(S['gulls'], gulls(t)); S['u'] = u
def rim(S): t = np.linspace(0, 2 * np.pi, 60)[:-1]; d = np.array(S['disc'].location); M = np.array(S['disc'].matrix_world); return (np.c_[np.cos(t), 0 * t, np.sin(t), 0 * t + 1] @ M.T)[:, :3]
def post(S, L, t=0.):
    rgb, z = L['rgb'].copy(), L['z']; h, w = z.shape; k = w / 1280; y, x = np.mgrid[0:h, 0:w].astype(np.float32) / k; u = S['u']
    X = x - 640; N = people.noise; q = lambda f, o: N(np.stack([X[0] * f, 0 * X[0], 0 * X[0]], -1), 1., o); env = np.clip(1 - (np.abs(X[0]) / 292.) ** 2.3, 0, 1); top = env ** .8 * (3.0 + .55 * q(.006, (1, 2, 3)) + .28 * q(.03, (4, 1, 2)) + .16 * q(.12, (2, 2, 5))); bot = env ** .8 * 1.9; s = lambda v: np.clip(v * k + .5, 0, 1)                       # 먼 방파제와 낮은 섬: 가운데가 두껍고 양끝은 안개로 스민다
    land = s(top[None] - (HORIZON - y)) * s(bot[None] + (HORIZON - y)) * np.clip((1 - (np.abs(X) / 300.) ** 2) * 1.9, 0, 1); front = z < 60; far = (~front)[..., None]; b = min(max((u - .25) / .75, 0), 1)
    mist = np.exp(-(np.abs(y - HORIZON) / 11.) ** 1.6) * (.16 + .62 * np.clip((np.abs(X) - 150) / 330, 0, 1)) * (1 - .80 * s((X - 268) / 22.) * s((506 - X) / 22.)); hz = np.array([.40, .115, .070]) * b + np.array([.120, .022, .016]) * (1 - b); hz = hz * np.exp(-(X / 700.) ** 2)[..., None] + np.array([.012, .008, .016]) * (1 - np.exp(-(X / 700.) ** 2))[..., None]; m = mist[..., None] * far; rgb = rgb * (1 - m) + hz * m; air = (((z > 2600) & (z < 4300) & (y < HORIZON + 1.7)) * (.03 + .07 * np.exp(-np.maximum(HORIZON - y, 0) / 12.) + .46 * (1 - b)))[..., None]; rgb = rgb * (1 - air) + hz * (1 - (1 - b) * .72 * (1 - np.exp(-np.maximum(HORIZON - y, 0) / 20.)))[..., None] * air;                                    # 독도와 우리 사이의 바다 안개: 해 뜨기 전에는 짙어서 희미하다
    ld = (.955 * land)[..., None] * far; return rgb * (1 - ld) + np.array([.0100, .0032, .0062]) * ld
if __name__ == '__main__':
    a = sys.argv
    if '--u' in a: i = a.index('--u'); U = float(a[i + 1]); del a[i:i + 2]
    K.page(globals())
