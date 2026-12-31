"""12장(11월) 바나나 산을 끌어안고 껍질 깐 바나나를 입으로 가져가는 사람. 작은 로봇이 두 팔로 X 를 그리며 펄쩍펄쩍 말리다, 달려들어 발목을 붙들고 버틴다. 입 앞 한 뼘에서 멈춤.
왼쪽 = 바나나 산, 가운데 = 사람(왼쪽을 본다), 오른쪽 = 로봇."""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, bpy
from mathutils import Matrix
DUR = 2.8; CUES = [(.02, 'beep'), (.34, 'boing'), (.44, 'beep'), (.79, 'boing'), (.89, 'beep'), (1.22, 'boing'), (1.42, 'dash'), (1.62, 'grab'), (1.92, 'tug'), (2.26, 'tug')]
ease, keys = P.ease, P.keys; rad = math.radians; nz = lambda v: np.asarray(v, float) / np.linalg.norm(v)
P.stage(wide=3.36, at=(.13, 0, .87), pitch=5, size='wide', key=1.15, fill=2.)
# ---------------------------------------------------------------- 그물
def tube(J, R, X=(0, 1, 0), n=12, N=16):
    """꺾인 선 J 를 부드럽게 따라가는 관(양끝은 둥글다)"""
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
def empty(name): e = bpy.data.objects.new(name, None); K.link(e); return e
# ---------------------------------------------------------------- 바나나: 활처럼 휘고 모가 난 몸, 꼭지와 끝은 밤색
yel, tip, flesh, inner = P.clay('banana', (1., .74, .05), .5, .10), P.clay('tip', (.34, .20, .05), .8), P.clay('flesh', (1., .95, .78), .7, .25), P.clay('peel in', (1., .88, .50), .8, .10)
def banana(name, L=.36, r=.047, arc=78., mats=(yel, tip), a0=0., a1=1., n=15, N=17):
    """원점 = 가운데, 길이는 z, 등이 +x 로 볼록하다. a0..a1: 그릴 토막"""
    s = np.linspace(0, 1, N); u = np.clip(s, a0, a1); R = L / rad(arc); a = rad(arc) * (u - .5); C = np.stack([R * np.cos(a) - R * math.cos(rad(arc) / 4), 0 * a, R * np.sin(a)], 1); pr = np.interp(u, [0, .035, .09, .20, .5, .80, .90, .945, 1.], [.20, .30, .72, .96, 1., .86, .50, .26, .24]) * r
    T = np.stack([-np.sin(a), 0 * a, np.cos(a)], 1); X = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); th = np.arange(n) / n * 2 * np.pi; k = 1 + .055 * np.cos(5 * th); V = C[:, None] + (pr[:, None] * np.cos(th) * k)[..., None] * X[:, None] + (pr[:, None] * np.sin(th) * k)[..., None] * np.array([0, 1., 0]); V = np.concatenate([V.reshape(-1, 3), C[:1], C[-1:]]); F = A._faces(N, n); o = K.mesh(name, V, F, mats[0]); o.data.materials.append(mats[1]); ring = np.minimum(F, N * n - 1).min(1) // n; z = u[np.minimum(ring, N - 1)]; o.data.polygons.foreach_set('material_index', ((z < .05) | (z > .915)).astype(np.int32)); return o
