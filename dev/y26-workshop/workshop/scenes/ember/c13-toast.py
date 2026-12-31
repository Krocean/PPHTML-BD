"""13장(12월) ★ 토스트 달인의 눈으로: 두 손이 철판 위 식빵 넷을 타다닥 뒤집고, 소스를 긋고, 덮어 싸서 옆으로 쓱. 뒤에서는 접시가 탑처럼 쌓여 휘청. 끝에 엄지 척.
철판 너머에는 줄무늬 천막 끝과 줄 선 손님 셋. 위에서는 주문 쪽지가 하나씩 톡톡 꽂힌다. 맨 앞 손님이 토스트를 받아 한 입 베어 문다. 철판에는 벌써 다음 식빵이 떨어진다.
카메라 = 일하는 이의 눈(위에서 비스듬히 내려다본다). 두 손은 화면 아래에서 들어온다."""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, bpy
from shapely.geometry import Polygon, Point, box as Box
from shapely.ops import unary_union
from mathutils import Matrix
FL_ = [.40, .54, .67, .81]                                                                                   # 네 장을 뒤집는 때
DUR = 2.8; CUES = [(.05, 'sizzle')] + [(t, 'flip') for t in FL_] + [(1.14, 'squirt'), (1.52, 'fold'), (1.70, 'wrap'), (1.84, 'swish')] + [(round(.30 + .155 * i, 2), 'plate') for i in range(10)] + [(round(.12 + .29 * i, 2), 'paper') for i in range(7)] + [(2.14, 'bite')] + [(round(2.20 + .07 * i, 2), 'drop') for i in range(4)] + [(2.30, 'thumb')]
ease, keys = P.ease, P.keys; rad = math.radians; nz = lambda v: np.asarray(v, float) / np.linalg.norm(v)
P.stage(wide=1.22, at=(0, 0, .19), pitch=38, size='wide', key=1.25, rim=.9, fill=2.2)
# ---------------------------------------------------------------- 그물 만들기
def tube(J, R, X=(1, 0, 0), n=12, N=16):
    """꺾인 선 J 를 부드럽게 따라가는 관(양끝은 둥글다). 점 수가 늘 같다"""
    J, R = np.asarray(J, float), np.asarray(R, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))] + np.arange(len(J)) * 1e-9; d = np.linspace(0, s[-1], 61); Q = np.stack([np.interp(d, s, J[:, i]) for i in range(3)], 1); r = np.interp(d, s, R); w = np.hanning(15); w /= w.sum()
    pad = lambda q: np.concatenate([2 * q[:1] - q[7:0:-1], q, 2 * q[-1:] - q[-2:-9:-1]]); Q = np.stack([np.convolve(pad(Q)[:, i], w, 'valid') for i in range(3)], 1); i = np.linspace(0, 60, N).round().astype(int); C, r = Q[i], r[i]; T = np.gradient(Q, axis=0)[i]; T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    a = np.radians([78, 52, 24]); C0 = C[0] - T[0] * (r[0] * np.sin(a))[:, None]; C1 = C[-1] + T[-1] * (r[-1] * np.sin(a[::-1]))[:, None]; C = np.concatenate([C0, C, C1]); r = np.concatenate([r[0] * np.cos(a), r, r[-1] * np.cos(a[::-1])]); T = np.concatenate([T[:1].repeat(3, 0), T, T[-1:].repeat(3, 0)])
    U = np.asarray(X, float) - T * (T @ np.asarray(X, float))[:, None]; U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-9); return A._rings(C, r, r, n, U, np.cross(T, U)), A._faces(len(C), n)
def rbox(name, half, r, mat, loc=(0, 0, 0), parent=None):
    V, F, o = [], [], 0; h = np.array(half, float); q = [np.unique(np.r_[-a, -a + .3 * r, -a + .65 * r, -a + r, a - r, a - .65 * r, a - .3 * r, a]) for a in h]
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3; u, v = np.meshgrid(q[i], q[j], indexing='ij'); m, n = u.shape; f = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
        for g in (1, -1): p = np.zeros((m * n, 3)); p[:, i] = u.ravel(); p[:, j] = v.ravel(); p[:, k] = g * h[k]; c = np.clip(p, -(h - r), h - r); d = p - c; p = c + r * d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); V.append(p); w = np.stack([f, f + n, f + n + 1, f + 1], 1) + o; F.append(w if g > 0 else w[:, ::-1]); o += m * n
    b = K.mesh(name, np.concatenate(V), np.concatenate(F), mat); b.location = loc; b.parent = parent; return b
