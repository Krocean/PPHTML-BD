"""2장 1월: 겨울 새벽의 오픈런. 숫자 5,000 이 된 두쫀쿠의 단면, 맨 앞 0 뒤에서 해가 뜨고, 그 발치로 구불구불한 줄이 이어지고, 맨 끝에 등불을 든 '나'. 왼쪽 위 하늘은 비워 둔다(코코아 가루가 그림을 그리는 자리)"""
import sys, os, math, inspect, hashlib; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [Y26 + '/k', Y26 + '/assets', HERE]
import k26 as K, people, numpy as np, bpy, cv2, cookie as C, store, quick
from mathutils import Matrix, Vector, Euler
nz, ss = people.noise, C.ss
CIRCLE = (905, 372, 268); FLAME = (50, 567); QUIET = [(16, 16, 640, 320)]
LOOK = dict(ev=0., bloom=.13, thresh=5.4, vignette=.05, power=1.30, sat=1.27); START = dict(world=(1., 1., 1.), bounces=5); PERIOD = None
LENS = 24.; F = LENS / 36 * 1280; HOR = 520.; R = 12.; EYE = R * (CIRCLE[1] + CIRCLE[2] - HOR) / CIRCLE[2]          # 0 의 반지름 12 m, 눈높이 5.4 m
SPOT = dict(A=(905., 268., 12.4), B=(508., 120., 13.), C=(306., 76., 13.), V=(165., 78., 15.))                     # 화면의 가운데 x, 반지름 px, 왼쪽으로 돌린 각
CAM = dict(loc=(0, 0, EYE), look=(0, 10, EYE), lens=LENS, shift=(0, (HOR - 360) / 1280))
SUN_AZ, SUN_EL = 31.2, 12.                                         # 해: 화면 가운데에서 오른쪽으로 31도(0 의 오른쪽 가장자리 바로 뒤), 높이 12도
def sunv(): a, e = math.radians(SUN_AZ), math.radians(SUN_EL); return np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
def spot(k): x, r, _ = SPOT[k]; y = F * R / r; return np.array([(x - 640) / F * y, y, 0.])
# ---------------------------------------------------------------- 재질
def m_skin():
    """껍질: 코코아를 섞은 쫀득한 갈색 마시멜로. 겉에는 고운 코코아 가루가 보얗게 앉고, 자른 면은 매끈하고 말랑하며 은은하게 윤이 돈다"""
    n = K.N('skin'); c = n.coord(); cut = n('Attribute', attribute_name='cut').outputs['Fac']; t = lambda s, d=4, r=.6, dis=0.: n('TexNoise', Vector=c, Scale=s, Detail=d, Roughness=r, Distortion=dis).outputs[0]; add = lambda a, b: n.math('ADD', a, b); mul = lambda a, b: n.math('MULTIPLY', a, b); big, mid, grain, fine, lump = t(1.7, 4), t(7., 5), t(118., 4, .72), t(290., 3, .7), t(44., 5, .74)
    col = n.ramp(add(mul(big, .6), mul(mid, .4)), (.36, (.0085, .0038, .0024)), (.50, (.0155, .0070, .0043)), (.64, (.0260, .0120, .0075))); g2 = add(add(mul(grain, .45), mul(lump, .35)), mul(fine, .20)); col = n.mix(n.map(g2, .52, .62, 0, .72), col, (.0620, .0325, .0215)); col = n.mix(n.map(g2, .48, .39, 0, .80), col, (.0042, .0019, .0013)); powder = n.bsdf(Base_Color=col, Roughness=.96, Specular_IOR_Level=.05, Sheen_Weight=.05, Sheen_Roughness=.45, Sheen_Tint=(.72, .44, .28, 1), Normal=n.bump(add(mul(lump, 1.), add(mul(grain, .7), mul(fine, .3))), .60, .007 * R))
    soft = t(2.8, 3, .5, .7); b2 = n.mix(n.map(soft, .34, .66), (.056, .0225, .0096), (.098, .0410, .0180)); thin = n('LayerWeight', Blend=.35).outputs['Facing']; b2 = n.mix(mul(thin, .45), b2, (.190, .0840, .0380)); dust = mul(n.map(grain, .50, .62), n.map(mid, .50, .66, 0, .75)); b2 = n.mix(dust, b2, (.030, .0132, .0074))
    chew = n.bsdf(Base_Color=b2, Roughness=add(n.map(cut, 0, .6, .66, .36), mul(dust, .4)), Specular_IOR_Level=.36, Coat_Weight=mul(n.map(dust, 0, 1, .34, 0.), n.map(cut, .2, .7)), Coat_Roughness=.17, Coat_Tint=(1., .92, .82, 1), Normal=n.bump(add(mul(soft, 1.4), mul(mid, .35)), .40, .010 * R)); worn = mul(n.map(add(mul(t(3.6, 5, .62, .5), .75), mul(grain, .25)), .52, .63), .42); f = n.math('MAXIMUM', n.map(add(cut, mul(n.math('SUBTRACT', mid, .5), .55)), .42, .74), worn); return n.out(n('MixShader', [f, powder, chew]))       # 손이 닿아 가루가 얇아진 자리는 속의 마시멜로가 비친다
