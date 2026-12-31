"""물가의 사람들(11장 전용): 서너 명씩 모여 로켓을 올려다보는 사람들의 뒷모습. 아이를 목말 태운 아빠, 손전화로 찍는 사람, 어깨를 감싼 두 사람, 뒷짐 진 할머니, 폴짝 뛰는 아이.
모양은 관절 자리(people._pose) -> 부피 -> 그물. 발 = 원점, 얼굴 = +y, 키 1.72 m. 한 번 계산해서 folk2.npz 에 둔다.   P folk.py [그림] -> 한 줄로 세워 뒤에서 본다"""
import os, sys, math, numpy as np
if __name__ == '__main__': sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + q for q in ('/../../assets', '/../../k')]
import people as PP
from people import Chain, _n, noise
HERE = os.path.dirname(os.path.abspath(__file__)); H_ = .016
TOP, TOP2, LOW, LOW2, SKIN, HAIR, HAIR2, SHOE, BAG, BODY, SCREEN = range(11)                    # 재질 자리(2 = 함께 선 둘째 사람, 아이)
Q = dict(pel=(-.030, .012, .945), che=(-.014, -.010, 1.246), nek=(.0, -.004, 1.450), roll=5., sr=-3., yaw=0., head=(-17, 2, -2), fl=(-.105, -.01, 0, 9), fr=(.160, .075, 0, 30), hl=(-.262, .035, .830), pl=(-.5, -1., .1), hr=(.270, .040, .835), pr=(.5, -1., .1), sh=-.004)
LEG = dict(a={}, b=dict(pel=(.030, .010, .945), che=(.012, -.008, 1.246), roll=-5., sr=3., fl=(-.170, .055, 0, 26), fr=(.100, .0, 0, 10)), wide=dict(pel=(.0, .012, .930), che=(.0, -.012, 1.232), nek=(.0, -.018, 1.436), roll=0., sr=0., fl=(-.200, .02, 0, 18), fr=(.205, -.02, 0, 20)))
WEAR = dict(coat=(.50, ((.232, .190), (.196, .158), (.170, .132), (.194, .144), (.180, .118)), (.080, .076, .067, .061, .056)), puffer=(.05, ((.196, .165), (.210, .176), (.196, .160), (.212, .164), (.194, .132)), (.088, .086, .080, .073, .058)), jumper=(.09, ((.180, .150), (.186, .152), (.162, .128), (.186, .138), (.172, .112)), (.072, .068, .058, .053, .046)))
def person(pose, legs='a', wear='jumper', low='straight', hair='short', g=1., k=1., hk=1., seed=0, slots=(TOP, LOW, HAIR), bag=False, hood=False, phone=None, cane=None, h=H_):
    """돌려주는 것: [(재질 자리, V, F)]. g 굵기, k 키의 배율(아이 .6~.7), hk 머리의 배율(아이는 크다)"""
    PP.POSE['folk'] = {**Q, **LEG[legs], **pose}; J = PP._pose('folk'); pel, che, nek = J['pel'], J['che'], J['nek']; u1 = _n(che - pel); wai = (pel + che) / 2; X = np.array([1., 0, 0]); fo = lambda a, s=0, d=(3., 3., 7.): (lambda v, th, p, q: a * (noise(q, d, (seed + s, 2, 1)) * .75 + .6 * noise(p, (2.4, 2.4, 3.), (seed, 5, s))))
    drop, R_, sl = WEAR[wear]; hem = pel - np.array([0, 0, drop]); quilt = lambda v, th, p, q: .010 * np.abs(np.sin(v * math.pi / .088)) - .004 + .006 * noise(q, (4., 4., 4.), (seed, 1, 1)); skirtfold = lambda v, th, p, q: fo(.010)(v, th, p, q) + np.clip((.40 - v) / .40, 0, 1) * (.013 * np.sin(5 * th + seed) + .008 * np.sin(8 * th + 2 * seed))
    T = [(Chain([(*c, a * g, b * g) for c, (a, b) in zip((hem, pel, wai, che, che * .45 + nek * .55), R_)] + [(*(nek - u1 * .030), .102 * g, .084 * g), (*(nek + u1 * .022), .068 * g, .066 * g)], X, 20, cap=(None, .02), disp=quilt if wear == 'puffer' else skirtfold, flat=(.02, None)), .03)]
    for s in 'lr': T.append((Chain([(*(nek - [0, 0, .006]), .054 * g, .050 * g), (*(nek * .45 + J['S' + s] * .55 + [0, 0, .016]), .054 * g, .056 * g), (*(J['S' + s] + [0, 0, .004]), .056 * g, .060 * g)], (0, 1, 0), 6, cap=(.02, .04)), .035))
    for s in 'lr':
        S, E, W = J['S' + s], J['E' + s], J['W' + s]; ex = _n(np.cross(E - S, W - E) + [1e-4, 0, 1e-4]); S0 = S * .74 + (che * .45 + nek * .55) * .26
        T.append((Chain([(*S0, sl[0] * g, sl[0] * g), (*S, sl[0] * g, sl[0] * g), (*(S * .5 + E * .5), sl[1] * g, sl[1] * g), (*E, sl[2] * g, sl[2] * g), (*(E * .5 + W * .5), sl[3] * g, sl[3] * g), (*W, sl[4] * g, sl[4] * g)], ex, 14, cap=(None, .03), disp=quilt if wear == 'puffer' else fo(.006, 3)), .035))
    if hood: T.append((Chain([(*(nek + [-.085, .0, .010]), .034, .040), (*(nek + [-.05, -.085, -.010]), .048, .055), (*(nek + [0, -.105, -.045]), .052, .068), (*(nek + [.05, -.085, -.010]), .048, .055), (*(nek + [.085, .0, .010]), .034, .040)], (0, 0, 1), 10), .02))
    P = [(slots[0], T, h)]; L = [(Chain([(*(pel * .3 + wai * .7), .140 * g, .102 * g), (*pel, .164 * g, .124 * g), (*(pel - u1 * .10), .150 * g, .118 * g)], X, 8), .04)]; F = []
    for s in 'lr':
        H, K, A = J['H' + s], J['K' + s], J['A' + s]; r = dict(straight=(.098, .086, .070, .068, .070), slim=(.092, .078, .058, .054, .046), wide=(.100, .096, .092, .096, .106), skirt=(.07, .06, .052, .050, .036), sit=(.098, .086, .070, .064, .058))[low]
        L.append((Chain([(*(H + (H - K) * .05), r[0] * g, r[0] * 1.06 * g), (*(H * .5 + K * .5), r[1] * g, r[1] * 1.05 * g), (*K, r[2] * g, r[2] * 1.05 * g), (*(K * .5 + A * .5 + [0, -.008, 0]), r[3] * g, r[3] * 1.05 * g), (*(A - [0, .006, .034]), r[4] * g, r[4] * 1.06 * g)], X, 14, disp=fo(.006, 11), flat=(None, .008)), .022))
        t = math.radians(J['F' + s][1]); d = np.array([math.sin(t), math.cos(t), 0]); B = np.array([A[0], A[1], A[2] - .048]); F.append((Chain([(*(B - d * .045 + [0, 0, .004]), .040, .042), (*(B + d * .03), .044, .042), (*(B + d * .115 - [0, 0, .010]), .046, .034), (*(B + d * .175 - [0, 0, .016]), .036, .026)], np.cross(d, [0, 0, 1.]), 8), .02))
    if low == 'skirt': a_ = (J['Hl'] + J['Hr']) / 2; b_ = (J['Kl'] + J['Kr']) / 2 - [0, 0, .20]; L.append((Chain([(*(pel * .3 + wai * .7), .146 * g, .112 * g), (*a_, .186 * g, .152 * g), (*(a_ * .5 + b_ * .5), .222 * g, .190 * g), (*b_, .262 * g, .222 * g)], X, 14, disp=lambda v, th, p, q: (.017 * np.sin(9 * th + seed) + .012 * np.sin(5 * th + 2 * seed)) * np.clip(v / .4, 0, 1), flat=(None, .012)), .01))
    P += [(slots[1], L, h), (SHOE, F, .012)]; R, c = J['RH'], J['head'] + (hk - 1) * np.array([0, 0, .075]); q = lambda *a: tuple(c + R @ (np.array(a) * hk)); hx = R[:, 0]; w = lambda *a: [v * hk for v in a]
    N = [(Chain([(*q(0, -.020, .026), *w(.072, .080)), (*q(0, .018, .026), *w(.071, .078))], hx, 3), .02), (Chain([(*q(0, .030, -.032), *w(.056, .058)), (*q(0, .050, -.080), *w(.038, .040))], hx, 4), .035), (Chain([(*q(0, -.030, -.035), .054, .058), (*(nek * .5 + np.array(q(0, -.030, -.035)) * .5), .052 * g, .055 * g), (*(nek - [0, 0, .03]), .062 * g, .060 * g)], hx, 6), .03)]
    for s in (1, -1): N.append((Chain([(*q(s * .080, -.010, .016), *w(.009, .018)), (*q(s * .078, -.004, -.026), *w(.008, .011))], hx, 4), .006))
    for s, sg in (('l', -1), ('r', 1)): W = J['W' + s]; d = _n(W - J['E' + s]); N.append((Chain([(*(W - d * .01), .032, .030), (*(W + d * .055), .044, .026), (*(W + d * .115), .036, .020)], _n(np.cross(d, [0., 1., .2])), 6), .008))
    P.append((SKIN, N, .012)); cap = [(Chain([(*q(0, -.030, .034), *w(.084, .086)), (*q(0, .012, .044), *w(.081, .076))], hx, 4), .02)]
    if hair in ('short', 'grey'): cap.append((Chain([(*q(0, -.050, .0), *w(.076, .060)), (*q(0, -.050, -.050), *w(.060, .040))], hx, 4), .03))
    if hair == 'bob': cap.append((Chain([(*q(0, -.030, .02), *w(.096, .080)), (*q(0, -.032, -.050), *w(.104, .080)), (*q(0, -.030, -.100), *w(.100, .070))], hx, 6, flat=(None, .010)), .03))
    if hair == 'long': cap.append((Chain([(*q(0, -.040, .01), *w(.092, .074)), (*q(0, -.062, -.090), *w(.100, .060)), (*(nek + [0, -.115 * g, -.080]), .110, .044), (*(nek + [0, -.140 * g, -.215]), .092, .030)], X, 10, cap=(None, .012), disp=lambda v, th, p, q_: .006 * np.sin(11 * th)), .03))
    if hair == 'pony': cap += [(Chain([(*q(0, -.050, .0), *w(.074, .056)), (*q(0, -.044, -.040), *w(.052, .036))], hx, 4), .03), (Chain([(*q(0, -.104, .052), *w(.026, .026)), (*q(0, -.150, .020), *w(.036, .034)), (*q(0, -.160, -.080), *w(.034, .032)), (*q(.01, -.135, -.190), *w(.014, .014))], hx, 9), .012)]
    if hair == 'bun': cap += [(Chain([(*q(0, -.050, .0), *w(.074, .056)), (*q(0, -.044, -.040), *w(.052, .036))], hx, 4), .03), (Chain([(*q(0, -.085, .105), *w(.044, .042)), (*q(0, -.095, .116), *w(.042, .040))], hx, 3), .010)]
    if hair == 'beanie': cap += [(Chain([(*q(0, -.022, .038), *w(.094, .100)), (*q(0, -.020, .066), *w(.086, .090))], hx, 4), .02), (Chain([(*q(0, -.030, .160), *w(.034, .034)), (*q(0, -.031, .168), *w(.033, .033))], hx, 3), .006), (Chain([(*q(0, -.050, -.01), *w(.072, .054)), (*q(0, -.044, -.048), *w(.056, .036))], hx, 4), .03)]
    P.append((slots[2], cap, .012))
    if bag: P.append((BAG, [(Chain([(*(nek + [0, -.175 * g, -.075]), .105, .050), (*(che + [0, -.215 * g, .01]), .150, .082), (*(wai + [0, -.205 * g, .02]), .155, .088), (*(wai + [0, -.195 * g, -.085]), .140, .070)], X, 9), .02), (Chain([(*(wai + [0, -.285 * g, .035]), .105, .040), (*(wai + [0, -.280 * g, -.055]), .100, .036)], X, 4), .015)], h))
    if cane: g_ = J['W' + cane] + _n(J['W' + cane] - J['E' + cane]) * .06; P.append((BODY, [(Chain([(*g_, .014, .014), (g_[0] + .02, g_[1] + .06, .0, .012, .012)], X, 3), .001)], .012))
    O = []
    for m, parts, hh in P: lo, hi = PP.bounds([c_ for c_, _ in parts]); v, f = PP.iso(PP.union(parts), lo, hi, hh); O.append((m, PP.relax(v, f, 2) * k, f))
    if phone:                                                                          # 손전화: 검은 몸과 빛나는 화면(우리 쪽으로)
        a, b, tall = phone; c = (np.mean([J['W' + s] + _n(J['W' + s] - J['E' + s]) * .085 for s in a], 0) + [0, .02, b]); w_, h_ = (.040, .082) if tall else (.082, .040); n = _n(np.array([0, -1., -.22])); z = _n(np.array([0, 0, 1.]) - n[2] * n); x = np.array([1., 0, 0])
        for m, e, y in ((BODY, .0, .0), (SCREEN, .005, .0065)): V = np.array([c + x * sx * (w_ - e) + z * sz * (h_ - e) + n * (y + sy * .0055) for sy in (-1, 1) for sz in (-1, 1) for sx in (-1, 1)]); O.append((m, V * k, np.array([[0, 1, 3], [0, 3, 2], [4, 7, 5], [4, 6, 7], [0, 5, 1], [0, 4, 5], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])))
    return O
