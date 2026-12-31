"""10장(9월) ★ 사직: 책상에 엎드린 회사원 앞에 서류 더미가 또 쿵. 벌떡 일어나 두 팔로 서류를 하늘로 뒤엎고, 목의 빨간 넥타이를 잡아채 이마에 질끈 두르고,
책상 위로 훌쩍 뛰어올라 두 발로 선다. 그 순간 등 뒤에 둥근 무대 빛. 마이크를 입에 대고, 다른 팔은 옆으로 쭉 뻗고, 고개를 젖혀 길게 뽑는다. 서류는 눈처럼 내린다. 빨강은 넥타이 하나."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
DUR = 4.3; DROP, UP, HIT, PULL, WRAP, KNOT, HOP, STOMP, SONG, END = .24, .50, .66, 1.00, 1.18, 1.46, 1.68, 1.96, 2.18, 3.30
CUES = [(DROP, 'thud'), (UP, 'jump'), (HIT, 'throw'), (PULL + .04, 'whip'), (KNOT, 'tight'), (HOP, 'jump'), (STOMP, 'stomp'), (SONG, 'song'), (END, 'pose')]
G0, DT_, DX = 7., 37., 32.; WALL, SPOT, PAGE = (.74, .47, .21), (1., .92, .74), (1., .97, .88)                    # 바닥, 책상 높이, 책상 왼쪽 끝, 사무실의 빛, 무대의 빛, 종이
W = Man(74, hair='messy', top='shirt', arm='jacket', leg='pants', thumb=1); W.B = {**W.B, 'ha': 1.25}
# ---------------------------------------------------------------- 서류
RN = np.random.default_rng(8); PILE = [(RN.uniform(-1.1, 1.1), RN.uniform(-1.2, 1.2), i % 4 == 2) for i in range(12)]
def bundle(S, x, y, i, h=2.75):
    dx, a, dark = PILE[i]; T = lambda q: put(q, (x + dx, y), rad(a)); S.cut(T(rect(-7.6, 0, 7.6, h)))
    if dark: S.cut(T(rect(-6.4, .9, -2.4, h - .9)), tone=PAGE)
    else: S.cut([T(rect(-7.2, .50, 7.2, h - .15))], tone=PAGE); S.cut(T(rect(-5.6, 1.35, 7.2, 1.62)), tone=haze(.3))
def sheet(S, c, a, f, sz=1.):
    """종이 한 장: a 기울기(도), f 앞뒤로 누운 만큼(-1..1), 조금 휜다"""
    w, h = 4.2 * sz, 5.9 * sz * f; u = np.linspace(-1, 1, 9); b = 1.1 * sz * (1 - abs(f) * .6); e = lambda v, k=1.: np.stack([u * w * k, np.full(9, v * h) + b * (u * u - .4)], 1); T = lambda q: put(q, c, rad(a)); P = T(np.vstack([e(-1), e(1)[::-1]])); m = P.mean(0); S.cut(P + 0.); S.cut(strip(T(np.vstack([e(-1), e(1)[::-1], e(-1)[:1]])), .28, .28))
    S.cut(P, tone=PAGE)
    if abs(f) > .35:
        for v in (-.55, -.15, .25): S.cut(ribbon(T(e(v, .62 if v > -.5 else .4)), .5, 1), tone=haze(.12))
    S.cut(strip(T(np.vstack([e(-1), e(1)[::-1], e(-1)[:1]])), .27, .27))
#      끝 자리(DUR 의 자리), 기울기, 도는 빠르기, 크기
SH = [((9, 75), 20, .55, 1.), ((23.5, 67.5), -30, .45, 1.), ((10, 55), 50, .5, 1.), ((26, 48.5), -12, .6, .95), ((8, 107), -40, .5, 1.), ((21, 120), 25, .6, .95), ((74.5, 77), 12, .5, 1.), ((68.5, 61.5), -36, .55, 1.), ((75, 46.5), 40, .5, .95), ((39, 122), -18, .45, 1.), ((57, 125), 30, .6, 1.), ((14, 135), 70, .5, 1.), ((48, 140), 10, .5, 1.), ((74, 134), -30, .5, 1.)]
LIE = [((36.0, 37.4), .10, 1.86), ((24.5, 7.5), .22, 2.70), ((7., 7.5), .04, 2.05)]; FALL = 15.
def sheets(S, t):
    if t < HIT: return
    rn = np.random.default_rng(3)
    for i, (F, a, k, z) in enumerate(SH):
        d = .012 * i % .09; t1 = HIT + .40 + d; p0 = A(rn.uniform(53, 63), rn.uniform(40, 62)); F = A(*F); sway = lambda q: A(2.4 * sin(2 * pi * (k * q + i * .3)), 0); p1 = F + (0, FALL * (DUR - t1)); u = lin(t, HIT + d * .5, t1); q = p0 + (p1 - p0) * (1 - (1 - u) ** 2.4) + sway(t) * u if u < 1 else F + (0, FALL * (DUR - t)) + sway(t)
        sheet(S, q, a + 26 * sin(2 * pi * (.5 * k * t + i * .37)), .42 + .5 * abs(sin(2 * pi * (.55 * k * t + i * .23))), z)
    for i, (F, d, tl) in enumerate(LIE):                                                       # 내려앉는 종이
        F = A(*F); p0 = A(rn.uniform(53, 63), rn.uniform(40, 60)); t1 = HIT + .38 + d; p1 = A(F[0] * .7 + 14, 88 + 3 * i); u = lin(t, HIT + d * .5, t1); v = lin(t, t1, tl); q = p0 + (p1 - p0) * (1 - (1 - u) ** 2.4) if u < 1 else p1 + (F - p1) * A(ease(v), v) + A(3 * sin(2 * pi * (.7 * t + i * .4)) * (1 - v) * min(4 * v, 1), 0)
        sheet(S, q, (20 - 15 * i) * (1 - v) + 20 * sin(5 * t + i) * (1 - v), .10 + (.3 + .4 * abs(sin(3 * t + i))) * (1 - v), 1.)
# ---------------------------------------------------------------- 책상, 의자, 마이크
def desk(S):
    S.cut([rect(DX, DT_ - 3.0, 72.6, DT_), rect(DX + 2.2, G0, DX + 4.6, DT_ - 2), rect(50, G0, 72, DT_ - 2)], gap=S.gap); [S.cut(rrect(52.6, y, 72, y + 6.4, .8), tone=haze(.10)) or S.cut(rect(58, y + 3.9, 63, y + 4.8), tone=WALL) for y in (10.4, 18.6, 26.0)]
def chair(S, x, tip=0.):
    T = lambda q: put(q, (x, G0), rad(tip)); S.cut([T(q) for q in [rrect(-8.5, 15.6, 8.5, 18.8, 1.4), rect(-1.1, 4, 1.1, 16), *ribbon([(-9, 2.6), (0, 5.2), (9, 2.6)], 1.7, 6), disc((-9, 1.5), 1.6), disc((9, 1.5), 1.6), disc((0, 1.5), 1.6), *ribbon([(-7, 17), (-11.0, 21), (-10.6, 30)], 1.8, 6), *ribbon([(-10.2, 27), (-9.0, 36), (-10.4, 45)], [3.6, 4.4, 3.2], 6)]], tone=haze(.10))
def mic(S, b, d):
    """b 공의 가운데, d 입 쪽을 보는 각(도). 자루를 감아쥔 손(갈라진 손가락)까지"""
    r = rad(d); f = -1 if cos(r) < 0 else 1; T = lambda q: put(np.asarray(q, float) * (1, f), b, r); S.group([([T(disc((0, 0), 3.35, ry=3.15)), T(A((-2.4, 2.1), (-2.4, -2.1), (-17.4, -1.25), (-17.4, 1.25)))], {})]); S.cut([T(q) for q in ribbon([(-3.35, -2.3), (-3.35, 2.3)], .62, 1)], tone=SPOT)
    S.group([([T(rrect(-14.2, -3.5, -7.3, 3.3, 1.9)), *[T(q) for q in ribbon([(-10.4, 2.5), (-7.6, 3.3), (-5.4, 2.9)], [2.6, 2.5, 1.7], 5)]], {})], gap=.55); S.cut([T(q) for x in (-8.9, -10.6, -12.3) for q in ribbon([(x + .25, -3.2), (x, -1.4), (x + .1, .9)], [.55, .5, .2], 4)], tone=SPOT)
def note(S, x, y, k=1., two=False):
    H = 9 * k; q = lambda x: [put(disc((0, 0), 2.1 * k, ry=1.55 * k), (x, y), rad(22)), rect(x + 1.25 * k, y, x + 2.0 * k, y + H)]
    S.cut(q(x) + (q(x + 6.2 * k) + [A((x + 1.25 * k, y + H), (x + 8.2 * k, y + H + 1.2 * k), (x + 8.2 * k, y + H - 1.2 * k), (x + 1.25 * k, y + H - 2.4 * k))] if two else [curve([(x + 1.3 * k, y + H), (x + 3.6 * k, y + H - 2.4 * k), (x + 4.6 * k, y + H - 5.4 * k), (x + 3.4 * k, y + H - 3.6 * k), (x + 1.3 * k, y + H - 2.6 * k)], 5)]))
def knuckles(k):
    """주먹 쥔 손의 네 손가락을 가르는 밝은 금과, 도톰한 마디"""
    return W.on_hand(k, [disc((.071, y), .0125, 12) for y in (-.029, -.010, .010, .028)]), W.on_hand(k, [q for y in (-.0195, .0, .019) for q in ribbon([(.089, y * 1.03), (.066, y), (.038, y * .90)], [.0066, .0054, .0030], 3)])
# ---------------------------------------------------------------- 회사원
SLUMP = dict(x=14.5, y=G0, hipy=.318, pel=22, lean=50, hunch=16, head=80, nt=(50.0, 39.0), ft=(52.5, 39.2), np=(24.5, G0), fp=(29.5, G0), nh='open', fh='open', ne=1, fe=1)
TOES = dict(x=22, y=G0, lean=-5, pel=0, hunch=-4, head=-16, na=(120, 14), fa=(134, 12), nl=(3, 4, -6), fl=(-7, 4, -10), nh='open', fh='open', lift=1.5)
CROUCH = dict(x=20.5, y=G0, lean=34, pel=20, hunch=8, head=20, nt=(48, 44), ft=(51, 42), nl=(38, 40, 0), fl=(20, 44, 0), nh='open', fh='open')
STAND = dict(x=21, y=G0, lean=-1, pel=0, hunch=2, head=2, na=(20, 60), fa=(-10, 30), nl=(5, 5, 0), fl=(-7, 5, 0), nh='fist', fh='fist')
def tails(S, p, t, k=1., back=182):
    """이마에서 뒤로 휘날리는 넥타이 두 끝"""
    for L, ph, w, da in ((13.5, 0., 4.4, -4), (10.5, .45, 3.6, 16)): u = np.linspace(0, 1, 10); a = rad(back + da); q = np.array(p) + np.outer(u * L * k, A(cos(a), sin(a))) + np.outer(1.7 * u ** .8 * np.sin(2 * pi * (1.05 * u - 2.1 * t + ph)), A(-sin(a), cos(a))); S.cut(ribbon(q, [1.5, 2.6, w * .85, w, w * .9, .5], 3), tone=RED, gap=.5)
BAND = curve([(-.535, .60), (-.30, .665), (.0, .69), (.26, .685), (.435, .665, 1), (.445, .84, 1), (.20, .885), (-.10, .885), (-.38, .845), (-.56, .775, 1)], 5)
def worn(S, t, v):
    """목에 맨 넥타이: v 앞으로 날리는 각"""
    p = W.chest((.042, .004)); H = W.H; a0 = rad(-90 + v); q = [p, p + A(cos(a0), sin(a0)) * 7, p + A(cos(a0), sin(a0)) * 15 + (.6 * sin(9 * t), 0)]; S.cut(ribbon(q, [1.9, 3.2, 4.4], 6, (True, False)) + [disc(p, 1.6)], tone=RED); e = A(cos(a0), sin(a0)); n = A(-e[1], e[0]); S.cut(np.array([q[2] + n * 2.2, q[2] + e * 3.2, q[2] - n * 2.2]), tone=RED)
def sing(t):
    """책상 위의 노래: 두 발을 벌려 딛고, 박자에 맞춰 들썩이다가 END 에서 뒤로 젖히며 팔을 쭉 뻗는다"""
    b = (t - SONG) / .36; fin = over(t, END - .34, .36, 1.1); on = ease(t, SONG - .10, SONG + .12); sw = sin(pi * b) * (1 - ease(t, END - .34, END - .1)) * on; bt = abs(sin(pi * b)) * (1 - ease(t, END - .34, END - .1)) * on; vib = .5 * sin(2 * pi * 5.2 * t) * ease(t, END + .1, END + .3)
    return dict(x=52.2 + .5 * sw - .6 * fin, y=DT_, np=(61.0, DT_), fp=(43.6, DT_), hipy=.474 - .016 * bt - .004 * fin, pel=-2 - 3 * fin, lean=-3 + 4 * sw - 10 * fin, hunch=-3 - 5 * fin, head=-9 + 6 * sw - 27 * fin + vib, fa=(-62 + 12 * sw - 26 * fin, 14 - 14 * fin + 1.5 * vib), fh='spread', nh='fist', fw=0)
def hold(q, g=1., rest=None):
    """마이크를 입 앞에: 입에서 앞으로 뻗은 줄 위에 손을 놓는다. -> 공의 자리, 입 쪽을 보는 각"""
    W.solve(q); lip = W.headpt((.47, .19)); a = math.degrees(math.atan2(*(W.headpt((1.47, -.04)) - lip)[::-1])); e = A(cos(rad(a)), sin(rad(a))); ball = lip + e * 3.3; hw = ball + e * 10.7; T_ = hw * g + (0 if rest is None else rest * (1 - g)); nt = T_ + (0, -2.4)
    for _ in range(3): W.solve({**q, 'nt': tuple(nt), 'ne': -1}); c = W.at('narm', 2) + A(cos(rad(W.J['nhand'])), sin(rad(W.J['nhand']))) * .028 * W.H; nt = nt + (T_ - c)
    return c - e * 10.7, a + 180
def draw(S, t):
    v = ease(t, KNOT + .06, STOMP - .04); S.z, S.ox, S.oy = 1 - .16 * v, -.5 * v, 1.6 * v; S.pic[:] = WALL; k = lin(t, STOMP - .03, STOMP + .17)
    if k > 0: S.cut(disc((42.4, 78), 36.6 * (k * (2 - k)) + 1.2 * math.exp(-max(t - STOMP - .17, 0) * 6) * sin(30 * (t - STOMP)), 90), tone=SPOT)
    S.lit = S.pic.copy(); S.cut(rect(-15, G0 - 12, 95, G0)); hop = 1.3 * abs(sin(pi * (t - DROP) / .13)) * math.exp(-(t - DROP) * 9) if t > DROP else 0.
    chair(S, 13.5 - 1.0 * ease(t, UP + .02, .95) ** .8, 0)
    if t < HIT + .03: [bundle(S, 58, DT_ + 2.75 * i + hop * (i / 7), i) for i in range(6)]; d = DT_ + 2.75 * 6 + 60 * (1 - lin(t, -.12, DROP) ** 1.7) + hop; [bundle(S, 58.5, d + 2.75 * j, 6 + j) for j in range(4)]
    sheets(S, t); M = None
    # 자세
    if t < UP: q = {**SLUMP, 'hunch': 16 - 4 * math.exp(-(t - DROP) * 8) * (t > DROP), 'lift': 0}; q['head'] = 84 - 10 * (math.exp(-(t - DROP) * 7) if t > DROP else 0); W.solve(q)
    elif t < PULL: W.solve(seq(t, (UP, {**CROUCH, 'x': 15, 'hipy': .325, 'np': (24, G0), 'fp': (17, G0), 'nt': (49, 39), 'ft': (52, 39)}), (HIT - .04, {**CROUCH, 'hipy': .43, 'np': (24, G0), 'fp': (15, G0)}), (HIT + .12, TOES), (PULL - .10, {**TOES, 'lift': 0, 'na': (112, 20), 'fa': (128, 18)}), (PULL, {**STAND, 'na': (40, 110), 'fa': (30, 88)})))
    elif t < KNOT + .10:
        W.solve({**STAND, 'fa': (30, 88)}); nk, bk, f0 = W.chest((.06, .0)), W.headpt((-.52, .66)), W.at('farm', 2); w = ease(t, WRAP, KNOT); jerk = math.exp(-(t - KNOT) * 12) * (t > KNOT)
        nh = flow(t, (PULL, nk), (PULL + .10, nk + (10, -1)), (WRAP, W.headpt((1.30, 1.30))), (WRAP + .14, W.headpt((.0, 1.36))), (KNOT, bk + (-2.5, 1.5)), (KNOT + .10, bk + (-7, 0))); fh = flow(t, (PULL, f0), (WRAP, W.headpt((1.55, .85))), (WRAP + .14, W.headpt((.45, 1.42))), (KNOT, bk + (-1.5, 3)), (KNOT + .10, bk + (-6, 4)))
        W.solve({**STAND, 'nt': tuple(nh), 'ft': tuple(fh), 'ne': -1, 'fe': -1, 'head': 2 + 12 * w - 8 * jerk, 'lean': -1 + 3 * w})
    elif t < STOMP:                                                                            # 웅크렸다 훌쩍: 책상 위로
        lo = dict(x=20.5, y=G0, lean=34, pel=18, hunch=8, head=6, hipy=.37, np=(24.5, G0), fp=(15.5, G0), nl=(0, 0, 0), fl=(0, 0, 0), na=(-46, 24), fa=(-60, 20), nh='open', fh='open')
        if t < HOP: W.solve(mix({**STAND, 'nh': 'open', 'fh': 'open', 'na': (-10, 40), 'hipy': .49, 'np': (24.5, G0), 'fp': (15.5, G0)}, lo, ease(t, KNOT + .08, HOP - .04)))
        else:
            u = lin(t, HOP, STOMP); c = sin(pi * u); D = STOMP - HOP; hp = flow(t, (HOP, (21, G0 + .39 * W.H)), (HOP + .40 * D, (31, DT_ + .40 * W.H)), (HOP + .72 * D, (43, DT_ + .455 * W.H)), (STOMP, (52.2, DT_ + .40 * W.H))); f1 = flow(t, (HOP, (24.5, G0)), (HOP + .36 * D, (29, DT_ - 1)), (HOP + .66 * D, (47, DT_ + 9)), (STOMP, (61, DT_))); f2 = flow(t, (HOP, (15.5, G0)), (HOP + .44 * D, (21, DT_ - 4)), (HOP + .74 * D, (33, DT_ + 7.5)), (STOMP, (43.6, DT_)))
            W.solve(dict(x=hp[0], y=0, hipy=hp[1] / W.H, lean=22 - 12 * u, pel=10, hunch=6, head=2, np=tuple(f1), fp=tuple(f2), nl=(0, 0, -26 * c), fl=(0, 0, -34 * c), na=(-46 + 120 * ease(u, 0, .6), 34), fa=(-60 - 28 * ease(u, 0, .6), 12), nh='spread', fh='spread'))
    else:
        q = sing(t); d = math.exp(-(t - STOMP) / .10) * cos(2 * pi * (t - STOMP) / .42); q['hipy'] -= .10 * d; q['lean'] += 16 * d; q['pel'] += 8 * d; q['head'] += 8 * d; g = ease(t, STOMP - .04, STOMP + .18); M = hold(q, g, A(66., 74.))
    band = t >= WRAP + .10; t >= HOP and desk(S)
    if band: kn = W.headpt((-.53, .68)); tails(S, kn, t, ease(t, WRAP + .10, KNOT + .16), 182 - 22 * ease(t, HOP, STOMP) - 6 * ease(t, END - .3, END))
    fist = PULL - .03 <= t < KNOT + .10; K = {k: knuckles(k) for k in 'nf'} if fist else {}; P = W.parts(back=[(K['f'][0], {}), (K['f'][1], dict(tone=WALL))] if fist else ()); S.group(P[:-1])
    if UP + .06 <= t < PULL + .06: worn(S, t, float(keys(t, (UP, 60), (HIT + .1, 75), (.95, 22), (PULL, 20))))
    if band: S.cut(W.on_head(BAND), tone=RED); S.cut([disc(kn, 1.7)], tone=RED)
    if M and t > SONG - .04:                                                                   # 노래하느라 크게 벌린 입
        o = .75 + .25 * abs(sin(pi * (t - SONG) / .36)) if t < END - .2 else 1.; S.cut(W.on_head(A((.62, .278), (.20, .245), (.24, .19 - .03 * o), (.56, .262 - .165 * o))), tone=SPOT)
    S.group(P[-1:], gap=S.gap)
    if PULL + .06 <= t < KNOT:                                                                 # 손에 쥔 넥타이(주먹 밑에서 나온다)
        h = W.on_hand('n', A((.040, 0)))[0][0]; w = ease(t, WRAP, KNOT); u = np.linspace(0, 1, 9); L = 26 * (1 - .75 * w); q = h + np.stack([-L * u * (.35 + .65 * lin(t, PULL, WRAP)), -L * u * (.9 - 1.1 * lin(t, PULL, WRAP)) + 2.2 * np.sin(2 * pi * (u - 2.4 * t)) * u], 1); S.cut(ribbon(q, [2.0, 2.6, 3.4, 4.4, 4.4, .6], 3), tone=RED, gap=.5)
    if fist: S.cut(W.on_hand('n', [put(q, (0, 0), 0, 1.25) for q in HAND['fist']]) + K['n'][0], gap=.35 if PULL + .06 <= t < KNOT else 0.); S.cut(K['n'][1], tone=WALL)
    if M: mic(S, *M)
    t < HOP and desk(S)
    if t > SONG:
        for i, (x, y, s, two) in enumerate(((67.6, 93.0, 1.1, True),)): a = lin(t, SONG + .20 + .40 * i, SONG + .42 + .40 * i); a > 0 and note(S, x + 1.2 * sin(6 * t + i), y - 5 * (1 - a) + 1.0 * sin(5 * t + 2 * i), s * (.5 + .5 * a), two)
if __name__ == '__main__': play('c10-quit', DUR, draw, 'tall')