def lathe(name, prof, mat, n=48, loc=(0, 0, 0), parent=None):
    r, z = np.array(prof, float).T; t = np.arange(n) / n * 2 * np.pi; V = np.stack([r[:, None] * np.cos(t), r[:, None] * np.sin(t), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3); k = (np.arange(len(r) - 1)[:, None] * n); i = (k + np.arange(n)).ravel(); j = (k + (np.arange(n) + 1) % n).ravel(); o = K.mesh(name, V, np.stack([i, j, j + n, i + n], 1), mat); o.location = loc; o.parent = parent; return o
def flat(name, g, z, thick, bevel, mat, parent=None):
    """xy 평면에 눕힌 판. 밑이 z"""
    o = K.shape(name, g, thick, bevel, 3, mat); o.rotation_euler = (0, 0, 0); o.location = (0, 0, z + thick / 2); o.parent = parent; return o
def empty(name): e = bpy.data.objects.new(name, None); K.link(e); return e
def put(o, p, x, y, z, s=1.): m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = np.asarray(x) * s, np.asarray(y) * s, np.asarray(z) * s, p; o.matrix_world = Matrix(m.tolist())
rnd = lambda g, r: g.buffer(-r).buffer(2 * r).buffer(-r)
# ---------------------------------------------------------------- 손: 손목 = 원점, 손가락 +y, 손등 +z, 엄지 -x (오른손). 길이 1
FB = [(-.135, .50, (.24, .15, .12)), (-.045, .535, (.26, .17, .12)), (.047, .505, (.24, .16, .12)), (.133, .45, (.19, .12, .11))]
HP = dict(grip=((66, 92, 50), ((-.09, .10, -.03), (-.21, .27, -.12), (-.17, .42, -.23), (-.05, .48, -.27))), up=((80, 100, 66), ((-.045, .10, -.005), (-.180, .290, -.045), (-.30, .325, -.045), (-.405, .335, -.035))), open=((14, 12, 8), ((-.09, .10, -.02), (-.23, .25, -.03), (-.33, .39, -.03), (-.40, .52, -.02))))
def hand_local(w):
    """w: 자세마다의 무게. -> 점, 면"""
    a = sum(np.array(HP[k][0], float) * v for k, v in w.items()); th = sum(np.array(HP[k][1], float) * v for k, v in w.items()); sp = 5. * w.get('open', 0); V, F, o = [], [], 0
    y = np.array([-.06, .02, .14, .28, .40, .50, .555]); C = np.stack([0 * y, y, np.interp(y, [0, .5], [0, .006])], 1); parts = [(A._rings(C, np.array([.105, .112, .155, .188, .198, .190, .150]), np.array([.082, .084, .092, .090, .084, .076, .050]), 20, (1, 0, 0), (0, 0, 1), box=.80), A._faces(len(y), 20))]
    for i, (x, y0, L) in enumerate(FB):
        J = [np.array([x, y0 - .06, 0.]), np.array([x, y0, 0.])]; q = 0.; d = rad((i - 1.5) * sp)
        for l, b in zip(L, a): q += rad(b); J.append(J[-1] + l * np.array([math.sin(d), math.cos(q) * math.cos(d), -math.sin(q)]))
        r = .064 * (1 if i < 3 else .88); parts.append(tube(J, [r, r, r * .97, r * .90, r * .80]))
    fat = 1 + np.array([.05, .02, .00, .03]) * w.get('up', 0); parts.append(tube(th, np.array([.085, .082, .076, .068]) * fat, X=(0, 0, 1)))
    for v, f in parts: V.append(v); F.append(f + o); o += len(v)
    return np.concatenate(V), np.concatenate(F)
skin, cuff = P.clay('skin', (1., .66, .46), .6, .10), P.clay('cuff', (.28, .50, .95), .8, .06)
class Hand:
    def __init__(s, g):
        s.g = g; V, F = hand_local(dict(grip=1.)); s.F = F if g > 0 else F[:, ::-1]; s.o = K.mesh('hand', V, s.F, skin); v, f = tube([(0, 0, 0), (0, -1, 0)], [1, 1], n=16, N=10); s.a = K.mesh('arm', v, f, skin); s.c = K.mesh('cuff', v, f, cuff)
    def __call__(s, at, f, up, w, size=.30, elbow=None, cuff=.34):
        """at = 손목(월드), f = 손목에서 손가락 뿌리 쪽, up = 손등 쪽"""
        f = nz(f); up = np.asarray(up, float); up = nz(up - f * (up @ f)); x = np.cross(f, up); V, _ = hand_local(w); V = V * (s.g, 1, 1) * size; s.R = np.stack([x, f, up], 1); s.at = np.asarray(at, float); s.size = size; K.move(s.o, V @ s.R.T + s.at)
        e = np.asarray(elbow, float) if elbow is not None else s.at + np.array([.22 * s.g, -.75, -.05]); d = e - s.at; k = size / .30; J = lambda a, b: [s.at + d * a, s.at + d * (a + b) / 2, s.at + d * b]; K.move(s.a, tube(J(0, .95), np.array([.030, .040, .050]) * k, n=16, N=10)[0]); K.move(s.c, tube(J(cuff, 1.), np.array([.053, .058, .064]) * k, n=16, N=10)[0]); return s
    def tool(s, o, tilt=24.):
        """주먹 굴에 쥔 연장: +y = 연장이 뻗는 쪽(손가락 쪽에서 엄지 쪽으로 tilt 도)"""
        t = -s.R[:, 0] * s.g * math.sin(rad(tilt)) + s.R[:, 1] * math.cos(rad(tilt)); c = s.at + s.R @ (np.array([0, .44, -.15]) * s.size); z = s.R[:, 2]; put(o, c, np.cross(t, z), t, z); return c, t
RH, LH = Hand(1), Hand(-1)
steel, wood = P.clay('steel', (.86, .90, .95), .3, .05), P.clay('wood', (.62, .30, .12), .6)
def spatula():
    e = empty('spatula'); rbox('grip', (.013, .085, .011), .010, wood, (0, .01, 0), e); rbox('neck', (.008, .045, .006), .005, steel, (0, .130, .0), e); b = K.shape('blade', rnd(Polygon([(-.050, .165), (.050, .165), (.078, .315), (-.078, .315)]), .012), .007, .002, 2, steel); b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0); b.parent = e; return e
