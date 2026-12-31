"""11장(10월) "미안 이제 곶감": 왼쪽 친구가 잘 익은 감 하나를 받쳐 들고 기다린다. 오른쪽 사람은 아직 침대에 누워 휴대폰을 귀에 대고 있다. 말풍선에는 달리는 사람("가는 중").
가운데 시계가 핑 돌 때마다 주황빛 감은 한 단계씩 말라 길쭉하고 쪼글쪼글해지고, 낙엽이 지나가 바닥에 쌓이고, 말풍선은 또 "가는 중". 마침내 손 위에는 흰 분이 핀, 꼭지에 실이 달린 곶감. 친구는 어이없이 굳는다. 빛깔은 감 하나뿐."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
DUR = 4.0; SPIN = ((.55, .44), (1.26, .44), (1.96, .62)); TALK = (1.06, 1.77, 2.66); HANG, SIGH = 2.96, 3.40
CUES = [(a, 'ding') for a in TALK] + [(a + .04, 'shrink') for a, _ in SPIN] + [(a, 'whirl') for a, _ in SPIN] + [(HANG, 'hang'), (SIGH, 'sigh')]
G0, FAN, PALE, W_ = 6., (.74, .715, .68), (.88, .865, .84), (1., 1., 1.); C0, C1, CW, POW = np.array((1., .405, .030)), np.array((.225, .056, .019)), (.060, .015, .007), (1., .89, .72)   # 익은 감, 곶감, 주름, 흰 분
step = lambda t, *v: v[0] + sum((b - a) * ease(t, s, s + d) for (s, d), a, b in zip(SPIN, v, v[1:]))   # 시계가 돌 때마다 한 단계
def card(S, q, tone, r=.65): S.cut(ribbon(np.vstack([q, q[:1]]), 2 * r, 1)); S.cut(q, tone=tone)       # 검은 테를 두른 옅은 종이
# ---------------------------------------------------------------- 감 -> 곶감 (바닥 가운데가 0,0, 자는 R)
CEN = A(0, .90); TH = np.linspace(-pi, pi, 160, endpoint=False)
def polar(P): q = curve(P, 10) - CEN; a = np.arctan2(q[:, 1], q[:, 0]); o = np.argsort(a); return np.interp(TH, a[o], np.hypot(*q.T)[o], period=2 * pi)
FR = polar([(0, .03), (.46, .0), (.88, .13), (1.14, .48), (1.17, .94), (.95, 1.35), (.52, 1.57), (0, 1.60), (-.52, 1.57), (-.95, 1.35), (-1.17, .94), (-1.14, .48), (-.88, .13), (-.46, .0)])
DR = polar([(.04, -.02), (.30, .03), (.50, .20), (.55, .44), (.67, .74), (.66, 1.06), (.52, 1.34), (.47, 1.60), (.28, 1.80), (0, 1.84), (-.28, 1.81), (-.46, 1.62), (-.45, 1.38), (-.60, 1.12), (-.68, .78), (-.55, .50), (-.52, .24), (-.28, .02)])
FOLD = (([(-.20, 1.62), (-.40, 1.26), (-.43, .82), (-.30, .34)], .085), ([(-.06, 1.52), (-.13, 1.10), (-.10, .66), (-.13, .22)], .10), ([(.13, 1.56), (.19, 1.14), (.14, .72), (.17, .40)], .095), ([(.25, 1.62), (.45, 1.24), (.46, .84), (.33, .30)], .085))
RIDGE = (([(-.12, 1.58), (-.27, 1.20), (-.27, .78), (-.22, .34)], .13), ([(.04, 1.44), (.03, 1.06), (.02, .66), (.02, .30)], .12), ([(.20, 1.58), (.33, 1.18), (.31, .78), (.25, .36)], .13))
FROST = ([(-.12, 1.56), (-.26, 1.24), (-.28, .84), (-.21, .48)], [(.05, 1.42), (.03, 1.08), (.02, .74), (.03, .42)], [(.20, 1.58), (.32, 1.22), (.31, .82), (.24, .46)], [(-.34, 1.46), (-.53, 1.10), (-.55, .76)], [(.38, 1.46), (.55, 1.08), (.55, .72)])   # 등마다 앉는 흰 분
LOBE = curve([(-.05, 0), (.22, .30), (.62, .30), (1.02, .0, 1), (.62, -.30), (.22, -.30)], 5)
def gam(S, p, w, a, R, sq=0.):
    """p: 손바닥 자리, w: 마른 만큼, a: 기운 각(도), sq: 툭 주저앉은 만큼"""
    T = lambda q: put(np.asarray(q, float) * (1 + .5 * sq, 1 - sq), p, rad(a), R); v = ease(w, 0, 1); rr = FR * (1 - v) + DR * v; O = CEN + rr[:, None] * np.stack([np.cos(TH), np.sin(TH)], 1)
    def at(P): q = np.asarray(P, float) - CEN; f = np.arctan2(q[:, 1], q[:, 0]); k = np.interp(f, TH, rr, period=2 * pi) / np.interp(f, TH, DR, period=2 * pi); return T(CEN + q * k[:, None])
    c = (C0 ** (1 / 2.2) * (1 - w) + C1 ** (1 / 2.2) * w) ** 2.2; S.cut(T(O), tone=tuple(c), gap=.6); S.cut(T(O), tone=(.80, .66, .56) if w < .5 else (.66, .56, .52), holes=[T(O + (-.13, .13) if w < .5 else O + (-.10, .09))], mul=True)                       # 둥근 그늘
    if w < .95: k = 1 - w; S.cut([T(q) for q in ribbon([(-.86 + .3 * w, .70), (-.90 + .3 * w, 1.0), (-.72 + .25 * w, 1.27)], [.05 * k, .20 * k, .05 * k], 6)] + [T(disc((-.66 + .22 * w, .50), .07 * k, 14))], tone=(1., .80, .50))    # 밝은 윤
    g = lin(w, .35, .92)
    if g > 0:                                                                                  # 쪼그라든 골과 등, 그 위에 앉은 흰 분
        for P, z in RIDGE: S.cut(ribbon(at(P), [.01, z * R * g, z * R * g, .01], 6), tone=tuple(np.minimum(c * 1.55 + .010, 1)), a=.80)
        for P, z in FOLD: S.cut(ribbon(at(P), [.02, z * R * g, z * R * g, .02], 6), tone=tuple(np.array(CW) * g + c * .5 * (1 - g)))
    if w > .5:
        z = lin(w, .5, 1.); rn = np.random.default_rng(5); G = []
        for P in FROST:
            S.cut(ribbon(at(P), [.02, .15 * R, .17 * R, .02], 8), tone=POW, a=.46 * z, soft=.55); q = curve([(x, y, 1) if i in (0, len(P) - 1) else (x, y) for i, (x, y) in enumerate(P)], 12, False)
            for _ in range(46): c = q[int(len(q) * rn.random() ** 1.25 * .98)] + rn.normal(0, .034, 2); G.append(at(disc(c, rn.uniform(.007, .021), 8)))
        S.cut(G, tone=POW, a=.88 * z)
    top = O[:, 1].max(); ct = A(0, top - .10); L = .74 - .20 * w                               # 네 갈래 꼭지잎과 꼭지
    def lobe(f, l, up): q = put(LOBE, (0, 0), rad(f), l) * (1, .50); q[:, 1] += up * np.abs(q[:, 0]) ** 2; return T(q + ct)
    S.cut([lobe(82, L * .80, .1), lobe(186, L * 1.05, -.42 + .75 * w), lobe(-6, L * 1.05, -.42 + .75 * w), lobe(-86, L * 1.02, 0.), T(disc(ct, .15, 20))] + [T(q) for q in ribbon([ct, ct + (.02, .20), ct + (.05, .34)], [.17, .13, .16], 4)], gap=.3)
    if w > .3:                                                                                 # 꼭지에 맨 실
        z = lin(w, .3, 1.); b = ct + (.04, .27); S.cut([T(q) for q in ribbon([b + (-.11, .0), b + (.12, .03)], .11, 2) + ribbon([b, b + A(.10, .44) * z, b + A(.40, .72) * z, b + A(.76, .52) * z, b + A(.88, .0) * z, b + A(.80, -.46) * z], .066, 7) + ribbon([b, b + A(-.16, .22) * z, b + A(-.36, .16) * z, b + A(-.44, -.10) * z], .062, 6)])
# ---------------------------------------------------------------- 가운데 시계
CX, CY, CR = 83., 66., 17.2
def clock(S, t):
    sp = max(sin(pi * lin(t, a, a + d)) for a, d in SPIN); wob = rad(2.2) * sin(46 * t) * sp; T = lambda q: put(q, (CX, CY), wob, .90); m = 60 + step(t, 0, 360, 720, 1440); h = 305 + step(t, 0, 80, 160, 300); u = lambda a, r: A(sin(rad(a)), cos(rad(a))) * r
    S.cut([rect(CX - 1.5, G0 - 1, CX + 1.5, CY - .9 * CR + 1), rrect(CX - 7, G0 - 1, CX + 7, G0 + 2.2, 1.)]); S.cut(T(disc((0, 0), CR, 72))); S.cut(T(disc((0, 0), CR - 2.6, 72)), tone=W_)
    if sp > .05: S.cut(T(np.vstack([[0, 0], [u(a, CR - 4.0) for a in np.linspace(m - 200 * sp, m, 26)]])), tone=PALE)
    for i in range(12): r0 = 11.6 if i % 3 == 0 else 12.8; S.cut([T(q) for q in ribbon([u(30 * i, r0), u(30 * i, CR - 4.3)], 1.5 if i % 3 == 0 else .8, 1)])
    S.cut([T(q) for q in ribbon([u(h, -1.5), u(h, 7.6)], 2.0, 1) + ribbon([u(m, -2.0), u(m, 11.6)], 1.4, 1) + [disc((0, 0), 1.7)]])
# ---------------------------------------------------------------- 오른쪽: 침대와 늦잠꾼
def bed(S, t):
    pop = sum(math.exp(-((t - a - .06) / .07) ** 2) for a in TALK); br = .5 * sin(2 * pi * .55 * t)
    S.cut([rect(103, G0 - 1, 105.6, 14), rect(141.4, G0 - 1, 144, 14), rect(101, 12.2, 146, 16.4), rrect(143.4, 12, 147, 45, 1.4), rrect(100, 12, 103, 27, 1.2)]); card(S, rrect(103, 16.4, 143.4, 22.6, 1.6), FAN)
    card(S, curve([(143.2, 24.0), (143.2, 37.5), (138.6, 40.0), (130.0, 32.5), (124.6, 24.6), (128, 22.4), (137, 22.2)], 7), PALE)
    # 발가락이 꼼지락
    f = A(103.2, 28.0); wig = 9 * sin(2 * pi * 1.6 * t) + 10 * pop; S.cut([put(q, f, rad(wig)) for q in ribbon([(1.5, -2), (.6, 3), (-.4, 7.2)], [4.6, 4.0, 4.4], 5)] + [put(disc((-2.7 + 1.35 * i, 8.6 + (.5, .9, .7, .2, -.6)[i]), (1.25, .85, .8, .75, .7)[i]), f, rad(wig * 1.25)) for i in range(5)], gap=.6)
    # 머리: 베개를 베고 천장을 본다
    o, a, s = A(127.6, 30.8), rad(-41 + 3 * pop), 12.8; H_ = lambda q: put(q, o, a, s, True); S.cut([H_(q) for q in head('short') + [curve(q, 4) for q in ([(.02, 1.04), (-.10, 1.26, 1), (-.24, 1.02)], [(-.26, 1.0), (-.52, 1.16, 1), (-.44, .86)], [(-.44, .84), (-.74, .84, 1), (-.50, .60)])]] + ribbon([(122.5, 27.5), (128.4, 32.6)], [8.6, 6.4], 3), gap=.7)
    # 이불: 가슴에서 무릎까지 불룩
    q = curve([(127.0, 29.6 + br * .4), (121.6, 34.4 + br), (115.6, 34.0 + br), (109.0, 43.0), (105.4, 40.2), (103.4, 27.0), (102.6, 18.2), (108, 16.9), (114.5, 18.3), (121, 16.9), (127.6, 18.0), (129.6, 23.6)], 7); card(S, q, PALE)
    for P in ([(108.6, 41.0), (110.6, 32), (109.4, 20)], [(115.4, 32.4 + br), (116.8, 26), (115.6, 19.6)], [(122.0, 25.6), (123.4, 22.6), (122.6, 19)]): S.cut(ribbon(P, [.2, .8, .3], 6), tone=FAN)
    # 휴대폰과 팔
    e, hd = A(115.4, 26.8 + br * .6), H_([(.06, .15)])[0]; S.cut([H_(put(rrect(-.33, -.135, .33, .135, .06), (-.02, .36), rad(-52)))], tone=W_, gap=.5); S.cut(H_(disc((-.155, .53), .035)))
    S.cut(limb([A(124.0, 28.4), e, hd], [(0, 2.5), (1, 2.1), (2, 1.75)], .16) + [put(x, hd, math.atan2(*(hd - e)[::-1]), 48) for x in HAND['fist']], gap=.7)
# ---------------------------------------------------------------- 말풍선 속의 거짓말
RUNNER = Man(20.5, hair='short', top='shirt', leg='pants', flip=True, gap=.45)
def bubble(S, t):
    k = 1 + .07 * sum(damp(t, a, 3.0, .16) for a in TALK); c = A(123., 74.6); c2 = A(111., 74.6); T = lambda q: put(np.asarray(q, float) - c2, c2, 0, k); a = np.linspace(rad(-62), rad(-62 + 336), 60); q = T(np.vstack([np.stack([c[0] + 22.6 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8, c[1] + 15.0 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8], 1), [(127.4, 48.6)]])); card(S, q, W_, .75)
    ph = 1.9 * t + .2133; m = RUNNER; m.H = 20.5 * k; p = run(ph, 1.05, 17, air=.09); p.update(x=T([(120.5, 0)])[0][0], y=T([(0, 63.8)])[0][1]); S.cut(T(rect(106.5, 62.6, 137.5, 63.6))); m.draw(S, p)
    for i, (y, l) in enumerate(((84, 6.0), (77, 8.0), (70, 5.5))): x = 131.2 + 2.2 * ((3.1 * t + .37 * i) % 1.); S.cut(ribbon([T([(x, y)])[0], T([(x + l, y)])[0]], [.4, 1.2], 1))
# ---------------------------------------------------------------- 낙엽: 시계 뒤로 떨어져 바닥에 쌓인다(사람에게는 닿지 않는다)
OVAL = curve([(0, 1., 1), (.30, .52), (.36, .05), (.20, -.42), (0, -.62), (-.20, -.42), (-.36, .05), (-.30, .52)], 6); MAP = [(0, 1.), (.15, .64), (.38, .78), (.34, .46), (.80, .56), (.68, .32), (.96, .16), (.52, -.04), (.60, -.24), (.10, -.16)]; MAP = A(*MAP, *[(-x, y) for x, y in MAP[:0:-1]])
def leaf(S, p, a, s, k, fy=1.):
    T = lambda q, z=1.: put(np.asarray(q, float) * z, (0, 0), a, s) * (1, fy) + p; B = MAP if k else OVAL; S.cut([T(B, 1.16)] + [T(x) for x in ribbon([(0, -.2 if k else -.5), (.03, -.62), (.12, -.95)], .12, 4)], gap=.4); S.cut(T(B, .92 if k else .88), tone=FAN); S.cut([T(x) for x in ribbon([(0, -.35), (0, .66)], .07, 1)])
#         내려앉는 자리, 높이, 누운 각, 크기, 단풍인가, 떨어지기 시작하는 때, 처음 자리
LEAF = [(67, 1.2, 80, 4.2, 0, .62, 72), (93, 1.3, -65, 4.4, 1, .78, 90), (57, 1.2, -100, 4.4, 1, 1.24, 74), (89.5, 2.6, 110, 4.0, 0, 1.38, 84), (72, 2.4, -75, 4.2, 0, 1.48, 70), (6.0, 1.3, 70, 4.4, 0, 1.30, 4), (50, 1.2, 95, 4.0, 0, 1.92, 71), (63, 3.2, 60, 4.3, 0, 1.98, 78), (95.5, 3.6, 85, 4.0, 0, 2.06, 88), (4.5, 3.4, -80, 4.0, 1, 2.10, 6), (76, 3.8, 100, 4.0, 1, 2.16, 82), (85, 4.4, -95, 4.2, 0, 2.24, 92), (60, 5.4, -70, 4.0, 1, 2.34, 66), (69, 5.2, 115, 4.0, 0, 2.44, 86)]
def leaves(S, t):
    for i, (x, y, a, z, k, t0, x0) in enumerate(LEAF):
        if t <= t0: continue
        u = lin(t, t0, t0 + .88); v = 1 - u; fy = .52 + .48 * ease(v, 0, .3); xx = x + (x0 - x) * min(1, v * 1.35) ** 1.5 + (2.6 if 20 < x else 1.2) * sin(2 * pi * (1.3 * u + i * .3)) * v; leaf(S, A(xx, G0 + y + 98 * v), rad(a + (150 * sin(4.2 * v + i) * v)), z, k, fy)
# ---------------------------------------------------------------- 기다리는 친구
F = Man(80, hair='bun', top='jacket', leg='slim', thumb=1); FX = 24.; B0 = dict(x=FX, y=G0, nh='flat', fh='fist')
P0 = dict(B0, lean=-3, hunch=0, pel=0, head=-7, na=(47, 50), fa=(-5, 12), nl=(4, 3, 0), fl=(-7, 3, 0)); P1 = dict(B0, lean=-1, hunch=7, pel=1, head=2, na=(43, 53), fa=(-3, 16), nl=(8, 6, 0), fl=(-5, 3, 0)); P2 = dict(B0, lean=2, hunch=14, pel=4, head=11, na=(38, 56), fa=(0, 12), nl=(5, 4, 0), fl=(-8, 5, 0)); P3 = dict(B0, lean=4, hunch=22, pel=5, head=26, na=(33, 60), fa=(1, 12), nl=(8, 11, 0), fl=(-4, 9, 0)); P4 = dict(B0, lean=-4, hunch=24, pel=-3, head=5, na=(33, 62), fa=(0, 9), nl=(6, 8, 0), fl=(-6, 7, 0))
def draw(S, t):
    S.lit = np.array(W_, np.float32); S.cut(rect(-5, G0 - 1.4, 155, G0)); leaves(S, t); clock(S, t); S.ox = 2.; bed(S, t); S.ox = 1.; bubble(S, t); S.ox = 0.
    q = seq(t, (0, P0), (.20, {**P0, 'lift': 1.4, 'head': -9}), (.42, P0), (SPIN[0][0], P0), (SPIN[0][0] + .40, P1), (SPIN[1][0], P1), (SPIN[1][0] + .40, P2), (SPIN[2][0], P2), (SPIN[2][0] + .55, P3), (HANG + .10, P3), (HANG + .34, P4))
    sp = max(sin(pi * lin(t, a, a + d)) for a, d in SPIN); q['lean'] += 3.2 * sin(38 * t) * sp; tap = max(0, sin(2 * pi * 4.2 * t)) * (ease(t, 1.0, 1.05) * (1 - ease(t, 1.24, 1.28)) + ease(t, 1.70, 1.75) * (1 - ease(t, 1.92, 1.96))); q['nl'] = (*q['nl'][:2], q['nl'][2] + 24 * tap); drop = damp(t, HANG + .12, 3.4, .10); q['na'] = (q['na'][0] - 5 * drop, q['na'][1])
    F.solve(q); w = F.at('narm', 2); an = rad(F.J['nhand']); S.group(F.parts())
    dry = step(t, 0, .36, .70, 1.); puff = sum(math.exp(-((t - a - .10) / .09) ** 2) for a, _ in SPIN); slump = over(t, HANG, .24, 1.8); gam(S, w + A(cos(an), sin(an)) * 6.0 + A(0, .8), dry, -math.degrees(an) * 0 + 2 * step(t, 0, -1, 1, -1) - 6 * slump, 10.0 * (1 + .05 * dry), .05 * slump - .05 * puff + .05 * damp(t, HANG + .1, 3.2, .12))
    k = ease(t, HANG + .16, HANG + .30)
    if k > 0: S.cut(F.on_head(A((.60, .262 + .02 * k), (.27, .225), (.56, .262 - .135 * k))), tone=W_)     # 어이없어 벌어진 입
    if t > SIGH:                                                                               # 한숨
        u = lin(t, SIGH, SIGH + .5); m = F.headpt((.60, .16)); [S.cut(disc(m + A(2.5 + (5 + 2 * i) * u, -1.2 + .6 * u + .8 * i), (1.5 + .8 * i) * (.5 + u) * (1 - ease(u, .7, 1)), 20), tone=FAN) for i in range(3) if u < 1]
if __name__ == '__main__': play('c11-gotgam', DUR, draw)
