"""넘김 3→4: 빛의 고리에 흰 보름달이 차오르고, 그 달이 월식으로 붉어진다. 카메라가 원통의 축으로 떠올라 빨려 들며 시계 방향으로 한 바퀴 돌고, 고리의 주황빛이 하얗게 달아오르며 달의 무늬가 테두리부터 스며 찬다.
달이 다 차는 순간 테두리에서 빛의 물결이 바깥으로 밀려 나가며 눈 벽을 쓸어 내고 밤이 열린다. 날아오른 눈가루는 달의 둘레를 시계 방향으로 돌다가 저마다 제 응원봉 자리로 내려앉아 불이 된다(앞에서 뒤로).
그 사이 광화문이 달 앞으로 돌아 올라와 서고, 도착 전 1초 사이에 지구 그림자가 왼쪽부터 달을 먹어 붉게 물들인다(3월 3일 정월대보름 월식). 달과 하늘은 두 장면 위에 한 번만 그린다(mix)."""
import sys, os, math; _H = os.path.dirname(os.path.abspath(__file__)); Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p04', Y + '/scenes/p03', _H]
import film as FL, k26 as K, numpy as np, cv2, moon, alpha, p03, p04, people, bpy
from scipy.interpolate import CubicHermiteSpline
DUR = 2.6; MM = 1280 / 36.; HEAD0 = p03.HEAD
CUES = [(0., 'snow', .5), (.12, 'rush', .7), (.50, 'dive', 1.), (.74, 'ignite', .6), (.90, 'hit', .8), (1.15, 'shimmer', .5), (1.55, 'rush', .4), (1.72, 'crowd', .9), (1.95, 'shimmer', .5)]
def spl(keys, t):
    """열쇠 (초, 값들) 을 매끈하게 잇는다. 처음과 끝은 속도 0"""
    X = np.array([k[0] for k in keys], float); V = np.array([np.atleast_1d(k[1]) for k in keys], float); D = np.zeros_like(V)
    for i in range(1, len(X) - 1): a, b = (V[i] - V[i - 1]) / (X[i] - X[i - 1]), (V[i + 1] - V[i]) / (X[i + 1] - X[i]); D[i] = (a * (X[i + 1] - X[i]) + b * (X[i] - X[i - 1])) / (X[i + 1] - X[i - 1])
    v = CubicHermiteSpline(X, V, D)(min(max(t, X[0]), X[-1])); return v if len(v) > 1 else float(v[0])
mixc = lambda a, b, u: np.array(a, 'f4') * (1 - u) + np.array(b, 'f4') * u
# ---------------------------------------------------------------- 두 장면이 함께 쓰는 길
circle = lambda t: spl([(0, p03.CIRCLE), (.50, (648, 354, 320)), (1.00, (692, 352, 348)), (1.45, (766, 334, 336)), (2.00, (838, 303, 278)), (DUR, p04.CIRCLE)], t)      # 원의 화면 자리 (x, y, 반지름 px)
turn = lambda t: 2 * math.pi * spl([(0, 0.), (.40, .055), (.80, .270), (1.15, .560), (1.60, .855), (2.05, .975), (2.40, .999), (DUR, 1.)], t)                          # 화면이 시계 방향으로 돈 각
lens3 = lambda t: spl([(0, 24.), (.55, 20.), (1.05, 16.5), (1.6, 16.)], t)
lens4 = lambda t: spl([(.7, 33.), (1.3, 34.5), (1.9, 38.6), (DUR, 40.)], t)
wave = lambda t: .90 + 1.75 * FL.ease(t, .87, 1.17, 1.25)                                     # 달의 테두리에서 바깥으로 밀려 나가는 빛의 물결 (원의 반지름 단위). 지나간 자리는 밤이 된다
EC0, EC1 = 1.40, 2.52                                                                        # 월식이 시작되고 끝나는 때
def shadow(t):
    """지구 그림자의 가운데(달 반지름 단위, 화면의 오른쪽·위 +): 왼쪽에서 들어와 오른쪽 아래의 쉬는 자리로"""
    return spl([(EC0, (-3.98, .62)), (1.72, (-2.98, .46)), (2.06, (-1.50, .06)), (EC1, p04.ECL)], t)