CREAM = ((.30, (.042, .0318, .0085)), (.50, (.104, .0790, .0225)), (.72, (.212, .1670, .0580)))              # 누런 올리브빛 피스타치오(풀색이 아니다)
def m_cream():
    """피스타치오 크림: 곱게 간 알갱이가 섞인 걸쭉한 올리브빛. 촉촉하게 윤이 돈다. 올을 덮은 얇은 데(hi)는 조금 밝다"""
    n = K.N('cream'); c = n.coord(); t = lambda s, d=4, r=.6: n('TexNoise', Vector=c, Scale=s, Detail=d, Roughness=r).outputs[0]; a, b, g = t(5), t(26, 5), t(120, 3, .7); hi = n('Attribute', attribute_name='hi').outputs['Fac']
    col = n.ramp(n.math('ADD', n.math('ADD', n.math('MULTIPLY', a, .45), n.math('MULTIPLY', b, .45)), n.math('MULTIPLY', hi, .16)), *CREAM); col = n.mix(n.map(g, .58, .70, 0, .5), col, (.060, .0440, .0110)); v = n('TexVoronoi', Vector=c, Scale=64., Randomness=1.); sp = v.outputs['Color']; col = n.mix(n.map(sp, .80, .84, 0, .7), col, (.150, .1560, .0300)); col = n.mix(n.map(sp, .30, .26, 0, .75), col, (.215, .1050, .0260)); col = n.mix(n.map(sp, .10, .07, 0, .8), col, (.080, .0330, .0100))
    return n.out(n.bsdf(Base_Color=col, Roughness=.36, Specular_IOR_Level=.34, Specular_Tint=(1., .94, .74, 1), Coat_Weight=.38, Coat_Roughness=.13, Coat_Tint=(1., .96, .82, 1), Normal=n.bump(n.math('ADD', n.math('ADD', n.math('MULTIPLY', b, 1.), n.math('MULTIPLY', g, .7)), n.math('MULTIPLY', v.outputs['Distance'], -.5)), .75, .010 * R)))
def m_thread():
    """카다이프: 버터에 노릇하게 볶은 금갈색 토막과 더 볶인 진갈색 토막. 크림이 묻은 쪽은 반들거리고, 부러진 끝은 속이 조금 밝다"""
    n = K.N('thread'); c = n.coord(); at = lambda k: n('Attribute', attribute_name=k).outputs['Fac']; toast, g, rd, end = at('toast'), at('g'), at('rd'), at('end'); q = n('TexNoise', Vector=c, Scale=48., Detail=6, Roughness=.72).outputs[0]
    dry = n.ramp(n.math('ADD', toast, n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .60)), (.04, (.410, .2160, .0640)), (.27, (.300, .1400, .0355)), (.50, (.182, .0730, .0162)), (.74, (.084, .0310, .0080)), (.95, (.032, .0116, .0043))); dry = n.mix(n.math('MULTIPLY', end, .55), dry, (.520, .3300, .1300)); wet = n.ramp(rd, (0., (.072, .0535, .0135)), (.5, (.134, .1010, .0280)), (1., (.210, .1630, .0520))); w = n.map(n.math('ADD', g, n.math('MULTIPLY', n.math('SUBTRACT', q, .5), 1.1)), .44, 1., 0., .68); w = n.math('MULTIPLY', w, n.math('SUBTRACT', 1., n.math('MULTIPLY', end, .6))); col = n.mix(w, dry, wet)
    a = n.bsdf(Base_Color=col, Roughness=n.math('SUBTRACT', .42, n.math('MULTIPLY', w, .12)), Specular_IOR_Level=.32, Coat_Weight=n.math('ADD', .16, n.math('MULTIPLY', w, .30)), Coat_Roughness=.15, Normal=n.bump(q, .80, .0045 * R)); return n.out(a)
def m_nut(dry=False):
    n = K.N('nut.dry' if dry else 'nut'); c = n.coord(); r = n.math('FRACT', n.math('ADD', n('ObjectInfo').outputs['Random'], n('Attribute', attribute_name='nq').outputs['Fac'])); t = n('TexNoise', Vector=c, Scale=9., Detail=5).outputs[0]; g = n('TexNoise', Vector=c, Scale=130., Detail=7, Roughness=.62).outputs[0]; col = n.mix(r, *(((.135, .125, .040), (.270, .235, .100)) if dry else ((.120, .1320, .0240), (.225, .2320, .0660)))); col = n.mix(n.map(g, .38, .68, 0, .38), col, (.290, .275, .115)); col = n.mix(n.map(t, *((.46, .58) if dry else (.56, .64)), 0, .9), col, (.085, .034, .026)); return n.out(n.bsdf(Base_Color=col, Roughness=.50, Coat_Weight=.2, Coat_Roughness=.22, Normal=n.bump(g, .55, .0045 * R)))
