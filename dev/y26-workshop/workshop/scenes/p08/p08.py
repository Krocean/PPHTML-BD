"""8장 「7월」: 잔디에 누워 올려다본 둥근 경기장. 구멍으로 쏟아지는 금빛 햇살과 종이 가루, 두 선수의 포옹."""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', os.path.dirname(os.path.abspath(__file__))]
import k26 as K, people, fig, wear, numpy as np, bpy, cv2, numba as nb
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng
CIRCLE = (640, 318, 218); FLAME = (979, 630); QUIET = [(40, 90, 360, 470), (920, 90, 1240, 470), (510, 160, 770, 370)]
LOOK = dict(ev=0., bloom=.10, thresh=1.2, bsize=1.2, vignette=.30, power=1.15, sat=1.12); START = dict(world=(.012, .013, .020), bounces=4, clamp=4.); PERIOD = None
# ---------------------------------------------------------------- 렌즈와 화면 <-> 월드
LENS, PITCH = 12., 50.; F = LENS / 36 * K.W; CAM = np.array([0, 0, .10]); _a = math.radians(PITCH); FW, UPV, RT = np.array([0, math.cos(_a), math.sin(_a)]), np.array([0, -math.sin(_a), math.cos(_a)]), np.array([1., 0, 0])
def ray(x, y): x, y = np.asarray(x, float)[..., None], np.asarray(y, float)[..., None]; return RT * (x - 640) / F + UPV * (360 - y) / F + FW
def onz(x, y, z): d = ray(x, y); return CAM + d * ((np.asarray(z, float) - CAM[2])[..., None] / np.maximum(d[..., 2:3], .02))
def circ(r, z, t):
    """화면에서 C 를 가운데로 하는 반지름 r(px) 원이 높이 z(m) 의 수평면에 놓이는 자리. t: 화면에서 시계 방향 각(0 = 오른쪽)"""
    r, z, t = np.broadcast_arrays(np.asarray(r, float), np.asarray(z, float), np.asarray(t, float)); v = r * np.sin(t); v = np.where(v > 330, 330 + 140 * (1 - np.exp(-(np.maximum(v, 330) - 330) / 140)), v); return onz(CIRCLE[0] + r * np.cos(t), CIRCLE[1] + v, z)
SUN = ray(262, -190)[()]; SUN = SUN / np.linalg.norm(SUN)       # 해: 화면 왼쪽 위 바깥. 빛은 오른쪽 아래로 비스듬히
ZH = 50.                                                        # 구멍의 높이(m)
NT = 60                                                         # 지붕살의 수 = 등의 수
LAMP_T = np.radians(-60.) + 2 * np.pi * (np.arange(NT) + .5) / NT - np.pi / NT   # 등 k 의 화면 각. k = 0 이 다이아몬드 반지 자리(오른쪽 위)
LVAR = rng(77).uniform(.72, 1.18, NT)
# ---------------------------------------------------------------- 그물 도우미
def strip(name, rings, mat, attrs=None, closed=True, smooth=True):
    """고리 여러 개(m, n, 3)를 이은 면"""
    R = np.asarray(rings); m, n = R.shape[:2]; f = people.grid_faces(n, m, closed); return K.mesh(name, R.reshape(-1, 3), f[:, ::-1], mat, smooth, attrs={k: np.asarray(v).reshape(-1) for k, v in (attrs or {}).items()})
def rods(name, A, B, r, mat, n=6):
    """막대 여러 개: A -> B"""
    A, B = np.asarray(A, float), np.asarray(B, float); T = B - A; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; h = np.where(np.abs(T[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); X = np.cross(T, h); X /= np.linalg.norm(X, axis=1)[:, None]; Y_ = np.cross(T, X); a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = np.broadcast_to(r, (len(A),))[:, None, None]
    c = r * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y_[:, None]); V = np.stack([A[:, None] + c, B[:, None] + c], 1).reshape(-1, 3); i = np.arange(n); f0 = np.stack([i, (i + 1) % n, (i + 1) % n + n, i + n], 1); return K.mesh(name, V, (np.arange(len(A))[:, None, None] * 2 * n + f0[None]).reshape(-1, 4), mat)
# ---------------------------------------------------------------- 재질
def m_steel():
    n = K.N('steel'); c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=1.3, Detail=6); return n.out(n.bsdf(Base_Color=n.mix(t.outputs[0], (.10, .095, .09), (.22, .21, .20)), Metallic=.7, Roughness=n.map(t.outputs[0], .3, .7, .35, .6)))
def m_membrane():
    """막 지붕: 위에서 햇빛을 받아 호박빛으로 비친다. 속성 u(살 사이 0..1), w(0 안 .. 1 밖), sun(해 쪽 밝기)"""
    n = K.N('membrane'); u = n('Attribute', attribute_name='u').outputs['Fac']; w = n('Attribute', attribute_name='w').outputs['Fac']; s = n('Attribute', attribute_name='sun').outputs['Fac']; c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=.16, Detail=6, Roughness=.6).outputs[0]; t2 = n('TexNoise', Vector=c, Scale=1.9, Detail=5).outputs[0]
    seam = n.math('GREATER_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('MULTIPLY', w, 7.)), .5)), .475); edge = n.map(n.math('ABSOLUTE', n.math('SUBTRACT', u, .5)), .30, .5, 1., .25)
    k = n.math('MULTIPLY', n.math('MULTIPLY', s, edge), n.math('MULTIPLY', n.map(t, .3, .7, .55, 1.25), n.map(t2, .3, .7, .85, 1.1))); k = n.math('MULTIPLY', k, n.math('SUBTRACT', 1., n.math('MULTIPLY', seam, .55)))
    m = n.out(n('AddShader', [n('Emission', Color=n.ramp(k, (0., (.55, .16, .035)), (.5, (1., .40, .11)), (1., (1., .60, .26))), Strength=n.math('MULTIPLY', k, .75)), n('BsdfDiffuse', Color=(.09, .07, .055))])); m.cycles.emission_sampling = 'NONE'; return m          # 빛의 목록에서 뺀다(빨라진다). 스스로 비치기는 그대로
def m_seat():
    n = K.N('terrace'); c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=.8, Detail=6); return n.out(n.bsdf(Base_Color=n.mix(t.outputs[0], (.030, .026, .028), (.075, .060, .058)), Roughness=.8))
def m_people():
    n = K.N('crowd'); return n.out(n.bsdf(Base_Color=n('Attribute', attribute_name='col').outputs['Color'], Roughness=.8))
# ---------------------------------------------------------------- 관중
def crowd_mesh(P, face, col, up, seed=0):
    """사람 N 명을 한 그물로: 몸통 상자, 여덟 면 머리, 든 팔. P 앉은 자리, face 보는 방향(수평), up 팔을 든 사람"""
    q = rng(seed); n = len(P); f = face / (np.linalg.norm(face, axis=1)[:, None] + 1e-9); r = np.stack([f[:, 1], -f[:, 0], 0 * f[:, 0]], 1); z = np.array([0, 0, 1.]); k = q.uniform(.92, 1.1, n)[:, None]; st = q.uniform(.75, 1.05, n)[:, None]
    def pt(a, b, c): return P + (r * a + f * b) * k + z * c * k
    ha = np.arange(6) * np.pi / 3; L = q.uniform(-.06, .06, n)[:, None]; tw = q.uniform(-.05, .05, n)[:, None]; body = [pt(math.cos(x) * w + tw * j, math.sin(x) * dd + lean, h_ * st) for j, (h_, w, dd, lean) in enumerate(((.0, .185, .15, 0), (.55, .165, .125, .02), (1.0, .215, .115, .03), (1.17, .085, .07, .03))) for x in ha]; hd = [pt(L, .05, 1.17 * st + .15) + (r * a + f * b_) * rr + z * c for c, rr, m_ in ((-.10, .055, 5), (.02, .098, 5), (.10, .075, 5)) for a, b_ in [(math.cos(x), math.sin(x)) for x in np.arange(m_) * 2 * np.pi / m_ + .3]] + [pt(L, .05, 1.17 * st + .15) + z * .145]
    V = np.stack(body + hd, 1); m = V.shape[1]; Q4 = [[6 * j + i, 6 * j + (i + 1) % 6, 6 * j + 6 + (i + 1) % 6, 6 * j + 6 + i] for j in range(3) for i in range(6)] + [[24 + 5 * j + i, 24 + 5 * j + (i + 1) % 5, 29 + 5 * j + (i + 1) % 5, 29 + 5 * j + i] for j in range(2) for i in range(5)]; tri = [[a, b_, c] for a, b_, c, d in Q4] + [[a, c, d] for a, b_, c, d in Q4] + [[34 + i, 34 + (i + 1) % 5, 39] for i in range(5)]; T3 = [(np.arange(n)[:, None, None] * m + np.array(tri)[None]).reshape(-1, 3)]
    skin = np.array([.30, .17, .11]) * q.uniform(.35, 1.2, (n, 1)); hair = np.array([.02, .015, .012]) * q.uniform(.5, 3., (n, 1)); C = np.concatenate([np.repeat(col[:, None], 24, 1), np.repeat(skin[:, None], 10, 1), np.repeat(hair[:, None], 6, 1)], 1); VV, CC = [V.reshape(-1, 3)], [C.reshape(-1, 3)]; o = n * m
    i = np.where(up)[0]; g = len(i)
    for s in (-1, 1):                                    # 든 팔: 삼각 기둥
        a = P[i] + (r[i] * s * .22) * k[i] + z * 1.22 * k[i] * st[i]; b = a + r[i] * (s * q.uniform(-.05, .30, (g, 1))) + f[i] * q.uniform(-.05, .25, (g, 1)) + z * q.uniform(.45, .66, (g, 1)); w = .045; X = np.stack([a + r[i] * w, a - r[i] * w * .5 + f[i] * w, a - r[i] * w * .5 - f[i] * w, b + r[i] * w, b - r[i] * w * .5 + f[i] * w, b - r[i] * w * .5 - f[i] * w], 1); t = np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5], [3, 4, 5]]); VV.append(X.reshape(-1, 3)); CC.append(np.repeat(skin[i][:, None], 6, 1).reshape(-1, 3)); T3.append((np.arange(g)[:, None, None] * 6 + t[None]).reshape(-1, 3) + o); o += g * 6
    return np.concatenate(VV), np.concatenate(T3), np.concatenate(CC)