red = lambda t: FL.ease(t, 1.62, 2.40, 1.6)                                                  # 달빛이 은빛에서 핏빛으로 넘어간 정도
def rot(v, a): x, y = v; c, s = math.cos(a), math.sin(a); return np.array([x * c - y * s, x * s + y * c])                   # 화면(y 아래)에서 시계 방향으로 a
def view(loc, lens, off, t):
    """앞(+y)을 보는 카메라. off = 돌기 전, 렌즈의 가운데에서 원의 가운데까지 (px). 원의 가운데가 circle(t) 에 오고 그 둘레로 화면이 turn(t) 만큼 돈다"""
    c = circle(t); a = turn(t); p = c[:2] - rot(off, a); return K.camera(tuple(loc), tuple(np.asarray(loc, float) + [0, 10, 0]), lens=lens, shift=((640 - p[0]) / 1280, (p[1] - 360) / 1280), roll=a, clip=(.05, 20000))
def grain(S, rest, less):
    """쉬는 그림과 맞닿는 열쇠만 제 표본으로, 빠르게 도는 열쇠는 less 배로 그린다(1600px 에서 16과 9를 견줘 차이가 보이지 않았다)"""
    c = K.SC().cycles; S.setdefault('spp', c.samples); n = S['spp'] if rest or S['spp'] < 16 else max(8, round(S['spp'] * less))
    if c.samples != n: c.samples = n
# ---------------------------------------------------------------- 3장: 축으로 떠올라 빨려 든다
def out_cam(t):
    f = lens3(t) * MM; D = f * p03.R / circle(t)[2]; z = p03.EYE * (1 - FL.ease(t, 0, .78, 1.7)); view((0, p03.YT - D, z), lens3(t), (0, z * f / D), t); return D
def out_build(S): S['e0'] = {k: S[k].data.energy for k in ('flood0', 'flood1', 'deep', 'sky', 'rim', 'word', 'deck0', 'deck1') if k in S}; n = S['ring'].active_material.node_tree.nodes; S['rn'] = next(q for q in n if q.type == 'EMISSION'), next(q for q in n if q.type == 'MATH')
def out_pose(S, t):
    grain(S, t < .13, .56)
    p03.HEAD = h = HEAD0 - 2.2 * FL.ease(t, 0, 1.5, 1.5)                                  # 선수는 제 고리를 따라 계속 달린다
    S['D'] = out_cam(t); S['head'] = h; p03.draw_ring(S, h); p03.ride(S, h); u = FL.ease(t, .22, .95, 1.7); [setattr(S[k].data, 'energy', e * (1 - .80 * u)) for k, e in S['e0'].items()]; e, m = S['rn']; e.inputs['Color'].default_value = (*mixc((1., .33, .07), (1., .86, .70), u), 1); m.inputs[1].default_value = 21. * (1 + 1.5 * u)
def polar(t, w, h): x, y, r = circle(t); Yy, X = np.mgrid[0:h, 0:w].astype('f4') * (1280 / w); X, Yy = X - x, Yy - y; return np.hypot(X, Yy) / r, np.arctan2(Yy, X) - turn(t)
front = lambda t: 1.07 - 1.50 * FL.ease(t, .20, .98, 1.35)                                     # 달이 스며든 끝의 반지름
def soak(t, w, h):
    """달이 스며 찬 정도(테두리에서 안으로), 스며드는 끝에서의 거리(반지름=1, 달 쪽이 +), 가운데로 빨려 드는 가는 결(0..1). 결은 시계 방향으로 휘며 안으로 모인다"""
    q, a = polar(t, w, h); A = a - 1.25 * (1 - q) - 1.1 * t; P = np.stack([np.cos(A), np.sin(A), q * .8 + t * .9], -1); low = people.noise(P, (.55, .55, .5), (2, 1, 0)); P2 = np.stack([np.cos(A + .25 * low), np.sin(A + .25 * low), q * 1.3 + t * 1.6], -1); fil = .45 * people.noise(P2, (5., 5., .9), (1, 3, 2)) + .75 * people.noise(P2, (13., 13., 1.4), (4, 1, 1)) + .75 * people.noise(P2, (31., 31., 2.2), (0, 2, 5))
    k = FL.ease(t, .20, .40); As = a - 2.1 * (1 - q) - 1.4 * t; arm = np.cos(As - .6) * .055 + np.cos(2 * As + 1.) * .050 + np.cos(3 * As + 2.4) * .022; d = q - front(t) - (arm * FL.ease(t, .24, .52) + .024 * low + .0085 * fil) * k; u = np.clip(d / .075 + .45, 0, 1); return (u * u * (3 - 2 * u) if t > .2 else 0 * q), d, np.clip(.5 + .33 * fil, 0, 1)