def move(P, d, turn=0., k=1.): c, s = math.cos(turn), math.sin(turn); return [(m, (v * k) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]) + np.array(d, float), f) for m, v, f in P]
POCKET = dict(hl=(-.225, .075, .930), pl=(-1., -.55, .05), hr=(.230, .080, .930), pr=(1., -.55, .05)); KID = dict(k=.64, hk=1.30, g=1.04); TWO = (TOP2, LOW2, HAIR2)
UPR = dict(hr=(.330, .260, 1.915), pr=(.6, -.5, -.6)); RIDE = dict(pel=(.0, .0, .115), che=(.0, .02, .410), nek=(.0, .008, .610), roll=0., sr=0., head=(-14, 0, 0), kl=(-.1, 1., .5), kr=(.1, 1., .5), fl=(-.155, .395, 0, 8, -.44), fr=(.155, .395, 0, 8, -.44))
def make():
    """이름 -> 조각들. HAND 에 든 것은 올린 손의 자리(깃발을 쥐여 줄 수 있다)"""
    K = {}
    K['look'] = person({}, wear='puffer', low='straight', seed=1); K['pocket'] = person(POCKET, 'b', 'coat', 'slim', 'long', .92, .95, seed=2)
    K['shade'] = person(dict(hl=(-.235, .02, 1.02), pl=(-1., -.55, .1), hr=(.115, .165, 1.610), pr=(1., -.15, -.5), head=(-20, 4, 0)), 'a', 'jumper', 'straight', 'short', 1., 1.03, seed=3, bag=True)
    K['point'] = person({**UPR, 'nek': (-.012, -.008, 1.450), 'head': (-20, -7, 4)}, 'b', 'jumper', 'straight', 'short', 1.02, 1.04, seed=4, hood=True)
    K['phone'] = person(dict(hl=(-.105, .215, 1.850), pl=(-1., -.1, -.35), hr=(.105, .215, 1.850), pr=(1., -.1, -.35), head=(-26, 0, 0)), 'a', 'coat', 'slim', 'bob', .92, .94, seed=5, phone=('lr', .065, False))
    K['phone1'] = person(dict(hr=(.255, .245, 1.890), pr=(.8, -.4, -.5), hl=(-.240, .060, .980), pl=(-1., -.7, .1), head=(-22, -8, 3)), 'b', 'jumper', 'skirt', 'pony', .92, .95, seed=6, phone=('r', .055, True))
    K['cheer'] = person(dict(hl=(-.420, .060, 1.920), pl=(-.6, -.4, -.8), hr=(.400, .080, 1.960), pr=(.6, -.4, -.8), head=(-24, 0, 2)), 'wide', 'puffer', 'straight', 'beanie', 1., .99, seed=7)
    a = person(dict(hr=(.480, .020, 1.400), pr=(.2, -1., .5), head=(-15, -10, 7), nek=(.020, -.004, 1.450)), 'a', 'jumper', 'straight', 'short', 1.03, 1.03, seed=8, hood=True); b = person(dict(hl=(-.215, .090, .960), pl=(-1., -.6, 0.), nek=(-.055, .0, 1.440), head=(-12, 8, -17), sr=5.), 'b', 'coat', 'slim', 'long', .90, .94, seed=9, slots=TWO); K['pair'] = a + move(b, (.455, .02, 0))
    a = person(dict(hl=(-.105, .215, 1.335), pl=(-.55, -.25, -1.), hr=(.105, .215, 1.335), pr=(.55, -.25, -1.), head=(2, 0, 0)), 'wide', 'jumper', 'straight', 'short', 1.04, 1.03, seed=10); b = person({**RIDE, 'hl': (-.330, .120, 1.080), 'pl': (-.6, -.3, -.8), 'hr': (.345, .100, 1.110), 'pr': (.6, -.3, -.8)}, 'a', 'puffer', 'sit', 'beanie', 1.02, .62, 1.26, seed=11, slots=TWO); K['ride'] = a + move(b, (.0, -.040, 1.475 * 1.03))
    a = person(dict(hr=(.315, .060, .800), pr=(.6, -1., 0.), hl=(-.240, .070, .960), pl=(-1., -.6, 0.), head=(-10, -14, 4)), 'a', 'coat', 'slim', 'bun', .93, .96, seed=12); b = person(dict(hl=(-.335, .020, 1.235), pl=(-.6, -.6, -.6), head=(-26, 0, 0)), 'b', 'puffer', 'straight', 'short', seed=13, slots=TWO, **KID); K['hand'] = a + move(b, (.535, .02, 0))
    a = person(dict(pel=(.0, -.170, .330), che=(.0, -.020, .610), nek=(.010, .085, .800), pitch=24., roll=0., sr=0., head=(-22, -10, 0), fl=(-.140, .03, 26, 14), fr=(.150, .08, 0, 18), kl=(-.45, 1., .9), kr=(.45, 1., .9), hr=(.500, .230, .720), pr=(.6, -.6, -.2), hl=(-.130, .300, .560), pl=(-1., -.4, 0.)), 'a', 'puffer', 'sit', 'short', 1., 1., seed=14); b = person({**UPR, 'head': (-26, 0, 0)}, 'a', 'jumper', 'straight', 'bob', seed=15, slots=TWO, **KID); K['crouch'] = a + move(b, (.430, .10, 0))
    K['old'] = person(dict(che=(.0, .035, 1.220), nek=(.0, .085, 1.405), pitch=8., head=(-26, 0, 0), hl=(-.060, -.200, .985), pl=(-1., -.6, .2), hr=(.050, -.205, 1.000), pr=(1., -.6, .2)), 'wide', 'jumper', 'wide', 'grey', 1.02, .93, seed=16, slots=(TOP, LOW, HAIR2))
    K['cane'] = person(dict(che=(.0, .045, 1.215), nek=(.0, .105, 1.390), pitch=10., head=(-28, 4, 0), hr=(.260, .280, .840), pr=(.6, -1., 0.), hl=(-.250, .06, .830)), 'b', 'coat', 'straight', 'grey', .98, .95, seed=17, slots=(TOP, LOW, HAIR2), cane='r')
    b = person(dict(pel=(.0, .02, 1.02), che=(.0, .0, 1.32), nek=(.0, .0, 1.52), roll=0., sr=0., head=(-24, 0, 0), hl=(-.360, .060, 2.010), pl=(-.6, -.4, -.8), hr=(.380, .060, 2.030), pr=(.6, -.4, -.8), fl=(-.210, -.130, 40, 12, .20), fr=(.150, -.050, 34, 12, .14)), 'a', 'jumper', 'straight', 'pony', seed=18, slots=TWO, **KID); K['jump'] = b
    return K