def m_ground():
    """코코아 가루 사막. 물결의 등에는 새벽 서리(고운 설탕)가 얇게 앉고, 사람들이 밟은 길은 짙다"""
    n = K.N('cocoa'); c = n.coord(); t = lambda s, d=4, r=.6: n('TexNoise', Vector=c, Scale=s, Detail=d, Roughness=r).outputs[0]; path = n('Attribute', attribute_name='path').outputs['Fac']; a, b, g, f = t(.09, 5), t(.9, 6), t(9., 5, .7), t(60., 3, .7)
    col = n.ramp(n.math('ADD', n.math('MULTIPLY', a, .5), n.math('MULTIPLY', b, .5)), (.34, (.080, .032, .014)), (.52, (.140, .060, .027)), (.68, (.215, .102, .049))); col = n.mix(n.map(g, .55, .75, 0, .5), col, (.27, .150, .080)); up = n.map(n('SeparateXYZ', [n('NewGeometry').outputs['Normal']]).outputs[2], .955, .998); fr = n.math('MULTIPLY', n.math('MULTIPLY', n.map(n.math('ADD', n.math('MULTIPLY', a, .55), n.math('MULTIPLY', b, .45)), .44, .60), up), n.map(g, .30, .62, .25, 1.)); fr = n.math('MULTIPLY', n.math('MULTIPLY', fr, n.math('SUBTRACT', 1., path)), .50); col = n.mix(fr, col, (.70, .66, .62)); col = n.mix(n.math('MULTIPLY', path, .6), col, (.060, .024, .012))
    return n.out(n.bsdf(Base_Color=col, Roughness=.96, Specular_IOR_Level=.10, Sheen_Weight=.05, Sheen_Roughness=.5, Sheen_Tint=(.70, .50, .36, 1), Normal=n.bump(n.math('ADD', n.math('ADD', g, n.math('MULTIPLY', b, 1.6)), n.math('MULTIPLY', f, .35)), .8, .11)))
