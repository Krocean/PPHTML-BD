"""t02 (1장 → 2장): 등 안의 불이 꺼진다 → 첫 0의 뒤에서 빛이 차오른다 → 불의 말이 0의 구멍을 뚫고 렌즈로 뛰어든다 → 렌즈를 덮은 불꽃 올이 그대로 황금빛 카다이프가 되고, 카메라가 뒤로 쑥 빠지면 두쫀쿠의 단면이다. 부스러기가 터진다"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p01', Y + '/scenes/p02']
import film as FL, k26 as K, numpy as np, animals as A, cv2
DUR = 2.56; HIT = 1.14                                               # HIT: 불꽃이 렌즈를 덮는 순간
CUES = [(.0, 'ink', .3), (.02, 'rush', .5), (.20, 'ignite', .6), (.50, 'ignite', 1.), (.54, 'rush', .7), (.96, 'rush', 1.), (HIT, 'hit', 1.), (HIT + .14, 'crowd', .3)]
# ---------------------------------------------------------------- 나가는 쪽
SC_ = .80                                                          # 0 의 구멍을 지나도록 조금 작게
def where(t):
    """말의 가운데: 뒤쪽 어둠에서 와서 구멍을 뚫고, 잠깐 느려졌다가(눈이 마주친다) 렌즈를 덮친다"""
    import p01 as P; T = [0., .18, .38, .54, .70, .90, 1.04, 1.14, 1.26]; Yy = [24, 19, 9.5, .6, -8.0, -13.5, -20., -27.5, -38.]; Zz = [1.0, 1.0, 1.7, 2.35, 2.75, 2.2, 1.2, .1, -1.2]; Xx = [P.CX0, P.CX0, P.CX0, P.CX0, -4.3, -3.8, -3.2, -2.6, -2.0]; from scipy.interpolate import PchipInterpolator as I
    return np.array([float(I(T, q)(min(t, 1.26))) for q in (Xx, Yy, Zz)])
def leap(t):
    a, b = where(t - .01), where(t + .01); d = b - a; d /= np.linalg.norm(d); yaw = .62 * FL.ease(t, .42, .78) * (1 - .55 * FL.ease(t, .98, 1.16)); cy, sy = np.cos(yaw), np.sin(yaw); d = np.array([d[0] * cy - d[1] * sy, d[0] * sy + d[1] * cy, d[2]]); side = np.cross([0, 0, 1.], d); side /= np.linalg.norm(side); up = np.cross(d, side); M = np.stack([d, side, up], 1); c = where(t); s = 4.3 * SC_
    return lambda v: ((np.asarray(v, float) - [0, 0, .95]) * s) @ M.T + c + [0, 0, .95 * s * .55]
def out_pose(S, t):
    import p01 as P; on = FL.ease(t, .14, .44, 2.); ph = float(np.interp(t, [0, .26, .54, .90, 1.26], [.0, .10, .34, .52, .74])); S['F'].burn(front=9., heat=on * (1 + .5 * FL.ease(t, .6, HIT - .05)), eye=on); S['born'] = 0.; S['u'] = .25
    S['F'].pose(ph, leap(t), t, 2., gait='leap', wind=(-1.25, 0, .10), fast=S.get('fast', False)); c = leap(t)(np.array([[0, 0, .95]]))[0]; S['hl'].location = c + [0, 1.2, .6]; S['hl'].data.energy = S['e'] * on * 1.25; S['at'] = c; S['on'] = on
    dim = 1 - float(FL.ease(t, 0., .30)); P.glow(S, wall=P.REST['wall'] * dim, lamp=1 + (P.REST['lamp'] - 1) * dim, dusk=P.REST['dusk'] * dim)      # 쉬는 때의 벽빛은 말이 돌아서는 사이에 사그라든다
    k = FL.rush(t, .30, HIT + .02, 2.2); m = P.CAM; K.camera(loc=tuple(FL.lerp(m['loc'], (-2.7, m['loc'][1] + 2.3, 3.0), k)), look=tuple(FL.lerp(m['look'], (-2.1, 0, 5.5), k)), lens=m['lens'] - 1.5 * k)
    f = lambda q: FL.rush(q, .02, .56, 3.); e = 2e-3; r, w = f(t), (f(t + e) - f(t - e)) / 2 / e; h = P.hands(0.); S['hands'] = [(h[i][0] - 360 * n * r, -360 * n * w, *h[i][2:]) for i, n in ((0, 1.), (1, 6.), (2, 8.))]; S['dial'] = float((1 + 1.6 * np.exp(-((t - .50) / .045) ** 2)) * (1 - FL.ease(t, .50, .60)))      # 딸깍: 시계가 거꾸로 돈다. 1월로
def out_build(S):
    import p01 as P; S['e'] = S['hl'].data.energy; V, F = P.paper_horses(0.); S['cut'] = K.mesh('cut', V, F, S['pm'])
def out_post(S, L, t):
    import p01 as P; rgb, z = P.dial(S, L, L['rgb'], S['hands'], S['dial']), L['z']; h, w = z.shape; k = w / 1280; c = S['at']; q, zc = K.px(c[None]); d0 = where(t + .01) - where(t - .01); r = np.random.default_rng(5); n = 1700; b = r.random(n) * (HIT - .08) + .16; a = t - b; ok = (a > 0) & (a < .55); r2 = r.random((n, 6)); b, a, r2 = b[ok], a[ok], r2[ok]
    X = np.array([where(q) for q in b]) if len(b) else np.zeros((0, 3))
    if len(b):
        V = np.stack([(r2[:, 3] - .5) * 9, -12 * r2[:, 4], 5.5 * (r2[:, 5] - .35)], 1); X = X + np.stack([(r2[:, 0] - .5) * 2.6, (r2[:, 1] - .5) * 2., (r2[:, 2] - .5) * 3.4 + 1.6], 1) + V * a[:, None]; br = (1 - a / .55) ** 1.3 * (.4 + 2 * r2[:, 0] ** 3) * 24 * S['on']; rgb = K.sparks(rgb.copy(), z, X, .012 + .024 * r2[:, 1] ** 3, K.fire(a / .55) * br[:, None], vel=V, shutter=1 / 50)
    if .50 < t < 1.1:                                                # 말이 시계를 뚫는 순간: 바늘이 불티로 흩어진다
        r = np.random.default_rng(8); n = 900; q3 = r.random((n, 6)); an = q3[:, 0] * 6.283; ra = 2.6 * np.sqrt(q3[:, 1]); V = np.stack([np.cos(an) * (3 + 11 * q3[:, 2]), -4 - 15 * q3[:, 3], np.sin(an) * (3 + 11 * q3[:, 2])], 1); a = t - .50; X = np.stack([P.CX0 + ra * np.cos(an), np.full(n, -1.5), P.R + ra * np.sin(an)], 1) + V * ((1 - np.exp(-2.4 * a)) / 2.4) + np.array([0, 0, -3.]) * a * a; li = .25 + .4 * q3[:, 4]; u = np.clip(a / li, 0, 1); br = (1 - u) ** 1.4 * (.5 + 2.4 * q3[:, 5] ** 3) * 22; ok = u < 1
        if ok.any(): rgb = K.sparks(rgb.copy(), z, X[ok], .012 + .022 * q3[ok, 4], K.fire(u[ok]) * br[ok, None], vel=V[ok] * np.exp(-2.4 * a), shutter=1 / 50)
    if zc[0] > .5:
        M = np.where((rgb.max(2) > 2.)[..., None], np.minimum(rgb, 9.), 0.).astype(np.float32); rgb = rgb + K.rays(np.minimum(M, 4.), q[0], .55, .75) * S['on'] + K.blur(M, 46 * k) * .024 * np.array((1, .5, .2), np.float32)
    return K.haze(rgb, z, 420., (.020 * S['on'], .0085 * S['on'], .0030))
# ---------------------------------------------------------------- 들어오는 쪽
def axis():
    import p02 as B; x, y, _ = B.spot('A'); z = B.EYE - (B.CIRCLE[1] - B.HOR) / B.F * y; a = np.radians(B.SPOT['A'][2]); return np.array([x, y, z]), np.array([-np.sin(a), -np.cos(a), 0.])
def in_pose(S, t):
    import p02 as B; c, n = axis(); u = t - HIT; e = c + n * 3.3; W = [(-.12, dict(loc=e + n * .55, look=c, lens=40, roll=-.5)), (.10, dict(loc=e + n * 1.6, look=c, lens=34, roll=-.32)), (.38, dict(loc=e + n * 9.5 + [0, 0, -.6], look=c + [-.3, 0, -.3], lens=27, roll=-.1)), (.80, dict(loc=(3.2, 8.6, 6.4), look=(6.8, 38, 9.4), lens=24.6))]; cm = B.CAM
    K.camera(**FL.fly(W + [(DUR - HIT, dict(loc=cm['loc'], look=cm['look'], lens=cm['lens'], shift=cm['shift']))], u)); K.move(S['bits_'], crumb(S, max(u, 0.)))
def in_build(S):
    """렌즈 앞으로 터지는 부스러기: 한 덩어리 그물(점 수가 늘 같다)"""
    import quick; quick.quick(S)                                                       # 같은 그림을 다섯~열세 배 빠르게(견줌: look/cost10.jpg)
    r = np.random.default_rng(11); n = 620; c, nn = axis(); t = np.array([[1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1], [0, 0, 1.5], [0, 0, -1.4]], float); F0 = np.array([[0, 1, 4], [1, 2, 4], [2, 0, 4], [0, 3, 1], [1, 3, 5], [2, 1, 5], [3, 2, 5], [0, 2, 3]]); ang = r.random(n) * 6.283; ra = 10.5 * np.sqrt(r.random(n)); e1 = np.cross(nn, [0, 0, 1.]); S['cr'] = dict(p=c + nn * 1.2 + e1 * (ra * np.cos(ang))[:, None] + np.array([0, 0, 1.]) * (ra * np.sin(ang))[:, None], v=nn * (6 + 24 * r.random(n) ** 1.6)[:, None] + e1 * (r.normal(0, 3.2, n) + 5 * np.cos(ang) * ra / 10)[:, None] + np.array([0, 0, 1.]) * (r.normal(2.4, 2.6, n) + 4 * np.sin(ang) * ra / 10)[:, None], w=r.normal(0, 7, (n, 3)), s=.028 + .12 * r.random(n) ** 3.2, sh=t[None] * r.uniform(.5, 1.3, (n, 6, 3)))
    n_ = K.N('crumb'); rd = n_('Attribute', attribute_name='rnd').outputs['Fac']; col = n_.ramp(rd, (0., (.050, .021, .011)), (.22, (.085, .037, .019)), (.26, (.46, .235, .070)), (.70, (.21, .085, .020)), (.76, (.175, .165, .042)), (1., (.30, .275, .095))); m = n_.out(n_.bsdf(Base_Color=col, Roughness=.7, Emission_Color=col, Emission_Strength=.22)); S['bits_'] = K.mesh('bits_', crumb(S, 0.), (F0[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), m, smooth=False, attrs=dict(rnd=np.repeat(r.random(n), 6)))
def crumb(S, u):
    q = S['cr']; a = q['w'] * u; n = len(a); c, s = np.cos(a), np.sin(a); Z = np.zeros(n); I = np.ones(n); Rx = np.stack([I, Z, Z, Z, c[:, 0], -s[:, 0], Z, s[:, 0], c[:, 0]], 1).reshape(n, 3, 3); Rz = np.stack([c[:, 2], -s[:, 2], Z, s[:, 2], c[:, 2], Z, Z, Z, I], 1).reshape(n, 3, 3); g = np.exp(-.9 * u); x = q['p'] + q['v'] * ((1 - g) / .9) + np.array([0, 0, -9.8]) * (u * u * .42); return (np.einsum('nij,nkj->nki', Rz @ Rx, q['sh']) * (q['s'] * min(u / .05, 1.))[:, None, None] + x[:, None]).reshape(-1, 3)
F_ = 1 / 60; TO = 67 * F_                                              # TO: 렌즈를 덮은 말의 몸이 달군 올로 바뀌는 한 장. 이 앞뒤는 사이를 잇지 않고 모든 장을 그린다(69번째 장에서 말은 이미 카메라 뒤에 있다: 열쇠 사이를 이으면 네모난 테두리와 맨숫자가 비친다)
def heat(L, k):
    """달군 쇠: 틈은 검붉고 몸은 짙은 주황, 모서리와 빛 받은 데만 노랗게 희다. k 1 → 0 으로 식으며 제 빛깔이 된다"""
    if k <= .003: return L
    l = np.maximum(L @ np.array([.30, .60, .10], np.float32), 0.) / .95; e = np.abs(l - K.blur(l, .011 * L.shape[1])); s = np.minimum(.62 * l ** 1.9 + 2.6 * np.maximum(e - .05, 0.), 6.); f = np.stack([2.5 * s ** .95, .60 * s ** 1.6, .055 * s ** 2.5], -1).astype(np.float32); return L * (1 - k) + f * k
def calm(L, top):
    """젖은 크림에 맺힌 점 같은 햇빛이 달군 빛깔 속에서 흰 구멍으로 번지지 않게 누른다"""
    return L * np.minimum(1., top / np.maximum(L.max(2, keepdims=True), 1e-3)).astype(np.float32)
def rush(L, s, c=(.40, .42), n=12):
    """빨려 드는 순간의 번짐: 말이 뛰어오는 가운데에서 바깥으로"""
    h, w = L.shape[:2]; o = np.zeros_like(L)
    for j in range(n): M = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), 0, 1 + s * j / (n - 1)); o += cv2.warpAffine(L, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o / n
def cover(L, t):
    """렌즈를 덮는 동안: 타 버린 흰빛이 되지 않게 어둡히고, 바깥으로 번진다"""
    v = min(max((t - 63 * F_) / (3 * F_), 0.), 1.)
    if v <= 0: return L
    L = rush(L, .16 * v); g = 1 - .70 * v; m = np.maximum(L @ np.array([.30, .60, .10], np.float32), 1e-4)[..., None]; return L * g * np.clip(m * g / .42, .05, 3.) ** (.55 * v)
def mix(t, G):
    o, i = G.get('leap') or G.get('out'), G.get('hit') or G.get('in'); u = max(t - TO, 0.); a = cover(o['rgb'], t) if o else None; b = heat(calm(i['rgb'], 2.6 + 60. * min(max((u - .10) / .5, 0.), 1.) ** 2), float(np.exp(-(u / .15) ** 1.5))) if i else None; w = min(max((t - TO) / F_ * .5 + .5, 0.), 1.); L = b if a is None or w >= 1 else a if b is None or w <= 0 else a * (1 - w) + b * w
    h, w_ = L.shape[:2]; y, x = np.mgrid[:h, :w_].astype(np.float32); r = np.hypot((x / w_ - .5) * 1.78, y / h - .5); q = float(np.exp(-(min(t - TO, 0) / .030) ** 2 - (u / .045) ** 2))                  # 부딪히는 한순간의 불빛
    return (L * (1 + .30 * q) + np.array([2.2, .55, .06], np.float32) * (.22 * q * np.exp(-(r / .7) ** 2))[..., None]).astype(np.float32)
LOOKT = (TO - .02, TO + .30); _o = dict(scene='p01', pose=out_pose, build=out_build, post=out_post); _i = dict(scene='p02', pose=in_pose, build=in_build)
SHOTS = {'out': dict(_o, t=(0, 61 * F_), key=24, blur=.6), 'leap': dict(_o, t=(61 * F_, 68 * F_), key=60, blur=.35), 'hit': dict(_i, t=(66 * F_, 77 * F_), key=60, blur=.5), 'in': dict(_i, t=(77 * F_, DUR), key=20, blur=.6)}
if __name__ == '__main__': FL.main(globals())