SR, SL = spatula(), spatula(); BLADE = .25
BOT = empty('bottle'); lathe('bottle', [(.001, -.17), (.036, -.17), (.041, -.160), (.041, .045), (.032, .062), (.016, .070), (.012, .082), (.004, .120), (.001, .121)], P.clay('ketchup bottle', (1., .07, .04), .35, .12), 32, parent=BOT)
# ---------------------------------------------------------------- 철판, 식빵, 소스, 종이
lathe_ = None; iron, edge = P.clay('iron', (.020, .020, .022), .85), P.clay('edge', (.22, .21, .22), .5)
flat('griddle', rnd(Box(-.60, -.185, .60, .275), .04), -.040, .034, .010, iron); g_ = rnd(Box(-.60, -.185, .60, .275), .04); flat('rim', g_.difference(g_.buffer(-.014)), -.030, .034, .005, edge)
X = np.array([-.385, -.128, .128, .385]); Y0 = .045; T_ = .030
slice_ = rnd(unary_union([Box(-.092, -.105, .092, .055), Point(-.062, .055).buffer(.052), Point(.062, .055).buffer(.052), Box(-.062, .0, .062, .105)]), .022)
crust, crumb, gold, mark = P.clay('crust', (.60, .27, .08), .8), P.clay('crumb', (1., .90, .66), .9, .06), P.clay('toasted', (.98, .56, .17), .8, .06), P.clay('mark', (.40, .15, .04), .8); red = P.clay('sauce', (1., .03, .015), .25, .35); paper = P.clay('paper', (.97, .96, .92), .8, .10); check = P.clay('check', (.95, .14, .10), .8)
SL_ = []
for i in range(4):
    e = empty(f'slice{i}'); flat('crust', slice_, -T_ / 2, T_, .008, crust, e); flat('crumb', slice_.buffer(-.011), T_ / 2 - .004, .007, .002, crumb, e); flat('gold', slice_.buffer(-.011), -T_ / 2 - .003, .007, .002, gold, e)
    for a in (-.05, 0, .05): flat('mark', slice_.buffer(-.02).intersection(Box(-.2, a - .007, .2, a + .007)), -T_ / 2 - .0045, .004, .001, mark, e)
    SL_.append(e)
