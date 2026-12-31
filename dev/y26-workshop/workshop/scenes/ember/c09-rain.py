"""c09-rain: 갈라진 땅에 쪼그린 여덟 사람. 첫 빗방울이 한 사람의 머리에 톡 -> 손바닥을 펴 보고 하늘을 본다 -> 비가 쏟아지고 다 같이 일어나 춤춘다. 그 사이 땅은 젖어 붙고 금 사이로 새싹이 돋는다"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, math
from scipy.spatial import Voronoi
DUR = 3.4; E, KY = P.ease, P.keys; r = np.random.default_rng(9); rad = math.radians
T1, T2, TR, TD, B = .46, .90, 1.44, 1.72, .42                                                                                              # 첫 방울, 손바닥의 둘째 방울, 일어서는 때, 춤의 첫 박, 한 박
CUES = [(T1, 'drop'), (T2, 'drop'), (1.12, 'drops'), (TR, 'rain'), *[(round(TD + B * k, 2), 'splash') for k in range(4)], (3.0, 'cheer')]
P.stage(wide=19.2, at=(0, 0, .845), size='band', pitch=14, key=0, rim=0, fill=0)
LI = [(K.light('SUN', loc, (0, 0, 0), e, c, s, cam=False), e, w) for loc, e, w, c, s in (((-4, -5, 5), 3.0, 2.0, (1, .88, .70), 12), ((6, 5, 3), 4.8, 2.6, (1, .80, .52), 8), ((-6, 5, 2.5), 1.6, 4.6, (.66, .82, 1), 8), ((1, -8, 2), .9, 1.1, (1, 1, 1), 30))]      # 마를 때의 세기, 젖은 뒤의 세기

class Pl(A.Actor):
    def _hair(s, kind):
        """밀짚모자"""
        if kind != 'straw': return super()._hair(kind)
        e = s.e; super()._hair('short'); V, F = A.ball((0, 0, 0), (.172, .180, .011), 30, 9); q = np.hypot(V[:, 0], V[:, 1]) / .176; V[:, 2] -= .030 * q ** 2 - .006 * np.sin(5 * np.arctan2(V[:, 1], V[:, 0])) * q ** 2; s.add(((V + (0, 0, .126)) * e, F), 'hea', 'hat'); V, F = A.ball((0, -.002, .122), (.088, .096, .076), 24, 13); s.add((V * e, F), 'hea', 'hat')
        a = np.arange(28) / 28 * 2 * np.pi; V = np.concatenate([np.stack([.0905 * k * np.cos(a), .0985 * k * np.sin(a) - .002, 0 * a + z], 1) for z, k in ((.126, .97), (.128, 1.01), (.150, .985), (.152, .93))]); i = np.arange(28); j = (i + 1) % 28; s.add((V * e, np.concatenate([np.stack(x, 1) for q in range(3) for x in ((i + 28 * q, j + 28 * q, j + 28 * (q + 1)), (i + 28 * q, j + 28 * (q + 1), i + 28 * (q + 1)))])), 'hea', 'scarf')
class Bits:
    """작은 그물 하나를 n 번. put(자리, 크기, 세로 배율)"""
    def __init__(s, name, n, mat, geo): s.V, s.F = geo; k = len(s.V); s.o = K.mesh(name, r.normal(size=(n * k, 3)), (s.F[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, s.F.shape[1]), mat)
    def put(s, C, R, Z=1.): R = np.asarray(R, float); C = np.where((R < .004)[:, None], (0., 0., -60.), C); S = np.stack([R, R, R * Z], 1); K.move(s.o, (C[:, None] + s.V[None] * S[:, None]).reshape(-1, 3))
def ring(q=.16, n=20, m=5):
    a, b = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.arange(m) / m * 2 * np.pi, indexing='ij'); V = np.stack([np.cos(a) * (1 + q * np.cos(b)), np.sin(a) * (1 + q * np.cos(b)), q * np.sin(b)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); f = lambda x, y: (x % n) * m + y % m; return V, np.stack([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], -1).reshape(-1, 4)
def tint(o, i, c, glow=None, rough=None):
    for n in o.data.materials[i].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = n.inputs['Emission Color'].default_value = (*c, 1)
            if rough is not None: n.inputs['Roughness'].default_value = rough

# ---- 갈라진 땅: 보로노이 조각마다 가장자리가 말려 올라간 흙판
HXY = np.array([(x * .66 + (j % 2) * .33, j * .50) for j in range(-6, 8) for x in range(-18, 19)]) + r.uniform(-.17, .17, (14 * 37, 2)); vo = Voronoi(HXY); nz = lambda p: p + np.stack([.028 * np.sin(p[:, 1] * 17 + 3 * p[:, 0]) + .018 * np.sin(p[:, 0] * 31 + 1), .028 * np.sin(p[:, 0] * 15 - 4 * p[:, 1]) + .018 * np.sin(p[:, 1] * 29 + 2)], 1); PL = []
for c, k in zip(HXY, vo.point_region):
    g = vo.regions[k]; ed = 9.15 - .5 * r.random() - .25 * abs(c[1])
    if -1 in g or not g or abs(c[0]) > ed or not -.74 < c[1] < 1.42: continue
    p = vo.vertices[g]; p = np.concatenate([p[i] + (p[(i + 1) % len(p)] - p[i]) * np.linspace(0, 1, 4)[:3, None] for i in range(len(p))]); a = np.arctan2(*(p - c).T[::-1]); PL.append((c, nz(p[np.argsort(a)]), r.uniform(-.008, .008), r.uniform(.7, 1.3)))
F_, o_, GR = [], 0, []
for c, p, h, w in PL:
    n = len(p); i = np.arange(n); j = (i + 1) % n
    for a in range(3): F_ += [(o_ + a * n + x, o_ + a * n + y, o_ + (a + 1) * n + y, o_ + (a + 1) * n + x) for x, y in zip(i, j)]
    F_ += [(o_ + 3 * n + x, o_ + 3 * n + y, o_ + 4 * n, o_ + 4 * n) for x, y in zip(i, j)]; o_ += 4 * n + 1
def plates(gap, curl):
    V = []
    for c, p, h, w in PL:
        d = p - c; L = np.linalg.norm(d, axis=1)[:, None]; f = lambda g: c + d * np.maximum(1 - g / L, .2); V += [np.c_[f(gap), np.full(len(p), -.06)], np.c_[f(gap), h + curl * w * (1 + .3 * np.sin(np.arctan2(d[:, 1], d[:, 0]) * 3 + h * 90))], np.c_[f(gap + .085), np.full(len(p), h + curl * w * .22)], np.c_[f(gap + .20), np.full(len(p), h)], np.array([[*c, h]])]
    return np.concatenate(V)
F3 = [tuple(dict.fromkeys(f)) for f in F_]; ground = K.mesh('ground', plates(.05, .05), F3, P.clay('ground', (.86, .54, .24), .8, .05), False); DRY, WET = np.array([.90, .55, .24]), np.array([.20, .090, .040])

# ---- 새싹: 금이 만나는 자리에서 돋는 두 잎
vv = vo.vertices; vv = vv[(np.abs(vv[:, 0]) < 8.6) & (vv[:, 1] > -.62) & (vv[:, 1] < 1.1)]; vv = vv[r.permutation(len(vv))[:62]]; L1, G1 = A.ball((0, 0, 0), (.42, .15, .06), 12, 7); st, sg = A.limb(1., ((0, .045), (1, .06)), 6); st[:, 2] += 1; tl = lambda g: L1 @ A.ry(rad(-34 * g)).T @ A.rz(0).T + (.36 * g, 0, 1.16); sprout = Bits('sprout', len(vv), P.clay('sprout', (.20, .80, .10), .5, .35), (np.concatenate([st, tl(1), tl(-1)]), np.concatenate([np.array([q for f in sg for q in ((f[0], f[1], f[2]), (f[0], f[2], f[-1]))]), *[np.array([q for f in G1 for q in ((f[0], f[1], f[2]), (f[0], f[2], f[-1]))]) + len(st) + len(L1) * k for k in (0, 1)]]))); sh, sd_ = r.uniform(.10, .19, len(vv)), 2.0 + .5 * r.random(len(vv)) + .03 * np.abs(vv[:, 0])

# ---- 사람
S_ = dict(skin=(.95, .58, .40), glow=.06); STRAW = (.98, .70, .26)
W = [dict(kind='man', h=1.60, wear='shirt pants', hair='straw', top=(.97, .95, .88), bottom=(.40, .52, .74), scarf=(.86, .16, .10)), dict(kind='woman', h=1.54, wear='tee pants', hair='bun', top=(.98, .36, .46), bottom=(.56, .40, .74), hair_col=(.16, .09, .06)), dict(kind='kid', h=1.18, wear='tee shorts', hair='short', top=(1., .76, .10), bottom=(.18, .42, .90)), dict(kind='man', h=1.60, wear='tee pants', hair='straw', top=(1., .42, .08), bottom=(.92, .86, .72), scarf=(.20, .50, .86)),
     dict(kind='woman', h=1.56, wear='shirt skirt', hair='long', top=(.98, .97, .92), bottom=(.95, .26, .20), hair_col=(.13, .07, .05)), dict(kind='man', h=1.55, wear='tee shorts', hair='short', top=(.34, .80, .42), bottom=(.95, .88, .70), hair_col=(.12, .07, .05)), dict(kind='kid', h=1.22, wear='tee skirt', hair='ponytail', top=(.98, .50, .74), bottom=(.98, .95, .88), hair_col=(.24, .12, .06)), dict(kind='man', h=1.58, wear='shirt pants', hair='straw', top=(.92, .20, .16), bottom=(.72, .60, .40), scarf=(.96, .92, .80))]
WHO = [Pl(name=f'p{i}', hat=STRAW, shoes=(.60, .44, .30), **S_, **w) for i, w in enumerate(W)]; XI = np.array([-8.0, -5.75, -3.55, -1.25, 1.05, 3.35, 5.55, 7.85]); YI = np.array([.10, -.12, .14, -.10, .12, -.10, .10, -.06]); FI = [38, -34, 48, 32, -40, 36, -44, -30]; HERO = 3; dist = np.abs(np.arange(8) - HERO); D0 = np.where(dist == 0, T1, 1.0 + .055 * dist); UPT = TR + .028 * dist; ph = r.uniform(0, 6.28, 8)
def mix(a, q0, q1, w):
    q = dict(q1)
    for k, v in q1.items():
        u = q0.get(k, v)
        if isinstance(v, str) or v is None: q[k] = v if w > .5 else u
        else: m = np.asarray(u, float) * (1 - w) + np.asarray(v, float) * w; q[k] = float(m) if m.ndim == 0 else tuple(m)
    a.world = {}; a.Rh, a.pw = {}, {}; a.q = q; return a._apply()

# ---- 물: 굵은 첫 방울, 빗줄기, 튀는 물, 동그라미
CY = (.40, .78, 1.); big = Bits('big', 9, P.clay('big', CY, .2, 1.5), A.ball((0, 0, 0), 1., 12, 9)); NR_ = 190; TT = .34; rs = np.sort(1.22 + .62 * r.random(NR_) ** .8); rz = np.random.default_rng(21).random(NR_) ** 1.5 * .55; rk = r.random((NR_, 9)); ry_ = np.where(np.arange(NR_) % 5 == 0, r.uniform(-.80, -.45, NR_), r.uniform(.30, 1.55, NR_)); rain = Bits('rain', NR_, P.clay('rain', CY, .2, 1.1), A.ball((0, 0, 0), 1., 7, 6)); rip = Bits('rip', NR_, P.clay('rip', (.62, .88, 1.), .3, .9), ring()); NS = 9; spl = Bits('spl', 8 * NS + 14, P.clay('spl', (.62, .88, 1.), .2, 1.1), A.ball((0, 0, 0), 1., 8, 6)); sa = r.uniform(0, 6.28, (8, NS)); sv = r.uniform(.6, 1.2, (8, NS))
def pose(t):
    wet = E(t, 1.40, 2.10); [setattr(o.data, 'energy', a + (b - a) * wet) for o, a, b in LI]; K.move(ground, plates(.058 - .044 * E(t, 1.5, 2.5), .052 - .036 * wet)); tint(ground, 0, DRY * (1 - wet) + WET * wet, rough=.85 - .45 * wet); g = np.clip((t - sd_) / .30, 0, 1); g = g * (1 + .35 * np.sin(np.pi * g)); sprout.put(np.c_[vv, np.full(len(vv), -.03)], sh * g)
    hand = None; feet = []; bt = (t - TD) / B; te = 3.0
    for i, a in enumerate(WHO):
        h, hero = a.h, i == HERO; d = D0[i]; s = 1 if FI[i] > 0 else -1; br = math.sin(2 * math.pi * .8 * t + ph[i]); see = E(t, d + .02, d + .16) if not hero else E(t, d + .02, d + .10) * (1 - E(t, .66, .80)) + E(t, 1.02, 1.18); palm = E(t, .58, .80) if hero else E(t, d + .10, d + .30); jolt = math.exp(-((t - d - .05) / .05) ** 2); up = E(t, UPT[i], UPT[i] + .24)
        # 쪼그려 앉음 -> 톡 -> 손바닥을 펴고 올려다봄
        look = -34 * see + (26 if not hero else 30) * (1 - see); reach = np.array([.085, .245, .015]); a.pose(at=(XI[i], YI[i], 0), face=FI[i], hip=(0, -.075, -.262 + .004 * br), lean=(38 - 12 * see - 5 * palm + 5 * jolt, 0), hunch=24 - 14 * see, head=(look - 14 * jolt, 0, 0), arm_r=(64, 4, 58, 0), arm_l=(64, 4, 62, 0), foot_r=(.062, .02, 0, -20), foot_l=(-.062, -.02, 0, -20), toe=14., to_r=(*reach, palm), in_r='c', el_r=(.7, -.2, -.7), dir_r=A._d((0, 1, .10), (1, 0, .15)), grip_r='open'); q = dict(a.q)
        # 일어나 두 팔을 하늘로 -> 박자마다 좌우로 뛰며 춤 -> 마지막은 하늘을 안은 채 멈춤
        if up > 0:
            z = math.sin(math.pi * bt) if t > TD else 0.; c = abs(z); m = 1 if i % 2 else -1; z *= m; end = E(t, te - .06, te + .10); go = E(t, TD - .10, TD + .12) * (1 - end); kid = a.kind == 'kid'; spin = 360 * m * E(t, TD + B * 1.0, TD + B * 2.6) if i in (2, 5) else 0.; k_ = E(t, te - .02, te + .12)
            dq = dict(at=(XI[i] + .05 * z * go, YI[i], 0), face=FI[i] * (1 - .55 * up) + spin, hip=(.050 * z * go, 0, -.030 * (1 - c) * go - .020 * end), lift=(.085 + .05 * kid) * c * go, lean=(-7 - 4 * end, -13 * z * go + 7 * m * end), twist=16 * z * go, head=(-20 - 8 * end, 9 * z * go, 0), arm_r=(150 + 12 * z * go, 34 + 22 * z * go + 20 * end, 16 - 10 * end, 0), arm_l=(150 - 12 * z * go, 34 - 22 * z * go + 20 * end, 16 - 10 * end, 0), foot_r=(.075, 0, .17 * max(z, 0) * go + (.15 * k_ if m > 0 else 0), -34 * max(z, 0) * go - (30 * k_ if m > 0 else 0)), foot_l=(-.075, 0, .17 * max(-z, 0) * go + (.15 * k_ if m < 0 else 0), -34 * max(-z, 0) * go - (30 * k_ if m < 0 else 0)), grip_r='open', grip_l='open', toe=14.)
            a.pose(**dq); mix(a, q, dict(a.q), up) if up < 1 else None
        hand = a.get('hand.r') if hero else hand; feet.append((XI[i], YI[i]))
    # 첫 방울들
    top = WHO[HERO].get('head') + (0, -.02, .13 * WHO[HERO].h); C, R = [], []; drop = lambda p, d, z0=1.98, v=.30: (np.array([p[0], p[1], p[2] + (z0 - p[2]) * (1 - np.clip((t - d + v) / v, 0, 1) ** 1.6)]), (.092 if d in (T1, T2) else .070) * float(P.ease(t, d - v, d - v + .08)) * (d - v < t < d))
    HT = (XI[HERO] + .06, YI[HERO] - .30, 1.02) if t < T1 else top
    for p, d in [((XI[HERO] + .22, YI[HERO] - .28, .98), T1), (hand + (0, 0, .03), T2)] + [((XI[i] + .2 * np.sign(FI[i]), YI[i] - .25, .62 * WHO[i].h), D0[i]) for i in range(8) if i != HERO]: q, w = drop(p, d); C.append(q); R.append(w)
    big.put(np.array(C), np.array(R), 1.7)
    # 빗줄기와 동그라미
    n = np.floor((t - rs) / TT); u = (t - rs) / TT - n; x = -9.2 + 18.4 * rk[np.arange(NR_), (n.astype(int)) % 9]; on = t > rs; zz = 2.62 * (1 - u) + .10; zt = .82 + (1.2 - .242 * ry_) / .970 - .20 - rz; rain.put(np.c_[x, ry_, zz], np.where(on, .021, 0) * P.ease(zt - zz, 0, .25), 8.); xp = -9.2 + 18.4 * rk[np.arange(NR_), (n.astype(int) - 1) % 9]; rip.put(np.c_[xp, ry_, np.full(NR_, .035)], np.where((t > rs + TT) & (u < .8) & (np.abs(xp) < 8.8), .03 + .12 * u, 0) * (u < .75), .35)
    # 발밑에서 튀는 물
    C, R = [], []; k = math.floor(bt) if t > TD - .02 else -9; w = (bt - k) * B if k > -9 else 9.
    for i in range(8):
        for j in range(NS): v = sv[i, j]; C.append((XI[i] + math.cos(sa[i, j]) * (.10 + 1.3 * v * w), YI[i] - .10 + math.sin(sa[i, j]) * (.06 + .6 * v * w), .05 + 2.3 * v * w - 7.5 * w * w)); R.append(.036 * (w < .30 * v + .05) * (t < 3.05))
    for (p, d) in ((((XI[HERO] + .22, YI[HERO] - .28, .98)), T1), (tuple(hand + (0, 0, .03)), T2)):
        for j in range(7): v = t - d; C.append((p[0] + math.cos(j * .9) * .9 * v, p[1] + math.sin(j * .9) * .5 * v, p[2] + (1.0 + .1 * j) * v - 5.5 * v * v)); R.append(.030 * (0 < v < .22))
    spl.put(np.array(C), np.array(R))
if __name__ == '__main__': P.write('c09-rain', DUR, pose, only=[.3, .8, 1.3, 2.0, 3.2] if '--try' in sys.argv else None, cols=1)