warm = lambda t: mixc((1., .56, .22), (1., .90, .74), FL.ease(t, .24, .58))                       # 스며드는 빛: 고리의 주황에서 달의 흰빛으로
def rim(t, q):
    """하얗게 달아오른 고리의 빛 (h, w, 3). 달이 차기 시작하면 3장의 고리를 이어받고, 월식 전에 사그라든다"""
    r = circle(t)[2]; d = np.abs(q - 1) * r; k = (1 - FL.ease(t, 1.0, 1.95, 1.5)) * (.45 * FL.ease(t, .30, .55) + .55 * FL.ease(t, .62, .92)); return ((np.exp(-(d / 2.6) ** 1.5) * 1.5 + np.exp(-d / 17) * .16) * k)[..., None] * mixc((1., .42, .12), (1., .92, .80), FL.ease(t, .30, .85))
def core(t, q, fil):
    """빨려 드는 끝, 가운데의 눈부심"""
    fil = .5 + (fil - .5) * np.clip(q / .30, 0, 1)
    return FL.ease(t, .32, .66, 1.5) * (1 - FL.ease(t, .70, .88, 1.3)) * (np.exp(-(q / .27) ** 1.35) * 4.8 * (.32 + 1.6 * fil ** 1.9) + np.exp(-(q / .10) ** 1.6) * 5.)
def drawn(t, w, h):
    """스며드는 끝에서 떨어져 나와 가운데로 빨려 드는 불티 (빛, h x w x 3)"""
    o = np.zeros((h, w, 3), 'f4'); g = np.random.default_rng(12); n = 1500; tb = g.uniform(.24, .80, n); life = g.uniform(.13, .30, n); s = (t - tb) / life; k = (s > 0) & (s < 1)
    if not k.any(): return o
    f0 = np.array([front(x) for x in tb]); ph = g.uniform(0, 6.283, n); far = g.uniform(.22, .62, n); br = (g.pareto(1.8, n).clip(0, 7) + .35) * (f0 > .10); x, y, r = circle(t); kk = w / 1280
    def rad(s): return np.maximum(f0 - far * s ** 1.6, .01)
    def at(s): z = rad(s); b = ph + 1.25 * (1 - z) + 1.1 * t + turn(t); return x + r * z * np.cos(b), y + r * z * np.sin(b)
    e = .9 / 60 / life; a, b = at(np.clip(s - e, 0, 1)), at(np.clip(s + e, 0, 1)); v = np.sin(np.pi * np.clip(s, 0, 1)) ** .8 * br * 6.5 * np.clip((rad(np.clip(s, 0, 1)) - .03) / .12, 0, 1); c = warm(t)[None] * v[:, None]; one = np.ones(k.sum(), 'f4'); q = lambda v: np.ascontiguousarray(v[k] * kk, 'f4')
    K._streak(o, np.full((h, w), 9., 'f4'), q(a[0]), q(a[1]), one, q(b[0]), q(b[1]), one, one * max(1.0 * kk, .62), np.ascontiguousarray(c[k] * kk * kk, 'f4'), .1); return o