# ---------------------------------------------------------------- 새벽 하늘
SKY = ((0., (4.81, 3.15, 1.96)), (.10, (4.36, 3.24, 2.10)), (.27, (3.15, 3.33, 2.48)), (.50, (1.75, 2.94, 2.63)), (1., (1.05, 2.15, 2.45)))          # 고도(사인) -> 선형 빛. 화면에서 지평선 #F1E4D3, 위 #CFE3DF
def dawn(lit=.44):
    """하늘: 카메라에는 매끈한 새벽빛, 물체에는 그 빛의 lit 배가 사방에서 온다. 해 쪽은 따뜻하게 밝다. 노드 lit 의 3번 = 물체에 닿는 세기(t03 이 줄인다)"""
    w = bpy.context.scene.world; t = w.node_tree; t.nodes.clear(); n = K.N.__new__(K.N); n.m, n.t = None, t; o = t.nodes.new('ShaderNodeOutputWorld'); d = n('TexCoord').outputs['Generated']; z = n('SeparateXYZ', [d]).outputs[2]; col = n.ramp(z, *[(p, tuple(c / 5. for c in q)) for p, q in SKY]); dt = n('VectorMath', [d, tuple(sunv())]); dt.operation = 'DOT_PRODUCT'; dt = dt.outputs['Value']; ex = lambda k: n.math('EXPONENT', n.math('MULTIPLY', n.math('SUBTRACT', dt, 1.), k))
    col = n.mix(ex(26.), col, (.62, .27, .055), 'ADD'); col = n.mix(ex(7.), col, (.16, .060, .006), 'ADD'); lp = n('LightPath').outputs['Is Camera Ray']; b = n('Background', Color=col, Strength=n.map(lp, 0., 1., 5. * lit, 5.)); b.name = 'dawn'; b.inputs[1].links[0].from_node.name = 'lit'; t.links.new(b.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256; return n
# ---------------------------------------------------------------- 땅과 줄
ME = np.array([(118 - 640) / F * 15.6 - .585, 15.6 - .30, 0.]); MEZ = EYE - (560 - HOR) / F * 15.6 - .965                 # '나'가 서는 가루 언덕
LINE_PX = [(118, 616), (172, 622), (250, 640), (345, 662), (450, 674), (545, 668), (585, 650), (540, 633), (440, 621), (330, 611), (268, 600), (300, 590), (410, 586), (545, 590), (665, 600), (745, 615), (790, 632), (828, 645)]
def dune(x, y): return np.exp(-(((x - ME[0] + 1.2) / 7.2) ** 2 + ((y - ME[1] + 2.5) / np.where(y > ME[1] - 2.5, 9.5, 14.)) ** 2))
_c = {}
def ground(x, y, fine=True):
    if np.ndim(x) == 0: return float(ground(np.array([x]), np.array([y]), fine)[0])
    x, y = np.asarray(x, float), np.asarray(y, float); P = np.stack([x, y, 0 * x], -1); far = ss(30, 120, y); h = .30 * nz(P, .018) * (.35 + far) + .10 * nz(P, .06) + 5.5 * ss(170, 420, y) * (nz(P, .006, (3, 1, 0)) * .5 + .5) + 2.4 * ss(40, 75, x) * ss(20, 60, y)
    if 'amp' not in _c: _c['amp'] = 1.; m = ground(ME[0], ME[1], False); _c['amp'] = (MEZ - (m - dune(*ME[:2]))) / dune(*ME[:2])
    h = h + _c['amp'] * dune(x, y)
    for k in 'ABCV': s = spot(k); d = np.hypot((x - s[0]) / 1., (y - s[1] - 3.) / .8); h = h * (1 - np.exp(-(d / 11) ** 2) * .9) + 1.0 * np.exp(-(d / 6.0) ** 2) * (1 + .25 * nz(P, .25))
    if fine:
        w = nz(P, .05) * 2.2 + nz(P, .16) * .5; ph = (y * .92 + x * .38 + w * 1.6) * 2 * np.pi / 1.55; rp = (np.sin(ph) + .28 * np.sin(2 * ph + .9)); h = h + .075 * rp * (1 - ss(55, 110, y)) * (.45 + .55 * ss(-.8, .6, nz(P, .045, (2, 2, 0)))) * (1 - .84 * ss(11, 18, x)) + .018 * nz(P, .55) + .008 * nz(P, 1.7)
    return h
def line():
    """줄: 화면에서 그린 S 자를 땅으로 내린다. 앞사람과 0.85 m 간격. 돌려주는 값: 자리 (n,3), 바라보는 쪽"""
    q = np.array(LINE_PX, float); y = np.empty(len(q))
    for i, (px, py) in enumerate(q):                                # 시선과 땅이 만나는 곳
        s = np.linspace(9, 120, 3000); z = EYE - (py - HOR) / F * s; g = ground((px - 640) / F * s, s, False); hit = np.nonzero(z < g)[0]; y[i] = s[hit[0]] if len(hit) else 100.
    y[0] = ME[1] + .9; P = np.stack([(q[:, 0] - 640) / F * y, y], 1); from scipy.interpolate import CubicSpline
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; f = CubicSpline(u, P); t = np.linspace(0, u[-1], 4000); c = f(t); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = int(L[-1] / .85); rg = np.random.default_rng(2); s0 = L[np.argmax(c[:, 0] / c[:, 1] * F + 640 > 186)]; s = np.linspace(s0, L[-1], int((L[-1] - s0) / .85)); n = len(s); s = s + rg.normal(0, .13, n); p = np.stack([np.interp(s, L, c[:, i]) for i in (0, 1)], 1); d = np.stack([np.interp(s + .4, L, c[:, i]) - np.interp(s - .4, L, c[:, i]) for i in (0, 1)], 1); d /= np.linalg.norm(d, axis=1)[:, None]; p += np.stack([-d[:, 1], d[:, 0]], 1) * rg.normal(0, .16, n)[:, None]
    return np.c_[p, ground(p[:, 0], p[:, 1])], np.arctan2(-d[:, 0], d[:, 1]) + rg.normal(0, .30, n), c
def key(*fs): return hashlib.md5(''.join(inspect.getsource(f) if callable(f) else repr(f) for f in fs).encode()).hexdigest()
def make_ground(path):
    from scipy.spatial import cKDTree
    u = np.sinh(np.linspace(-1.6, 1.6, 1100)) / math.sinh(1.6) * 1.9; y = 5.5 * (430 / 5.5) ** np.linspace(0, 1, 760); Xg, Yg = u[None] * y[:, None], np.repeat(y[:, None], len(u), 1)
    def calc():
        d = cKDTree(path[::4]).query(np.stack([Xg, Yg], -1).reshape(-1, 2), distance_upper_bound=4.)[0].reshape(Xg.shape); near = np.exp(-(np.minimum(d, 9) / .95) ** 2); Z = ground(Xg, Yg); P = np.stack([Xg, Yg, 0 * Xg], -1); foot = np.minimum(nz(P, 1.5, (4, 4, 0)), .3); Z = Z + near * (-.085 + .050 * foot + .028 * nz(P, 3.2)) + .05 * np.exp(-((d - 1.45) / .5) ** 2) * (1 + .6 * nz(P, .8)); stain = np.max([np.exp(-((Xg - spot(k)[0]) / 6.5) ** 2 - ((Yg - spot(k)[1] - 1.5) / 5.) ** 2) for k in 'ABCV'], 0) * (.85 + .25 * nz(P, .5)); near = np.clip(np.maximum(near, stain), 0, 1); return dict(z=Z.astype('f4'), near=near.astype('f2'))       # 과자 발치에는 떨어진 코코아 가루가 짙게 쌓여 모래에 앉은 자리가 보인다
    A = store.arrays(HERE, 'ground', calc, key(ground, dune, make_ground, line, ME, MEZ, LINE_PX, SPOT)); nu, nv = len(u), len(y); i = np.arange(nv - 1)[:, None] * nu; j = np.arange(nu - 1)[None]; f = np.stack(np.broadcast_arrays(i + j, i + j + 1, i + nu + j + 1, i + nu + j), -1).reshape(-1, 4); return K.mesh('ground', np.stack([Xg, Yg, A['z']], -1).reshape(-1, 3), f, m_ground(), attrs=dict(path=A['near'].astype('f4').ravel()))
# ---------------------------------------------------------------- 두쫀쿠
def outline(P, n=180):
    q, _ = K.px(P); c = (q.max(0) + q.min(0)) / 2; a = np.arctan2(*(q - c).T[::-1]); r = np.hypot(*(q - c).T); b = ((a + np.pi) / (2 * np.pi) * n).astype(int) % n; return np.array([P[np.nonzero(b == i)[0][np.argmax(r[b == i])]] for i in range(n) if (b == i).any()])
def matrix(k, V):
    """화면에서 겉모습이 온전한 원이 되도록 놓는다: 넓은 렌즈가 늘리는 만큼 눌러 주고, 잰 원이 원하는 원에 겹칠 때까지 맞춘다"""
    x, r, turn = SPOT[k]; s = spot(k); D = s[1] * 1.10; v = np.array([(x - 640) / F * D, D, R - EYE]); M = np.eye(4); c0 = np.array([v[0], v[1], R]); cy = CIRCLE[1] if k == 'A' else None; sc = R; asp = 1.
    for it in range(7):
        w = c0 - [0, 0, EYE]; az = math.atan2(-w[0], w[1]); e = np.array([w[0], 0, w[2]]); m = np.linalg.norm(e); e /= max(m, 1e-6); S = np.eye(3) - (1 - asp) * np.outer(e, e); M[:3, :3] = S @ np.array(Matrix.Rotation(az - math.radians(turn), 3, 'Z')) * sc; M[:3, 3] = c0; P = V @ M[:3, :3].T + c0; O = outline(P); q = K.px(O)[0]; X, Y, r_, off = K.circle_fit(q); a = np.array([e[0], -e[2]]); pr = (q - [X, Y]) @ a; pt = (q - [X, Y]) @ np.array([-a[1], a[0]]); asp *= np.ptp(pt) / np.ptp(pr); sc *= r / r_; c0[0] += (x - X) / F * c0[1]
        if cy: c0[2] -= (cy - Y) / F * c0[1]
        else: c0[2] += -.20 - P[:, 2].min()
    print('  %s 원 %.0f %.0f %.0f 어긋남 %.1fpx 바닥 %.2f m' % (k, X, Y, r_, off, P[:, 2].min())); return M
def cookies(S):
    """맨 앞의 0(A)과 뒤의 0 둘(B, C)은 같은 과자를 돌려 놓은 것, 5 는 같은 속과 껍질로 빚은 숫자"""
    from shapely import contains_xy, prepare
    ms, mc, mt, mn = m_skin(), m_cream(), m_thread(), m_nut(); nm = [K.mesh(f'nut{i}', *C.worn(*C.nut(i), i), mn) for i in range(7)]; S['nuts'] = nm; S['mt'] = mt; made = []; out, inn = C.five()
    for o in nm: o.hide_render = True
    def calc():
        sh = C.shell(0); prepare(inn); f5 = C.Region(lambda x, z: contains_xy(inn, x.ravel(), z.ravel()).reshape(x.shape), (-.85, -1.05, .95, 1.05)); fs = C.five_skin(out); return dict(sv=sh[0].astype('f4'), sf=sh[1].astype('i4'), cut=sh[2]['cut'].astype('f2'), fv=fs[0], ff=fs[1], fc=fs[2].astype('f2'), **{'z_' + k: v for k, v in C.stuff(C.zero(0), 0).items()}, **{'v_' + k: v for k, v in C.stuff(f5, 3, 1.1, .004, 50).items()})
    G = store.arrays(HERE, 'cookie', calc, hashlib.md5((open(C.__file__).read() + inspect.getsource(cookies)).encode()).hexdigest()); sk = K.mesh('skin', G['sv'], G['sf'], ms, attrs=dict(cut=G['cut'].astype('f4')))
    fill = lambda p, name: [K.mesh(name + 'cream', G[p + 'cv'], G[p + 'cf'], mc, attrs=dict(hi=G[p + 'ch'])), K.mesh(name + 'threads', G[p + 'tv'], G[p + 'tf'], mt, attrs=dict(end=G[p + 'te'], toast=G[p + 'tt'], g=G[p + 'tg'], rd=G[p + 'tr'])), K.mesh(name + 'nuts', G[p + 'nv'], G[p + 'nf'], mn, attrs=dict(nq=G[p + 'nq']))]
    one = [sk, *fill('z_', '')]
    for k, roll in (('A', 0.), ('B', 2.1), ('C', 4.0)):
        c_, s_ = math.cos(roll), math.sin(roll); Rl = np.eye(4); Rl[:3, :3] = [[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]]; e = bpy.data.objects.new('zero' + k, None); K.link(e); M = matrix(k, G['sv'][::9] @ Rl[:3, :3].T); e.matrix_world = Matrix(M.tolist()); S['zero' + k] = e; RL = Matrix(Rl.tolist())
        for o in one: q = o if k == 'A' else bpy.data.objects.new(o.name + k, o.data); (k != 'A') and K.link(q); q.parent = e; q.matrix_local = RL; made.append(q)
    # 5: 같은 과자를 숫자 틀로 찍은 것. 같은 껍질, 같은 속, 같은 두께의 띠. 밑동은 모래에 조금 묻힌다
    e = bpy.data.objects.new('five', None); K.link(e); S['five'] = e; s = spot('V'); az = math.atan2(-s[0], s[1]); M = np.eye(4); M[:3, :3] = np.array(Matrix.Rotation(az - math.radians(SPOT['V'][2]), 3, 'Z')) * R; M[:3, 3] = [s[0], s[1], 1.012 * R - .9]; e.matrix_world = Matrix(M.tolist())
    o = K.mesh('five.skin', G['fv'], G['ff'], ms, attrs=dict(cut=G['fc'].astype('f4'))); o.parent = e; made.append(o)
    for o in fill('v_', 'five.'): o.parent = e; o.location.y = C.SP - .004; made.append(o)
    S['cookie'] = made
def crumbs(S):
    """발치에 떨어진 부스러기: 짧게 부서진 카다이프와 피스타치오 몇 알. 과자 바로 밑에 모여 있다"""
    rg = np.random.default_rng(12); P, r, t = [], [], []
    for k, n in (('A', 190), ('B', 40)):
        s = spot(k)
        for i in range(n):
            a = rg.uniform(-2.95, -1.15); d = 1.5 + abs(rg.normal(0, 3.2)); x, y = s[0] + d * math.cos(a) * 1.5, s[1] + d * math.sin(a) * .75 - 1.; L = rg.uniform(.10, .50) * (1. if d < 6 else .7); h = rg.uniform(0, 6.28); kap = rg.normal(0, 1.5); u = np.linspace(0, 1, 11); hh = h + kap * L * u; q = np.stack([x + L * np.cumsum(np.cos(hh)) / 11, y + L * np.cumsum(np.sin(hh)) / 11], 1); rr = rg.uniform(.045, .085); z = ground(q[:, 0], q[:, 1]) + rr * .6; P.append(np.c_[q, z]); r.append(rr); t.append(rg.uniform(.25, .95))
    P = np.array(P); v, f, e = C.tube(np.stack([P[..., 0], -P[..., 1], P[..., 2]], -1), np.repeat(np.array(r)[:, None], 11, 1)); o = K.mesh('fallen', v, f, S['mt'], attrs=dict(end=e, toast=C.along(np.array(t, 'f4'), 11), g=C.along(rg.uniform(0, .30, len(P)), 11), rd=C.along(rg.random(len(P)), 11))); S['fallen'] = o; S['bits'] = []
    dry = m_nut(True)
    for i in range(20): s = spot('AAB'[i % 3]); a = rg.uniform(-2.9, -1.1); d = 2. + abs(rg.normal(0, 4.)); x, y = s[0] + d * math.cos(a) * 1.5, s[1] + d * math.sin(a) * .7 - 1.; q = math.exp(rg.normal(-2.05, .30)); o = bpy.data.objects.new('bit', S['nuts'][i % 7].data); K.link(o); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = dry; o.location = (x, y, ground(x, y) + q * .45); o.scale = (q,) * 3; o.rotation_euler = rg.uniform(0, 6, 3); S['bits'].append(o)
def queue(S):
    P, face, c = line(); rg = np.random.default_rng(3); m = people.m_crowd(); kinds = []
    for i, k in enumerate((0, 1, 0, 4, 1, 0, 4, 0, 1, 0, 1, 4, 0, 0)): V, Fc, col, coat, _ = people._fan(np.random.default_rng(50 + i), k); o = people.mesh(f'line.{i}', V, Fc, m, None, dict(col=col, coat=coat)); o.hide_render = True; kinds.append(o)
    S['queue'] = []; S['line'] = (P, face, c); KD = (0, 1, 0, 4, 1, 0, 4, 0, 1, 0, 1, 4, 0, 0); S['phone'] = []
    for i in range(len(P)): j = int(rg.integers(len(kinds))); S['phone'].append(KD[j] == 4); o = bpy.data.objects.new('q', kinds[j].data); K.link(o); o.location = P[i]; o.rotation_euler = (rg.normal(0, .03), rg.normal(0, .03), face[i]); o.scale = (rg.normal(.985, .055),) * 3; S['queue'].append(o)
    return c
def linked(o, recv=None, block=None):
    """빛 하나를 이것들에게만 비추거나(recv), 이것들만 그림자를 만들게(block) 한다"""
    for a, L in (('receiver_collection', recv), ('blocker_collection', block)):
        if L is not None: g = bpy.data.collections.new(o.name + a[:4]); [g.objects.link(x) for x in L]; setattr(o.light_linking, a, g)
    return o
def build():
    S = {}; pose(S); dawn(); cookies(S); S['ground'] = make_ground(queue(S)); crumbs(S); S['me'] = store.cached(HERE, 'me-p02', lambda: people.me(page=2, power=70.)); place_me(S); lights(S); quick.quick(S); return S
def place_me(S, turn=-4.):
    """'나'를 가루 언덕에 세운다: 화면에서 해 쪽(오른쪽 안)을 보며 손으로 눈을 가린다. 등불은 왼손에 들려 FLAME 에 온다"""
    o = S['me']; x = ME[0] + .05; o.location = (x, ME[1], ground(x, ME[1], False)); o.rotation_euler[2] = math.radians(turn); bpy.context.view_layer.update(); q, _ = K.px((np.array(o.matrix_world) @ np.r_[np.array(o['lantern']), 1.])[None, :3]); print('  등불 자리 %.1f %.1f' % tuple(q[0]))
def lights(S):
    """해 하나(오른쪽 뒤에서 낮게, 긴 그림자)와 온 하늘의 부드러운 빛(dawn). 나머지는 자른 면을 맛있게 보여 주는 넓은 하늘 조각들"""
    for o in [o for o in bpy.context.scene.objects if o.type == 'LIGHT' and o.parent is None]: bpy.data.objects.remove(o)
    def sun(d, e, col, size, name): o = K.light('SUN', tuple(np.array(d) * 50), (0, 0, 0), e=e, col=col, size=size, name=name); o.visible_camera = False; return o
    warm = (1., .62, .30); men = [*S['queue'], *S['me'].children_recursive]; land = [S['ground'], S['fallen'], *S['bits']]
    S['back'] = sun(sunv(), 64., warm, 1.6, 'back'); S['back'].visible_camera = True; far = [o for k in ('zeroB', 'zeroC') for o in S[k].children if o.name.startswith('skin')]; g = bpy.data.collections.new('back.spare'); [g.objects.link(o) for o in far]; S['back'].light_linking.receiver_collection = g
    for c in g.collection_objects: c.light_linking.link_state = 'EXCLUDE'                       # 뒤의 두 0 은 옆구리가 하얗게 타지 않고 짙은 코코아로 남아 숫자의 윤곽을 긋는다
    bpy.context.scene.cycles.use_light_tree = False                       # 해가 여럿이라 빛 나무가 '뒤의 해' 를 거의 뽑지 않아 장면마다 밝기가 달라진다(0 의 옆구리, 줄 선 사람들). 고르게 뽑으면 늘 같다
    inn = [o for o in S['cookie'] if not o.name.startswith(('skin', 'five.skin'))]; S['key'] = linked(sun((-.62, -.46, .64), 9.2, (.96, 1., .88), 12., 'key'), recv=[o for o in S['cookie'] if o not in inn])
    m = np.array(S['zeroA'].matrix_world)[:3, :3]; nn = -m[:, 1] / np.linalg.norm(m[:, 1]); up = np.array([0, 0, 1.]); rt = np.cross(up, nn); graze = lambda el, az: nn * math.sin(math.radians(el)) + (up * math.cos(math.radians(az)) + rt * math.sin(math.radians(az))) * math.cos(math.radians(el))
    S['down'] = linked(sun(graze(21, -34), 12.5, (1., .95, .86), 3., 'down'), recv=inn); S['up'] = linked(sun(graze(18, 152), 4.6, (1., .80, .56), 6., 'up'), recv=inn)
    five = [o for o in S['cookie'] if o.name.startswith('five')]; S['fsun'] = linked(sun((.72, -.40, .52), 4., (1., .80, .52), 3., 'fsun'), recv=[o for o in five if o.name != 'five.skin'], block=five)                       # 5 의 속은 뒤의 0 둘과 같은 밝기로 읽힌다
    S['edge'] = linked(sun((.90, -.10, .42), 4.2, (1., .78, .54), 12., 'edge'), recv=list(S['cookie'])); S['halo'] = linked(sun((.42, .82, .40), 9., (1., .70, .40), 3., 'halo'), recv=men, block=men + land)
def pose(S, t=0.): K.camera(**CAM)
def rim(S):
    o = next(c for c in S['zeroA'].children if c.name.startswith('skin')); v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)[::7]; M = np.array(o.matrix_world); return outline(v @ M[:3, :3].T + M[:3, 3])