ZZ = np.array([(-.075, -.075), (-.055, .070), (-.032, -.075), (-.010, .072), (.012, -.075), (.034, .072), (.056, -.072), (.076, .06)]); zz = np.concatenate([np.linspace(a, b, 8, endpoint=False) for a, b in zip(ZZ, ZZ[1:])] + [ZZ[-1:]]); SAUCE = [K.mesh('sauce', *tube(np.c_[zz, 0 * zz[:, 0]], np.full(len(zz), .009), (0, 0, 1), 8, 46), red) for _ in range(4)]
PK = []
for i in range(2):                                                                                         # 종이 주머니: 비스듬한 입, 빨간 띠
    e = empty('pack'); q = rnd(Polygon([(-.122, -.150), (.122, -.150), (.122, -.045), (-.122, .012)]), .014); flat('paper', q, -.006, .080, .016, paper, e); [flat('band', q.buffer(-.004).intersection(Box(-1, a, 1, a + .016)), .0735, .003, .001, check, e) for a in (-.128, -.098)]; PK.append(e)
# ---------------------------------------------------------------- 접시 탑
dish, blue = P.clay('dish', (.93, .95, .98), .35, .05), P.clay('dish rim', (.20, .42, .95), .4); PL = []; rg = np.random.default_rng(5)
for i in range(13): e = empty('plate'); lathe('dish', [(.001, .002), (.060, .000), (.070, .003), (.118, .020), (.124, .024), (.121, .028), (.070, .011), (.001, .009)], dish, 56, parent=e); lathe('ring', [(.110, .0235), (.1245, .0285), (.1255, .0262), (.1235, .0205)], blue, 56, parent=e); PL.append((e, rg.uniform(-.008, .008, 2), rg.uniform(-2.2, 2.2, 2)))
TW = np.array([-.33, .47, -.03]); PITCH = .0245; WHEN = [-1, -1, -1] + [.30 + .155 * i for i in range(10)]
# ---------------------------------------------------------------- 철판 너머: 천막 끝, 주문 쪽지, 손님 셋. 화면의 자리(가로 u, 세로 v)와 깊이로 놓는다
C0, D0 = np.array(P.CAM['loc']), P.CAM['D']; PIT = rad(38); FW, UP = np.array([0, math.cos(PIT), -math.sin(PIT)]), np.array([0, math.sin(PIT), math.cos(PIT)])
def scr(u, v, d): return C0 + FW * d + (np.array([u, 0, 0]) + UP * v) * d / D0
def facing(o, p, tilt=0., spin=0., s=1.): o.location = tuple(p); o.rotation_euler = (Matrix.Rotation(math.pi / 2 - PIT + rad(tilt), 3, 'X') @ Matrix.Rotation(rad(spin), 3, 'Z')).to_euler(); o.scale = (s,) * 3
red2, white2 = P.clay('awning red', (.90, .07, .05), .8, .04), P.clay('awning white', (.95, .92, .86), .8, .04)
for i in range(11):                                                                                        # 줄무늬 천막 끝: 물결 모양 자락
    w = .128; x = (i - 5) * w; g = rnd(unary_union([Box(x - w / 2, 0, x + w / 2, .14), Point(x, .004).buffer(w / 2 - .0005)]), .006); o = K.shape(f'awning{i}', g, .018, .004, 3, (red2, white2)[i % 2]); facing(o, scr(0, .383, 2.36))
rail = rbox('rail', (.40, .006, .006), .004, steel); facing(rail, scr(.25, .302, 2.30))
SLIP = []; SW = [.12 + .29 * i for i in range(7)]; note = [P.clay('note', c, .8, .05) for c in ((1., .93, .55), (.97, .96, .92))]; ink = P.clay('note ink', (.36, .33, .32), .8)
for i in range(7):                                                                                         # 쪽지: 글자 없이 줄 셋
    e = empty('slip'); o = K.shape('slip', rnd(Box(-.040, -.086, .040, 0), .004), .004, .001, 2, note[i % 2]); o.rotation_euler = (0, 0, 0); o.parent = e
    for y, l in ((-.026, .026), (-.044, .018), (-.062, .024)): q = K.shape('line', Box(-.028, y - .004, -.028 + 2 * l, y + .004), .002, .0005, 2, ink); q.rotation_euler = (0, 0, 0); q.location = (0, 0, .003); q.parent = e
    SLIP.append(e)