def out_post(S, L, t):
    rgb = p03.post(S, L, t); h, w = L['z'].shape; q, a = polar(t, w, h); u = FL.ease(t, .22, .95, 1.7); k = np.exp(-((q - 1) / .11) ** 2)[..., None]; rgb = rgb * (1 - k * u) + rgb.max(2, keepdims=True) * np.array([1.02, .93, .80], 'f4') * k * u; rgb = rgb * (1 + 1.1 * math.exp(-((t - .13) / .075) ** 2) * k)                      # 누르자마자 고리가 한 번 타오른다
    g = np.random.default_rng(3); n = 1500; al = FL.ease(t, 0, .35, 1.4) * (1 - FL.ease(t, .9, 1.25)); r = np.sqrt(g.uniform(.04, 1, n)) * 6.7; th = g.uniform(0, 6.283, n); c = np.array(K.SC().camera.location); y0 = (g.uniform(0, 34, n) - 15 * t) % 34 + c[1] + .8; P = np.stack([r * np.cos(th), y0, r * np.sin(th)], 1); V = np.tile([0, -(16 + 20 * FL.ease(t, .1, 1.)), 0.], (n, 1))         # 스쳐 가는 눈가루
    if al > .01: K.sparks(rgb, L['z'], P, .010, (mixc((.62, .80, 1.), (1., .90, .76), u) * (g.pareto(1.6, n).clip(0, 9) * .55 * al)[:, None]).astype('f4'), vel=V, shutter=1 / 40, soft=.4)
    m, d, fil = soak(t, w, h); c = K.px(np.array(S['rider'].matrix_world.translation)[None])[0][0]; x, y, r = circle(t); Yy, X = np.mgrid[0:h, 0:w].astype('f4') * (1280 / w); by = np.hypot(X - c[0], Yy - c[1]) < .30 * r; e = K.px((np.array(S['me'].matrix_world.translation) + [0, 0, .9])[None])[0][0]; me = np.hypot(X - e[0], Yy - e[1]) < .22 * r; D = S['D']; zw = D / np.maximum(q, 1); me &= L['z'] < zw * .985; far = cv2.GaussianBlur(((L['z'] > np.where(by, D + 1.7, D * 1.03)) | (~by & ~me)).astype('f4'), (0, 0), .70 * max(w / 1600, .5)); edge = np.clip((1 - q) * r * w / 1280 + .5, 0, 1); deep = edge * far; free = (1 - edge) * (1 - cv2.GaussianBlur((me | (by & (L['z'] < D + 1.7) & (np.abs(L['z'] - zw) > .015 * D))).astype('f4'), (0, 0), .70 * max(w / 1600, .5))); m = m * deep                   # 고리보다 앞에 있는 것(선수, '나')만 달 앞에 남는다(눈둑의 작은 덩이는 함께 삼킨다)
    hot = np.maximum(rgb - .22, 0) * (np.exp(-((1 - q) / .10) ** 2) * m)[..., None]; S['A'] = 1 - m; i = np.maximum(-d, 0); k = FL.ease(t, .20, .38) * (1 - FL.ease(t, .86, .98)); lit = (np.exp(-(i / .020) ** 2) * 1.9 + np.exp(-i / .050) * .85 * (.55 + .9 * fil) + np.exp(-i / .14) * .20 * (.22 + 1.9 * fil ** 2.6) + np.exp(-i / .5) * (.010 + .46 * FL.ease(t, .36, .70, 1.7) * (.22 + 2.1 * fil ** 2.6))) * k + core(t, q, fil)          # 달빛이 안으로 번지며 빨려 든다
    return rgb * (1 - m[..., None]) + hot + (lit * (1 - m) * deep)[..., None] * warm(t) + drawn(t, w, h) * deep[..., None] + rim(t, q) * free[..., None]