def air(rgb, Z, dist, height=None, base=0., amount=1., start=0., lift=1.):
    """찬 공기: 멀수록 지평선 빛으로 물든다. 하늘은 건드리지 않는다. 해 쪽은 더 밝고 따뜻하다"""
    h, w = Z.shape; W3 = K.where(Z); co = np.array(K.SC().camera.location, np.float32); D = W3 - co; ln = np.maximum(np.linalg.norm(D, axis=2), 1e-3); s = np.clip((D @ sunv().astype(np.float32)) / ln, -1, 1); d = np.maximum(ln - start, 0) / dist
    if height: zc = co[2] - base; zp = np.clip(W3[..., 2] - base, 0, 1e4); e = lambda q: np.exp(-np.clip(q, 0, 60 * height) / height); dz = zp - zc; d = d * np.where(np.abs(dz) > .01, (e(np.minimum(zc, zp)) - e(np.maximum(zc, zp))) * height / np.maximum(np.abs(dz), .01), e(zc))
    k = (amount * (1 - np.exp(-d)) * (Z < 9e4))[..., None].astype(np.float32); g = np.exp((s - 1) * 26.)[..., None] * np.array([3.1, 1.35, .28], np.float32) + np.exp((s - 1) * 7.)[..., None] * np.array([.80, .30, .03], np.float32); return rgb * (1 - k) + (np.array(SKY[0][1], np.float32) * lift + g) * k