B0 = banana('banana'); B0.location = (0, 0, -50)
HC, HR, HH = np.array([-.74, .06, 0]), .68, .90                                                             # 산: 가운데, 밑 반지름, 높이
def mound(q, a): return HC + np.array([HR * q * math.cos(a), HR * .80 * q * math.sin(a), HH * (1 - q ** 1.7)])
rg = np.random.default_rng(11); PILE = []
def lay(p, n_, yaw, roll=0.):
    """산비탈에 눕힌다: 볼록한 등이 바깥(n_)을 보고, 길이는 비탈을 따라 yaw 만큼 돌려서"""
    x = nz(n_); t = nz(np.cross((.1, .2, 1.), x)); b = np.cross(x, t); z = t * math.cos(yaw) + b * math.sin(yaw); y = np.cross(z, x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, p; return m
def normal(q, a): d = HH * 1.7 * max(q, .02) ** .7 / HR; return nz((d * math.cos(a), d * math.sin(a) / .8, 1.))
for lev, (q, m) in enumerate(((.97, 9), (.77, 8), (.54, 6), (.29, 4))):                          # 송이: 다섯 개가 한 꼭지에서 부챗살로
    for j in range(m):
        a = (j + .5 * (lev % 2) + rg.uniform(-.18, .18)) / m * 2 * math.pi
        if math.sin(a) > .62: continue
        yaw0 = math.pi / 2 + rg.uniform(-.95, .95) + (math.pi if rg.random() < .4 else 0)
        for k in range(4):
            f = k - 1.5; aa = a + f * .115 / max(HR * q, .2) * 1.0; o = bpy.data.objects.new('b', B0.data); K.link(o); PILE.append([o, lay(mound(q, aa) + normal(q, aa) * rg.uniform(.0, .060), normal(q, aa), yaw0 + f * .16), rg.uniform(0, 6)])
for a, yaw in ((.3, .2), (2.2, 1.2), (4.2, 2.1), (5.4, .8)): o = bpy.data.objects.new('b', B0.data); K.link(o); PILE.append([o, lay(mound(.06, a) + (0, 0, .05), (math.cos(a) * .4, math.sin(a) * .4, 1), yaw), rg.uniform(0, 6)])
CORE = K.mesh('core', *A.ball((HC[0], HC[1], HH * .30), (HR * .80, HR * .62, HH * .60), 24, 13), P.clay('core', (.40, .24, .02), .9))
FALL = [(bpy.data.objects.new('b', B0.data), a, t0, v) for a, t0, v in ((-2.5, 1.64, 1.1), (-1.2, 1.94, .9), (-2.0, 2.28, 1.2))]; [K.link(o) for o, *_ in FALL]
# ---- 손에 든 것: 껍질 깐 바나나
HOLD = empty('held'); L_ = .52
for a0, a1, mat in ((0., .52, (yel, tip)), (.50, 1., (flesh, flesh))): b = banana('held', L_, .064 if mat[0] is yel else .056, 54, mat, a0, a1); b.parent = HOLD; b.location = (0, 0, L_ * .20)
for i in range(4):                                                                                          # 네 갈래로 젖혀진 껍질
    a = i * math.pi / 2 + .5; d = np.array([math.cos(a), math.sin(a), 0]); u = np.linspace(0, 1, 10); C = np.array([0, 0, L_ * .20]) + d * (.052 + .120 * np.sin(u * 2.3))[:, None] + np.array([0, 0, 1.]) * (.045 + .060 * np.sin(u * 2.6) - .17 * u ** 1.7)[:, None]; w = .046 * np.sin(np.clip(1.15 - u * .95, 0, 1) * math.pi / 2) + .004; s = np.cross(d, (0, 0, 1.)); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); nn = np.cross(s, T)
    for off, mt in ((.0035, yel), (-.0035, inner)): V = np.concatenate([C + s * w[:, None] + nn * off, C - s * w[:, None] + nn * off]); k = np.arange(9); K.mesh('flap', V, np.stack([k, k + 1, k + 11, k + 10], 1), mt).parent = HOLD
