"""10장(9월, 아시안게임 배드민턴): 머리를 묶은 선수가 높이 뛰어올라 활처럼 몸을 젖혔다가 내리꽂는다. 셔틀콕이 흰 줄을 그으며 바닥에 꽂히고, 내려선 선수가 라켓 쥔 주먹을 당기며 포효한다. 목에 금메달. 빨강 = 웃옷"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
SIZE_ = 'tall'; DUR = 4.0; TH, TF, TR, TM = 1.02, 1.16, 2.40, 2.80                                   # 치는 때, 바닥에 꽂히는 때, 포효, 메달
CUES = [(.42, 'jump'), (.98, 'whip'), (1.02, 'smash'), (1.16, 'thud'), (1.42, 'land'), (2.40, 'roar'), (2.80, 'medal')]
FL, H = 6.4, 58.; AK = FL + 2.5; GOLD, GOLD2, WHITE = (1., .60, .10), (.70, .32, .03), (1., .97, .90)
TEE = [(.074, -.030, 1), (.066, .040), (.062, .100), (.073, .160), (.084, .205), (.074, .255), (.045, .298), (.026, .322, 1), (-.028, .328, 1), (-.056, .302), (-.077, .250), (-.079, .190), (-.068, .120), (-.063, .050), (-.077, -.028, 1)]
F = Fig(H, 'f', torso=TEE, arm=(.035, .033, .026, .028, .0195), leg=(.066, .061, .040, .044, .0235), head=.92, hs=1.04, neck=.028, foot=1.02, ln=dict(th=.246, sh=.244, ua=.163, fa=.150, nl=.052))
tr = lambda q: curve(q, 6) - PIV
HAIR = [(.385, .700, 1), (.430, .80), (.370, .955), (.14, 1.055), (-.16, 1.045), (-.40, .92), (-.485, .72), (-.45, .50), (-.36, .355), (-.255, .30, 1), (-.16, .42), (-.02, .56), (.14, .66)]
FIST = [P(curve([(0, .15), (.20, .24), (.42, .27), (.52, .10), (.52, -.12), (.40, -.27), (.20, -.26), (0, -.14)]))] + [O(*q) for q in (((.50, .19), .105), ((.575, .065), .108), ((.565, -.07), .104), ((.49, -.19), .095))] + [T([(.16, .18), (.36, .345), (.60, .315)], (.085, .078, .060))]
# ---------------------------------------------------------------- 자세(세상 각도: 0 앞, 90 위). ra 라켓이 뻗는 쪽. nf ff = 땅을 디딘 발목 자리
G0 = dict(nf=(29.5, AK, 0), ff=(16.5, AK, 0)); G1 = dict(nf=(38.5, AK, 0), ff=(18., AK + .6, -8))
K = [(0., dict(x=23., y=.462, lean=10, bend=8, head=-22, na=(-62, 40, 46), ra=66, fa=(-30, 28, 32), **G0, m=0.)),
     (.27, dict(x=22.4, y=.385, lean=28, bend=12, head=-40, na=(-126, -104, -98), ra=-172, fa=(-52, -6, 0), nf=G0['nf'], ff=(16.5, AK + 1.4, -16), m=0.)),
     (.2701, dict(x=22.4, y=.385, lean=28, bend=12, head=-40, na=(234, 256, 262), ra=188, fa=(-52, -6, 0), nf=G0['nf'], ff=(16.5, AK + 1.4, -16), m=0.)),     # 같은 자세, 팔은 뒤로 돌아 올라간다
     (.45, dict(x=26., y=.560, lean=2, bend=-2, head=-24, na=(196, 152, 152), ra=134, fa=(24, 46, 50), nl=(-84, -102, -34), fl=(-100, -118, -46), m=.1), 'i'),
     (.64, dict(x=31.4, y=.690, lean=-17, bend=-20, head=-18, na=(171, 106, 112), ra=112, fa=(38, 49, 54), nl=(-114, -180, -118), fl=(-86, -148, -88), m=.3), 'o'),
     (.95, dict(x=33.4, y=.708, lean=-22, bend=-25, head=-16, na=(167, 112, 118), ra=120, fa=(36, 45, 50), nl=(-124, -194, -132), fl=(-96, -164, -104), m=.45)),
     (1.02, dict(x=33.8, y=.672, lean=0, bend=8, head=4, na=(76, 68, 62), ra=44, fa=(-50, 20, 30), nl=(-94, -156, -104), fl=(-76, -128, -78), m=.9), 'i'),
     (1.12, dict(x=34.0, y=.600, lean=22, bend=26, head=10, na=(-4, -32, -38), ra=-60, fa=(-98, -24, -14), nl=(-56, -100, -36), fl=(-96, -138, -84), m=1.)),
     (1.42, dict(x=30.5, y=.425, lean=26, bend=20, head=-2, na=(-26, -8, -2), ra=22, fa=(-104, -30, -20), nf=(39.5, AK, 0), ff=(18.8, AK + 2.8, -34), m=.5), 'i'),
     (1.60, dict(x=30.8, y=.372, lean=31, bend=18, head=-8, na=(-30, -6, 2), ra=50, fa=(-104, -32, -22), nf=(39.5, AK, 0), ff=(18.8, AK + 3.2, -38), m=.4), 'o'),
     (2.02, dict(x=29.8, y=.455, lean=10, bend=10, head=4, na=(-56, 0, 8), ra=58, fa=(-108, -40, -32), nf=(39.5, AK, 0), ff=(18., AK + .6, -8), m=.2)),
     (2.22, dict(x=30.0, y=.436, lean=19, bend=17, head=20, na=(-58, 26, 32), ra=80, fa=(-112, -40, -32), nf=(39.5, AK, 0), ff=(18., AK + .6, -8), m=.15)),
     (2.40, dict(x=28.8, y=.464, lean=-9, bend=-14, head=-34, na=(2, 91, 95), ra=91, fa=(-138, -96, -92), nf=(39.5, AK, 0), ff=(18., AK + .6, -8), m=1.4), 'b'),
     (4.0, dict(x=28.8, y=.464, lean=-10, bend=-15, head=-36, na=(3, 93, 97), ra=93, fa=(-139, -97, -93), nf=(39.5, AK, 0), ff=(18., AK + .6, -8), m=1.4))]
def solve(k):
    """디딘 발 -> 다리의 각(공중 자세와 잇기 위해)"""
    q = dict(k); F.pose(at=(q['x'], FL), hip=(0, q['y']), lean=q['lean'], nf=q['nf'], ff=q['ff'])
    for w in 'nf': a, kn, an, fo = getattr(F, w + 'leg'); g = lambda v: math.degrees(math.atan2(v[1], v[0])); b1, b2 = g(kn - a), g(an - kn); q[w + 'l'] = (b1, b2 if b2 < 90 else b2 - 360, fo)
    return q
KA = [(k[0], {a: b for a, b in (solve(k[1]) if 'nf' in k[1] else k[1]).items() if a not in ('nf', 'ff')}, *k[2:]) for k in K]; KG = [[k for k in K if 'nf' in k[1] and lo <= k[0] <= hi] for lo, hi in ((0, .3), (1.4, 9))]
def pose(t):
    q = poses(t, *KA)
    if TH < t < 2.22: q['na'] = tuple(keys(t, (TH, (76, 68, 62)), (1.12, (-4, -32, -38)), (1.30, (-46, 14, 24)), (1.60, (-55, 26, 36), 'o'), (2.02, (-57, 20, 30)), (2.22, (-58, 26, 32)))); q['ra'] = float(keys(t, (TH, 44), (1.12, -60), (1.30, 58), (1.60, 86, 'o'), (2.02, 76), (2.22, 80)))     # 내려친 라켓을 몸 앞으로 거둔다(창 밖으로 나가지 않게)
    G = next((g for g in KG if g[0][0] <= t <= g[-1][0]), None); f = F; sk = .30 * math.sin(2 * math.pi * 12 * t) * ease(t, TR, TR + .1) * (1 - ease(t, 2.9, 3.5)); br = .7 * math.sin((t - 3.0) * 6.5) * ease(t, 3.0, 3.4); B = dict(at=(q['x'], FL), hip=(0, q['y']), lean=q['lean'], bend=q['bend'] + sk + br, head=q['head'] + sk * 2 - br, na=q['na'], fa=q['fa'])
    if G: e = [(k[0], {a: k[1][a] for a in ('nf', 'ff')}, *k[2:]) for k in G]; w = poses(t, *e); f.pose(**B, nf=w['nf'], ff=w['ff'])
    else: f.pose(**B, nl=q['nl'], fl=q['fl'])
    a = f.farm; d = .018 * H * f.f1 - .012 * H * f.u1; f.farm = (a[0] + d, a[1] + d, a[2] + d, a[3])
    f.grip = f.narm[2] + rot((.36 * f.L['hand'] * H, 0), f.narm[3]); f.ra = q['ra'] + sk * 3; f.tip = f.grip + rot((19.6 * RS, 0), f.ra); f.m = q['m']; return f
# ---------------------------------------------------------------- 물건
RS = H / 70.; quad = lambda a, b, ra, rb: (lambda n: np.array([a + n * ra, b + n * rb, b - n * rb, a - n * ra]))((lambda d: A_(-d[1], d[0]) / (np.linalg.norm(d) + 1e-9))(b - a)); hull = lambda *q: P(cv2.convexHull(np.float32(np.concatenate(q)))[:, 0].astype(float))
def racket(at, a):
    th = np.linspace(0, 2 * math.pi, 56, endpoint=False); e = lambda x, y: np.stack([19.6 + x * np.cos(th), y * np.sin(th)], 1); L = []
    for v in np.linspace(-.8, .8, 6): w = math.sqrt(1 - v * v); L += [T([(19.6 - 5.5 * w, 4.3 * v), (19.6 + 5.5 * w, 4.3 * v)], .10), T([(19.6 + 5.5 * v, -4.3 * w), (19.6 + 5.5 * v, 4.3 * w)], .10)]
    return place([P(e(6.1, 4.9)), X(e(5.3, 4.1))] + L + [T([(-2.4, 0), (5.0, 0)], (.85, .68)), T([(5, 0), (13.8, 0)], .34), P([(12.2, .3), (14.5, 1.8), (14.5, -1.8), (12.2, -.3)])], at, a, RS)
def shuttle(c, at, a, s=1.):
    """코르크가 +x 쪽을 본다"""
    y = np.linspace(2.75, -2.75, 11); sk = [(-.2, 1.05)] + [(-5.2 - (.55 if i % 2 else 0), v) for i, v in enumerate(y)] + [(-.2, -1.05)]; c.put(place([P(sk), O((.2, 0), 1.35)], at, a, s), CREAM, rim=.42, paper=False); c.put(place([T([(-.7, 1.1), (-.7, -1.1)], .22), T([(-3.0, 1.75), (-3.0, -1.75)], .13)] + [T([(-.9, v * .42), (-5.1, v)], .11) for v in (1.4, 0, -1.4)], at, a, s))
def net(c, sh):
    """멀리서 오른쪽 앞으로 다가오는 낮은 네트"""
    x0, x1 = 47.5, 76.; top = lambda x: 18.0 + (x - x0) * .26 + sh * math.sin((x - x0) * .5); bot = lambda x: 10.0 + (x - x0) * .02 + sh * .5 * math.sin((x - x0) * .5); xs = [x0 + (x1 - x0) * (i / 13.) ** 1.25 for i in range(14)]
    c.put([T([(x, bot(x)), (x, top(x))], .13) for x in xs] + [T([(x, bot(x) * (1 - v) + top(x) * v) for x in np.linspace(x0, x1, 14)], .13) for v in (0, .2, .4, .6, .8)], far(.42), paper=False); c.put([T([(x0, FL - 1), (x0, top(x0) + .6)], .62)], far(.30), paper=False); c.put([T([(x, top(x)) for x in np.linspace(x0, x1, 14)], np.linspace(.55, .85, 14))], (1., .90, .68), rim=.18, paper=False)
CT = pose(TH).tip.copy(); END = A_(58.6, FL + 1.6)
def bird(t):
    """셔틀콕의 자리와 각"""
    if t <= TH: u = (TH - t) / .62; return CT + (9.5 * u, 11.5 * u + 5 * u * u), -104 - 9 * math.sin(6 * t)
    d = END - CT; a = math.degrees(math.atan2(d[1], d[0]))
    if t <= TF: return CT + d * ((t - TH) / (TF - TH)), a
    x = t - TF; k = min(x / .46, 1); b = abs(math.sin(math.pi * min(x / .30, 1))) * 5.0 if x < .30 else 1.2 * math.sin(math.pi * k) * (x < .46); return END + (1.2 * k, b + .3), a + (-(a) - 24) * ease(x, .04, .44)
# ---------------------------------------------------------------- 선수
def shoe(c, f, w):
    """흰 밑창 한 줄: 맨발이 아니라 운동화"""
    a, k, b, fo = getattr(f, w + 'leg'); c.put([T(b + rot(np.array([(-.22, -.185), (.10, -.200), (.45, -.195), (.72, -.165)]) * f.L['foot'] * H * f.fs, fo), .26)], c.lit, paper=False)
def player(c, t):
    f = pose(t); h = H; hem = lambda w, u=.48: quad(lerp(f.hip, getattr(f, w + 'leg')[1], -.02), lerp(f.hip, getattr(f, w + 'leg')[1], u), .062 * h, .086 * h); slv = lambda w: P(quad(*(lambda a, e: (lerp(a, e, -.05), lerp(a, e, .62)))(*getattr(f, w + 'arm')[:2]), .045 * h, .054 * h))
    arm = lambda w, kind: f.armp(w, kind) if kind == 'open' else f.armp(w, 'fist')[:2] + place(FIST, getattr(f, w + 'arm')[2], getattr(f, w + 'arm')[3], f.L['hand'] * h * 1.02)
    r0 = f.hd(np.array([(-.43, .74)]) - PIV)[0]; v = (pose(t).hpv - pose(max(t - .07, 0)).hpv) / .07; f = pose(t); g = A_(-.35, -.9 + 1.0 * ease(t, .50, .66) * (1 - ease(t, 1.0, 1.1))) - np.clip(v * .022, -1.5, 1.5); g = g / (np.linalg.norm(g) + 1e-9); b0 = rot(A_(-.95, .32), -f.head); tail = path([r0, r0 + b0 * 1.7, r0 + b0 * 2.3 + g * 1.6, r0 + b0 * 2.2 + g * 4.0], 5)
    c.put(arm('f', 'fist' if t > 1.9 else 'open')); c.put([slv('f')], RED, paper=True, gap=.4)
    c.put(f.legp('f')); shoe(c, f, 'f'); c.put(f.legp('n'), gap=.5, over=f.legp('f'), free=[(f.hip, .19 * h)]); shoe(c, f, 'n'); c.put([hull(hem('n'), hem('f'))])
    c.put(f.neckp() + [P(f.hd(face('f', f.m))), P(f.hd(tr(HAIR))), O(r0, .020 * h), T(tail, np.interp(np.linspace(0, 1, len(tail)), (0, .25, .65, 1), (.75, 1.35, 1.25, .25)))])
    c.put(f.body() + [O(f.sh, .046 * h)], RED, paper=True, gap=.4); medal(c, f, t)
    c.put(racket(f.grip, f.ra)); c.put(arm('n', 'fist'), gap=.45); c.put([slv('n'), O(f.sh, .045 * h)], RED, gap=.45, paper=True, free=[(f.sh, .05 * h)]); return f
def medal(c, f, t):
    if t < TM - .22: return
    k = back(t, TM - .22, TM + .06, 1.2); dy = 34 * (1 - k); a, b = f.skin([(.034, .316), (-.022, .322)]); m = f.skin([(.030, .118)])[0]; up = A_(0, dy); L = lambda p, d: ribbon(path([p + up, lerp(p, m, .5) + up + (d, 0), m + up + (0, 2.4)], 6), .72)
    c.put([L(b, -.6), L(a, .5)], CREAM, paper=True); q = m + up; c.put([O(q, 3.2)], GOLD, rim=.42, paper=True); c.put([O(q, 2.45), X(disc_(q, 2.1))], GOLD2, paper=True); c.put([P(star(q, 1.4))], GOLD2, paper=True); w = ease(t, TM + .02, TM + .12)
    if w > 0: gl = .5 + .5 * math.sin((t - TM) * 7.5); c.light([O(q + (-1.1, 1.2), .70)], WHITE, a=.95 * w * gl, blur=.25, under=False)
def ribbon(p, w): d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-9); return P(np.concatenate([p + n * w, (p - n * w)[::-1]]))
disc_ = lambda c, r: np.stack([c[0] + r * np.cos(np.linspace(0, 2 * math.pi, 40)), c[1] + r * np.sin(np.linspace(0, 2 * math.pi, 40))], 1)
star = lambda c, r: np.array([c + rot((r if i % 2 == 0 else r * .45, 0), 90 + 36 * i) for i in range(10)])
def cam(t):
    z = keys(t, (0, 1.08), (.30, 1.08), (.66, .95), (1.30, .95), (2.30, 1.16), (4.0, 1.18)); x = keys(t, (0, 30.), (.30, 30.), (.66, 32.4), (.95, 32.6), (1.14, 36.0), (1.30, 36.4), (1.60, 36.6), (2.30, 34.6), (4., 34.6)); s = t - TF; qk = 1.1 * math.exp(-s / .11) * math.cos(2 * math.pi * 9 * s) if s > 0 else 0.
    return x, FL + (50 - FL) / z + qk, z
def draw(t):
    c = Cv((.46, .285, .120), ss=1.5); c.lit = np.array([1., .90, .66], np.float32); x = t - TF; c.cam = cam(t); g = ease(t, TR - .02, TR + .14); c.halo((31, 58), 40 + 5 * g, col=(1., .90, .66), a=.92 + .06 * g, k=2.6)
    net(c, .9 * math.exp(-x / .25) * math.sin(2 * math.pi * 6 * x) if x > 0 else 0.)
    xs = np.linspace(-20, 90, 111); w = [1.5 * math.exp(-x / .16) * math.exp(-((v - END[0]) / 7.) ** 2) * math.cos(2 * math.pi * 7 * x - abs(v - END[0]) * .35) if x > 0 else 0. for v in xs]; c.put([P([(-20, -20)] + [(v, FL + d) for v, d in zip(xs, w)] + [(90, -20)])])
    p, a = bird(t)
    if TH < t < TF + .42: s = p if t < TF else END; k = 1 - ease(t, TF + .06, TF + .42); d = s - CT; q = [CT + d * u for u in np.linspace(.04, 1, 12)]; c.light([T(q, np.linspace(.15, 1.55, 12))], WHITE, a=.95 * k, under=False)
    f = player(c, t)
    if .97 < t < 1.26:
        u = np.linspace(max(t - .07, .97), min(t, 1.14), 12); q = [pose(v).tip.copy() for v in u]; c.light([T(path(q, 3), np.interp(np.linspace(0, 1, 34), (0, 1), (.1, 2.6)))], WHITE, a=.55 * (1 - ease(t, 1.10, 1.26)), under=True, blur=.3)
    if 0 <= t - TH < .14: c.light([O(CT, 3 + 30 * (t - TH))], WHITE, a=.9 * (1 - (t - TH) / .14), blur=1.6, under=True)
    shuttle(c, p, a)
    if 0 < x < .5:                                                                                    # 바닥에서 튀는 먼지: 낮은 두 호
        for sg in (-1, 1):
            for i in range(3): u = out(x, 0, .42 + .05 * i, 2.2); r = (1.5 - .3 * i) * math.sin(math.pi * min(.15 + u, 1)); r > .05 and c.put([O((END[0] + sg * (2.5 + (6 + 3.4 * i) * u), FL + .9 + (3.4 - 1.2 * i) * u), r)], (1., .88, .62), a=.8 * (1 - u), paper=False)
    return c
if __name__ == '__main__': write('c10-smash', DUR, draw, size='tall')
