"""bye: 13장의 마지막 영화에서 '나'가 떠나는 불의 말에게 손을 흔든다(안녕, 2026).
  build(S)     S['me'](people.me(page=13)) 곁에 움직이는 외투·왼소매·왼손을 따로 만든다. 처음 한 번만 굽고 assets/cache 에서 꺼낸다(여러 프로그램이 함께 써도 된다)
  pose(S, t)   그 순간의 몸짓. 그물은 점 수가 그대로이고 자리만 옮긴다(한 번에 0.1초 안쪽)
쉬는 때(t <= T[0], t >= T[-1])에는 본디의 몸만 보이고 여기서 만든 것은 숨는다. 그래서 첫 그림과 7초 뒤의 그림은 바다 판과 같다. 끄려면 ON = False"""
import math, hashlib, inspect, numpy as np, bpy, people as P, k26 as K
from mathutils import Matrix
from scipy.interpolate import CubicSpline, PchipInterpolator
ON = True
T = (2.10, 2.72, 4.75, 5.95, 6.08, 6.90)                          # 들기 시작, 다 올림, 말이 뛴다(손이 멎는다), 가장 높은 때, 내리기 시작, 본디 자세
HZ, SWING = 1.3, 22.                                              # 1초에 흔드는 번수, 팔꿈치 위의 흔들림(도)
GLOW = 60.                                                       # 지나가는 말의 불빛이 '나'의 가장자리에만 도는 세기(0 = 없음). 까만 바다 앞에서 손짓이 보이게
NU, NV = 96, 150
mj = lambda x: (lambda x: x * x * x * (10 - 15 * x + 6 * x * x))(min(max(float(x), 0.), 1.))                     # 사람 팔의 빠르기(처음과 끝이 부드럽다)
sm = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1)); go = lambda x: .5 * mj(x) + .5 * float(sm(x))                     # go: 조금 더 고르게(무거운 소매를 드는 빠르기)
_n = P._n; A3 = lambda *v: np.array(v, float)
def signals(t):
    """그 순간의 크기들. up 위팔, fo 아래팔(조금 늦게 따라온다), sw 흔들림(도), hand 손목이 끌리는 각, leap 말을 따라 올라감"""
    up = go((t - T[0]) / .58) - go((t - T[4]) / .76); fo = go((t - T[0] - .06) / .68) - go((t - T[4] - .02) / .78)
    amp = SWING * mj((t - 2.46) / .34) * (1 - .42 * min(max((t - 2.8) / 1.7, 0), 1)) * (1 - mj((t - 4.22) / .58)); w = 2 * math.pi * HZ; q = t - 2.60
    leap = mj((t - T[2]) / .95) - mj((t - T[4]) / .80)
    return dict(up=up, fo=fo, sw=amp * math.sin(w * q), late=amp * 1.30 * math.sin(w * (q - .075)), lead=amp / SWING * math.sin(w * (q + .06)), leap=leap)
def path(keys, s):
    """방향 셋(쉼, 중간, 다 올림)을 잇는 매끈한 길"""
    k = np.array([_n(v) for v in keys]); a = (1 - s) * (1 - 2 * s) * k[0] + 4 * s * (1 - s) * k[1] + s * (2 * s - 1) * k[2]; return _n(a)
def torso(q, t, S):
    """윗몸: 왼팔을 들면 무게가 오른발로 조금 옮아가고, 말이 뛰면 가슴이 따라 올라간다. (3x3, 축, 위로)"""
    C = P._rot('y', 1.9 * q['up'] + .55 * q['lead'] - .6 * q['leap']) @ P._rot('x', 1.0 * q['up'] + 2.2 * q['leap']); return C, A3(-.046, 0, .95), .006 * q['up'] + .020 * q['leap']
def gaze(t, k=None):
    """고개: 수평선을 달리는 말을 눈으로 좇는다(도). 왼쪽 -, 오른쪽 +. k = 1 이면 말이 있는 쪽 그대로"""
    x = 528 - 152. * (T[2] - t) if t < T[2] else 528 + 112. * min((t - T[2]) / (T[3] - T[2]), 1); return float(np.clip(math.degrees(math.atan((x - 404) / 1244.)), -13, 11)) * (mj((t - T[0]) / .7) - mj((t - T[4]) / .8) if k is None else k)
