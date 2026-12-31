"""11장(10월) 통조림 왕좌: 금빛 통조림을 쌓은 왕좌에 앉아 손사래("아유, 별거 아니에요"). 하나가 삐죽 빠지더니 와르르. 통조림 더미에 파묻혀 머리와 두 발만 나왔는데 손은 아직도 손사래."""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
import play as P, actors as A, k26 as K, numpy as np, props1011 as Q
from shapely.geometry import box as Box
from props1011 import rad, rx, ry, rz, nrm, put, show, rbox, lathe, empty
DUR = 2.0; SLIP, FALL = .78, .96; CUES = [(.10, 'wave'), (SLIP, 'creak'), (FALL + .05, 'crash'), (FALL + .30, 'crash'), (1.62, 'wave')]
ease, keys, keyed = P.ease, P.keys, A.keyed
P.stage(wide=3.5, at=(0, 0, .98), size='wide', pitch=9, key=1.0, fill=1.7)
# ---------------------------------------------------------------- 통조림: 납작하고 모서리가 둥근 네모 통. 위아래 테두리, 뚜껑에 한 줄 턱과 따는 고리, 옆면마다 분홍 햄 그림
import bpy
CW, CD, CH, CR_ = .125, .088, .065, .056; NC = 5
def loop(i): a = np.concatenate([np.linspace(q, q + math.pi / 2, NC) for q in (0, math.pi / 2, math.pi, 1.5 * math.pi)]); c = np.repeat([(1, 1), (-1, 1), (-1, -1), (1, -1)], NC, 0); r = max(CR_ - i, .004); return c * (CW - i - r, CD - i - r) + r * np.stack([np.cos(a), np.sin(a)], 1)
def solid(L, up=True):
    """(안쪽으로 들인 길이, 높이, 다음 띠의 물감) 고리들을 이어 붙인다. 처음과 끝은 가운데 점으로 막는다"""
    k = 4 * NC; V = [np.array([[0, 0, L[0][1]]])] + [np.c_[loop(i), np.full(k, h)] for i, h, _ in L] + [np.array([[0, 0, L[-1][1]]])]; j = np.arange(k); q = (j + 1) % k; F, M = [np.stack([0 * j, 1 + j, 1 + q], 1)], [np.full(k, L[0][2])]
    for m, (_, _, c) in enumerate(L[:-1]): a, b = 1 + m * k, 1 + (m + 1) * k; F += [np.stack([a + j, b + j, b + q], 1), np.stack([a + j, b + q, a + q], 1)]; M.append(np.full(2 * k, c))
    a = 1 + (len(L) - 1) * k; F.append(np.stack([a + j, 0 * j + a + k, a + q], 1)); M.append(np.full(k, L[-1][2])); return np.concatenate(V), np.concatenate(F), np.concatenate(M)
def torus(c, rx_, ry_, r, m=14, n=6): a, b = np.repeat(np.arange(m) / m * 2 * np.pi, n), np.tile(np.arange(n) / n * 2 * np.pi, m); V = np.stack([(rx_ + r * np.cos(b)) * np.cos(a), (ry_ + r * np.cos(b)) * np.sin(a), r * np.sin(b)], 1) + c; i, j = np.repeat(np.arange(m), n), np.tile(np.arange(n), m); q = np.stack([i * n + j, (i + 1) % m * n + j, (i + 1) % m * n + (j + 1) % n, i * n + (j + 1) % n], 1); return V, np.concatenate([q[:, :3], q[:, [0, 2, 3]]])
def join(*G):
    V, F, M, o = [], [], [], 0
    for v, f, m in G: V.append(v); F.append(f + o); M.append(np.broadcast_to(m, len(f))); o += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(M)
