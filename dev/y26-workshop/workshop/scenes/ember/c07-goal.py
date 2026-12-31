"""7장(6월, 첫 경기): 이마에 젖은 흰 물수건을 얹고 김이 펄펄 나는 공격수가 비틀거리다가 고개를 들고 내달려 찬다. 그물이 출렁, 두 무릎으로 미끄러지며 두 팔을 넓게 벌리고 고개를 젖힌다. 물수건은 끝까지 이마에. 빨강 = 웃옷"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
TK, TN, TS = 1.40, 1.68, 2.20; DUR = 4.2; CUES = [(.05, 'shiver'), (.97, 'step'), (1.17, 'step'), (TK, 'kick'), (TN, 'net'), (1.80, 'cheer'), (TS, 'knees'), (2.26, 'slide')]
G, H, Y0, BR = 7., 76., 10.1, 5.4; LT = (1., .93, .74); STEAM = (1., .96, .86)
# ---------------------------------------------------------------- 사람 얼굴: 다문 입(0) .. 크게 외치는 입(1). 아래턱이 턱관절을 돌아 내려간다
SHUT = [(-.10, .075), (.04, .018), (.18, -.008), (.312, .014), (.352, .068), (.345, .118), (.324, .150), (.354, .186), (.356, .212), (.334, .231), (.322, .236), (.334, .242), (.364, .258), (.376, .290), (.356, .332, 1), (.462, .368), (.466, .410), (.404, .505), (.354, .592), (.384, .652), (.390, .77), (.315, .905), (.06, 1.), (-.22, .955), (-.405, .77), (-.435, .56), (-.36, .33), (-.24, .17)]
def visage(k):
    J = A_(-.08, .37); o = []
    for i, q in enumerate(SHUT):
        p = A_(*q[:2])
        if i < 10: p = rot(p, -25 * k * min(1, .25 + .35 * i), J)
        elif i == 10: p = lerp(p, (.120, .165), k)
        elif i == 11: p = lerp(p, (.300, .252), k)
        elif i < 14: p = p + A_(.006, .010) * k
        elif i == 27: p = p + A_(.0, -.02) * k
        o.append((*p, *q[2:]))
    return curve(o, 6) - PIV
tr = lambda q, n=5: curve(q, n) - PIV
HAIR = [(.385, .700), (.43, .80), (.40, .95), (.300, 1.09), (.215, 1.12, 1), (.20, 1.075), (.095, 1.150, 1), (.060, 1.095), (-.060, 1.140, 1), (-.10, 1.085), (-.215, 1.105, 1), (-.32, 1.01), (-.48, .80), (-.49, .56), (-.42, .38), (-.34, .30, 1), (-.25, .40), (-.13, .44), (-.09, .58), (.06, .66), (.24, .72)]
# ---------------------------------------------------------------- 자세
SHIRT = [(.092, -.062, 1), (.086, .000), (.083, .060), (.088, .120), (.098, .180), (.090, .232), (.060, .280), (.036, .300, 1), (-.038, .306, 1), (-.076, .282), (-.100, .232), (-.102, .160), (-.094, .080), (-.096, .000), (-.102, -.056, 1), (-.004, -.074)]
F_ = Fig(H, 'm', torso=SHIRT, arm=(.034, .033, .027, .030, .020), leg=(.066, .062, .044, .045, .028), head=1.12, hs=1.26, neck=.030, ln=dict(ua=.162, fa=.148, nl=.066, shoulder=(-.004, .262), neck=(-.002, .304)), foot=1.05)
K = lambda hip, lean, bend, head, nf, ff, na, fa, m=0.: dict(hip=hip, lean=lean, bend=bend, head=head, nf=nf, ff=ff, na=na, fa=fa, m=m)
KEY = [(0., K((18.5, 43.0), 5, 15, 13, (22.5, Y0, 0), (14.5, Y0, 0), (-82, -62, -72), (-100, -78, -84))), (.30, K((16.8, 42.6), -5, 17, 7, (22.5, Y0, 0), (14.5, Y0, 0), (-74, -56, -66), (-92, -70, -74))), (.58, K((20.4, 41.9), 10, 16, 20, (22.5, Y0, 0), (14.5, Y0 + .6, -8), (-92, -72, -84), (-108, -88, -96))),
    (.80, K((19.4, 42.6), 7, 8, 2, (22.5, Y0, 0), (14.5, Y0 + .4, -6), (-118, -70, -62), (-66, -10, 4), .1)), (.97, K((28., 42.0), 22, 4, -4, (33.5, Y0, 4), (15.5, Y0 + 5, -58), (-160, -116, -108), (-40, 42, 52), .15)), (1.09, K((34.5, 42.6), 20, 4, -6, (32.5, Y0 + 1.2, -22), (34., Y0 + 14, -58), (-116, -50, -40), (-88, -20, -8), .15)),
    (1.18, K((39.5, 41.6), 6, 6, 0, (24.5, Y0 + 13, -92), (46.5, Y0, 4), (-28, 36, 46), (-150, -112, -104), .2)), (1.29, K((43., 42.2), 2, 10, 6, (30.5, Y0 + 17, -96), (46.5, Y0, 0), (-14, 30, 38), (-160, -132, -122), .2)), (TK, K((45.2, 43.0), -8, 14, 10, (52.8, Y0 + 1.6, -26), (46.5, Y0, 0), (-128, -106, -98), (-34, 6, 14), .35), 'i'), (1.54, K((47.4, 44.4), -17, 14, 4, (71., 40., 30), (46.5, Y0 + 1.2, -14), (-172, -160, -156), (-8, 26, 34), .6), 'o'),
    (1.70, K((50., 44.0), -10, 8, -4, (70., 31., 18), (45.5, Y0 + 4, -38), (-168, -156, -152), (-4, 30, 38), .9)), (1.88, K((56., 41.0), 4, 4, -10, (66., Y0, 6), (45., Y0 + 12, -84), (-174, -162, -158), (6, 36, 44), 1.)), (2.04, K((60.5, 34.0), 8, -2, -12, (58.5, Y0 + 2.4, -58), (55.5, Y0 + 9, -112), (-184, -174, -170), (10, 34, 42), 1.)),
    (TS, K((63.5, 25.4), -2, -5, -10, (55.6, Y0 - .3, -172), (56.6, Y0 - .3, -172), (-188, -184, -182), (6, 16, 24), .9)), (2.42, K((67.5, 25.2), -22, -10, -30, (59.8, Y0 - .75, -177), (60.8, Y0 - .75, -177), (-196, -206, -212), (17, 32, 42), 1.), 'o'), (2.62, K((69.4, 25.2), -17, -9, -23, (61.6, Y0 - .75, -177), (62.6, Y0 - .75, -177), (-190, -197, -203), (10, 23, 32), 1.)), (2.9, K((70.4, 25.2), -18, -10, -26, (62.6, Y0 - .75, -177), (63.6, Y0 - .75, -177), (-192, -200, -206), (12, 26, 35), 1.)), (DUR, K((70.8, 25.2), -18, -10, -26, (63.0, Y0 - .75, -177), (64.0, Y0 - .75, -177), (-192, -200, -206), (12, 26, 35), 1.))]
def pose(t):
    q = poses(t, *KEY); m = q.pop('m'); hip = np.array(q.pop('hip')); sick = 1 - ease(t, .66, .84); sh = sick * .32 * math.sin(2 * math.pi * 12.5 * t); br = math.sin((t - 2.6) * 7.) * ease(t, 2.6, 2.9); q['lean'] += 1.0 * br; q['head'] += 1.6 * br
    q['na'] = tuple(np.array(q['na']) - (2.2 * br, 3.0 * br, 4 * br)); q['fa'] = tuple(np.array(q['fa']) + (2.2 * br, 3.0 * br, 4 * br)); kw = dict(at=(0, 0), hip=tuple((hip + (sh, 0)) / H), **q); F_.pose(**kw); w = 1 - ease(t, .60, .84)
    if w > 0:                                                                                   # 이마의 수건을 손끝으로 짚고 있다가, 손을 앞으로 펴며 내린다
        p = F_.hd(A_(.93, .40) - PIV); F_.pose(**kw, nh=(*p, 134 - F_.head), nw=1., nb=-1); a_, e_, b_, h_ = F_.narm; g = lambda v: math.degrees(math.atan2(v[1], v[0])); kw['na'] = tuple(lerp(np.array(kw['na'], float), np.array([g(e_ - a_), g(b_ - e_), (h_ - g(b_ - e_) + 180) % 360 - 180 + g(b_ - e_)]), w)); F_.pose(**kw)
    return F_, m
bob = Spring(lambda t: poses(min(max(t, 0), DUR), *KEY)['hip'][1], DUR, 3.6, .20)
# ---------------------------------------------------------------- 골대와 그물
Q00, Q10, Q11, Q01 = A_(107, 79), A_(127, 79), A_(145.5, G), A_(107, G); V0 = .42
def sag(t): return V0 + .16 * ease(t, TN + .16, TN + .95) - .018 * ring_(t, TN + .8, 1.5, .5)
def swell(t):
    if t < TN: return 0.
    x = t - TN; return 10. * math.exp(-x / .30) * (.55 + .45 * math.cos(2 * math.pi * 1.9 * x)) * ease(x, -.03, .05) + 3.0 * ease(x, .1, .5) + 1.6 * math.exp(-x / 1.3) * math.sin(2 * math.pi * 1.5 * x)
def net(u, v, b, v0): p = (Q00 * (1 - u) + Q10 * u) * (1 - v) + (Q01 * (1 - u) + Q11 * u) * v; return p + A_(b, -b * .10) * u ** 1.6 * math.exp(-((v - v0) / .17) ** 2)
B0 = A_(58.6, G + BR)
def ball_at(t):
    if t < TK: return B0, 0.
    e_ = net(1, V0, 10., V0) + (-BR * .8, 0); u = np.clip((t - TK) / (TN - TK), 0, 1)
    if t < TN: return B0 + (e_ - B0) * u + A_(0, 7 * math.sin(math.pi * u)), -6 * u
    x = t - TN; return net(1, sag(t), swell(t), sag(t)) + (-BR * .86, BR * .25 * ease(x, .1, .5)), -6 - 1.2 * ease(x, .1, .9) + .12 * math.sin(2 * math.pi * 1.5 * x) * math.exp(-x / 1.3)
def ball(c, p, a):
    c.put([O(p, BR)]); c.put([O(p, BR * .87)], (1., .95, .82), paper=False); pen = lambda q, r, a_: P(np.stack([q[0] + r * np.cos(a_ + np.arange(5) * 2 * math.pi / 5), q[1] + r * np.sin(a_ + np.arange(5) * 2 * math.pi / 5)], 1)); q = [pen(p, BR * .36, a)]
    for i in range(5): b = a + i * 2 * math.pi / 5; d = A_(math.cos(b), math.sin(b)); n = A_(-d[1], d[0]); q += [P([p + d * BR * .60, p + d * BR * .92 + n * BR * .34, p + d * BR * .95, p + d * BR * .92 - n * BR * .34]), T([p + d * BR * .3, p + d * BR * .7], .27)]
    c.put(q)
def goal(c, t):
    b = swell(t); v0 = sag(t); inside = t >= TN - .04; bp, ba = ball_at(t)
    if inside: ball(c, bp, ba)
    c.put([T([net(u, v, b, v0) for v in np.linspace(0, 1, 22)], .34 + .2 * (i == 4)) for i, u in enumerate(np.linspace(.2, 1, 5))] + [T([net(u, v, b, v0) for u in np.linspace(0, 1, 12)], .34) for v in np.linspace(.11, .89, 8)], far(.12)); c.put([T([Q00, Q10], .8), T([Q00 + (0, .5), Q01 - (0, 2)], 1.45)])
    if not inside: ball(c, bp, ba)
# ---------------------------------------------------------------- 몸
def tube(a, b, ra, rb, n=9):
    """a 는 둥글고 b 는 반듯하게 잘린 통(소매, 바짓단)"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / (np.linalg.norm(b - a) + 1e-9); m = A_(-d[1], d[0]); th = np.linspace(math.pi / 2, 3 * math.pi / 2, n); return P(np.vstack([a + ra * (np.cos(th)[:, None] * d + np.sin(th)[:, None] * m), [b - m * rb, b + m * rb]]))
