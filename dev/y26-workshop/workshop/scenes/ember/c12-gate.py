"""12장(11월) 수능 날 아침: 왼쪽에 경찰차가 끼익 서고, 뒷문에서 책가방 멘 수험생이 뛰쳐나와 전력 질주, 닫히는 교문 틈으로 쏙. 문이 철컹 닫히고, 차에서 내린 경찰이 거수경례, 수험생은 꾸벅.
자리는 셋: 차(왼쪽) · 달리는 길(가운데) · 교문(오른쪽). 우리는 학교 안쪽에서 본다: 차는 문 너머 멀리(옅은 종이), 학생은 달려오며 커진다. 빛깔은 경찰등의 빨강과 파랑뿐.
창틀이 없다: 답안지 위에 팝업 카드처럼 선다. 바탕은 순백, 바닥 선(밑에서 6%) 아래는 비우고, 선은 양 끝 6% 를 비우고, 차도 문짝도 가장자리에서 잘리지 않는다(문은 접히는 교문: 끝 살은 서 있고 살 사이가 벌어지며 닫힌다)."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
DUR = 3.4; OUT, RUN0, JUMP, FRONT, BANG, SAL = .36, .56, 1.40, 1.60, 1.92, 2.44
CUES = [(.05, 'siren'), (.10, 'skid'), (OUT + .04, 'leap'), (.74, 'step'), (.98, 'step'), (1.24, 'step'), (JUMP + .02, 'leap'), (BANG, 'clang'), (SAL + .04, 'swish'), (2.62, 'bow')]
GF, GN, NOSE, FAR, CK, X0, X1 = 11., 6., 58., haze(.13), .95, 9., 141.                         # 먼 땅(차), 가까운 땅(문), 멈춘 차의 코, 먼 종이, 차의 크기, 바닥 선의 두 끝
# ---------------------------------------------------------------- 경찰차: 코가 (0, 0), 앞이 +x
BODY = curve([(-54, 6.4, 1), (-55.2, 13), (-55, 21), (-53.2, 25), (-50.6, 32.5), (-46.5, 37.4), (-41, 38.6), (-28, 38.6), (-22.5, 37.0), (-14.5, 26.4), (-5.4, 24.0), (-1.2, 20.6), (.5, 14), (.7, 8), (-.6, 6.4, 1)], 8)
WIN = [curve([(-49.8, 27.4, 1), (-47.4, 33.2), (-44.0, 35.0), (-37.6, 35.0, 1), (-37.6, 27.4, 1)], 6), curve([(-35.2, 27.4, 1), (-35.2, 35.0, 1), (-27.2, 35.0), (-22.8, 32.8), (-18.0, 27.4, 1)], 6)]
WX = (-42.8, -11.8)
def car(S, x, pitch, t, door, cop):
    a = rad(pitch); T = lambda q: put(q, (x, GF), a, CK); hub = [put([(wx, 6.9)], (x, GF), a * .3, CK)[0] for wx in WX]
    S.cut([T(BODY)] + [disc(h, 7.0 * CK) for h in hub], tone=tuple(S.lit)); S.cut(T(BODY), tone=FAR, holes=[T(q) for q in WIN] + [T(disc((wx, 6.9), 8.3)) for wx in WX] + [T(A((-60, 15.6), (2, 15.6), (2, 18.0), (-60, 18.0)))], gap=.8)
    if cop > 0:                                                                                # 앞창 안의 경찰: 모자 쓴 머리와 어깨
        o = (x - 26.2 * CK, GF + (27.0 - 9 * (1 - cop)) * CK); clip(S, [put(h, o, a, 7.6 * CK) for h in head('police')] + [put(curve([(-5.4, -3), (-4.2, 1.0), (-1.4, 1.9), (2.0, 1.2), (4.2, -3)]), o, a, CK)], T(WIN[1]), FAR)
    if door > .02:                                                                             # 뒷문: 캄캄한 문 자리와, 우리 쪽으로 열린 문짝
        k = door; S.cut(T(rrect(-48.6, 9.2, -36.6, 35.6, 1.4))); S.cut([T(A((-36.6, 9.0), (-36.6 + 8.4 * k, 9.0 - 3.4 * k), (-36.6 + 8.4 * k, 34.6 + 2.0 * k), (-36.6, 36.0)))], tone=FAR, gap=.7, holes=[T(A((-35.2, 27.4), (-36.6 + 7.2 * k, 27.0), (-36.6 + 7.2 * k, 33.4 + 1.4 * k), (-35.2, 34.4)))] if k > .5 else ())
    for h in hub: S.cut(disc(h, 4.0 * CK), tone=tuple(S.lit)); S.cut(disc(h, 7.0 * CK), tone=FAR, holes=[disc(h, 3.0 * CK)]); S.cut(disc(h, 1.4 * CK), tone=FAR)
    S.cut(T(rrect(-43.6, 38.0, -26.4, 40.2, .8)), tone=FAR)
    for k, (lx, col) in enumerate(((-39.6, RED), (-30.4, BLUE))):                             # 경찰등: 번갈아 번쩍
        on = ease(.5 + .5 * cos((t * 4.0 - .5 * k - .5) * 2 * pi), .35, .65); c = np.array(col) * (.30 + .70 * on); q = curve([(lx - 4.2, 40.0, 1), (lx - 3.9, 43.8), (lx - 2.3, 45.4), (lx + 2.3, 45.4), (lx + 3.9, 43.8), (lx + 4.2, 40.0, 1)], 6)
        if on > .02:
            S.halo(T([(lx, 44)])[0], 24, (1., .30, .24) if k == 0 else (.34, .52, 1.), .55 * on)
            for b in (-58, -20, 20, 58): u = A(sin(rad(b)), cos(rad(b))); S.cut(ribbon([T([A(lx, 42.4) + u * 6.8])[0], T([A(lx, 42.4) + u * (7.0 + 5.6 * on)])[0]], [1.7, 1.0], 3), tone=col)
        S.cut(T(q), tone=tuple(c))
def clip(S, shape, win, tone):
    """창 안에서만 보이게"""
    b = S.box([win], 2); m = np.minimum(S.mask(shape, b), S.mask(win, b)) > 0; x0, y0, x1, y1 = b; X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, S.w), min(y1, S.h)
    if X1 > X0 and Y1 > Y0: m = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; S.pic[Y0:Y1, X0:X1][m] = tone; S.ink[Y0:Y1, X0:X1][m] = 1
# ---------------------------------------------------------------- 교문: 기둥과 옆으로 미끄러지는 문짝
PX, PW, TOP_, PE = 96., 8.8, 61., 139.4                                                          # 기둥의 자리와 너비, 문짝의 높이, 문짝의 끝 살
def pillar(S): x, w = PX, PW; S.cut([rect(x, GN - 1, x + w, 80), rect(x - 1.7, 79, x + w + 1.7, 83.2), rect(x - 1.1, GN - 1, x + w + 1.1, 11.5), disc((x + w / 2, 86.6), 4.0)], gap=.8)
def leaf(S, x):
    q = [rect(x, 7.4, x + 3.2, TOP_ + 3), rect(PE - 3.2, GN - .7, PE, TOP_ + 3)] + [rect(x, a, PE, b) for a, b in ((10.6, 13.4), (TOP_ - 10, TOP_ - 7.6), (TOP_ - 2.8, TOP_ - .2))] + [disc((c, TOP_ + 4.8), 2.4) for c in (x + 1.6, PE - 1.6)]
    for i in range(1, 4): bx = x + 1.6 + (PE - 3.2 - x) * i / 4; q += [rect(bx - .9, 11, bx + .9, TOP_), A((bx - 1.8, TOP_ - .4), (bx, TOP_ + 5.0), (bx + 1.8, TOP_ - .4))]
    q += [disc((x + 1.9 + (PE - 3.2 - x) * u, 7.2), 1.9) for u in (0, .5)]; S.cut(q)
def lead(t):
    """문짝 앞 끝의 자리: 미끄러져 오다가, 학생이 빠져나가자마자 바로 뒤에서 쾅"""
    e = PX + PW + .1
    if t < FRONT: return float(keys(t, (0, 130.6), (.5, 128.4), (JUMP, e + 25.0), (FRONT, e + 20.5)))
    if t < BANG: return e + 20.5 * (1 - ((t - FRONT) / (BANG - FRONT)) ** 1.8)
    return e + 2.1 * abs(sin((t - BANG) * 15)) * math.exp(-(t - BANG) * 8)
# ---------------------------------------------------------------- 사람
BAG = curve([(-.070, .082), (-.135, .104), (-.215, .080), (-.246, .0), (-.242, -.095), (-.205, -.132), (-.10, -.134), (-.066, -.10)], 7)
HN = 71.; KID = Man(HN, hair='ponytail', top='jacket', leg='pants', thumb=1); COP = Man(58, hair='police', top='jacket', leg='pants', thumb=1)
LAND = dict(lean=30, hunch=16, pel=15, head=20, na=(14, 34), fa=(2, 40), nl=(30, 42, 0), fl=(-8, 32, -20), sway=-20)
def student(S, t):
    m = KID; m.flip = False
    def go(q, a=0.): m.solve(q); S.group(m.parts(under=[(m.on_chest(BAG, rad(a)), dict(gap=.75))]))
    if t < OUT: return
    if t < RUN0:                                                                               # 뒷문에서 튀어나온다
        u = lin(t, OUT, RUN0); m.H = 53 + 2 * u; p = seq(u, (0, dict(lean=34, hunch=16, pel=20, head=10, na=(20, 60), fa=(60, 40), nl=(70, 95, -10), fl=(20, 70, -30))), (.45, dict(lean=26, hunch=6, pel=8, head=0, na=(-60, 80), fa=(75, 50), nl=(78, 62, 6), fl=(-26, 24, -40))), (1, run(.80, 1.05, 20)))
        return go({**p, 'x': 18 + 15.5 * u, 'y': GF - 1.2 * u + 5.0 * 4 * u * (1 - u), 'sway': 30 * u}, 8 * u)
    if t < JUMP:                                                                               # 달린다: 다가오며 커진다
        u = lin(t, RUN0, JUMP); m.H = 55 + (HN - 55) * u; ph = .80 + 1.62 * u; x = 33.5 + 65.5 * (u * .78 + .22 * u * u); q = run(ph, 1.08, 19, air=.075, x=x, y=GF - 1.2 - (GF - 1.2 - GN) * u, sway=24 + 12 * sin(4 * pi * ph))
        if u > .86: q = mix(q, {**PUSH, 'x': x, 'y': q['y']}, ease(u, .86, 1.) * .9)
        return go(q, 7 * sin(4 * pi * ph))
    m.H = HN
    if t < 2.04:                                                                               # 닫히는 문틈으로 몸을 던진다: 크게 벌린 다리, 앞으로 뻗은 팔
        u = lin(t, JUMP, 2.04); p = seq(u, (0, PUSH), (.30, FLY), (.50, {**FLY, 'lean': 20, 'nl': (58, 20, 8)}), (.74, LAND), (1, {**LAND, 'lean': 25})); a = min(u / .72, 1.)
        return go({**p, 'x': 99 + 20.8 * (1 - (1 - min(u / .9, 1.)) ** 1.7), 'y': GN + 9.5 * 4 * a * (1 - a), 'sway': 34 - 74 * ease(u, .6, 1)}, 16 * sin(pi * a))
    up_ = dict(lean=2, hunch=2, pel=0, head=0, na=(8, 14), fa=(2, 16), nl=(5, 5, 0), fl=(-5, 3, 0), sway=-46); bow = dict(lean=27, hunch=15, pel=13, head=38, na=(16, 20), fa=(12, 22), nl=(1, 2, 0), fl=(-4, 2, 0), sway=-62)
    if t < 2.42: return go({**seq(t, (2.04, {**LAND, 'lean': 25}), (2.20, {**LAND, 'lean': 20, 'sway': -46}), (2.42, up_)), 'x': 119.8 + 5.2 * ease(t, 2.12, 2.42), 'y': GN})
    m.flip = True; go({**seq(t, (2.42, up_), (2.52, up_), (2.80, bow), (DUR, {**bow, 'lean': 26})), 'x': 125 + 6.0 * ease(t, 2.46, 2.84), 'y': GN}, 6 * ease(t, 2.6, 2.8))           # 돌아서서 꾸벅
PUSH = dict(lean=26, hunch=6, pel=12, head=2, na=(-40, 64), fa=(58, 58), nl=(66, 86, -6), fl=(-22, 16, -46), sway=34)
FLY = dict(lean=25, hunch=2, pel=8, head=-4, na=(66, 18), fa=(-58, 34), nl=(66, 20, 12), fl=(-42, 36, -62), nh='open', sway=30)
STAND = dict(na=(3, 14), fa=(-4, 14), nl=(2, 3, 0), fl=(-3, 3, 0), lean=0, head=0); ATT = dict(na=(3, 8), fa=(-3, 6), nl=(1, 1, 0), fl=(-2, 1, 0), lean=-3, hunch=-3, head=-3, nh='flat')
def officer(S, t):
    if t < 1.15: return
    m = COP; w = lin(t, 1.15, 2.0); x = 47.5 + 24 * w; Y_ = GF - 1.5; ph = .15 + 1.5 * w
    q = walk(ph, 1.0, 3) if w < 1 else seq(t, (2.0, walk(ph, 1.0, 3)), (2.14, STAND), (SAL - .04, STAND), (SAL + .10, ATT), (DUR, ATT)); q = {**q, 'x': x, 'y': Y_}; m.solve(q)
    k = ease(t, SAL - .04, SAL + .12)
    if k > 0: tip = m.headpt((.50, .66)); hd = tip + (.094 * m.H, -.056 * m.H); w0 = m.at('narm', 2); m.solve({**q, 'nt': tuple(w0 * (1 - k) + hd * k + (5.0 * sin(pi * k), 0)), 'ne': -1 if k > .35 else 1, 'reach': 1 + .22 * k}); a = m.at('narm', 2); d = tip - a; m.J['nhand'] = m.J['nhand'] * (1 - k) + math.degrees(math.atan2(d[1], d[0])) * k
    S.group(m.parts())
def draw(S, t):
    x = NOSE - 6.4 * (1 - ease(t, -.25, .34)) if t < .34 else NOSE; brake = -2.4 * sin(min(max(t / .36, 0), 1) * pi) + 1.4 * damp(t, .36, 3.6, .14) * (t >= .36)
    S.cut(rect(X0, GF - 1.0, PX, GF - .2), tone=haze(.5))
    officer(S, t) if t < 1.62 else None                                                       # 차 뒤에서 걸어 나온다
    car(S, x, brake, t, ease(t, OUT - .06, OUT + .06), 1 - ease(t, .98, 1.12))
    for i in range(5):                                                                        # 급히 설 때 이는 먼지
        u = lin(t, .05 + .05 * i, .60 + .05 * i)
        if 0 < u < 1: S.cut(disc((x - 47 + 1.6 * i - 4 * u, GF + 1.5 + 5 * u + (i % 2) * 1.6), (1.6 + 2.6 * u ** .6) * (1 - ease(u, .5, 1))), tone=haze(.62))
    S.cut(rect(X0, GN - 1.4, X1, GN))
    officer(S, t) if t >= 1.62 else None
    leaf(S, lead(t)); behind = t < FRONT
    if not behind: pillar(S)
    student(S, t)
    if behind: pillar(S)
if __name__ == '__main__': play('c12-gate', DUR, draw)
