"""7장(6월): 비 갠 밤의 경기장, 개미 눈높이. 건물만 한 축구공. 크기는 백 배: 공 반지름 11 m, 잔디 2~5 m, '나' 1.72 m.
손잡이: S['ball'] 공 가운데의 빈 물체(옮기기·크기), S['spin'] y축(보는 쪽) 돌림, S['skin'] S['thread'] S['drops'] S['line'] S['grass'] S['hero'] S['crowd'] S['paper'] S['me'] S['key'] ..."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', HERE]
import k26 as K, people, ball, grass, crowd, kit, numpy as np, bpy
CIRCLE = (396, 392, 272); FLAME = (698, 674); QUIET = [(730, 60, 1240, 470)]
LOOK = dict(ev=0., bloom=.14, vignette=.22); START = dict(world=(.0025, .003, .005), bounces=6); PERIOD = None
F = 1100.; R = ball.R; DC = F * R / CIRCLE[2]; DB = math.sqrt(DC ** 2 + R ** 2); ZB = R + .10; EYE = 4.0                                         # 초점거리 px, 공까지 거리, 공 가운데 높이, 눈높이
BALL = np.array([0, 0, ZB]); CAMP = np.array([0, -math.sqrt(DB ** 2 - (ZB - EYE) ** 2), EYE]); ORI = ball.turn(24, 14, 8); ZL = 1.62                  # ZL: 하얀 선(눕고 엉킨 잎)의 높이
FW = (BALL - CAMP) / DB; RT = np.array([1., 0, 0]); UP = np.cross(RT, FW)
def ray(x, y): d = FW + RT * (x - CIRCLE[0]) / F + UP * (CIRCLE[1] - y) / F; return d / np.linalg.norm(d)                                          # 화면 px → 월드 방향(기본 카메라)
def on(x, y, z): d = ray(x, y); return CAMP + d * (z - CAMP[2]) / d[2]
HOR = CIRCLE[1] + F * FW[2] / FW[1]                                                                                                                 # 지평선의 화면 y
_F0, _R0 = (742, 626), math.radians(3); MS, MR, ZF = 1.75, math.radians(28), .56                                                                                                              # '나'의 크기(화면에서 전의 1.5배), 돌아선 각, 눕힌 잎 위의 발 높이
_l = np.array([.585, .300, .965]) * 1.7; MEAT = on(_F0[0], _F0[1], ZF + _l[2]) - np.array([_l[0] * math.cos(_R0) - _l[1] * math.sin(_R0), _l[0] * math.sin(_R0) + _l[1] * math.cos(_R0), _l[2]])      # 밟힌 자리의 한가운데
MP = MEAT + np.array([-1.23, 0., 0.]); UPM = .12                                                                                                      # '나'가 뛰어오르는 자리(발밑의 땅), 몸짓에 더해 더 떠오른 높이(m). 등불은 바닥에 그대로 있다
KEY = np.array([52., 40., 60.]); FRONT = np.array([64., -36., 56.]); EK, EF = 900000., 520000.                                                             # 뒤 오른쪽 등, 앞 오른쪽 등(공만 비춘다)
CAM = dict(loc=tuple(CAMP), look=tuple(BALL), lens=F / K.W * 36, shift=((K.W / 2 - CIRCLE[0]) / K.W, (CIRCLE[1] - K.H / 2) / K.W), fstop=F / K.W * 36 / 1000 / .30, focus=DB - R * .80)              # 쉬는 카메라
def wall():
    x0, y0, w, h = crowd.BG; im = kit.cached('crowd5', lambda: dict(im=crowd.paint(HOR).astype(np.float16)), HERE)['im'].astype(np.float32); im = K.image(im, 'crowd', srgb=False); g = 24; V = []; uv = []
    for j in range(g + 1):
        for i in range(g + 1): u, v = i / g, j / g; V.append(CAMP + ray(x0 + u * w, y0 + v * h) * 330); uv.append((u, 1 - v))
    Fc = [[j * (g + 1) + i, j * (g + 1) + i + 1, (j + 1) * (g + 1) + i + 1, (j + 1) * (g + 1) + i] for j in range(g) for i in range(g)]; n = K.N('crowd'); t = n('TexImage', [n('UVMap')]); t.image = im; t.extension = 'EXTEND'; m = n.out(n('Emission', Color=t.outputs[0], Strength=1.)); m.cycles.emission_sampling = 'NONE'; return K.mesh('crowd', V, np.array(Fc), m, uv=uv)
# ---------------------------------------------------------------- 재질
def leather():
    """젖은 듯 윤이 나는 매끈한 가죽: 색과 거칠기는 점마다 칠해 두었다(ball.paint). 여기서는 아주 잔 결과 솔기의 그늘, 물막만. s: 솔기까지 거리"""
    n = K.N('leather'); at = lambda k, o='Fac': n('Attribute', attribute_name=k).outputs[o]; c = n.coord('Object'); s = at('s'); far = n.map(s, .10, .34)
    v = n('TexVoronoi', Vector=c, Scale=GRAIN); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = GRAIN; g = n.map(v.outputs[0], 0., .16); hand = n('TexNoise', Vector=c, Scale=.9, Detail=2, Roughness=.5).outputs[0]
    b = n.bump(g, n.math('MULTIPLY', far, .16), .010, n.bump(hand, .10, .12)); return n.out(n.bsdf(Base_Color=at('col', 'Vector'), Roughness=at('ro'), Specular_IOR_Level=.5, Coat_Weight=n.math('MULTIPLY', far, .74), Coat_Roughness=.15, Coat_IOR=1.42, Normal=b))
GRAIN = 10.                                                                            # 가죽 결의 잘기(1 m 에 몇 알)
def water(name='water', attr=True, k=1.):
    """물방울: 굴절 + 또렷한 되비침. attr 이면 공 위의 방울이다: 빛 반대쪽에 모인 빛과 위쪽 빛 하나를 그려 넣고, 그림자는 반쯤만 드리운다"""
    n = K.N(name); lp = n('LightPath'); fr = n('Fresnel', IOR=1.33).outputs[0]; col = (1., 1., 1.); em = None
    if attr:
        A = lambda q, o_='Vector': n('Attribute', attribute_name=q).outputs[o_]; q = n.map(A('sink', 'Fac'), 0., 1.); em = n('Emission', Color=n.mix(A('alb', 'Fac'), (.10, .105, .115), (1., .975, .93)), Strength=n.math('MULTIPLY', n.math('MULTIPLY', q, A('lit', 'Fac')), k)); em = n('AddShader', [em, n('Emission', Color=(1., .97, .92), Strength=n.math('MULTIPLY', A('glint', 'Fac'), 5.5))]); col = n.mix(A('shade', 'Fac'), (1., 1., 1.), (.50, .52, .55)); fr = n.math('MULTIPLY', fr, .55)
    sh = n('MixShader', [fr, n('BsdfRefraction', Roughness=0., IOR=1.33, Color=col), n('BsdfGlossy', Roughness=.20 if attr else .075)])
    if em is not None: sh = n('AddShader', [sh, em])
    s = lp.outputs['Is Shadow Ray']; t = n('BsdfTransparent', Color=n.mix(s, (1., 1., 1.), (.72, .72, .74) if attr else (.8, .8, .8))); m = n.out(n('MixShader', [n.math('MAXIMUM', s, lp.outputs['Is Diffuse Ray']), sh, t])); m.cycles.emission_sampling = 'NONE'; return m
def leaf():
    """젖은 잎: 색은 점마다 칠해 두었다(grass.colour). 빛이 비치고 잎맥이 돋는다"""
    n = K.N('leaf'); at = lambda k, o='Fac': n('Attribute', attribute_name=k).outputs[o]; col = at('col', 'Vector'); pt = at('pt'); b = n.bump(n.math('SINE', n.math('MULTIPLY', at('u'), 24.)), .30, .012); p = n.bsdf(Base_Color=col, Roughness=.30, Specular_IOR_Level=.55, Coat_Weight=.55, Coat_Roughness=.08, Coat_IOR=1.33, Normal=b); t = n('BsdfTranslucent', Color=n.mix(.55, col, (.10, .26, .015)), Normal=b); return n.out(n('MixShader', [n.math('MULTIPLY', n.math('SUBTRACT', 1., pt), .42), p, t]))
def soil(): n = K.N('soil'); c = n.coord('Object'); f = n('TexNoise', Vector=c, Scale=1.6, Detail=8).outputs[0]; return n.out(n.bsdf(Base_Color=n.mix(f, (.006, .008, .003), (.020, .022, .008)), Roughness=.6, Normal=n.bump(f, .8, .3)))
# ---------------------------------------------------------------- 잔디밭
LD = np.array([.80, -.60]); LN_ = np.array([.60, .80]); LW = 4.3                                                                                     # 하얀 선의 방향, 옆 방향, 반폭
def across(P): return (P[:, :2] - MEAT[:2]) @ LN_ + .3
def under(P): r = np.hypot(P[:, 0], P[:, 1]); return np.where(r < R, ZB - np.sqrt(np.maximum(R ** 2 - np.minimum(r, R) ** 2, 0)) - .12, 99.)            # 공 밑의 빈 높이
def clear(P, h):
    """카메라에서 하얀 선과 '나'로 가는 눈길을 가리는 앞쪽 잎은 낮춘다"""
    d = P[:, 1] - CAMP[1]; dm = MEAT[1] - CAMP[1]; q = P[:, 0] * F / np.maximum(d, .1); s = (q * dm - F * MEAT[0]) / (F * LD[0] - q * LD[1]); dl = np.clip(dm + LD[1] * s, 12, 90) - LW / LN_[1] * .92 + .7; px = q + CIRCLE[0]; j = np.sin(P[:, 0] * 3.7 + P[:, 1] * 5.1) * 26; w = np.clip((px + j - 585) / 45, 0, 1) * (px < 1900); lim = CAMP[2] + (ZL + .10 - CAMP[2]) * d / dl; h = np.where((w > .5) & (d < dl), np.minimum(h, np.maximum(lim, .5)), h)
    lim = CAMP[2] + (ZF + .18 - CAMP[2]) * d / dm; g = np.exp(-((px - _F0[0] + 14) / 158.) ** 2) * (d < dm - .25); h = np.where(g > .35, np.minimum(h, np.maximum(lim, .5)), h)
    q = np.clip((px + j * .6 - 930) / 150, 0, 1); q = q * q * (3 - 2 * q); return np.where((q > 0) & (h > .56), np.minimum(h, np.maximum(CAMP[2] - (600 - HOR) * q * d / F, .56)), h)              # '오현규 6.12' 가 놓이는 줄(x 1070~1245, y 562~596)에는 풀잎 끝이 오르지 않는다: 잔디 끝이 오른쪽으로 갈수록 천천히 낮아진다
def trample(P, h, lean, yaw, bend, rg):
    """'나' 둘레의 잎은 밟혀서 바깥으로 누워 있다: 사람이 온전히 보인다"""
    v = P[:, :2] - MEAT[:2]; r = np.hypot(v[:, 0], v[:, 1]) * (1 + .13 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 3 + .8)); k = np.clip((6.4 - r) / 2.4, 0, 1); k = k * k * (3 - 2 * k); n = len(P); o = np.arctan2(v[:, 1], v[:, 0]) + .42 + rg.normal(0, .34, n); q = k > .02
    return np.where(q, h * (1 - k) + np.clip(rg.normal(2.0, .35, n), 1.3, 2.7) * k, h), np.where(q, lean * (1 - k) + np.clip(rg.normal(1.33, .09, n), 1.05, 1.5) * k, lean), np.where(k > .35, o, yaw), np.where(q, bend * (1 - k) + rg.uniform(.02, .30, n) * k, bend)
def lawn(S):
    m = leaf(); rg = np.random.default_rng(11); n = 52000; u = rg.random(n * 2); d = 3.2 + 112 * u ** 1.12; px = rg.uniform(-190, 1470, n * 2); keep = rg.random(n * 2) < np.clip(d / 13., .16, 1); d, px = d[keep][:n], px[keep][:n]; P = np.stack([(px - CIRCLE[0]) * d / F, CAMP[1] + d], 1); n = len(P); a = across(P); wob = .45 * np.sin(P[:, 0] * .9) + .3 * np.sin(P[:, 0] * 2.3 + 1.); ln = np.abs(a + wob * .6 + rg.normal(0, .28, n)) < LW
    win = np.exp(-(((px - 790) / 330.) ** 2)) * np.clip((a < 0) * 1., 0, 1); h = np.clip(rg.normal(2.75, .42, n), 1.2, 4.2) * (1 - .30 * win); far = np.clip((d - 60) / 50, 0, 1); h = clear(P, np.minimum(h, under(P))); w = np.clip(rg.normal(.225, .045, n), .12, .36) * (1 + .5 * far); lean = np.abs(rg.normal(.20, .20, n)); yaw = rg.uniform(0, 6.283, n); bend = np.clip(rg.gamma(2.0, .33, n), 0, 2.3); h, lean, yaw, bend = trample(P, h, lean, yaw, bend, rg); ok = (h > .55) & ~ln
    def put(name, k, seg, paint=None, seed=1, **o):
        V, Fc, at, tip, C = grass.blades(P[k], h[k], w[k], lean[k], yaw[k], bend[k], seg=seg, seed=seed); at['paint'] = np.zeros(len(V)) if paint is None else np.repeat(paint, len(V) // k.sum()); c, pt = grass.colour(V, at, seed); return K.mesh(name, V, Fc, m, attrs=dict(u=at['u'], col=c, pt=pt)), C
    edge = np.clip(1 - (np.abs(a) - LW) / .9, 0, 1) * rg.random(n) * .9; S['grass'], C1 = put('grass', ok & (d < 52), 7, edge[ok & (d < 52)]); S['grass_far'], _ = put('grass_far', ok & (d >= 52), 4, None, 2)
    n = 17000; s = rg.uniform(-64, 40, n); v = rg.uniform(-LW - .2, LW + .2, n); P = MEAT[:2] + s[:, None] * LD + v[:, None] * LN_ - .3 * LN_; h = clear(P, np.minimum(np.clip(rg.normal(2.0, .30, n), 1., 2.9), under(P))); w = np.clip(rg.normal(.25, .05, n), .14, .4); lean = np.clip(np.abs(rg.normal(.62, .25, n)), 0, 1.25); yaw = rg.normal(-.6, 1.1, n); bend = np.clip(rg.gamma(3., .30, n), 0, 2.1); h, lean, yaw, bend = trample(P, h, lean, yaw, bend, rg); S['line'], C2 = put('line', h > .5, 7, np.clip(rg.normal(.98, .16, n), .2, 1.15)[h > .5], 3)
    # '나' 둘레의 키 큰 잎(처음 둘은 공의 밑동 앞을 긁힌 자국처럼 가려서 없앴고, 셋은 글자 자리(690~1250, 450~606)로 솟지 않게 낮췄다)
    q = [(-7.4, 1.6, 5.6, .20, 2.9, .8), (-8.8, 3.4, 6.6, .16, 3.0, .7), (7.6, 1.6, 6.2, .20, .3, .9), (9.2, 3.6, 7.0, .14, .1, .8), (10.6, .8, 2.3, .30, -.2, 1.0), (-10.4, .4, 5.2, .28, 3.3, 1.0), (-3.4, 8.2, 5.2, .18, 2.0, .7), (4.4, 8.6, 5.6, .18, 1.0, .8), (12.6, 4.6, 2.3, .18, .5, .7)]; q = np.array(q); P = MEAT[:2] + q[:, :2]; h, lean, yaw, bend = q[:, 2], q[:, 3], q[:, 4], q[:, 5]; w = np.full(len(q), .40); h[:2] = .3; h[[2, 3, 7]] = 3.3, 3.2, 3.1; S['hero'], C3 = put('hero', np.ones(len(q), bool), 20, None, 7)
    # 이슬: 잎 위의 방울
    D = []; 
    for C, k, lo in ((C1, 2600, .35), (C2, 500, .3), (C3, 60, .25)): i = rg.integers(0, len(C), k); t = rg.uniform(lo, .98, k) * (C.shape[1] - 1); j = np.minimum(t.astype(int), C.shape[1] - 2); f = (t - j)[:, None]; D.append(np.c_[C[i, j] * (1 - f) + C[i, j + 1] * f + [0, 0, .05], np.clip(np.exp(rg.normal(math.log(.085), .40, k)), .04, .20)])
    D = np.concatenate(D); bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=9, radius=1); o = bpy.context.object; bpy.ops.object.shade_smooth(); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) * [1, 1, .86]; pf = [list(p.vertices) for p in o.data.polygons]; pf = np.array([p if len(p) == 4 else p + [p[-1]] for p in pf]); bpy.data.objects.remove(o); V = (v[None] * D[:, 3, None, None] + D[:, None, :3]).reshape(-1, 3); Fc = (pf[None] + (np.arange(len(D)) * len(v))[:, None, None]).reshape(-1, 4); tri = Fc[:, 2] == Fc[:, 3]; w_ = water('dew', False); S['dew'] = K.mesh('dew', V, Fc[~tri], w_)
def paper(S):
    """젖은 붉은 종이 가루: 공중, 공 위, 잔디 위"""
    rg = np.random.default_rng(21); n = K.N('paper'); r = n('ObjectInfo').outputs['Random']; col = n.ramp(r, (0., (.55, .012, .012)), (.6, (.40, .008, .010)), (.85, (.72, .70, .66)), mode='CONSTANT').outputs[0]; m = n.out(n('MixShader', [.4, n.bsdf(Base_Color=col, Roughness=.35, Coat_Weight=.4), n('BsdfTranslucent', Color=col)])); out = []
    g = 7; u, v = np.meshgrid(np.linspace(-.5, .5, g), np.linspace(-.5, .5, g), indexing='ij'); f = np.array([[i * g + j, (i + 1) * g + j, (i + 1) * g + j + 1, i * g + j + 1] for i in range(g - 1) for j in range(g - 1)]); D = []
    for k in range(4): a, b, p = rg.uniform(1.2, 2.6), rg.uniform(-1, 1), rg.uniform(0, 6); D.append(K.mesh(f'paper{k}', np.stack([u * 1.0, v * .62, .16 * np.cos(a * 2 * u + p) + .10 * b * u * v * 4], -1).reshape(-1, 3), f, m)); D[-1].location = (0, -300, -50)
    i = 0
    for (dx, dz, rot, sd) in ((.40, .69, .4, 1), (-.60, .30, 1.7, 1), (.18, -.44, 2.6, -1)):                                                                          # 공에 젖어 붙은 조각
        q = np.array([dx, sd * math.sqrt(max(1 - dx * dx - dz * dz, 0)), dz]); o = bpy.data.objects.new('confetti', D[i % 4].data); K.link(o); o.parent = S['spin']; from mathutils import Vector; o.location = q * (R + .10); o.rotation_euler = (Vector(q).to_track_quat('Z', 'Y') @ __import__('mathutils').Euler((0, 0, rot)).to_quaternion()).to_euler(); o.scale = (1.15, 1.15, .45); out.append(o); i += 1
    for px, py in ((872, 704), (1022, 660), (1150, 690), (612, 676), (1215, 640), (556, 700)): o = bpy.data.objects.new('confetti', D[i % 4].data); K.link(o); o.location = on(px, py, 2.5); o.rotation_euler = (rg.normal(0, .35), rg.normal(0, .35), rg.uniform(0, 6)); o.scale = (.95,) * 3; out.append(o); i += 1
    S['paper'] = out
def build():
    S = {}; root = bpy.data.objects.new('ball', None); K.link(root); root.location = BALL; sp = bpy.data.objects.new('ball_spin', None); K.link(sp); sp.parent = root; S['ball'], S['spin'] = root, sp
    shell(S, *skin_data())
    S['crowd'] = wall(); lawn(S); paper(S); bpy.ops.mesh.primitive_plane_add(size=1400, location=(0, 300, 0)); S['ground'] = bpy.context.object; S['ground'].data.materials.append(soil()); S['me'] = jumper(); lights(S); return S
def shell(S, V, Fc, a, thr, dv, df, da):
    """공의 겉: 가죽, 골 속의 실, 물방울"""
    sp = S['spin']; o = K.mesh('ball_skin', V, Fc, leather(), attrs=a); o.parent = sp; S['skin'] = o; th = K.tubes('thread', thr, .0105, K.plain('thread', (.34, .32, .27), .6), taper=False); th.parent = sp; S['thread'] = th; w = K.mesh('drops', dv, df, water('drop', k=1.7), attrs=da); w.parent = sp; S['drops'] = w
def jumper():
    """펄쩍 뛰는 '나'. 등불은 땅에 두고 몸만 UPM 만큼 더 띄운다"""
    o = people.me(page=7, power=1000.); bpy.context.view_layer.update()
    for c in o.children:
        if c.name.startswith('lantern'): c.location.z -= UPM / MS
    return o
def skin_data():
    def make():
        V, Fc, d0, own_, s_, al_ = ball.skin(360, ORI); d = d0 @ ORI.T; col, ro = ball.paint(d0, own_, s_, al_, d); a = dict(col=col, ro=ro, s=np.minimum(s_, 2.)); B = np.stack([RT, UP, -FW]); dd, r = ball.drops(ORI, B, shun=((.40, .69), (.18, -.44))); h, own = ball.relief(dd @ ORI)[:2]; dv, df, uv = ball.cap_mesh(dd, r, h); m = len(dv) // len(dd); nb_ = np.repeat(dd, m, 0); cs = 0.
        for L_, E_ in ((KEY, EK), (FRONT, EF)): l = L_ - (nb_ * R + BALL); d2 = (l * l).sum(1); l /= np.sqrt(d2)[:, None]; cs = cs + E_ / (4 * math.pi * d2) * np.clip((l * nb_).sum(1), 0, 1)
        ss = lambda v, p, q: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (q - p), 0, 1)); x, y = uv.T; rr = np.hypot(x, y); g = np.hypot(x - .16, y - .46); lo = np.hypot(x + .10, y + .22)
        return dict(V=V.astype(np.float32), F=Fc.astype(np.int32), th=ball.threads(ORI).astype(np.float32), dv=dv.astype(np.float32), df=df.astype(np.int32), lit=(cs * .8 / math.pi + .02).astype(np.float32), alb=(np.repeat(own, m) >= 12).astype(np.float32), glint=ss(g, .235, .10).astype(np.float32), sink=(ss(lo, .95, .25) * .30 + ss(rr, .52, .90) * ss(-y, .05, .75) * .9).astype(np.float32), shade=(ss(rr, .60, 1.) * ss(y, -.55, .55)).astype(np.float32), **{'a_' + k: np.asarray(v, np.float32) for k, v in a.items()})
    z = kit.cached('ball4', make, HERE); return z['V'], z['F'], {k[2:]: z[k] for k in z if k.startswith('a_')}, z['th'], z['dv'], z['df'], {k: z[k] for k in ('lit', 'alb', 'glint', 'sink', 'shade')}
def only(l, objs):
    """이 빛은 이 물체들만 비춘다"""
    c = bpy.data.collections.new(l.name + '.only'); [c.objects.link(o) for o in objs]; l.light_linking.receiver_collection = c; return c
def lights(S):
    S['key'] = K.light('SPOT', tuple(KEY), (0, 0, 10), e=EK, col=(1., .95, .87), size=3.4, spot=62, name='key', cam=False); S['rim'] = K.light('SPOT', (-58, 34, 48), (0, 0, 9), e=300000, col=(.76, .87, 1.), size=3.4, spot=60, name='rim', cam=False); S['fill'] = K.light('AREA', (-34, -52, 30), (0, 0, 10), e=3400, col=(.52, .68, 1.), size=14, name='fill', cam=False); S['front'] = K.light('SPOT', tuple(FRONT), (0, 0, 10), e=EF, col=(1., .95, .88), size=1.3, spot=40, name='front', cam=False); only(S['front'], [S['skin'], S['thread'], S['drops'], *S['paper'][:3]]); S['red'] = K.light('AREA', (20, 70, 10), (0, 0, 6), e=16000, col=(1., .06, .045), size=90, size_y=16, name='red', cam=False)
    M = MP + np.array([0, 0, UPM + 2.4]); S['me_rim'] = K.light('SPOT', tuple(M + [6., 9., 9.]), tuple(M), e=78000, col=(.86, .93, 1.), size=.8, spot=30, name='me_rim', cam=False); S['me_key'] = K.light('AREA', tuple(M + [6., -8., 5.]), tuple(M), e=4600, col=(1., .90, .78), size=2.5, name='me_key', cam=False)
    for k in ('me_rim', 'me_key'): S[k].light_linking.blocker_collection = only(S[k], [o for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')])                 # 잎에 가리지 않는다
def pose(S, t=0.): K.camera(**CAM); S['me'].rotation_euler[2] = MR; S['me'].scale = (MS,) * 3; S['me'].location = tuple(MP + [0, 0, UPM])
def rim(S): t = np.linspace(0, 2 * math.pi, 73); c = BALL - FW * R * R / DB; r = R * math.sqrt(1 - (R / DB) ** 2); return c + r * (np.cos(t)[:, None] * RT + np.sin(t)[:, None] * UP)
def post(S, L, t=0.):
    rgb = K.haze(L['rgb'], np.minimum(L['z'], 200), 420, (.030, .012, .013)); M = np.where((L['z'] > 280)[..., None], np.clip(L['rgb'] - 1.2, 0, 20.), 0)
    h, w = L['z'].shape; xx = np.linspace(0, 1280, w, dtype=np.float32)[None, :, None]; lo = np.clip((1010 - xx) / 330, 0, 1)                                       # 오른쪽 위(시계 자리)는 고요하게
    x, y = K.px((CAMP + ray(*crowd.TOWERS[1][:2]) * 330)[None])[0][0]; rgb = rgb + K.rays(M, (x, y), amount=.050, length=.55, n=48, tint=(.9, .95, 1.)) * lo
    return rgb.astype(np.float32)
if __name__ == '__main__': K.page(globals())