# ---------------------------------------------------------------- 경기장
LITE = 0.                                                                          # 1: 두 사람 둘레만 고쳐 그릴 때(patch.py --set LITE=1). 그 네모 밖의 관중과 '나'를 짓지 않아 메모리가 절반이다. 색을 다시 입힐 때(plate.py --look)도 쓸 수 있다
TIERS = [(352, 43., 468, 28.0, 30), (492, 26.2, 760, 11., 32)]                     # (바깥 r px, 높이) -> (안쪽 r px, 높이), 줄 수
def stadium(S):
    n = 720; t = np.linspace(0, 2 * np.pi, n, endpoint=False); st, seat = m_steel(), m_seat(); one = np.ones(n)
    # 안쪽 강철 고리: 네 줄의 관과 사이의 엇댄 살
    tk = LAMP_T; tm = tk + np.pi / NT; ch = [(218 + .8, ZH - .0), (219.5, ZH + 3.2), (233, ZH - .4), (234, ZH + 3.0)]; big = np.linspace(0, 2 * np.pi, 480, endpoint=False)
    for r, z in ch: p = circ(r, z, big); rods('ring', p, np.roll(p, -1, 0), .26, st, 8)
    A, B = [], []; q = np.linspace(0, 2 * np.pi, NT * 3, endpoint=False) + tk[0]; dq = 2 * np.pi / (NT * 3)
    for i, j in ((0, 1), (1, 3), (0, 2), (2, 3)): A += [circ(*ch[i], q), circ(*ch[i], q)]; B += [circ(*ch[j], q), circ(*ch[j], q + dq)]
    rods('brace', np.concatenate(A), np.concatenate(B), .085, st)
    strip('ring.deck', [circ(221.5, ZH + .5, t), circ(231, ZH + .3, t)], K.plain('deck', (.03, .028, .027), .7))
    # 방사형 지붕살: 아래줄·윗줄·수직재
    A, B, rr = [], [], []; g = 9; w = np.linspace(0, 1, g); rl = 236 + (338 - 236) * w; zl = ZH - .5 - 5.0 * w - 1.6 * np.sin(np.pi * w)
    for k in range(g - 1): A.append(circ(rl[k], zl[k], tk)); B.append(circ(rl[k + 1], zl[k + 1], tk)); rr.append(np.full(NT, .20))
    zu = zl + 1.5 + 2.6 * np.sin(np.pi * w)
    for k in range(g - 1):
        A.append(circ(rl[k], zu[k], tk)); B.append(circ(rl[k + 1], zu[k + 1], tk)); rr.append(np.full(NT, .15)); A.append(circ(rl[k], zl[k], tk)); B.append(circ(rl[k + 1], zu[k + 1], tk)); rr.append(np.full(NT, .07)); A.append(circ(rl[k], zl[k], tk)); B.append(circ(rl[k], zu[k], tk)); rr.append(np.full(NT, .07))
    rods('truss', np.concatenate(A), np.concatenate(B), np.concatenate(rr), st)
    for w0 in (.33, .66): p = circ(236 + 102 * w0, ZH - .5 - 5 * w0 - 1.6 * math.sin(math.pi * w0) + 1.2, big); rods('purlin', p, np.roll(p, -1, 0), .09, st, 5)
    # 막: 살 사이마다 둥글게 부푼 천
    nu, nv = NT * 14, 22; tt = np.linspace(0, 2 * np.pi, nu, endpoint=False) + tk[0]; u = (np.arange(nu) % 14) / 14; w = np.linspace(0, 1, nv); R = np.stack([circ(235 + 106 * x, ZH + 3.6 - 4.6 * x + 1.5 * np.sin(np.pi * u) * (1 - .3 * x), tt) for x in w]); toward = np.cos(tt - math.atan2(-190 - 318, 262 - 640)); sun = np.stack([(.42 + .58 * np.clip(toward * .5 + .5, 0, 1) ** 1.6) * (1.15 * (1 - x) ** 1.5 + .05) for x in w])
    strip('membrane', R, m_membrane(), dict(u=np.tile(u, (nv, 1)), w=np.repeat(w[:, None], nu, 1), sun=sun)); strip('roof.edge', [circ(338, ZH - 5.8, t), circ(347, ZH - 3., t), circ(350, ZH - 2., t)], K.glow('roof edge', (.010, .007, .006), 1.))
    # 관중석: 계단, 난간 띠, 사람들
    PP, FC, UPP, CL = [], [], [], []; q = rng(4); pal = np.array([(.26, .24, .22), (.20, .030, .024), (.035, .04, .055), (.018, .017, .018), (.11, .14, .18), (.26, .16, .035), (.07, .066, .066)]); pr = np.array([.17, .15, .19, .27, .06, .04, .12])
    for ti, (r0, z0, r1, z1, rows) in enumerate(TIERS):
        rs = np.linspace(r0, r1, rows + 1); zs = np.linspace(z0, z1, rows + 1); G = []
        for j in range(rows): G += [circ(rs[j], zs[j], t), circ(rs[j] + (rs[j + 1] - rs[j]) * .55, zs[j], t)]
        G.append(circ(rs[-1], zs[-1], t)); strip(f'tier{ti}', G, seat, smooth=False)
        tf = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
        for j in range(rows):
            c = circ(rs[j] + (rs[j + 1] - rs[j]) * .25, zs[j], tf); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]; m = int(s[-1] / .56); x = (np.arange(m) + q.uniform(-.12, .12, m)) * s[-1] / m; a = np.interp(x, s, np.r_[tf, 2 * np.pi]); ais = np.abs((a * 44 / (2 * np.pi)) % 1 - .5) < .035; keep = (q.random(m) < .90) & ~ais; a = a[keep]; p = circ(rs[j] + (rs[j + 1] - rs[j]) * .25, zs[j], a); ctr = np.array([0, 45., 0]); fc = ctr - p; fc[:, 2] = 0; PP.append(p); FC.append(fc); UPP.append(q.random(len(p)) < .30); CL.append(pal[q.choice(len(pal), len(p), p=pr)] * q.uniform(.5, 1.2, (len(p), 1)))
    st_ = []
    for r0, z0, r1, z1, rows in TIERS:
        for j in range(1, rows, 2): st_.append(circ(r0 + (r1 - r0) * j / rows, z0 + (z1 - z0) * j / rows + .25, (np.arange(44) + .5) * 2 * np.pi / 44))
    S['stepP'] = np.concatenate(st_); PP, FC, UPP, CL = map(np.concatenate, (PP, FC, UPP, CL)); xy, dz = K.px(PP) if S.get('cam') else (None, None); V, Fc, C = crowd_mesh(PP, FC, CL, UPP, 3)
    if LITE: e = V - CAM; z_ = e @ FW; k = (z_ > 1) & (np.abs(F * (e @ RT) / np.maximum(z_, 1)) < 250) & (np.abs(360 - F * (e @ UPV) / np.maximum(z_, 1) - 520) < 150); Fc = Fc[k[Fc].all(1)]; u = np.unique(Fc); j = np.zeros(len(V), np.int64); j[u] = np.arange(len(u)); V, Fc, C = V[u], j[Fc], C[u]
    S['crowd'] = K.mesh('crowd', V, Fc, m_people(), True, attrs=dict(col=C)); S['seats'] = PP
    glow = K.glow('ribbon', (1., .46, .14), .16); glow.cycles.emission_sampling = 'NONE'
    for r, z, h in ((470.5, 27.6, .28), (346, 44.6, .12)): strip('ribbon', [circ(r, z, t), CAM + (circ(r, z, t) - CAM) * 1. - np.array([0, 0, h])], glow)
    strip('fascia', [circ(468, 28.9, t), circ(468, 28.9, t) - [0, 0, 1.9], circ(488, 25.9, t)], K.plain('fascia', (.035, .032, .032), .5))
    S['lampP'] = circ(227, ZH - .8, LAMP_T + np.pi / NT * 0); rods('lamp.box', S['lampP'] + [0, 0, .5], S['lampP'] + [0, 0, .1], .45, K.plain('lampbox', (.05, .05, .05), .4, .6), 10)
