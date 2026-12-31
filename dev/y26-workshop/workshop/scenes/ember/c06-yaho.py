"""6장(5월) '거제 야호!': 갸루가 엉덩이와 손목을 까딱이며 춤추다가, 몸을 웅크려 숨을 들이켜고, 몸을 활처럼 젖히며 두 손을 입 옆에 나팔처럼 벌려 바다에 외친다. 굵은 소리의 호 셋이 창 오른쪽으로 커져 가며 먼 골리앗 크레인과 배를 덜컹 흔든다. 바탕은 끝까지 밝은 크림빛. 빨강 = 머리의 리본"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
import ink; from ink import *
DUR = 3.6; TB, TY = 1.22, 1.78; CUES = [(.06, 'beat'), (.46, 'beat'), (.86, 'beat'), (TB, 'breath'), (TY, 'yaho'), (2.22, 'creak'), (2.95, 'echo')]
H, X0, FL = 80., 43., 7.; LT = (1., .95, .82); WH = (1., 1., .97); ARC = (.27, .10, .026); B0 = (1., .88, .66)
# ---- 손: 손가락이 갈라져 보이는 나팔 손을 하나 더 만든다(이 장면에서만)
_hand = ink.hand
def hand_(kind='open', thumb=None):
    if kind != 'call': return _hand(kind, thumb)
    o = [P(curve([(-.04, .125), (.12, .18), (.34, .24), (.52, .22), (.56, 0), (.52, -.21), (.30, -.22), (.08, -.15), (-.04, -.115)]))]
    for i, (a, l) in enumerate(zip((17, 6, -5, -17), (.44, .50, .47, .38))):
        b = A_(.47, (.165, .058, -.052, -.155)[i]); L = [b]; g_ = a
        for k_ in (.44, .30, .26): L.append(L[-1] + rot((l * k_, 0), g_)); g_ += 9
        o.append(T(L, (.066, .063, .056, .046)))
    b = A_(.14, .13); th = 58 if thumb is None else thumb; c = b + rot((.24, 0), th); o.append(T([b, c, c + rot((.20, 0), th - 16)], (.085, .072, .052))); return o
ink.hand = hand_
# ---- 얼굴: 다문 입(0) .. 활짝 벌린 입(1). 아래턱이 턱관절을 돌아 내려간다
SHUT = [(-.10, .085), (.03, .028), (.17, .004), (.295, .022), (.336, .074), (.330, .124), (.314, .156), (.348, .190), (.352, .216), (.332, .234), (.320, .240), (.332, .246), (.364, .262), (.374, .294), (.350, .336, 1), (.452, .384), (.454, .420), (.392, .512), (.350, .596), (.378, .660), (.380, .780), (.305, .905), (.06, 1.), (-.22, .955), (-.405, .77), (-.435, .56), (-.36, .33), (-.24, .17)]
def visage(k):
    J = A_(-.08, .37); o = []
    for i, q in enumerate(SHUT):
        p = A_(*q[:2])
        if i < 10: p = rot(p, -27 * k * min(1, .25 + .35 * i), J)
        elif i == 10: p = lerp(p, (.105, .165), k)
        elif i == 11: p = lerp(p, (.292, .268), k)
        elif i < 14: p = p + A_(.004, .020) * k
        elif i == 27: p = p + A_(.0, -.02) * k
        o.append((*p, *q[2:]))
    return curve(o, 6) - PIV
LASH = [np.array(q) - PIV for q in ([(.352, .590), (.425, .598), (.478, .640)], [(.356, .575), (.430, .570), (.492, .594)])]
TOP = [(.050, -.045), (.062, .008), (.060, .060), (.057, .105), (.063, .155), (.081, .200), (.077, .240), (.044, .285), (.026, .330, 1), (-.026, .334, 1), (-.056, .292), (-.068, .235), (-.062, .160), (-.056, .110), (-.062, .060), (-.082, .010), (-.078, -.035), (-.050, -.070)]
g = Fig(H, 'f', shoe='', torso=TOP, head=1.24, hs=1.16, leg=(.050, .041, .029, .031, .021), ln=dict(ua=.156, fa=.140, nl=.052))
AK = 6.1                                                                                       # 발목의 높이(두툼한 밑창)
_M = {}
def body(t):
    if _M.get('t') != t: _body(t); _M['t'] = t
    return g
def _body(t):
    """춤 -> 웅크려 들숨 -> 활처럼 젖혀 외침"""
    b = 2 * math.pi * (t - .06) / .40; s, c_ = math.sin(b), math.cos(b); d = 1 - ease(t, 1.06, TB + .10); w = ease(t, TY - .22, TY + .02); y = back(t, TY - .20, TY + .18, 1.7) if t > TY - .20 else 0.
    pu = sum(ring_(t, k, 5.5, .15) for k in (TY + .04, 2.95)); br = ease(t, TB, TY - .24)
    # 춤: 박자마다 엉덩이가 톡, 한 손은 위로 한 손은 아래로 번갈아 뻗고 손목을 까딱
    p_ = (t - .06) / .40; n_ = math.floor(p_); sd = (-1) ** n_ * lerp(-1, 1, back(p_ - n_, 0, .5, 1.2)); hi = .5 + .5 * float(sd); fk = 30 * math.sin(4 * math.pi * p_); A2 = lambda a, b: tuple(lerp(b, a, hi))
    q = dict(hip=(-.036 - .036 * s, .492 + .010 * abs(c_)), lean=13 + 6 * s, bend=-17 - 8 * s, head=2 + 5 * c_, na=A2((30, 84, 84 + fk), (-66, 6, 6 - fk)), fa=A2((-52, 16, 10 - fk), (28, 82, 84 + fk)))
    a = dict(hip=(-.030, .478 - .006 * br), lean=20 + 3 * br, bend=20, head=20 + 3 * br, na=(-112, -58, -48), fa=(-100, -40, -30))                      # 들숨: 배를 접고 고개를 숙여 힘을 모은다
    z = dict(hip=(.052, .505 + .003 * pu), lean=-15 - 2 * pu, bend=-14 - 3 * pu, head=-19 - 3 * pu, na=(-52, 102, 60), fa=(-40, 84, 30))                 # 외침: 엉덩이를 내밀고 몸을 활처럼 뒤로
    m = {}
    for k in q: v = lerp(np.array(q[k]) * 1., a[k], 1 - d) if d < 1 else np.array(q[k]) * 1.; v = lerp(v, z[k], y); m[k] = float(v) if np.ndim(v) == 0 else tuple(v)
    lift = (.5 + .5 * s) * d; lo = (.5 - .5 * s) * d
    nf = lerp((X0 + 4.6, FL + AK + .5 * lift, -5 * lift), (X0 + 9.5, FL + AK, 0), w); ff = lerp((X0 - 4.6, FL + AK + .5 * lo, -5 * lo), (X0 - 9.5, FL + AK, 0), w); L0 = dict(g.L); g.L['nl'] = .052 + .030 * w; kw = dict(at=(X0, FL), nf=tuple(nf), ff=tuple(ff), neck=lerp((m['lean'] + m['bend']) * .55 + m['head'] * .30, 6., w), **m); g.pose(**kw); g.hu = H * g.L['head'] * g.hk
    if w > 0:                                                                                  # 두 손은 입 옆에: 가까운 손은 뺨을 따라 세우고, 먼 손은 턱 앞에서 나팔의 아래쪽을 이룬다. 입과 턱은 그 사이로 훤히 보인다. 팔꿈치는 앞쪽 아래로
        deg = lambda u, v: math.degrees(math.atan2(*(v - u)[::-1])); dr = lambda a_, l: A_(math.cos(rad(a_)), math.sin(rad(a_))) * l
        for k_, e, r, ha in (('n', (5.6, -8.4), (-.4, 1.6), 104 + 3 * pu), ('f', (7.8, -7.8), (10.9, 1.8), 55 + 3 * pu)):
            a_, e0, r0, h0 = getattr(g, k_ + 'arm'); e, r = a_ + A_(*e), a_ + A_(*r); l1, l2 = lerp(np.linalg.norm(e0 - a_), np.linalg.norm(e - a_), w), lerp(np.linalg.norm(r0 - e0), np.linalg.norm(r - e), w); mix = lambda u, v: u + ((v - u + 180) % 360 - 180) * w; e1 = a_ + dr(mix(deg(a_, e0), deg(a_, e)), l1); setattr(g, k_ + 'arm', (a_, e1, e1 + dr(mix(deg(e0, r0), deg(e, r)), l2), mix(h0, ha)))
    g.L.update(L0); g.y, g.w, g.pu = y, w, pu; g.hu = H * g.L['head'] * g.hk; g.mo = g.hd(A_(.34, .15) - PIV); return g
# ---- 긴 머리: 뒤통수에서 허리까지, 몸을 뒤따라 흔들린다
RT = [(-.20, .93), (-.32, .82), (-.38, .70), (-.40, .58), (-.36, .45), (-.30, .33), (-.24, .24)]; DR = [(-1., -.45), (-.9, -.65), (-.75, -.9), (-.6, -1), (-.45, -1), (-.3, -1), (-.15, -1)]; HL = np.array([.45, .44, .42, .40, .37, .33, .30]) * H
def fence(p):
    """머리카락은 등 뒤에 있다(배 앞으로 넘어오지 않는다)"""
    a, b = g.sh + (-.030 * H, 0), g.hip + (-.075 * H, 0); k = np.clip((a[1] - p[..., 1]) / max(a[1] - b[1], 1), 0, 1.6); lim = a[0] + (b[0] - a[0]) * k; low = np.clip((a[1] + .04 * H - p[..., 1]) / (.10 * H), 0, 1); p[..., 0] = p[..., 0] - np.maximum(p[..., 0] - lim, 0) * low
    for j in range(1, p.shape[1]): p[:, j, 1] = np.minimum(p[:, j, 1], p[:, j - 1, 1] + .10 * HL / (p.shape[1] - 1))                              # 머리끝이 위로 곤두서지 않는다
    return p
hair = Chain(lambda t: body(t).hd(np.array(RT) - PIV), lambda t: rot(DR, -.5 * body(t).head), HL, DUR, g=520., drag=8., stiff=.22, m=10, fence=lambda t, p: fence(p))
sway = Spring(lambda t: body(t).hip[0], DUR, 2.6, .22); CAP = [(.398, .660), (.448, .710), (.436, .820), (.360, .950), (.10, 1.075), (-.22, 1.045), (-.45, .86), (-.52, .60), (-.47, .36), (-.34, .18), (-.17, .20), (-.10, .40), (.03, .62), (.22, .72)]
def skirt(t):
    """짧은 주름치마: 단은 A 꼴로 퍼지고 춤을 뒤따라 흔들린다"""
    k = float(np.clip((sway(t) - g.hip[0]) / H, -.022, .022)); f = 1 + 2.2 * abs(k); n = 5; hem = []
    for i in range(n): u0, u1 = i / n, (i + 1) / n; x = lambda u: (-.142 + .278 * u) * f + k * 1.5; y = lambda u: -.090 - .014 * math.sin(math.pi * u) - .5 * k * (2 * u - 1); hem += [(x(u0) + .003, y(u0), 1), (x((u0 + u1) / 2), y((u0 + u1) / 2) - .010), (x(u1) - .003, y(u1), 1)]
    f0, u0 = g.frame(g.lean * .30); hang = lambda q: g.hip + H * (q[:, :1] * f0 + q[:, 1:] * u0); top = g.skin(np.array([(.058, .100), (-.056, .100)])); hm = hang(curve([(-.086, .030), *hem, (.074, .030)], 5, False)); return [P(np.concatenate([top[::-1][:1], hm, top[:1]]))]
# ---- 신발과 양말: 굽이 두툼한 운동화, 헐렁한 흰 루즈삭스
UP = [(-.30, -.23, 1), (-.335, -.06), (-.24, .12), (-.20, .30, 1), (.20, .30, 1), (.26, .13), (.46, .07), (.70, .00), (.845, -.11), (.86, -.23, 1)]; SO = [(-.36, -.25), (-.385, -.34), (-.37, -.47), (-.30, -.51), (.70, -.51), (.84, -.47), (.925, -.36), (.915, -.27), (.86, -.235), (-.30, -.235)]
def foot(c, w, gap=0., over=None):
    a, k, b, fo = getattr(g, w + 'leg'); u = g.L['foot'] * H * 1.04; f_ = lambda q: b + rot(np.asarray(q, float) * u, fo); c.put(g.legp(w), gap=gap, over=over, free=[(g.hip, .10 * H)] if gap else ())
    d = (b - k) / np.linalg.norm(b - k); m = A_(-d[1], d[0]); v = np.linspace(.40, .965, 40); r = np.interp(v, [.40, .44, .60, .80, .93, .965], [.036, .042, .049, .056, .054, .044]) * H * (1 + .035 * np.sin(v * 50)); c.put([T(k + (b - k) * v[:, None], r)], WH, rim=.42, paper=True)
    for v0, s_ in ((.55, 1), (.68, -1), (.80, 1), (.90, -1)): q = np.linspace(-.72, .72, 12); R = np.interp(v0, v, r); c.put([T(k + (b - k) * v0 + m * (q * R)[:, None] + d * (.9 * (1 - q * q) * 1.0 + s_ * .5 * q)[:, None], .16)], (.52, .34, .18), paper=False)
    c.put([P(f_(curve(UP, 5))), P(f_(curve(SO, 5)))]); c.put([T(f_([(-.34, -.245), (.885, -.245)]), .22)], LT, paper=False)
def bow(c, at, a, s, w=0.):
    """머리 리본"""
    L = curve([(.02, .10, 1), (.34, .50), (.86, .58), (.98, .12), (.88, -.30), (.36, -.24), (.02, -.10, 1)], 6); tl = lambda x0, x1, y: P([(x0 * .2, -.06), (x0 * .2 + .16, -.04), (x1 + .20, y + .06), (x1 + .06, y + .14), (x1 - .10, y - .04)]); c.put(place([tl(.3, .42 + w, -.92), tl(-.5, -.30 + w, -1.02)], at, a, s), RED, rim=.4); c.put(place([P(L), P(L * (-1, 1))], at, a, s), RED, rim=.45); c.put(place([O((0, 0), .19)], at, a, s), RED, rim=.4)
# ---- 소리의 호 셋: 입에서 뻗어 나가 제자리에서 떨린다
RG = ((TY + .02, 19., 1.5, .62), (TY + .15, 36., 2.2, .53), (TY + .28, 55., 3.0, .43)); HIT = ((2.18, 1.), (2.34, .7), (2.97, .85))
def arcs(c, t):
    for i, (s0, R, w, sp) in enumerate(RG):
        q = (t - s0) / .42
        if q <= 0: continue
        r = 4 + (R - 4) * out(min(q, 1)) + 1.1 * ring_(t, s0 + .36, 5.5, .22) + 1.6 * ring_(t, 2.95 + .06 * i, 5.5, .26); u = np.linspace(-sp, sp, 44); a = rad(-6); k = min(1, q * 1.6); L = g.mo + A_(-2., 0) + r * np.stack([np.cos(u + a), np.sin(u + a)], 1); c.put([T(L, w * (.35 + .65 * k) * (.60 + .40 * np.cos(u / sp * 1.5)))], ARC, a=float(min(1, q * 4)), paper=False)
# ---- 먼 바다: 수평선 하나, 골리앗 크레인, 배
DX = -4.
def sea(c, t):
    fr = lambda a: tuple(INK * (1 - a) + np.asarray(B0, np.float32) * a); CR = fr(.60); j = sum(k * ring_(t, s, 7., .22) for s, k in HIT); j2 = sum(k * ring_(t, s + .03, 5., .28) for s, k in HIT); x = np.linspace(88, 154, 60)
    base = A_(101 + DX, 21); a = 4.2 * j; R = lambda pts: rot(np.array(pts, float) + (DX, 0), a, base + (20, 0)) + (0, .9 * abs(j))
    crane = [P(R([(97, 66), (147, 66), (147, 72), (97, 72)])), P(R([(103, 67), (107, 67), (104, 21), (100, 21)])), P(R([(137, 67), (140.4, 67), (136, 21), (132, 21)])), P(R([(138.6, 67), (142, 67), (147, 21), (143, 21)])), P(R([(134.5, 38), (144.5, 38), (144.8, 40.4), (134.2, 40.4)])), P(R([(116, 72), (124, 72), (124, 75.5), (116, 75.5)])), P(R([(119.2, 66), (120.6, 66), (120.6 + 3 * j2, 54), (119.2 + 3 * j2, 54)])), P(R([(114.8 + 3.2 * j2, 54), (125 + 3.2 * j2, 54), (125 + 3.2 * j2, 51), (114.8 + 3.2 * j2, 51)]))]; c.put(crane, CR, paper=False)
    q = lambda pts: P(rot(np.array(pts, float) + (DX, 0), 7.5 * j2, (121 + DX, 20)) + (0, 1.2 * abs(j2))); c.put([q(curve([(106, 31.5, 1), (133, 30.5, 1), (138.5, 34.5, 1), (134, 17, 1), (109, 17, 1)], 4)), q([(108, 31), (118, 31), (118, 41), (109, 41)]), q([(110, 41), (114.5, 41), (114.8, 46), (111, 46)]), q([(127, 30), (128.2, 30), (128.2, 41), (127, 41)])], fr(.50), paper=False)
    top = 21. + (.5 + 1.0 * min(abs(j) + abs(j2), 1)) * np.sin(x * .62 - t * 5.); c.put([P(np.concatenate([np.stack([x, top], 1), [(154, -4), (88, -4)]]))], fr(.68), paper=False)
def draw(t):
    c = Cv(B0, ss=1.5); c.lit = np.array(LT, np.float32); c.halo((86, 48), 82, a=.75, k=2., col=(1., .97, .88)); sea(c, t); body(t); hs = hair.at(t); arcs(c, t)
    hp = [wavy(l, ((0, 3.0), (.45, 2.7), (.85, 1.8), (1, .4)), 1.0, 1.7, i * .5) for i, l in enumerate(hs)] + [P(g.hd(curve(CAP, 6) - PIV))]; call = g.w > .5; hk = 'call' if call else 'open' if t < 1.12 else 'soft'
    c.put(g.armp('f', hk, -1 if call else 1, thumb=24 if call else None)); c.put(hp); foot(c, 'f'); foot(c, 'n', gap=.55, over=g.legp('f')); c.put(skirt(t) + g.body() + g.neckp() + [P(g.hd(visage(g.w)))])
    c.put([T(g.hd(q), np.array([.022, .015, .006]) * g.hu) for q in LASH])
    c.put(g.armp('n', hk, 1 if call else 1, thumb=40 if call else None), gap=.6, free=[(g.sh, .066 * H)])
    bow(c, g.hd(A_(-.36, 1.04) - PIV), 26 - g.head + 60 * (sway(t) - g.hip[0]) / H, 7.2, .0)
    c.put([P([(-4, -4), (89, -4), (89, FL - 1.6), (87.6, FL), (-4, FL)]), box(80.5, FL - .5, 85.5, FL + 5.2, .8), box(79.2, FL + 3.6, 86.8, FL + 6.2, 1.2)])                              # 부두와 쇠말뚝
    return c
if __name__ == '__main__': write('c06-yaho', DUR, draw)