G1 = A.actor('woman', h=.74, wear='jumper pants', hair='bun', top=(.22, .72, .52), bottom=(.2, .25, .4), hair_col=(.30, .15, .08), glow=.05); G2 = A.actor('man', h=.68, wear='jumper pants', hair='short+beanie', top=(.56, .50, .98), bottom=(.2, .25, .4), bag=(.95, .30, .22), glow=.05); G3 = A.actor('woman', h=.62, wear='jumper pants', hair='long', top=(.98, .50, .56), bottom=(.2, .25, .4), hair_col=(.12, .08, .07), glow=.05)
TIP = 23.; AX = np.array([0, math.sin(rad(TIP)), math.cos(rad(TIP))]); GP = [(G1, .035, .185, 2.40), (G2, .235, .180, 2.50), (G3, .400, .172, 2.60)]
def stand(a, u, v, d, dz=0.): return tuple(scr(u, v, d) - AX * .925 * a.h + AX * dz)
def toast(bite):
    """종이에 싼 토스트(똑바로 선 채). bite: 한 입 베어 문 것"""
    e = empty('toast'); cut = unary_union([Point(-.030, .118).buffer(.040), Point(.018, .124).buffer(.044), Point(.060, .112).buffer(.036)]); g = slice_.difference(cut) if bite else slice_
    for z in (.012, .052): flat('crust', g, z, .026, .007, crust, e)
    flat('crumb', g.buffer(-.011), .076, .005, .002, crumb, e); flat('jam', rnd(g.buffer(-.004), .01), .036, .018, .004, red, e); q = rnd(Polygon([(-.122, -.150), (.122, -.150), (.122, -.045), (-.122, .012)]), .014); flat('paper', q, -.006, .100, .016, paper, e); [flat('band', q.buffer(-.004).intersection(Box(-1, a, 1, a + .016)), .0935, .003, .001, check, e) for a in (-.128, -.098)]; return e
TO = [toast(0), toast(1)]; BITE = 2.14
STEAM = [K.ribbons(f'steam{i}', np.zeros((1, 14, 3)) + np.linspace(0, .01, 14)[None, :, None], .010, P.clay('steam', (.42, .40, .40), .9, .10), eye=(0, -1.6, 1.4)) for i in range(2)]
def solid():
    """K.shape 로 세운 도형을 그물로 바꾼다(빠른 그리개 --fast 는 그물만 안다)"""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [q for q in bpy.data.objects if q.type == 'CURVE']: n = bpy.data.objects.new(o.name + '.m', bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)); K.link(n); n.parent = o.parent; n.matrix_parent_inverse = o.matrix_parent_inverse; n.location, n.rotation_euler, n.scale = o.location, o.rotation_euler, o.scale; bpy.data.objects.remove(o)
solid()
def blade_hand(H, S, b, pitch, yaw, w, hide=False):
    """연장 날의 가운데가 b 에 오게 손을 놓는다. pitch: 날 끝을 드는 각도, yaw: 안쪽으로 트는 각도"""
    g = H.g; T = np.array([-g * math.sin(rad(yaw)) * math.cos(rad(pitch)), math.cos(rad(yaw)) * math.cos(rad(pitch)), math.sin(rad(pitch))]); up = nz(np.array([g * .25, 0, 1.]) - T * (np.array([g * .25, 0, 1.]) @ T)); side = np.cross(T, up) * g                          # side: 바깥쪽
    f = nz(T * math.cos(rad(24)) + side * math.sin(rad(24))); s = .30; c = np.asarray(b, float) - T * BLADE; R = np.stack([np.cross(f, up), f, up], 1); at = c - R @ (np.array([0, .44, -.15]) * s); H(at, f, up, w, s); H.tool(S)
