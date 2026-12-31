"""선수(3장): 작게 봐도 한눈에 읽히는 몸 하나. 흰 재킷(가슴과 소매에 빨강·파랑 띠), 짙은 남색 바지, 빨간 장갑.
두 무릎을 접어 앞발 쪽으로 모으고, 앞손은 보드 앞쪽 날을 잡고, 뒷손은 하늘로 크게 편다. 두 발은 바인딩에 붙어 있다.
몸의 자리는 people.snowboarder 와 같다: 가슴 +y, 앞발 -x, 위 +z, 원점은 보드 가운데. 옷은 속이 빈 데 없이 닫힌 덩어리다. 글자도 국기도 상표도 없다."""
import math, numpy as np, people as P
from people import Chain, _n, _rot, ik, union, surf, bounds, mesh, noise, smin, smax, _fist, _folds
UA, FA, TH, SH = .318, .297, .425, .415
AIR = dict(pel=(.200, -.150, .480), che=(.010, -.028, .645), nek=(-.150, .100, .790), roll=-24., sr=-52., yaw=-14., pitch=18., head=(14., 6., 12.), grab=(-.520, .137, .012), pl=(-.75, .10, -.05), hr=(.680, -.110, 1.040), pr=(.15, -.5, -.8), kl=(-.30, .85, .35), kr=(-.62, .70, .30))
WHITE, NAVY = (.76, .75, .72), (.029, .050, .128)
def m_board():
    """보드 바닥: 옅은 상아색에 비스듬한 금빛 띠 둘과 가는 먹줄. 글자도 상표도 없다"""
    def f():
        t = P.NT('rider.base'); q = t('TexCoord', 'Object'); s = t('SeparateXYZ', None, None, Vector=q); u = t.math('ADD', s.outputs[0], t.math('MULTIPLY', s.outputs[1], .75)); a = t.math('ABSOLUTE', u); band = lambda lo, hi: t.math('MULTIPLY', t.math('GREATER_THAN', a, lo), t.math('LESS_THAN', a, hi))
        c = t.mix(band(.385, .515), (.72, .66, .55, 1), (.80, .30, .035, 1)); c = t.mix(band(.535, .552), c, (.03, .035, .05, 1)); n = t('TexNoise', 'Fac', None, Vector=t('VectorMath', 0, dict(operation='MULTIPLY'), i0=q, i1=(3., 160., 1.)), Scale=5., Detail=5., Roughness=.7); c = t.mix(t.math('MULTIPLY', t.math('GREATER_THAN', n, .64), .25), c, (.45, .43, .40, 1))
        return t.end(t('BsdfPrincipled', None, None, Base_Color=c, Roughness=.34, Coat_Weight=.35, Coat_Roughness=.12))
    return P._mat('rider.base', f)
def m_cloth(name, base, rough=.58, red=(.60, .030, .022), blue=(.030, .120, .420)):
    """겉감: 바탕색 하나에 빨강 띠와 파랑 띠. 띠의 자리는 그물에 적힌 거리(ba: 띠 안이면 음수)로 정한다. 잔주름과 올"""
    def f():
        t = P.NT(name); q = t('TexCoord', 'Object'); s = t('SeparateXYZ', None, None, Vector=t('Attribute', 'Vector', dict(attribute_name='ba'))); n = t('TexNoise', 'Fac', None, Vector=q, Scale=22., Detail=6., Roughness=.62, Distortion=.8); w = t('TexNoise', 'Fac', None, Vector=q, Scale=600.); b = t('Bump', 'Normal', None, Strength=.45, Distance=.010, Height=n); b = t('Bump', 'Normal', None, Strength=.10, Distance=.001, Height=w, Normal=b)
        on = lambda k: t.math('LESS_THAN', s.outputs[k], 0.); c = t.mix(n, (*[x * .86 for x in base], 1), (*[min(1, x * 1.08) for x in base], 1)); c = t.mix(on(0), c, (*red, 1)); c = t.mix(on(1), c, (*blue, 1))
        return t.end(t('BsdfPrincipled', None, None, Base_Color=c, Roughness=rough, Normal=b, Specular_IOR_Level=.35, Sheen_Weight=.20, Sheen_Roughness=.4))
    return P._mat((name, base, red, blue), f)
def crease(amp, at, r, axis, sp, o=0.):
    """접힌 자리(팔꿈치, 무릎, 허리)에 몰리는 주름: at 둘레 r 안에서 관을 가로지르는 골"""
    at, axis = np.array(at, float), _n(axis)
    def f(v, th, Q, q): d = Q - at; k = np.exp(-(np.linalg.norm(d, axis=1) / r) ** 2); x = (d @ axis) / sp + .55 * noise(Q, (3., 3., 3.), (o, 1, 2)) + o; return amp * k * (1.35 * np.abs(np.sin(np.pi * x)) ** .7 - .85)
    return f
