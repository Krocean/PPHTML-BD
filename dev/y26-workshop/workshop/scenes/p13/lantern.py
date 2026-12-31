"""13장 「손에 든 작은 등」: 1장부터 우리가 서 있던 거대한 등은, 내 두 손에 들린 작은 한지 등이었다.
  python lantern.py --out look.jpg --guide [--lit 1|0]
  CAM = 쉬는 카메라(물체는 가운데에 두고 렌즈를 밀어(shift) 왼쪽에 앉힌다).  F = 불꽃의 화면 자리
  turn(S, a) 등을 a 라디안 돌린다(위에서 볼 때 시계 방향이 -).  burn(S, v) 불의 세기 0..1 (0 이면 심지의 재만)
  panels(a) -> (12,4,3) 칸의 네 귀퉁이 월드 좌표(왼위·오위·오아래·왼아래). a=0 일 때 0번이 정면, i번이 오른쪽으로 i번째.  30도 돌면 같은 그림이다"""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', os.path.dirname(os.path.abspath(__file__))]
import k26 as K, people, numpy as np, bpy, cv2
from people import noise, tube, join, Chain, union, bounds, surf, _n
CIRCLE = (392, 352, 186); QUIET = [(660, 70, 1250, 660)]
LOOK = dict(ev=.0, bloom=.14, vignette=.30, thresh=1.3); START = dict(world=(.0030, .0052, .0120), bounces=6); PERIOD = 2.2; lit = 1.
R, H, N = .16, .30, 12                                                          # 모서리까지의 반지름, 높이(m), 칸 수
AT = np.array([0., 0., 1.02]); LENS = 30.; TILT = 16.5                             # 등의 가운데, 렌즈, 내려보는 각
FPX = LENS / 36 * 1280; DIST = FPX * R / CIRCLE[2]; GROUND = -.17; BAR = H / 2 + .062; FL0, FL1 = -.070, -.026          # 땅, 자루의 높이, 불꽃의 밑과 끝
def _cam():
    a = math.radians(TILT); d = np.array([0, math.cos(a), -math.sin(a)]); return dict(loc=tuple(AT - d * DIST), look=tuple(AT), lens=LENS, shift=((640 - CIRCLE[0]) / 1280, (CIRCLE[1] - 360) / 1280), fstop=4.5, focus=DIST - R * .9)
CAM = _cam()
def camera_values(): return CAM
def edge(i, r=R): a = -np.pi / 2 - np.pi / N + 2 * np.pi * np.asarray(i) / N; return np.stack([r * np.cos(a), r * np.sin(a)], -1)      # i 번 모서리. 칸 i 는 모서리 i 와 i+1 사이, 0번이 -y(카메라)를 본다
def spin(t): return -2 * np.pi / N * (t / PERIOD)
def quads(n, m, wrap=True): a = np.arange(n if wrap else n - 1); b = (a + 1) % n; o = (np.arange(m - 1) * n)[:, None]; return np.stack([a + o, b + o, b + o + n, a + o + n], -1).reshape(-1, 4)
class Bag:
    """그물 조각을 한 물체로 모은다"""
    def __init__(s): s.V = []; s.F = []; s.n = 0
    def add(s, v, f): s.V.append(np.asarray(v, float)); s.F.append(np.asarray(f) + s.n); s.n += len(v)
    def bar(s, p, q, w, h, up=(0, 0, 1), bev=.18):
        """모서리가 닳은 각재: p -> q, 폭 w, 두께 h"""
        p, q = np.asarray(p, float), np.asarray(q, float); T = q - p; L = np.linalg.norm(T); T /= L; X = np.cross(T, up); X /= np.linalg.norm(X); Y = np.cross(X, T); b = min(w, h) * bev; o = [(w / 2 - b, h / 2), (w / 2, h / 2 - b), (w / 2, -h / 2 + b), (w / 2 - b, -h / 2), (-w / 2 + b, -h / 2), (-w / 2, -h / 2 + b), (-w / 2, h / 2 - b), (-w / 2 + b, h / 2)]
        st = [(0, .82), (b / L, 1), (1 - b / L, 1), (1, .82)]; V = [p + (q - p) * u + X * x * k + Y * y * k for u, k in st for x, y in o]; m = len(V); F = np.concatenate([quads(8, 4), [[(i + 1) % 8, i, m, m] for i in range(8)], [[24 + i, 24 + (i + 1) % 8, m + 1, m + 1] for i in range(8)]]); s.add(V + [p, q], F)
    def ring(s, prof):
        """열두 모 테: prof = [(반지름, z)] 를 모서리마다 이어 돌린다"""
        s.add(np.array([[*edge(i, r), z] for r, z in prof for i in range(N)]), quads(N, len(prof)))
    def out(s, name, mat, parent=None):
        F = np.concatenate(s.F); o = K.mesh(name, np.concatenate(s.V), [list(dict.fromkeys(map(int, q))) for q in F], mat, smooth=False); o.parent = parent; return o
# ---------------------------------------------------------------- 재질
def m_wood(name='wood13', dark=1.):
    n = K.N(name); c = n.coord('Object'); g = n('TexNoise', Vector=n('Mapping', [c, None, None, (90., 90., 7.)]), Scale=1., Detail=4, Roughness=.66).outputs[0]; w = n('TexNoise', Vector=c, Scale=26., Detail=1).outputs[0]; k = lambda *v: tuple(x * dark for x in v)
    return n.out(n.bsdf(Base_Color=n.ramp(g, (.30, k(.018, .0075, .0035)), (.52, k(.055, .022, .009)), (.72, k(.105, .046, .018))), Roughness=n.map(w, .3, .7, .22, .55), Coat_Weight=.35, Coat_Roughness=.2, Normal=n.bump(g, .22, .0012)))
