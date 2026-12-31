"""갸루 인형: 크게 부푼 금발 고불머리, 꽃 핀, 짧은 주름치마, 헐렁한 양말, 긴 손톱의 큰 손 (c06-yaho, c07-para 가 같이 쓴다)"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, bpy
BLOND, SKIN, KNIT, SKIRT, PINK, SOCK = (1., .76, .28), (1., .57, .36), (1., .93, .82), (.12, .30, 1.), (1., .14, .38), (1., .98, .94)
class Gyaru(A.Actor):
    """A.Actor 에 양말, 짧은 주름치마, 가슴 리본, 꽃 핀을 더한 것. g.flare = 치마가 퍼지는 정도(0 보통, 1 활짝)"""
    flare = 0.; shake = (0., 0., 1.)                                                                                                # shake = 꽃 핀이 흔들리는 각(앞뒤, 위아래. 라디안)과 크기
    def __init__(s, h=1.62, **k):
        super().__init__('woman', **{**dict(h=h, wear='shirt skirt', hair='curly', skin=SKIN, top=KNIT, bottom=SKIRT, shoes=(.42, .18, .09), hair_col=BLOND, scarf=PINK, bag=PINK, name='gyaru', glow=.10), **k}); n = np.cumsum([0] + [len(q[0]) for q in s.parts]); s.fl = slice(n[s.fi[0]], n[s.fi[1]]); s.fl0 = s.V0[s.fl].copy(); s.fp = s.fl0.mean(0) + np.array([.022, 0, -.018])
    def _cloth(s):
        w = s.wear; s.wear = w - {'skirt'}; super()._cloth(); s.wear = w; s.gown([(.585, .074, .055), (.552, .092, .068), (.51, .118, .092), (.46, .142, .118), (.418, .158, .135), (.408, .157, .134)], 'bottom', fold=.10, n=48); g = s.soft[-1][1]; s.sk = (g, g['a'].copy(), g['b'].copy()); LS = A.LS
        for c in 'rl':                                                                                                              # 헐렁한 양말: 발목에서 넓게 뭉치고 주름이 겹겹이 진다
            u = np.linspace(0, 1, 34); r = np.interp(u, [0, .06, .5, .9, 1.], [.040, .049, .061, .074, .060]) * (1 + .085 * np.sin(u * 2 * np.pi * 5.5 + 1)); C = np.zeros((34, 3)); C[:, 2] = -.030 - u * (LS + .012 - .030); s.add((A._rings(C, r, r, 18), A._faces(34, 18)), f'sh.{c}', 'white')
        for x in (1, -1): V, F = A.ball((0, 0, 0), (.036, .014, .024), 14, 9); V[:, 2] *= .45 + .9 * np.abs(V[:, 0]) / .036; s.add((V @ A.ry(A.rad(14 * x)).T + (x * .034, .074, .058), F), 'che', 'scarf')
        s.add(A.ball((0, .080, .058), (.012, .012, .013), 10, 7), 'che', 'scarf')
        for x in (1, -1): V, F = A.limb(.052, ((0, .010), (1, .016)), sy=.5); s.add((V @ A.ry(A.rad(-16 * x)).T + (x * .008, .078, .052), F), 'che', 'scarf')
    def _hair(s, kind):
        super()._hair(kind); e = s.e
        if kind == 'curly':
            for x in (1, -1):                                                                                                        # 귀 뒤에서 옆으로 퍼지는 굵은 고불머리 두 갈래씩 더
                s.tail('hea', (x * .070 * e, .020 * e, .085 * e), .33, ((0, .030), (.3, .046), (.8, .044), (1, .016)), 'hair', back=.35, side=x * 1.5, n=12, m=20, bump=.26); s.tail('hea', (x * .052 * e, -.045 * e, .10 * e), .34, ((0, .034), (.3, .050), (.8, .046), (1, .018)), 'hair', back=.6, side=x * 1.0, n=12, m=20, bump=.26)
            c = np.array([-.078, .038, .135]) * e                                                                                    # 꽃 핀(화면 오른쪽 귀 위)
            n0 = len(s.parts)
            for i in range(5): a = i / 5 * 2 * math.pi + .3; s.add(A.ball(c + np.array([-.012, .030 * math.cos(a) * .5 + .008, 0]) + np.array([math.cos(a) * -.018, .004, math.sin(a) * .026]) * 1.1, (.0165, .013, .0165), 10, 7), 'hea', 'bag')
            s.add(A.ball(c + np.array([-.016, .020, 0]), (.010, .010, .010), 10, 7), 'hea', 'gold'); s.fi = (n0, len(s.parts))
    def _apply(s):
        if hasattr(s, 'fl0'): s.V0[s.fl] = (s.fl0 - s.fp) @ (A.rz(s.shake[0]) @ A.ry(s.shake[1])).T * s.shake[2] + s.fp
        g, a, b = s.sk; u = np.clip((g['z'][0] - g['z']) / (g['z'][0] - g['z'][-1]), 0, 1) ** 1.2; g['a'], g['b'] = a * (1 + s.flare * 1.0 * u), b * (1 + s.flare * 1.1 * u); return super()._apply()
A._HK['gyaru'] = (((23, 3, 3, 2), (-21, 3, 3, 2), (-2, 84, 100, 60), (-5, 86, 100, 60)), A._HK['gyaru'][1])                              # 두 손가락을 더 벌린다(멀리서도 V 로 보이게)
class Big:
    """긴 손톱을 단 큰 손 하나. 소매는 인형의 팔에 이어진다"""
    def __init__(s, side='r', size=.30, arm=.07, kind='gyaru'):
        s.h = A.Hand(kind, side=side, size=size, skin=SKIN, sleeve=KNIT, cuff=(1., .97, .90), arm=arm, name='big' + side, glow=.14); m = P.clay('nail', PINK, .25, .35)
        for i in range(2): p = s.h.L[i][0]; d = A._n(p[3] - p[2]); V, F = A.ball((0, 0, 0), (.036, .020, .058), 12, 9); o = K.mesh(f'nail{side}{i}', V @ A._frame(d, (0, 1, 0)).T + p[3] + d * .030 + np.array([0, .026, 0]), F, m); o.data.vertices.foreach_get('co', q := np.empty(len(V) * 3, np.float32)); q = q.reshape(-1, 3) * (s.h.g, 1, 1); o.data.vertices.foreach_set('co', q.astype(np.float32).ravel()); o.parent = s.h.o; s.nails = getattr(s, 'nails', []) + [o]
    def show(s, on): [setattr(o, 'hide_render', not on) for o in [s.h.o] + s.nails]
class Sleeve:
    """어깨에서 큰 손까지 렌즈 쪽으로 굵어지는 팔(과장된 원근). 인형의 팔이 닿을 만큼 가까우면 숨는다"""
    def __init__(s, name, col=KNIT, m=12, n=18):
        s.m, s.n = m, n; C = np.zeros((m, 3)); C[:, 2] = -np.arange(m); s.o = K.mesh(name, A._rings(C, .05, .05, n), A._faces(m, n), P.clay(name, col, .6, .10))
    def set(s, a, c, big, r0=.050, r1=.060):
        S = a.p[A.BI['ua.' + c]].copy(); w = big.h.get('wrist'); d = A._n(big.h.R @ np.array([0, 0, 1.])); W = w + d * .012; L = np.linalg.norm(W - S); on = L > .27 * a.h; s.o.hide_render = not on
        if not on: return
        u = np.linspace(0, 1, s.m)[:, None]; mid = (S + W) / 2 + np.array([0, 0, .03]); C = S * (1 - u) ** 2 + 2 * mid * u * (1 - u) + W * u ** 2; T = np.gradient(C, axis=0); X = np.array([A._frame(-x, (0, 0, 1.))[:, 0] for x in T]); Z = -T / np.linalg.norm(T, axis=1, keepdims=True); K.move(s.o, A._rings(C, (r0 + (r1 - r0) * u[:, 0]) * (1 + .05 * np.sin(u[:, 0] * 30)), (r0 + (r1 - r0) * u[:, 0]) * (1 + .05 * np.sin(u[:, 0] * 30)), s.n, X, np.cross(Z, X)).astype(np.float32))
def grab(a, c, big, back=.0):
    """인형의 손목을 큰 손의 손목에 붙인다"""
    w = big.h.get('wrist'); d = A._n(big.h.R @ np.array([0, 0, 1.])); return a.hand(c, w - d * back * a.h, grip='fist')
