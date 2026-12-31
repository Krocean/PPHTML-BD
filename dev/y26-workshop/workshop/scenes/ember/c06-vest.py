"""6장(5월): 백화점의 비싼 가방 매장. 모자 쓴 허름한 사람이 비닐봉지를 들고 들어서자 점원이 손바닥으로 막고 나가라고 손짓한다. 어깨가 처져 뒤돌아서는 순간, 작업복 등에 커다란 반도체 칩이 은은하게 빛난다. 점원은 펄쩍 뛰었다가 허리를 90도로 숙이고, 붉은 카펫이 그 사람의 발밑까지 도르르 깔린다. 빨강 = 카펫"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
TP, TU, TC, TJ, TB, TR, TL = .56, 1.46, 1.78, 2.14, 2.50, 2.62, 3.22                          # 손바닥, 돌아서기, 칩, 펄쩍, 절, 카펫, 돌아보기
DUR = 4.3; CUES = [(.28, 'step'), (TP, 'shoo'), (.90, 'shoo'), (1.18, 'shoo'), (1.40, 'sigh'), (TC, 'shine'), (TJ, 'gasp'), (TB, 'bow'), (TR, 'roll')]
FL, H, XG, XE, XC = 13.4, 74.5, 46., 38., 113.; CARP = (1., .075, .035); LT = (1., .93, .74); WH = (1., .98, .92)
# ---- 얼굴: 다문 입(0) .. 놀라 벌린 입(1)
SHUT = [(-.10, .075), (.04, .018), (.18, -.008), (.312, .014), (.352, .068), (.345, .118), (.324, .150), (.354, .186), (.356, .212), (.334, .231), (.322, .236), (.334, .242), (.364, .258), (.376, .290), (.356, .332, 1), (.462, .368), (.466, .410), (.404, .505), (.354, .592), (.384, .652), (.390, .77), (.315, .905), (.06, 1.), (-.22, .955), (-.405, .77), (-.435, .56), (-.36, .33), (-.24, .17)]
def visage(k):
    J = A_(-.08, .37); o = []
    for i, q in enumerate(SHUT):
        p = A_(*q[:2])
        if i < 10: p = rot(p, -24 * k * min(1, .25 + .35 * i), J)
        elif i == 10: p = lerp(p, (.120, .165), k)
        elif i == 11: p = lerp(p, (.300, .252), k)
        o.append((*p, *q[2:]))
    return curve(o, 6) - PIV
CAP = [(-.46, .60), (-.49, .82), (-.33, 1.04), (-.02, 1.13), (.28, 1.06), (.44, .86), (.60, .785), (.80, .700), (.87, .640, 1), (.66, .650), (.42, .655), (.10, .62), (-.20, .56)]; HR = [(-.10, .62), (-.12, .40), (-.20, .26), (-.31, .20), (-.40, .30), (-.47, .44), (-.47, .62)]
BUN = [(.385, .700), (.418, .800), (.350, .945), (.14, 1.045), (-.14, 1.030), (-.40, .90), (-.49, .72), (-.47, .50), (-.38, .34), (-.26, .28), (-.10, .40), (.04, .60), (.22, .72)]
WORK = [(.080, -.075, 1), (.096, -.01), (.100, .07), (.106, .15), (.098, .215), (.070, .268), (.040, .316, 1), (-.046, .326, 1), (-.092, .284), (-.118, .215), (-.122, .12), (-.116, .03), (-.108, -.075, 1)]
JKT = [(.034, .325, 1), (.082, .26), (.088, .19), (.074, .10), (.080, .02), (.086, -.055, 1), (.0, -.068), (-.108, -.075, 1), (-.092, .0), (-.072, .09), (-.082, .20), (-.074, .28), (-.034, .334, 1)]
gs = Fig(H, 'm', leg=(.066, .062, .054, .053, .048), arm=(.044, .042, .038, .038, .032), head=1.06, foot=1.05, neck=.030, ln=dict(nl=.054, shoulder=(-.004, .264), neck=(-.002, .306)))
ck = Fig(H * 1.02, 'f', face=-1, shoe='dress', leg=(.052, .047, .035, .034, .028), arm=(.032, .029, .024, .024, .019), head=1.02, neck=.026, ln=dict(neck=(.0, .318), nl=.050))
# ---- 종이 인형을 홱 뒤집는다(가로로 납작해졌다가 펴진다)
def flat(piece):
    o = []; ci = np.stack([np.cos(np.linspace(0, 2 * math.pi, 16, endpoint=False)), np.sin(np.linspace(0, 2 * math.pi, 16, endpoint=False))], 1)
    for q in piece:
        if q[0] != 't': o.append(q); continue
        p, r = q[1], q[2]; o += [P(a + ci * b) for a, b in zip(p, r)]
        for i in range(len(p) - 1):
            d = p[i + 1] - p[i]; L = np.linalg.norm(d)
            if L > .05: n = A_(-d[1], d[0]) / L; o.append(P([p[i] + n * r[i], p[i + 1] + n * r[i + 1], p[i + 1] - n * r[i + 1], p[i] - n * r[i]]))
    return o
def turn(piece, x, k): return piece if k > .995 and k < 1.005 else [(q[0], (q[1] - (x, 0)) * (k, 1) + (x, 0)) for q in flat(piece)]
# ---- 비닐봉지: 손에 매달려 흔들린다
def pbag(c, W, at, a, s=1.):
    pl = lambda pc: W(place(pc, at, a, s)); c.put(pl([T([(0, .6), (-1.9, -3.4), (-3.3, -7.4)], (.42, .5, .9)), T([(0, .6), (1.9, -3.4), (3.3, -7.4)], (.42, .5, .9))]), WH, rim=.36, paper=True)
    c.put(pl([P(curve([(-4.1, -6.4, 1), (-2.2, -8.0), (0, -8.4), (2.2, -8.0), (4.1, -6.4, 1), (5.4, -11.5), (5.3, -17), (3.6, -19.6), (0, -20.1), (-3.6, -19.6), (-5.3, -17), (-5.4, -11.5)], 5))]), WH, rim=.40, paper=True)
    c.put(pl([T([(-2.6, -9.6), (-3.1, -13), (-2.7, -17)], .17), T([(.4, -10.2), (.7, -14), (.2, -18)], .17), T([(3.0, -9.8), (3.4, -13.4), (2.8, -16.4)], .17)]), (.62, .44, .26), paper=False)
# ---- 들어서는 옆모습
def side(c, t, k):
    st = lambda a, b: ease(t, a, b); x = keys(t, (0, 21.), (.60, XG), (.72, XG - 1.4, 'o'), (1.0, XG)); wk = 1 - st(.52, .66); dr = st(1.04, TU - .06); jt = ring_(t, .60, 4.2, .12) if t > .60 else 0.
    s1, s2 = np.clip(t / .30, 0, 1), np.clip((t - .30) / .28, 0, 1); hop = lambda u: math.sin(math.pi * u); ff = (lerp(13.5, 41.5, ease(s1)), FL + .042 * H + 5. * hop(s1), -22 * hop(s1)); nf = (lerp(27., 51.5, ease(s2)), FL + .042 * H + 5. * hop(s2), -22 * hop(s2)); b = math.sin(2 * math.pi * (t / .30))
    gs.pose(at=(x, FL), hip=(0, .488 - .006 * wk * b - .008 * dr), lean=lerp(7 - 6 * jt, 9, dr), bend=lerp(9 - 5 * jt, 25, dr), head=lerp(2 - 9 * jt, 32, dr), nf=nf, ff=ff, na=(lerp(-72 + 7 * b * wk, -88, dr), lerp(-54 + 7 * b * wk, -76, dr), -84), fa=(lerp(-108 - 12 * b * wk, -102, dr), lerp(-84 - 14 * b * wk, -88, dr), -90)); W = lambda p: turn(p, x, k)
    c.put(W(gs.armp('f', 'soft'))); c.put(W(gs.legp('f'))); c.put(W(gs.legp('n')), gap=.55, over=W(gs.legp('f')), free=[(gs.hip, .10 * H)]); c.put(W([P(gs.skin(curve(WORK, 6)))] + gs.neckp() + [P(gs.hd(visage(.15 * dr + .5 * st(.60, .70) * (1 - st(.85, 1.0))))), P(gs.hd(curve(CAP, 6) - PIV)), P(gs.hd(curve(HR, 5) - PIV))]))
    c.put([T(W([T(gs.skin(np.array([(.084, -.034), (-.110, -.034)])), .2)])[0][1][:2] if k > .995 else gs.skin(np.array([(.084, -.034), (-.110, -.034)])), .22)] if k > .995 else [], LT, paper=False)
    w = gs.narm[2] + rot((.055 * H, 0), gs.narm[3]); pbag(c, W, w, -4 * b * wk + 9 * jt - 2, 1.); c.put(W(gs.armp('n', 'grip')), gap=.6, free=[(gs.sh, .062 * H)])
# ---- 돌아선 뒷모습: 작업복 등의 커다란 칩
def back_(c, t, k):
    w = ease(t, TU + .30, TU + .42) * (1 - ease(t, TJ - .06, TJ + .10)); x = lerp(XG, XE, ease(t, TU + .24, TJ + .06)); ph = (t - TU - .30) / .22 * math.pi; bob = .7 * abs(math.sin(ph)) * w; tl = 1.6 * math.sin(ph) * w; br = .35 * math.sin((t - 2.4) * 3.4) * ease(t, 2.4, 2.8); q0 = A_(x, FL)
    S = lambda pts: np.asarray(pts, float)[:, :2] * H + q0; U = lambda pts: rot(S(pts) + (0, bob + br * .5), tl, S([(0, .44)])[0]); M = lambda pts: [(-a[0], *a[1:]) for a in pts]; W = lambda p: turn(p, x, k); up = [max(0, math.sin(ph)) * w * 2.2, max(0, -math.sin(ph)) * w * 2.2]
    legs = []
    for s, u in ((-1, up[0]), (1, up[1])): legs.append([T(S([(s * .058, .47), (s * .064, .26), (s * .068, .060)]) + ((0, 0), (0, u * .5), (0, u)), np.array([.066, .058, .053]) * H), P(S(curve([(s * .118, .004, 1), (s * .122, .036), (s * .106, .066), (s * .034, .066), (s * .020, .036), (s * .024, .004, 1)], 5)) + (0, u))])
    c.put(W(legs[0])); c.put(W(legs[1]), gap=.55, over=W(legs[0]), free=[(S([(0, .46)])[0], .07 * H)])
    half = [(.042, .842, 1), (.100, .822), (.158, .786), (.176, .735), (.158, .655), (.150, .55), (.154, .452), (.146, .432, 1), (.140, .386, 1)]; c.put(W([P(U(curve(half + [(-a, *b) for a, *b in half[::-1]], 6))), T(U([(0, .81), (0, .89)]), .037 * H)])); c.put(W([T(U([(-.138, .434), (.138, .434)]), .24)]), LT, paper=False)
    # 팔 둘: 축 처져 있다. 왼손에는 비닐봉지
    for s in (-1, 1):
        J_ = [(s * .150, .752), (s * .200, .600), (s * .206, .462)]; j = U(J_); hd_ = U([(s * .207, .440)])[0]
        if s < 0: pbag(c, W, hd_ + (0, -2.6), 5 * math.sin(ph) * w - 1.5, .96)
        c.put(W([T(path(j, 6), np.interp(np.linspace(0, 1, 13), [0, .5, 1], [.050, .045, .038]) * H)] + place([(a_[0], a_[1] * (1, -s), *a_[2:]) for a_ in hand('grip' if s < 0 else 'soft')], hd_, -90 + 3 * s, .108 * H)), gap=.6, over=W([P(U(curve(half + [(-a, *b) for a, *b in half[::-1]], 4)))]), free=[(U([(s * .150, .775)])[0], .058 * H)])
    # 머리: 뒤통수의 모자, 돌아볼 때는 옆얼굴
    g_ = ease(t, TL, TL + .09), ease(t, TL + .07, TL + .20); hu = H * .158 * 1.06
    if g_[0] < 1:
        kk = k * lerp(1, .25, g_[0]); Wh = lambda p: turn(p, x, kk); c.put(Wh([P(U(curve([(-.070, .92), (-.064, .872), (-.036, .846), (.036, .846), (.064, .872), (.070, .92), (.0, .99)], 6))), O(U([(-.072, .902)])[0], .015 * H), O(U([(.072, .902)])[0], .015 * H), P(U(curve([(-.079, .905, 1), (-.080, .952), (-.052, .994), (0, 1.008), (.052, .994), (.080, .952), (.079, .905, 1)], 6)))]))
        c.put(Wh([T(U([(-.077, .905), (-.036, .908), (-.030, .930), (0, .944), (.030, .930), (.036, .908), (.077, .905)]), .20), T(U([(-.036, .908), (.036, .908)]), .20)]), LT, paper=False)
    else: hv = U([(.004, .892)])[0]; Wh = lambda p: turn(p, hv[0], lerp(.25, 1, g_[1])); c.put(Wh(place([P(visage(0)), P(curve(CAP, 6) - PIV), P(curve(HR, 5) - PIV)], hv, 5, hu)))
    # 칩: 네모와 네 변의 다리들
    s = .084; cy = .640; q = lambda x0, y0, x1, y1: P(U([(x0 * s, cy + y0 * s), (x1 * s, cy + y0 * s), (x1 * s, cy + y1 * s), (x0 * s, cy + y1 * s)])); o = [q(-1, -1, 1, 1)]
    for i in range(4): v = -.72 + .48 * i; o += [q(-1.44, v - .135, -.9, v + .135), q(.9, v - .135, 1.44, v + .135), q(v - .135, -1.44, v + .135, -.9), q(v - .135, .9, v + .135, 1.44)]
    c.put(W(o), (1., .97, .86), paper=False); c.put(W([q(-.64, -.64, .64, .64), ('x', q(-.50, -.50, .50, .50)[1]), T(U([(-.32 * s, cy + .32 * s)] * 2), .11 * s * H)])); return U([(0, cy)])[0]
# ---- 점원
STOP = dict(y=0., hip=(0, .505), lean=-4., bend=-5., head=-10., na=(6, 8, 94), fa=(-138, -34, -10), m=.25)
def clerk(t):
    fk = lambda a: dict(STOP, na=(14, 48, 112) if a else (-6, -8, -58), lean=-2. if a else 3., head=-12. if a else -4., m=.0 if a else .35)
    q = poses(t, (0, dict(STOP, lean=0., bend=0., head=0., na=(-60, -20, -14), fa=(-66, -30, -24), m=0.)), (.34, dict(na=(-56, 10, 20))), (TP, STOP, 'o'), (.76, STOP), (.86, fk(1)), (.98, fk(0), 'o'), (1.12, fk(1)), (1.24, fk(0), 'o'), (1.50, fk(0)), (1.74, dict(STOP, na=(-126, -40, -20), head=-15., lean=-3., m=0.)), (TJ - .04, dict(head=-9.)),
        (TJ + .06, dict(y=.034, hip=(0, .515), lean=-11., bend=-7., head=-12., na=(2, 62, 76), fa=(-172, 118, 104), m=1.), 'o'), (TJ + .13, dict(y=.046, lean=-10.)), (TJ + .24, dict(y=0., hip=(0, .480), lean=-2., bend=2., head=-4., na=(-10, 56, 72), fa=(-176, 122, 108), m=.9), 'i'), (TB - .04, dict(hip=(0, .490), lean=2., head=2., na=(-40, 10, 20), fa=(-150, -170, -170), m=.5)), (TB + .20, dict(hip=(-.066, .500), lean=90., bend=6., head=88., na=(-116, -122, -122), fa=(-112, -118, -118), m=0.), 'o'), (TB + .34, dict(lean=83., bend=6., head=82.)), (3.30, dict(lean=83., head=82.)), (3.52, dict(lean=90., head=90.)), (3.80, dict(lean=84., head=83.)))
    y = q.pop('y') * ck.h; m = q.pop('m'); an = FL + .042 * ck.h + y; ck.pose(at=(XC, FL + y), nf=(XC + 3.4, an, -26 * min(y / 3, 1)), ff=(XC - 3.4, an, -26 * min(y / 3, 1)), **q); return m
def draw_clerk(c, t):
    m = clerk(t); F = ck.F; up = ck.lean < 30; kn = 'open' if t < TB + .02 else 'flat'
    c.put(F(ck.armp('f', 'soft' if t < TJ - .04 else kn))); c.put(F(ck.legp('f'))); c.put(F(ck.legp('n')), gap=.55, over=F(ck.legp('f')), free=[(ck.pt(ck.hip), .09 * H)]); hu = ck.h * ck.L['head'] * ck.hk
    c.put(F([P(ck.skin(curve(JKT, 6)))] + ck.neckp() + [P(ck.hd(visage(m))), P(ck.hd(curve(BUN, 6) - PIV)), O(ck.hd(A_(-.52, .80) - PIV), .185 * hu), O(ck.hd(A_(-.40, .84) - PIV), .13 * hu)])); c.put(F(ck.armp('n', kn, hs=1.12)), gap=.6, free=[(ck.pt(ck.sh), .052 * H)])
# ---- 가게: 받침대 위의 비싼 가방
def show(c, x, z, B, s=1.):
    a, b = B; c.put([box(x - 8.5 * s, FL, x + 8.5 * s, z), box(x - 10.5 * s, z - 2.2, x + 10.5 * s, z + .4, .3)], a, paper=False)
    c.put([T(np.array([(x + 4.6 * s * math.cos(u), z + 12.4 * s + 8.0 * s * math.sin(u)) for u in np.linspace(-.1, math.pi + .1, 24)]), .85 * s)], b, paper=False); c.put([P(curve([(x - 9.6 * s, z + .4, 1), (x - 8.6 * s, z + 8 * s), (x - 7.4 * s, z + 12.8 * s, 1), (x + 7.4 * s, z + 12.8 * s, 1), (x + 8.6 * s, z + 8 * s), (x + 9.6 * s, z + .4, 1)], 4))], b, paper=False)
    c.put([T(path([(x - 8.0 * s, z + 10.4 * s), (x - 4 * s, z + 7.0 * s), (x, z + 6.0 * s), (x + 4 * s, z + 7.0 * s), (x + 8.0 * s, z + 10.4 * s)], 5), .28), box(x - 1.6 * s, z + 4.4 * s, x + 1.6 * s, z + 7.4 * s, .4)], a, paper=False)
def draw(t):
    lit = into(t, TC - .02, TC + .26, 1.7); B0 = lerp((1., .91, .72), (.86, .62, .35), ease(t, TC - .1, TC + .3)); fr = lambda a: tuple(INK * (1 - a) + np.asarray(B0, np.float32) * a); c = Cv(B0, ss=1.5); c.lit = np.array(LT, np.float32); c.halo((78, 48), 70, col=lerp(A_(1., .97, .88), A_(1., .84, .58), ease(t, TC - .1, TC + .3)), a=.7, k=2.)
    c.put([box(-4, 93, 154, 104)] + [O((x, 93.4), 5.) for x in np.arange(-1, 154, 9.4)], fr(.62), paper=False); show(c, 73, 30, (fr(.74), fr(.58))); show(c, 139, 30, (fr(.74), fr(.58)))
    ku = 1 - ease(t, TU, TU + .13); kb = back(t, TU + .11, TU + .34, 1.3) if t > TU + .11 else 0.; xb = lerp(XG, XE, ease(t, TU + .24, TJ + .06)); cc = A_(xb, FL + .64 * H); pu = 1 + .05 * math.sin((t - TC) * 5.)
    if lit > 0: c.halo(cc, 30 * pu, a=.85 * lit, k=1.7, col=(1., .95, .80))
    draw_clerk(c, t); c.put([box(-4, -4, 154, FL)])
    if t > TR:                                                                                  # 카펫: 점원 발밑에서 그 사람 발밑까지 굴러간다
        q = out(t, TR, TR + .72, 1.9); x0, x1 = XC + 12, XE - 14; x = x0 + (x1 - x0) * q; R = 7.6 - 6.0 * q; y0, y1 = 6.6, FL + .6; c.put([P([(x, y0), (x0, y0), (x0 - 2.2, y1), (x, y1)])], CARP, rim=.3); c.put([P([(x, y0 + .7), (x0 - .6, y0 + .7), (x0 - .7, y0 + 1.25), (x, y0 + 1.25)])], DEEP)
        if q < 1: u = np.linspace(0, 5 * math.pi, 90); a = (x0 - x) / max(R, 1.); C_ = A_(x, y0 + R); c.put([O(C_, R)], CARP, rim=.35); c.put([T(C_ + (R * u / u[-1])[:, None] * np.stack([np.cos(u + a), np.sin(u + a)], 1), .22)], tuple(INK))
    if ku > .04 and kb <= 0: side(c, t, max(ku, .05))
    elif kb > 0:
        ce = back_(c, t, max(kb, .06))
        if lit > 0: q = c.pm.copy(); c.pm[:] = 0; c.halo(ce, 12.5 * pu, a=.27 * lit, k=1.5, col=(1., .84, .52)); c.pm = q
    return c
if __name__ == '__main__': write('c06-vest', DUR, draw)