def pane(W=996, Hh=3600):
    """칸 하나의 한지를 구워 둔다: 떠 있는 닥 섬유, 구름처럼 고르지 않은 두께, 테두리에 접어 붙인 두 겹. B 구름, G 높낮이, R 빛이 비치는 정도"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pane.png')
    if os.path.exists(f) and not os.environ.get('REPANE'): return f
    g = np.random.default_rng(3); C = np.zeros((Hh, W), np.float32); a = 1.; t = 0.
    for k in range(7): C += a * cv2.resize(g.random((11 * 2 ** k, 3 * 2 ** k + 1)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC); t += a; a *= .62
    C = (C / t - .5) / .105 * .17 + .5; F1 = np.zeros((Hh, W), np.uint8); mm = W / 83.
    for i in range(620):
        n = 26; L = g.uniform(14, 62) * mm; h = g.normal(np.pi / 2, .55) + np.cumsum(g.normal(0, .10, n)) + g.normal(0, .5) * np.linspace(0, 1, n); p = np.array([g.uniform(-40, W + 40), g.uniform(-100, Hh)]) + np.cumsum(np.stack([np.cos(h), np.sin(h)], 1) * L / n, 0); cv2.polylines(F1, [np.round(p * 16).astype(np.int32)], False, int(g.uniform(70, 255) ** 1.0), int(g.integers(1, 4)), cv2.LINE_AA, 4)
    F1 = cv2.GaussianBlur(F1.astype(np.float32) / 255, (0, 0), .9); v, u = np.mgrid[0:Hh, 0:W].astype(np.float32); u, v = (u + .5) / W, (v + .5) / Hh; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v) * 3.4) + .02 * C; lap = .66 + .34 * np.clip((e - .105) / .013, 0, 1); K_ = lap * (.82 + .23 * np.clip((C - .2) / .6, 0, 1) - .17 * F1); cv2.imwrite(f, (np.clip(np.stack([C, (C + .5 * F1) / 1.6, K_ / 1.05], -1), 0, 1) * 255 + .5).astype(np.uint8)); return f
def m_hanji():
    """칸의 한지: 안의 불빛이 비치는 무늬 없는 흰 종이 (결은 pane 에서 구운 그림 한 장)"""
    n = K.N('hanji13'); t = n('TexImage', [n('TexCoord').outputs['UV']]); t.image = bpy.data.images.load(pane()); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'EXTEND'; c = n('SeparateColor', [t.outputs[0]]).outputs
    nm = n.bump(c[1], .25, .0013); T = n('BsdfTranslucent', Color=n.mix(n.math('MULTIPLY', c[0], 1.05), (0, 0, 0), (.98, .92, .80))); D = n('BsdfDiffuse', Color=n.mix(n.map(c[2], .3, .7), (.54, .48, .39), (.66, .60, .49)), Normal=nm); return n.out(n('MixShader', [.58, D, T]))
def m_knit(name, col, sw=.0056, sh=.0046):
    """대바늘로 뜬 겉뜨기: 꼭짓점의 펼친 자리 'knit'(가로, 세로 m) 위에 V 자 코가 줄지어 있다"""
    n = K.N(name); a = n('Attribute'); a.attribute_name = 'knit'; s = n('SeparateXYZ', [a.outputs['Vector']]); x = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', s.outputs[0], sw)), .5)); y = n.math('ADD', n.math('DIVIDE', s.outputs[1], sh), n.math('MULTIPLY', x, 1.7)); r = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', y), .5)); q = n.math('SUBTRACT', 1., n.math('MULTIPLY', n.math('ABSOLUTE', n.math('SUBTRACT', x, .25)), 3.7)); h = n.math('MULTIPLY', n.math('POWER', n.math('MAXIMUM', q, .001), .5), n.math('POWER', n.math('MAXIMUM', n.math('SUBTRACT', 1., n.math('MULTIPLY', r, 1.9)), .001), .55))
    c = n.coord('Object'); fz = n('TexNoise', Vector=c, Scale=900., Detail=3).outputs[0]; big = n('TexNoise', Vector=c, Scale=38., Detail=4).outputs[0]; base = n.mix(n.map(h, .15, .95), tuple(v * .30 for v in col), n.mix(big, tuple(v * .8 for v in col), tuple(v * 1.25 for v in col)))
    return n.out(n.bsdf(Base_Color=base, Roughness=.95, Specular_IOR_Level=.1, Sheen_Weight=.5, Sheen_Roughness=.5, Sheen_Tint=tuple(min(1, v * 2.4 + .1) for v in col), Normal=n.bump(fz, .5, .0012, n.bump(h, 1., .0034))))
def m_flame():
    """촛불: 얇은 빛의 껍질. 밑동은 푸르고, 심지 둘레는 어둡고, 위로 갈수록 희고 노랗다"""
    n = K.N('flame'); z = n('SeparateXYZ', [n.coord('Object')]).outputs[2]; u = n.map(z, 0., 1.); f = n('LayerWeight', Blend=.5).outputs['Facing']; core = n.math('SUBTRACT', 1., f); col = n.ramp(u, (0., (.02, .06, .34)), (.10, (.05, .08, .30)), (.20, (.95, .30, .045)), (.42, (1., .62, .20)), (.75, (1., .66, .24)), (1., (1., .38, .06))); g = n('Value'); g.label = 'k'
    s = n.math('MULTIPLY', n.math('MULTIPLY', n.math('POWER', core, 1.5), n.ramp(u, (0., .10), (.12, .10), (.34, .85), (.6, 1.), (1., .5)).outputs[0]), g); m = n.out(n('AddShader', [n('BsdfTransparent'), n('Emission', Color=col, Strength=s)])); m.cycles.emission_sampling = 'NONE'; return m, g
# ---------------------------------------------------------------- 등
MAIN = ((3.2, .35), (12.6, .55), (24.6, .55), (36.4, .5)); THIN = (4.1, 4.8, 5.5, 11., 11.7, 13.5, 14.2, 23., 23.7, 25.5, 26.2, 34.6)      # 1장 거대한 벽의 띠살 (높이 38 m 에서의 자리)
def lamp(S, parent):
    """한 칸(30도)만 짓고 열둘로 놓는다: 칸마다 결까지 똑같아서 30도 돌면 정말로 같은 그림이다"""
    B = Bag(); hp = H / 2; w = .0092; zz = lambda v: -hp + H * v / 38.; p = edge(0); B.bar([*p, -hp], [*p, hp], w, w, up=(*(p / R), 0))
    for z, h, r in ((-hp + .003, .019, .0055), (hp - .003, .017, .0055)): pr = [(R + r, z - h / 2), (R + r + .0012, z - h / 2 + .002), (R + r + .0012, z + h / 2 - .002), (R + r, z + h / 2), (R - r - .003, z + h / 2), (R - r - .003, z - h / 2), (R + r, z - h / 2)]; B.add(np.array([[*edge(i, a), b] for a, b in pr for i in (0, 1)]), quads(2, len(pr), False))
    a, b = edge(0, R * .990), edge(1, R * .990); nr = (a + b) / np.linalg.norm(a + b)
    for k in range(1, 12): q = a + (b - a) * k / 12; v = .0019 if k % 4 == 0 else .00095; B.bar([*q, -hp + .006], [*q, hp - .006], v, .0052 if k % 4 == 0 else .0036, up=(*nr, 0))
    for z, v in [(z, .0024) for z, _ in MAIN] + [(z, .0009) for z in THIN]: B.bar([*a, zz(z)], [*b, zz(z)], .0050 if v > .002 else .0034, v, up=(0, 0, 1))
    c = edge(0, R * .985); d = c / np.linalg.norm(c); [B.bar([*(d * .010), z], [*c, z], .0030, .0052) for z in (hp - .003, -hp + .003)]
    g, r = 13, 40; a, b = edge(0, R * .988), edge(1, R * .988); u, v = np.meshgrid(np.linspace(0, 1, g), np.linspace(0, 1, r)); sag = .0007 * np.sin(u * 3 * np.pi) ** 2 * np.sin(v * 3 * np.pi) ** 2; q = a[None, None] + (b - a)[None, None] * u[..., None] - nr * sag[..., None]
    wd = B.out('wood', m_wood(), parent); pp = K.mesh('paper', np.concatenate([q, ((v - .5) * H)[..., None]], -1).reshape(-1, 3), quads(g, r, False), m_hanji(), uv=np.stack([u, v], -1).reshape(-1, 2)); pp.parent = parent; S['wood'], S['paper'] = [wd], [pp]
    for i in range(1, N):
        for k, o in (('wood', wd), ('paper', pp)): x = bpy.data.objects.new(f'{k}{i}', o.data); K.link(x); x.parent = parent; x.rotation_euler = (0, 0, 2 * np.pi * i / N); S[k].append(x)
def lathe(name, prof, mat, nu=48, parent=None):
    t = np.linspace(0, 2 * np.pi, nu, endpoint=False); r, z = np.array(prof, float).T; V = np.stack([r[:, None] * np.cos(t), r[:, None] * np.sin(t), np.repeat(z[:, None], nu, 1)], -1); o = K.mesh(name, V.reshape(-1, 3), quads(nu, len(r)), mat); o.parent = parent; return o
def candle(S, e):
    """돌지 않는 것: 밀랍초, 심지, 불꽃"""
    hp = H / 2; n = K.N('wax'); c = n.coord('Object'); q = n('TexNoise', Vector=c, Scale=120., Detail=4).outputs[0]; z = n('SeparateXYZ', [c]).outputs[2]; gl = n('Value'); gl.label = 'glow'; k = n.map(z, FL0 - .058, FL0 - .006); rnd = n.math('SUBTRACT', 1., n('LayerWeight', Blend=.5).outputs['Facing']); nx = n('SeparateXYZ', [n('NewGeometry').outputs['Normal']]).outputs[0]; sh = n.map(nx, -.30, .80); sh = n.math('MULTIPLY', n.math('MULTIPLY', sh, sh), n.math('SUBTRACT', 3., n.math('MULTIPLY', sh, 2.))); side = n.math('MULTIPLY', n.map(rnd, .0, .55, .22, 1.), n.math('ADD', n.math('SUBTRACT', 1., n.math('MULTIPLY', sh, .93)), n.map(nx, .88, 1., 0., .16))); gleam = n.math('EXPONENT', n.math('MULTIPLY', n.math('POWER', n.math('DIVIDE', n.math('ADD', nx, .46), .17), 2.), -1.))      # rnd: 가운데 1, 옆 가장자리 0. 등 안은 사방이 밝아 그냥 두면 납작한 띠로 보인다: 왼쪽 앞에 세로 윤, 오른쪽으로 돌아갈수록 그늘, 맨 끝에 되비친 빛을 준다
    wax = n.out(n.bsdf(Base_Color=n.mix(side, (.050, .014, .003), (.80, .54, .25)), Roughness=.46, Specular_IOR_Level=n.map(side, 0., 1., .02, .40), Emission_Color=n.mix(k, (1., .17, .022), (1., .50, .14)), Emission_Strength=n.math('MULTIPLY', n.math('ADD', n.math('MULTIPLY', n.math('POWER', k, 2.8), n.math('POWER', side, 1.5)), n.math('MULTIPLY', gleam, n.map(k, 0., 1., .10, .55))), n.math('MULTIPLY', gl, 1.45)), Normal=n.bump(q, .25, .001)))
    m, rows = 96, 46; t = np.linspace(0, 2 * np.pi, m, endpoint=False); top = FL0 - .007; body = np.linspace(-hp + .013, top - .0040, rows); pr = [(.0165, -hp + .008), (.0165, -hp + .012)] + [(.0118 - .0003 * i / rows, v) for i, v in enumerate(body)] + [(.0118, top - .0016), (.0112, top + .0004), (.0100, top - .0006), (.0084, top - .0026), (.0040, top - .0036), (.0002, top - .0038)]; V = []
    for r, z_ in pr:                                                       # 흘러내리다 굳은 촛농 세 줄기와, 한쪽이 조금 낮은 테두리
        u = (top - z_) / (top + hp); dr = sum(h * np.exp(-((np.angle(np.exp(1j * (t - a0 - .10 * math.sin(26 * u + a0)))) / w_) ** 2)) * np.clip((L_ - u) / .05, 0, 1) * (.72 + .55 * math.exp(-((u - L_ + .05) / .035) ** 2)) for a0, w_, L_, h in ((-1.95, .17, .30, .0019), (-.72, .13, .17, .0016), (2.4, .20, .38, .0021))) if .0110 < r < .0130 else 0 * t
        R_ = r * (1 + .012 * np.sin(3 * t + 9 * z_ / H)) + dr; V.append(np.stack([R_ * np.cos(t), R_ * np.sin(t), z_ + (.0013 * np.sin(2 * t + 1) + .0010 * np.sin(t + 2.) if z_ > top - .003 and r > .009 else 0 * t)], -1))
    S['wax'] = K.mesh('wax', np.concatenate(V), quads(m, len(pr)), wax); S['wax'].parent = e; S['waxglow'] = gl
    lathe('dish', [(.0002, -hp + .010), (.030, -hp + .010), (.034, -hp + .014), (.035, -hp + .014), (.031, -hp + .007), (.0002, -hp + .007)], K.plain('brass', (.36, .19, .06), .34, 1.), 64, e)
    w = np.linspace(0, 1, 12); v, f = tube(np.stack([.0016 * np.sin(w * 2.2), 0 * w, top - .003 + .0135 * w], 1), np.interp(w, [0, .8, 1], [.0009, .0010, .0005]), 10); n = K.N('wick'); z = n('SeparateXYZ', [n.coord('Object')]).outputs[2]; em = n('Value'); em.label = 'ember'; S['wick'] = K.mesh('wick', v, f, n.out(n.bsdf(Base_Color=(.006, .005, .005), Roughness=.9, Emission_Color=(1., .10, .012), Emission_Strength=n.math('MULTIPLY', n.map(z, top + .006, top + .0105), em)))); S['wick'].parent = e; S['ember'] = em
    u = np.linspace(0, 1, 44); r = .150 * np.sin(np.pi * np.clip(u, 0, 1) ** .62) ** .82 * (1 - .30 * u) + .0004; m, k = m_flame(); S['flame'] = lathe('flame', np.stack([r, u], 1), m, 64, e); S['flame'].location = (.0012, 0, FL0); S['flamek'] = k; o = S['flame']; o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
    S['light'] = K.light('POINT', AT + [0, 0, (FL0 + FL1) / 2], e=6.5, col=K.kelvin(2650), size=.009, cam=False); S['coal'] = K.light('POINT', AT + [0, 0, FL0 + .004], e=.002, col=(1., .11, .015), size=.002, cam=False)
def rope(p, q, r, turns, k=3, m=160):
    """세 가닥으로 꼰 삼끈"""
    p, q = np.asarray(p, float), np.asarray(q, float); T = _n(q - p); X = _n(np.cross(T, [.3, 1, .2])); Y = np.cross(T, X); u = np.linspace(0, 1, m); out = []
    for j in range(k): a = 2 * np.pi * (turns * u + j / k); out.append(tube(p + (q - p) * u[:, None] + r * .56 * (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y), r * .58, 8))
    return out
def hang(S):
    """자루와 삼끈: 끈은 자루를 세 바퀴 감고 내려와 등의 가운데 살을 문다"""
    b = BAR; wd = m_wood('handle13', 1.35); x = np.linspace(-.158, .158, 60); g = np.random.default_rng(2); r = .0108 + .0007 * np.sin(x * 40) + .0004 * np.sin(x * 97 + 1); r[[0, -1]] = .0068; r[[1, -2]] = .0098; v, f = tube(np.stack([x, .0010 * np.sin(x * 15), b + .0012 * np.sin(x * 11 + 1)], 1), r, 20); v = np.r_[v, [[x[0] - .0012, 0, b], [x[-1] + .0012, 0, b]]]; c = len(v) - 2; f = np.concatenate([f, [[(i + 1) % 20, i, c, c] for i in range(20)], [[(59 * 20) + i, 59 * 20 + (i + 1) % 20, c + 1, c + 1] for i in range(20)]]); S['bar'] = K.mesh('handle', v + AT, [list(dict.fromkeys(map(int, q))) for q in f], wd)
    it = rope([0, 0, H / 2 - .001], [0, 0, b - .010], .0034, 6.5); a = np.linspace(0, 2 * np.pi * 3.4, 220); rr = .0108 + .0030
    for j in range(3): h = a * 3.1 + j * 2.094; it.append(tube(np.stack([-.0085 + .0062 * a / (2 * np.pi) + .0016 * np.cos(h), (rr + .0016 * np.sin(h)) * np.cos(a - 1.57), b + (rr + .0016 * np.sin(h)) * np.sin(a - 1.57)], 1), .0018, 7))
    e = np.linspace(0, 1, 30); it.append(tube(np.stack([.013 + .010 * e, -.012 - .006 * np.sin(e * 2.4), b - .004 - .030 * e ** 1.3], 1), np.interp(e, [0, .9, 1], [.0026, .0024, .0014]), 8)); v, f, _ = join(it); n = K.N('hemp'); c = n.coord('Object'); q = n('TexNoise', Vector=c, Scale=520., Detail=4).outputs[0]; S['cord'] = K.mesh('cord', v + AT, f, n.out(n.bsdf(Base_Color=n.mix(q, (.20, .125, .060), (.52, .37, .20)), Roughness=.9, Normal=n.bump(q, .6, .0012))))
    k = 420; u = g.uniform(0, 1, k); p = np.stack([g.normal(0, .0026, k), g.normal(0, .0026, k), H / 2 + (b - .008 - H / 2) * u], 1); i = np.arange(k) % 5 == 0; p[i] = np.stack([.023 + g.normal(0, .0015, i.sum()), np.full(i.sum(), -.0175), b - .033 + g.normal(0, .001, i.sum())], 1); d = g.normal(0, 1, (k, 3)); d[i] = d[i] * .35 + [.2, 0, -1.]; d /= np.linalg.norm(d, axis=1)[:, None]; L = np.where(i, g.uniform(.006, .014, k), g.uniform(.002, .007, k)); t = np.linspace(0, 1, 5)[None, :, None]; W = p[:, None] + d[:, None] * t * L[:, None, None] + g.normal(0, .3, (k, 1, 3)) * L[:, None, None] * t ** 2; K.tubes('cord fuzz', W + AT, np.full(k, .00016), K.plain('hemp fibre', (.45, .32, .17), .9))
    v, f = tube(np.stack([[0, 0, H / 2 - .010], [0, 0, H / 2 - .009], [0, 0, H / 2 + .004], [0, 0, H / 2 + .005]]), [.006, .0115, .0115, .006], 24); S['hub'] = K.mesh('hub', v, f, wd); S['hub'].parent = S['still']      # 끈을 문 가운데 못은 돌지 않는다(되풀이의 이음매에서 결이 튀지 않게)
# ---------------------------------------------------------------- 두 손
YB = .42; HD = _n([.34, .93, .10]); UP = .140; TIP = (0., 15., .012)                                   # 몸에서 자루까지, 손목에서 손으로 가는 방향(팔꿈치를 옆으로 들어 소매가 등에 닿지 않는다), 사람을 올려 세운 높이: 어깨에서 비스듬히 내려온 소매가 화면에 들어와 '안고 있는 사람'으로 읽힌다. TIP: 한쪽 손만 자루를 조금 더 감아쥐고(도) 바깥을 잡는다(m) - 두 손이 똑같으면 처마 장식처럼 보인다
def grip(v, side, zb):
    """사람 자리의 점들을 한쪽 손만 자루 둘레로 TIP 만큼 돌리고 바깥으로 민다. zb: 자루의 높이"""
    if side < 0: return v
    a = math.radians(TIP[1]); c, s = math.cos(a), math.sin(a); v = np.array(v, float); y, z = v[..., 1] - YB, v[..., 2] - zb; v[..., 1], v[..., 2] = YB + y * c - z * s, zb + y * s + z * c; v[..., 0] += TIP[2]; return v
def fist(side, off):
    """벙어리장갑을 낀 손이 자루를 위에서 감아쥔다: 네 손가락은 한 덩이로 감기고 엄지는 자루 위에서 가운데를 가리킨다. side -1 왼손. off: 사람 자리 -> 월드. (점, 면, 펼친 자리)"""
    g = np.array([-.096, YB, 0.]); d = HD; ax = np.array([1., 0, 0]); W = g - d * .078; n = _n(np.cross(ax, d)); pd = _n(np.cross(n, ax)); C = .0250; at_ = lambda t, x=0., r=C: g + ax * x + r * (math.cos(t) * n + math.sin(t) * pd)
    body = Chain([(*(W - d * .030), .035, .030), (*(W + d * .010), .037, .029), (*(W * .45 + g * .55 - pd * .010 + n * .013), .0425, .0245), (*at_(.05), .0430, .0170), (*at_(.80), .0425, .0152), (*at_(1.55, .001), .0415, .0146), (*at_(2.30, .002), .0395, .0140), (*at_(2.95, .003), .0350, .0132), (*at_(3.45, .004), .0270, .0120)], ax, 22)
    thumb = Chain([(*(g + ax * .020 - pd * .026 + n * .010), .0185, .0180), (*(g + ax * .050 - pd * .008 + n * .0250), .0172, .0168), (*(g + ax * .0660 + pd * .004 + n * .0320), .0160, .0156), (*(g + ax * .0740 + pd * .007 + n * .0340), .0142, .0140)], pd, 10); q = [(body, .012), (thumb, .006)]
    lo, hi = bounds([c for c, _ in q], -.028); v, f = surf(union(q), lo, hi, .0026, 2, .015); p = v - g; x = p @ ax; y = p @ pd; z = p @ n; e = np.stack([y, z], 1); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-6)[:, None]
    lump = .0016 * noise(v, (34., 34., 34.), (1, 2, 3)) + .0011 * np.sin((x + .004) * 2 * np.pi / .0215) * np.clip((y + .004) / .02, 0, 1) * np.clip(1 - np.abs(x) / .045, 0, 1); v = v + (e[:, :1] * pd + e[:, 1:] * n) * lump[:, None]      # 속에 든 손가락이 은근히 비친다
    th = np.arctan2(y, z); r0 = .037; back = (y < 0) & (z > -.004); t = np.where(back, y, np.where(th < -2.2, th + 2 * np.pi, th) * r0); k = np.stack([x + 1., t + 1., 0 * x], 1); s = np.array([-side, 1., 1.]); v = v * s; f = f[:, ::-1] if side > 0 else f; v = grip(v, side, 0.); return v @ np.diag([-1., -1., 1.]) + off, f, k
def _mittens():
    """두 손의 겉면은 계산이 오래 걸려 한 번 만들어 둔다"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mitten.npz'); key = np.r_[HD, YB, AT, BAR, TIP, 3.]
    if not (os.path.exists(f) and np.load(f)['key'].shape == key.shape and np.allclose(np.load(f)['key'], key)): a, b = [fist(s, np.array([0., YB, AT[2] + BAR])) for s in (-1, 1)]; np.savez_compressed(f, key=key, **{f'{n}{i}': np.asarray(x, np.int32 if n == 'f' else np.float32) for i, q in enumerate((a, b)) for n, x in zip('vfk', q)})
    z = np.load(f); return [(z[f'v{i}'], z[f'f{i}'], z[f'k{i}']) for i in (0, 1)]