def guests(t):
    """줄 선 손님 셋: 기다리며 들썩. 맨 앞은 두 손을 내밀어 받아 한 입, 고개를 끄덕이며 냠냠"""
    s1 = abs(math.sin(math.pi * 2.1 * t)); w = math.sin(2 * math.pi * 1.6 * t); r = ease(t, 1.62, 1.86); m = ease(t, 2.02, BITE - .01); dn = ease(t, BITE + .05, BITE + .20); ch = math.sin((t - BITE) * 26) * (t > BITE + .1) * math.exp(-max(t - 2.5, 0) * 3); legs = (96, 5, 150, 0)
    a, u, v, d = GP[0]; a.pose(at=stand(a, u, v, d, .012 * s1 * (1 - r) + .010 * max(ch, 0)), face=0, tip=(-TIP, 0), lean=(4 + 9 * m * (1 - dn), 3 * w * (1 - r)), head=(4 + 12 * m * (1 - dn) - 10 * dn + 5 * ch * dn, 3 * w * (1 - r) + 7 * dn, 0), arms=dict(r=(30, 8, 100, 30), l=(30, 8, 100, 30)), legs=legs, ground=0)
    hd = np.array(a.get('head')); lo = hd - AX * .168 - FW * .130; hi = hd - AX * .062 - FW * .070; c = lo * (1 - m) + hi * m; c = c - (AX * .040 - np.array([.012, 0, 0])) * dn; S = .44; wait = hd - AX * .150 - FW * .075; side = np.array([.022, 0, 0])
    cheer = ease(t, BITE + .16, BITE + .34); a.hand('r', (wait - side) * (1 - r) + (c - np.array([.050, 0, .018])) * r); a.hand('l', ((wait + side) * (1 - r) + (c + np.array([.050, 0, -.018])) * r) * (1 - cheer) + (hd + np.array([.140, 0, 0]) + AX * (.050 + .012 * ch)) * cheer, grip='fist' if cheer > .5 else 'open')
    a, u, v, d = GP[1]; p = float(keys(t, (0, 0), (.35, 1), (.8, 1), (1.05, 0), (1.5, -.6), (1.9, -1), (2.5, -1.))); a.pose(at=stand(a, u + .012 * p, v, d, .008 * abs(w)), face=0, tip=(-TIP, 0), lean=(4, 11 * p), head=(0, 8 * p, 0), arms=dict(r=(35, 12, 95, 30), l=(20, 14, 60, 20)), legs=legs, ground=0)
    a, u, v, d = GP[2]; q = math.sin(2 * math.pi * 2.0 * t + 1.); a.pose(at=stand(a, u, v, d, .012 * abs(math.sin(math.pi * 2.0 * t + .5))), face=0, tip=(-TIP, 0), lean=(2, 4 * q), head=(-4, -5 * q, 0), arms=dict(r=(20, 10, 60, 20), l=(168, 20 + 15 * q, 14, 0)), legs=legs, ground=0)
    # 토스트: 철판에서 손님 손으로(멀어지며 작아진다) -> 한 입
    k = ease(t, 1.76, 1.93); p0 = np.array([(X[2] + X[3]) / 2, Y0, .005]); p = p0 * (1 - k) + c * k + UP * .07 * math.sin(math.pi * k); sc = 1 + (S - 1) * k
    for e, on in zip(TO, (1.76 <= t < BITE, t >= BITE)): facing(e, p if on else (0, 9, 0), tilt=-(90 - 38) * (1 - k), spin=(8 * math.sin(math.pi * k) - 7 * dn), s=sc)
def slips(t):
    for i, (e, w) in enumerate(zip(SLIP, SW)):
        u = np.clip((t - w) / .075, 0, 1); a = max(t - w - .075, 0); facing(e, scr(-.075 + .109 * i, .302 + .16 * (1 - u * u) - .010 * math.sin(min(a / .09, 1) * math.pi), 2.29) if t >= w else (0, 9, 0), tilt=-26 * math.exp(-a * 7) * math.sin(a * 26 + .3) * (u >= 1), spin=(-1) ** i * 2.5 + 5 * math.exp(-a * 6) * math.sin(a * 21))