def arm(q, C, pv, rise):
    """왼팔의 뼈: 어깨, 팔꿈치, 손목, 방향들"""
    J = P._pose('stand'); S, E, W = J['Sl'], J['El'], J['Wl']; u0, f0 = _n(E - S), _n(W - E); a = math.radians(33. - 3.5 * q['leap'] + 2.4 * q['lead']); f = math.radians(7. - 4. * q['leap'] + q['sw']); h = math.radians(8. - 5. * q['leap'] + q['late'])
    u = path((u0, (-.92, -.06, -.06), (-math.sin(a), .12, math.cos(a))), q['up']); v = path((f0, (-.30, .78, .42), (-math.sin(f), .12, math.cos(f))), q['fo']); d = path(((.62, .02, -.78), (-.30, .70, .60), (-math.sin(h), .05, math.cos(h))), q['fo'])
    lift = float(sm((u[2] + .83) / 1.65)); S1 = C @ (S - pv) + pv + [0, 0, rise] + lift * A3(.014, -.006, .046) + q['leap'] * A3(.004, 0, .012); E1 = S1 + u * P.UA; W1 = E1 + v * P.FA; n = path((np.cross(u0, f0), (.046, .41, -.91), (.03, 1., -.10)), q['fo']); return dict(S=S1, E=E1, W=W1, u=u, v=v, d=d, n=n, lift=lift)
def nodes(S0, S, E, W, d): return np.array([S0, S, (S + E) / 2, E, E * .45 + W * .55, W - d * .045, W - d * .012, W + d * .012])
RAD = np.array([(.074, .078), (.0790, .0815), (.0785, .0790), (.0750, .0755), (.0700, .0700), (.0610, .0610), (.0465, .0465), (.0445, .0445)])
class Sleeve:
    """왼소매: 관 하나. 마디마다의 자리(몇째 뼈마디의 몇 할)는 그대로 두고 뼈를 따라 굽힌다"""
    def __init__(s):
        J = P._pose('stand'); S, E, W = J['Sl'], J['El'], J['Wl']; s.S, s.off = S, J['Rs'] @ A3(.05, 0, 0); N = nodes(S + s.off, S, E, W, _n(W - E)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(N, axis=0), axis=1))]; v = np.linspace(0, L[-1], NV); s.k = np.minimum(np.searchsorted(L, v, 'right') - 1, len(L) - 2); s.f = (v - L[s.k]) / (L[s.k + 1] - L[s.k]); s.v = v
        s.a, s.b = PchipInterpolator(L, RAD[:, 0])(v), PchipInterpolator(L, RAD[:, 1])(v); s.th = np.arange(NU) / NU * 2 * np.pi; s.n0 = _n(np.cross(E - S, W - S)); s.disp = np.zeros((NV, NU)); s.flare = np.zeros(NV); R0 = s.at(S, E, W, s.n0, _n(W - E), 0.); s.R0 = R0
        V, H = np.repeat(v, NU), np.tile(s.th, NV); H = np.where(H > np.pi, H - 2 * np.pi, H); r = np.repeat((s.a + s.b) / 2, NU); q = np.stack([np.cos(H) * r, np.sin(H) * r, V], -1); X = R0[:NU * NV]; D = P._quilt(.086, .0100, .02, .0055, end=None)(V, H, X, q) + .0065 * np.exp(-(np.linalg.norm(X - E, axis=1) / .10) ** 2) * P.noise(q, (3., 3., 16.), (1, 7, 2)); s.disp = D.reshape(NV, NU)
        k = (V + .0045 * P.noise(X, 3.2, (1, 2, 3)) + .02) / .086; x = k - np.floor(k); s.Q = (q + [3.1, 1.7, 0]).astype('f4'); s.S_ = np.clip(np.minimum(x, 1 - x) * .086 / .030, 0, 1).astype('f4'); s.Q = np.r_[s.Q, s.Q[-1:]]; s.S_ = np.r_[s.S_, 1.]; s.F = np.r_[P.grid_faces(NU, NV), np.stack([np.arange(NU) + NU * (NV - 1), (np.arange(NU) + 1) % NU + NU * (NV - 1), np.full(NU, NU * NV), np.full(NU, NU * NV)], 1)[:, :4]]
        s.R0 = s.at(S, E, W, s.n0, _n(W - E), 0.)
    def at(s, S, E, W, n, d, lift):
        N = nodes(S + s.off * (1 - lift) + A3(.050, .0, -.060) * lift, S, E, W, d); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(N, axis=0), axis=1))]; f = CubicSpline(L, N, bc_type='natural'); x = L[s.k] + s.f * (L[s.k + 1] - L[s.k]); c, t = f(x), f(x, 1); t /= np.linalg.norm(t, axis=1)[:, None]; X = n - (t @ n)[:, None] * t; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(t, X)
        w = .024 * lift * np.exp(-((s.v - .06) / .11) ** 2); a, b = (s.a + w)[:, None] + s.disp, (s.b + w)[:, None] + s.disp; V = c[:, None] + (a * np.cos(s.th))[..., None] * X[:, None] + (b * np.sin(s.th))[..., None] * Y[:, None]; return np.r_[V.reshape(-1, 3), c[-1:]]