def label(R, d, w, h): a = np.concatenate([np.linspace(q, q + math.pi / 2, 4) for q in (0, math.pi / 2, math.pi, 1.5 * math.pi)]); c = np.repeat([(1, 1), (-1, 1), (-1, -1), (1, -1)], 4, 0); p = c * (w - .016, h - .016) + .016 * np.stack([np.cos(a), np.sin(a)], 1); v = np.concatenate([[[0, 0, d]], np.c_[p, np.full(16, d)]]) @ R.T; j = np.arange(16); return v, np.stack([0 * j, 1 + j, 1 + (j + 1) % 16], 1), 3
GOLD, RIM, LIDM, PINK = P.clay('can', (1., .60, .10), .30, .46), P.clay('rim', (.86, .92, 1.), .30, .52), P.clay('lid', (1., .74, .24), .30, .66), P.clay('ham', (1., .30, .38), .5, .60); MATS = [GOLD, RIM, LIDM, PINK]
side = [(.0, CH - .014, 1), (.007, CH - .019, 0), (.007, -CH + .019, 0), (.0, -CH + .014, 1), (.0, -CH + .003, 1), (.005, -CH, 1), (.016, -CH, 1), (.021, -CH + .008, 2)]; walls = [label(rx(rad(90)), CD - .003, .080, .036), label(rx(rad(-90)) @ rz(rad(180)), CD - .003, .080, .036), label(ry(rad(90)) @ rz(rad(90)), CW - .003, .042, .036), label(ry(rad(-90)) @ rz(rad(90)), CW - .003, .042, .036)]
CAN = join(solid([(.044, CH - .008, 1), (.040, CH - .003, 1), (.034, CH - .003, 1), (.030, CH - .008, 2), (.021, CH - .008, 1), (.016, CH, 1), (.005, CH, 1), (.0, CH - .003, 1)] + side), (*torus((.026, 0, CH + .001), .036, .030, .0072), 1), (*torus((-.024, 0, CH - .001), .012, .010, .007, 10, 5), 1), *walls); CAN[2][:4 * NC] = 2
OPEN = join(solid([(.022, CH - .070, 0), (.021, CH - .008, 1), (.016, CH, 1), (.005, CH, 1), (.0, CH - .003, 1)] + side), *walls)
u_ = np.linspace(0, 1, 34); a_ = -.5 * math.pi + 2 * math.pi * 1.55 * u_; r_ = .043 - .026 * u_; cy, cz = CD + .034, CH + .040; sp = np.stack([cy - 1.0 * r_ * np.sin(a_ + math.pi) * 0 + r_ * np.cos(a_), cz + r_ * np.sin(a_)], 1); V = np.concatenate([np.c_[np.full(34, x), sp] for x in (-.098, .098)]); j = np.arange(33); f_ = np.concatenate([np.stack([j, j + 34, j + 35], 1), np.stack([j, j + 35, j + 1], 1)]); CURL = (np.concatenate([V, V + [0, .0015, .0015]]), np.concatenate([f_, f_[:, ::-1] + 68]), np.concatenate([np.full(66, 1), np.full(66, 2)]))
can = K.mesh('can', CAN[0], CAN[1], GOLD); TIN = empty('tin'); q = K.mesh('open', OPEN[0], OPEN[1], GOLD); Q.paints(q, MATS, OPEN[2]); q.parent = TIN; q = K.mesh('curl', *CURL[:2], GOLD); Q.paints(q, MATS, CURL[2]); q.parent = TIN
HAM = empty('ham'); meat, fat = P.clay('meat', (1., .34, .44), .4, .80), P.clay('fat', (1., .80, .78), .4, 1.1); [rbox('meat', h, .016, meat, l, HAM) for h, l in (((.064, .064, .062), (-.036, 0, 0)), ((.0135, .064, .062), (.047, 0, 0)), ((.0135, .064, .062), (.080, 0, 0)))]; rh = np.random.default_rng(3)
for k in range(16): q = lathe('fat', [(.001, .003), (.007, .002), (.009, 0), (.001, -.001)], fat, 'z', 8, parent=HAM); m_ = k % 4; x, y = rh.uniform(-.085, .012), rh.uniform(-.045, .045); q.location, q.rotation_euler = [((x, y, .062), (0, 0, 0)), ((x, y, .062), (0, 0, 0)), ((x, -.064, y), (rad(90), 0, 0)), ((-.100, y * .9, rh.uniform(-.04, .04)), (0, rad(-90), 0))][m_]
g = .006; LIE = rx(rad(90)); C0, R0 = [], []; back = {-3: 8, -2: 11, -1: 13, 0: 15, 1: 13, 2: 11, 3: 8}
for i, h in back.items():
    for j in range(h): C0.append((i * (2 * CW + g), .255, CH + j * (2 * CH + g))); R0.append(np.eye(3))
