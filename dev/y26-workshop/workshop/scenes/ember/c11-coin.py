"""11장(10월) 언덕 위 동네의 피자 배달: 헬멧 쓴 기사가 피자 상자를 들고 문 앞에 온다. 문고리에 투명 지퍼백이 걸려 있다. 100원 동전과 접힌 천 원짜리가 가득하고, 쪽지가 붙어 있다.
-> 쪽지가 창 가득 커진다: "3만원 맞아요. / 열 번 넘게 셌어요" -> 기사는 상자를 문 앞에 내려놓고, 지퍼백을 그 위에 도로 얹고, 돌아서서 손을 흔들며 언덕을 내려간다. 문틈으로 따뜻한 빛이 새어 나온다.
빨강 = 피자 상자의 끈 하나. 빛나는 것 = 동네의 창, 지퍼백, 문틈."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
import ink as _ink
DUR = 5.6; ARR, NOTE, BACK, DOWN, LAY, RISE, AWAY, AJAR = .60, .98, 2.98, 3.12, 3.56, 3.96, 4.10, 4.46
CUES = [(.04, 'step'), (.30, 'step'), (.56, 'step'), (.80, 'coins'), (NOTE, 'paper'), (BACK, 'paper'), (LAY - .03, 'thud'), (LAY + .28, 'coins'), (AWAY + .14, 'step'), (AWAY + .36, 'step'), (AJAR + .02, 'creak'), (4.70, 'wave'), (4.90, 'step')]
SKY_, HOUSE, ROOM, FAR = (.76, .49, .22), (.90, .64, .34), (1., .955, .84), haze(.26); D0, D1, DT, DG = 102., 139., 82., 10.                         # 저녁 하늘, 집의 벽, 방의 빛, 먼 종이, 문 자리와 문턱의 높이
GY = lambda x: 3.4 + 6.6 * ease(x, 6., 78.)
KNOB = (105.6, 45.); BOXX = 87.5; LV = [1.]; dk = lambda c: tuple(np.asarray(c, float) * LV[0])                                     # LV: 저물어 가는 만큼(문틈의 빛이 도드라지게)
# ---------------------------------------------------------------- 글씨
PEN = '/tmp/claude-0/s/062179889096/scratchpad/y26/tools/cache/npm_pen/package/400Regular/NanumPenScript_400Regular.ttf'
def words(s, font=PEN):
    """글자 -> (바깥선들, 구멍들), 낱자 크기 1, 왼쪽 끝 0, 줄 자리(baseline) 0"""
    if s not in words.C:
        from PIL import Image, ImageDraw, ImageFont; f = ImageFont.truetype(font, 400); w = int(f.getlength(s)) + 80; im = Image.new('L', (w, 640), 0); ImageDraw.Draw(im).text((40, 480), s, 255, font=f, anchor='ls'); m = (np.array(im) > 127).astype(np.uint8); C, H = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); g = lambda q: (cv2.approxPolyDP(q, .5, True)[:, 0] - (40, 480)) * (1, -1) / 400.
        words.C[s] = [g(q) for q, h in zip(C, H[0]) if h[3] < 0 and len(q) > 8], [g(q) for q, h in zip(C, H[0]) if h[3] >= 0 and len(q) > 8]
    return words.C[s]
words.C = {}; L1, L2 = '3만원 맞아요.', '열 번 넘게 셌어요'
_x = lambda s: max(q[:, 0].max() for q in words(s)[0]); FS = 119. / _x(L2)                                                                   # 둘째 줄이 창 너비의 80 %
def page(S, c, s, a, ink_=.6):
    """쪽지: 줄 친 공책 한 장(s = 1 이면 창 가득 140 x 92), 위쪽은 스프링에서 뜯은 구멍"""
    T = lambda q: put(q, c, rad(a), s); P = rect(-70, -46, 70, 46); S.cut(T(P * (1 + .9 / 140, 1 + .9 / 92)) if s > .3 else T(P * 1.07), tone=(.30, .17, .08) if s > .3 else INK); S.cut(T(P), tone=(1., .985, .93), holes=[])
    for i in range(12): S.cut(T(rrect(-66.2 + 12. * i, 38.4, -61.8 + 12. * i, 42.8, 1.2, 4)), tone=(.42, .25, .11))
    for y in (29, 16, 3, -10, -23, -36): S.cut(T(rect(-70, y - ink_ / 2, 70, y + ink_ / 2)), tone=(.98, .78, .48))
    for w, x, y in ((L1, -59.5, 6.2), (L2, -59.5, -19.8)): o, h = words(w); S.cut([T(q * FS + (x, y)) for q in o], holes=[T(q * FS + (x, y)) for q in h])
def big_note(S, t):
    """기사의 눈으로 본 쪽지: 가까이 가져와 1.8초 읽는다"""
    u = over(t, NOTE, .20, .9); v = ease(t, BACK, BACK + .16); k = u * (1 - v)
    if k <= .02: return
    p0 = A(*KNOB) + (0, -2.6) + NP if t < 2 else bagpos(t)[0] + NP; q = min(k, 1.); s = math.exp(math.log(NW / 140) * (1 - q)) * (1 + .03 * lin(t, NOTE, BACK) + max(k - 1, 0) * .6); c = p0 * (1 - q) + A(75, 50.5) * q; a = -5 * (1 - q) - 1.2 * q + .5 * sin(1.7 * t) * q
    S.cut(rect(-20, -20, 180, 120), tone=(.10, .055, .025), a=.66 * q); page(S, c, s, a)
    for sg in (-1, 1):                                                                         # 쪽지를 쥔 두 엄지
        J = [A(75 + sg * 86, -14 - 40 * (1 - q)), A(75 + sg * 74, 10 - 40 * (1 - q)), A(75 + sg * 64.5, 25 - 40 * (1 - q))]; S.cut(limb(J, [(0, 9.5), (1, 7.6), (1.6, 7.0), (2, 5.2)], .3), gap=.9)
# ---------------------------------------------------------------- 지퍼백: 동전, 접힌 천 원짜리, 쪽지
RN = np.random.default_rng(11); COINS = [(x + RN.uniform(-.35, .35), y + RN.uniform(-.4, .4), RN.uniform(-60, 60)) for y, xs in ((-10.6, (-6.6, -2.4, 2.0, 6.4)), (-13.2, (-7.4, -3.6, .6, 4.6, 7.6)), (-16.2, (-6.6, -2.2, 2.4, 6.8)), (-19.0, (-7.0, -3.0, .4, 4.2, 7.2))) for x in xs]
BAG = [(-9.2, 0, 1), (-9.6, -7), (-10.4, -14), (-9.2, -20.6), (-4.6, -22.0), (0, -22.2), (4.6, -22.0), (9.2, -20.6), (10.4, -14), (9.6, -7), (9.2, 0, 1)]; NP, NW = A(.6, -7.4), 13.4
def bag(S, top, sq=0., a=0., lit=0.):
    """top = 위 한가운데. sq: 0 매달림 .. 1 상자 위에 앉음. lit: 문틈의 빛을 받아 환해지는 만큼"""
    sx, sy = 1 + .14 * sq, 1 - .25 * sq; T = lambda q: put(np.asarray(q, float)[..., :2] * (sx, sy), top, rad(a)); o = curve(BAG, 6); m = A(0, -11); S.cut(T(o), gap=S.gap); S.cut(T(m + (o - m) * (1 - .62 / 10)), tone=tuple(A(1., .90, .66) * (1 - lit) + A(1., .96, .82) * lit)); d = lambda q: A(*T(A(q))[0])
    for x, y, r, w in ((-4.6, -5.6, 15, 0), (5.0, -5.2, -13, 0), (.2, -3.6, 3, 0)):                                                       # 접힌 천 원짜리
        B = lambda q: T(put(q, (x, y), rad(r))); S.cut(B(rect(-5.9, -2.9, 5.9, 2.9))); S.cut(B(rect(-5.55, -2.55, 5.55, 2.55)), tone=(1., .88, .60)); S.cut(B(rect(-4.7, -1.8, 4.7, 1.8)), tone=(.62, .36, .14), holes=[B(rect(-4.4, -1.5, 4.4, 1.5))]); S.cut(B(disc((2.4, 0), 1.25, 16)), tone=(.62, .36, .14)); o_, h_ = _ink.text('1000', 1.7); S.cut([B(q + (-1.6, 0)) for q in o_], tone=(.45, .25, .09), holes=[B(q + (-1.6, 0)) for q in h_])
    o_, h_ = _ink.text('100', 1.75)
    for i, (x, y, r) in enumerate(COINS):                                                                                                    # 100원 동전
        c = d((x, y)); k = i % 3 > 0; S.cut(disc(c, 2.72, 26)); S.cut(disc(c, 2.34, 26), tone=(1., .93, .74) if k else (1., .78, .38)); S.cut(disc(c, 2.02, 24), tone=(.70, .42, .16)); S.cut(disc(c, 1.84, 24), tone=(1., .95, .80) if k else (1., .83, .48)); S.cut([put(q, c, rad(r + a)) for q in o_], tone=(.30, .16, .06), holes=[put(q, c, rad(r + a)) for q in h_])
    for q in (ribbon([(-8.2, -4.4), (-8.9, -10), (-9.0, -14.6)], [.15, .75, .15], 5), ribbon([(8.5, -12), (8.9, -15.4), (8.4, -18.4)], [.1, .5, .1], 5)): S.cut([T(p) for p in q], tone=(1., 1., .97))       # 비닐의 윤
    S.cut(T(rect(-8.75, -2.7, 8.75, -1.0)), tone=(1., .70, .30)); S.cut([T(rect(-9.1, -2.95, 9.1, -2.55)), T(rect(-9.1, -1.2, 9.1, -.8)), T(rrect(4.6, -3.3, 7.4, -.4, .4))])        # 지퍼 줄과 손잡이
    P = lambda q: T(put(q, NP, rad(-5))); w = NW / 2; page(S, T(A(NP))[0] if np.ndim(T(A(NP))) > 1 else T(NP), NW / 140, -5 + a, 1.6); S.cut(P(rect(-2.2, 2.9, 2.2, 5.3)), tone=(1., .80, .42))
# ---------------------------------------------------------------- 피자 상자(빨간 끈)
BW, BH = 13., 5.6
def pizza(S, c, a=0.):
    """c = 밑면 한가운데"""
    T = lambda q: put(q, c, rad(a)); S.cut([T(A((-BW + .5, 0), (BW - .5, 0), (BW, BH), (-BW, BH))), T(rect(-BW - .7, BH - 1.7, BW + .7, BH + .2))], gap=S.gap); S.cut([T(rect(-1.2, 0, 1.2, BH + .25))] + [T(q) for sg in (-1, 1) for q in ribbon([(0, 2.9), (sg * 2.7, 4.6), (sg * 4.4, 3.0), (sg * 2.6, 1.7), (0, 2.9)], 1.0, 6) + ribbon([(0, 2.8), (sg * 1.9, 1.2), (sg * 2.9, .3)], [1.0, .8], 5)], tone=RED)
    q = A((-9.9, 4.0), (-6.1, 4.0), (-8.0, .7)); S.cut(T(q), tone=(1., .84, .50)); S.cut([T(disc(p, .42, 12)) for p in ((-8.8, 3.3), (-7.3, 3.2), (-8.0, 2.1))])                                             # 상자 옆의 피자 조각 그림
def steam(S, x, y, t, k=1.):
    if k > .02: [S.cut(ribbon(np.stack([x + dx + 1.4 * np.sin(2 * pi * (u * 1.15 - t * .9 + i * .4)) * (.4 + u), y + u * 11], 1), [.4, 1.5, 1.3, .3], 4), tone=(1., .80, .50), a=.8 * k) for i, dx in enumerate((-7, 7)) for u in (np.linspace(0, 1, 9),)]
# ---------------------------------------------------------------- 동네, 집, 문
def shine(S, c, r, tone, a, p=1.6):
    """둥글게 번지는 빛(밑의 색을 그 빛 쪽으로)"""
    (cx, cy), R = S.px([c])[0], r * S.k * S.z; x0, y0, x1, y1 = max(int(cx - R), 0), max(int(cy - R), 0), min(int(cx + R) + 1, S.w), min(int(cy + R) + 1, S.h)
    if x1 - x0 > 2 and y1 - y0 > 2 and a > .01: y, x = np.ogrid[y0:y1, x0:x1]; q = np.clip(1 - np.hypot(x - cx, y - cy) / R, 0, 1).astype(np.float32); q = (q ** p * a)[..., None]; w = S.pic[y0:y1, x0:x1]; w[:] = w * (1 - q) + np.asarray(tone, np.float32) * q
def town(S):
    """언덕 아래로 이어지는 동네: 옅은 지붕들과 따뜻하게 불 켜진 창들"""
    c = dk(np.array(SKY_) * .80); S.cut([curve([(-6, -4), (-6, 34), (12, 38), (30, 46), (52, 51), (74, 58), (100, 62), (100, -4)], 8)], tone=c); H = [(3, 34, 11, 8), (17, 38, 12, 9), (31, 45, 10, 8), (43, 48, 12, 9), (58, 53, 11, 9), (72, 57, 12, 8), (10, 45, 10, 7), (50, 58, 10, 7), (64, 64, 11, 7), (26, 53, 9, 7)]
    for x, y, w, h in H: S.cut([rect(x, y - 6, x + w, y + h), A((x - 1.2, y + h - .2), (x + w * .5, y + h + 4.4), (x + w + 1.2, y + h - .2))], tone=c)
    W = ((6, 37), (10, 27), (21, 42), (20, 31), (35, 49), (32, 38), (47, 52), (46, 41), (62, 57), (60, 46), (53, 61), (76, 60), (74, 49), (67, 67), (13, 48), (29, 56))
    for x, y in W: shine(S, (x + 1.3, y + 1.6), 6.5, (1., .80, .44), .55)
    for x, y in W: S.cut(rect(x, y, x + 2.6, y + 3.2), tone=(1., .90, .60))
def door(S, k):
    """k: 0 닫힘 .. 1 활짝. 경첩은 오른쪽, 안으로 열린다"""
    e = D1 - (D1 - D0) * (1 - .86 * k); y0, y1 = DG + 3.4 * k, DT - 4.0 * k; f = lambda u, v: A(D1 + (e - D1) * u, (DG + (DT - DG) * v) * (1 - u) + (y0 + (y1 - y0) * v) * u); P = lambda u0, v0, u1, v1: np.array([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])
    S.cut(P(0, 0, 1, 1), tone=dk(FAR)); c = dk(haze(.46))
    for v0, v1 in ((.07, .40), (.56, .93)):
        for q in (P(.16, v0, .84, v0 + .012), P(.16, v1 - .012, .84, v1), P(.16, v0, .185, v1), P(.815, v0, .84, v1)): S.cut(q, tone=c)
    S.cut(disc(f(1 - (KNOB[0] - D0) / (D1 - D0), (KNOB[1] - DG) / (DT - DG)), 1.7), tone=(1., .84, .50))
def house(S, k):
    S.cut(rect(86, 0, 160, 104), tone=dk(HOUSE)); shine(S, (D0 + 3, 30), 76, (1., .78, .38), .93 * min(k / AJ, 1), 1.45); S.cut(rect(D0, DG, D1, DT), tone=ROOM); door(S, k); S.cut([rect(D0 - 2.8, DG - 1, D0, DT), rect(D1, DG - 1, D1 + 2.8, DT), rect(D0 - 4.8, DT, D1 + 4.8, DT + 3.2)])
def ground(S, k):
    x = np.linspace(-8, 158, 60); S.cut(np.vstack([np.stack([x, [GY(v) for v in x]], 1), [(158, -20), (-8, -20)]]))
    if k > .01: S.cut(A((D0, DG - .1), (D0 + 9.5 * k / AJ, DG - .1), (D0 - 6, DG - 7.5), (D0 - 40, DG - 7.5)), tone=(1., .74, .36), a=.85 * min(k / AJ, 1), soft=.35)                               # 문틈에서 바닥으로 떨어진 빛
AJ = .30
# ---------------------------------------------------------------- 기사
HM = 74.; MAN = Man(HM, hair='bald', top='jacket', leg='pants', shoe='boot', thumb=1)
SHELL = curve([(.52, .68, 1), (.57, .86), (.45, 1.07), (.20, 1.22), (-.12, 1.26), (-.44, 1.16), (-.66, .94), (-.74, .64), (-.70, .34), (-.58, .10), (-.38, -.03), (-.12, -.03), (.07, .07), (.16, .26), (.20, .46), (.30, .64)], 7); RIM = ribbon([(.53, .70), (.31, .64), (.205, .46), (.165, .26), (.07, .07), (-.12, -.03), (-.36, -.035)], [.055, .06, .06, .06, .06, .05, .03], 5); BAND = ribbon([(.50, .93), (.24, 1.06), (-.12, 1.10), (-.42, 1.00), (-.60, .78)], [.03, .07, .08, .07, .03], 6); GLASS = put([(.50, .88), (.66, .80), (.745, .62), (.76, .40), (.72, .18), (.62, .06)], (.16, .66), rad(74)) - put([(.16, .66)], (0, 0), rad(74))[0]
def helm(S):
    """헬멧의 밝은 테두리와 줄무늬"""
    S.cut(MAN.on_head([*RIM, *BAND]), tone=(1., .80, .46))
def glass(S):
    """이마 위로 젖혀 올린 투명한 바람막이(헬멧 뒤에 깔린다)"""
    q = curve([(*GLASS[0], 1), *GLASS[1:-1], (*GLASS[-1], 1)], 7, False); S.cut(MAN.on_head(np.vstack([q, A((.50, .74), (.10, .90))])), tone=(1., .95, .80), a=.70); S.cut(MAN.on_head(ribbon(GLASS, .075, 7)))
def grip(S):
    """지퍼백 위를 쥔 주먹: 도톰한 네 마디와 그 사이의 금"""
    S.cut(MAN.on_hand('n', [disc((.060, y), .0115, 12) for y in (-.024, -.008, .008, .023)])); S.cut(MAN.on_hand('n', [q for y in (-.016, .0, .0155) for q in ribbon([(.076, y * 1.04), (.056, y), (.034, y * .9)], [.0062, .0050, .0028], 3)]), tone=dk(SKY_))
MAN.headq = lambda: MAN.on_head([curve(FACE, 6), SHELL])
def bagpos(t):
    """손에 든(또는 걸린) 지퍼백의 위 한가운데, 앉은 만큼, 흔들림"""
    if t < 2: return A(*KNOB) + (0, -2.6), 0., 2.2 * sin(2 * pi * 1.5 * (t - .78)) * math.exp(-max(t - .78, 0) / .3) * (t > .78)
    g = flow(t, (BACK, (91, 66.)), (DOWN, (91, 65.)), (LAY - .06, (91.2, 42.)), (LAY + .10, (90.6, 40.5)), (LAY + .30, (BOXX, DG + BH + 22.2 * .75))); return g, ease(t, LAY + .22, LAY + .34), 4 * sin(2 * pi * 1.6 * (t - BACK)) * math.exp(-max(t - BACK, 0) / .5)
def draw(S, t):
    late = ease(t, AWAY, AJAR + .5); z = 1 + .48 * ease(t, AWAY - .05, 5.05); u = (z - 1) / .48; S.z, S.ox, S.oy = z, 26.5 * u, 2.8 * u; LV[0] = 1 - .36 * late; k = AJ * over(t, AJAR, .42, 1.2)
    S.pic[:] = dk(SKY_); town(S); house(S, k); S.lit = S.pic.copy(); ground(S, k); g, sq, sw = bagpos(t); on = t >= LAY + .36; lit = ease(t, AJAR, AJAR + .4)
    if t < 2:                                                                                  # 걸어와서, 문고리의 지퍼백을 본다
        x = float(flow(t, (0, 37.), (.30, 53.5), (ARR, 69.6), (NOTE, 70.6))); am = 1 - ease(t, ARR - .24, ARR + .06); q = walk(.16 + (x - 37) / 56, max(am, .12), 3); u = ease(t, ARR - .06, NOTE - .08); b = A(x + 17.5 - 3.5 * u, GY(x) + 40.5 + .5 * u + .8 * cos(4 * pi * (x / 56)) * am); q.update(x=x, y=GY(x), lean=3 + 11 * u, pel=1 + 4 * u, hunch=2 + 8 * u, head=4 + 18 * u, nh='open', fh='open', nt=tuple(b + (-6.5, -.9)), ft=tuple((b + (4.0, -1.1)) * (1 - u) + A(96.2, 42.6) * u), ne=-1, fe=-1)
        S.cut(ribbon([A(*KNOB) + (0, .4), g + (-2.2, -.6), g + (2.2, -.6), A(*KNOB) + (0, .4)], .5, 4)); bag(S, g, 0., sw); MAN.H = HM; MAN.turn = 1.; MAN.solve(q); mp = MAN.parts(); glass(S); S.group(mp[:-1]); helm(S); pizza(S, b); steam(S, b[0] + 2, b[1] + BH + 1, t); S.group(mp[-1:])
    else:
        dn_ = ease(t, DOWN, LAY) * (1 - ease(t, RISE, AWAY + .10)); b = flow(t, (BACK, (83, 38.)), (DOWN, (83.6, 37.)), (LAY, (BOXX, DG))); tn = 1 - 2 * ease(t, AWAY - .06, AWAY + .16); w = lin(t, AWAY + .06, 5.24); w = w * (1.5 - .5 * w * w) if w < 1 else 1.; MAN.turn = tn; x = 64.; G = GY(x)
        if tn > 0:
            rel = ease(t, LAY, LAY + .16); r2 = ease(t, LAY + .36, LAY + .52); q = dict(x=x, y=G, hipy=.492 - .165 * dn_, lean=6 + 38 * dn_, pel=3 + 16 * dn_, hunch=5 + 10 * dn_, head=16 + 18 * dn_, np=(x + 5., GY(x + 5)), fp=(x - 5.5, GY(x - 5) + .4), nl=(0, 0, 0), fl=(0, 0, -20 * dn_), nh='fist' if not on else 'open', fh='open', nt=tuple((g + (-3.0, 4.3)) * (1 - r2) + A(x + 8, G + 28) * r2), ft=tuple((b + (1.5, -1.1)) * (1 - rel) + A(x + 11, G + 22) * rel), ne=-1, fe=-1)
        else:                                                                                  # 손을 흔들며 언덕 아래로 멀어진다
            MAN.H = HM * (1 - .44 * w); x = 64. - 20. * w; wv = sin(2 * pi * 2.0 * (t - 4.62)) * ease(t, 4.60, 4.74) * (1 - ease(t, 5.16, 5.34)); up = ease(t, AWAY + .10, AWAY + .42); q = {**walk(.12 + 1.42 * w, 1 - .30 * ease(t, 5.02, 5.28), 2), 'x': x, 'y': GY(x) - .9 * w, 'head': -2 + 2 * w, 'fa': (14 + 210 * up, 16 * (1 - up) + (-30 + 20 * wv + 15 * ease(t, 5.14, 5.36)) * up), 'fh': 'spread' if up > .5 else 'open', 'nh': 'open', 'fw': 10 * wv}
        if tn > 0: MAN.H = HM
        MAN.solve(q); hold = tn > 0 and t < LAY + .44
        if hold: q['nw'] = (-60 - (MAN.J['nhand'] + 180) % 360 + 180) * (1 - r2); MAN.solve(q)                                    # 손목을 꺾어 위에서 쥔다
        mp = MAN.parts(); glass(S)
        if tn <= 0: mp[3] = (mp[3][0], dict(tone=0., gap=.5, join=[(*MAN.at('back', 4), .040 * MAN.H)]))                            # 흔드는 팔과 헬멧 사이의 틈
        if tn > 0 and not on: S.group(mp[:-1]); helm(S); pizza(S, b); bag(S, g, sq, sw); S.group(mp[-1:]); grip(S)
        else:
            S.group(mp[:-1]); helm(S); S.group(mp[-1:])
            if tn <= 0: ground(S, k)
            pizza(S, b); bag(S, g, sq, 0., lit)
    big_note(S, t)
if __name__ == '__main__': play('c11-coin', DUR, draw)
