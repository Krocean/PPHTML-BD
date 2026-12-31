"""10장(9월) 추석: 위층은 소파에 녹아내린 사람(팔 하나가 바닥까지 늘어지고, 남은 손으로 배만 긁적긁적), 아래층은 보름달 앞을 여행 가방 끌고 미친 듯이 뛰는 사람. 가방이 터져 옷이 솟구쳐도 위층은 여전히 긁적긁적. 빨강 = 여행 가방"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
DUR = 3.2; POP = 2.20
CUES = [(.4, 'scratch'), (.9, 'scratch'), (1.4, 'scratch'), (.05, 'run'), (1.1, 'run'), (POP, 'pop'), (2.75, 'scratch')]
F1, F0 = 53.6, 6.4; tr = lambda q: curve(q, 5) - PIV
SHRT = [(.392, .690), (.43, .80), (.38, .97), (.16, 1.08), (-.14, 1.06), (-.40, .94), (-.50, .72), (-.46, .48), (-.36, .36), (-.24, .34), (-.12, .48), (.04, .62), (.22, .74)]
GIRL = [(.392, .690), (.425, .79), (.36, .95), (.14, 1.06), (-.16, 1.05), (-.42, .92), (-.52, .70), (-.48, .46), (-.38, .32), (-.24, .26), (-.10, .42), (.04, .60), (.22, .72)]
# ---------------------------------------------------------------- 위층: 소파에 녹아내린 사람
BELLY = lambda b: [(.060, -.050), (.088, .000), (.122 + b * .5, .050), (.142 + b, .105), (.124 + b * .6, .165), (.096, .215), (.070, .270), (.032, .332, 1), (-.036, .338, 1), (-.078, .290), (-.086, .215), (-.076, .120), (-.072, .050), (-.084, .000), (-.076, -.045), (-.050, -.072)]
LZ = Fig(67.5, 'm', arm=(.040, .038, .032, .034, .025), leg=(.064, .060, .044, .042, .028), head=1.42, hs=1.12, shoe='bare', foot=1.05)
SCR = (.4, .9, 1.4, 2.75)
def sofa(c, front=False):
    a, b, d, e = (.36, .200, .080), (.29, .160, .064), (.33, .183, .073), (.22, .120, .048)
    if not front: return [c.put([box(x0, 60, x1, 90.5, 5.)], a, paper=True) for x0, x1 in ((8, 33.5), (34.3, 59))]                              # 등받이 둘
    c.put([box(x, F1 - .5, x + 3.6, 58) for x in (5.4, 57.7)], paper=False); c.put([box(5, 57, 61.7, 65, 1.2)], e, paper=True)
    for x0, x1 in ((9, 33.6), (34.2, 58)): c.put([box(x0, 62.6, x1, 71.2, 2.4)], b, gap=.45, paper=True)
    for x0, x1 in ((2.4, 11.8), (54.9, 64.3)): c.put([box(x0, 56.6, x1, 76.4, 4.4)], d, gap=.5, paper=True)
def lazy(c, t):
    """몸은 방석 속으로 가라앉고, 팔 하나와 다리 하나만 앞으로 흘러내린다"""
    br = math.sin(2 * math.pi * t * .62 - .6); on = max(ease(t, k - .06, k + .04) * (1 - ease(t, k + .36, k + .46)) for k in SCR); s = math.sin(2 * math.pi * (t - .4) / .22) * on; f = LZ; hx, hy = 43., 72.6 + .3 * br
    TS = BELLY(.012 * br); wr = math.sin(2 * math.pi * t * 1.3); dg = 4 * math.sin(2 * math.pi * t * .55 + .8); B = dict(at=(hx, F1), hip=(0, (hy - F1) / f.h), lean=-71, bend=-8, head=-66 - 3 * br, nf=(55.2, F1 + 3.2, 10 * max(wr, 0)), fl=(63 + 1.5 * br, -64, -84)); f.pose(**B)
    top = f.skin(np.array([(.150 + .012 * br, .118)]))[0]; f.pose(**B, nh=(f.sh[0] - 3.4 + .10 * dg, F1 + 4.4, 197 + .8 * dg), nw=1., nb=-1, fh=(top[0] - 1.6 + 2.4 * s, top[1] + 2.7 + .5 * abs(s), -30 - 8 * s), fw=1., fb=1)
    fc = face('m', .42 + .20 * br); y_ = fc[:, 1] + .20; fc = fc + np.stack([.055 * np.exp(-((y_ - .39) / .10) ** 2) + .05 * np.exp(-((y_ - .08) / .10) ** 2) * (fc[:, 0] > .2), 0 * y_], 1)
    sofa(c); c.put(f.legp('f'), gap=.7); c.put(f.body(TS) + f.neckp() + [P(f.hd(fc)), P(f.hd(tr(SHRT)))], gap=.7); c.put(f.armp('f', 'soft', -1), gap=.7, free=[(f.sh, .10 * f.h)])
    sofa(c, True); c.put(f.legp('n'), gap=.75, free=[(f.hip + (-1.5, 3.5), .085 * f.h)]); c.put(f.armp('n', 'soft', 1), gap=.75, free=[(f.sh, .085 * f.h)])
# ---------------------------------------------------------------- 아래층: 뛰는 사람과 여행 가방
CY = .472; KP = [0, .12, .30, .44, .60, .76, .90, 1.]
def tab(v): g = np.exp(-(np.arange(-26, 27) / 9.) ** 2); q = np.convolve(np.tile(np.interp(np.arange(240) / 240., KP, v), 3), g / g.sum(), 'same')[240:480]; return lambda p: float(np.interp(p % 1. * 240, np.arange(241), np.r_[q, q[0]]))
TH, SN, FT = tab([-46, -78, -126, -118, -68, -6, -18, -46]), tab([-70, -106, -132, -194, -188, -118, -58, -70]), tab([12, 0, -64, -110, -88, -30, 10, 12])
RN = Fig(40., 'f', arm=(.040, .037, .030, .031, .022), leg=(.066, .062, .042, .042, .026), head=1.22, hs=1.15, ln=dict(ua=.172, fa=.156), foot=1.08); HX = 44.6
def runner(t):
    p = (t - .05) / CY + .19; f = RN; h = f.h; sole = np.array([(-.27, -.27), (.78, -.27)]) * f.L['foot'] * h * f.fs; j = ease(t, POP, POP + .08) * (1 - ease(t, POP + .18, POP + .42)); A = [(TH(q), SN(q), FT(q)) for q in (p, p + .5)]
    low = min((A_(0, 0) + sum(A_(math.cos(rad(a)), math.sin(rad(a))) * f.L[k] * h for a, k in zip(q[:2], ('th', 'sh'))) + rot(sole, q[2]))[:, 1].min() for q in A); u = p % .5; air = .030 * h * math.sin(math.pi * (u - .30) / .20) if u > .30 else 0.; hy = F0 - low + air + 1.0 * j; sw = math.sin(2 * math.pi * (p + .30))
    x = HX + .5 * math.sin(2 * math.pi * p); B = dict(at=(x, F0), hip=(0, (hy - F0) / h), lean=25 + 2 * sw - 8 * j, bend=6, head=-6 + 8 * j, nl=A[0], fl=A[1], fa=(-44 + 34 * sw, 50 + 20 * sw, 62 + 20 * sw)); f.pose(**B)
    jo = 4.5 * math.sin(t * 2 * math.pi / .118 * .5) + 2.4 * math.sin(t * 23); g = f.sh + (-15.0 - .4 * sw, -3.6 + .5 * sw); f.pose(**B, nh=(*(g + (1.4, .5)), 197), nw=1., nb=1); return f, g, jo, p
CW, CL, CR = 14.2, 19., 12.
TEE = [(-.24, -.30, 1), (.24, -.30, 1), (.23, .10, 1), (.38, .00, 1), (.50, .19, 1), (.27, .37), (.13, .38, 1), (0, .30), (-.13, .38, 1), (-.27, .37), (-.50, .19, 1), (-.38, .00, 1), (-.23, .10, 1)]
SOCK = [(-.13, .50, 1), (.13, .50, 1), (.12, .05), (.20, -.10), (.46, -.22), (.52, -.38), (.36, -.50), (.02, -.46), (-.16, -.30), (-.14, .05)]
def cloth(pts, at, a, s, t, w=.10, ph=0.):
    """펄럭이는 옷: 뒤로 갈수록 물결이 크다"""
    q = curve(pts, 6); q = q + np.stack([.35 * w * np.sin(7 * q[:, 1] + 17 * t + ph), w * np.sin(6 * q[:, 0] + 19 * t + ph)], 1); return [P(rot(q * s, a) + np.asarray(at, float))]
def case(c, g, jo, t):
    a = t - POP; op = back(t, POP, POP + .16, 2.2) if a > 0 else 0.; an = 42 + jo * (1 - .4 * op); ax = A_(math.cos(rad(an)), math.sin(rad(an))); L = CL + CR; o = np.asarray(g, float) - ax * L; pl = lambda q, da=0., piv=(0, 0): place(q, o + rot(np.asarray(piv, float), an - 90), an - 90 + da)
    dy = F0 + 1.9 - (o + rot((CW / 2 - 1.2, 0), an - 90))[1]; o = o + (0, dy * .75); k = 1.8 * op
    c.put(pl([T([(x, CL - 1), (x * .8, L)], .55) for x in (-3.0, 3.0)] + [T([(-3.6, L), (3.6, L)], 1.15)]))
    if a > 0:                                                                                                                         # 뚜껑이 조개처럼 벌어지고 옷이 솟구친다
        lid = pl([box(-CW / 2, 0, CW / 2, CL, 2.6)], 34 * op, (-1.5 * op, 0)); c.put(lid, RED, rim=.55, paper=True); c.put(pl([box(-CW / 2 + 1.5, 1.5, CW / 2 - 1.5, CL - 1.5, 1.6)], 34 * op, (-1.5 * op, 0))); mid = o + rot((-1.5, CL * .55), an - 90 + 14)
        r = float(out(a, 0, .5, 2.6)); fl = min(a / .25, 1); T1 = mid + A_(.6 * r - .8 * a, 21.5 * r - 3. * max(a - .5, 0) ** 2 + .7 * math.sin(9 * a)); T2 = mid + A_(13.0 * r, 21.0 * r - 5. * max(a - .4, 0) ** 2 + .6 * math.sin(8 * a + 1))
        c.put(cloth(SOCK, T2, 40 - 60 * r + 10 * math.sin(8 * a), 7.4 * fl, t, .05), gap=.5); c.put(cloth(TEE, T1, 70 * (1 - r) + 10 + 7 * math.sin(7 * a), 15.5 * (.35 + .65 * fl), t, .035), gap=.6)
    b = [box(-CW / 2, 0, CW / 2, CL, 2.6)]; c.put(pl(b), RED, rim=.55, paper=True, gap=.4); c.put(pl([T([(x, 3.2), (x, CL - 3.2)], .34) for x in (-3.4, 0, 3.4)])); c.put(pl([O((x, -.6), 1.9) for x in (-CW / 2 + 1.7, CW / 2 - 1.7)] + [box(-2.4, CL - .3, 2.4, CL + 1.1, .5)]))
    if 0 <= a < .20: c.light(rays(o + rot((0, CL * .6), an - 90), 9 + 60 * a, 17 + 95 * a, 14, .20, 8), a=1 - a / .20)
def draw(t):
    c = Cv((.46, .285, .120), ss=1.5); c.lit = np.array([1., .90, .66], np.float32); warm = (1., .88, .62)
    c.halo((33, 82), 52, col=(1., .93, .74), a=.96, k=2.4); MO = A_(46, 28.5); c.halo(MO, 34, col=(1., .84, .54), a=.62, k=1.8); c.put([O(MO, 18.6)], (1., .95, .82), paper=False)
    lazy(c, t); c.put([box(-4, F1 - 3.1, 71, F1)])
    v = 92.; tr_ = v * t                                                                                                               # 땅: 풀포기가 뒤로 휙휙 지나간다
    c.put([box(-4, -4, 71, F0)] + [P([(x + d - .5, F0 - .3), (x + d - 1.1 - .5 * k, F0 + 1.5 + .5 * k), (x + d + .4, F0 - .3)]) for i in range(5) for x in [(i * 17.3 + 5 * (i % 2) - tr_) % 86 - 9] for k, d in enumerate((-.9, 0, .9))])
    f, g, jo, p = runner(t); F_ = f.F; tk = 1.
    for i in range(6):                                                                                                                  # 발밑에서 이는 먼지
        u = (t / .236 + i / 6) % 1.; c.put([O((30 - 24 * u - 3 * (i % 3), F0 + .8 + 3.2 * u * (.5 + .5 * (i % 2))), 1.6 * math.sin(math.pi * min(u * 1.1, 1)) + .05)], (.72, .47, .22), a=.75 * (1 - u), paper=False)
    case(c, g, jo, t); hq = lambda q: f.hpv + rot(np.asarray(q, float) * (tk if abs(tk) > .12 else .12 * (1 if tk >= 0 else -1), 1) * f.h * f.L['head'] * f.hk, -(f.head if tk > 0 else -f.head - 6))
    r0 = hq(np.array([(-.42, .66)]) - PIV)[0]; u = np.linspace(0, 1, 9); sd = -1.; tail = np.stack([r0[0] + sd * 13.0 * u ** .9, r0[1] + .3 + .6 * u - 3.4 * u ** 2 + 1.7 * u * np.sin(2 * math.pi * (1.1 * u - t / CY * 2))], 1)
    head = f.neckp() + [P(hq(face('f', .15 + .85 * ease(t, POP + .02, POP + .12)))), P(hq(tr(GIRL))), T(path(tail, 4), np.interp(np.linspace(0, 1, 8 * 4 + 1), (0, .10, .45, 1), (.7, 1.5, 1.9, .35))), O(r0, 1.35)]
    c.put(f.armp('f', 'fist')); c.put(f.legp('f')); c.put(f.legp('n'), gap=.55, over=f.legp('f'), free=[(f.hip, .11 * f.h)]); c.put(f.body() + head); c.put(f.armp('n', 'grip'), gap=.5, free=[(f.sh, .085 * f.h)])
    return c
if __name__ == '__main__': write('c10-rest', DUR, draw, size='tall')