for y in (.085, -.052):                                                                 # 앉는 자리와 팔걸이: 뚜껑이 앞을 본다
    for i in range(-3, 4):
        for j in range(4 if abs(i) == 3 else 2): C0.append((i * (2 * CW + g), y, CD + j * (2 * CD + g))); R0.append(LIE)
C0 = np.array(C0); n = len(C0); rg = np.random.default_rng(6); C0 += rg.normal(0, .003, (n, 3)) * (1, 1, 0); R0 = np.stack([rz(rad(a)) @ r for a, r in zip(rg.normal(0, 1.8, n), R0)]); CANS = Q.Many(n, can, 'cans'); Q.paints(CANS.o, MATS, np.tile(CAN[2], n)); MID = int(np.argmin(np.abs(C0 - (0, -.052, CD)).sum(1)))
# 무너진 자리: 낮은 언덕. 안쪽일수록 높다
o = np.argsort(np.hypot(C0[:, 0], .3) + .25 * C0[:, 2] / 2 + rg.uniform(0, .5, n)); rank = np.empty(n, int); rank[o] = np.arange(n); rad_ = 1.62 * np.sqrt((rank + .5) / n); ang = rank * 2.39996; X1 = np.stack([rad_ * np.cos(ang) * 1.0, .02 + rad_ * np.sin(ang) * .52, np.zeros(n)], 1); hill = lambda x, y: .60 * np.exp(-((x / .72) ** 2 + ((y - .05) / .45) ** 2)); X1[:, 2] = .072 + hill(X1[:, 0], X1[:, 1]) * rg.uniform(.55, 1., n)
keep = np.hypot(X1[:, 0] / .34, (X1[:, 1] + .10) / .30) < 1; X1[keep, 1] += .34; X1[keep, 0] *= 1.5; AX, OM = rg.normal(0, 1, (n, 3)), rg.uniform(4.0, 9.5, n) * rg.choice([-1, 1], n); T0 = FALL + .17 * (1 - C0[:, 2] / C0[:, 2].max()) + rg.uniform(0, .10, n); HOP = rg.uniform(.10, .55, n); Gv = 13.; V0 = np.sqrt(2 * Gv * HOP); TF = (V0 + np.sqrt(V0 ** 2 + 2 * Gv * np.maximum(C0[:, 2] - X1[:, 2], 0.) + 1e-6)) / Gv; TF = np.minimum(TF, .66); V0 = (X1[:, 2] - C0[:, 2] + .5 * Gv * TF ** 2) / TF
ONE = int(np.argmin(np.abs(C0 - (2 * (2 * CW + g), -.052, CD + 2 * CD + g)).sum(1)))                                       # 먼저 삐죽 빠지는 하나
def cans(t):
    a = np.clip(t - T0, 0, None); u = np.minimum(a / TF, 1.); p = C0 + (X1 - C0) * u[:, None]; p[:, 2] = np.where(a < TF, C0[:, 2] + V0 * a - .5 * Gv * a ** 2, X1[:, 2]); b = np.clip((a - TF) / .16, 0, 1); p[:, 2] += .055 * 4 * b * (1 - b) * (a > TF); w = np.minimum(a, TF * 1.12 + .03); R = np.einsum('nij,njk->nik', Q.spin(AX, OM * w), R0)
    sl = ease(t, SLIP, FALL) * (t < T0[ONE] + 9); p[ONE, 1] -= .16 * sl * (1 - u[ONE]); sh = (t > SLIP) * (t < FALL + .2) * .012; p += np.stack([np.sin(t * 95 + C0[:, 2] * 9), 0 * C0[:, 0], 0 * C0[:, 0]], 1) * sh * (1 - u)[:, None] * C0[:, 2:3]
    put(TIN, p[MID] + [0, -.030 * (1 - u[MID]), .016 * (1 - u[MID])], R[MID], 1.22); k = np.ones(n); k[MID] = 1e-4; CANS.go(p, R, k); return p[MID], R[MID]