# ---------------------------------------------------------------- 4장: 돌아 내려와 선다
OFF4 = np.array([(p04.CIRCLE[0] - 640) / p04.F, (p04.CIRCLE[1] - p04.HOR) / p04.F])
def loc4(t): return p04.CAM + spl([(.7, (0., -7., 27.)), (1.05, (0., -6., 21.)), (1.45, (0., -3.8, 9.)), (1.9, (0., -1.0, 1.7)), (DUR, (0., 0., 0.))], t)
def in_cam(t): view(loc4(t), lens4(t), OFF4 * lens4(t) * MM, t)
lit4 = lambda t: 12 + 150 * FL.ease(t, 1.50, 2.40, 1.35)                                      # 응원봉이 켜진 데까지의 거리 (m, 카메라에서)
def glow4(P):
    """응원봉(P)이 앞에서 뒤로 물결치며 켜진다"""
    r = np.hypot(P[:, 0] - p04.CX, P[:, 1] - p04.CY)
    def glow(t): d = lit4(t) - r; return .015 + .985 * np.clip(d / 9, 0, 1) + 3.2 * np.exp(-((d - 3) / 6) ** 2) * (1 - FL.ease(t, 2.14, 2.46))
    return glow
def in_build(S): S['glow'] = glow4(S['lights'][0]); S['sea0'] = S['sea'].data.energy; S['ml'] = [(S[k], S[k].data.energy, np.array(S[k].data.color)) for k in ('moonlight', 'rim')]
def in_pose(S, t):
    grain(S, t > 1.9, .62)
    p04.pose(S, 0.); S['sea'].data.energy = S['sea0'] * (.10 + .90 * FL.ease(t, 1.55, 2.34, 1.4)); in_cam(t) if t < DUR - 1e-6 else None                              # 응원봉이 켜지는 만큼 성벽도 밝아진다
    for o, e, c in S['ml']: u = red(t); o.data.energy = e * (1 + 1.5 * (1 - u)); o.data.color = tuple(np.array([.72, .84, 1.]) * (1 - u) + c * u)
def in_post(S, L, t):
    k = 1 - FL.ease(t, 1.55, 1.98)                                                            # 카메라가 높은 동안에는 성벽 뒤의 빈 땅과 산이 드러난다: 밤으로 덮는다
    if k > 0: y = L['z'] + K.SC().camera.location.y; e = 1 - k * np.clip((y - 9) / 6, 0, 1) * (L['a'] > .01); L = dict(L, a=L['a'] * e, rgb=L['rgb'] * e[..., None])
    F, S['A'] = p04.fore(S, L, t); return F
SHOTS = alpha.use({'out': dict(scene='p03', t=(0., 1.20), pose=out_pose, build=out_build, post=out_post, cut=lambda S, L, t: S['A'], key=24), 'in': dict(scene='p04', t=(.84, DUR), pose=in_pose, build=in_build, post=in_post, cut=lambda S, L, t: S['A'], key=18)})
LOOKT = (.55, 1.15)
# ---------------------------------------------------------------- 달과 하늘, 그리고 겹치기
def seat(C, r_, t):
    """달의 테두리가 circle(t) 에 꼭 맞도록 가운데와 반지름을 맞춘다(렌즈 가장자리에서는 공이 조금 늘어나 보인다)"""
    c = circle(t); o = np.array(K.SC().camera.matrix_world)[:3, 3]; M = np.array(K.SC().camera.matrix_world)[:3, :3]; f = K.SC().camera.data.lens * MM; pp = np.array([640 - K.SC().camera.data.shift_x * 1280, 360 + K.SC().camera.data.shift_y * 1280]); p = np.array(c[:2], float); g = r_; a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for _ in range(6):
        d = M @ np.array([(p[0] - pp[0]) / f, -(p[1] - pp[1]) / f, -1.]); d /= np.linalg.norm(d); C = o + d * p04.DM; e = np.cross(d, [0, 0, 1.]); e /= np.linalg.norm(e); u = np.cross(e, d); s = g / p04.DM; L = o + d * p04.DM * (1 - s * s) + (np.cos(a)[:, None] * e + np.sin(a)[:, None] * u) * g * math.sqrt(1 - s * s); x, y, r, _e = K.circle_fit(K.px(L)[0]); p = p + c[:2] - [x, y]; g *= c[2] / r
    return C, g