def clear(S, Z, keep=.20):
    """뒤에 선 과자들(5, 0, 0)은 공기에 덜 바랜다: 멀어도 껍질이 짙게 남아 숫자가 바로 읽힌다"""
    W3 = K.where(Z); a = np.ones(Z.shape, np.float32)
    for k in ('zeroB', 'zeroC', 'five'): M = np.array(S[k].matrix_world); d = np.linalg.norm(W3 - M[:3, 3].astype(np.float32), axis=2); q = float(np.linalg.norm(M[:3, 2])); a = np.minimum(a, keep + (1 - keep) * ss(1.10 * q, 1.22 * q, d).astype(np.float32))
    return a
RIPE = dict(on=.96, col=(.76, 1.0, .18), lift=1.12, lo=.54, hi=.70, far=.07, warm=(1.08, .96, .76), edge=(.80, .88), front=-.15)
def ripe(S, rgb, Z):
    """속은 피스타치오다: 네 과자의 자른 면 안쪽에 있는 점만 골라, 크림은 초록으로 돌리고 볶은 면발은 황금빛으로 남긴다(둘이 갈라져 보여야 먹음직하다)"""
    if RIPE['on'] <= 0: return rgb
    W3 = K.where(Z); m = np.zeros(Z.shape, np.float32); lo = np.full(Z.shape, RIPE['lo'], np.float32)
    for k in ('zeroA', 'zeroB', 'zeroC', 'five'):
        if k not in S: continue
        I = np.linalg.inv(np.array(S[k].matrix_world)).astype(np.float32); q = W3 @ I[:3, :3].T + I[:3, 3]; d = np.hypot(q[..., 0], q[..., 2]); on = (1 - ss(*RIPE['edge'], d) if k != 'five' else 1 - ss(1.20, 1.26, np.maximum(np.abs(q[..., 0]), np.abs(q[..., 2])))) * (q[..., 1] < RIPE['front']) * (q[..., 1] > -.8); m = np.maximum(m, on); lo[on > 0] = RIPE['lo'] - (0. if k == 'zeroA' else RIPE['far'])
    r, g, b = (np.maximum(rgb[..., i], 1e-5) for i in range(3)); G = ss(0., RIPE['hi'] - RIPE['lo'], g / r - lo) * (m * (Z < 9e4) * RIPE['on']); Y = .2126 * r + .7152 * g + .0722 * b; c = np.array(RIPE['col'], np.float32); c = c / float(c @ np.array([.2126, .7152, .0722]))
    white = ss(.62, .90, b / g)[..., None]; to = Y[..., None] * (c * (1 - white) + white) * RIPE['lift']; T = (m * (Z < 9e4) * RIPE['on']) - G; w = np.array(RIPE['warm'], np.float32)
    return (rgb * (1 - G - T)[..., None] + to * G[..., None] + rgb * w * T[..., None]).astype(np.float32)
