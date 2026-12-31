"""8장(7월 8일 밤): 자다 깬 다섯이 이불을 두르고 휴대폰 하나의 빛을 둘러싸고 앉아 있다. 위의 숫자판이 5, 3, 2, 그리고 1. 한 명이 제 볼을 꼬집어 보고(꿈 아니지?), 다섯이 와락 끌어안아 한 덩어리로 운다. 빨강 = 숫자 1"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
DUR = 4.0; FL_ = (.48, .86, 1.36); T1 = 1.46; TP, TS, TH = 1.72, 2.14, 2.36; CUES = [(.48, 'tick'), (.86, 'tick'), (1.36, 'ding'), (T1 + .02, 'shine'), (TP, 'stretch'), (TS, 'snap'), (TH - .10, 'gasp'), (TH + .16, 'hug'), (TH + .50, 'sob')]
FL, H = 7.5, 76.; AR = (.040, .042, .037, .039, .036); BC = (33.33, 81.6)
fig = lambda h, f: Fig(h, 'f', face=f, head=1.12, arm=AR, hs=1.12)
A1, B1, C1, D1, E1 = fig(H, 1), fig(H, -1), fig(74, 1), fig(74, 1), fig(74, -1)
def spikes(line, amp, n, seed, lean=0.):
    """산발한 머리칼: 윤곽 밖으로 삐친다"""
    g = np.random.default_rng(seed); q = curve(line, 8, False); o = []; u = np.linspace(0, len(q) - 1, n).astype(int); ce = A_(-.05, .55)
    for i in u: p = q[i]; d = (p - ce) / np.linalg.norm(p - ce); s = A_(-d[1], d[0]); k = amp * g.uniform(.6, 1.35); w = g.uniform(.09, .13); b = s * (g.uniform(-.7, .7) + lean) * k; o.append(P(curve([(*(p - s * w - d * .08), 1), tuple(p + d * k * .45 - s * w * .35 + b * .2), (*(p + d * k + b), 1), tuple(p + d * k * .40 + s * w * .55 + b * .3), (*(p + s * w - d * .08), 1)], 4)))
    return o
CAPH = [(.392, .690), (.425, .790), (.360, .940), (.14, 1.055), (-.16, 1.045), (-.42, .90), (-.52, .68), (-.50, .46), (-.40, .28), (-.24, .22), (-.10, .40), (.04, .60), (.22, .72)]; RIM = [(.40, .76), (.36, .94), (.12, 1.05), (-.18, 1.04), (-.42, .90), (-.52, .66), (-.48, .42), (-.36, .26)]
tr = lambda piece: [(q[0], q[1] - PIV, *q[2:]) for q in piece]; LOCK = [(-.20, .95), (-.52, .78), (-.62, .36), (-.74, -.10), (-1.02, -.52, 1), (-.80, -.44), (-.84, -.80, 1), (-.62, -.52), (-.54, -.90, 1), (-.40, -.46), (-.30, -.62, 1), (-.24, .10)]
HAIR = dict(bun=tr([P(curve(CAPH, 5)), O((-.22, 1.17), .22), O((-.36, 1.04), .15)] + spikes([(-.44, 1.20), (-.24, 1.38), (-.02, 1.22)], .24, 4, 3) + spikes(RIM[4:], .24, 4, 4)), long=tr([P(curve(CAPH, 5)), P(curve(LOCK, 5))] + spikes(RIM[1:5], .22, 5, 7)), bed=tr([P(curve(CAPH, 5))] + spikes(RIM[1:], .36, 8, 11, .3)), roll=tr([P(curve(CAPH, 5))] + [O(p, .145) for p in ((.34, .98), (.10, 1.13), (-.18, 1.13), (-.43, .97), (-.57, .70))] + spikes(RIM[6:], .22, 2, 5)))
def hairp(f, k): return [(q[0], f.hd(q[1]), *([q[2] * f.h * f.L['head'] * f.hk] if len(q) > 2 else [])) for q in HAIR[k]]
def hood(f): return [P(f.hd(curve([(.34, .66), (.42, .90), (.20, 1.14), (-.16, 1.20), (-.52, 1.04), (-.70, .66), (-.68, .20), (-.74, -.24), (-.30, -.36), (-.05, .02), (.06, .34), (.14, .58)], 6) - PIV))]
def quilt(f, u, wag=0.):
    """어깨에 두른 이불. u 0 무릎 세우고 앉음 .. 1 무릎으로 다가앉음"""
    s = lambda q: tuple(f.skin(np.array([q]))[0]); x = f.x0; g = lambda a, b: tuple(lerp(a, b, u)); return [P(curve([(*s((.036, .322)), 1), s((-.050, .352)), s((-.118, .275)), s((-.160, .130)), g((x - 12.4, FL + 8), (x - 14, FL + 8)), (x - 15.4, FL + 1.4, 1), (x - 15.6, FL - .5, 1), (*g((x + 17.2, FL - .5), (x + 18.6, FL - .5)), 1), g((x + 18., FL + 6.5), (x + 18.4, FL + 7)), g((x + 15.6, FL + 17.2 + wag), (x + 17.4, FL + 14)), g((x + 10.6, FL + 16.6), (x + 14.5, FL + 19)), s((.092, .215))], 6))]
_TL = {}
def tile(d):
    """숫자판 한 장: 1 만 환한 빛 위의 붉은 숫자"""
    if d not in _TL:
        c = Cv((0., 0., 0.)); hot = d == '1'; c.im[:] = LIGHT if hot else INK; c.put(place(digits(d, 22.4), (33.33, 50)), RED if hot else tuple(LIGHT), paper=False); k = c.k; _TL[d] = c.im[int((50 - 14.4) * k):int((50 + 14.4) * k), int((33.33 - 13) * k):int((33.33 + 13) * k)].copy()
    return _TL[d]
def board(c, t):
    k = c.k; h, w = tile('5').shape[:2]; x0, y0 = int((BC[0] - 13) * k), int((100 - BC[1] - 14.4) * k); m = h // 2; seq = ['5', '3', '2', '1']; n = sum(t >= a for a in FL_); a, b, p = (seq[n], seq[n], 1.) if n == 0 or t > FL_[n - 1] + .13 else (seq[n - 1], seq[n], (t - FL_[n - 1]) / .13); A, B = tile(a), tile(b); q = B.copy()
    if p < 1:
        q[m:] = A[m:]
        if p < .5: s = max(int(m * math.cos(p * math.pi)), 1); q[m - s:m] = cv2.resize(A[:m], (w, s), interpolation=cv2.INTER_AREA)
        else: s = max(int((h - m) * -math.cos(p * math.pi)), 1); q[m:m + s] = cv2.resize(B[m:], (w, s), interpolation=cv2.INTER_AREA)
    c.put([box(BC[0] - 14.9, BC[1] - 16.2, BC[0] + 14.9, BC[1] + 16.2, 2.8)]); c.im[y0:y0 + h, x0:x0 + w] = q; c.im[y0 + m - 4:y0 + m + 4, x0:x0 + w] = INK; c.pm[y0:y0 + h, x0:x0 + w] = 255; c.put([box(BC[0] + s_ * 14.2 - 1.6, BC[1] - 2, BC[0] + s_ * 14.2 + 1.6, BC[1] + 2, .5) for s_ in (-1, 1)])
def draw(t):
    L1 = out(t, T1 - .06, T1 + .14); fl = math.exp(-max(t - T1, 0) / .22) * (t > T1 - .04); u = back(t, TH, TH + .28, 1.2) if t > TH else 0.; un = min(u, 1.); up = ease(t, T1 - .02, T1 + .16) * (1 - ease(t, TH - .1, TH + .15)); br = math.sin(t * 5.)
    sob = lambda ph: 1.5 * un * (abs(math.sin(math.pi * ((t - TH) * 2.3 + ph))) ** 1.6) * ease(t, TH + .22, TH + .45); ju = lambda a: 1.6 * math.exp(-((t - T1 - .10 - a) / .07) ** 2); M = lambda a, b: lerp(a, b, u)
    B0 = lerp((.30, .175, .075), (.52, .31, .135), L1); c = Cv(B0); c.lit = np.array([1., .90, .66], np.float32); PH = A_(33.4, lerp(30.5, 6, into(t, TH - .02, TH + .30, 1.6)))
    if L1 > 0: c.light(rays(BC, 4, 130, 16, .42, 5 + 9 * t), a=.95 * L1, fall=(BC, 46 + 16 * fl, 2.4)); c.halo(BC, 26 + 9 * fl, a=.9 * L1, k=2.2)
    c.halo((33.4, 31), 25, a=1. - .35 * un, k=2.4, col=(1., .95, .82)); board(c, t)
    pk = ease(t, TP - .16, TP + .06) * (1 - ease(t, TS + .06, TH + .02)); pl = ease(t, TP + .06, TP + .30) * (1 - ease(t, TS - .02, TS + .03)); jt = ring_(t, TS, 7., .07)
    s1, s2, s3, s4, s5 = (sob(p) for p in (0., .42, .75, .2, .6)); sit = dict(nl=(8, -172, -170), fl=(8, -172, -170), nw=1., nb=-1)
    # 자세: 앞의 둘
    A1.pose(at=(M(11.8, 13.6), FL + s1 + ju(0)), hip=(0, M(.088, .100)), lean=M(9 - 5 * up + .6 * br, 13), bend=M(13 - 11 * up, 15 + 1.5 * s1), head=M(22 - 46 * up, 22 + 2 * s1), nh=(*M(PH + (-5.6, -4.6 + 2.5 * up), (43.5, 32. + s1)), M(46, 2)), **sit)
    B1.pose(at=(M(54.9, 53.1), FL + s2 + ju(.04)), hip=(0, M(.088, .100)), lean=M(9 - 5 * up - .6 * br, 13), bend=M(13 - 11 * up, 15 + 1.5 * s2), head=M(22 - 34 * up - 9 * pl + 7 * jt, 22 + 2 * s2), na=(-52, 40, 60), **sit); ch = B1.hd(A_(.33, .19) - PIV); x_ = B1.x0; pull = ch + A_(2.2 + 8.2 * pl + 1.6 * jt, -.6 - .9 * pl); tgt = lerp((x_ + 9.5, FL + 19.2), pull + (.9, -6.3), pk); B1.pose(at=(x_, FL + s2 + ju(.04)), hip=(0, M(.088, .100)), lean=B1.lean, bend=B1.bend, head=B1.head, nh=(*M(tgt, (2 * x_ - 22.4, 26.5 + s2)), M(lerp(-14, 68, pk), -8)), **sit)
    # 뒤의 셋: 들여다보다가 덮쳐 안는다
    C1.pose(at=(M(14.5, 21.5), FL + s3 + ju(.08)), hip=(0, M(.275, .270)), lean=M(20 - 2 * up, 20), bend=M(12 - 8 * up, 12 + 2 * s3), head=M(24 - 42 * up, 40), **sit); D1.pose(at=(M(4.4, 5.6), FL + s4 + ju(.02)), hip=(0, M(.262, .250)), lean=M(5 - 1 * up, 12), bend=M(9 - 3 * up, 14 + 2 * s4), head=M(26 - 38 * up, 38), **sit); E1.pose(at=(M(62.2, 61.0), FL + s5 + ju(.06)), hip=(0, M(.262, .250)), lean=M(5 - 1 * up, 12), bend=M(9 - 3 * up, 14 + 2 * s5), head=M(26 - 38 * up, 38), **sit)
    hz = tuple(INK * .84 + np.asarray(B0, np.float32) * .16)
    for f, k in ((C1, 'bed'), (D1, 'hood'), (E1, 'roll')): c.put(f.F(f.body([(x * 1.35, y) for x, y, *_ in f.torso]) + f.headp(.75 * up + .3 * un) + (hood(f) if k == 'hood' else hairp(f, k))), hz, gap=.7, paper=True)
    # 휴대폰: 환한 화면
    if t < TH + .3: c.put(place([box(-3.6, -6.1, 3.6, 6.1, 1.2)], PH, -4)); c.put(place([box(-2.7, -4.7, 2.7, 4.9, .5)], PH, -4), tuple(LIGHT), paper=False)
    # 앞의 둘
    toe = lambda f, a: [P(curve([(f.x0 + 14, FL - .5, 1), (f.x0 + 14, FL + 4.2), (f.x0 + 19.5, FL + 3.4), (f.x0 + 22.4, FL + 2.6 + a), (f.x0 + 23.2, FL + .8 + a), (f.x0 + 21.5, FL - .5, 1)], 5))]
    for f, k, w in ((A1, 'bun', 0), (B1, 'long', .6)): un < .5 and c.put(f.F(toe(f, .5 * max(math.sin(t * 7 + w * 9), 0)))); c.put(f.F(f.body() + quilt(f, un) + f.headp(.8 * up * (1 - .6 * pk) + .35 * un) + hairp(f, k)), gap=.8)
    # 볼을 꼬집어 당긴다
    if pk > .02 and un < .1:
        tip = B1.hd(A_(.33, .19) - PIV) + A_(2.2 + 8.2 * pl + 1.6 * jt, -.6 - .9 * pl); a_, b_ = B1.hd(A_(.31, .33) - PIV), B1.hd(A_(.20, .02) - PIV); c.put(B1.F([P(curve([(*a_, 1), tuple(lerp(a_, tip, .5) + (0, -.35)), tuple(tip + (.4, 1.15)), tuple(tip + (.4, -.9)), tuple(lerp(b_, tip, .5) + (0, .7)), (*b_, 1)], 5))]))
    ar_ = lambda f, k, fr: c.put(f.F(f.armp('n', k, cuff=.044)), gap=.8, free=[(f.pt(f.sh), .055 * H)] if fr else [])
    ar_(B1, 'grip' if pk > .3 and un < .3 else 'soft', 1); ar_(A1, 'soft' if un > .4 else 'grip', 1)
    if pl > .1:                                                                                                                       # 아야: 짧은 빛살
        o = B1.pt(B1.hd(A_(.33, .19) - PIV) + (8.6, 0)); [c.put([T([o + r * A_(math.cos(rad(a)), math.sin(rad(a))) for r in (5.2, 5.2 + 4.4 * pl)], (.34, .60))]) for a in (72, 106, 140)]
    if un > .8:                                                                                                                       # 눈물
        for f, p0 in ((A1, 0.), (B1, .45)):
            q = ((t - TH) * 1.15 + p0) % 1; p = f.pt(f.hd(lerp((.24, .48), (.14, .12), ease(q)) - PIV)); r = 1.15 * math.sin(math.pi * min(q * 1.6, 1) * .5 + .3) * (1 - ease(q, .85, 1)); r > .1 and c.put([O(p, r), P([p + (-.8 * r, .45 * r), p + (0, 2.6 * r), p + (.8 * r, .45 * r)])], tuple(LIGHT), paper=False)
    c.put([box(-4, -4, 72, FL)]); return c
if __name__ == '__main__': write('c08-five', DUR, draw, size='tall')