def back(t, w, h):
    """밤하늘과, 고리 안에 스며 차오르는 흰 보름달. 1.5초부터 왼쪽에서 그림자가 들어온다"""
    x, y, r = circle(t); a = turn(t); f4 = lens4(t) * MM; D = np.array([OFF4[0], 1., -OFF4[1]]); C = D / np.linalg.norm(D) * p04.DM; K.camera(tuple(p04.CAM), tuple(p04.CAM + [0, 10, 0]), lens=p04.LENS, shift=(0, (p04.HOR - 360) / 1280), clip=(.1, 20000)); p04._fit(); C = p04.MC; R_ = moon.facing(C, tilt=p04.TILT)
    view(p04.CAM, lens4(t), OFF4 * f4, t); q = K.px(np.asarray(C)[None])[0][0]; dd = np.linalg.norm(np.asarray(C) - p04.CAM); rho = math.asin(p04.MR / dd); R = dd * math.sin(math.atan(math.tan(rho) * r * p04.F / (p04.CIRCLE[2] * f4))) if t < DUR - 1e-6 else p04.MR; C, R = seat(C, R, t) if t < DUR - 1e-6 else (C, R); E = tuple(shadow(t)); hot = 1 - FL.ease(t, .62, 1.30, 1.5); rd = red(t)
    M, ma = moon.disc(w, h, C, R, R_, eclipse=E, mix=0., gain=2.0, ss=2 if w > 700 else 3, dmax=1.0035 + .0965 * FL.ease(t, 2.3, 2.5)); p = np.array([640 - K.SC().camera.data.shift_x * 1280, 360 + K.SC().camera.data.shift_y * 1280]); Yy, X = np.mgrid[0:h, 0:w].astype('f4') * (720 / max(h - 1, 1)); Yr = -(X - p[0]) * math.sin(a) + (Yy - p[1]) * math.cos(a); g = np.clip((p04.HOR + Yr * p04.F / f4 - 230) / 270, 0, 1)[..., None] ** 2.2; sky = mixc((.0011, .0016, .0032), (.0016, .0009, .0012), rd) + mixc((.0085, .0125, .0230), (.030, .0095, .0062), rd) * g
    m, d, fil = soak(t, w, h); M = M * (1 + .55 * hot * np.array([1., .84, .66], 'f4')) * (.45 + .55 * np.clip(d / .34, 0, 1))[..., None] if t < 1.4 else M; o = p04.veil(sky, g, M, ma)
    dp = np.maximum(d, 0); ember = (np.exp(-(dp / .026) ** 2) * 1.9 + np.exp(-dp / .06) * .85 * (.5 + fil) + np.exp(-dp / .20) * .30)[..., None] * warm(t) * (ma[..., None] * FL.ease(t, .20, .42) * (1 - FL.ease(t, .84, 1.06))) + (core(t, polar(t, w, h)[0], fil) * FL.ease(t, .56, .70))[..., None] * warm(t)          # 갓 스며든 자리는 달아올라 있다
    q_, _ = polar(t, w, h); halo = np.exp(-np.maximum(q_ - 1, 0) * r / 60) * (q_ > 1) * .050 * FL.ease(t, .85, 1.2) * (1 - rd); return o, ma, m, ember, (rim(t, q_) + halo[..., None] * np.array([.80, .90, 1.], 'f4')).astype('f4')
def swirl(o, t, w, h):
    """원의 가운데를 축으로 도는 움직임의 흐림"""
    e = 1 / 120.; a0, a1 = circle(max(t - e, 0)), circle(min(t + e, DUR)); dt = min(t + e, DUR) - max(t - e, 0); v = (a1 - a0) / dt / 60; om = (turn(min(t + e, DUR)) - turn(max(t - e, 0))) / dt / 60; x, y, r = circle(t); k = w / 1280; Yy, X = np.mgrid[0:h, 0:w].astype('f4') / k; X, Yy = X - x, Yy - y; V = np.stack([v[0] + v[2] / r * X - om * Yy, v[1] + v[2] / r * Yy + om * X], -1) * k
    return FL.T.smear(o.astype('f4'), V.astype('f4'), .55) if np.abs(V).max() > 1.2 else o