def hand():
    """왼손 장갑: 손목 = 원점, 손끝 = +z, 손바닥 = +y, 엄지 = +x. 손가락은 조금 벌린다"""
    Z, Y_, X = A3(0, 0, 1), A3(0, 1, 0), A3(1, 0, 0); c = P.Chain; L = [(c([(0, 0, -.045, .036, .032), (0, 0, .012, .037, .028), (0, -.003, .064, .045, .021), (0, -.002, .094, .043, .018)], X, 8), .012)]
    for i, (x, l, a) in enumerate(((.034, .078, 13.), (.0115, .090, 4.), (-.0115, .084, -5.), (-.034, .066, -15.))):
        b = A3(x, 0, .088); e = A3(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); L.append((c([(*(b + e * l * k + Y_ * .012 * k * k), .0128 - .0018 * k, .0122 - .0018 * k) for k in (0., .5, 1.)], X, 7), .006))
    L.append((c([(.030, 0, .026, .0160, .0150), (.057, .006, .052, .0145, .0135), (.074, .010, .086, .0122, .0116)], Y_, 6), .012)); return P.union(L), P.bounds([q for q, _ in L], -.03)
def coat():
    """왼팔을 뗀 긴 패딩(본디 외투와 같은 칸에서 재므로 왼쪽 어깨와 옆구리 말고는 같은 그물이다)"""
    J = P._pose('stand'); f, lo, hi, ch = P._coat(J); cav = dict(zip(f.__code__.co_freevars, [c.cell_contents for c in f.__closure__]))['cav']; body, _, right = ch; u = P.union([(body, .03), (right, .026)]); v, F = P._surf(lambda q: P.smax(u(q), -cav.field(q), .018), lo, hi, .0062); return (v, F, *P._attrs(v, [body, right]))
def build(S):
    me = S['me']; ob = {}; tag = hashlib.md5(''.join(inspect.getsource(f) for f in (hand, coat)).encode()).hexdigest()[:10]
    with P._Store('_me', 'bye', (tag, repr(P.POSE['stand']))):
        v, F, Q, s = P._memo(coat); hv, hf = P._memo(lambda: (lambda g: P._surf(g[0], *g[1], .0036, 2, .015))(hand()))
    ob['coat'] = P.mesh('bye.coat', v, F, P.m_coat(), me, dict(quilt=Q, seam=s)); sl = Sleeve(); ob['sleeve'] = P.mesh('bye.sleeve', sl.R0, sl.F, P.m_coat(), me, dict(quilt=sl.Q, seam=sl.S_)); glove = next(o for o in me.children if o.name.startswith('me.glove')); ob['hand'] = P.mesh('bye.hand', hv, hf, glove.data.materials[0], me); [K.live(ob[k]) for k in ('coat', 'sleeve')]
    kids = [o for o in me.children if not o.name.startswith('bye.')]; mats = lambda o: [m.name for m in o.data.materials if m] if o.type in ('MESH', 'CURVES') else []; is_ = lambda o, *n: o.name.startswith(n)
    head = [o for o in kids if is_(o, 'me.beanie', 'me.head', 'me.hair') or is_(o, 'fuzz') and any('knit' in m for m in mats(o))]; neck = [o for o in kids if is_(o, 'me.scarf', 'me.fringe') or is_(o, 'fuzz') and any('scarf' in m for m in mats(o))]; old = [o for o in kids if is_(o, 'me.coat')]
    g = S['rim'].light_linking.receiver_collection if 'rim' in S and S['rim'].light_linking.receiver_collection else None; [g.objects.link(o) for o in ob.values() if g is not None and o.name not in g.objects]
    l = K.light('SUN', (0, 100, 8), (0, 0, 0), e=0., col=(1., .42, .13), size=3., name='bye.glow', cam=False); l.visible_glossy = False; l.hide_render = True
    if g is not None: l.light_linking.receiver_collection = l.light_linking.blocker_collection = g
    z, x = v[:, 2].astype(float), v[:, 0].astype(float); S['bye'] = dict(ob=ob, sl=sl, l=l, V=v.astype(float), head=head, neck=neck, old=old, w=sm((z - .95) / .40), r=sm((z - .40) / .75), px=sm((.03 - x) / .21), pz=.16 + .84 * sm((z - .48) / .85), side=np.exp(-((z - 1.21) / .13) ** 2), busy=False, rest=True); H = bpy.app.handlers; H.render_init.append(lambda *_: S['bye'].update(busy=True)); [h.append(lambda *_: S['bye'].update(busy=False)) for h in (H.render_complete, H.render_cancel)]; pose(S, 0.)