# ---------------------------------------------------------------- 사람
M = A.actor('man', h=1.66, wear='tee shorts', hair='short', top=(.16, .52, .98), bottom=(.90, .88, .82), shoes=(.95, .28, .12), hair_col=(.24, .13, .08), glow=.12); M.hold('l', HOLD)
# ---------------------------------------------------------------- 로봇: 네모난 머리와 몸, 주황 고무 팔
BOT = empty('bot'); shell, dk, arm_, eye = P.clay('shell', (.88, .92, .97), .4, .12), P.clay('visor', (.03, .04, .06), .3), P.clay('arm', (1., .26, .05), .5, .40), P.clay('eye', (.30, 1., .95), .4, 4.); alarm = P.clay('alarm', (1., .06, .03), .4, 2.)
rbox('body', (.135, .105, .145), .06, shell, (0, 0, .30), BOT); HEAD = empty('head'); HEAD.parent = BOT; HEAD.location = (0, 0, .46); rbox('head', (.175, .140, .118), .07, shell, (0, 0, .125), HEAD); rbox('visor', (.132, .030, .070), .028, dk, (0, -.125, .125), HEAD); EYE = [rbox('eye', (.018, .012, .034), .011, eye, (x, -.152, .128), HEAD) for x in (-.056, .056)]
rbox('stick', (.010, .010, .05), .009, dk, (0, 0, .28), HEAD); LAMP = K.mesh('lamp', *A.ball((0, 0, 0), .036, 16, 9), alarm); LAMP.parent = HEAD; LAMP.location = (0, 0, .35); rbox('chest', (.050, .012, .050), .011, alarm, (0, -.102, .32), BOT)
LIMB = {k: K.mesh(k, *tube([(0, 0, 0), (0, 0, .1), (0, 0, .2)], [.03] * 3), arm_ if 'arm' in k else dk) for k in ('arm r', 'arm l', 'leg r', 'leg l')}; HAND = {c: K.mesh('hand', *A.ball((0, 0, 0), .060, 16, 11), arm_) for c in 'rl'}; FOOT = {c: rbox('foot', (.060, .090, .036), .03, shell) for c in 'rl'}
def robot(at, yaw, lean, X, sq=0., feet=None, hands=None, nod=0.):
    """at = 두 발 사이 바닥, yaw 0 = 카메라를 본다(+ 는 화면 왼쪽으로), lean = 뒤로 젖힘(도), X = 두 팔을 머리 위에서 엇건 정도"""
    R = A.rz(rad(-yaw)) @ A.rx(rad(lean)); m = np.eye(4); s = np.diag([1 + .5 * sq, 1 + .5 * sq, 1 - sq]); m[:3, :3] = R @ s; m[:3, 3] = at; BOT.matrix_world = Matrix(m.tolist()); HEAD.rotation_euler = (rad(nod), 0, 0); W = lambda p: np.asarray(at, float) + R @ s @ np.asarray(p, float)
    for c, g in (('r', -1), ('l', 1)):
        S = (g * .145, 0, .395); E = np.array([g * .34, -.05, .42]) * (1 - X) + np.array([g * .31, -.15, .60]) * X; H = np.array([g * .46, -.08, .60]) * (1 - X) + np.array([-g * .21, -.20, 1.00]) * X; J = [W(S), W(E), W(H)]
        if hands is not None: h = np.asarray(hands[c], float); J = [W(S), (W(S) + h) / 2 + np.array([0, g * .05, -.03]), h]
        K.move(LIMB['arm ' + c], tube(J, [.036, .036, .038])[0]); HAND[c].location = J[-1]; f = np.asarray(feet[c], float) if feet else np.asarray(at, float) + A.rz(rad(-yaw)) @ np.array([g * .085, 0, .036]); hp = W((g * .070, 0, .185)); K.move(LIMB['leg ' + c], tube([hp, (hp + f) / 2 + A.rz(rad(-yaw)) @ np.array([g * .012, -.02, 0]), f + (0, 0, .02)], [.034, .034, .034])[0]); FOOT[c].location = f; FOOT[c].rotation_euler = (0, 0, rad(-yaw))