def cut_(c, a, b, k, r): a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / (np.linalg.norm(b - a) + 1e-9); m = A_(-d[1], d[0]); q = lerp(a, b, k); c.put([T([q - m * r, q + m * r], .28)], LT, paper=False)
def leg(c, f, w, gap=0., free=(), over=None, over_=False):
    a, k, b, fo = getattr(f, w + 'leg'); h = f.h; s_ = lambda q: b + rot(np.asarray(q, float) * f.L['foot'] * h * f.fs, fo); stud = [P(s_([(x - .055, -.25), (x + .055, -.25), (x + .035, -.35), (x - .035, -.35)])) for x in ((-.18, -.02, .36, .54) if w == 'n' else ())]
    c.put(f.legp(w) + stud + [tube(a, lerp(a, k, .70), .082 * h, .083 * h)], gap=gap, free=free, over=over); 
    if w == 'n' or not over_: cut_(c, a, k, .70, .080 * h); cut_(c, k, b, .26, .043 * h)
def arm(c, f, w, kind, col, flip, gap=0.):
    a, e, b, ha = getattr(f, w + 'arm'); h = f.h; c.put(f.armp(w, kind, flip), gap=gap); c.put([tube(a, lerp(a, e, .72), .043 * h, .050 * h)], col, rim=.36, paper=True)