def hands(S):
    off = np.array([0., YB, AT[2] + BAR]); m = m_knit('mitten', (.66, .61, .51), .0062, .0050); fb = people.m_fiber('mitten.fiber', (.78, .74, .66)); S['hands'] = []
    for s, (v, f, k) in zip((-1, 1), _mittens()): S['hands'].append(K.mesh('mitten', v, f, m, attrs=dict(knit=k))); people._fuzz(None, v, f, fb, 6500, .0055, .00010, 7 + s)
def scarf(S):
    """목도리를 뜨개로 갈아입히고, 앞섶으로 늘어뜨린 두 자락과 술을 단다"""
    o = next(c for c in S['me'].children_recursive if c.name.startswith('me.scarf')); m = m_knit('scarf.knit', (.115, .0090, .0085), .0105, .0082); v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); c = np.array([0., .03, 1.470]); p = v - c; rho = np.hypot(p[:, 0], p[:, 1]); k = np.stack([np.arctan2(p[:, 2], rho - .105) * .044 + 1., np.arctan2(p[:, 1], p[:, 0]) * .118 + 2., 0 * rho], 1); a = o.data.attributes.new('knit', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', k.astype('f4').ravel()); o.data.materials.clear(); o.data.materials.append(m)
    S['tails'] = []; g = np.random.default_rng(6); fb = people.m_fiber('scarf.fiber', (.34, .032, .024)); nu, nv = 40, 90
    for x0, tilt, L, z0, y0 in ((-.050, -.030, .150, 1.462, .170),):                       # 한 자락만 짧게: 등불에서 떨어져 목 밑에 매듭져 있다
        t = np.linspace(0, 1, nv)[:, None]; u = np.linspace(-1, 1, nu)[None]; wd = .046 * (1 + .10 * np.sin(t * 7 + x0 * 90)) * (.72 + .28 * np.clip(t * 4, 0, 1)); X = x0 + tilt * t + u * wd; fold = .0065 * np.sin(u * 4.4 + 1.3 * np.sin(t * 4 + x0 * 50)) + .004 * np.sin(t * 13 + u * 2); Yy = y0 + .020 * np.sin(t * 2.6) - .034 * t ** 1.4 + fold; Z = z0 - L * t + .004 * np.sin(u * 3 + t * 5); F_ = np.stack([X, Yy + .0085, Z], -1).reshape(-1, 3); B_ = np.stack([X, Yy - .0085, Z], -1).reshape(-1, 3); n = nu * nv; q = quads(nu, nv, False); e = [[i, i + 1, n + i + 1, n + i] for i in range(nu - 1)] + [[n - nu + i + 1, n - nu + i, 2 * n - nu + i, 2 * n - nu + i + 1] for i in range(nu - 1)] + [[i * nu, (i + 1) * nu, n + (i + 1) * nu, n + i * nu][::-1] for i in range(nv - 1)] + [[i * nu + nu - 1, (i + 1) * nu + nu - 1, n + (i + 1) * nu + nu - 1, n + i * nu + nu - 1] for i in range(nv - 1)]
        kn = np.stack([np.broadcast_to(u * .046 + 1, X.shape), np.broadcast_to(L * t + 1, X.shape), 0 * X], -1).reshape(-1, 3); w = K.mesh('scarf tail', np.r_[F_, B_], np.r_[q, q[:, ::-1] + n, e], m, attrs=dict(knit=np.r_[kn, kn])); w.parent = S['me']; S['tails'].append(w)
        N_ = 13 * 12; b = np.repeat(np.linspace(-.94, .94, 13), 12); r = np.linspace(0, 1, 7); P0 = np.stack([x0 + tilt + b * wd[-1, 0], np.full(N_, Yy[-1].mean()), np.full(N_, z0 - L)], 1) + g.normal(0, .0016, (N_, 3)); P = P0[:, None] + np.stack([.006 * r, .004 * r, -(.050 + 0 * r) * r], 1)[None] * g.uniform(.85, 1.1, N_)[:, None, None] + g.normal(0, .0035, (N_, 1, 3)) * (r ** 2)[None, :, None]; people.strands('scarf fringe', P, .0011, .0007, fb, S['me'])
def person(S):
    zb = AT[2] + BAR - GROUND - UP; g = np.array([-.096, YB, zb]); d = HD; W = g - d * .078
    people.POSE['lamp'] = dict(pel=(-.010, .004, .945), che=(-.006, -.020, 1.245), nek=(.0, .024, 1.450), roll=1.5, sr=-.6, yaw=0., head=(24, 2, 3), fl=(-.092, -.01, 0, 8), fr=(.112, .045, 0, 16), hl=tuple(W), pl=(-.7, -.7, -.22), hr=tuple(grip(np.array([-W[0], W[1], W[2]]), 1, zb)), pr=(.7, -.7, -.22), fit=.88, hem=(.0, .004), sh=.012, up=0.)
    o = S['me'] = people.me('lamp', lantern=False); o.location = (0, YB, GROUND + UP); o.rotation_euler = (0, 0, math.pi)
    scarf(S)
    for c in o.children_recursive:
        if c.name.startswith('me.coat'):
            c.data.materials.clear(); c.data.materials.append(people.m_coat((.056, .062, .082))); v = np.empty(len(c.data.vertices) * 3, 'f4'); c.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); x, y, z = -v[:, 0], YB - v[:, 1], v[:, 2] + GROUND + UP; r = np.hypot(x, y); top = AT[2] + H / 2 + .0045; up, out = top - z, R + .004 - r; i = (up > 0) & (out > 0) & (z > AT[2]); u = i & (up < out); o_ = i & ~u      # 소매는 등의 테에 얹히고 옆에 닿아 눌린다(뚫고 들어가지 않는다)
            v[u, 2] += up[u]; q = 1 + out[o_] / np.maximum(r[o_], 1e-4); v[o_, 0] *= q; v[o_, 1] = YB - y[o_] * q; c.data.vertices.foreach_set('co', v.astype('f4').ravel()); c.data.update(); S['눌림'] = (int(u.sum()), int(o_.sum()), float(np.minimum(up, out)[i].max()) if i.any() else 0.)
        c.hide_render = c.name.split('.')[0] in ('fuzz',) or c.name.startswith(('me.head', 'me.hair', 'me.beanie', 'me.shoe', 'me.fringe'))