def _mat(R, p, up): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p + A3(0, 0, up) - R @ p; return M
def pose(S, t):
    if S.get('fast'): return                                     # 사이를 잇기만 할 때는 그리지 않는다
    B = S['bye']; rest = not ON or t <= T[0] or t >= T[-1]
    if not B['busy']:                                            # 옷은 그리는 순간에만 갈아입는다. 그림 한 장을 그리는 동안(busy)에는 앞뒤 순간의 자세만 불러 움직임을 재는데, 그때 숨은 그물은 움직임이 쓰레기 값으로 남는다
        B['rest'] = rest
        for o in B['ob'].values(): o.hide_render = rest
        for o in B['old']: o.hide_render = not rest
        B['l'].hide_render = rest or not GLOW
        if rest:
            for o in B['head'] + B['neck']: o.matrix_basis = Matrix()
    if rest and B['rest']: return
    q = signals(t); C, pv, rise = torso(q, t, S); a = arm(q, C, pv, rise); M = _mat(C, pv, rise); pn = A3(-.002, .036, 1.493); H = _mat(P._rot('z', -gaze(t)) @ P._rot('x', 1.5 * q['up'] + 10. * q['leap']), pn, 0.)
    x = math.radians(gaze(t, 1.)); B['l'].data.energy = GLOW * go((t - T[0] - .32) / .60) * (1 - mj((t - T[3]) / .35)); B['l'].location = A3(math.sin(x) * 3.2, math.cos(x), .50) * 100; K.aim(B['l'], (0, 0, 0))                    # 말이 왼쪽에서 오른쪽으로 지나면 빛도 왼팔에서 오른쪽 어깨로 옮아간다
    for o in B['neck']: o.matrix_basis = Matrix(M.tolist())
    for o in B['head']: o.matrix_basis = Matrix((M @ H).tolist())
    V = B['V']; g = V + B['w'][:, None] * ((V - pv) @ (C - np.eye(3)).T); g[:, 2] += rise * B['r'] + (.046 * a['lift'] + .012 * q['leap']) * B['px'] * B['pz']; g[:, 0] += (.014 * B['pz'] ** 4 - .020 * B['side']) * a['lift'] * B['px']; K.move(B['ob']['coat'], g)
    K.move(B['ob']['sleeve'], B['sl'].at(a['S'], a['E'], a['W'], a['n'], a['v'], a['lift'])); d = a['d']; pn_ = path(((.88, -.30, .1), (.35, .35, -.85), (.06, 1., -.05)), q['fo']); pn_ = _n(pn_ - (pn_ @ d) * d); X = np.cross(pn_, d); k = .30 + .75 * mj(q['fo'] / .30); M = np.eye(4); M[:3, :3] = np.stack([X, pn_, d], 1) * k; M[:3, 3] = a['W'] + a['v'] * .004; B['ob']['hand'].matrix_basis = Matrix(M.tolist())