_LS = []
def sticks():
    """눈가루가 내려앉을 응원봉: 자리(월드), 빛깔, 불이 켜지는 때. 쉬는 화면에 보이는 것 가운데서 고른다"""
    if not _LS:
        P, c, _, _, w = p04._lights(p04.people_mesh(p04.crowd_points())[2]); g = np.random.default_rng(21); c0 = K.SC().camera; keep = c0.matrix_world.copy(), c0.data.lens, c0.data.shift_x, c0.data.shift_y; view(p04.CAM, p04.LENS, OFF4 * p04.F, DUR); q = K.px(P)[0]; c0.matrix_world, c0.data.lens, c0.data.shift_x, c0.data.shift_y = keep; bpy.context.view_layer.update()
        ok = (q[:, 0] > -40) & (q[:, 0] < 1320) & (q[:, 1] < 760); p = c.max(1) ** .6 * ok; i = g.choice(len(P), 5000, replace=False, p=p / p.sum()); r = np.hypot(P[i, 0] - p04.CX, P[i, 1] - p04.CY); tt = np.linspace(1.5, 2.4, 181); T = np.interp(r - 2, [lit4(x) for x in tt], tt); col = (c + w)[i]; _LS.append((P[i], col / col.max(1, keepdims=True), T))
    return _LS[0]
def flock(t, w, h):
    """물결에 날아오른 눈가루: 달의 둘레를 시계 방향으로 돌다가 저마다 제 응원봉 자리로 내려앉는다. 하늘에 남은 고운 가루는 함께 돌다 스러진다 (빛)"""
    o = np.zeros((h, w, 3), 'f4')
    if not .87 < t < 2.36: return o
    in_cam(t); P, col, T = sticks(); n = len(P); g = np.random.default_rng(5); x, y, r = circle(t); kk = w / 1280; q = K.px(P)[0] - [x, y]; qL = np.hypot(*q.T) / r; aL = (np.arctan2(q[:, 1], q[:, 0]) - turn(t) + math.pi / 2) % (2 * math.pi) - math.pi / 2          # 응원봉 자리(달을 축으로)
    ts = np.linspace(.87, 1.17, 61); ws = [wave(v) for v in ts]; born = lambda q: np.interp(q, ws, ts)
    q0 = 1.02 + g.beta(1.15, 1.9, n) * 1.55; tb = born(q0); D = g.uniform(1.4, 5.6, n); pw = np.interp(D, [1.4, 3., 5.6], [1.6, 1.35, 1.]); out = g.uniform(.05, .34, n); big = np.exp(g.normal(0, .46, n)); br = g.pareto(1.7, n).clip(0, 9) + .30; wob = g.uniform(0, 6.28, n)
    def fly(t): s = np.clip((t - tb) / (T - tb), 0, 1); z = q0 + out * (1 - np.exp(-np.maximum(t - tb, 0) / .09)) + .03 * np.sin(wob + 5 * t); e = s * s * s * (s * (6 * s - 15) + 10); return z * (1 - e) + qL * e, aL - D * (1 - s) ** pw
    m = 2800; g2 = np.random.default_rng(9); q1 = 1.03 + g2.beta(1.1, 1.7, m) * 1.7; a1 = g2.uniform(-3.9, .5, m); t1 = born(q1); o1 = g2.uniform(.04, .30, m); b1 = np.exp(g2.normal(-.25, .5, m)); v1 = g2.pareto(1.6, m).clip(0, 8) + .22; f1 = g2.uniform(1.62, 2.12, m); dr = g2.uniform(.25, .95, m)
    def hang(t): d = np.maximum(t - t1, 0); return q1 + o1 * (1 - np.exp(-d / .10)) - .05 * d, a1 + dr * (1 - np.exp(-d / .5))
    e = .5 * .55 / 60; lay = lambda v, on: np.ascontiguousarray(v[on], 'f4')
    def draw(at, on, c, big):
        if not on.any(): return
        X, Yy = [], []
        for u in (-e, e): v = min(max(t + u, 0), DUR); z, b = at(t + u); c_ = circle(v); b = b + turn(v); X.append(c_[0] + c_[2] * z * np.cos(b)); Yy.append(c_[1] + c_[2] * z * np.sin(b))
        one = np.ones(on.sum(), 'f4'); K._streak(o, np.full((h, w), 9., 'f4'), lay(X[0] * kk, on), lay(Yy[0] * kk, on), one, lay(X[1] * kk, on), lay(Yy[1] * kk, on), one, lay(np.maximum(.78 * big * kk, .58), on), lay(c * kk * kk * 1.15, on), .1)
    dark = 1 - red(t); near = lambda z: 1.1 + 3.4 * np.exp(-np.maximum(z - 1, 0) / .75) * dark
    s = np.clip((t - tb) / (T - tb), 0, 1); a = np.clip((t - tb) / .035, 0, 1) * np.clip((T + .05 - t) / .05, 0, 1); u = np.clip((s - .30) / .45, 0, 1)[:, None]; c = np.array([.80, .90, 1.]) * (1 - u) + col * u; draw(fly, (t > tb) & (t < T + .05), c * (br * a * near(fly(t)[0]) * (1 + 2.2 * np.clip((s - .8) / .2, 0, 1)))[:, None], big)
    a = np.clip((t - t1) / .035, 0, 1) * np.clip((f1 - t) / .30, 0, 1); u = FL.ease(t, 1.2, 1.7); c = np.array([.80, .90, 1.]) * (1 - u) + np.array([.74, .62, 1.]) * u; draw(hang, a > 0, c[None] * (v1 * a * .75 * near(hang(t)[0]))[:, None], b1); return o