def band(q, r, r1=None):
    """가운데 선 q 를 따라가는, 끝이 반듯하게 잘린 띠"""
    d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); r = np.linspace(r, r1 or r, len(q))[:, None]; return np.vstack([q + n * r, (q - n * r)[::-1]])
TOWEL = [(.352, .585, 1), (.470, .545), (.590, .560, 1), (.640, .680), (.618, .830), (.545, .965), (.430, 1.085), (.318, 1.160, 1), (.235, 1.105), (.175, 1.000, 1), (.285, .915), (.345, .800), (.368, .690)]
def towel(c, f, t):
    """이마의 물수건: 여러 겹으로 접은 도톰한 흰 천 한 덩이가 눈썹 위에서 머리털 끝까지 이마에만 얹혀 있다. 접힌 층이 두 줄로 보인다. 뛰고 미끄러질 때 살짝 들썩인다"""
    v = (bob(t) - poses(t, *KEY)['hip'][1]) * .030; lift = np.clip(v, -.02, .10) + .012 * math.sin(t * 9) * ease(t, 2.5, 2.8); W = lambda q: f.hd(np.asarray(q, float) - PIV + A_(.8, .6) * lift); wh, br = (1., 1., .97), (.55, .34, .15)
    c.put([P(W(curve(TOWEL, 6)))], wh, rim=.50, paper=True); c.put([T(W(path(q, 5)), .23) for q in ([(.520, .560), (.556, .690), (.530, .820), (.455, .945), (.350, 1.045)], [(.440, .560), (.468, .690), (.443, .805), (.375, .915), (.270, 1.010)])], br, paper=False)
    for t0 in (.24, .70):                                                                       # 떨어지는 물방울
        x = t - t0
        if 0 < x < .42: p = W((.66, .50)) + A_(0, -.5 - 210 * x * x); c.put([P(curve([(0, 1.5, 1), (.62, .1), (.45, -.62), (0, -.86), (-.45, -.62), (-.62, .1)], 5) * 1.2 + p)], wh, rim=.40, paper=True)
