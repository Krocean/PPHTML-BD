"""2장: 요리사가 김 오르는 냄비에서 자기 몫 한 그릇을 뜬다. 조리모를 벗어 내려놓고 의자에 털썩 앉아, 작은 소주잔을 한 번 들어 보이고 비운다. 어깨가 내려온다(수고했다)"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from papercut import *
DUR = 4.0; CUES = [(.46, 'pour'), (.86, 'bowl'), (1.20, 'set'), (1.62, 'sit'), (2.28, 'clink'), (2.88, 'sip'), (3.22, 'sigh')]
G, TB, H = 6., 34.5, 71.5                                                                      # 바닥, 식탁, 키
STEAM = (.97, .70, .38)
def steam(S, x, y, h, w, t, n=3, sd=0., a=1.):
    """김: 넘실대는 가는 가닥들"""
    for i in range(n):
        u = np.linspace(0, 1, 26); ph = t * 3.1 + sd + i * .30; hh = h * (1. if i % 2 else .90) * (1 + .06 * sin(t * 1.7)); P = np.stack([x + (i - (n - 1) / 2) * w + (1.0 + 2.6 * u) * np.sin(u * hh / h * 6.4 - ph) * w * .19, y + u * hh], 1); r = w * .20 * np.sin(np.pi * np.clip(u * .97 + .03, 0, 1)) ** .8 * (1.15 - .5 * u); S.cut(strip(P, r, r), STEAM, gap=0, soft=.18, a=a)
TOQUE = curve([(-.475, -.18, 1), (-.45, .24), (-.66, .40), (-.76, .70), (-.62, 1.00), (-.34, 1.10), (-.12, 1.24), (.18, 1.24), (.42, 1.10), (.68, .98), (.76, .66), (.63, .38), (.45, .24), (.465, -.10, 1)])                                            # 조리모: (0,0) = 띠의 가운데
PLEAT = [np.array([(x, .27), (x * 1.32 - .018, .66), (x * 1.32 + .018, .66)]) for x in (-.25, .02, .28)]
def toque(S, at, a, s, **k): S.cut([put(TOQUE, at, a, s)], fillet=.2, holes=[put(q, at, a, s) for q in PLEAT], **k)
def pot(S, x, t):
    P = lambda q: np.asarray(q, float) * (.92, 1) + (x, TB); S.cut([P(curve(sym([(.0, .2, 1), (12.6, .2), (14.4, 2.2), (14.8, 19.4, 1), (.0, 19.4, 1)]))), P(curve(sym([(.0, 18.8, 1), (16.4, 18.8, 1), (16.4, 21.4, 1), (.0, 21.4, 1)])))] + [q for s in (-1, 1) for q in [P(p) for p in limb([(s * 14, 15.4), (s * 19.6, 15.6), (s * 19.6, 10.6), (s * 14, 10.8)], [(0, 1.15), (3, 1.15)], .35)]])
def bowl(S, x, y, full): P = lambda q: np.asarray(q, float) + (x, y); S.cut([P(curve(sym([(.0, 0, 1), (3.4, 0, 1), (3.0, 1.4, 1), (6.0, 3.6), (7.9, 8.2, 1), (.0, 8.2, 1)])))] + ([P(curve([(-5.6, 7.6, 1), (-4.4, 10.4), (-1.0, 11.6), (2.6, 10.9), (5.6, 7.6, 1)]))] if full else []))
def bottle(S, x): P = lambda q: np.asarray(q, float) + (x, TB); S.cut([P(curve(sym([(.0, 0, 1), (3.3, 0, 1), (3.4, 11.5), (2.9, 14.6), (1.35, 18.4), (1.25, 22.2, 1), (1.6, 22.2, 1), (1.6, 24, 1), (.0, 24, 1)])))], holes=[P(curve([(-2.1, 4.0, 1), (2.1, 4.0, 1), (2.1, 9.6, 1), (-2.1, 9.6, 1)]))])
def glass(S, at, a): P = lambda q: put(np.asarray(q, float), at, a, .84); S.cut([P(curve([(-2.5, -3.6, 1), (2.5, -3.6, 1), (3.5, 3.9, 1), (-3.5, 3.9, 1)]))]); S.cut(P(curve([(-1.6, -2.3, 1), (1.6, -2.3, 1), (2.5, 3.9, 1), (-2.5, 3.9, 1)])), AMBER, gap=0)
def ladle(S, hand, a):
    """국자: 손에서 아래로 뻗는다(a = 0 이면 곧게 아래)"""
    P = lambda q: put(np.asarray(q, float), hand, a); S.cut([P(q) for q in strip(np.array([(0, 5.0), (0, -8.0), (.4, -19.0)]), .85, .85)] + [P(curve([(-1.0, -18.4, 1), (-.4, -22.6), (3.4, -24.4), (7.2, -22.4), (8.2, -18.4, 1)]))])
def chair(S): S.cut([np.array(q, float) for q in ([(32, 20), (54, 20), (54, 23), (32, 23)], [(50.4, G - 1), (53, G - 1), (53, 21), (50.4, 21)], [(30.6, G - 1), (33.4, G - 1), (35.6, 22), (32.4, 22)], [(32.4, 20), (35.6, 20), (32.2, 55), (29.4, 55)])] + [curve([(28.6, 47, 1), (33.2, 47, 1), (32.6, 56.5), (30.6, 57.6), (28.2, 56.2)])], fillet=.3)
def table(S): S.cut([np.array(q, float) for q in ([(58.5, TB - 3.2), (156, TB - 3.2), (156, TB), (58.5, TB)], [(70, G - 1), (73.4, G - 1), (73.4, TB - 2), (70, TB - 2)], [(138, G - 1), (141.4, G - 1), (141.4, TB - 2), (138, TB - 2)])])
GX, BX, QX, HX, PX = 63.2, 81.4, 71.2, 97.0, 122.5                                             # 잔, 그릇, 술병, 벗은 모자, 냄비
def step(t, *k):
    """발: (때0, 때1, 자리, 들림) 을 차례로 옮긴다"""
    x, y = k[0], 0.
    for a, b, q, l in k[1:]: u = lin(t, a, b); x = x + (q - x) * ease(u); y += l * sin(pi * u) if 0 < u < 1 else 0
    return A(x, y)
def draw(S, t):
    v = ease(t, 1.42, 2.05); z = 1 + .20 * v; S.view(75 - 8.5 * v, G + (50 - G) / z - .5 * (z - 1), z); S.floor(G)
    lift = ease(t, .10, .32) * (1 - ease(t, .60, .78)); k = lin(t, 1.38, 1.62) ** 1.5; bo = damp(t, 1.62, 2.3, .13); reach = ease(t, .96, 1.12) * (1 - ease(t, 1.18, 1.34)); pick = ease(t, 1.80, 1.96) * (1 - ease(t, 2.05, 2.24)); drink = ease(t, 2.58, 2.82) * (1 - ease(t, 3.06, 3.34)); sigh = ease(t, 3.10, 3.42); br = sin(t * 2.6)
    hx = float(keys(t, (.82, 67.5), (1.12, 65.5), (1.40, 53.5), (1.62, 42.8))); hy = (G + .490 * H) * (1 - k) + 28.4 * k - 1.7 * bo
    m = Man((hx, hy), H, build='big', hh=1.08, lean=(9 + 3 * lift + 9 * reach) * (1 - k) + (-1 + 9 * pick - 6 * drink - 3 * sigh + 6 * bo) * k, bend=(9 + 2 * lift) * (1 - k) + (9 - 6 * drink + 7 * sigh) * k, head=(13 + 3 * lift) * (1 - k) * (1 - .8 * ease(t, .80, .94)) + (3 + 4 * pick - 32 * drink - 10 * sigh * (1 - drink) + .8 * br) * k)
    # 두 손의 길
    hs = PROP['head'] * 1.08 * H; hc, ha = m.on_head(A(-.015, .76)), m.ha - rad(4); off = ease(t, .93, 1.20); spot = A(HX, TB + .18 * hs); hat = keys(t, (.93, hc), (1.02, hc + (8.5, 3.5)), (1.11, (91., 70.)), (1.20, spot)) if t > .93 else hc; grip = lambda at, a: at + rot(A(.52, .50)[None] * hs, a)[0]; hg = grip(hat, ha * (1 - off))
    rest = (100., 63.5); lad = keys(t, (.08, rest), (.30, (99, 78)), (.44, (92.6, 75.0)), (.60, (92.6, 75.0)), (.78, rest)); la = float(keys(t, (.08, rad(40)), (.30, rad(30)), (.42, rad(8)), (.46, rad(4)), (.54, rad(-22)), (.62, rad(-8)), (.78, rad(40))))
    gl0 = A(GX, TB + 3.6 * .84); sh = m.shoulder(); toast = sh + (18.5, 6.5); low = sh + (16.5, -6.0); mouth = m.on_head(A(.455, .225)); ga = rad(4) * (1 - drink) + rad(66) * drink; held = 2.0 < t; go = A(1.7, 2.6)                                     # go: 손바닥에서 잔까지
    if t < .78: hand = lad
    elif t < 1.20: e_ = ease(t, .78, .92); hand = A(*rest) * (1 - e_) + hg * e_
    else: at_m = mouth + rot(A(.2, -3.6)[None], ga)[0] - rot(go[None], ga * .8)[0]; hand = keys(t, (1.20, hg), (1.42, sh + (13, -12)), (1.62, sh + (15, -13)), (1.96, gl0 - go), (2.04, gl0 - go), (2.28, toast), (2.58, toast + (0, .6)), (2.82, at_m), (3.06, at_m), (3.36, low))
    bw = ease(t, .62, .86); bp = A(91.6, 41) * (1 - bw) + A(BX, TB) * bw + A(0, 3 * sin(pi * bw)); far = bp + (-3.4, -1.6); far = far if t < .86 else keys(t, (.90, far), (1.30, m.w((.15, .0))), (1.62, (61.5, TB + 1.4)))
    # 뒤의 것부터: 식탁, 김, 국자, 냄비, 술병
    f1 = step(t, 63., (.84, 1.0, 59., 3.), (1.20, 1.36, 47.5, 3.), (1.42, 1.62, 60.5, 1.)); f2 = step(t, 73.5, (.98, 1.14, 68., 3.), (1.32, 1.46, 57., 2.), (1.48, 1.66, 69.5, 1.)); y = G + .24 * PROP['foot'] * H
    chair(S); table(S); steam(S, PX, TB + 22.5, 36, 7.2, t)
    ladle(S, rest if t >= .78 else hand, rad(40) if t >= .78 else la)
    pot(S, PX, t); bottle(S, QX)
    if not held: glass(S, gl0, 0.)
    if t > 1.20: toque(S, spot, 0., hs)
    S.cut(m.arm(palm=far, hand='flat', wrist=-10, dx=.02)); S.cut(m.leg((f2[0], y + f2[1]), dx=.012))
    if t > .56: steam(S, bp[0], bp[1] + 11.5, 17 + 4 * k, 4.6, t, 2, 1.7, ease(t, .56, .9))
    if .47 < t < .61: S.cut(strip(np.array([(93.2, 54.7), (93.3, 51), (93.0, 46)]), [.9, 1.0, 1.15], [.9, 1.0, 1.15]), AMBER, gap=0)
    bowl(S, bp[0], bp[1], t > .52)
    # 몸과 앞치마
    body = m.torso() + m.leg((f1[0], y + f1[1]), dx=-.008) + m.headp('man', 'short'); kn = m.kn; ap = limb([m.on_hip(A(.085, .14)), m.on_hip(A(.105, .0)) * (1 - k) + m.on_hip(A(.12, .045)) * k, kn + A(3.4 * (1 - k) + 1.0 * k, 2.2 * k), kn + A(4.2 * (1 - k) + 3.0 * k, -7.5 + 1.5 * k)], [(0, .020), (1, .040), (2, .044), (3, .034)], .3, s=H); S.cut(body + ap, fillet=1.3)
    if t < .93: toque(S, hc, ha, hs, gap=GAP * .75)
    # 빨간 앞치마 끈: 허리를 돌아 등 뒤에서 매듭
    b0, b1 = m.on_hip(A(-.092, .112)), m.on_hip(A(.098, .135)); S.cut(strip(curve([b0, m.on_hip(A(.0, .100)), b1], 10, False), .95, .95), RED, gap=0); fl = -15 * lin(t, 1.38, 1.60) * (1 - ease(t, 1.62, 1.95)) + 3 * sin(t * 3.3)
    for r_, L in ((198 + fl, 1.), (162 + fl * .6, .92)): S.cut([put(curve([(0, 0, 1), (3.0, 1.9), (6.6, 2.3), (8.0, .2), (6.4, -1.7), (3.0, -1.3)]), b0, rad(r_), L)], RED, gap=GAP * .5)
    for i, a_ in enumerate((252, 278)): u = np.linspace(0, 1, 10); P = np.stack([11.5 * u, 1.0 * np.sin(u * 5 + t * 4 + i) * u], 1); S.cut(strip(put(P, b0, rad(a_ - (18 - 22 * i) * .4 + fl * 1.2)), .55 + .55 * u, .55 + .55 * u, (True, False)), RED, gap=GAP * .5)
    S.cut(disc(b0, 1.5), RED, gap=0)
    # 앞의 팔과 손에 든 것
    if .93 <= t <= 1.20: toque(S, hat, ha * (1 - off), hs)
    grab = t < .80 or held or .90 < t < 1.22; q = m.arm(palm=hand, hand='fist' if grab else 'open', wrist=26 * held * (1 - drink), dx=-.012)
    if held: glass(S, m.palm + rot(go[None], ga * .8)[0], ga)
    S.cut(q, join=[(*m.shoulder(-.012), .080 * H)])
if __name__ == '__main__': play('c02-jorim', DUR, draw)
