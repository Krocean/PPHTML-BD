"""12장(11월) ★ 수능 날 아침: 순찰차가 미끄러져 서고, 가방 멘 학생이 창에서 뛰어내려 닫히는 교문 틈으로 몸을 비틀어 쏙(가방이 끼었다가 뽁). 문이 철컹 닫힌 앞에서 만세.
처음부터 끝까지 경찰관은 앞 창으로 몸을 내밀고 두 손을 흔들며 응원하고, 문 안의 선생님은 닫히는 문을 붙들고 어서 오라고 손짓한다. 끝에 셋이 함께 만세.
카메라는 학교 안쪽. 문은 화면과 나란하고, 차는 문 너머, 학생은 우리 쪽으로 달려 나오며 커진다. 배경은 까맣게 비운다."""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, bpy
from shapely.geometry import Polygon, Point, box as Box
from shapely.ops import unary_union
from mathutils import Matrix
DUR = 3.; CUES = [(.05, 'siren'), (.12, 'skid'), (.44, 'leap'), (.74, 'step'), (1.00, 'step'), (1.34, 'squeeze'), (1.80, 'pop'), (2.24, 'clang'), (2.30, 'cheer')]
ease, keys = P.ease, P.keys; rad = math.radians
P.stage(wide=4.2, at=(0, 0, 1.03), pitch=5, size='wide', key=1.1, fill=1.8)
# ---------------------------------------------------------------- 물건
def rbox(name, half, r, mat, loc=(0, 0, 0), parent=None):
    """모서리가 둥근 상자"""
    V, F, o = [], [], 0; h = np.array(half, float); q = [np.unique(np.r_[-a, -a + .3 * r, -a + .65 * r, -a + r, a - r, a - .65 * r, a - .3 * r, a]) for a in h]
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3; u, v = np.meshgrid(q[i], q[j], indexing='ij'); m, n = u.shape; f = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
        for g in (1, -1): p = np.zeros((m * n, 3)); p[:, i] = u.ravel(); p[:, j] = v.ravel(); p[:, k] = g * h[k]; c = np.clip(p, -(h - r), h - r); d = p - c; p = c + r * d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); V.append(p); w = np.stack([f, f + n, f + n + 1, f + 1], 1) + o; F.append(w if g > 0 else w[:, ::-1]); o += m * n
    b = K.mesh(name, np.concatenate(V), np.concatenate(F), mat); b.location = loc; b.parent = parent; return b
