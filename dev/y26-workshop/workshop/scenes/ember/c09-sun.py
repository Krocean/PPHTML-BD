"""c09-sun: 8월 폭염과 '모두의 양산'(긴 띠). 희게 이글거리는 온전한 둥근 해가 처음부터 끝까지 같은 자리에 떠 있다. 여섯 사람과 개 한 마리가 땀을 뚝뚝 흘리며 저마다 늘어져 있다.
속이 꽉 찬 검은 양산이 왼쪽부터 톡, 톡, 톡 펴지고(맨 끝, 양복 입은 아저씨의 것만 빨강), 바닥에 둥근 그늘이 생긴다. 그늘 속에서 저마다 허리를 펴고, 개도 그늘 안으로 들어와, 나란히 걷는다. 왼쪽 30 % 는 비운다(여행자의 발 자리)."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
DUR = 4.2; OP = [.80, 1.02, 1.24, 1.48, 1.70, 2.00]; GO = 2.42; CUES = [(0., 'cicada'), *[(s + .14, 'pop') for s in OP], (GO - .04, 'breeze')]
G0 = 12.; SKY_, HOT, GROUND = (.86, .475, .185), (1., .90, .66), (1., .80, .48); SUN = (549., 58., 32.5); LP = 37.5; g_ = 1.4
def M(H, **k): m = Man(H, gap=g_, thumb=1, **k); m.B = {**m.B, 'ha': 1.45}; return m
#      인형, 처음 x, 걸음의 때, 양산의 너비와 높이, 빛깔, 양산이 앞으로 기운 각
P_ = [(M(58, hair='bob', top='girl', arm='bare', leg='bare', skirt=(.86, .050)), 266, .27, 1.0, 1.0, 0., 2), (M(63, hair='short', top='shirt', arm='tee', leg='pants'), 345, .83, 1.0, 1.0, 0., 2), (M(62, hair='cap', top='shirt', arm='tee', leg='pants'), 424, .28, 1.24, 1.0, 0., 8),
      (M(57, hair='perm', top='shirt', arm='tee', leg='wide'), 604, .71, 1.0, 1.0, 0., 2), (M(43, hair='twin', kid=True, top='kid', arm='kid', leg='kid'), 674, .99, .74, .84, 0., 2), (M(64, hair='short', top='jacket', arm='jacket', leg='pants'), 721, .82, 1.0, .99, RED, 2)]
# 늘어진 자세(저마다): 축 늘어짐, 무릎 짚기, 하늘만 보기, 쪼그려 앉기, 축 늘어진 아이, 이마 훔치기
D_ = [dict(pel=10, lean=16, hunch=32, head=50, na=(8, 4), fa=(20, 6), nl=(16, 30, 0), fl=(0, 24, 0)), dict(pel=34, lean=60, hunch=18, head=52, nl=(30, 44, 0), fl=(18, 40, 0)), dict(pel=0, lean=-10, hunch=-13, head=-50, na=(-14, 8), fa=(24, 10), nl=(12, 24, 0), fl=(-6, 18, 0)),
      dict(hipy=.165, pel=24, lean=44, hunch=30, head=44, nl=(112, 128, 0), fl=(100, 122, 0)), dict(pel=20, lean=44, hunch=36, head=66, na=(4, 2), fa=(14, 2), nl=(22, 36, 0), fl=(6, 26, 0)), dict(pel=-2, lean=-7, hunch=2, head=-10, fa=(-20, 10), nl=(12, 22, 0), fl=(-6, 18, 0))]
def shine(S, c, r, tone, a, p=1.6):
    """둥글게 번지는 빛(밑의 색을 그 빛 쪽으로). 빛살은 없다"""
    (cx, cy), R = S.px([c])[0], r * S.k * S.z; x0, y0, x1, y1 = max(int(cx - R), 0), max(int(cy - R), 0), min(int(cx + R) + 1, S.w), min(int(cy + R) + 1, S.h)
    y, x = np.ogrid[y0:y1, x0:x1]; q = np.clip(1 - np.hypot(x - cx, y - cy) / R, 0, 1).astype(np.float32); q = (q ** p * a)[..., None]; w = S.pic[y0:y1, x0:x1]; w[:] = w * (1 - q) + np.asarray(tone, np.float32) * q
def sun(S, t):
    """희게 이글거리는 온전한 둥근 해: 가장자리만 일렁인다"""
    x, y, r = SUN; b = 1 + .010 * sin(2 * pi * 1.3 * t); shine(S, (x, y), 170, HOT, .95 * b, 2.2); th = np.linspace(0, 2 * pi, 200, endpoint=False); f = lambda k, u: r * k * (1 + .016 * np.sin(7 * th + 7.0 * t + u) + .012 * np.sin(11 * th - 9.5 * t + 2 * u) + .007 * np.sin(17 * th + 13 * t)); P = lambda q: np.stack([x + q * np.cos(th), y + q * np.sin(th)], 1)
    S.cut(P(f(1.20, 1.)), tone=(1., .97, .84), a=.55, soft=1.0); S.cut(P(f(1.09, 2.)), tone=(1., .985, .90), a=.75, soft=.5); S.cut(P(f(1., 0.)), tone=(1., 1., 1.))
def heat(S, t):
    """땅에서 오르는 아지랑이"""
    for i, x in enumerate((250, 306.5, 389, 505, 526, 594, 668.5, 716, 791)):
        u = np.linspace(0, 1, 14); k = (t * .55 + i * .37) % 1.; S.cut(ribbon(np.stack([x + (1.2 + 1.6 * u) * np.sin(2 * pi * (1.6 * u - 1.2 * t + i * .3)), G0 + 5 + 9 * k + 27 * u], 1), [.2, 1.7, 1.7, .2], 3), tone=(1., .90, .62), a=.80 * sin(pi * k) ** .6)
def parasol(S, h, a, o, ext, zw, zh, tone):
    """h 쥔 손, a 앞으로 기운 각, o 펴진 만큼, ext 대가 뻗은 만큼: 속이 꽉 찬 양산"""
    d = uw(a); h = np.asarray(h, float); H = (8 + (LP - 8) * ext) * zh; T = lambda q: put(q, h + d * H, rad(-a)); w, hh = (2.3 + (27.5 - 2.3) * o) * zw, (15 + (12.2 - 15) * o) * zh
    S.cut([T(q) for q in ribbon([(0, 1), (0, -H - 5.4)], 1.7, 1) + ribbon([(0, -H - 5.0), (.5, -H - 8.2), (3.0, -H - 9.0), (4.6, -H - 6.4)], 1.7, 6)], gap=.9); fm = rad(76); ph = np.linspace(0, fm, 16); r, y = np.sin(ph) / sin(fm), -hh * (1 - np.cos(ph)) / (1 - cos(fm)); U = np.array([-1, -.62, -.21, .21, .62, 1]); rib = lambda u: np.stack([u * w * r, y], 1)
    edge = lambda a_, b_: np.stack([np.linspace(a_, b_, 9) * w, -hh + 2.5 * zw * min(o, 1) * (1 - np.linspace(-1, 1, 9) ** 2)], 1); full = np.vstack([rib(-1), *[edge(a_, b_) for a_, b_ in zip(U, U[1:])], rib(1)[::-1]]); S.cut([T(full), T(A((-.9, -.6), (0, 3.4), (.9, -.6)))], tone=tone, gap=1.3)
def drops(S, m, i, t, k):
    """땀방울: 이마와 턱에서 뚝뚝"""
    if k < .05: return
    for j, (q0, vx, vy) in enumerate((((.62, .66), 8, 5), ((-.66, .72), -8, 5), ((.62, .02), 2.4, 0), ((-.18, 1.22), -5, 9))):
        p = (t * 1.25 + j * .27 + i * .19) % 1.; e = m.fx() if m.fx() else 1.; c = m.headpt(q0) + A(((2.4 if vx > 0 else -2.4) + vx * p) * e, vy * p - 21 * p * p); s = 2.0 * k * min(1, 5 * p) * (1 - ease(p, .82, 1.)); D = curve([(0, 1.65, 1), (.62, .45), (.80, -.35), (0, -1.0), (-.80, -.35), (-.62, .45)], 5)
        if s > .3 and c[1] > G0 + 1: a = rad(-18 * e * (1 if vx > 0 else -1) * (1 - p)); S.cut(put(D, c, a, s + .5)); S.cut(put(D, c, a, s), tone=(1., 1., .97))
# ---------------------------------------------------------------- 개: 앉아서 혀를 빼고 헐떡이다가, 일어나 그늘로 들어온다
DOGS = dict(hip=(0, 6.4), sh=(12, 17.), nk=(15.5, 24.), hd=(18.0, 27.), hr=(6.4, 6.4), t1=(-6, 4), t2=(-12, 3.2), t3=(-16, 5.0)); DOGW = dict(hip=(0, 17.), sh=(20, 18.), nk=(24.5, 24.5), hd=(27, 27.5), hr=(5.6, 5.6), t1=(-4.5, 20), t2=(-8.5, 27), t3=(-3.5, 29.5))
def dog(S, x, u, d, t, z=.87):
    """u: 0 앉아서 헐떡임 .. 1 서서 걷는다, d 걸어온 거리"""
    q = {k: A(*DOGS[k]) * (1 - u) + A(*DOGW[k]) * u for k in DOGS}; b = .7 * sin(2 * pi * 3.4 * t) * (1 - u); q['sh'] = q['sh'] + (0, b); q['nk'] = q['nk'] + (0, b * 1.2); q['hd'] = q['hd'] + (0, b * 1.4 + .6 * sin(d / 5) * u); T = lambda p: np.asarray(p, float) * z + (x, G0); sw = lambda f: 4.6 * sin(d / 4.6 + f) * u; L = []
    foot = lambda a, bx, lift: limb([a, (a + A(bx, 1.4)) / 2 + A(-1.0, 0), A(bx, 1.4 + lift)], [(0, 3.4), (1, 1.9), (2, 1.5)], .3) + [disc((bx + 1.0, 1.35 + lift), 2.0, ry=1.3)]; up_ = lambda f: max(0, 2.2 * cos(d / 4.6 + f)) * u
    for f in (pi, 0.): L.append(foot(q['sh'] + (0, -3), q['sh'][0] + 1.5 * (1 - u) + sw(f) + (1.5 if f else -.6) * (1 - u), up_(f)))
    hind = [limb([q['hip'], q['hip'] + A(6.5 * (1 - u) + 1.0 * u, .6 * (1 - u) - 7. * u), A(7.5 * (1 - u) + (sw(f + 1.6) - 2.0) * u, 1.4 + up_(f + 1.6))], [(0, 5.4), (1, 2.6), (2, 1.5)], .3) + [disc((8.6 * (1 - u) + (sw(f + 1.6) - 1.0) * u, 1.35 + up_(f + 1.6)), 2.3, ry=1.3)] for f in (0., pi)]
    wag = 2.4 * sin(2 * pi * 4 * t) * u; tl = ribbon([q['hip'] + (-2, 2), q['t1'], q['t2'] + (wag, 0), q['t3'] + (wag * 1.4, 0)], [3.2, 3.4, 3.0, 1.4], 6); trunk = limb([q['hip'], q['sh'], q['nk'], q['hd']], [(0, 6.4), (1, 6.6), (2, 4.0), (3, 3.6)], .3)
    pant = 1.1 * abs(sin(2 * pi * 3.4 * t)) * (1 - u); hd = [curve([(-3.4, 1.6), (-3.2, 4.6), (-2.6, 8.6, 1), (-.2, 5.6), (1.0, 4.7), (3.0, 3.4), (8.6, 1.9), (9.6, .7), (9.0, -.4), (4.4, -1.0, 1), (4.4, -1.4, 1), (7.4, -3.0 - pant * .5), (6.8, -4.2 - pant * .5), (3.0, -3.8), (-1.0, -4.0), (-3.6, -2.0)], 6), *ribbon([(5.0, -2.6), (7.8, -4.0 - pant), (8.2, -8.4 - pant * 1.4)], [1.6, 2.6 * (1 - .7 * u), 2.4 * (1 - .8 * u)], 5)]; hd = [put(p, q['hd'] + (.6, 1.0), rad(4 - 6 * u)) for p in hd]
    S.group([([T(p) for p in L[0] + hind[1]], {}), ([T(p) for p in tl + trunk], dict(fillet=1.2)), ([T(p) for p in hd], {}), ([T(p) for p in hind[0]], dict(gap=.8, join=[(*T([q['hip'] + (1, 3)])[0], 5.0)], fillet=.8)), ([T(p) for p in L[1]], dict(gap=0))]); return T([q['nk'] + (.5, -1.5)])[0]
# ----------------------------------------------------------------
def draw(S, t):
    S.pic[:] = SKY_; S.gap = 1.5; sun(S, t); heat(S, t); w = lin(t, GO, GO + .5); dist = 27 * (lambda v: v * v * (1.6 - .6 * v))(lin(t, GO, DUR)); K = []
    for i, (m, x0, ph0, zw, zh, tone, tilt) in enumerate(P_):
        q0, s, H, kid = D_[i], OP[i], m.H, m.kid; r = ease(t, s - .12, s + .14); ext = ease(t, s - .02, s + .10); o = float(np.clip(over(t, s + .08, .20, 1.7), 0, 1.10)); x = x0 + dist; br = sin(2 * pi * .9 * t + i); q = {**REST, **q0, 'x': x, 'y': G0, 'nh': 'open', 'fh': 'open'}; q['hunch'] += 2.2 * br * (1 - r); q['head'] += 2 * br * (1 - r)
        if q0.get('hipy') is None: m.solve(q); q['hipy'] = (m.J['hip'][1] - G0) / H
        stand = {**REST, 'x': x, 'y': G0, 'lean': 1, 'pel': 0, 'hunch': 0, 'head': -6, 'nl': (5, 5, 0), 'fl': (-6, 4, 0), 'fa': (-6, 12), 'nh': 'fist', 'fh': 'open', 'hipy': .4995 if not kid else .432}
        if w > 0: wk = walk(ph0 + dist / (.62 * H), .86, 1); m.solve({**wk, 'x': x, 'y': G0}); mx = lambda a_, b_: tuple(np.array(a_) * (1 - w) + np.array(b_) * w); stand.update(nl=mx(stand['nl'], wk['nl']), fl=mx(stand['fl'], wk['fl']), fa=mx(stand['fa'], wk['fa']), hipy=stand['hipy'] * (1 - w) + (m.J['hip'][1] - G0) / H * w)
        pose = mix(q, stand, r); pose['nh'] = 'fist' if r > .3 else 'open'; m.solve({**pose, 'hipy': None}); pose['hipy'] = max(pose['hipy'], (m.J['hip'][1] - G0) / H); pose['lift'] = 1.4 * sin(pi * lin(t, s + .10, s + .30)); m.solve(pose)
        rest = {5: m.headpt((.95, .50)) + A(1.3 * sin(2 * pi * 1.5 * t), .6 * sin(2 * pi * 1.5 * t)), 1: m.at('nleg', 1) + A(.2, 4.6), 3: m.at('nleg', 1) + A(7.0, 1.2)}.get(i, m.at('narm', 2)); rest = A(*rest); hold = A(x + (.215 if not kid else .24) * H, G0 + (.640 if not kid else .55) * H + .35 * sin(4 * pi * (dist / (.62 * H))) * w); pose['nt'] = tuple(rest * (1 - r) + hold * r); pose['ne'] = -1
        if i in (1, 3) and r < 1: fk = m.at('fleg', 1) + (A(.6, 4.6) if i == 1 else A(8.0, 1.0)); fr = A(*m.at('farm', 2)); pose['ft'] = tuple(fk * (1 - r) + fr * r); pose['fe'] = -1
        if i == 5: pose['nw'] = 62 * (1 - r)
        m.solve(pose)
        h = m.at('narm', 2) + A(cos(rad(m.J['nhand'])), sin(rad(m.J['nhand']))) * .040 * H; K.append((m, i, h, tilt + 2.2 * sin(2 * pi * .9 * t + i) * (t > s + .4) - 24 * (1 - r), o, ext, zw, zh, tone, x, r))
    S.cut(rect(-5, -5, 805, G0), tone=GROUND)
    for m, i, h, a, o, ext, zw, zh, tone, x, r in K:                                             # 그늘: 양산 아래로 내려온 옅은 그늘과 바닥의 둥근 그림자
        cx = h[0] + LP * zh * sin(rad(a)); u = min(max(o, 0), 1); e = lambda sg: h + uw(a) * LP * zh + rot([(sg * (2.3 + 25.2 * u) * zw * .97, -12. * zh)], rad(-a))[0]; pL, pR = e(-1), e(1)
        if o > .3: S.cut(np.array([pL, pR, (pR[0], G0), (pL[0], G0)]), tone=(.78, .64, .52), mul=True, a=.62 * min(1, (o - .3) * 1.6), soft=.4)
        S.cut(disc(((x + 2) * (1 - u) + cx * u, 6.4), 8 + (25.5 * zw - 8) * u, 48, ry=2.0 + 1.9 * u), tone=(.30, .160, .072))
    S.lit = S.pic.copy(); S.cut(rect(-5, G0 - .9, 805, G0 + .1))
    for m, i, h, a, o, ext, zw, zh, tone, x, r in K:
        if r > .12: parasol(S, h, a, o, ext, zw, zh, tone)
        if i == 2: u = ease(t, OP[2] + .10, OP[2] + .50); nk = dog(S, x + 46 - 23 * u, u, dist + 14 * u, t); fh = m.at('farm', 2); S.cut(ribbon([fh, (fh + nk) / 2 + (0, -4 + 1 * u), nk], .9, 8))
        S.group(m.parts()); drops(S, m, i, t, 1 - ease(t, OP[i] - .06, OP[i] + .16))
        if r > .7: d = uw(a); n = A(d[1], -d[0]); S.cut([q for v in (-1.45, 0., 1.45) for q in ribbon([h + d * v * zh + n * -.2, h + d * v * zh + n * 2.9 * zh], .46, 1)], tone=SKY_)                    # 손잡이를 감아쥔 손가락
if __name__ == '__main__': play('c09-sun', DUR, draw, 'band')