# ---------------------------------------------------------------- 새벽 바닷가
def shore(y): q = np.maximum(np.asarray(y, float) - 1.2, 0); return .16 - .47 * (np.asarray(y, float) - 1.2) - .085 * q ** 1.7 + .10 * np.sin(y * 1.3 + 1.) + .045 * np.sin(y * 3.1)      # 물가의 x: 이보다 오른쪽은 바다
def place(S):
    """왼쪽 아래는 눈 덮인 모래, 오른쪽은 고른 어둠의 바다"""
    G = np.concatenate([np.linspace(.6, 4, 220), np.geomspace(4, 60, 160)[1:]]); a = np.linspace(-1.1, .75, 300); y, u = np.meshgrid(G, a, indexing='ij'); x = u * (y + .9); s = shore(y) - x; P = np.stack([x, y, 0 * x], -1); sn = noise(P, (1.1, 1.1, 1), (2, 1, 0)); f = noise(P, (5., 5., 1), (1, 3, 0)); up = np.clip(s / 1.6, -1, 1); snow = np.clip((s - .62 + .16 * sn + .05 * f) / .10, 0, 1); rip = np.sin(2 * np.pi * (x * .85 + y * .52) / .17 + 2.2 * f + 1.5 * sn); foot = 0 * x
    for k, sd in ((0, 1), (1, -1), (2, 1), (3, -1)):                                    # 눈 위의 발자국: 물가를 따라 걸어와 여기 섰다
        cx, cy = -.50 - k * .32 + sd * .062, 1.16 + k * .41 + sd * .05; a_ = (x - cx) * .62 + (y - cy) * -.78; b_ = (x - cx) * .78 + (y - cy) * .62; e_ = np.minimum(np.hypot((a_ - .055) / .098, b_ / .056), np.hypot((a_ + .085) / .062, b_ / .042)); foot += -.034 * np.clip((1.06 - e_) / .22, 0, 1) + .011 * np.exp(-((e_ - 1.22) / .16) ** 2)
    z = GROUND + .10 * up * (up > 0) + .06 * np.minimum(up, 0) - .012 + snow * (.022 + .014 * sn + .006 * f + .0042 * rip + foot)
    n = K.N('beach'); c = n.coord('Object'); q = n('TexNoise', Vector=c, Scale=60., Detail=8, Roughness=.7).outputs[0]; at = n('Attribute'); at.attribute_name = 'snow'; wt = n('Attribute'); wt.attribute_name = 'wet'; k = n.map(n.math('ADD', at.outputs['Fac'], n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .5)), .35, .60)
    S['beach'] = K.mesh('beach', np.stack([x, y, z], -1).reshape(-1, 3), quads(x.shape[1], x.shape[0], False), n.out(n.bsdf(Base_Color=n.mix(k, n.mix(wt.outputs['Fac'], (.085, .066, .050), (.020, .017, .016)), (.70, .73, .80)), Roughness=n.mix(k, n.mix(wt.outputs['Fac'], (.8,) * 3, (.16,) * 3), (.75,) * 3), Normal=n.bump(q, .5, .012))), attrs=dict(snow=snow.ravel(), wet=np.clip((.75 - s) / .5, 0, 1).ravel()))
    n = K.N('night sea'); fo = n('Attribute'); fo.attribute_name = 'foam'; sea = n.out(n('MixShader', [fo.outputs['Fac'], n.bsdf(Base_Color=(.0022, .0042, .0075), Roughness=.32, Specular_IOR_Level=.4), n('BsdfDiffuse', Color=(.62, .68, .74))]))
    y, u = np.meshgrid(np.r_[np.linspace(.6, 5, 260), np.geomspace(5, 9000, 120)[1:]], np.linspace(-1.2, 1.3, 420), indexing='ij'); x = u * (y + .9); s = shore(np.minimum(y, 60)) - x; ln = lambda c0, w: np.exp(-((s - c0 - .07 * np.sin(y * 2.3 + c0 * 9) - .04 * np.sin(y * 6.1 + c0)) / np.where(s > c0, w * .45, w * 1.9)) ** 2); foam = (1.0 * ln(-.03, .060) + .85 * ln(-.42, .050) + .70 * ln(-1.05, .060) + .5 * ln(-2.1, .09)) * np.clip((-.02 - u) / .16, 0, 1) * np.clip((20 - y) / 8, 0, 1); P = np.stack([x, y, 0 * x], -1); lace = sum(a * noise(P + .05 * noise(P, (9., 9., 1), (4, 4, 0))[..., None], (k, k, 1), (3, k % 7, 1)) for a, k in ((.5, 13.), (.3, 27.), (.2, 55.))); z = GROUND + .010 * foam + (.0060 * noise(P, (1.2, 3.4, 1), (1, 1, 0)) + .0034 * noise(P, (3., 8., 1), (5, 1, 0)) + .0016 * noise(P, (7., 17., 1), (2, 6, 0))) * np.clip(12 / np.maximum(y, 1), 0, 1); q = np.clip((foam * np.clip(.5 + .95 * lace, 0, 1) - .22) / .33, 0, 1); foam = q * q * (3 - 2 * q)
    S['sea'] = K.mesh('sea', np.stack([x, y, z], -1).reshape(-1, 3), quads(x.shape[1], x.shape[0], False), sea, attrs=dict(foam=foam.ravel()))
    n = K.N('night'); e = n.math('DEGREES', n.math('ARCSINE', n('SeparateXYZ', [n('VectorMath', [n('NewGeometry').outputs['Incoming']])]).outputs[2])); el = n.math('MULTIPLY', e, -1.); S['sky'] = K.mesh('sky', [[-14000, 9000, -400], [14000, 9000, -400], [14000, 9000, 5200], [-14000, 9000, 5200]], [[0, 1, 2, 3]], n.out(n('Emission', Color=n.ramp(n.map(el, 0., 24.), (0., (.0155, .0130, .0165)), (.10, (.0090, .0105, .0180)), (.35, (.0045, .0072, .0150)), (1., (.0020, .0036, .0090))), Strength=1.)), smooth=False)
    S['dawn'] = K.light('AREA', (-3.2, 5.5, 4.2), AT + [0, .2, 0], e=26., col=(.36, .56, 1.), size=3.5, cam=False)      # 바다 쪽 하늘의 푸른 기운: 꺼졌을 때의 윤곽