def mix(t, G):
    h, w = next(iter(G.values()))['a'].shape if G else (270, 480); o, ma, m, ember, ring = back(t, w, h); O, I = G.get('out'), G.get('in'); b = swirl(o + ember, t, w, h) + ring; q, a = polar(t, w, h)          # 고리는 문 뒤에 있다
    if I is None or t <= .87: v = 0.; F = 0.
    else:
        F = wave(t); C = np.stack([np.cos(a + .35 * q), np.sin(a + .35 * q), q * .55 - t * 4.], -1); ray = .8 * people.noise(C, (5., 5., .5), (3, 3, 1)) + .8 * people.noise(C, (14., 14., .8), (6, 1, 2)) + .5 * people.noise(C, (33., 33., 1.2), (2, 7, 2)); puff = people.noise(np.stack([q * np.cos(a), q * np.sin(a), 0 * a + t * 1.5], -1), .9, (4, 4, 2)); e = F * (1 + .045 * ray + .02 * puff) - q; v = np.clip(e / .30 + .5, 0, 1)[..., None]; v = v * v * (3 - 2 * v)
    r4 = b if I is None else b * (1 - I['a'][..., None]) + I['rgb']; sp = flock(t, w, h)
    if O is None: return (r4 + sp).astype('f4')
    r3 = O['rgb'] + b * (1 - O['a'][..., None])
    if not F: return (r3 + sp).astype('f4')
    A = (1 - FL.ease(t, .93, 1.17, 1.2)) * FL.ease(t, .87, .91); R = np.clip(.5 + .42 * ray, 0, 2.2); bk = 1 / (1 + np.exp(-np.clip(e / .035, -30, 30))); fw = np.exp(-(e / .085) ** 2) * .85 * R ** 1.5 + bk * np.exp(-np.maximum(e, 0) / .34) * .20 * np.clip(.55 + .5 * puff + .5 * (R - .5), 0, 2) + (1 - bk) * np.exp(-np.maximum(-e, 0) / .16) * .26 * (.5 + .5 * R); lead = 1 + 1.1 * (1 - bk) * np.exp(-(np.minimum(e, 0) / .22) ** 2) * A          # 물결 앞의 눈이 먼저 환해진다
    return (r3 * lead[..., None] * (1 - v) + r4 * v + (fw * A * (q > .97))[..., None] * np.array([.86, .93, 1.], 'f4') + sp).astype('f4')
if __name__ == '__main__': FL.main(globals())