def post(S, L, t=0.):
    rgb, Z = ripe(S, L['rgb'].astype(np.float32), L['z']), L['z']; h, w = Z.shape; k = w / 1280; co = np.array(K.SC().camera.location, np.float32); rg = np.random.default_rng(4)
    rgb = air(rgb, Z, 1700., start=42., lift=.92, amount=clear(S, Z)); G = K.where(Z)[::4, ::4]; wisp = cv2.resize((.40 + .60 * ss(-.8, 1.1, nz(np.stack([np.arctan2(G[..., 0], G[..., 1]) * 7., np.log(np.hypot(G[..., 0], G[..., 1]).clip(5, 3000)) * 5., 0 * G[..., 0]], -1), 1.))).astype(np.float32), (w, h)); rgb = air(rgb, Z, 210., height=1.9, base=-.6, amount=wisp, start=44., lift=.90)                       # 먼 공기, 발목에 깔린 안개
    # 0 의 가장자리로 막 올라온 해: 드러난 만큼만 번진다
    q, zs = K.px((co + sunv() * 1000.)[None]); x, y = q[0]
    if zs[0] > 0 and -80 < x < 1360 and -80 < y < 800:
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((X + .5) / k - x, (Y + .5) / k - y); near = r < 15; vis = float((Z[near] > 9e4).mean()) if near.any() else 0.; rgb = rgb + (vis ** .5 * (np.exp(-r / 16)[..., None] * np.array([9., 5.4, 2.0], np.float32) + np.exp(-r / 70)[..., None] * np.array([1.6, .74, .17], np.float32))).astype(np.float32)
    # 해 쪽 가장자리에 뜬 고운 가루: 역광에 반짝인다(카메라가 다가가면 사라진다)
    if 'zeroA' in S:
        cA = np.array(S['zeroA'].matrix_world)[:3, 3]; d = cA - co; far = float(np.linalg.norm(d)) - R; d = np.array([d[0], d[1], 0.]) / np.hypot(d[0], d[1]); rt = np.array([d[1], -d[0], 0.]); n = 1500; a, b = np.radians(rg.uniform(-46, 84, n)), np.radians(rg.uniform(-14, 52, n) * (rg.random(n) < .55)); q = (rt * np.cos(b)[:, None] - d * np.sin(b)[:, None]) * np.cos(a)[:, None] + np.array([0, 0, 1.]) * np.sin(a)[:, None]; P = cA + q * (R * 1.012 + np.abs(rg.normal(0, .75, n)) * (b == 0) + .04)[:, None]; e = P - co; e /= np.linalg.norm(e, axis=1)[:, None]; g = ss(14, 26, far) * (.16 + 1.7 * np.exp((e @ sunv() - 1) * 90)) * np.where(b == 0, 1., .22) * rg.pareto(1.5, n).clip(.05, np.where(b == 0, 7, 1.2))
        if far > 14: K.sparks(rgb, Z, P.astype(np.float32), .018, (np.array([1., .74, .40]) * (g * 1.5)[:, None]).astype(np.float32), soft=.4)
    # 줄: 전화기 불빛과 하얀 입김
    Q, face, _ = S['line']; f = np.stack([-np.sin(face), np.cos(face)], 1); ph = np.array(S['phone']); K.sparks(rgb, Z, np.c_[Q[ph, :2] + f[ph] * .34, Q[ph, 2] + 1.42], .035, np.tile(np.array([.70, .86, 1.], np.float32) * 2.4, (ph.sum(), 1)), soft=.3)
    i = np.arange(0, len(Q), 2); m = 9; s_ = rg.random((len(i), m)); B = np.stack([Q[i, 0][:, None] + f[i, 0][:, None] * (.16 + .6 * s_), Q[i, 1][:, None] + f[i, 1][:, None] * (.16 + .6 * s_), Q[i, 2][:, None] + 1.60 + .42 * s_], -1).reshape(-1, 3); K.sparks(rgb, Z, B, .08 + .17 * s_.ravel(), (np.array([1., .90, .78]) * ((1 - s_.ravel()) * 1.15)[:, None]).astype(np.float32), soft=.4)
    # 등불: 밝은 새벽에도 따뜻하게 보이게 둘레에 번짐을 얹는다
    if 'me' in S and S['me'].get('lantern') is not None: P = np.array(S['me'].matrix_world) @ np.r_[np.array(S['me']['lantern']), 1.]; K.sparks(rgb, Z, np.repeat(P[None, :3], 3, 0), np.array([.10, .24, .60]), np.array([[1., .60, .22]], np.float32) * np.array([26., 26., 40.], np.float32)[:, None] * (15.6 / max(float(np.linalg.norm(P[:3] - co)), .5)) ** 2, soft=1.)
    return rgb
if __name__ == '__main__': K.page(globals())