def pose(t):
    jolt = sum(math.exp(-(t - a) * 9) * math.sin((t - a) * 34) * (t > a) for a in (1.62, 1.92, 2.26)); pull = float(keys(t, (1.62, 0), (1.74, .30), (1.90, .26), (2.02, .72), (2.22, .64), (2.36, 1.), (2.8, 1.)))
    for o, m, ph in PILE: q = m.copy(); q[:3, 3] += np.array([.010 * math.sin(ph) * jolt - .02 * pull * (q[2, 3] > .6), 0, .012 * abs(jolt) * abs(math.sin(ph * 3)) + .003 * math.sin(t * 9 + ph)]); o.matrix_world = Matrix(q.tolist())
    for o, a, t0, v in FALL:                                                                                # 굴러떨어지는 바나나
        u = max(t - t0, 0); p = mound(.55, a) + np.array([math.cos(a) * v * u, math.sin(a) * v * u - .10, 1.2 * u - 4.9 * u * u]) + normal(.55, a) * .07; z0 = .055; fl = p[2] < z0; p[2] = max(p[2], z0) + (.05 * abs(math.sin(u * 14)) * math.exp(-u * 4) if fl else 0); o.location = p; o.rotation_euler = (1.4 + (5 * u if not fl else 5 * min(u, .6)), .4, a + 3 * min(u, .7))
    # 사람: 산에 기대 끌어안고, 바나나를 입으로. 잡아당겨지면 몸이 뒤로 길게 늘어난다
    eat = float(keys(t, (0, 0), (.55, .30), (.95, .42), (1.45, .84), (1.62, .90), (1.72, .74), (1.92, .92), (2.02, .72), (2.26, .95), (2.38, .84), (2.55, .90))); wob = .5 * math.sin(t * 8.) * (t < 1.6)
    M.pose(at=(.24 + .13 * pull, 0, 0), face=-90, lean=(27 + 20 * pull + wob, 0), hunch=8., head=(-16 - 12 * pull - 6 * eat, 0, 24), hip=(0, .06 - .02 * pull, -.030 - .035 * pull), feet=dict(r=(.055, -.02, 0, 0), l=(-.055, .0, 0, 0)))
    M.foot('l', (.30 + .52 * pull, -.10, .30 * pull)); far = np.array([-.74 + .08 * pull, -.04, .93 + .02 * jolt]); M.hand('r', far, grip='open', fingers=(-1, -.25, -.45), thumb=(0, -1, .3)); h = M.get('head'); mouth = h + np.array([-.140, -.05, -.015]); d = nz((.70, .10, .72)); fist = mouth - d * (.40 + .24 * (1 - eat)) + np.array([0, -.02, .012 * jolt]); M.hand('l', fist, grip='fist', fingers=nz(np.cross(d, (.1, -1., 0))) , thumb=d); ank = M.get('foot.l') + np.array([0, 0, .09])
    # 로봇: 폴짝 X, 폴짝 X, 폴짝 X! -> 달려들어 발목을 붙들고 뒤로 버틴다
    if t < 1.40:
        n_ = min(int((t + .17) / .45), 3); p = (t + .17) / .45 % 1; j = [.17, .24, .32, .10][n_]; q = np.clip((p - .16) / .66, 0, 1); air = 4 * q * (1 - q); X = ease(p, .12, .34) * (1 - ease(p, .80, 1.)) * (n_ < 3); sq = .16 * math.exp(-((p - .06) / .10) ** 2) + .12 * math.exp(-((p - .98) / .08) ** 2) - .10 * air * (1 - air) * 2; z = j * air; at = np.array([1.15 + .03 * math.sin(t * 5), -.22, z]); f = {c: at + (g * .085, .02, .036 + .05 * air) for c, g in (('r', -1), ('l', 1))}; robot(at, 16, -3, X, sq, f, nod=-6 * air)
    else:
        u = ease(t, 1.40, 1.62); yaw = 16 + 70 * ease(t, 1.40, 1.52); at = np.array([1.17, -.22, 0]) * (1 - u) + np.array([ank[0] + .36, -.12, 0]) * u; at[2] = .12 * 4 * u * (1 - u); ln = 14 * math.sin(math.pi * u) - (-6 + 30 * pull) * u * 1. ; w = ease(t, 1.50, 1.62); g_ = {c: at + np.array([-.40, s * .06, .46]) * (1 - w) + (ank - at + np.array([-.02, s * .055, .01 + s * .01])) * w for c, s in (('r', 1), ('l', -1))}
        b_ = ease(t, 1.40, 1.50); g_ = {c: (at + A.rz(rad(-yaw)) @ np.array([g * .46, -.08, .60])) * (1 - b_) + g_[c] * b_ for c, g in (('r', -1), ('l', 1))}
        slip = .018 * math.sin(t * 40) * (t > 1.7) * math.exp(-max(t - 2.4, 0) * 9); fx = at[0] - .15 * pull * u; f = {c: np.array([fx + s * .05 + slip * s, at[1] - s * .075, .036 + (.10 * abs(math.sin(u * 9)) if t < 1.62 else 0)]) for c, s in (('r', 1), ('l', -1))}; at = at + np.array([0, 0, -.02 * pull]); robot(at, yaw, -ln * -1., 0., 0., f, g_, nod=-10 * pull)
    on = .5 + .5 * math.cos(t / .15 * math.pi); n = next(q for q in alarm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); n.inputs['Emission Strength'].default_value = .4 + 3.2 * (on > .5)
if __name__ == '__main__': P.write('c12-banana', DUR, pose, deep=1.6, only=[0, .2, .45, .7, 1.1, 1.35, 1.5, 1.65, 1.9, 2.1, 2.4, 2.75] if '--try' in sys.argv else None)