# ---------------------------------------------------------------- 앞에 선 사람들
def stand_at(o, x, y, dist, size=1., lean=.45, turn=0., roll=0.):
    """발이 화면 (x,y) 에, 카메라에서 dist(m). lean: 0 = 진짜 수직, 1 = 화면과 나란히 선다. turn: 제자리에서 도는 각(도), roll: 화면에서 기울이는 각(도, + 시계 방향)"""
    d = ray(x, y); d = d / np.linalg.norm(d); p = CAM + d * dist; up = (1 - lean) * np.array([0, 0, 1.]) + lean * UPV; a = math.radians(roll); up = up / np.linalg.norm(up); up = up * math.cos(a) + RT * math.sin(a); f = FW - (FW @ up) * up; f /= np.linalg.norm(f); r = np.cross(f, up); b = math.radians(turn); r, f = r * math.cos(b) + f * math.sin(b), f * math.cos(b) - r * math.sin(b)
    o.matrix_world = Matrix([[*(np.array([r[i], f[i], up[i]]) * size), p[i]] for i in range(3)] + [[0, 0, 0, 1]]); return p
def m_cloth(name, col):
    n = K.N(name); c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=7., Detail=5); w = n('TexNoise', Vector=c, Scale=300., Detail=1); b = n.bump(w.outputs[0], .2, .002, n.bump(t.outputs[0], .35, .03)); cc = n.mix(t.outputs[0], tuple(x * .75 for x in col), tuple(min(1, x * 1.15) for x in col)); return n.out(n('MixShader', [.07, n.bsdf(Base_Color=cc, Roughness=.62, Normal=b, Sheen_Weight=.3, Sheen_Roughness=.4), n('BsdfTranslucent', Color=cc, Normal=b)]))
def m_stripe(name, a, b, num=None):
    """세로줄 옷: 속성 st(-1..1)의 부호가 두 색을 가른다. 천의 결은 m_cloth 와 같다. num: 등번호의 (색, 테두리 색) - 속성 num 은 숫자의 가장자리까지의 거리(m)"""
    n = K.N(name); c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=7., Detail=5); w = n('TexNoise', Vector=c, Scale=300., Detail=1); bp = n.bump(w.outputs[0], .2, .002, n.bump(t.outputs[0], .35, .03)); cc = n.mix(n.map(n('Attribute', attribute_name='st').outputs['Fac'], -.10, .10, 0., 1.), a, b)
    if num: d = n('Attribute', attribute_name='num').outputs['Fac']; cc = n.mix(n.map(d, -.0078, -.0066, 0., 1.), cc, num[1]); cc = n.mix(n.map(d, -.0006, .0006, 0., 1.), cc, num[0])
    cc = n('MixRGB', blend_type='MULTIPLY', Fac=1., Color1=cc, Color2=n.mix(t.outputs[0], (.80, .80, .80), (1., 1., 1.))).outputs[0]; return n.out(n('MixShader', [.07, n.bsdf(Base_Color=cc, Roughness=.62, Normal=bp, Sheen_Weight=.3, Sheen_Roughness=.4), n('BsdfTranslucent', Color=cc, Normal=bp)]))
def m_hair(name='hair8', a=(.006, .004, .0035), b=(.020, .013, .010)):
    n = K.N(name); c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=210., Detail=3, Distortion=1.2); return n.out(n.bsdf(Base_Color=n.mix(t.outputs[0], a, b), Roughness=n.map(t.outputs[0], .3, .7, .50, .72), Normal=n.bump(t.outputs[0], .55, .004), Specular_IOR_Level=.35))
def m_sweat(col=(.24, .13, .08), name='sweat skin'):
    n = K.N(name); c = n.coord('Object'); t = n('TexNoise', Vector=c, Scale=60., Detail=4); return n.out(n.bsdf(Base_Color=col, Roughness=n.map(t.outputs[0], .3, .7, .40, .58), Normal=n.bump(t.outputs[0], .15, .003), Specular_IOR_Level=.38))
def players(S):
    """포옹한 두 사람(wear.py 가 만든 몸과, 천으로 셈해 입힌 옷). 옷은 한 겹이라 한 번 더 나누고 2 mm 두께를 준다"""
    par = people._empty('hug'); parts = wear.made(); mats = dict(jerseyY=m_stripe('jY', (.62, .012, .022), (.90, .56, .02)), shortsY=m_cloth('sY', (.012, .022, .085)), socksY=m_cloth('kY', (.36, .010, .018)), bootsY=K.plain('bY', (.016, .014, .013), .8, Specular_IOR_Level=0.), jerseyO=m_stripe('jO', (.17, .46, .80), (.88, .82, .70), ((.010, .010, .016), (.90, .82, .64))), shortsO=m_cloth('sO', (.80, .73, .61)), socksO=m_cloth('kO', (.80, .73, .61)), bootsO=K.plain('bO', (.016, .014, .013), .6, Specular_IOR_Level=.12), skinY=m_sweat((.082, .046, .031), 'skin Y'), skinO=m_sweat((.50, .30, .20), 'skin O'), hairY=m_hair(), hairO=m_hair('hair O', (.070, .036, .018), (.170, .090, .046))); S['hug'] = par
    for n, v, f, m, st in parts:
        o = people.mesh('hug.' + n, v, f, mats[m if m in mats else m + n[0]], par, None if st is None else dict(st=st) if st.ndim == 1 else dict(st=st[:, 0], num=st[:, 1]))
        if n.endswith(('jersey', 'shorts')): q = o.modifiers.new('fine', 'SUBSURF'); q.levels = q.render_levels = 1; q = o.modifiers.new('thick', 'SOLIDIFY'); q.thickness = .0022; q.offset = 0.
    flecks([(n, v, f, m) for n, v, f, m, _ in parts], par); locks(parts, par)
def m_lock(name, col):
    n = K.N(name); return n.out(n('MixShader', [.45, n.bsdf(Base_Color=col, Roughness=.42, Specular_IOR_Level=.5), n('BsdfTranslucent', Color=tuple(min(1., c * 2.2) for c in col))]))