# ---------------------------------------------------------------- 앉은 사람: 자줏빛 외투에 금띠
M = A.actor('man', h=1.52, wear='suit pants', hair='short', top=(.95, .97, 1.), bottom=(.10, .36, 1.), shoes=(1., .30, .22), hair_col=(.24, .13, .09), glow=.30, name='king')
CR = K.mesh('crown', *(lambda k: (lambda a, z, r: (np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), z], 1), np.stack([r * np.cos(a), r * np.sin(a), 0 * z - .035], 1)]), np.stack([np.arange(k), (np.arange(k) + 1) % k, (np.arange(k) + 1) % k + k, np.arange(k) + k], 1)))(np.arange(k) / k * 2 * np.pi, np.where(np.arange(k) % 6 < 1, .085, np.where(np.arange(k) % 6 == 3, .012, np.where((np.arange(k) % 6 == 1) | (np.arange(k) % 6 == 5), .061, .036))), np.where(np.arange(k) % 6 < 1, .112, .106)))(42), P.clay('crown', (1., .74, .20), .3, .9), smooth=False); CR.modifiers.new('s', 'SOLIDIFY').thickness = .012; Q.bake(CR)
# ---- 자랑하는 포크: 커다란 분홍 햄 한 조각을 꽂아 왕의 지팡이처럼 든다
from shapely.geometry import box as Bx, Point as Pt, Polygon as Pg
from shapely.ops import unary_union as UU
FORK = empty('fork'); rnd = lambda g, r: g.buffer(-r).buffer(2 * r).buffer(-r)
def flat(name, g, y, mat, d=.03): o = K.shape(name, g, d, .004, 2, mat); o.parent = FORK; o.rotation_euler = (rad(90), 0, 0); o.location = (0, y, 0); return o
flat('fork', UU([Bx(-.020, -.34, .020, .46), rnd(UU([Bx(-.115, .46, .115, .56), Pg([(-.02, .40), (.02, .40), (.115, .50), (-.115, .50)])]), .012)] + [Bx(x - .017, .50, x + .017, .84).union(Pt(x, .84).buffer(.017)) for x in (-.098, 0, .098)]), .0, P.clay('steel', (.86, .90, .96), .3, .5))
SL = Bx(-.19, .50, .19, .78).buffer(-.07).buffer(.07); flat('rind', SL.buffer(.022), -.05, P.clay('rind', (.80, .16, .20), .5, .5), .04); flat('slice', SL, -.085, P.clay('slice', (1., .42, .48), .5, .7), .04)
for x, y, r in ((-.11, .70, .024), (.06, .72, .018), (.12, .60, .026), (-.05, .58, .020), (.00, .65, .014), (-.14, .59, .013)): flat('fatd', Pt(x, y).buffer(r, 12), -.115, P.clay('fatd', (1., .90, .86), .5, .9), .02)
def man(t):
    wv = math.sin(2 * math.pi * t * 4.2); seat = 2 * (2 * CD + g) + .02
    sit = dict(hip=(0, -.02, seat / 1.52 - .425), lean=(-3 + 1.5 * wv, 7), hunch=8., head=(16, -14, -34 + 7 * wv), foot_r=(.265, .200, 0, 0), foot_l=(-.265, .210, 0, 0), toe=34., arm_l=(40, 26, 104, 0), arm_r=(60, 10, 70, 0), yaw=0., twist=0., fk_r=0., fk_l=0., leg_r=(88, 12, 60, 0, 0), leg_l=(88, 12, 60, 0, 0))
    air = dict(hip=(0, -.02, -.02), lean=(-22, 0), hunch=0., head=(-26, 0, 0), arm_l=(150, 60, 10, 0), arm_r=(150, 60, 10, 0), fk_r=1., fk_l=1., leg_r=(98, 30, 20, 0, 0), leg_l=(98, 30, 20, 0, 0)); end = dict(hip=(0, .04, -.330), lean=(-24, 0), hunch=6., head=(20, -10, -14 + 6 * wv), fk_r=1., fk_l=1., leg_r=(116, 24, 6, 10, 0), leg_l=(108, 30, 10, 10, 0), arm_l=(40, 60, 90, 0))
    d = keyed(t, (0, sit), (SLIP, sit), (SLIP + .08, {**sit, 'head': (30, 0, 0), 'lean': (6, 0)}), (FALL, {**sit, 'head': (30, 0, 0), 'lean': (6, 0)}), (FALL + .13, air), (FALL + .40, {**end, 'hip': (0, .04, -.350)}), (FALL + .50, end)); M.pose(at=(0, .02, 0), face=0., lag=(0, 0, .05 * (FALL + .05 < t < FALL + .35)), **d); h = M.get('head'); c = M.get('chest')
    on = 1 - ease(t, SLIP, SLIP + .06) + ease(t, FALL + .46, FALL + .58)
    if on > .01: q = np.array([-.47, -.30, -.02 + .055 * wv]) if t < FALL else np.array([-.44 + .10 * wv, -.18, .16]); tg = c + q; p0 = M.get('hand.r'); M.hand('r', p0 * (1 - on) + tg * on, grip='fist', fingers=(.9, -.4, .1), thumb=(0, 0, 1))
    if t < SLIP: M.hand('l', h + [.10, -.105, -.05], grip='open', fingers=(-.5, -.1, .9), thumb=(-.2, -.6, .5))
    fa = ease(t, FALL, FALL + .20) * (1 - ease(t, FALL + .40, FALL + .60)); put(FORK, M.get('hand.r') + [0, -.07, 0], ry(rad((-9 + 3 * wv) * (1 - ease(t, FALL + .40, FALL + .60)) + (-12 + 15 * wv) * ease(t, FALL + .40, FALL + .60) - 40 * fa)), 1.)
    hr = M.R[A.BI['hea']]; fly = ease(t, FALL + .05, FALL + .30); top = h + hr @ np.array([0, 0, .085 * 1.52]); q = max(t - FALL - .05, 0); hop = .42 * 4 * np.clip(q / .50, 0, 1) * (1 - np.clip(q / .50, 0, 1)); tl = 16 * ease(q, .4, .5); put(CR, top + [-.070 * ease(q, .1, .5), 0, hop + .012 - .020 * ease(q, .4, .5)], hr @ ry(rad(8 + tl + 360 * ease(q, 0, .50))), 1.0)
    return h, hr, top