def pose(t):
    guests(t); slips(t)
    fl = [float(np.clip((t - a) / .27, 0, 1)) for a in FL_]; fo = ease(t, 1.50, 1.65); pk = ease(t, 1.62, 1.75); go = [ease(t, 1.80, 1.98) ** 1.5 * 1.5, ease(t, 1.76, 1.92) ** 1.5 * 1.2]; siz = lambda i: .0016 * math.sin(t * 70 + i * 2.1) * (t < 1.6)
    # 식빵: 떠서 반 바퀴, 노릇한 쪽이 위로
    for i, e in enumerate(SL_):
        u = fl[i]; h = .28 * 4 * u * (1 - u); a = math.pi * (u * u * (3 - 2 * u)); sq = .010 * math.sin(np.clip((t - FL_[i] - .27) / .12, 0, 1) * math.pi); p = np.array([X[i], Y0 + .03 * math.sin(math.pi * u), T_ / 2 + h + siz(i) - sq * .3]); ry = 0.
        if i in (1, 3) and fo > 0: q = math.pi * fo; c = np.array([(X[i - 1] + X[i]) / 2, Y0, T_ * .5 + T_ * .55 * fo]); r = (X[i] - X[i - 1]) / 2; p = c + (r * math.cos(q), 0, r * math.sin(q)); ry = -q
        p[0] += go[0] if i < 2 else 0.; m = Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(a, 4, 'X'); m.translation = p; e.matrix_world = m
        if i > 1 and t >= 1.76: e.matrix_world = Matrix.Translation((0, 9, 0)); p = np.array([0, 9., 0])
        if t >= 2.06: w = 2.12 + .07 * i; k = np.clip((t - w) / .10, 0, 1); a = max(t - w - .10, 0); e.matrix_world = Matrix.Translation((X[i], Y0 + (0 if t >= w else 9), T_ / 2 + .36 * (1 - k * k) + .020 * math.exp(-a * 16) * abs(math.sin(a * 24)))) @ Matrix.Rotation(rad(14 * (1 - k)), 4, 'X'); p = np.array([0, 9., 0])
        d = ease(t, 1.14 + .085 * i, 1.14 + .085 * i + .13)                                                  # 소스
        if d <= 0 or u < 1 or p[1] > 5: K.move(SAUCE[i], tube(np.c_[zz, 0 * zz[:, 0]], np.full(len(zz), .009), (0, 0, 1), 8, 46)[0] * 0 + (0, 9., 0))
        else: k = np.linspace(0, d * (len(zz) - 1), len(zz)); q = np.stack([np.interp(k, np.arange(len(zz)), zz[:, j]) for j in (0, 1)], 1); v = tube(np.c_[q, 0 * q[:, 0] + T_ / 2 + .010], np.full(len(q), .009), (0, 0, 1), 8, 46)[0]; R = np.array(Matrix.Rotation(ry, 3, 'Y')); K.move(SAUCE[i], v @ R.T + p)
    for j, e in enumerate(PK): e.location = (X[2 * j] + (go[0] if j == 0 else 0), Y0 - .42 * (1 - pk) + .005, .0 + .05 * math.sin(math.pi * pk)); e.scale = (1, 1, 1) if pk > 0 and not (j == 1 and t >= 1.76) else (.001,) * 3
    # 접시 탑: 툭 툭 얹힌다. 높을수록 휘청
    n = sum(t >= w for w in WHEN); last = max([w for w in WHEN if t >= w]); hit = math.exp(-max(t - last - .09, 0) * 14) * (t - last > .09); top = max(n - 1, 1); sway = lambda h: (h / .32) ** 2 * (.018 + .040 * ease(t, 1.7, 2.3)) * math.sin(5.2 * t + .6)
    for i, ((e, o, r), w) in enumerate(zip(PL, WHEN)):
        if t < w: e.location = (9, 0, 0); continue
        z = PITCH * i; u = np.clip((t - w) / .09, 0, 1); d = .34 * (1 - u * u) if w > 0 else 0.; b = .004 * hit * (i / top); e.location = (TW[0] + o[0] + sway(z), TW[1] + o[1], TW[2] + z + d + b); e.rotation_euler = (rad(r[0]), rad(r[1]) + sway(z) * 3.2, 0)
    for i, s in enumerate(STEAM): z = np.linspace(0, .22, 14); x = -.50 + .36 * i; f = np.stack([x + .022 * np.sin(z * 26 - t * 7 + i * 1.9) * z / .15, Y0 + .12 + 0 * z, .03 + z + .03 * math.sin(t * 3 + i)], 1); K.ribbons_move(s, f[None], (0, -1.6, 1.4))
    # 왼손: 1, 2 번. 오른손: 3, 4 번. 밀어 넣고 -> 탁 -> 물러난다
    def flips(ks, home):
        P_ = [(0, np.r_[home, 8.])]
        for i in ks: P_ += [(FL_[i] - .085, np.array([X[i], Y0 - .13, .012, 0.])), (FL_[i], np.array([X[i], Y0 - .020, .000, 0.])), (FL_[i] + .060, np.array([X[i], Y0 - .070, .105, 26.])), (FL_[i] + .110, np.array([X[i] + .01, Y0 - .085, .150, 40.]))]
        return P_
    if t < 1.0 or True:
        q = keys(t, *flips((0, 1), (X[0] - .02, Y0 - .16, .030)), (.80, np.array([-.30, Y0 - .20, .03, 6.])), (1.10, np.array([-.42, Y0 - .24, .02, 4.])), (1.42, np.array([X[1] + .04, Y0 - .20, .014, 0.])), (1.500, np.array([X[1] + .05, Y0 - .03, .000, 0.])), (1.545, np.array([X[1] + .10, Y0 - .07, .150, 30.])), (1.60, np.array([X[1] - .13, Y0 - .08, .190, 26.])), (1.66, np.array([X[0] + .02, Y0 - .10, .10, 10.])), (1.78, np.array([X[0] - .17, Y0 - .02, .03, 0.])), (1.96, np.array([X[2], Y0 - .05, .05, 0.])), (2.16, np.array([-.60, Y0 - .62, -.10, 0.]))); sl = ease(t, 1.72, 1.80) * (1 - ease(t, 1.98, 2.1)); blade_hand(LH, SL, q[:3], q[3], 10 + 34 * sl, dict(grip=1.))
    if t < 1.02:
        q = keys(t, *flips((2, 3), (X[2] + .06, Y0 - .19, .030)), (1.02, np.array([X[3] + .06, Y0 - .30, .06, 16.]))); blade_hand(RH, SR, q[:3], q[3], 10, dict(grip=1.)); BOT.location = (9, 0, 0)
    elif t < 1.62:                                                                                          # 소스 병을 거꾸로 쥐고 지그재그
        SR.location = (9, 0, 0); u = ease(t, 1.12, 1.50); k = (1 - ease(t, 1.02, 1.12)) + ease(t, 1.50, 1.62); x = X[0] - .08 + (X[3] - X[0] + .16) * u; y = Y0 + .055 * math.sin(t * 95) * (0 < u < 1); tip = np.array([x + .22 * k, y - .22 * k, .055 + .07 * k]); ax = nz((-.60, .26, -.76)); c = tip - ax * .12; f = nz((-.62, .62, -.10)); up = nz(np.cross(f, ax) * 1.); up = up if up[2] > -2 else -up
        s = .30; f = nz(f - ax * (f @ ax)); th = ax; z = np.cross(-th, f); R = np.stack([np.cross(f, z), f, z], 1); at = c - R @ (np.array([0, .42, -.17]) * s) - ax * .02; RH(at, f, z, dict(grip=1.), s); put(BOT, c, nz(np.cross((0, 1, .3), ax)), np.cross(ax, nz(np.cross((0, 1, .3), ax))), ax)
    elif t < 2.02:                                                                                          # 손끝으로 토스트를 손님 쪽으로 쓱
        BOT.location = (9, 0, 0); SR.location = (9, 0, 0); q = keys(t, (1.62, (.44, -.70, -.02)), (1.75, (.30, -.385, .075)), (1.86, (.24, -.13, .085)), (2.02, (.46, -.74, -.04))); RH(q, (-.12, 1., -.16), (.10, .10, 1.), dict(open=1.), .30, cuff=.24)
    else:                                                                                                   # 엄지 척: 아래에서 솟아 앞으로 쑥
        BOT.location = (9, 0, 0); SR.location = (9, 0, 0); u = float(keys(t, (2.03, 0), (2.26, 1.07), (2.34, .97), (2.42, 1.))); s = .30 + .15 * u; b = .008 * math.sin((t - 2.38) * 16) * math.exp(-(t - 2.38) * 6) if t > 2.38 else 0
        th = nz((-.10 + .5 * (1 - u), .10, 1.)); f = nz((-.88, .34, .10)); f = nz(f - th * (f @ th)); z = np.cross(-th, f); RH((.40 + .10 * (1 - u), -.50 + .02 * u, -.30 + .63 * u + b), f, z, dict(up=1.), s, elbow=(.95, -1.02, -.45 + .40 * u), cuff=.13)
if __name__ == '__main__': P.write('c13-toast', DUR, pose, deep=.9, only=[0, .33, .5, .77, 1.27, 1.6, 1.8, 1.9, 2.1, 2.2, 2.33, 2.75] if '--try' in sys.argv else None)