def locks(parts, par):
    """머리카락 가닥: 형은 짧게 누운 갈색, 동생은 바싹 깎은 검은 곱슬. 뒷빛에 가장자리가 보송하게 빛난다"""
    for nm, v, f, m, _ in parts:
        if not nm.endswith('hair'): continue
        q = rng(31); O = nm[0] == 'O'; f = f[:, :3]; e = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); A = np.linalg.norm(e, axis=1); e = e / (A[:, None] + 1e-12); c = v[f].mean(1); mid = v.mean(0); e = e * np.sign((e * (c - mid)).sum(1).mean()); N = 5200 if O else 6400; i = q.choice(len(f), N, p=A / A.sum()); b = q.dirichlet((1, 1, 1), N); p = (v[f[i]] * b[:, :, None]).sum(1); d = e[i]
        if O:                                                      # 정수리에서 목덜미 쪽으로 눕는다
            J = wear.HEAD['O']; dn = -J[1][:, 2] * .8 - J[1][:, 1] * .5; fl = dn - (d @ dn)[:, None] * d; fl /= np.linalg.norm(fl, axis=1)[:, None] + 1e-9; u = fl * .85 + d * q.uniform(.18, .60, N)[:, None] + q.normal(0, .20, (N, 3)); l = q.uniform(.012, .024, N)[:, None]; s = np.linspace(0, 1, 5); P_ = (p - d * .002)[:, None] + (l * u)[:, None] * s[None, :, None] + (fl * l * .30 - d * l * .22)[:, None] * (s ** 2)[None, :, None]
        else:                                                      # 잘게 말린 곱슬
            a = np.cross(d, q.normal(0, 1, (N, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b_ = np.cross(d, a); s = np.linspace(0, 1, 9); ph = q.uniform(0, 6.28, N)[:, None] + s[None] * q.uniform(7., 11., N)[:, None]; r = q.uniform(.0016, .0030, N)[:, None] * np.minimum(s[None] * 4, 1); l = q.uniform(.0045, .0105, N)[:, None]; P_ = (p - d * .002)[:, None] + d[:, None] * (l * s[None])[..., None] + a[:, None] * (r * np.cos(ph))[..., None] + b_[:, None] * (r * np.sin(ph))[..., None]
        people.strands('hug.' + nm + '.locks', P_, .00034 if O else .00030, .00014 if O else .00020, m_lock('lock ' + nm[0], (.170, .088, .042) if O else (.012, .008, .006)), par)
def m_gold():
    n = K.N('gold paper'); return n.out(n('MixShader', [.35, n.bsdf(Base_Color=(1., .84, .46), Metallic=.6, Roughness=.34), n('BsdfTranslucent', Color=(1., .80, .42))]))
def flecks(parts, par, n=26, seed=6):
    """두 사람의 머리와 어깨에 내려앉은 금빛 종이 조각"""
    q = rng(seed); P_, N_ = [], []
    for nm, v, f, m in parts:
        if not nm.endswith('jersey'): continue
        f = f[:, :3]; e = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-12; c = v[f].mean(1); top = v[:, 2].max(); e = e * np.sign((e * (c - v.mean(0))).sum(1))[:, None]; i = np.where((e[:, 2] > .55) & (c[:, 2] > top - (.10 if nm.endswith('hair') else .13)))[0]; i = q.choice(i, 6, replace=False); P_.append(c[i]); N_.append(e[i])
    P_, N_ = np.concatenate(P_), np.concatenate(N_); a = q.normal(0, 1, P_.shape); a = np.cross(N_, a); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(N_, a); w, h = q.uniform(.008, .012, len(P_))[:, None], q.uniform(.020, .032, len(P_))[:, None]; V = np.stack([P_ + N_ * (.006 + .012 * abs(t)) + a * w * s + b * h * t for t in (-1, 0, 1) for s in (-1, 1)], 1); o = np.arange(len(P_))[:, None, None] * 6; people.mesh('hug.fleck', V.reshape(-1, 3), (o + np.array([[0, 1, 3, 2], [2, 3, 5, 4]])[None]).reshape(-1, 4), m_gold(), par)
HUGT = -24.                                                                        # 두 사람을 돌려 세우는 각: 형의 등(10)이 보이고, 동생의 빨간 옆모습과 감싼 팔이 함께 보인다
HUGX, HUGY, HUGS = 636, 688, .94                                                    # 두 사람 발 사이의 가운데(px)와 크기
SHOES = [((-.112, -.185), (-.30, 1.)), ((.112, -.250), (.10, 1.)), ((-.030, .230), (-.10, -1.)), ((.215, .130), (.42, -1.))]          # 신발 넷의 (복사뼈, 발끝 방향). wear.joints 의 A, T
def stand_hug(S, turn=HUGT): return stand_at(S['hug'], HUGX, HUGY, 3.05, HUGS, .55, turn=turn)
def hug_lights(S):
    """두 선수는 뒤의 밝은 하늘 앞에서 거의 검은 꼴로 선다: 구멍의 왼쪽·오른쪽·위에서 오는 뒷빛이 가장자리에만 금빛 테를 두르고, 앞빛은 옷 색과 등번호를 겨우 알아볼 만큼만"""
    c = CAM + ray(636, 575) * 2.55; L = lambda x, y, d, e, sz, nm, col=(1., .64, .30): K.light('AREA', tuple(CAM + ray(x, y) * d), tuple(c), e=e, col=col, size=sz, name=nm, cam=False)
    S['rimL'] = L(520, 330, 8.5, 2300, .9, 'rimL'); S['rimR'] = L(770, 340, 8.5, 2100, .9, 'rimR'); S['rimT'] = L(630, 130, 8.5, 700, 1.4, 'rimT'); S['kickL'] = L(500, 540, 8.0, 1250, .5, 'kickL', (1., .58, .22)); S['kickR'] = L(790, 540, 8.0, 1150, .5, 'kickR', (1., .58, .22))
    S['front'] = K.light('AREA', (-1.3, -1.2, 1.5), tuple(c), e=1.7, col=(1., .76, .52), size=1.8, name='front', cam=False)
    # 풀과 '나'가 받는 빛은 전 그대로 두고(turf*), 위의 빛은 두 사람에게만 닿는다
    A = lambda p, e, col, sz, nm: K.light('AREA', p, tuple(c), e=e, col=col, size=sz, name=nm, cam=False); S['turfs'] = [L(455, 345, 8.5, 2300, 1.2, 'turfL'), L(850, 380, 8.5, 1500, 1.4, 'turfR'), L(610, 130, 8.5, 1300, 1.4, 'turfT'), L(395, 560, 7.5, 420, .5, 'turfKL', (1., .56, .20)), L(885, 560, 7.5, 420, .5, 'turfKR', (1., .56, .20)), A((-1.2, -.6, .5), 1.0, (1., .70, .46), 1.4, 'turfF'), A((-3.0, .9, 2.2), 26., (.84, .93, 1.), 1.1, 'turfSL'), A((3.1, 1.2, 2.4), 13., (1., .94, .86), 1.1, 'turfSR')]
    pair = [o for o in bpy.data.objects if o.parent == S['hug'] and o.type in ('MESH', 'CURVES')]
    for nm, state, who in (('front only', 'INCLUDE', [S[k] for k in ('rimL', 'rimR', 'rimT', 'kickL', 'kickR', 'front')]), ('field only', 'EXCLUDE', S['turfs'])):
        q = bpy.data.collections.new(nm); [q.objects.link(o) for o in pair]
        for o in q.collection_objects: o.light_linking.link_state = state
        for o in who: o.light_linking.receiver_collection = q
def _on(x, y, d): r = ray(x, y); return CAM + r / np.linalg.norm(r) * d
HUGP, MEP = _on(HUGX, HUGY, 3.05), _on(961, 694, 8.4)
def turf_z(x, y):
    """잔디 둔덕의 높이: 두 선수의 발밑(3 m)에서 비스듬히 솟았다가 넘어가고, '나'가 선 데(8.4 m)에서 한 번 더 솟는다. 카메라에는 두 겹의 풀 언덕으로 보인다"""
    x, y = np.asarray(x, float), np.asarray(y, float); up = .45 * np.array([0, 0, 1.]) + .55 * UPV; s = -up[1] / up[2]; v = y - HUGP[1]; w = np.maximum(v - .36, 0); a = HUGP[2] + s * v - .80 * w * w; sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1)); a = a - .13 * sm((x - .95) / 1.3) + (.018 * np.sin(x * 2.3 + 1.) + .012 * np.sin(x * 5.1 + y * 2.)) * (1 - np.exp(-((x - HUGP[0]) ** 2 + v * v) / .60 ** 2)); v = y - MEP[1]; w = np.maximum(v - .25, 0); b = MEP[2] + .36 * v - .30 * w * w + .03 * np.sin(x * 1.1 + 2.); return np.maximum(a, b)
def m_blade():
    n = K.N('blade'); t = n('Attribute', attribute_name='t').outputs['Fac']; k = n('Attribute', attribute_name='tone').outputs['Fac']; c = n.mix(n.math('MULTIPLY', n.math('POWER', t, 1.3), n.map(k, 0., 1., .45, 1.)), (.0045, .0065, .0016), (.200, .185, .030)); return n.out(n('MixShader', [.55, n.bsdf(Base_Color=c, Roughness=.5, Specular_IOR_Level=.25), n('BsdfTranslucent', Color=c)]))
def turf(S, near=30000, far=9000, seed=12):
    """두 사람과 '나'가 딛고 선 잔디. 그물로 놓으므로 발이 풀에 묻히고 그늘이 진다"""
    q = rng(seed); depth = lambda x, y, z: y * FW[1] + (z - CAM[2]) * FW[2]
    def fan(xs, y):
        x = np.zeros_like(y)
        for _ in range(4): x = (xs - 640) / F * depth(x, y, turf_z(x, y))
        return x
    gx, gy = np.meshgrid(np.linspace(-80, 1360, 150), np.concatenate([np.linspace(2.2, 4.6, 46), np.linspace(4.8, 9., 34)])); X = fan(gx, gy); V = np.stack([X, gy, turf_z(X, gy) - .012], -1); people.mesh('soil', V.reshape(-1, 3), people.grid_faces(150, 80, False), K.plain('soil', (.006, .006, .003), .95)); o = bpy.data.objects.get('soil'); S['soil'] = o
    xs = np.concatenate([q.uniform(-60, 1340, near), q.uniform(700, 1340, far)]); y = np.concatenate([q.uniform(2.5, 3.98, near), q.uniform(6.1, 7.95, far)]); n = near + far; isn = np.arange(n) < near; x = fan(xs, y); base = np.stack([x, y, turf_z(x, y) - .010], 1); H = np.where(isn, np.clip(q.normal(.082, .024, n), .035, .16), np.clip(q.normal(.085, .025, n), .04, .16)); H = H * np.where(isn & (q.random(n) < .05), 1.6, 1.)
    S['feet'] = FEET()
    for c in S['feet'][:-1]: r = np.hypot((x - c[0]) / 1.25, y - c[1] + .03); H = H * (1 - .46 * np.exp(-(r / .115) ** 4))          # 신발 둘레와 앞쪽의 풀은 눌려 짧다(밑창은 풀에 묻힌다)
    r = np.hypot(x - S['feet'][-1][0], y - S['feet'][-1][1]); H = H * (1 - .55 * np.exp(-(r / .085) ** 2))
    s = np.linspace(0, 1, 6); a = q.uniform(0, 2 * np.pi, n); b = q.gamma(2., .22, n) * H; bend = np.stack([np.cos(a) * b + .012, np.sin(a) * b], 1); P = base[:, None] + np.stack([bend[:, :1] * s ** 1.9, bend[:, 1:] * s ** 1.9, H[:, None] * (s - .22 * np.minimum(b / H, 1.6)[:, None] * s ** 2)], -1); w = np.where(isn, q.uniform(.0016, .0030, n), .0045); a = q.uniform(-.9, .9, n); W_ = (w[:, None] * (1 - s ** 2.4 * .93))[..., None] * np.stack([np.cos(a), np.sin(a), 0 * a], 1)[:, None]; V = np.stack([P - W_, P + W_], 2).reshape(-1, 3); k = 6; f = np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(k - 1)]); tone = q.random(n) ** 1.2
    if LITE: i = np.where(np.abs(xs - 640) < 250)[0]; V = V.reshape(n, 2 * k, 3)[i].reshape(-1, 3); tone = tone[i]; n = len(i)
    Fq = (np.arange(n)[:, None, None] * 2 * k + f[None]).reshape(-1, 4); S['turf'] = people.mesh('turf', V, Fq, m_blade(), None, dict(t=np.tile(np.repeat(s, 2), n), tone=np.repeat(tone, 2 * k)))