def man(c, t):
    f, m = pose(t); h = f.h; kd = 'wide' if t > 1.5 else 'soft' if t < .8 else 'flat'; end = ease(t, TS, TS + .1)
    arm(c, f, 'f', kd, DEEP, 1); leg(c, f, 'f', over_=end > .5); leg(c, f, 'n', gap=.6 * (1 - end), over=f.legp('f') + [O(f.fleg[0], .08 * h)], free=[(f.hip, .10 * h)] + ([(f.nleg[1], .075 * h)] if end > .5 else []))
    c.put([T([f.nk1 + (f.nk0 - f.nk1) * .2, f.nk0, f.hpv], np.array([.042, .034, .032]) * h), P(f.hd(visage(m))), P(f.hd(tr(HAIR)))]); c.put(f.body(), RED, rim=.38, paper=True); towel(c, f, t); arm(c, f, 'n', kd, RED, -1 if t > TK + .06 else 1, gap=.55)
    # 김 세 줄: 머리와 수건의 가장 높은 곳에서 오른다
    top = np.vstack([f.hd(tr(HAIR)), f.hd(np.array([(.35, 1.17), (.13, 1.25), (.55, 1.0)]) - PIV)]); top = A_(f.hd(A_(-.02, .7) - PIV)[0], top[:, 1].max() + 1.3); go = 1 - ease(t, .86, 1.0) + ease(t, 2.45, 2.85); amp = .5 + .5 * go
    for i in range(3):
        u = np.linspace(0, 1, 22); L = (12.5 if i == 1 else 10.) * (.6 + .4 * amp); x0 = top[0] + (i - 1) * 5.8 - (0 if t < 1 or t > 2.45 else 4 * u); c.put([T(np.stack([x0 + (.6 + 1.2 * u) * 1.15 * np.sin(u * 6.6 - t * 7.5 - i * .5), top[1] + (0 if i == 1 else -1.0) + u * L], 1), 1.25 * np.sin(np.pi * np.clip(u * .96 + .04, 0, 1)) ** .7 * (.4 + .6 * amp))], STEAM, a=.45 + .55 * amp, paper=False)
