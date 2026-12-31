"""7장(6월, 조별리그 마지막 밤): 붉은 머플러를 두른 셋이 무릎 꿇고 두 손을 모은 채 벽의 텔레비전을 올려다본다. 벽시계는 새벽을 달리고, 화면이 깜박이다 꺼지자 셋이 차례로 앞으로 툭, 툭, 툭 쓰러진다(마지막 하나는 리모컨을 든 채). 빨강 = 머플러"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
DUR = 3.6; TF, TO = 1.34, 1.74; FA = (1.96, 2.18, 2.42); CUES = [(.04, 'tick'), (.44, 'tick'), (.84, 'tick'), (TF, 'flicker'), (TO, 'out'), (FA[0] + .16, 'thud'), (FA[1] + .16, 'thud'), (FA[2] + .18, 'thud'), (2.90, 'click'), (3.10, 'click'), (3.28, 'sigh')]
FL = 8.; XS = (18.5, 47.5, 76.5); LR = (.066, .062, .046, .038, .024)
COAT = [(.074, -.050), (.084, .010), (.086, .080), (.094, .150), (.098, .215), (.076, .272), (.032, .332, 1), (-.036, .338, 1), (-.086, .294), (-.108, .225), (-.106, .130), (-.098, .050), (-.106, -.020), (-.094, -.060)]
AR = (.045, .044, .036, .036, .029); FG = [Fig(95, 'm', torso=COAT, leg=LR, arm=AR, head=1.03, hs=1.05), Fig(89, 'f', torso=COAT, leg=LR, arm=AR, head=1.08, hs=1.05), Fig(93, 'm', torso=COAT, leg=LR, arm=AR, head=1.03, hs=1.05)]
def kneel(h, fo=-126): a = -math.degrees(math.asin(np.clip((h - .042) / .232, 0, 1))); return dict(nl=(a, 167, fo), fl=(a + 5, 169, fo))
tr = lambda q: curve(q, 5) - PIV; hp = lambda f, q: P(f.hd(tr(q)))
SHRT = [(.392, .690), (.43, .80), (.38, .97), (.16, 1.08), (-.14, 1.06), (-.40, .94), (-.50, .72), (-.46, .48), (-.36, .36), (-.24, .34), (-.12, .48), (.04, .62), (.22, .74)]
GIRL = [(.392, .690), (.425, .79), (.36, .95), (.14, 1.06), (-.16, 1.05), (-.42, .92), (-.52, .70), (-.48, .46), (-.38, .32), (-.24, .26), (-.10, .42), (.04, .60), (.22, .72)]
CAP = [(.43, .700, 1), (.80, .640), (.84, .700, 1), (.52, .800), (.42, .960), (.14, 1.090), (-.18, 1.070), (-.42, .920), (-.505, .70), (-.46, .48), (-.36, .36), (-.24, .34), (-.14, .50), (.02, .660), (.20, .700)]
def u_(i, t):
    """0 기도 .. 1 쓰러짐(닿고 나서 조금 튄다)"""
    a = FA[i]; return float(into(t, a, a + .17, 2.2) if t < a + .17 else 1 - .055 * math.exp(-(t - a - .17) / .07) * abs(math.sin((t - a - .17) * 30)))
def bump(i, t): return 0 if i == 0 else 7 * math.exp(-((t - FA[i] - .02) / .05) ** 2)                                                       # 뒷사람 머리가 등을 민다
def pose(i, t):
    f = FG[i]; u = u_(i, t); h = f.h; x = XS[i]; w = math.sin(2 * math.pi * (t * 1.25 + i * .31)) * (1 - ease(t, TF, TF + .15)); s = ease(t, TF, TF + .2); of = ease(t, TO + .02, TO + .16); L = lambda a, b: float(lerp(a, b, u)); last = i == 2
    # 화면이 깜박이면 앞으로 바짝, 꺼지면 어깨가 툭 떨어진다
    lean = 3 + 2.6 * w + 4 * s - 2 * of; bend = 5 + 1.5 * w + 3 * s + 8 * of; head = -14 - 2 * w - 6 * s + 34 * of; pr = A_(x + (.200 + .012 * s) * h, FL + (.425 - .10 * of) * h + .7 * w); br = .8 * u * math.sin((t - FA[i]) * 4)
    rz = ease(t, 2.66, 2.86) * (1 - .10 * ease(t, 3.25, 3.6)); ck = -9 * sum(math.exp(-((t - k_) / .035) ** 2) for k_ in (2.90, 3.10))                                  # 엎드린 채 리모컨만 들어 눌러 본다
    e = (70, 44, 62) if last else (52, 22, 80); W = (x + .490 * h + 5.5 * (1 - rz), FL + 3.2 + .155 * h * rz, 6 + 52 * rz + ck) if last else (x + .285 * h, FL + 3.0, 2); W2 = (x + .50 * h, FL + 3.6, 0) if last else (x + .33 * h, FL + 3.4, 2); k = ease(u, .25, 1.)
    f.pose(at=(x, FL), hip=(0, L(.142, .150)), lean=L(lean, e[0]), bend=L(bend, e[1] + br), head=L(head, e[2]), nh=(*lerp(pr, W[:2], k), float(lerp(80 - 26 * of, W[2], k))), nw=1., nb=-1, fh=(*lerp(pr + (1.4, .5), W2[:2], k), float(lerp(80 - 26 * of, W2[2], k))), fw=1., fb=-1, **kneel(L(.142, .150))); return f, u
def scarf(f, i, t, u):
    """목에 두른 머플러와 뒤로 늘어진 자락"""
    h = f.h; a, b = f.skin(np.array([(.050, .322), (-.060, .330)])); n0 = f.nk0 + (f.hpv - f.nk0) * .25; band = T(path([a + (f.hpv - f.nk0) * .16, n0, b + (f.hpv - f.nk0) * .16]), .036 * h); v = (u_(i, t + .03) - u_(i, t - .03)) / .06; sw = -.9 * v + 1.2 * math.sin(2 * math.pi * (t * 1.25 + i * .31) - .8) * (1 - u); o = [band]
    r0 = f.skin(np.array([(-.066, .322)]))[0]; L = .235 * h; m = 9; q = [r0]; floor = FL + 1.5; back_ = f.skin(np.array([(-.150, .20), (-.158, .08)]))
    p = path([r0, lerp(back_[0], r0 + (-3 - sw, -.5 * L), .35 * u) + (-.4 * sw, .3 * abs(sw)), lerp(back_[1], r0 + (-5 - sw, -L), .45 * u) + (-1.0 * sw, .9 * abs(sw))], 5); d = p[-1] - p[-3]; d = d / np.linalg.norm(d); n = A_(-d[1], d[0]); o.append(along(p, ((0, .024 * h), (.5, .031 * h), (1, .034 * h)), 12)); o += [T([p[-1] + n * k * .026 * h, p[-1] + n * k * .031 * h + d * .050 * h], (.0085 * h, .0070 * h)) for k in (-1, -.33, .33, 1)]; return o
def clock(c, t):
    o = A_(39, 82.5); R = 11.4; hr = 1. + 4. * float(keys(t, (0, 0), (TF, 1., 'l'))) + .02 * t; c.put([O(o, R + 1.7)]); c.put([O(o, R)], (1., .92, .72), paper=False)
    c.put([T([o + (R - 2.4 + .8 * (k % 3 > 0)) * d, o + (R - 1.0) * d], .52 if k % 3 == 0 else .30) for k in range(12) for d in [A_(math.sin(k * math.pi / 6), math.cos(k * math.pi / 6))]]); a, b = hr * math.pi / 6, hr * 2 * math.pi; c.put([T([o - 1.6 * A_(math.sin(a), math.cos(a)), o + R * .52 * A_(math.sin(a), math.cos(a))], (1.05, .75)), T([o - 2. * A_(math.sin(b), math.cos(b)), o + R * .80 * A_(math.sin(b), math.cos(b))], (.72, .45)), O(o, 1.4)])
P1, P2 = Fig(17, 'm', leg=(.062, .058, .042, .040, .026), arm=(.040, .036, .030, .030, .022)), Fig(17, 'm', face=-1, leg=(.062, .058, .042, .040, .026), arm=(.040, .036, .030, .030, .022))
def tv(c, t, g):
    x0, x1, y0, y1 = 101., 145.5, 56., 90.5; c.put([box(x0, y0, x1, y1, 1.6), box(120.2, y0 - 2.6, 126.2, y0 + 1)]); a, b, e, d = x0 + 1.8, x1 - 1.8, y0 + 2.2, y1 - 1.8; q = float(np.clip((t - TO) / .13, 0, 1)); cy = (e + d) / 2; cx = (a + b) / 2
    if t < TO:
        L = np.array([1., .97, .88]) * (.55 + .45 * g); ln = tuple(L * (.74, .66, .50)); c.put([box(a, e, b, d, .6)], tuple(L), paper=False); gy = e + 5.5
        c.put([box(a, e, b, gy)], tuple(L * (.90, .84, .70)), paper=False); an = np.linspace(0, math.pi, 25); c.put([T([(cx, gy), (cx, d)], .28), T([(a, gy), (b, gy)], .28), T(np.stack([cx + 8.5 * np.cos(an), gy + 9.5 * np.sin(an)], 1), .28)], ln, paper=False)
        s = 1.7 * t; run = lambda f, x, ph: f.pose(at=(x, e + 1.6 + .5 * abs(math.sin(ph))), hip=(0, .47), lean=14, bend=4, na=(-90 - 48 * math.sin(ph), -20 - 40 * math.sin(ph), 0), fa=(-90 + 48 * math.sin(ph), -20 + 40 * math.sin(ph), 0), nl=(-90 + 44 * math.sin(ph), -112 + 34 * math.sin(ph - .6), -20), fl=(-90 - 44 * math.sin(ph), -112 - 34 * math.sin(ph - .6), -20))
        for f, x, ph in ((P1, a + 7 + 14 * t, 13 * t), (P2, b - 5 - 7 * t, 12 * t + 1)): run(f, x, ph); c.put(f.F(f.legp('f') + f.legp('n') + f.armp('f', 'fist') + f.body() + f.headp() + f.armp('n', 'fist')), tuple(INK * .9 + L * .06), paper=False)
        c.put([O((a + 14.5 + 14 * t + 1.2 * math.sin(9 * t), e + 2.6 + 1.0 * abs(math.sin(9 * t))), 1.35)], tuple(INK), paper=False)
    elif q < 1:                                                                                                                       # 가로줄로 오므라들다 한 점으로
        k = np.clip(q / .45, 0, 1); w = (b - a) / 2 * (1 - ease(q, .45, 1.)); hh = max((d - e) / 2 * (1 - k) ** 1.6, .5); c.put([box(cx - w, cy - hh, cx + w, cy + hh)], tuple(LIGHT), paper=False); c.halo((cx, cy), 6 + 14 * (1 - q), a=.8 * (1 - q), under=False)
def draw(t):
    fl = 1. + .05 * math.sin(t * 13) + .04 * math.sin(t * 29)
    if t >= TF: fl = (.22 + .78 * abs(math.cos((t - TF) * 15.5)) ** .8) * (1 - .25 * ease(t, TF, TO))
    g = fl if t < TO else 1.1 * math.exp(-(t - TO) / .05); dk = ease(t, TO, TO + .12); dawn = ease(t, 2.6, 3.6); B0 = lerp(lerp((.30, .180, .075), (.54, .34, .145), min(g, 1.)), (.36, .215, .090), dk * .8); c = Cv(B0, ss=1.5); c.lit = np.array([1., .90, .66], np.float32) * (.80 + .20 * min(g, 1)); TVC = A_(123, 73.5)
    c.halo(TVC, 76, col=(1., .90, .66), a=.80 * min(g, 1.05), k=1.7)
    if dk > 0: c.halo((58, 26), 66, col=(.72, .45, .19), a=.8 * dk, k=2.); c.halo((58, 10), 80, col=(.98, .66, .32), a=.55 * dawn, k=2.)
    clock(c, t); tv(c, t, min(g, 1.)); c.put([box(-4, -4, 154, FL)])
    for i in (2, 1, 0):
        f, u = pose(i, t); kd = ('soft' if u > .3 else 'pray'); hair = [hp(f, (SHRT, GIRL, CAP)[i])]
        if i == 1: hair += [O(f.hd(A_(-.40, 1.05) - PIV), .20 * f.h * f.L['head'] * f.hk), O(f.hd(A_(-.30, .95) - PIV), .15 * f.h * f.L['head'] * f.hk)]
        hand_ = f.narm; ha = rad(hand_[3]); hd_ = A_(math.cos(ha), math.sin(ha)); rp = hand_[2] + hd_ * (.075 * f.h); ra = hand_[3]
        c.put(f.armp('f', kd, cuff=.034), gap=.7)
        c.put(f.legp('f'), gap=.7); c.put(f.legp('n'), gap=.7, over=f.legp('f'), free=[(f.hip, .08 * f.h)])
        c.put(f.body() + [P(f.skin(curve([(.074, -.02), (.076, .05), (-.106, .05), (-.106, -.02), (-.100, -.085), (.082, -.080)], 4)))], gap=.7); c.put(f.headp(.30 * ease(t, TF, TF + .1) * (1 - u)) + hair, gap=.7 if u > .2 else 0); c.put(scarf(f, i, t, u), RED, rim=.34, paper=True)
        if i == 2: c.put(place([box(-5.4, -1.6, 5.4, 1.6, .9)], rp + (hd_ * (1.6 + 3.2 * u)), ra), gap=.6); c.put(place([O((x_, 0), .55) for x_ in (.4, 2.2, 4.0)], rp + (hd_ * (1.6 + 3.2 * u)), ra), tuple(LIGHT), paper=False)
        c.put(f.armp('n', kd, cuff=.034), gap=.8, free=[(f.sh, .055 * f.h)])
    c.put([box(-4, -4, 154, FL - .15)]); return c
if __name__ == '__main__': write('c07-pray', DUR, draw)