POP, LAND = FALL + .04, FALL + .56
def meatfly(t, tin, h, hr, top):
    """열린 통의 햄: 와르르할 때 툭 튀어나와 머리 위, 왕관 옆에 얹힌다"""
    c, Rc = tin; k = 1.18; a = c + [0, -.030, .016] + Rc @ np.array([0, 0, .070]); goal = top + hr @ np.array([-.112, -.01, .046]); R1 = hr @ ry(rad(-27)); u = np.clip((t - POP) / (LAND - POP), 0, 1)
    if t < POP: put(HAM, a, Rc, k); return
    p = np.array([0, -.052 - .100, CD + .016]) * (1 - u) + goal * u + np.array([0, -.38, 0]) * math.sin(math.pi * u); p[2] += 4.2 * u * (1 - u); q = 1.5 * math.exp(-max(t - LAND, 0) * 11) * math.cos((t - LAND) * 42) if t > LAND else 0.; put(HAM, p, ry(rad(-360 * (1 - u))) @ (LIE if u < .5 else R1), k * np.array([1 + .11 * q, 1 + .07 * q, 1 - .17 * q]))
def pose(t): c = cans(t); meatfly(t, c, *man(t))
if __name__ == '__main__': P.write('c11-ham', DUR, pose, only=([float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0, .25, .5, .84, 1.0, 1.1, 1.2, 1.3, 1.45, 1.6, 1.8, 1.95]) if '--try' in sys.argv else None, cols=5)