def build():
    S = {}; e = bpy.data.objects.new('drum', None); K.link(e); e.location = AT; S['drum'] = e; q = bpy.data.objects.new('still', None); K.link(q); q.location = AT; S['still'] = q
    lamp(S, e); candle(S, q); hang(S); hands(S); person(S); place(S); w = (1., .50, .16); S['spill'] = []
    for objs, loc, at, size, e0, *cl in (([c for c in S['me'].children_recursive if c.type == 'MESH'], AT + [0, .165, .02], AT + [0, .6, .12], .26, 1.3), (S['hands'], AT + [0, .165, .02], AT + [0, .6, .12], .26, .40), (S['hands'], AT + [-.16, -.62, .44], AT + [0, 0, .20], .30, 1.8, (1., .77, .49)), ([S['beach'], S['sea']], AT + [-.25, .10, -.05], AT + [-1.2, 1.9, -1.2], .10, 24.)):
        l = K.light('AREA', loc, at, e=e0, col=cl[0] if cl else w, size=size, name='spill', cam=False); g = bpy.data.collections.new('spill'); [g.objects.link(x) for x in objs]; l.light_linking.receiver_collection = g; S['spill'].append((l, e0))
    l = S['cool'] = K.light('AREA', AT + [-.75, -.35, 1.15], AT + [0, 0, .20], e=2.3, col=(.40, .58, 1.), size=.55, name='cool', cam=False); g = bpy.data.collections.new('cool'); [g.objects.link(x) for x in [c for c in S['me'].children_recursive if c.type == 'MESH'] + S['hands'] + [S['bar'], S['cord']]]; l.light_linking.receiver_collection = g      # 장갑과 목도리의 윗면을 긋는 하늘빛
    for q, e0 in ((-1., 5.), (1., 3.2)):                                          # 눈과 새벽하늘의 푸른 빛: 어깨에서 손목까지 소매의 윗선을 그어 팔인 줄 알게 한다
        l = K.light('AREA', AT + [q * 1.05, .80, 1.0], AT + [q * .26, .32, .12], e=e0, col=(.34, .55, 1.), size=.8, name='snow light', cam=False); g = bpy.data.collections.new('snow light'); [g.objects.link(x) for x in S['me'].children_recursive if x.type == 'MESH']; l.light_linking.receiver_collection = g; S.setdefault('snow', []).append(l)
    return S
