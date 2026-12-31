"""12장(11월) 한국시리즈: 오래 기다린 포수. 쪼그려 앉아 마지막 공을 미트로 받고, 마스크를 머리 위로 밀어 올리며 무릎을 꿇고, 눈을 가린 채 어깨를 들썩인다.
동료 넷의 손이 아래에서 올라와 그를 하늘로 두 번 던진다. 빨강은 포수의 가슴 보호대 하나(던져져도 누구인지 안다). 빛나는 것은 공과 조명탑, 꽃종이.
창틀이 없다: 답안지 위에 팝업 카드처럼 선다. 바탕은 순백. 바닥 선은 늘 밑에서 6%(양 끝 6% 는 비운다), 그 아래는 비운다: 동료들도 조명탑도 그 선에서 솟는다. 관중은 양 끝으로 낮아지는 옅은 종이."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
DUR = 3.5; CATCH, RISE, KNEEL, SOB, LIFT, T1, T2, TOP_ = .18, .34, .74, .86, 1.52, 2.02, 2.46, 2.94
CUES = [(CATCH, 'smack'), (KNEEL, 'knees'), (SOB + .04, 'sob'), (LIFT, 'pile'), (T1, 'heave'), (T2, 'heave'), (T2 + .12, 'cheer')]
SKY, CX, FAN, X0, X1, FL = (1., 1., 1.), 75., (.74, .715, .68), 9., 141., 6.                       # 바탕, 가운데, 관중의 종이, 바닥 선의 두 끝과 높이(창의 자)
C = Man(60, hair='back', top='shirt', arm='tee', leg='pants', flip=True, shoe='shoe', thumb=1)
Z0, LAY = 1.52, 32.                                                                             # 처음에 당겨 본 크기, 손들 위에 누운 높이
# ---------------------------------------------------------------- 포수의 장비
MF = curve([(.26, 1.06), (.62, 1.00), (.84, .76), (.90, .42), (.80, .06), (.56, -.20), (.28, -.22), (.24, .42)], 6)
def cage(P, up): c = A(-.04, .52); return put(np.asarray(P, float) - c, c + A(.02, .10) * up, rad(80 * up))
def mask(up):
    """앞이 트인 쇠창살 마스크(머리의 자). up: 0 얼굴 앞 .. 1 머리 위"""
    P = ribbon([(.26, 1.06), (.62, 1.00), (.84, .76), (.90, .42), (.80, .06), (.56, -.20), (.28, -.22)], .10, 6) + ribbon([(.20, .76), (.86, .74)], .07, 1) + ribbon([(.20, .43), (.90, .42)], .07, 1) + ribbon([(.20, .11), (.82, .10)], .07, 1) + ribbon([(.60, 1.0), (.68, .42), (.56, -.18)], .06, 5) + ribbon([(.24, 1.04), (.30, .42), (.26, -.20)], .13, 5)
    c = A(-.04, .52); return [put(q - c, c + A(.02, .10) * up, rad(80 * up)) for q in P]
def mitt(S, m, k='n', ball=True, open_=0.):
    """크고 둥근 포수 미트: 엄지 쪽이 갈라지고 그물이 있다. 안에 흰 공"""
    J, H = m.J, m.H; w = J[k + 'arm'][2]; a = rad(J[k + 'hand']); T = lambda q: m.W(put(np.asarray(q, float), w, a, H)); c = A(.082, -.012)
    big = [curve([(-.020, -.030), (-.004, -.074), (.050, -.104), (.112, -.106), (.166, -.070), (.184, -.010), (.166, .044), (.132, .062), (.112, .030), (.090, .040), (.082, .078), (.050, .098), (.014, .078), (-.006, .034)], 6)]; web = ribbon([(.066, .088), (.106, .096), (.146, .062)], .020, 5)
    S.cut([T(q) for q in big + web], gap=S.gap, fillet=.3); ring = [c + A(cos(b), sin(b)) * (.064, .062) for b in np.linspace(rad(-205), rad(35), 26)]; S.cut([T(q) for q in ribbon(ring, .0085, 1)], tone=(1., .74, .40))
    if ball: p = T([c + A(.004, .002)])[0]; r = .040 * H; S.cut(disc(p, r, 40), tone=(1., .97, .88)); [S.cut(ribbon([p + A(cos(b), sin(b)) * r * .92 for b in (0,)] and [p + A(s * r * (.92 - .50 * (1 - (v / .9) ** 2)), v * r * .82) for v in np.linspace(-.9, .9, 7)], .16 * r, 2), tone=(.50, .16, .07)) for s in (-1, 1)]
def armor(m, k):
    """가슴 보호대: 등뼈를 따라 앞으로 두툼하게"""
    J, H = m.J, m.H; B = J['back']; q = [B[4] - (B[4] - B[3]) * .15, (B[4] + B[3]) / 2, B[3], (B[3] + B[2]) / 2, B[2], B[1] * .8 + B[2] * .2]; q = np.array(q); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; f = np.stack([-d[:, 1], d[:, 0]], 1); mid = q + f * H * np.array([.026, .050, .058, .056, .052, .046])[:, None]
    return [m.W(p) for p in ribbon(mid, [.066 * H, .096 * H, .102 * H, .098 * H, .090 * H, .060 * H], 5)], [m.W(p) for i in (1, 2, 3, 4) for p in ribbon([q[i] + f[i] * H * .010, q[i] + f[i] * H * .108], .55, 1)]
def shin(m, k):
    """정강이 보호대: 무릎 덮개와 두 마디"""
    J, H = m.J, m.H; h, kn, an = J[k + 'leg']; d = (an - kn) / np.hypot(*(an - kn)); f = A(-d[1], d[0]); f = f if np.dot(f, kn - h) > 0 or True else -f; P = lambda u, v: kn + d * u * H + f * v * H
    return [m.W(p) for p in ribbon([P(-.030, .012), P(.015, .034), P(.075, .030), P(.150, .026), P(.196, .018)], [.080 * H, .092 * H, .074 * H, .070 * H, .056 * H], 5)], [m.W(p) for u in (.050, .115) for p in ribbon([P(u, -.022), P(u, .070)], .50, 1)]
# ---------------------------------------------------------------- 자세
def ground(m, q):
    """발이나 무릎이 바닥(y=0)에 닿게 엉덩이의 높이를 맞춘다"""
    m.solve({**q, 'hipy': None, 'y': 0, 'lift': 0}); low = min(m.J['nleg'][1][1], m.J['fleg'][1][1]) - .060 * m.H; q = {**q, 'hipy': (m.J['hip'][1] + max(-low, 0)) / m.H, 'y': 0}; m.solve(q); return q
SQ = dict(x=80, y=0, hipy=.215, pel=22, lean=30, hunch=12, head=2, nl=(104, 122, -16), fl=(92, 112, -18), na=(76, 14), fa=(-22, 54), nh='none', fh='fist')
KN = dict(x=78, y=0, hipy=.262, pel=12, lean=34, hunch=28, head=42, nl=(36, 123, -170), fl=(36, 123, -170), na=(18, 42), fa=(64, 118), nh='none', fh='fist')
UPK = dict(x=78, y=0, hipy=.330, pel=12, lean=20, hunch=8, head=8, nl=(12, 92, -120), fl=(6, 88, -120), na=(14, 34), fa=(120, 60), nh='none', fh='open')
LIE = dict(x=74, y=0, pel=-86, lean=-84, hunch=10, head=-66, nl=(100, 26, -76), fl=(84, 16, -84), na=(142, 24), fa=(112, 30), nh='none', fh='open')
SPREAD = dict(x=74, y=0, pel=-80, lean=-74, hunch=4, head=-78, nl=(140, 16, -36), fl=(66, 18, -90), na=(200, 4), fa=(150, 8), nh='none', fh='spread')
def high(t):
    """누운 허리의 높이(바닥 선에서): 들려 올라가고, 낮게 한 번, 높게 한 번(꼭대기에서 머문다)"""
    if t < T1: return float(keys(t, (LIFT + .06, .262 * 60), (T1 - .06, LAY), (T1, LAY - 2.)))
    if t < T2: u = (t - T1) / (T2 - T1); return LAY - 2 + 15 * 4 * u * (1 - u)
    return LAY - 2 + 25 * (1 - (1 - lin(t, T2, TOP_)) ** 2.2) + 1.0 * sin(3 * (t - TOP_)) * (t > TOP_)
MATE = [Man(60, hair='cap', top='shirt', arm='tee', leg='pants'), Man(58, hair='back', top='shirt', arm='tee', leg='pants'), Man(61, hair='cap', top='shirt', arm='tee', leg='pants', flip=True), Man(57, hair='short', top='shirt', arm='tee', leg='pants', flip=True)]; MX = [40., 59., 110., 91.]
def stage(S, t):
    """창의 자로 짓는 무대: 꽃종이, 조명탑, 관중, 바닥 선. 모두 바닥 선에서 솟는다"""
    w = lambda P: np.asarray(P, float)[:, :2] / S.z + (S.ox, S.oy); z = S.z
    if t > T2 + .02:                                                                           # 꽃종이: 관중 뒤에서 터져 올라 천천히 내려온다
        for a, b, k, p, q in CONF:
            u = lin(t, T2 + .02 + .14 * k, T2 + .74 + .14 * k); e = 1 - (1 - u) ** 3; x0 = 24 if a < .5 else 126; x = x0 + (12 + 126 * a - x0) * e; y = 14 + (22 + 60 * b) * e - 7 * max(0, t - T2 - .5) * (.5 + p); f = abs(cos((5 * t + 1) * (.6 + k) + 6 * p))
            if u > 0: S.cut(w(put(rect(-1.7, -.95 * f - .2, 1.7, .95 * f + .2), (x, y), 6 * q + 2.4 * t)), tone=AMBER)
    for x, d in ((21, .02), (129, .12)):                                                       # 조명탑
        k = over(t, LIFT + d, .46, 1.1)
        if k > 0: y = FL - 14.5 + 68 * k; S.cut([w([(x - 1.6, 0), (x + 1.6, 0), (x + .9, y + 1), (x - .9, y + 1)]), w(rrect(x - 11, y, x + 11, y + 13, 1))], tone=haze(.34)); [S.cut(w(disc((x + (i - 1.5) * 5, y + 3.4 + 6.2 * j), 2.1, 26)), tone=(1., .97, .86)) for i in range(4) for j in range(2)]
    side = lambda x: ease(x, 9.6, 32) * ease(150 - x, 9.6, 32)                                  # 관중 두 줄(머리와 어깨): 양 끝으로 갈수록 낮아져 사라진다
    for j, (h0, dx, tn) in enumerate(((11.2, 0., (.87, .855, .83)), (6.2, 3.1, FAN))):
        q = [w([(9.6, FL - .6)] + [(x, FL + h0 * z * side(x)) for x in np.linspace(9.6, 140.4, 60)] + [(140.4, FL - .6)])]
        for i in range(-6, 30):
            x = (i * 6.2 + dx - S.ox) * z; h = side(x) if 9.6 < x < 140.4 else 0
            if h > .10: r = z * min(1, .4 + h); y = FL + (h0 + .3 + .8 * sin(i * 10.5 + 2 * j)) * z * h; q += [w(disc((x, y + 3.2 * r), 1.95 * r, 22)), w(disc((x, y), 2.9 * r, 22, 2.1 * r))]
        S.cut(q, tone=tn)
    S.lit = S.pic.copy(); S.cut(w(rect(X0, FL - 1.4, X1, FL)))
CONF = np.random.default_rng(12).uniform(0, 1, (40, 5))
def draw(S, t):
    c = ease(t, LIFT - .06, T1 - .10); S.z = Z0 + (1 - Z0) * c; S.ox = CX - 5.5 * (1 - c) - 75 / S.z; S.oy = -FL / S.z; S.pic[:] = SKY; S.lit = np.array(SKY, np.float32); stage(S, t)
    # 포수
    pulse = sum(math.exp(-((t - SOB - .10 - .215 * i) / .055) ** 2) for i in range(3)); up = ease(t, RISE + .04, RISE + .24); mt = max(0., 1 - abs(t - CATCH - .03) / .09)
    if t < LIFT + .04:
        q = seq(t, (RISE, SQ), (RISE + .20, {**UPK, 'fa': (130, 34)}), (KNEEL - .04, {**KN, 'hipy': .30}), (KNEEL + .04, {**KN, 'hipy': .246}), (KNEEL + .14, KN)); q['hunch'] += 7 * pulse; q['lift'] = 1.5 * pulse; q['head'] += -5 * pulse; q['x'] += 1.6 * mt; lf = q.pop('lift'); q = ground(C, q); q['lift'] = lf; C.solve(q)
        fr = A(*C.at('narm', 2)); u = ease(t, RISE - .04, RISE + .22); nt = (A(q['x'] - 21.5 + 2.2 * mt, 27.) * (1 - u) + fr * u); q = {**q, 'nt': tuple(nt), 'ne': 1} if t < RISE + .22 else q; C.solve(q)
        if RISE + .06 < t < RISE + .30: C.solve({**q, 'ft': tuple(C.headpt((.66 - .40 * up, .62 + .55 * up))), 'fe': -1})
        elif t > KNEEL - .12: u = ease(t, KNEEL - .12, KNEEL + .06); h = C.headpt((.22, .80)); C.solve({**q, 'ft': tuple(A(*C.at('farm', 2)) * (1 - u) + h * u), 'fe': -1, 'nt': tuple(A(*C.at('narm', 2)) * (1 - u) + A(q['x'] - 13.5, 14.5 + 1.2 * pulse) * u), 'ne': 1})
    else:
        hy = high(t); s1 = sin(pi * lin(t, T1 + .02, T2 - .02)); s2 = ease(t, T2, TOP_ - .12); k = max(.62 * s1 ** .8 if s1 > 0 else 0, s2); kick = 7 * sin(8 * t) * (s2 > .3) * (1 - ease(t, TOP_, DUR)); q = mix(seq(t, (LIFT + .04, {**KN, 'lean': 30}), (T1 - .12, LIE)), SPREAD, k); q.update(hipy=hy / 60, y=0, lift=0); q['nl'] = (q['nl'][0] + kick, *q['nl'][1:]); q['fl'] = (q['fl'][0] - kick, *q['fl'][1:]); C.solve(q); low = min(C.J[k_ + 'leg'][i][1] for k_ in 'nf' for i in (1, 2)) - .05 * C.H
        if low < 0: q['hipy'] = (hy - low) / 60; C.solve(q)
    red, quilt = armor(C, 0); sh1, sl1 = shin(C, 'n'); mk = C.on_head(mask(up)); g = GAP
    P = C.parts(back=[(shin(C, 'f')[0], {})], front=[(sh1, dict(gap=.6)), (red, dict(tone=RED))]); nk = C.W(C.J['back'][4])
    if KNEEL - .10 < t < LIFT + .20: P = P[1:-1] + [(P[0][0], dict(gap=.7, fillet=.6, join=[(*C.at('farm', 0), 4.2)]))] + P[-1:]                                                       # 눈을 가린 팔은 얼굴 앞으로
    body = lambda: (S.group([(mk, {})] if up < .5 else []) or S.group(P[:-1]), S.cut(quilt, tone=INK), S.cut(sl1, tone=tuple(np.array(SKY) * .9)), (S.cut(C.on_head(cage(MF, up)), tone=SKY), S.group([(mk, {})])) if up >= .5 else None, S.group(P[-1:]), mitt(S, C, 'n', t >= CATCH))
    # 동료 넷: 아래에서 올라와 두 손으로 받치고 던진다
    if t > LIFT - .10:
        r = ease(t, LIFT - .10, T1 - .16); hy = high(t); reach = lin(hy, LAY - 4, LAY + 5) if t > T1 - .1 else .3
        for i, m in enumerate(MATE):
            dip = 3.2 * max(0, 1 - abs(t - T1 + .02) / .12) + 3.2 * max(0, 1 - abs(t - T2 + .01) / .11); y = -40 - 46 * (1 - r) - dip; o = (0, 0, 180, 180)[i] * 0; inn = i % 2; f = -1 if m.flip else 1; w = 3 * sin(9 * t + i) * (t > T2 + .2)
            m.solve(dict(x=MX[i], y=y, lean=-6 + 3 * inn, head=-30 - 8 * inn, na=(142 + 22 * inn + 6 * reach + w, 20 - 14 * reach), fa=(158 + 18 * inn + 6 * reach - w, 16 - 12 * reach), nh='open', fh='open', reach=1.02 + .10 * reach))
        def mate(m): q = m.parts(); return q[:3] + q[4:] + [(q[3][0], dict(gap=.7, join=[(*m.W(m.J['back'][4]), 3.4)]))]                                                    # 머리는 팔보다 앞에: 옆얼굴과 챙이 읽히게
        for i in (1, 3): S.group(mate(MATE[i]))
        body()
        for i in (0, 2): S.group(mate(MATE[i]))
    else: body()
    S.cut(np.array([(-40, -60), (190, -60), (190, -1.4 / S.z), (-40, -1.4 / S.z)]), tone=SKY)              # 바닥 선 아래는 비운다
    if t < CATCH:                                                                              # 날아오는 공
        p = C.at('narm', 2) + A(-5, 0); q = p + A(-23 * (1 - t / CATCH), 3.4 * (1 - t / CATCH)); lx = S.ox + 5 / S.z; S.cut(disc(q, 3.0, 36), tone=INK); S.cut(disc(q, 2.5, 36), tone=(1., .97, .88)); [S.cut(ribbon([q + (-5 - 3 * abs(j), 1.8 * j), (max(q[0] - 15 + 3 * abs(j), lx), q[1] + 1.8 * j + .13 * min(10 - 6 * abs(j), q[0] - 5 - 3 * abs(j) - lx))], .55, 1), tone=INK) for j in (-1, 0, 1) if q[0] - 8 - 3 * abs(j) > lx]
    elif t < CATCH + .16: p = C.at('narm', 2) + A(-6, 1); u = (t - CATCH) / .16; [S.cut(ribbon([p + A(cos(b), sin(b)) * (11 + 4 * u), p + A(cos(b), sin(b)) * (14.5 + 5 * u)], [1.0 * (1 - u) + .2, .2], 1)) for b in np.arange(8) * pi / 4 + .3]
if __name__ == '__main__': play('c12-catch', DUR, draw)