def spread(W, d, up, side):
    """활짝 편 장갑 손: 손목 W 에서 d 로 뻗고 손바닥이 up 을 본다. 손가락을 벌린다"""
    d, up = _n(d), np.asarray(up, float); up = _n(up - (up @ d) * d); sd = np.cross(d, up) * side; L = [(Chain([(*(W - d * .030), .040, .037), (*(W + d * .014), .042, .036), (*(W + d * .072), .053, .028), (*(W + d * .108), .050, .024)], sd, 12), .012)]
    for x, l, g in ((.039, .088, 17.), (.0135, .102, 5.), (-.0135, .095, -7.), (-.039, .074, -20.)):
        b = W + d * .100 + sd * x; g = math.radians(g); e = d * math.cos(g) + sd * math.sin(g); L.append((Chain([(*(b + e * l * k + up * .016 * k * k), .0165 - .0022 * k, .0158 - .0022 * k) for k in (0., .5, 1.)], sd, 7), .006))
    t = W + d * .030 + sd * .034; L.append((Chain([(*t, .020, .019), (*(t + sd * .034 + d * .030 + up * .008), .0185, .0172), (*(t + sd * .054 + d * .066 + up * .012), .0155, .0148)], up, 6), .014)); return L
def calm(at, r, *fs):
    """주름을 더하되 at 둘레(깃)에서는 잦아든다"""
    return lambda v, th, Q, q: sum(f(v, th, Q, q) for f in fs) * (1 - .85 * np.exp(-(np.linalg.norm(Q - at, axis=1) / r) ** 2))