def lathe(name, prof, mat, axis='y', n=40, loc=(0, 0, 0), parent=None):
    """(반지름, 높이) 를 돌린 것"""
    r, z = np.array(prof, float).T; t = np.arange(n) / n * 2 * np.pi; V = np.stack([r[:, None] * np.cos(t), r[:, None] * np.sin(t), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3); V = V[:, [0, 2, 1]] if axis == 'y' else V; i = (np.arange(len(r) - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(len(r) - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); o = K.mesh(name, V, np.stack([i, j, j + n, i + n], 1), mat); o.location = loc; o.parent = parent; return o
def slab(name, g, front, depth, bevel, mat, parent=None): o = K.shape(name, g, depth, bevel, 3, mat); o.location = (0, front + depth / 2, 0); o.parent = parent; return o
def empty(name): e = bpy.data.objects.new(name, None); K.link(e); return e
rnd = lambda g, r: g.buffer(-r).buffer(2 * r).buffer(-r)
# ---- 순찰차: 짧고 통통하게. +x 가 앞. 원점 = 바닥 가운데
CAR = empty('car'); W, WX, WR = .74, (-.90, .92), .35
white, blue, yel, glass, dark, chrome = P.clay('white', (.80, .83, .88), .35), P.clay('blue', (.03, .16, .85), .45), P.clay('yel', (.95, .68, .08), .5), P.clay('glass', (.06, .10, .17), .25), P.clay('dark', (.16, .17, .20), .7), P.clay('chrome', (.8, .82, .86), .35)
low = rnd(Polygon([(-1.52, .27), (-1.58, .60), (-1.52, .95), (-1.20, 1.02), (.62, 1.02), (1.28, .90), (1.52, .74), (1.56, .42), (1.50, .27)]), .07).difference(unary_union([Point(x, WR).buffer(WR + .06) for x in WX])); slab('body', low, -W, 2 * W, .10, white, CAR)
cab = rnd(Polygon([(-1.24, .90), (-.98, 1.50), (.22, 1.54), (.86, .90)]), .08); slab('cabin', cab, -W + .10, 2 * W - .2, .08, white, CAR)
win = rnd(cab.buffer(-.10).intersection(Box(-2, 1.02, 2, 2)), .03); [slab(f'win{i}', win.intersection(Box(a, 0, b, 3)), -W + .085, .05, .012, glass, CAR) for i, (a, b) in enumerate(((-2, -.42), (-.34, .30), (.36, 2)))]
slab('stripe', low.buffer(-.02).intersection(Box(-1.6, .60, 1.6, .80)), -W - .012, .05, .010, blue, CAR); slab('stripe2', low.buffer(-.02).intersection(Box(-1.6, .53, 1.6, .575)), -W - .012, .05, .010, yel, CAR)
rbox('lamp f', (.05, .10, .06), .04, P.clay('beam', (1., .92, .7), glow=2.2), (1.50, -W + .16, .70), CAR); rbox('bumper f', (.07, W + .02, .07), .05, dark, (1.52, 0, .36), CAR); rbox('bumper r', (.07, W + .02, .07), .05, dark, (-1.54, 0, .36), CAR)
WH = []
for x in WX:
    e = empty('wheel'); e.parent = CAR; e.location = (x, -W + .13, WR); lathe('tyre', [(.20, -.11), (WR - .05, -.12), (WR, -.07), (WR, .07), (WR - .05, .12), (.20, .11)], dark, parent=e); lathe('hub', [(.001, -.125), (.17, -.125), (.215, -.10), (.215, .0)], chrome, parent=e); lathe('nave', [(.001, -.150), (.07, -.146), (.085, -.12)], dark, parent=e); WH.append(e)
rbox('bar', (.56, .20, .035), .03, dark, (-.10, -.10, 1.57), CAR)
LAMP = []
for k, (x, col) in enumerate(((-.38, (1., .06, .04)), (.18, (.05, .24, 1.)))):
    m = P.clay(f'lamp{k}', col, .3, 1.); L = rbox(f'lamp{k}', (.245, .19, .105), .07, m, (x, -.10, 1.70), CAR); R = []
    for j, a in enumerate((-52, -18, 18, 52)):                                                              # 번쩍일 때 뻗는 짧은 빛살
        q = rbox(f'ray{k}{j}', (.026, .026, .13), .024, P.clay(f'ray{k}{j}', col, .3, 3.), (0, 0, 0), CAR); q.rotation_euler = (0, rad(a), 0); R.append((q, x, a))
    LAMP.append((L, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), R))
# ---- 교문: 네모 기둥 둘, 양쪽에서 미끄러져 오는 창살 문
stone, cap, iron = P.clay('stone', (.58, .34, .22), .8), P.clay('cap', (.78, .72, .62), .7), P.clay('iron', (.16, .62, .56), .40, .06); GX = 1.52
for g in (-1, 1): rbox('pillar', (.19, .19, .93), .06, stone, (g * (GX + .19), .02, .93)); rbox('cap', (.26, .26, .065), .03, cap, (g * (GX + .19), .02, 1.92)); lathe('ball', [(.001, .155), (.06, .145), (.115, .10), (.13, .03), (.115, -.04), (.07, -.08), (.06, -.12)], cap, 'z', 24, (g * (GX + .19), .02, 2.10)); rbox('foot', (.24, .24, .07), .03, cap, (g * (GX + .19), .02, .07))
LEAF = []; WL = 1.56
for g in (-1, 1):
    e = empty('leaf'); top = lambda u: 1.22 + .26 * u ** 1.6                                              # u: 바깥 0 -> 안쪽 1. 가운데로 갈수록 높다
    for i in range(8): u = i / 7; x = g * (WL * (1 - u) + .045 * u + 0.); h = top(u); r = .050 if i == 7 else .034; rbox('bar', (r, r, (h - .10) / 2), .02, iron, (x, 0, .10 + (h - .10) / 2), e); lathe('knob', [(.001, .10), (.035, .06), (.045, .02), (.03, -.02)], iron, 'z', 12, (x, 0, h + .02), e)
    u = np.linspace(0, 1, 24); xs = g * (WL * (1 - u) + .045 * u)
    for dz, fl in ((-.10, 0), (0, 1)):
        z = top(u) + dz if fl else top(u) - .20; q = np.concatenate([np.stack([xs, 0 * u, z], 1)]); V = np.concatenate([q + (0, -.024, -.024), q + (0, .024, -.024), q + (0, .024, .024), q + (0, -.024, .024)]); n = len(q); F = np.concatenate([np.stack([a * n + np.arange(n - 1), a * n + np.arange(1, n), b * n + np.arange(1, n), b * n + np.arange(n - 1)], 1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]); K.mesh('rail', V, F, iron).parent = e
    rbox('low', (WL / 2, .026, .035), .02, iron, (g * WL / 2, 0, .14), e); LEAF.append((e, g))
rbox('track', (2.4, .05, .018), .012, P.clay('track', (.20, .19, .18)), (0, 0, -.02))
# ---- 학생: 두툼한 노란 점퍼, 남색 바지, 빨간 가방
S = A.actor('woman', h=1.60, wear='jumper pants backpack', hair='ponytail', top=(1., .66, .10), bottom=(.16, .30, .72), shoes=(.96, .95, .92), bag=(.92, .10, .08), hair_col=(.20, .11, .08), trim=(1., .82, .34), glow=.14)
# ---- 경찰관: 파란 옷, 챙 있는 둥근 모자, 흰 장갑
O = A.actor('man', h=1.76, wear='shirt pants', hair='short', top=(.10, .34, .95), bottom=(.07, .13, .40), trim=(.95, .96, 1.), glow=.12); navy = P.clay('navy', (.05, .16, .62), .5, .10); gold = P.clay('gold', (1., .72, .16), .35, .2); wht = P.clay('glove', (.97, .97, .95), .6, .12)
CAP = empty('cap'); lathe('crown', [(.001, .108), (.110, .104), (.152, .088), (.158, .072), (.128, .040), (.122, .0), (.118, -.010), (.001, -.010)], navy, 'z', 36, parent=CAP); lathe('band', [(.124, .002), (.129, .004), (.131, .030), (.127, .034)], wht, 'z', 36, parent=CAP)
v = K.shape('visor', Point(0, 0).buffer(.128).intersection(Box(-.2, .035, .2, .2)).union(Polygon([(-.105, .05), (.105, .05), (.075, .185), (0, .205), (-.075, .185)])).buffer(.02).buffer(-.02), .016, .005, 3, navy); v.rotation_euler = (rad(-14), 0, 0); v.location = (0, .0, .004); v.parent = CAP; b = lathe('badge', [(.001, .014), (.020, .010), (.026, .0)], gold, 'y', 20, (0, .138, .062), CAP); b.scale = (1, -1, 1)
O.attach('head', CAP, loc=(0, .006, .116), rot=(-6, 0, 0))
for c in 'rl': g = K.mesh('glove', *A.ball((0, 0, 0), (.062, .046, .088)), wht); O.attach(f'open.{c}', g, loc=(0, 0, -.040)); g2 = K.mesh('glove', *A.ball((0, 0, 0), (.060, .056, .064)), wht); O.attach(f'fist.{c}', g2, loc=(0, 0, -.034))
# ---- 선생님: 아이보리 코트, 밤색 바지, 빨간 목도리
T = A.actor('man', h=1.74, wear='jumper pants scarf', hair='short', top=(.80, .69, .54), bottom=(.27, .34, .46), scarf=(.92, .10, .09), hair_col=(.12, .08, .07), trim=(.92, .84, .72), glow=.04)
# ---- 급히 설 때 이는 연기
PUFF = [(lathe(f'puff{i}', [(.001, 1), (.38, .92), (.71, .70), (.92, .38), (1., 0), (.92, -.38), (.71, -.70), (.38, -.92), (.001, -1)], P.clay('puff', (.62, .60, .58), .9), 'z', 20), i) for i in range(7)]
BACK = [(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), tuple(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value)[:3], q) for m, q in ((white, .55), (blue, .55), (yel, .55), (glass, .6), (dark, .55), (chrome, .55), (iron, .58), (stone, .7), (cap, .7))]
def fade(k):
    """만세 때 차와 문이 한 걸음 물러선다(어두워진다): 알갱이가 학생에게 모인다"""
    for n, c, q in BACK: f = 1 - (1 - q) * k; n.inputs['Base Color'].default_value = (c[0] * f, c[1] * f, c[2] * f, 1); n.inputs['Emission Color'].default_value = (c[0] * f, c[1] * f, c[2] * f, 1)
def solid():
    """K.shape 로 세운 도형을 그물로 바꾼다(빠른 그리개 --fast 는 그물만 안다)"""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [q for q in bpy.data.objects if q.type == 'CURVE']: n = bpy.data.objects.new(o.name + '.m', bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)); K.link(n); n.parent = o.parent; n.matrix_parent_inverse = o.matrix_parent_inverse; n.location, n.rotation_euler, n.scale = o.location, o.rotation_euler, o.scale; bpy.data.objects.remove(o)
solid()
CY, XC = 3.3, .46; RS, RO = -.66, .60; SILL = .22                                                                                        # 차가 선 깊이, 창턱에 걸터앉은 높이
def gap(t):
    """문틈의 반너비(m): 다가오다 납작해진 학생에게 걸렸다가, 선생님이 놓으면 쾅 닫히고 살짝 튕긴다"""
    m = .185
    if t < 1.42: return float(keys(t, (0, 1.30), (.45, 1.13), (1.30, .29), (1.42, m)))
    if t < 1.80: return m + .010 * math.sin(t * 60)
    if t < BANG: return float(m + .05 * ease(t, 1.80, 1.88)) * (1 - max(0, (t - 1.94) / (BANG - 1.94)) ** 2)
    return .095 * math.exp(-(t - BANG) * 5.5) * abs(math.sin((t - BANG) * 13.))
BANG = 2.24
def pose(t):
    # 차: 왼쪽에서 미끄러져 와 코를 박고 선다
    k = min(t / .46, 1); cx = XC - .56 * (1 - k) ** 2; brake = math.sin(min(t / .46, 1) * math.pi) * .055 + (.045 * math.exp(-(t - .46) * 7) * math.sin((t - .46) * 22) if t > .46 else 0); hop = .05 * math.exp(-max(t - .52, 0) * 9) * math.sin(max(t - .52, 0) * 26) if t > .52 else 0; CAR.location = (cx, CY, .0); CAR.rotation_euler = (hop * .6, brake, rad(2.)); [setattr(e, 'rotation_euler', (0, cx / WR, 0)) for e in WH]
    for q, (L, n, R) in enumerate(LAMP):
        w = .5 + .5 * math.cos((t * 4.2 - .5 * q) * 2 * math.pi); on = ease(w, .35, .65); n.inputs['Emission Strength'].default_value = .12 + 3.4 * on
        for r, x0, a in R: d = .30 + .16 * on; s = on; r.scale = (max(s, .001),) * 3; r.location = (x0 + d * math.sin(rad(a)) * 1.25, -.10, 1.72 + d * math.cos(rad(a)))
    for o, i in PUFF: u = np.clip((t - .06 - .045 * i) / .55, 0, 1); s = .001 + (.05 + .13 * u ** .6) * (u > 0) * (1 - ease(u, .45, 1.)); o.scale = (s * 1.2, s, s); o.location = (XC - .56 * (1 - min((.06 + .045 * i) / .46, 1)) ** 2 - 1.02 - .30 * u + .05 * math.sin(i * 2.4), CY - .85, .10 + .26 * u + .05 * math.cos(i * 4.))
    fade(ease(t, 2.00, 2.34)); g = gap(t); rattle = .022 * math.sin(t * 80) * math.exp(-(t - BANG) * 8) if t > BANG else 0; [setattr(e, 'location', (s * g, rattle * s, 0)) for e, s in LEAF]
    squash(t)
    # 학생
    helpers(t, cx, g); y0 = CY - W + .10; sx = cx + RS; x1 = -.10
    if t < .42:                                                                                             # 창턱에 걸터앉아 몸을 내밀고 손짓: 저기요!
        w = math.sin(t * 30); S.pose(at=(sx, y0, SILL), face=8, lean=(16 + 4 * brake * 10, 4), head=(-12, 0, 0), arms=dict(r=(150 + 10 * w, 26, 16 - 8 * w, 0), l=(40, 40, 60, 0)), hands='open', legs=(8, 8, 60, 0), ground=0)
    elif t < .74:                                                                                           # 훌쩍 뛰어내린다
        u = (t - .42) / .32; at = (np.array([XC + RS, y0, SILL]) * (1 - u) + np.array([x1, 1.80, 0.]) * u) + (0, 0, .52 * 4 * u * (1 - u) * (1 - .25 * u)); q = ease(u, 0, .45); d = ease(u, .62, 1.)
        S.pose(at=tuple(at), face=8, lean=(16 - 10 * q + 18 * d, 0), head=(-10, 0, 0), arms=dict(r=(150 + 20 * q - 95 * d, 26 + 26 * q, 16, 0), l=(40 + 120 * q - 130 * d, 40 + 14 * q, 40 - 20 * q, 0)), legs=dict(r=(62 * q + 8, 14, 60 + 30 * q - 62 * d, 0), l=(-6 + 26 * d, 14, 60 + 20 * q - 40 * d, -30)), ground=0, lag=(0, 0, .05 * (1 - 2 * u)))
    elif t < 1.30:                                                                                          # 문틈을 보고 달린다. 막판에 옆으로 비튼다
        u = (t - .74) / .56; S.act('run', t - .74, at=(x1 + .17 * ease(u), 1.80 - 1.62 * u, 0), face=8 * (1 - u) + 8 * u, v=None, speed=1.0, phase=.10, amp=1.) if u < .74 else thin(t, (x1 + .17 * ease(u), 1.80 - 1.62 * u, 0), ease(u, .74, 1.))
    elif t < 1.80:                                                                                          # 끼었다: 까치발, 만세한 채 버둥버둥
        u = (t - 1.30) / .5; thin(t, (.07 + .010 * math.sin(t * 55) * ease(u, .3, .5), .18 - .22 * ease(u, 0, .5) - .05 * ease(u, .8, 1), 0), 1., ease(u, .25, .45))
    else:                                                                                                   # 뽁! 튀어나와 웅크렸다가 두 팔 번쩍
        a = float(keys(t, (1.80, 0), (2.02, 1))); at = (.07 - .07 * a, -.09 - 1.10 * a, .20 * 4 * a * (1 - a) + .16 * max(0, math.sin(np.clip((t - 2.25) / .30, 0, 1) * math.pi))); c = float(keys(t, (1.80, 0), (1.92, .2), (2.06, 1), (2.19, 1), (2.30, -.10), (2.43, 0))); up = ease(t, 2.18, 2.32); f = float(keys(t, (1.80, 92), (2.05, 4), (2.2, 0))); b = math.sin((t - 2.52) * 9) * math.exp(-max(t - 2.52, 0) * 2.5) if t > 2.52 else 0
        S.pose(at=at, face=f, lean=(26 * max(c, 0) - 7 * up, 0), head=(6 * c - 12 * up, 0, 0), hip=(0, -.05 * max(c, 0), -.02 - .13 * max(c, 0) - .010 * b), arms=dict(r=(172 - 142 * ease(t, 1.82, 2.02) + 138 * up, 12 + 16 * up + 10 * c, 10 + 60 * c, 0), l=(172 - 142 * ease(t, 1.82, 2.02) + 138 * up, 12 + 16 * up + 10 * c, 10 + 60 * c, 0)), hands='fist' if t > 1.95 else 'open', feet=dict(r=(.060 + .035 * a, 0, .02 * (t < 1.95), 0), l=(-.060 - .035 * a, 0, 0, 0)), lag=(0, 0, .05 * (up - c) * (t < 2.5)))
def squash(t):
    """문틈에서 종잇장처럼 납작해졌다가, 빠지면 퐁 부풀고 제자리로"""
    a = float(keys(t, (1.16, 1.), (1.36, .68), (1.70, .60), (1.80, .62), (1.88, 1.26), (1.98, .90), (2.08, 1.05), (2.18, 1.))); b = a ** -.20; S.o.matrix_world = Matrix.Translation((.07, 0, 0)) @ Matrix.Diagonal((a, 1, b, 1)) @ Matrix.Translation((-.07, 0, 0))
def helpers(t, cx, g):
    # 경찰관: 앞 창으로 허리까지 내밀고 두 손을 크게 흔든다. 뽁 하는 순간 두 주먹을 번쩍
    w = math.sin(2 * math.pi * 2.3 * t + .6); d = abs(math.sin(math.pi * 2.3 * t + .3)); win = ease(t, 1.84, 1.98); pump = abs(math.sin((t - 1.84) * 9.5)) * win * math.exp(-max(t - 2.35, 0) * 1.6)
    O.pose(at=(cx + RO, CY - W + .16, .10 + .035 * d * (1 - win) + .06 * pump), face=-10, lean=(24 - 10 * win, 9 * w * (1 - win)), head=(-20, 8 * w * (1 - win), 8), arms=dict(r=(158 + 10 * win, 24 + 30 * w * (1 - win) + 10 * win, 14 + 14 * d * (1 - win) + 46 * pump, 0), l=(158 + 10 * win, 24 - 30 * w * (1 - win) + 10 * win, 14 + 14 * d * (1 - win) + 46 * pump, 0)), hands='fist' if win > .5 else 'open', legs=(-8, 4, 112, 0), ground=0)
    # 선생님: 왼쪽 문짝의 끝을 붙들고 어서 오라고 큰 손짓. 끼었을 때는 두 손으로 버틴다. 닫히면 두 팔 번쩍
    e = -g - .045; b = math.sin(2 * math.pi * 2.6 * t + 1.2); pull = ease(t, 1.24, 1.40) * (1 - ease(t, 1.80, 1.86)); up = ease(t, 2.20, 2.36); let = ease(t, 1.80, 1.92); a = float(keys(t, (1.80, 0), (2.05, 1))); q = .02 * math.sin(t * 47) * pull * ease(t, 1.42, 1.5); j = .10 * max(0, math.sin(np.clip((t - 2.28) / .30, 0, 1) * math.pi))
    if t < 1.86:
        x = e - .46 - .10 * pull; ph = (t * 1.05 / (.80 * T.h * .55)) % 1.; st = 1 - ease(t, 1.18, 1.32); T.act('walk', t * 1.25, at=(x, -.34, 0), face=84, amp=.55 * st + .02, lean=(6 - 34 * pull + 4 * b * st, 0), twist=0., yaw=0., head=(-8, 0, 14), arms=dict(r=(114 - 16 * b, 14, 62 - 56 * b, 0), l=(80, 8, 10, 0)), hip=(0, -.13 * pull, -.130 * pull), feet=dict(r=(.05, .06 * pull, 0, 0), l=(-.05, -.02 * pull, 0, 0)) if pull > .5 else None); T.hand('l', (e + q, -.035, 1.13), grip='fist')
        if pull > .02: h = np.array(T.get('hand.r')); T.hand('r', h * (1 - pull) + np.array([e + q, -.05, .98]) * pull, grip='fist' if pull > .6 else 'open')
    else: r = 1 - ease(t, 1.86, 2.05); T.pose(at=(-.755 - .33 * a, -.34 - .06 * a, j), face=84 - 66 * a, lean=(10 * r - 8 * up, 0), head=(-12 * up, 0, 0), hip=(0, 0, -.02 - .07 * (1 - r) * (1 - up)), arms=dict(r=(70 * r + 28 * (1 - r) * (1 - up) + 166 * up, 16 + 12 * up, 40 - 26 * up, 0), l=(70 * r + 28 * (1 - r) * (1 - up) + 166 * up, 16 + 12 * up, 40 - 26 * up, 0)), hands='fist')
def thin(t, at, w, kick=0.):
    """옆으로 돌아 배를 넣고 팔을 위로: 종잇장처럼"""
    s = math.sin(t * 34) * kick; S.pose(at=at, face=92 * w, lean=(-5 * w, 0), head=(-16 * w, 0, -46 * w), arms=dict(r=(172 * w + 20 * (1 - w), 6, 8 + 8 * s, 0), l=(176 * w + 20 * (1 - w), 4, 6 - 8 * s, 0)), hands='open', feet=dict(r=(.03, .05 * (1 - w) + .05 * max(s, 0), .10 * max(s, 0), -46 * w), l=(-.03, -.05 * (1 - w) + .05 * max(-s, 0), .10 * max(-s, 0), -46 * w)), hip=(0, .055 * w, .052 * w), toe=2.)
if __name__ == '__main__': P.write('c12-gate', DUR, pose, deep=4.4, only=[0, .2, .4, .56, .85, 1.1, 1.3, 1.6, 1.86, 2.1, 2.3, 2.95] if '--try' in sys.argv else None)
