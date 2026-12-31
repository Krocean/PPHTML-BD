"""8장: 긴 머리의 10번이 통 속의 아기를 씻긴다 -> 거품이 터질 때마다 아기가 쑥쑥 자라 키 큰 19번이 된다(씻기던 이는 깜짝 놀라 한 걸음 물러앉아 올려다보고, 수염이 난다) -> 다 자란 19번이 곧바로 몸을 낮춰 다가와 무릎 꿇고 끌어안는다("Thank you for everything"). 빨강 = 자란 선수의 웃옷
마지막에 등을 쓸어 주는 손의 박자는 처음에 머리를 감기던 박자와 같다"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
DUR = 4.4; S1, S2 = .42, 1.00; PO = (1.56, 1.82, 2.08); TL, TH = 2.26, 2.78; CUES = [(0., 'water'), (S1, 'splash'), (S2, 'splash'), (PO[0], 'pop'), (PO[1], 'pop'), (PO[2], 'pop'), (PO[2] + .12, 'breath'), (TL + .28, 'step'), (TH + .18, 'hug'), (TH + .48, 'shimmer')]
XS, XM, XY, ZM = 15.4, 17.6, 40.7, 1.24                                                                                                 # 물러앉은 10번, 껴안을 때의 10번과 19번, 마지막의 다가섬
FL = 7.; HM, HY = 84., 85.; g_ = np.random.default_rng(8); BX, BY = 47.4, 31.
JER = [(.062, -.064), (.072, .010), (.070, .080), (.080, .150), (.090, .215), (.070, .272), (.032, .330, 1), (-.034, .338, 1), (-.080, .296), (-.108, .230), (-.110, .130), (-.102, .050), (-.106, -.020), (-.100, -.066)]
LR = (.066, .064, .046, .040, .024); AR = (.036, .033, .026, .028, .018)
M = Fig(HM, 'm', torso=JER, leg=LR, arm=AR, head=1.04); Y_ = Fig(HY, 'm', face=-1, torso=JER, leg=LR, arm=AR)
tr = lambda q: curve(q, 5) - PIV; mix = lambda a, b, u: [(*lerp(p[:2], q[:2], u), *p[2:3]) for p, q in zip(a, b)]
LONG = [(.392, .690), (.42, .80), (.36, .95), (.14, 1.06), (-.16, 1.05), (-.42, .92), (-.54, .70), (-.57, .42), (-.62, .12), (-.76, -.14), (-.70, -.36, 1), (-.52, -.26), (-.40, -.38, 1), (-.24, -.14), (-.14, .16), (-.08, .42), (.04, .62), (.22, .74)]
SHRT = [(.392, .690), (.43, .80), (.38, .97), (.16, 1.08), (-.14, 1.06), (-.40, .94), (-.50, .74), (-.50, .58), (-.47, .48), (-.44, .42), (-.40, .37, 1), (-.36, .34), (-.31, .32, 1), (-.24, .34), (-.16, .42), (-.08, .52), (.04, .62), (.22, .74)]
CURL = [(.40, .70), (.47, .86), (.40, 1.04), (.24, 1.12), (.10, 1.18), (-.08, 1.15), (-.24, 1.10), (-.38, .96), (-.47, .74), (-.46, .50), (-.36, .36), (-.24, .32), (-.12, .48), (.04, .62), (.22, .74)]
BEARD = [(-.16, .48), (.02, .32), (.20, .235), (.34, .255), (.42, .20), (.455, .07), (.39, -.09), (.22, -.14), (.02, -.08), (-.14, .08)]
hp = lambda f, q: P(f.hd(tr(q)))
def kneel(h, fo=-126): a = -math.degrees(math.asin(np.clip((h - .042) / .232, 0, 1))); return dict(nl=(a, 167, fo), fl=(a + 5, 169, fo))
def num(f, s_, h, at): p = f.pt(f.skin(np.array([at]))[0]); a, b = (f.pt(f.skin(np.array([(at[0], at[1] + d)]))[0]) for d in (-.07, .07)); return place(digits(s_, h), p, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90)
sleeve = lambda f, w='n': [along([getattr(f, w + 'arm')[0], lerp(*getattr(f, w + 'arm')[:2], .5), lerp(*getattr(f, w + 'arm')[:2], .92)], ((0, .046 * f.h), (.5, .045 * f.h), (1, .043 * f.h)), 8)]
longs = lambda f, w='n': [along([getattr(f, w + 'arm')[0], getattr(f, w + 'arm')[1]], ((0, .046 * f.h), (1, .036 * f.h)), 8), along([getattr(f, w + 'arm')[1], lerp(*getattr(f, w + 'arm')[1:3], .97)], ((0, .036 * f.h), (1, .027 * f.h)), 8)]
# ---- 거품
def foam(c, B, seam=(.60, .40, .19)):
    for x, y, r in B:
        if r > .25: c.put([O((x, y), r + .34)], seam, paper=False); c.put([O((x, y), r)], tuple(LIGHT), paper=False); r > 1.8 and c.put([T(np.array([(x + r * .62 * math.cos(a), y + r * .62 * math.sin(a)) for a in np.linspace(2.0, 3.0, 7)]), .16)], (.80, .60, .34), paper=False)
FB = [(34 + 28 * u + g_.uniform(-.6, .6), 31.6 + g_.uniform(-.4, 1.6), g_.uniform(2.1, 3.3)) for u in np.linspace(0, 1, 13)]; FF = [(35 + 26.5 * u + g_.uniform(-.6, .6), 30.2 + g_.uniform(-.5, .8), g_.uniform(1.9, 2.9)) for u in np.linspace(0, 1, 13)]
NP = 58; pz = np.linspace(0, 1, NP); pa = np.arange(NP) * 2.4; px = np.sin(pa) * (15.5 - 5 * pz) * g_.uniform(.75, 1.05, NP); pr = g_.uniform(3.0, 5.4, NP) * (1.12 - .35 * pz); pv = np.stack([np.sign(px) * g_.uniform(8, 60, NP), g_.uniform(6, 66, NP)], 1); pl_ = g_.uniform(.18, .46, NP); order = g_.permutation(NP)
def puffs(t):
    """통에서 솟는 거품 기둥: 터질 때마다 높아지고, 셋째에 사방으로 날아간다"""
    if t < PO[0] - .12: return []
    H = float(keys(t, (PO[0] - .12, 0), (PO[0] - .01, 31, 'o'), (PO[1] - .05, 24), (PO[1] + .02, 34, 'o'), (PO[2] - .05, 30), (PO[2] + .02, 44, 'o'))); q = max(t - PO[2] - .02, 0); o = []; wide = float(keys(t, (PO[0] - .12, .75), (PO[0], 1., 'o'), (PO[2] - .05, .92), (PO[2] + .02, 1.12, 'o')))
    for i in order: k = ease(t, PO[0] - .12 + .05 * pz[i], PO[0] - .02 + .05 * pz[i]) * (1 - ease(q, pl_[i] * .45, pl_[i])); o.append((float(keys(t, (PO[0], 48.2), (PO[2], 51.4))) + px[i] * wide * (.80 if px[i] < 0 else 1.) + pv[i, 0] * q, 12 + pz[i] * H * 1.2 + pv[i, 1] * q - 80 * q * q + (18 * (1 - ease(t, PO[0] - .12, PO[0]))), pr[i] * k))
    return o
# ---- 비눗방울, 물방울, 풀
NB = 22; bx = 6 + 56 * ((np.arange(NB) * .618 + .2) % 1); bt = np.r_[np.linspace(-3.2, 1.3, 13), np.linspace(2.9, 4.1, 9)]; bv = g_.uniform(15, 25, NB); br_ = g_.uniform(1.1, 2.7, NB); by = np.r_[np.full(13, 38.), g_.uniform(8, 34, 9)]; bx[:13] = 34 + 27 * ((np.arange(13) * .618 + .3) % 1)
SP = [(s, BX + g_.uniform(2, 12), g_.uniform(-26, 34), g_.uniform(38, 84), g_.uniform(.45, 1.05)) for s in np.repeat([S1, S2], 13)]
GX = np.sort(g_.uniform(-2, 69, 120)); GH = g_.uniform(2.4, 6.2, 120); GL = g_.normal(0, .26, 120)
def tub(): return [P(curve([(33.8, 29.5, 1), (35.4, 14), (37.4, FL - .5, 1), (59.0, FL - .5, 1), (61.0, 14), (62.6, 29.5, 1)], 5)), box(32.4, 28.2, 64.0, 31.6, 1.5)]
BABY = [(-.02, .035), (.10, -.012), (.24, .000), (.345, .060), (.378, .135), (.352, .200), (.392, .232), (.358, .262, 1), (.402, .292), (.378, .326), (.452, .362), (.446, .402), (.388, .436), (.412, .530), (.452, .650), (.420, .810), (.290, .935), (.06, 1.0), (-.20, .975), (-.42, .83), (-.525, .61), (-.505, .38), (-.38, .20), (-.22, .10)]
def baby(t):
    """물장구치는 아기: 둥근 머리, 통통한 볼과 배, 짧은 팔, 머리털 한 가닥"""
    bob = .5 * math.sin(t * 9); o = A_(BX - .6, BY + 2.4 + bob * .5); hit = max(math.exp(-((t - s) / .10) ** 2) for s in (S1, S2)); an = 3 + 4 * math.sin(t * 9 + 1) - 9 * hit; hh = 18.4; hv = o + (-1.2, 13.2); H = lambda p: hv + rot(np.asarray(p, float) * hh, an)
    body = [P(o + curve([(-6.2, -7), (-8.2, 1.5), (-7.0, 8), (-4.2, 12.6), (.6, 13.0), (4.6, 11.0), (8.6, 7.4), (10.6, 2.6), (9.6, -2.6), (7.0, -7)], 6))]; head = [P(H(curve(BABY, 6) - PIV))]; cu = [T(H(path([(.10, .95), (.11, 1.10), (.21, 1.20), (.33, 1.15), (.31, 1.05), (.22, 1.06)]) - PIV), np.linspace(.66, .32, 31))]
    def arm(sh, ph):
        up = float(keys((t + ph) % .58, (0, -14), (.24, 15), (.42, 19), (.52, -26, 'i'), (.58, -14))); e = o + sh + 4.7 * A_(math.cos(rad(up)), math.sin(rad(up))); f = up + 30; d = A_(math.cos(rad(f)), math.sin(rad(f))); w = e + 3.6 * d; n = A_(-d[1], d[0]); return [T([o + sh, e, w], (3.0, 2.75, 1.85)), O(w + d * 1.3, 2.1)] + [T([w + d * 1.6 + n * k, w + d * 3.7 + n * k * 1.75], (.78, .62)) for k in (-1.2, -.1, 1.0)] + [T([w + n * 1.3, w + n * 2.9 + d * 1.2], (.72, .56))]
    return arm(A_(6.2, 7.0), .58 * 2 - S1 + .43), body + head + cu, arm(A_(3.6, 4.4), .58 * 2 - S1 + .52), H
def draw(t):
    hu = ease(t, TH, TH + .32); go = ease(t, TL, TH + .16); low = ease(t, TL, TH + .06); me = ease(t, TL + .20, TH + .20); grow = [ease(t, p - .02, p + .07) for p in PO]; late = ease(t, PO[2] - .02, PO[2] + .3); B0 = lerp((.50, .31, .13), (.56, .35, .15), late); c = Cv(B0, ss=1.5); c.lit = np.array([1., .90, .66], np.float32); scr = math.sin(2 * math.pi * 2.6 * t)
    zu = ease(t, TL + .10, TH + .62); z = 1 + (ZM - 1) * zu; c.cam = (float(lerp(100 / 3, 31.4, zu)), FL + 43 / z, z)                       # 껴안을 때 다가선다(바닥 선은 그 자리)
    c.halo((38, 48), 50, col=(.95, .70, .36), a=.95, k=2.4)
    for p in PO: c.halo((49, 44), 40, a=.9 * math.exp(-max(t - p, 0) / .07) * (t > p - .02), k=2.2)
    if hu > 0: c.halo((30, 46), 42, col=(1., .93, .74), a=.95 * hu, k=2.2)
    for i in range(NB):                                                                                                               # 비눗방울
        q = t - bt[i]
        if q > 0:
            y = by[i] + bv[i] * q; r = br_[i] * ease(q, 0, .3) * (1 - ease(y, 88, 94))
            if r > .2: o = A_(bx[i] + 1.8 * math.sin(q * 2.2 + i), y); a = np.linspace(0, 2 * math.pi, 25); c.put([T(o + r * np.stack([np.cos(a), np.sin(a)], 1), .30)], tuple(LIGHT), paper=False); c.put([T([o + r * .62 * A_(math.cos(b), math.sin(b)) for b in np.linspace(1.9, 2.9, 5)], .24)], tuple(LIGHT), paper=False)
    # ---- 자세: 10번은 첫 거품에 깜짝 놀라 두 손을 들고 물러앉아, 자라는 이를 올려다본다
    age = ease(t, PO[0], PO[1] + .1); sit = ease(t, PO[0] - .05, PO[0] + .20); wow = float(keys(t, (PO[0] - .05, 0), (PO[0] + .12, 1., 'o'), (PO[2] - .04, 1.), (PO[2] + .22, 0.))); lk = float(keys(t, (PO[0] - .05, 0), (PO[0] + .12, .42, 'o'), (PO[1] + .12, .74, 'o'), (PO[2] + .12, 1., 'o'), (TL + .14, 1.), (TH + .10, 0.))); pat = scr * hu * ease(t, TH + .3, TH + .5); sb = .9 * hu * abs(math.sin(math.pi * (t - TH) * 2.)) ** 1.6
    hipM = float(lerp(lerp(.262, .150, sit), .158, me)); headtop = A_(BX - 6.2, BY + 27.0); W1 = headtop + (-4.6 + 1.5 * scr, 1.6 + .8 * math.cos(2 * math.pi * 2.6 * t)); u1 = lambda a, b, h: float(lerp(lerp(a, b, sit), h, me)); w3 = lambda a, up_, dn_, h: tuple(float(v) for v in lerp(lerp(a, lerp(dn_, up_, wow), sit), h, me))
    M.pose(at=(u1(19.4, XS, XM), FL + sb), hip=(0, hipM), lean=u1(4 + .8 * scr, -5 - 5 * wow, 16), bend=u1(15, 2, 10), head=u1(36, 8 - 44 * lk, 16 + 3 * sb), nh=w3((*W1, -4), (24.6, 41.5, 74), (25.6, 21.4, -14), (43.4, 32.4 + sb, 8)), nw=1., nb=-1, fh=w3((BX - 9.4, BY + 8.6, 10), (28.0, 38.5, 66), (27.8, 21.8, -12), (37.6, 37 + sb, 14)), fw=1., fb=-1, **kneel(hipM, float(lerp(-108, -126, sit))))
    # ---- 먼 것부터
    tb = t < PO[2] + .06
    if grow[0] > 0:                                                                                                                   # 자라는 선수: 거품 속에서 한 걸음 떨어진 곳에 선다. 다 자라면 곧바로 몸을 낮춰 다가온다
        k = float(lerp(lerp(58., 71., grow[1]), HY, grow[2])) * (1 + .07 * sum(ring_(t, p, 5., .08) for p in PO)); Y_.h = k; Y_.hk = float(lerp(lerp(1.42, 1.16, grow[1]), 1.0, grow[2])); xs = float(lerp(lerp(50.6, 52.8, grow[1]), 54.8, grow[2])); x0 = float(lerp(xs, XY, go)); hipY = float(lerp(.502, .262, low)); dip = math.sin(math.pi * low); down = ease(t, PO[2] + .02, PO[2] + .22); mx = lambda x: 2 * x0 - x    # mx: 뒤집기 전 자리로
        st = ease(t, TL + .02, TL + .30); kd = ease(t, TL + .22, TH + .10); hp0 = A_(x0, FL + sb * .8 + hipY * k); dg = lambda v: math.degrees(math.atan2(v[1], v[0])); KN = kneel(hipY, -100)
        def lg(w, sx, sy, fo): kn, an = Y_.ik(hp0, A_(mx(sx), sy), Y_.L['th'] * k, Y_.L['sh'] * k, 1); a_, b_, f_ = KN[w]; return tuple(float(v) for v in lerp((dg(kn - hp0), dg(an - kn), fo), (a_, b_ - 360, f_), kd))
        nw_ = ease(t, TL, TL + .24); nhs = keys(t, (TL, (xs - 14, 45, -40)), (TL + .30, (35, 42, -8)), (TH + .26, (14.8 + .5 * pat, 38.6 + 2.4 * pat + sb * .8, -34))); fhs = keys(t, (TL, (xs - 11, 44, -40)), (TL + .30, (35, 38, -8)), (TH + .26, (22.4, 31 + sb, 24)))
        Y_.pose(at=(x0, FL + sb * .8), hip=(0, hipY), lean=float(lerp(1 + 3 * down, 12, low)) + 11 * dip, bend=float(lerp(2 + 6 * down, 16, low)) + 2 * dip, head=float(lerp(-6 + 30 * down, 20 + 3 * sb, low)), na=(-66, -56, -60), fa=(-78, -66, -70), nh=(mx(nhs[0]), nhs[1], nhs[2]), nw=nw_, nb=-1, fh=(mx(fhs[0]), fhs[1], fhs[2]), fw=nw_, fb=-1, nl=lg('nl', float(lerp(xs + 2.4, 45., st)), FL + .042 * k + 5 * math.sin(math.pi * st), -14 * math.sin(math.pi * st)), fl=lg('fl', xs - 3.2, FL + .042 * k, 0.)); F = Y_.F
        c.put(F(Y_.armp('f', 'soft'))); c.put(F(longs(Y_, 'f')), RED, rim=.34, paper=True); c.put(F(Y_.legp('f'))); c.put(F(Y_.legp('n')), gap=.7, over=F(Y_.legp('f')), free=[(Y_.flip(Y_.hip), .08 * k)])
        c.put(F([P(Y_.skin(curve([(.072, -.02), (.074, .06), (-.106, .06), (-.106, -.02), (-.110, -.085), (.078, -.085)], 4)))]))
    front = go > .42                                                                                                                 # 여기부터 두 사람이 서로의 품에 든다
    if front: c.put(M.armp('f', 'soft'))
    if grow[0] > 0:
        c.put(F(Y_.headp()[:1])); c.put(F(Y_.body()), RED, rim=.34, paper=True); c.put(num(Y_, '19', float(lerp(.098, .088, hu)) * k, tuple(lerp((-.036, .130), (-.043, .116), hu))), tuple(LIGHT), paper=False); c.put(F([P(Y_.hd(face('m' if t > PO[2] else 'f')))] + [hp(Y_, CURL)]), gap=.5)
        if not front: c.put(F(Y_.armp('n', 'soft')), gap=.7); c.put(F(longs(Y_)), RED, rim=.34, paper=True)
    # ---- 10번
    if not front: c.put(M.armp('f', 'soft'))
    if tb: far_, bb, near_, Hb = baby(t)
    if tb and grow[0] <= 0: foam(c, FB); c.put(far_); c.put(bb)
    c.put(M.legp('f')); c.put(M.legp('n'), gap=.7, over=M.legp('f'), free=[(M.hip, .08 * HM)])
    hd_ = [P(M.hd(face('m', .5 * lk * sit))), hp(M, mix(LONG, SHRT, age))] + ([P(M.hd(tr(mix([lerp((.12, .16), q, .55) for q in BEARD], BEARD, age))))] if age > .02 else [])
    c.put(M.body() + [P(M.skin(curve([(.072, -.02), (.074, .06), (-.106, .06), (-.106, -.02), (-.110, -.085), (.078, -.085)], 4)))] + M.headp()[:1] + hd_, gap=.8); c.put(num(M, '10', 9.0 - 1.4 * sit * (1 - hu), (-.024 - .016 * sit * (1 - hu), .108 - .008 * sit * (1 - hu))), tuple(LIGHT), paper=False)
    if tb and grow[0] <= 0:
        foam(c, [(*Hb(A_(*p) - PIV), r * (1 + .06 * scr * (-1) ** i)) for i, (p, r) in enumerate((((-.34, .88), 2.5), ((-.15, 1.02), 2.7), ((-.47, .70), 2.1), ((-.26, 1.15), 1.9)))]); c.put(near_, gap=.7)
        for s, x, vx, vy, r in SP:
            q = t - s
            if 0 < q < .7: p = A_(x + vx * q, 33 + vy * q - 150 * q * q); p[1] > 30 and c.put([O(p, r), P([p + (-.8 * r, .3 * r), p + (-.02 * vx * r, 2.4 * r), p + (.8 * r, .3 * r)])], tuple(LIGHT), paper=False)
    if tb:
        c.put(tub(), gap=.7); [c.put([T([(x0_, y_), (x1_, y_)], .28)], tuple(lerp(INK, LIGHT, .75)), paper=False) for x0_, x1_, y_ in ((35.6, 60.8, 23.6), (36.8, 59.6, 12.6))]
        if grow[0] <= 0: foam(c, FF)
    foam(c, puffs(t))
    # ---- 껴안는 팔: 19번의 붉은 소매가 10번의 등을, 10번의 검은 팔이 붉은 등을 두른다
    if front: c.put(Y_.F(Y_.armp('n', 'soft')), gap=.8); c.put(Y_.F(longs(Y_)), RED, rim=.34, paper=True); c.put(M.headp()[:1] + hd_, gap=.6, over=Y_.F(longs(Y_) + Y_.body()))
    c.put(sleeve(M) + M.armp('n', 'soft'), gap=.8, free=[(M.sh, .060 * HM)] if not front else [])
    # 풀밭
    gr = [ease(t, PO[2] + .02 + .004 * abs(x - 49), PO[2] + .30 + .004 * abs(x - 49)) for x in GX]; c.put([box(-4, -4, 72, FL)] + [P([(x - .55, FL - .6), (x + (l + .05 * math.sin(2.4 * t + x)) * h * q, FL + h * q), (x + .55, FL - .6)]) for x, h, l, q in zip(GX, GH, GL, gr) if q > .05]); return c
if __name__ == '__main__': write('c08-bath', DUR, draw, size='tall')