def FEET():
    """두 선수의 신발 넷과 '나'가 닿는 자리(월드): 그 둘레의 풀은 눌려 짧다"""
    e = people._empty('_f'); stand_at(e, HUGX, HUGY, 3.05, HUGS, .55, turn=HUGT); M = np.array(e.matrix_world); w = lambda x, y: M[:3, :3] @ np.array([x, y, 0.]) + M[:3, 3]; R = [w(a[0] + d[0] * .06, a[1] + d[1] * .06) for a, d in SHOES]; bpy.data.objects.remove(e); return R + [MEP]
def grass(S, n=2600, seed=2):
    """코앞의 풀잎: 초점 밖에서 뒷빛을 받는다. 화면 아래 가장자리와 양쪽 구석에 걸친다"""
    q = rng(seed); D = .16 * (2.1 / .16) ** q.random(n) ** .72; xs = q.uniform(-1, 1, n) * 1.18; s = np.linspace(0, 1, 8); side_ = np.abs(xs); el = 8.7 + 4.8 * side_ ** 1.6 + q.normal(0, 2.0, n) + (q.random(n) < .10) * q.uniform(1, 6, n) * (.35 + side_); el = np.clip(el, 3, 27); hx = xs * 840. / F; dr = np.stack([hx, np.full(n, .60 + .55), 0 * hx], 1); dr /= np.linalg.norm(dr, axis=1)[:, None]; tip = CAM + dr * D[:, None]; top = CAM[2] + D * np.tan(np.radians(el)); H = .16 + .10 * D; bend = q.normal(0, .34, (n, 2)) * H[:, None]; base = np.stack([tip[:, 0] - bend[:, 0], tip[:, 1] - bend[:, 1], top - H], 1)
    P = base[:, None] + np.stack([bend[:, :1] * s ** 2.1, bend[:, 1:] * s ** 2.1, H[:, None] * s], -1); w = q.uniform(.0020, .0036, n) * (.8 + D); a = q.uniform(-.7, .7, n); side = np.stack([np.cos(a), np.sin(a), 0 * a], 1); W_ = (w[:, None] * (1 - s ** 2.2 * .97))[..., None] * side[:, None]; V = np.stack([P - W_, P + W_], 2).reshape(n, -1, 3); k = 8; f = np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(k - 1)]); Fq = (np.arange(n)[:, None, None] * 2 * k + f[None]).reshape(-1, 4)
    e = P - CAM; z_ = e @ FW; X_, Y_ = 640 + F * (e @ RT) / z_, 360 - F * (e @ UPV) / z_; bad = (Y_[:, -1] < 505) & (np.abs(X_[:, -1] - X_[:, 4]) > 1.1 * np.abs(Y_[:, -1] - Y_[:, 4])); V[bad] = V[bad][:, :1]          # 가로로 누워 어둠에 떠 보이는 잎은 뺀다
    S['blade'] = dict(V=V.astype('f4'), D=D, tone=q.random(n)); m = 110; i = q.choice(np.where(D > .82)[0], m, replace=False); j = q.integers(4, 7, m); P0 = P[i, j]; a = q.normal(0, 1, (m, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, q.normal(0, 1, (m, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; w_, h_ = .0058, .0165; S['fallen'] = dict(V=np.stack([P0 + a * w_ * x + b * h_ * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).astype('f4'), D=D[i], tone=q.random(m), n=np.cross(a, b))          # 풀 위에 떨어진 금빛 종이
def draw_grass(S, L, light=1.):
    """풀잎을 거리별 네 층으로 그려 흐리게 겹친다. 화면 아래쪽만 다룬다"""
    h, w = L.shape[:2]; k = w / K.W; b, c = S['blade'], S['fallen']; n, m = b['V'].shape[:2]; q, z = K.px(b['V'].reshape(-1, 3)); q = q.reshape(n, m, 2); z = z.reshape(n, m); q2, z2 = K.px(c['V'].reshape(-1, 3)); q2 = q2.reshape(-1, 4, 2); z2 = z2.reshape(-1, 4); ok = z.min(1) > .03; ed = np.quantile(b['D'], [.80, .50, .20]); lay = (b['D'][:, None] < ed[None]).sum(1); lay2 = (c['D'][:, None] < ed[None]).sum(1); ss = 2; y0 = int(np.clip(min(q[ok][..., 1].min() if ok.any() else 720, 720) - 40, 0, 719) * k) if ok.any() else h
    if y0 >= h - 2: return L
    H = h - y0; T = np.linspace(0, 1, m // 2 - 1); side_ = .34 + .66 * np.clip((q[:, -1, 0] - 250) / 700, 0, 1)
    for j in range(4):
        C = np.zeros((H * ss, w * ss, 4), np.float32); I = np.where((lay == j) & ok)[0]; I = I[np.argsort(-b['D'][I])]; Q = np.round((q[I] * k - [0, y0]) * ss * 16).astype(np.int32)
        for a, i in enumerate(I):
            tn = b['tone'][i]; g = side_[i] * light
            for s in range(m // 2 - 1): lit = T[s] ** 1.9 * (.10 + 1.15 * tn ** 1.6) * g; cv2.fillConvexPoly(C, Q[a, [2 * s, 2 * s + 1, 2 * s + 3, 2 * s + 2]], (.0020 * (.5 + tn) + .30 * lit, .0026 * (.5 + tn) + .175 * lit, .0010 + .016 * lit, 1.), cv2.LINE_8, 4)
        for i in np.where((lay2 == j) & (z2.min(1) > .03))[0]: f = (.10 + .95 * c['tone'][i] ** 1.8) * light; cv2.fillConvexPoly(C, np.round((q2[i] * k - [0, y0]) * ss * 16).astype(np.int32), (1.05 * f, .52 * f, .105 * f, 1.), cv2.LINE_8, 4)
        C = cv2.resize(C, (w, H), interpolation=cv2.INTER_AREA); C = cv2.GaussianBlur(C, (0, 0), (.45, 1.5, 4.0, 9.0)[j] * k + .3); L[y0:] = L[y0:] * (1 - C[..., 3:]) + C[..., :3]
    return L
# ---------------------------------------------------------------- 종이 가루
def confetti(S, n=5200, near=150, seed=8):
    """종이 가루의 자리·크기·도는 축. 뒤쪽 near 장은 렌즈 코앞에서 크게 흐려진다"""
    q = rng(seed); m = n * 2; d = np.concatenate([5. + 42 * q.random(m) ** .66, 1.7 + 5 * q.random(near * 3), .26 + 1.1 * q.random(near * 3) ** 1.3]); kind = np.r_[np.zeros(m, int), np.ones(near * 3, int), np.full(near * 3, 2)]; x = q.uniform(-120, 1400, len(d)); y = q.uniform(-200, 780, len(d)); c = np.hypot(x - CIRCLE[0], y - CIRCLE[1]); keep = np.ones(len(d))
    for u in QUIET[:2]: keep *= np.where((x > u[0]) & (x < u[2]) & (y > u[1]) & (y < u[3]), np.choose(kind, (.22, .10, .06)), 1)
    keep *= np.where(c < 205, np.choose(kind, (.30, .22, 0.)), 1) * np.where((abs(x - 636) < 150) & (y > 380), np.choose(kind, (.55, .12, 0.)), 1) * np.where((abs(x - 965) < 100) & (y > 520), np.choose(kind, (.5, .10, 0.)), 1) * np.where((x > 1090) & (y < 70), .1, 1) * np.where(kind == 2, .25 + .75 * np.clip((c - 330) / 260, 0, 1), 1)
    i = np.where(q.random(len(d)) < keep)[0]; i = np.concatenate([i[kind[i] == 0][:n], i[kind[i] == 1][:near], i[kind[i] == 2][:near // 3]]); d, x, y = d[i], x[i], y[i]; n = len(i); P = CAM + ray(x, y) * d[:, None]; S['conf'] = dict(P=P, w=q.uniform(.016, .025, n) * np.where(d > 6, 1.35, 1), h=q.uniform(.040, .066, n) * np.where(d > 6, 1.35, 1), ax=q.normal(0, 1, (n, 3)), sp=q.uniform(1.5, 6., n), ph=q.uniform(0, 6.28, n), v=np.stack([q.normal(.10, .18, n), q.normal(0, .18, n), -q.uniform(.6, 1.3, n)], 1), tone=q.random(n))
@nb.njit(cache=True, fastmath=True)
def _quads(img, zb, X, Y, Z, ux, uy, vx, vy, blur, col, curl):
    """기울어진 네모 조각들: 가운데(X,Y)와 두 반변(u, v) px, 흐림 px. 뒤에서 앞으로 덮어 그린다"""
    h, w = zb.shape
    for i in range(len(X)):
        a, b, c, d = ux[i], vx[i], uy[i], vy[i]; D = a * d - b * c; b0 = blur[i]
        lu = math.sqrt(a * a + c * c) + 1e-6; lv = math.sqrt(b * b + d * d) + 1e-6
        if abs(D) < .02 * lu * lv + 1e-5:                       # 옆으로 선 조각: 아주 얇게
            s = .02 * lu * lv + 1e-5; D = s if D >= 0 else -s
        ia, ib, ic, id_ = d / D, -b / D, -c / D, a / D; gs = math.sqrt(ia * ia + ib * ib) * b0; gt = math.sqrt(ic * ic + id_ * id_) * b0; ex = abs(a) + abs(b) + b0 * 1.6 + 1; ey = abs(c) + abs(d) + b0 * 1.6 + 1
        if X[i] < -ex or Y[i] < -ey or X[i] > w + ex or Y[i] > h + ey: continue
        for v in range(max(0, int(Y[i] - ey)), min(h, int(Y[i] + ey) + 2)):
            for u in range(max(0, int(X[i] - ex)), min(w, int(X[i] + ex) + 2)):
                if zb[v, u] < Z[i]: continue
                dx, dy = u + .5 - X[i], v + .5 - Y[i]; s = ia * dx + ib * dy; t = ic * dx + id_ * dy
                A = min(max((s + 1) / (2 * gs) + .5, 0.), 1.) - min(max((s - 1) / (2 * gs) + .5, 0.), 1.); B = min(max((t + 1) / (2 * gt) + .5, 0.), 1.) - min(max((t - 1) / (2 * gt) + .5, 0.), 1.); k = A * B
                if k <= 0: continue
                m = 1. + curl[i] * t
                for j in range(3): img[v, u, j] = img[v, u, j] * (1 - k) + col[i, j] * k * m
def draw_confetti(S, L, Z, t=0., amount=1.):
    c = S['conf']; n = int(len(c['w']) * amount); h, w = Z.shape; k = w / K.W; P = c['P'][-n:] + c['v'][-n:] * t; ax = c['ax'][-n:] / np.linalg.norm(c['ax'][-n:], axis=1)[:, None]; an = (c['ph'][-n:] + c['sp'][-n:] * t)[:, None]; e = np.where(np.abs(ax[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); X0 = np.cross(ax, e); X0 /= np.linalg.norm(X0, axis=1)[:, None]; Y0 = np.cross(ax, X0); U = ax * .35 + X0 * np.cos(an) + Y0 * np.sin(an); U /= np.linalg.norm(U, axis=1)[:, None]; Vv = np.cross(ax, U); Vv /= np.linalg.norm(Vv, axis=1)[:, None]; N_ = np.cross(U, Vv)
    cw, chh = c['w'][-n:, None], c['h'][-n:, None]; q, z = K.px(P); qu, _ = K.px(P + U * cw); qv, _ = K.px(P + Vv * chh); cam = K.SC().camera; C0 = np.array(cam.matrix_world.translation); view = C0 - P; view /= np.linalg.norm(view, axis=1)[:, None]
    lit = sunlit(S, P); ns = N_ @ SUN; nv = (N_ * view).sum(1); same = ns * nv > 0; H = SUN + view; H /= np.linalg.norm(H, axis=1)[:, None]; spec = np.abs((N_ * H).sum(1)) ** 40; up = np.abs(N_ @ np.array([0, .50, .866])); tn = c['tone'][-n:, None]
    gold = np.where(tn < .80, [[1., .50, .105]], np.where(tn < .95, [[1., .78, .46]], [[.80, .13, .05]])); amb = gold * (.05 + .30 * up[:, None] ** 2); dif = gold * (np.abs(ns) * np.where(same, 3.2, 2.2))[:, None] * lit[:, None]; sp = np.array([[1., .72, .34]]) * (spec * 30)[:, None] * lit[:, None]; col = amb + dif + sp
    foc = 7.; coc = np.abs(1 / np.maximum(z, .05) - 1 / foc) * 5.2 + .55 / k; o = np.argsort(-z); o = o[(z[o] > .08)]; f = lambda a: (a[o] * k).astype(np.float32)
    _quads(L, Z.astype(np.float32), f(q[:, 0]), f(q[:, 1]), z[o].astype(np.float32), f((qu - q)[:, 0]), f((qu - q)[:, 1]), f((qv - q)[:, 0]), f((qv - q)[:, 1]), f(coc), col[o].astype(np.float32), (c['tone'][-n:][o] * 1.1 - .5).astype(np.float32)); return L
# ---------------------------------------------------------------- 햇살: 구멍을 지나온 빛이 먼지에 비친다
def hole_uv(P):
    """점 P 에서 해 쪽으로 간 빛이 구멍의 높이에서 만나는 자리 -> 구멍 안의 (u, v) (|.|<1 이면 구멍 안)"""
    k = (ZH - P[..., 2]) / SUN[2]; Q = P + SUN * k[..., None]; t = np.linspace(0, 2 * np.pi, 64, endpoint=False); E = circ(217, ZH, t); c = (E.max(0) + E.min(0)) / 2; h = (E.max(0) - E.min(0)) / 2; return (Q[..., 0] - c[0]) / h[0], (Q[..., 1] - c[1]) / h[1]
def sunlit(S, P):
    """점 P 에 닿는 햇살의 세기(갈라진 빛줄기까지)"""
    u, v = hole_uv(P); A = S['streak']; n = A.shape[0]; return cv2.remap(A, ((u + 1) / 2 * n).astype(np.float32).reshape(-1, 1), ((v + 1) / 2 * n).astype(np.float32).reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).ravel() * (P[:, 2] < ZH)
BEAMS = [(48., 2.6, .75), (55.5, 3.4, 1.25), (63.5, 1.6, .55), (69., 2.8, 1.15), (77., 2.0, .70), (83.5, 3.2, 1.05), (92., 1.8, .50)]           # (각, 폭, 세기)
def streaks():
    """구름과 지붕이 빛을 여러 갈래로 가른다: 구멍 위의 빛 지도 (512x512, u v -1..1)"""
    q = rng(12); n = 512; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1; t = np.linspace(0, 2 * np.pi, 64, endpoint=False); E = circ(217, ZH, t); c = (E.max(0) + E.min(0)) / 2; hf = (E.max(0) - E.min(0)) / 2; Q0 = CAM + SUN * ((ZH - CAM[2]) / SUN[2]); an = np.degrees(np.arctan2(c[1] + y * hf[1] - Q0[1], c[0] + x * hf[0] - Q0[0])); a = np.full((n, n), .10, np.float32)
    for m, w, k in BEAMS: a += k * np.exp(-np.abs((an - m) / w) ** 2.2)
    g = sum(w * (lambda z: z / z.std())(cv2.GaussianBlur(q.standard_normal((n, n)).astype(np.float32), (0, 0), s)) for s, w in ((46, .6), (16, .35), (5, .15))); return (np.clip(a * (1 + .30 * g), 0, 2.4) * np.clip((1 - np.hypot(x, y)) * 16, 0, 1)).astype(np.float32)
def shafts(S, ZZ, t=0.):
    """카메라에서 깊이 Z 까지 가는 길에 햇살이 비친 공기의 양. ZZ: 깊이 그림의 목록 -> 같은 수의 (h,w)"""
    h, w = ZZ[0].shape; hh, ww = max(h // 4, 90), max(w // 4, 160); N = 44; far = 150.; s = np.arange(N) / N; ed = np.r_[s ** 1.6, 1.] * far; dz = np.diff(ed); zc = ed[1:] - dz / 2; y, x = np.mgrid[0:hh, 0:ww]; cam = K.SC().camera; M = np.array(cam.matrix_world); f = cam.data.lens / 36 * ww; d = np.stack([(x + .5 - ww / 2) / f + cam.data.shift_x * 36 / cam.data.lens, -(y + .5 - hh / 2) / f + cam.data.shift_y * 36 / cam.data.lens, -np.ones_like(x, float)], -1) @ M[:3, :3].T; ln = np.linalg.norm(d, axis=-1); ph = (1 + .3 - 2 * .55 * np.clip(d @ SUN / ln, -1, 1)) ** -1.5 * .55; A = S['streak']; n = A.shape[0]; at = np.zeros(((N + 1) * (hh + 2), ww), np.float32); cum = np.zeros((hh, ww), np.float32)
    for i in range(N):
        P = M[:3, 3] + d * zc[i]; u, v = hole_uv(P); g = cv2.remap(A, ((u + 1) / 2 * n).astype(np.float32), ((v + 1) / 2 * n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); g *= (P[..., 2] < ZH) * np.exp(-np.clip(P[..., 2], 0, 60) / 60.); cum = cum + (g * ph * dz[i] * ln * np.exp(-zc[i] * ln / 120.)).astype(np.float32); o = (i + 1) * (hh + 2); at[o:o + hh + 2] = np.vstack([cum[:1], cum, cum[-1:]])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = (xx + .5) * ww / w - .5; v = np.clip((yy + .5) * hh / h - .5, -.5, hh - .5) + 1; R = []
    for Z in ZZ: z = np.clip(Z, 0, far * .9999); a = (z / far) ** (1 / 1.6) * N; i = np.minimum(a.astype(int), N - 1); fr = ((z - ed[i]) / dz[i]).astype(np.float32); rd = lambda j: cv2.remap(at, u, (v + j * (hh + 2)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); R.append(rd(i) * (1 - fr) + rd(i + 1) * fr)
    return R
SKN = 1024
def clouds8():
    """노을 구름의 지도: (두께, 해를 받은 밝기, 가장자리의 은테). 해는 지도의 -x, +y 쪽"""
    q = rng(23); fx = np.fft.fftfreq(SKN)[None] * SKN; fy = np.fft.fftfreq(SKN)[:, None] * SKN
    def fbm(beta, lo=1., an=1.): r = np.hypot(fx * an, fy); a = np.where(r >= lo, np.maximum(r, 1e-3) ** -beta, 0); n = np.fft.ifft2(np.fft.fft2(q.standard_normal((SKN, SKN))) * a).real; return (n / n.std()).astype(np.float32)
    y, x = np.mgrid[0:SKN, 0:SKN].astype(np.float32); w1, w2 = fbm(2.1, 2), fbm(2.1, 2); wr = lambda a, k: cv2.remap(a, x + w1 * k, y + w2 * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    big = wr(fbm(1.75, 2., 1.9), 26.); puff = wr(fbm(1.30, 9., 1.4), 14.); h = big + .36 * puff + .20; d = np.clip(h / 1.75, 0, 1); d = d * d * (3 - 2 * d); lit = np.zeros_like(d); W_ = 0.
    for k, g in ((3, 1.), (7, .9), (14, .7), (26, .5), (44, .35)): lit += g * np.roll(d, (int(k * .55), int(k * .83)), (0, 1)); W_ += g                # 해 쪽에 겹친 두께
    lit = np.exp(-2.6 * lit / W_); rimc = np.exp(-((cv2.GaussianBlur(d, (0, 0), 2.5) - .24) / .20) ** 2); return np.stack([d, lit, rimc], -1).astype(np.float32)
def sky(S, Z, t=0.):
    """구멍으로 보이는 늦은 오후의 하늘 (h,w,3): 가운데가 밝고 테두리로 갈수록 깊다. 노을 구름이 천천히 흐른다"""
    if 'clmap' not in S: S['clmap'] = clouds8()
    h, w = Z.shape; k = w / K.W; D = K.where(np.ones_like(Z)) - np.array(K.SC().camera.location); D /= np.linalg.norm(D, axis=-1, keepdims=True); a = np.degrees(np.arccos(np.clip(D @ SUN, -1, 1))); dz = np.maximum(D[..., 2], .12); u = D[..., 0] / dz; v = D[..., 1] / dz; mp = lambda s, o: cv2.remap(S['clmap'], (((u * .86 + v * .30) * s + .012 * t + o) * SKN % SKN).astype(np.float32), (((-v * .86 + u * .30) * s + o * 1.7 + .5) * SKN % SKN).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); C = mp(.40, .13)
    q, _ = K.px(circ(218, ZH, np.linspace(0, 2 * np.pi, 48, endpoint=False))); c0 = q.mean(0); r0 = np.hypot(*(q - c0).T).mean(); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); R = np.hypot((xx + .5) / k - c0[0] + 26, (yy + .5) / k - c0[1] + 34) / r0
    g = np.exp(-(R / .60) ** 2)[..., None]; e = np.clip((R - .30) / .80, 0, 1)[..., None]; side = np.exp(-np.clip(a - 30, 0, 200) / 22.)[..., None]          # 가운데의 빛, 테두리의 깊이, 해 쪽
    air = np.array([.40, .185, .062]) * (1 - e) + np.array([.074, .044, .070]) * e + g * np.array([1.28, .68, .215]) + side * np.array([.78, .29, .040]); d, lit, rm = C[..., :1], C[..., 1:2], C[..., 2:]
    sun_ = np.array([1.75, .82, .235]) * (.24 + .95 * g + .70 * side); shade = np.array([.215, .082, .072]) * (.45 + 1.25 * g + .45 * side); cl = shade * (1 - lit) + sun_ * lit; k_ = .92 * d; out = air * (1 - k_) + cl * k_ + rm * lit * np.array([1.2, .62, .22]) * (.05 + .30 * g + .20 * side); out = out.astype(np.float32) * S['skyk']; return S['over'](out, xx, yy, k) if S.get('over') else out
# ---------------------------------------------------------------- 장면
def build():
    S = dict(cam=None, lamp=np.ones(NT), skyk=1., confetti=0., shaft=1., phones=1., grass=1.); K.SC().render.film_transparent = True; stadium(S); players(S); turf(S); grass(S); S['streak'] = streaks()
    S['me'] = people._empty('me') if LITE else people.me(page=8, power=9.); confetti(S); q = rng(21); i = q.choice(len(S['seats']), 2600, replace=False); S['phoneP'] = S['seats'][i] + [0, 0, 1.45]; S['phoneA'] = q.lognormal(0, .7, 2600); S['phonePh'] = q.uniform(0, 6.28, 2600)
    # 빛: 구멍의 하늘(면), 해, 두 선수의 테두리 빛
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False); e = circ(214, ZH + 1.2, t); o = K.mesh('skylight', np.vstack([e, e.mean(0)[None]]), [[i, (i + 1) % 96, 96] for i in range(96)], K.glow('skylight', (1., .62, .30), 3.2), False); o.visible_camera = False; S['skylight'] = o
    S['sun'] = K.light('SUN', (0, 0, 0), tuple(-SUN), e=9., col=(1., .66, .34), size=1.2, name='sun'); hug_lights(S); return S
def pose(S, t=0.):
    K.camera(tuple(CAM), tuple(CAM + FW), lens=LENS); stand_hug(S); stand_at(S['me'], 961, 694, 8.4, 1.0, .60, roll=5.)
def turf_mask(S, Z):
    """(둔덕의 풀이 보이는 자리 0/1, 풀에 곱할 밝기): 두 사람 둘레와 햇살이 드는 오른쪽은 밝고 바깥으로 갈수록 어둡다. 발밑에는 그늘"""
    P = K.where(np.minimum(Z, 9.)); x, y, z = P[..., 0], P[..., 1], P[..., 2]; m = (Z < 9.) & (y > 1.6); h = np.zeros(Z.shape, np.float32); h[m] = np.abs(z[m] - turf_z(x[m], y[m])); m = m & (h < .19); g = np.ones(Z.shape, np.float32)
    if m.any():
        r = x[m] / y[m]; q = .26 + .74 * np.exp(-((r - .16) / np.where(r < .16, .50, .72)) ** 2)
        for c in S['feet']: d = np.hypot(x[m] - c[0], (y[m] - c[1]) * .8); q = q * (1 - .80 * np.exp(-(d / .135) ** 2))          # 신발에 닿은 그늘
        f = np.mean(S['feet'][:-1], 0); al = f[1] - y[m]; ac = x[m] - f[0] - .10 * al; q = q * (1 - .82 * np.exp(-(ac / (.24 + .20 * np.maximum(al, 0))) ** 2) * np.clip((al + .22) / .30, 0, 1) * np.exp(-np.maximum(al, 0) / 1.5))          # 뒤에서 오는 빛: 두 사람의 그림자가 이쪽으로 길게 눕는다
        g[m] = 1 - (1 - q) * np.clip((.17 - h[m]) / .10, 0, 1)
    return m.astype(np.float32), cv2.GaussianBlur(g, (0, 0), max(.6, 1.2 * Z.shape[1] / K.W))
def rim(S): return circ(218, ZH, np.linspace(0, 6.28, 60))
def mend(L, R, k):
    """관중석 앞줄의 가는 틈으로 새는 하늘은 어둠 속의 깨진 점선처럼 보인다: 그 자리의 빛과 깊이를 둘레의 것으로 메운다"""
    a = L['a']; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2); bg = np.pad((a < .5).astype(np.uint8), 24, mode='edge'); op = cv2.dilate(cv2.morphologyEx(bg, cv2.MORPH_OPEN, el(max(3, round(5 * k)))), el(max(1, round(2 * k))))[24:-24, 24:-24]; c = ((op == 0) & (R > 255) & (a < .985)).astype(np.uint8)
    if not c.any(): return L
    v = (cv2.dilate(c, np.ones((3, 3), np.uint8)) == 0).astype(np.float32); m = cv2.blur(1 - v, (3, 3)); left = m > 0; rgb, z, zc = L['rgb'].copy(), L['z'].copy(), np.minimum(L['z'], 400.).astype(np.float32); n = max(5, round(7 * k)) | 1
    for _ in range(4):                                           # 좁은 창으로 못 닿는 넓은 틈은 창을 넓혀 가며 메운다
        s = cv2.blur(v, (n, n)); i = left & (s > .02); left &= ~i; w = s[i]; u = m[i]; f = cv2.blur(L['rgb'] * v[..., None], (n, n))[i] / w[:, None]; rgb[i] += (f - rgb[i]) * u[:, None]; f = cv2.blur(zc * v, (n, n))[i] / w; z[i] = np.where(u > .3, f, z[i]); n = 2 * n + 1
        if not left.any(): break
    return dict(L, rgb=rgb, z=z, a=np.where(m > 0, a * (1 - m) + m, a).astype(np.float32))
def post(S, L, t=0.):
    h, w = L['z'].shape; k = w / K.W; cx, cy, r0 = K.circle_fit(K.px(rim(S))[0])[:3]; q0 = 218. / r0; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); R = np.hypot((xx + .5) / k - cx, (yy + .5) / k - cy) * q0; r0 = 218.; L = mend(L, R, min(k / q0, 4.)); Z = L['z']; a = np.clip(L['a'], 0, 1)[..., None]; bg = L['a'] < .5; sk = sky(S, Z, t)
    far = np.maximum(np.clip((Z - 9.6) / .8, 0, 1), np.clip(Z - 4.5, 0, 1) * np.clip((R - 560) / 60, 0, 1)) * ~bg; far = cv2.GaussianBlur(far.astype(np.float32), (0, 0), .75)          # 먼 어둠과 가까운 사람이 한 점에 섞인 가장자리: 몫도 섞어야 톱니가 없다
    nr = K.blur((Z < 9).astype(np.float32), .75 * max(k, .75)); nr = np.clip((nr - .5) * 1.3 + .5, 0, 1); Zf = np.where(Z < 9, 55., Z); burn = .007 + .993 * np.exp(-(np.maximum(R - r0 - 14, 0) / 118.) ** 1.25); lat = np.clip(np.abs((xx + .5) / k - cx) / 640., 0, 1); burn = burn * (1 - .30 * lat); tf, tl = turf_mask(S, Z); dk = 1 - far * (1 - burn); j = max(3, int(round(3.5 * k)) | 1); near_ = cv2.blur(tf, (j, j)); g = np.clip(near_ * j * j * .8, 0, 1); dk = dk * (1 - g) + cv2.blur(dk.astype(np.float32), (j, j)) * g; nr = nr * (1 - g) + cv2.blur(nr.astype(np.float32), (j, j)) * g          # 풀 끝은 한 점에 풀과 먼 관중석이 섞여 있다: 어둡게 하는 몫도 섞어야 톱니가 없다
    rgb = L['rgb'] * np.asarray(S.get('gain', 1.), np.float32) * (dk * tl)[..., None]; cool = (far * np.clip((R - r0 - 60) / 200, 0, 1))[..., None]; rgb = rgb * (1 - cool * np.array([.40, .22, -.55], np.float32))     # 구멍에서 멀수록 어둠에 잠긴다
    hz = cv2.GaussianBlur((1 - np.exp(-np.where(bg, 0, Z) / 300.)).astype(np.float32), (0, 0), .75) * (.22 + .78 * burn); rgb = rgb * (1 - hz[..., None]) + hz[..., None] * np.array([.17, .080, .030]) * np.asarray(S.get('gain', 1.), np.float32); rgb = (rgb + (1 - a) * sk).astype(np.float32); Zh = np.where(bg, 1e5, Z)
    x, z = K.px(S['phoneP']); q_ = np.zeros(len(x), bool)
    for q in QUIET[:2]: q_ |= (x[:, 0] > q[0] - 30) & (x[:, 0] < q[2] + 30) & (x[:, 1] > q[1] - 40) & (x[:, 1] < q[3] + 25)
    tw = .72 + .28 * np.sin(S['phonePh'] + 5 * t); K.sparks(rgb, Zh, S['phoneP'], .09, np.array([[1., .88, .70]]) * (S['phoneA'] * tw * np.where(q_, .03, 1.) * 1.5 * S['phones'])[:, None], soft=1.5)
    x, z = K.px(S['stepP']); q_ = np.zeros(len(x), bool)
    for q in QUIET[:2]: q_ |= (x[:, 0] > q[0] - 20) & (x[:, 0] < q[2] + 20) & (x[:, 1] > q[1] - 20) & (x[:, 1] < q[3] + 20)
    K.sparks(rgb, Zh, S['stepP'], .05, np.array([[1., .52, .20]]) * np.where(q_, .16, .60)[:, None] * S['phones'], soft=2.5)
    tg = np.roll(S['lampP'], -1, 0) - np.roll(S['lampP'], 1, 0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    for o in (-1., 0., 1.): K.sparks(rgb, Zh, S['lampP'] + tg * o * .95, .17, np.array([[1., .76, .45]]) * (S['lamp'] * 15. * LVAR)[:, None], soft=3.); K.sparks(rgb, np.where(Zh < 9, Zh, 1e5).astype(np.float32), S['lampP'], 2.2, np.array([[1., .56, .22]]) * (S['lamp'] * 30. * LVAR)[:, None], soft=3.)
    vp = K.px(np.array(K.SC().camera.location) + SUN * 1000)[0][0]; rgb += K.rays(((1 - a) * sk).astype(np.float32), vp, amount=.34, length=.55, decay=.97, n=40, tint=(1., .62, .28)) * (1 - .8 * (1 - a) * (R < r0)[..., None]) * (1 - .90 * nr)[..., None]
    s1, s0 = shafts(S, [np.where(bg, 150., Zf), np.minimum(Z, 9.)], t); s1 = s1 * (1 - g) + cv2.blur(s1.astype(np.float32), (j, j)) * g; rgb += ((s1 * np.where(bg, .35 * S.get('skyair', 1.), 1.) * (1 - nr) + s0 * nr * .30) * .0185 * S['shaft'])[..., None] * np.array([1., .60, .24], np.float32); rgb = rgb.astype(np.float32)
    if S['confetti']: draw_confetti(S, rgb, Zh, t, S['confetti'])
    return draw_grass(S, rgb, float(np.mean(S.get('gain', 1.)))) if S['grass'] else rgb
if __name__ == '__main__': K.page(globals())