def turf(c, t):
    """무릎이 미끄러지며 튀는 흙과 풀"""
    r = np.random.default_rng(7); q = []
    for i in range(12):
        t0 = TS + .16 * i / 12; x = t - t0; vx, v, z = r.uniform(16, 54), r.uniform(24, 50), r.uniform(.4, .95)
        if 0 < x < .8 and v * x - 95 * x * x > 0: q.append(O((76 + 20 * (t0 - TS) + vx * x, G + v * x - 95 * x * x), z))
    if q: c.put(q)
def draw(t):
    c = Cv((.74, .44, .20), ss=1.5); c.lit = np.array(LT, np.float32); k = ease(t, 1.80, 2.55); z = .95 + .19 * k; c.cam = (75 + 5.5 * k, 7 + 43 / z, z); c.halo((80, 34), 58, col=(1., .82, .54), a=.9, k=2.)
    c.put([box(-10, -10, 160, G)] + [P([(x + d - .45, G - .3), (x + d - .5 * k_, G + 1.1 + .4 * k_), (x + d + .35, G - .3)]) for x in range(3, 150, 11) for k_, d in enumerate((-.8, 0, .8))]); goal(c, t); man(c, t); turf(c, t); return c
if __name__ == '__main__': write('c07-goal', DUR, draw)
