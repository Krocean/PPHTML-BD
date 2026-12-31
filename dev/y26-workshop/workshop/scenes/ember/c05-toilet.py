"""5장(4월): 거꾸로 떠서 변기를 고치던 우주인. 잼 병이 눈앞을 둥둥 지나가자 고개가 따라가고, 렌치를 놓고 손을 뻗는다. 닿을 듯 말 듯. 검은 종이에 밝은 솔기, 빨강 = 렌치, 호박색 = 병의 띠, 물방울, 얼굴창"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
DUR = 3.2; CUES = [(.05, 'ratchet'), (.45, 'ratchet'), (.85, 'ratchet'), (1.35, 'notice'), (1.80, 'clink'), (2.45, 'reach')]
LT = (1., .90, .66)
SUIT = [(.070, -.070), (.100, -.010), (.104, .070), (.118, .150), (.114, .225), (.080, .295), (.046, .338, 1), (-.050, .340, 1), (-.092, .300), (-.106, .220), (-.100, .120), (-.100, .040), (-.108, -.020), (-.080, -.080), (0, -.100)]
BOOT = [(-.30, -.32, 1), (-.33, -.10), (-.26, .12), (-.25, .40, 1), (.27, .40, 1), (.29, .18), (.46, .10), (.70, .02), (.84, -.12), (.84, -.32, 1)]
SHOE['moon'] = BOOT
AS = Fig(79, 'm', torso=SUIT, arm=(.058, .056, .049, .050, .042), leg=(.086, .082, .066, .066, .052), hs=1.30, shoe='moon', foot=1.12, ln=dict(ua=.172, fa=.160))
def sw(t): return math.sin(2 * math.pi * t / 3.2 + .4)
# ---------------------------------------------------------------- 변기(제자리 = 바닥 가운데)
el = lambda c, a, b, n=40: P(np.stack([c[0] + a * np.cos(np.linspace(0, 2 * math.pi, n, endpoint=False)), c[1] + b * np.sin(np.linspace(0, 2 * math.pi, n, endpoint=False))], 1))
def toilet(c, at, a):
    pl = lambda q: place(q, at, a)
    c.put(pl([along([(-15, 11), (-25, 7), (-31, -3), (-29, -15), (-38, -30)], 2.7, 26), O((-31, -3), 3.3), O((-29, -15), 3.3)]))
    c.put(pl([box(-31, 25, -14.5, 50, 2.6)])); c.put(pl([box(-32.6, 50.6, -12.9, 54.6, 1.5)]), gap=.55)
    c.put(pl([P(curve([(-11, 0, 1), (10, 0, 1), (10.5, 2.6), (7.2, 6), (7, 10), (10.5, 15), (16.5, 20), (18.6, 25, 1), (-24, 25, 1), (-24, 13, 1), (-13, 12), (-9.5, 7), (-11.6, 2.6)], 5))]), gap=.6)
    c.put(place([el((0, 0), 5.8, 14.8)], *(lambda p: (p, a + 7))(rot((-10.6, 41.5), a) + np.asarray(at, float))), gap=.7)
    c.put(pl([el((2.4, 26.6), 17.4, 3.1)]), gap=.6); c.put(pl([el((3.0, 27.0), 12.4, 1.25)]), LT, paper=False)
    c.put(pl([T([(-27.6, 45.6), (-23.4, 45.6)], .75)]), LT, paper=False); c.put(pl([O((12.4, 3.6), 2.2)]))
def wrench(c, p, a, k=1.):
    """p = 턱의 가운데, a = 자루가 뻗는 쪽"""
    th = np.radians(np.linspace(48, 312, 26)) + math.pi; q = [T(np.stack([4.5 * np.cos(th), 4.5 * np.sin(th)], 1), 1.75), T([(5.2, 0), (23.4, 0)], 1.7), T(np.stack([27.2 + 3.3 * np.cos(np.linspace(0, 6.3, 26)), 3.3 * np.sin(np.linspace(0, 6.3, 26))], 1), 1.45)]
    c.put(place(q, p, a, k), RED, rim=.42, paper=True)
def jar(c, p, a, s=1.):
    """허리가 잘록한 잼 병(아무 상표 없음): 검은 병, 호박색 띠"""
    body = P(curve([(-6.6, -12.4), (0, -12.7), (6.6, -12.4), (8.3, -10.2), (8.5, -5.5), (7.5, -1.2), (8.5, 3.2), (8.2, 6.4), (6.4, 8.6, 1), (-6.4, 8.6, 1), (-8.2, 6.4), (-8.5, 3.2), (-7.5, -1.2), (-8.5, -5.5), (-8.3, -10.2)], 5)); band = P(curve([(-8.55, -7.6, 1), (0, -8.3), (8.55, -7.6, 1), (8.0, -3.4), (7.5, -1.2), (8.0, 1.0), (8.5, 3.6, 1), (0, 2.9), (-8.5, 3.6, 1), (-8.0, 1.0), (-7.5, -1.2), (-8.0, -3.4)], 5))
    c.put(place([body], p, a, s), gap=.5); c.put(place([band], p, a, s), AMBER, paper=True); c.put(place([box(-7.3, 9.3, 7.3, 14.2, 1.3)], p, a, s), gap=.7)
JX = [0, .6, 1.2, 1.8, 2.4, 3.2]
def jarpos(t):
    g = np.exp(-(np.linspace(-1, 1, 21) / .5) ** 2); g /= g.sum(); x = np.clip(t + np.linspace(-.22, .22, 21), 0, 3.4); f = lambda v: float((np.interp(x, JX + [3.6], v) * g).sum()); return A_(f([33, 37.5, 42.5, 47.5, 51.6, 53.2, 51.6]), f([82.5, 81.8, 79.6, 76, 72, 70, 70]) + .9 * math.sin(3 * t))
def seam(c, u, v, k, r):
    """팔다리를 가로지르는 밝은 솔기"""
    u, v = np.asarray(u, float), np.asarray(v, float); d = (v - u) / (np.linalg.norm(v - u) + 1e-9); n = A_(-d[1], d[0]); m = lerp(u, v, k); c.put([T([m - n * r, m - n * r * .5 + d * .35, m + n * r * .5 + d * .35, m + n * r], .24)], LT, paper=False)
def limb(c, f, w, kind, flip, fr, gap=.6):
    a, e, b, ha = getattr(f, w + 'arm'); r = np.array(f.ar) * f.h; c.put(f.armp(w, kind, flip), gap=gap, free=fr); seam(c, a, e, .52, r[1] * .98); seam(c, e, b, .06, r[2] * .95); seam(c, e, b, .84, r[4] * 1.02)
def leg(c, f, w, over=None, fr=()):
    a, k, b, fo = getattr(f, w + 'leg'); r = np.array(f.lr) * f.h; c.put(f.legp(w, calf=.004), gap=.65, free=fr, over=over); seam(c, a, k, .58, r[1] * .93); seam(c, k, b, .08, r[2] * .95); seam(c, k, b, .70, r[3] * .84)
def draw(t):
    c = Cv((.52, .325, .138), ss=1.5); c.lit = np.array(LT, np.float32); c.halo((82, 54), 84, col=(1., .88, .62), a=.93, k=2.4)
    s = sw(t); at = A_(45.5, 9.5 + 1.5 * s); an = 8 - 2.6 * s; toilet(c, at, an); B = rot((12.4, 3.6), an) + at + (1.2, 0)
    see, rc, st = float(ease(t, 1.10, 1.42)), float(ease(t, 1.62, 2.50)), float(ease(t, 2.40, 2.85)); go = float(ease(t, 1.60, 1.78)); fl = max(t - 1.68, 0); q = (t * 1.25) % .5 / .5; ang = 4 + 33 * float(ease(q, 0, .42) - ease(q, .50, 1.)) * (1 - float(ease(t, 1.22, 1.36))); D = A_(math.cos(rad(ang)), math.sin(rad(ang)))
    # 물방울
    for i, (x, y, r) in enumerate(((61, 6.5, 1.5), (71.5, 5.5, 2.3), (107, 8.5, 3.2), (118, 14, 1.6), (97, 5.5, 1.6), (62, 27, 1.7), (127, 9.5, 2.3))):
        w = i * 2.4; wob = .16 * math.sin(6 * t + w); c.put([el((x + 1.5 * math.sin(.9 * t + w) + .6 * t * math.cos(w), y + 1.1 * math.sin(1.1 * t + 2 * w)), r * (1 + wob), r * (1 - wob))], AMBER, rim=.30, paper=False)
    J = jarpos(t); bob = 1.3 * math.sin(2 * math.pi * t / 2.1); kick = math.sin(2 * math.pi * t / 1.5); jerk = 1.1 * math.sin(2 * math.pi * q) * (1 - see)
    f = AS; h = f.h; hip = A_(110.5 - 2.6 * rc - 2.4 * st, 54.6 + bob - .9 * rc + .8 * st + jerk * .5); lean = -158 + 4 * rc + 3 * st + jerk; A1 = 101 + 10 * kick; A2 = 62 - 10 * kick - 6 * rc; S1, S2 = A1 - (66 - 10 * rc), A2 - (42 + 10 * rc); base = dict(at=(0, 0), hip=tuple(hip / h), lean=lean, bend=-4 + 8 * rc, head=0, neck=lean, nl=(A1, S1, S1 + 58), fl=(A2, S2, S2 + 58))
    f.pose(**base); hold = B + D * 27.2; wr = hold + A_(math.cos(rad(ang - 14)), math.sin(rad(ang - 14))) * 4.6; free_ = f.sh + (-19.5, -12.6) + A_(0, 1.0 * math.sin(3 * t)); W1 = lerp(wr, free_, go); a1 = float(lerp(ang + 166, 205, go))
    w = J - f.sh; w = w / np.linalg.norm(w); rest = f.sh + (-23.2, 2.0 + .8 * math.sin(2.6 * t)); near = J - w * (29.5 - 2.6 * st + .7 * math.sin(16 * t) * st); W2 = lerp(rest, near, rc); a2 = float(lerp(176, math.degrees(math.atan2(w[1], w[0])) + 5 * math.sin(16 * t) * st, rc))
    f.pose(**base, fh=(*W1, a1), fw=1., fb=-1, nh=(*W2, a2), nw=1., nb=-1)
    if go >= .5: pw = B + D * 2 + A_(6.6, -.3) * fl; wrench(c, pw + A_(3.4, -2.2) * ease(fl, 0, .35), ang - 4.5 * fl)                                          # 놓인 렌치가 천천히 돌며 떠간다
    u0 = f.frame(lean)[1]; hc = f.nk0 + u0 * .088 * h; R = .112 * h; V = rad(float(lerp(192, math.degrees(math.atan2(*(J - hc)[::-1])), see))); vd = A_(math.cos(V), math.sin(V)); fr = [(f.sh, .085 * h)]
    limb(c, f, 'f', 'grip' if go < .5 else 'soft', 1, ())
    if go < .5: wrench(c, B, ang); a_, e_, b_, h_ = f.farm; c.put(place([T([(.18, .30), (.46, .36), (.62, .10)], (.10, .095, .08))], b_, h_, f.L['hand'] * h * f.hs), gap=.35)
    leg(c, f, 'f'); c.put([P(f.skin(curve([(-.080, .055), (-.185, .050), (-.232, .095), (-.236, .285), (-.196, .338), (-.080, .338)], 6)))]); seam(c, f.skin([(-.155, .05)])[0], f.skin([(-.155, .34)])[0], .74, .038 * h)
    leg(c, f, 'n', fr=[(f.hip, .12 * h)]); c.put(f.body(), gap=.6, free=[(f.hip, .13 * h)]); sk = lambda q: f.skin(np.array(q)); c.put([T(sk([(-.098, .040), (-.03, .032), (.04, .032), (.103, .040)]), .26)], LT, paper=False)
    jar(c, J, 84 - 63 * t, .98); limb(c, f, 'n', 'soft' if rc < .25 else 'wide', -1, fr)
    c.put([O(hc, R)], gap=.7); n = A_(-vd[1], vd[0]); g = np.radians(np.linspace(-64, 64, 30)); vis = np.concatenate([np.stack([np.cos(g), np.sin(g)], 1) * .84 * R, np.stack([.20 + .10 * np.cos(np.linspace(math.pi / 2, -math.pi / 2, 12)), .755 * np.sin(np.linspace(math.pi / 2, -math.pi / 2, 12))], 1) * R]); W = lambda q: hc + q[:, :1] * vd + q[:, 1:] * n
    c.put([P(W(vis))], AMBER, paper=False); hl = np.radians(np.linspace(14, 50, 12)); c.put([T(W(np.stack([np.cos(hl), np.sin(hl)], 1) * .68 * R), np.linspace(.35, .75, 12))], LIGHT, paper=False)
    return c
if __name__ == '__main__': write('c05-toilet', DUR, draw)