def turn(S, a): S['drum'].rotation_euler = (0, 0, a)
def burn(S, v, grow=1.):
    """불의 세기 v 0..1 (0 이면 재만 남는다). grow: 불꽃의 크기"""
    S['light'].data.energy = 6.5 * v + 1e-7; [setattr(l.data, 'energy', e0 * v + 1e-7) for l, e0 in S['spill']]; S['flamek'].outputs[0].default_value = 13. * min(v * 3, 1.); S['flame'].scale = [(FL1 - FL0) * max(grow * (.25 + .75 * v), 1e-3)] * 3; S['waxglow'].outputs[0].default_value = 1.1 * v; S['ember'].outputs[0].default_value = 6. + 20. * v; S['coal'].data.energy = .045 * max(1 - v * 4, 0) + 1e-9
def pose(S, t=0.): K.camera(**CAM, clip=(.02, 20000)); turn(S, spin(t)); burn(S, lit)
def panels(a=0., inset=.060):
    """칸마다 종이가 보이는 네 귀퉁이의 월드 좌표 (12,4,3): 왼위·오위·오아래·왼아래 (바깥에서 볼 때). inset: 기둥에 가린 만큼(칸 너비의 비율)"""
    c, s = math.cos(a), math.sin(a); Q = np.array([[c, -s], [s, c]]); out = []
    for i in range(N): p, q = edge(i, R * .992) @ Q.T + AT[:2], edge(i + 1, R * .992) @ Q.T + AT[:2]; p, q = p + (q - p) * inset, q + (p - q) * inset; z1, z0 = AT[2] + H / 2 - .0120, AT[2] - H / 2 + .0130; out.append([[*p, z1], [*q, z1], [*q, z0], [*p, z0]])
    return np.array(out)
def rim(S): M = np.array(K.SC().camera.matrix_world); t = np.linspace(0, 2 * np.pi, 60)[:-1]; return AT + R * (np.cos(t)[:, None] * M[:3, 0] + np.sin(t)[:, None] * M[:3, 1])
def flame_at(): return AT + [0, 0, FL0 + .45 * (FL1 - FL0)]
def post(S, L, t=0.):
    rgb = L['rgb'].copy(); h, w = rgb.shape[:2]; x = (np.arange(w) + .5)[None, :, None] * (1280 / w); k = np.clip((x - 545) / 170, 0, 1); k = k * k * (3 - 2 * k); y = (np.arange(h) + .5)[:, None, None] * (1280 / w); q = np.clip((y - 575) / 110, 0, 1) * np.clip((x - 175) / 40, 0, 1); q = q * q * (3 - 2 * q); return rgb * (1 - .68 * k) * (1 - .55 * q)                            # 편지가 앉는 오른쪽은 한층 어둡고 고르게
if __name__ == '__main__':
    a = sys.argv
    if '--lit' in a: i = a.index('--lit'); lit = float(a[i + 1]); del a[i:i + 2]
    K.page(globals())