def add(*fs): return lambda *a: sum(f(*a) for f in fs)
def build(p=AIR, name='rider.air'):
    root = P._empty(name); v = lambda k: np.array(p[k], float); q = lambda *a: np.array(a, float); b = P._board(root, np.eye(3), np.zeros(3)); b.data.materials[1] = m_board(); X = lambda A: A @ np.array([1., 0, 0])
    pel, che, nek = v('pel'), v('che'), v('nek'); Rp = _rot('y', p['roll']) @ _rot('z', p['yaw'] * .4); Rs = _rot('z', p['yaw']) @ _rot('x', -p['pitch']) @ _rot('y', p['sr']); H = _rot('z', p['head'][1]) @ _rot('x', -p['head'][0]) @ _rot('y', p['head'][2]); hc = nek + _n(nek - che) * .045 + H @ np.array([0, .018, .108])
    def put(name, chs, ks, h, mat, cut=None, it=2, paint=None):
        f = union([(c, k) for c, k in zip(chs, ks)]); g = f if cut is None else (lambda Q: cut(Q, f(Q))); lo, hi = bounds(chs); V, F = surf(g, lo, hi, h, it, .02); return mesh(name, V, F, mat, root, None if paint is None else dict(ba=paint(V)))
    # 다리: 두 무릎이 앞발 쪽으로 나란히 접힌다. 바지는 무릎에서 주름지고 장화 위로 겹친다
    pants, boots, bind, knees, straps = [], [], [], [], []
    for s, kk in ((-1, 'kl'), (1, 'kr')):
        Z = _rot('z', s * -15.); f = lambda x, y, z, s=s, Z=Z: tuple(q(s * .262, -.012, 0.) + Z @ np.array([x, y, z])); A = np.array(f(0, -.02, .147)); hip = pel + Rp @ np.array([s * .092, .01, -.02]); K, _ = ik(hip, A, TH, SH, p[kk]); knees.append(K); sh = A + _n(_n(K - A) * .85 + _n(np.array([0, .10, 1.])) * .4) * .19
        fo = add(_folds(.0090, 5., 2.3, (s * 2, 1, 1)), crease(.0165, K, .115, _n(_n(K - hip) + _n(A - K)), .044, s * .3), crease(.0135, A * .74 + K * .26, .10, A - K, .048, .6), crease(.0110, hip * .8 + K * .2, .12, K - hip, .058, .2))
        pants.append(Chain([(*(hip + [0, 0, .01]), .104, .106), (*(hip * .5 + K * .5), .097, .097), (*K, .086, .088), (*(K * .5 + A * .5), .080, .084), (*(A * .80 + K * .2), .084, .090), (*(A * .90 + K * .10), .086, .094), (*(A * .97 + K * .03), .082, .092)], X(Z), 16, disp=fo, cap=(None, .02)))
        boots += [Chain([(*f(0, -.085, .062), .048, .042), (*f(0, .0, .068), .054, .048), (*f(0, .10, .060), .056, .040), (*f(0, .170, .054), .048, .032)], X(Z), 10), Chain([(*f(0, -.030, .072), .056, .060), (*A, .060, .066), (*sh, .062, .068)], X(Z), 8)]
        bind += [Chain([(*f(-.02, -.120, .019), .054, .010), (*f(.0, .10, .019), .058, .010)], X(Z), 4), Chain([(*f(0, -.100, .028), .052, .010), (*f(0, -.108, .14), .050, .010), (*(np.array(f(0, -.106, .14)) + _n(sh - A) * .13), .046, .009)], X(Z), 6)]
        bf = union([(boots[-2], .03), (boots[-1], .03)])
        for y, z, g, w in ((.142, .080, 48., .0165), (.022, .128, 32., .0185)):
            g = math.radians(g); c = np.array(f(0, y, z)); n = Z @ np.array([0, math.cos(g), -math.sin(g)]); up_ = Z @ np.array([0, math.sin(g), math.cos(g)]); straps.append(lambda Q, bf=bf, c=c, n=n, u=up_, w=w: smax(smax(bf(Q) - .0055, np.abs((Q - c) @ n) - w, .003), -(Q - c) @ u - .075, .003))
    seat = Chain([(*(pel + Rp @ [-.066, -.006, .010]), .114, .114), (*(pel + Rp @ [.066, -.006, .010]), .114, .114)], [0, 0, 1.], 3); far = lambda V: np.full((len(V), 3), .05, 'f4')
    put('rider.pants', pants + [seat], [.035, .035, .05], .0058, m_cloth('rider.cloth2', NAVY, .58), paint=far); put('rider.boots', boots, [.02, .03, .004, .03], .0050, P.m_plain('rider.boot', (.048, .048, .054), .5, .4, (120., .3, .002))); put('rider.binding', bind, [.004] * len(bind), .0042, P.m_plain('rider.bind', (.012, .012, .014), .38, .5, (90., .15, .001)), None, 1)
    lo, hi = bounds(boots); V, F = surf(lambda Q: np.minimum.reduce([g(Q) for g in straps]), lo - .01, hi + .01, .0040, 1, .02); mesh('rider.bindstrap', V, F, P.m_plain('rider.bindstrap', (.52, .52, .54), .42, .4, (90., .2, .001)), root)
    # 윗몸: 허리에서 한 번 조이고, 엉덩이 위에서 부풀어 끝난다. 가슴과 두 소매에 빨강과 파랑 띠 하나씩
    up = _n(nek - che); dn = _n(che - pel); wa = pel + dn * .095; X1, X2 = X(Rp), X(Rs); Xm = _n(X1 + X2)
    body = Chain([(*(pel + dn * .040), .136, .118), (*(pel + dn * .062), .160, .144), (*(wa + dn * .025), .150, .134), (*(wa * .5 + che * .5), .170, .150), (*che, .184, .152), (*(che * .42 + nek * .58), .168, .134), (*(nek - up * .030), .112, .104), (*(nek + up * .026), .093, .092)], np.array([X1, X1, Xm, Xm, X2, X2, X2, X2]), 22, disp=calm(nek + up * .02, .13, _folds(.0110, 4.2, 2.0, (1, 2, 5)), crease(.0180, wa + dn * .02, .12, dn, .046), crease(.0120, nek + Rs @ np.array([.14, .06, -.19]), .13, dn * .5 + X2, .052, .4), crease(.0120, nek + Rs @ np.array([-.13, .06, -.19]), .13, dn * .5 - X2, .052, .1)))
    jac = [body]; ks = [.03]; hands = []; arms = []
    for k, s in (('l', -1), ('r', 1)):
        S = nek + Rs @ np.array([s * .165, .0, -.075]); g = v('grab') if k == 'l' else None; W0 = g + _n(S - g) * .085 if k == 'l' else v('hr'); E, W = ik(S, W0, UA, FA, v('p' + k)); d = _n(W - E); out = _n(np.cross(E - S, W - S) + 1e-6)
        a = Chain([(*(S - Rs @ np.array([s * .055, 0, 0])), .078, .084), (*S, .080, .086), (*(S * .5 + E * .5), .072, .076), (*E, .066, .070), (*(E * .4 + W * .6), .064, .066), (*(W - d * .045), .060, .061), (*(W - d * .010), .050, .050), (*(W + d * .012), .046, .046)], out, 18, cap=(None, .014), disp=add(_folds(.0095, 6., 2.4, (s * 3, 2, 7)), crease(.0160, E, .095, _n(E - S) + d, .040, s * .2), crease(.0120, W - d * .06, .075, d, .036, .5))); arms.append((a, float(np.linalg.norm(E - S)))); jac.append(a); ks.append(.030); hands.append(_fist(W, _n(g - W), g, np.array([1., 0, 0]), .014) if k == 'l' else spread(W, _n(d + [0, 0, .12]), [.1, 1., -.1], -1))
    def paint(V):
        """그물의 점마다: 가장 가까운 몸 조각(몸통, 두 소매)의 길이 자리에서 빨강 띠와 파랑 띠까지의 거리. 띠 안이면 음수"""
        D = [c.dist(V.astype('f4')) for c in jac]; w = np.stack([x[0] for x in D]).argmin(0); B = np.full((len(V), 3), .05); L0 = float(np.linalg.norm(che - pel))
        for i, (x, c) in enumerate([(D[0][1], (L0 + .028, L0 - .036))] + [(D[j + 1][1], (.055 + l * .66 + .020, .055 + l * .66 - .034)) for j, (_, l) in enumerate(arms)]):
            for k_ in (0, 1): B[w == i, k_] = (np.abs(x - c[k_]) - .0215)[w == i]
        return np.clip(B, -.05, .05)
    put('rider.jacket', jac, ks, .0058, m_cloth('rider.cloth', WHITE, .55), paint=paint); red = P.m_shell('rider.red', (.56, .035, .020), .55)
    for i, fs in enumerate(hands): e = .0085 * (i == 0); fat = [(Chain(np.c_[c.c, c.a + e, c.b + e], c.X, len(c.c)), k) for c, k in fs]; lo, hi = bounds([c for c, _ in fat]); V, F = surf(union(fat), lo - .01, hi + .01, .0040, 2, .015); mesh('rider.glove', V, F, red, root)
    # 머리: 매끈한 흰 헬멧, 얼굴을 덮는 넓은 고글, 둥근 턱마스크
    h = lambda *a: tuple(hc + H @ np.array(a, float)); hx, hz, hy = X(H), H @ np.array([0, 0, 1.]), H @ np.array([0, 1., 0])
    shell = Chain([(*h(0, -.050, .016), .110, .112), (*h(0, .000, .026), .117, .116), (*h(0, .034, .026), .112, .108)], hx, 5); ear = [Chain([(*h(s * .070, -.030, .0), .034, .060), (*h(s * .066, -.022, -.060), .028, .050)], hx, 4) for s in (-1, 1)]; back = Chain([(*h(0, -.052, .0), .094, .076), (*h(0, -.046, -.058), .080, .060)], hx, 4); op = Chain([(*h(0, .070, -.052), .090, .066), (*h(0, .220, -.052), .120, .085)], hx, 3)
    put('rider.helmet', [shell] + ear + [back], [.03, .04, .04, .04], .0044, P.m_plain('rider.helmet', (.72, .71, .69), .24, .5, (200., .03, .0004), coat=.7), lambda Q, d: smax(d, -op.field(Q), .012), 8)
    arc = lambda r, z, w, t, e=.026: Chain([(*h(x * r, e + .090 - .040 * x * x, z), w - .004 * x * x, t) for x in (-1, -.66, -.33, 0, .33, .66, 1)], hz, 14)
    put('rider.goggle', [arc(.084, -.006, .056, .020)], [.01], .0036, P.m_plain('rider.frame', (.012, .012, .014), .5, .4), None, 4)
    def lens(): t = P.NT('rider.lens'); w = t('LayerWeight', 'Facing', None, Blend=.35); c = t.ramp(w, [(0., (1., .42, .08)), (.6, (1., .60, .18)), (1., (1., .80, .45))]); return t.end(t('BsdfPrincipled', None, None, Base_Color=c, Metallic=1., Roughness=.12, Coat_Weight=1., Coat_Roughness=.04, Emission_Color=(1., .42, .08, 1), Emission_Strength=.55))
    put('rider.lens', [arc(.078, -.006, .046, .0215, .034)], [.01], .0034, P._mat('rider.lens', lens), None, 5)
    hf = union([(shell, .03)] + [(e, .04) for e in ear] + [(back, .04)]); slab = lambda Q: np.abs((Q - hc) @ hz - .002 - .10 * ((Q - hc) @ hy)) - .0165; lo, hi = bounds([shell, back]); V, F = surf(lambda Q: smax(smax(hf(Q) - .0045, slab(Q), .004), (Q - hc) @ hy - .082, .003), lo - .01, hi + .01, .0040, 2, .02); mesh('rider.strap', V, F, red, root)
    face = Chain([(*h(0, .034, -.030), .076, .068), (*h(0, .034, -.064), .072, .068), (*h(0, .020, -.098), .069, .068), (*(nek + up * .040), .072, .072), (*(nek - up * .02), .070, .070)], hx, 14, disp=_folds(.0040, 16., 3., (2, 2, 2))); put('rider.gaiter', [face], [.01], .0050, red, None, 5); root['head'] = tuple(map(float, hc)); return root