HAND = dict(point=(.350, .280, 1.99), cheer=(.420, .090, 1.96), ride=(.215, .022, 2.215), jump=(.250, .045, 1.33), crouch=(.655, .285, 1.275))                                         # 깃발을 쥔 손의 자리
def kinds():
    f = os.path.join(HERE, 'folk2.npz')
    if not os.path.exists(f):
        D = {}
        for n, P in make().items(): o = np.cumsum([0] + [len(v) for _, v, _ in P[:-1]]); D['v_' + n] = np.concatenate([v for _, v, _ in P]).astype(np.float32); D['f_' + n] = np.concatenate([g + i for (_, _, g), i in zip(P, o)]).astype(np.int32); D['m_' + n] = np.concatenate([np.full(len(g), m) for m, _, g in P]).astype(np.uint8)
        np.savez_compressed(f, **D)
    z = np.load(f); return {k[2:]: (z[k], z['f' + k[1:]], z['m' + k[1:]].astype(np.int32)) for k in z.files if k[0] == 'v'}
def materials(K):
    """옷은 가라앉은 가을빛(등을 보이는 어두운 그림자에 가깝게), 화면만 빛난다"""
    c = lambda *h: [tuple((int(q[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) for q in h]
    def ramp(name, k, cols, rough=.85): n = K.N(name); r = n.math('FRACT', n.math('MULTIPLY', n('ObjectInfo').outputs['Random'], k)); return n.out(n.bsdf(Base_Color=n.ramp(r, *[(i / len(cols), q) for i, q in enumerate(cols)], mode='CONSTANT'), Roughness=rough, Specular_IOR_Level=.25))
    n = K.N('folk top'); top = n.out(n.bsdf(Base_Color=n('ObjectInfo').outputs['Color'], Roughness=.85, Specular_IOR_Level=.25)); n = K.N('folk screen'); z = n('SeparateXYZ', [n('TexCoord').outputs['Normal']]); scr = n.out(n('Emission', Color=(.62, .80, 1.), Strength=2.4)); scr.cycles.emission_sampling = 'NONE'
    return [top, ramp('folk top2', 7.13, c('5a2a22', '2d3a52', '6b5a35', '3c4a38', '7a6a58', '43304a')), ramp('folk low', 13.7, c('1d2432', '191919', '33302a', '232b3c', '2a2420')), ramp('folk low2', 5.31, c('20283a', '1c1c1e', '3a342c')), K.plain('folk skin', (.30, .165, .105), .6), ramp('folk hair', 3.77, c('0f0c0a', '0f0c0a', '1d130d', '2c1c12')), ramp('folk hair2', 9.1, c('100d0b', '55524e', '6e6a64', '1a120d')), ramp('folk shoe', 4.4, c('0e0e10', '15110d', '2a2622', '101014')), ramp('folk bag', 6.2, c('1c2a22', '17181c', '4a3a1e', '3a1f1c')), K.plain('folk black', (.012, .012, .014), .4), scr]
if __name__ == '__main__':
    import time, bpy, k26 as K; t = time.time(); D = kinds(); print({k: len(v[0]) for k, v in D.items()}, round(time.time() - t, 1), 's')
    K.start(1800, 460, 16, threads=2, world=(.42, .36, .34)); M = materials(K); rg = np.random.default_rng(3)
    for i, (n, (v, f, m)) in enumerate(D.items()): o = K.mesh(n, v, f); [o.data.materials.append(q) for q in M]; o.data.polygons.foreach_set('material_index', m); o.location = ((i - (len(D) - 1) / 2) * 1.02 + .1, 0, 0); o.color = (*[(.045, .05, .07), (.10, .06, .035), (.03, .045, .035), (.07, .025, .022), (.12, .10, .075)][i % 5], 1)
    fl = K.mesh('fl', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], K.plain('fl', (.30, .24, .20), .5)); K.light('SUN', (-40, 25, 11), e=9., col=(1., .56, .22), size=2.); K.light('SUN', (-40, -9, 9), e=3., col=(1., .6, .3), size=2.); a = len(D) * 1.02 + .5; K.camera((0, -30, 2.2), (0, 0, 1.02), lens=30 / a * 36); L = K.shoot(1800, 460); K.save(K.finish(L['rgb'], ev=.3, bloom=0, vignette=0), sys.argv[1] if len(sys.argv) > 1 else '/dev/shm/folk.jpg'); print(round(time.time() - t, 1), 's')
