"""6 → 7: 프로펠러가 점점 빨라져 금빛 원반으로 뭉개지고(카메라는 허브로 돌진), 그 원반이 그대로 도는 축구공이 되어 젖은 잔디에 내려앉는다.
도는 것은 그린 그림을 극좌표로 펴서 60fps 마다 정확히 돌리고 번지게 한다(열쇠 그림 사이의 회전이 너무 커서). 공의 무늬는 plate.npz(ball.paint)."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', Y26 + '/scenes/p06', Y26 + '/scenes/p07']
import film as FL, k26 as K, numpy as np, cv2, bpy, scipy.fft as SF
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
from mathutils import Quaternion, Vector
DUR = 2.4; TA, TB = .98, 1.24; TP = 1.08; TL = 1.62; T0 = .95                                                                     # 겹치는 때, 가장 가까운 때, 땅에 닿는 때, 떨어지기 시작
CUES = [(.05, 'rush', .7), (1.10, 'hit', .55), (1.18, 'crowd', .8), (TL, 'hit', 1.), (TL + .02, 'splash', .9), (1.99, 'splash', .3)]
F6, R6 = 810., 5.; F7, R7 = 1100., 11.; C6 = (860., 330., 270.); C7 = (396., 392., 272.); DC7 = F7 * R7 / C7[2]; DB7 = math.sqrt(DC7 ** 2 + R7 ** 2); ZB7 = R7 + .10; EYE7 = 4.
BALL = np.array([0, 0, ZB7]); CAMP = np.array([0, -math.sqrt(DB7 ** 2 - (ZB7 - EYE7) ** 2), EYE7]); FW = (BALL - CAMP) / DB7; RT = np.array([1., 0, 0]); UP = np.cross(RT, FW)
sm = lambda t, a, b: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(np.clip((t - a) / (b - a), 0, 1)); mixv = lambda a, b, u: a * (1 - u) + b * u
# ---------------------------------------------------------------- 회전 (도)
_T = np.arange(0, DUR + .2, .0005); W6 = 12. + 640. * np.clip(_T, 0, 1.3) + 2700. * np.clip(_T, 0, 1.3) ** 3.2; _TH = np.concatenate([[0], np.cumsum(W6)[:-1]]) * .0005; _WR = np.minimum(W6, 110.) * (1 - sm(_T, .20, .46)); _THR = np.concatenate([[0], np.cumsum(_WR)[:-1]]) * .0005
def om6(t): return float(np.interp(t, _T, W6))
def th6(t): return float(np.interp(t, _T, _TH))
def thr6(t): return float(np.interp(t, _T, _THR))                                                                                # 3D 로 정말 돌리는 몫
TS = 2.22; _W7 = np.where(_T < TL, 3300. * np.exp(-np.maximum(_T - TP, 0) / .62), 620. * np.exp(-(_T - TL) / .17)) * (1 - sm(_T, TS - .34, TS)); _P7 = -(np.cumsum(_W7[::-1])[::-1]) * .0005
def om7(t): return float(np.interp(t, _T, _W7))
def ph7(t): return float(np.interp(t, _T, _P7))                                                                                  # 쉬는 자세에서 남은 각(음수 → 0)
def shut(t): return mixv(.010, .027, sm(t, .35, .85)) if t < TP else mixv(.027, .011, sm(t, 1.25, 1.75))
# ---------------------------------------------------------------- 길
Z0 = 20.; G = 2 * Z0 / (TL - T0) ** 2; HB = 1.45; VB = math.sqrt(2 * G * HB); TB1 = 2 * VB / G; TL2 = TL + TB1; VB2 = VB * .33; TB2 = 2 * VB2 / G
def zb(t):
    """공의 높이(쉬는 자리에서)"""
    if t < T0: return Z0
    if t < TL: return Z0 * (1 - ((t - T0) / (TL - T0)) ** 2)
    if t < TL2: q = t - TL; return VB * q - G * q * q / 2
    if t < TL2 + TB2: q = t - TL2; return VB2 * q - G * q * q / 2
    return 0.
def squash(t): return sum(a * math.exp(-(t - s) / .045) * math.cos((t - s) * 34) * min((t - s) / .012, 1) for s, a in ((TL, .070), (TL2, .022)) if t >= s)
_fw = PchipInterpolator([.80, TP, 1.34, TL, 1.95, 2.30, 2.7], [19.5, 24.1, 13.5, 3.2, .55, 0, 0]); _up = PchipInterpolator([.80, 1.02, 1.12, 1.34, TL, 1.86, 2.18, 2.7], [Z0, Z0 * .985, Z0 * .93, Z0 * .66, Z0 * .185, Z0 * .035, 0, 0])
_ax = PchipInterpolator([.80, TP, TL, 2.1, 2.7], [668., 640., 446., 396., 396.]); _ay = PchipInterpolator([.80, TP, TL, 2.1, 2.7], [366., 372., 388., 392., 392.])
def cam7(t):
    up = float(_up(t)) - (.20 * math.exp(-(t - TL) / .075) * math.sin((t - TL) * 52) if t > TL else 0.); loc = CAMP + FW * float(_fw(t)) + np.array([0, 0, up]); return loc, float(_ax(t)), float(_ay(t))
def ball7(t): e = squash(t); return BALL + np.array([0, 0, zb(t) - R7 * e]), e
def c7(t):
    """들어오는 공의 화면 원"""
    loc, ax, ay = cam7(t); d = ball7(t)[0] - loc; q = d @ FW; return np.array([ax + F7 * (d @ RT) / q, ay - F7 * (d @ UP) / q, F7 * R7 / math.sqrt(max(d @ d - R7 ** 2, 1.))])
_k = [(0., *C6[:2], math.log(C6[2])), (.32, 846, 331, math.log(306)), (.64, 768, 346, math.log(430))]; _e = c7(TA); _d = (c7(TA + .01) - c7(TA - .01)) / .02; _k.append((TA, _e[0], _e[1], math.log(_e[2]))); _k = np.array(_k); _D = np.zeros((4, 3)); _D[3] = [_d[0], _d[1], _d[2] / _e[2]]
for i in (1, 2): a, b = (_k[i, 1:] - _k[i - 1, 1:]) / (_k[i, 0] - _k[i - 1, 0]), (_k[i + 1, 1:] - _k[i, 1:]) / (_k[i + 1, 0] - _k[i, 0]); _D[i] = (a * (_k[i + 1, 0] - _k[i, 0]) + b * (_k[i, 0] - _k[i - 1, 0])) / (_k[i + 1, 0] - _k[i - 1, 0])
_C = CubicHermiteSpline(_k[:, 0], _k[:, 1:], _D)
def c6(t):
    """나가는 날개 끝 원: 끝에서 공의 원과 똑같아진다"""
    if t >= TA: return c7(t)
    v = _C(t); return np.array([v[0], v[1], math.exp(v[2])])
# ---------------------------------------------------------------- 6장 쪽
def out_pose(S, t):
    P = S['page']; P.pose(S, t); S['spin'].rotation_euler[1] = math.radians(P.PHASE + thr6(t)); cx, cy, r = c6(t); u = sm(t, 0., .92); zh = P.AX[2]; xc, zc = P.CX * (1 - u), mixv(P.EYE, zh, u); d = F6 * R6 / r; K.camera(loc=(xc, P.YT - d, zc), look=(xc, 0., zc), lens=F6 / K.W * 36, shift=((K.W / 2 - (cx + xc * F6 / d)) / K.W, ((cy + (zh - zc) * F6 / d) - K.H / 2) / K.W))
def ringblur(P, wid, turn=0., step=0.):
    """극좌표 그림 P (반지름, 각, 층) 을 각으로 wid 도만큼 번지게 하고 turn 도만큼 시계 방향으로 돌린다. step(72): 똑같은 날개가 되풀이되는 각. 두 자리를 섞어 빛은 제자리에 있고 날개만 도는 것처럼 보인다"""
    n = P.shape[1]; k = np.arange(n // 2 + 1); a = np.radians(wid); r = np.exp(-1j * k * math.radians(turn))
    if step: v = float(np.clip((abs(turn) / step - .5) / .16 + .5, 0, 1)); r = r * (1 - v) + np.exp(-1j * k * math.radians(turn - math.copysign(step, turn))) * v
    H = (np.sinc(k * a * .62 / (2 * math.pi)) ** 2 * r).astype(np.complex64); return SF.irfft(SF.rfft(P, axis=1) * H[None, :, None], n=n, axis=1).astype(np.float32)
LOBES = ((222., 15., 1.25), (42., 15., 1.0), (128., 9., .55), (308., 9., .55), (84., 26., .30), (264., 26., .35))
def sheen(a, t, k=1.): return .72 + k * sum(g * np.exp(-(((a - c - 9 * t + 180) % 360 - 180) / s) ** 2) for c, s, g in LOBES)                # 도는 쇠의 부챗살 광택
def soften(I, m): return I * np.minimum(1., m / np.maximum(I.max(2, keepdims=True), 1e-6))                                           # 색을 지키며 밝기만 누른다
def refill(I, V):
    """V=0 인 자리(도는 날개 뒤)를 둘레의 색으로 부드럽게 메운다: 가까운 둘레부터 차츰 먼 둘레로"""
    h, w = V.shape; q = w / 1280; s = max(1, round(3 * q)); sz = (max(w // s, 8), max(h // s, 8)); v = cv2.resize(V, sz, interpolation=cv2.INTER_AREA); i = cv2.resize(soften(I, .62) * V[..., None], sz, interpolation=cv2.INTER_AREA); F = np.zeros_like(i); W = np.zeros_like(v)
    for g in (1.5, 3., 6., 12., 24., 48., 110.): b = cv2.GaussianBlur(i, (0, 0), sigmaX=g * 2.6, sigmaY=g * 1.); c = cv2.GaussianBlur(v, (0, 0), sigmaX=g * 2.6, sigmaY=g * 1.); t = np.clip(c / .16, 0, 1) * (1 - W); F += b / np.maximum(c, 1e-4)[..., None] * t[..., None]; W += t
    F = cv2.GaussianBlur(F / np.maximum(W, 1e-3)[..., None], (0, 0), 2.); F = cv2.resize(F, (w, h), interpolation=cv2.INTER_LINEAR); return I * V[..., None] + F * (1 - V[..., None])
def spun(I, X, az, m, psi, wid):
    """축 둘레의 돌림체(허브)를 점마다 정확히 돌리고 번지게 한다. X: 점마다의 월드 자리"""
    ys, xs = np.flatnonzero(m.max(1) > .01), np.flatnonzero(m.max(0) > .01); out = I.copy()
    if not len(ys): return out
    q = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; x, y, z = X[q][..., 0], X[q][..., 1], X[q][..., 2] - az; h, w = m.shape; n = int(np.clip(wid / 2.5, 3, 30)); acc = np.zeros(x.shape + (3,), np.float32); ws = np.zeros(x.shape, np.float32)
    for j in range(n): a = math.radians(-psi + ((j + .5) / n - .5) * wid); c, s = math.cos(a), math.sin(a); P2 = np.stack([x * c + z * s, y, -x * s + z * c + az], -1).reshape(-1, 3); p2, _ = K.px(P2); p2 = p2 * w / K.W - .5; u, v = p2[:, 0].reshape(x.shape).astype(np.float32), p2[:, 1].reshape(x.shape).astype(np.float32); g = cv2.remap(m, u, v, cv2.INTER_LINEAR) + 1e-4; acc += cv2.remap(I, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * g[..., None]; ws += g
    out[q] = acc / ws[..., None]; return out
TK = .86                                                                    # 여기까지는 날개 뒤의 배경을 따로 그려 둔다(그 뒤로는 원반 전체가 번져 있다)
def clean_build(S):
    """프로펠러를 카메라에만 안 보이게: 그림자와 비친 빛은 남는다. 돌아간 날개 뒤에서 드러나는 진짜 배경"""
    for o in S['spin'].children_recursive: o.visible_camera = False
def _back(t, shape):
    """먼저 그려 둔 'clean' 의 같은 장 (rgb, z). 없으면 None: 둘레의 색으로 메운다"""
    a = sys.argv
    if '--dir' not in a or t > TK - 1e-4: return None
    fps = float(a[a.index('--fps') + 1]) if '--fps' in a else 60. if '--final' in a else 30. if '--mid' in a else 15.; f = f"{a[len(a) - a[::-1].index('--dir')]}/fr/clean-{round(t * fps):05d}.npz"
    if not os.path.exists(f): return None
    d = np.load(f); return (d['rgb'].astype(np.float32), np.minimum(d['z'].astype(np.float32), 6e4)) if d['z'].shape == shape else None
def disc(S, rgb, z, t):
    """도는 날개: 그려진 날을 떼어 돌리고 번지게 한 뒤 다시 얹는다"""
    P = S['page']; psi, wid = th6(t) - thr6(t), om6(t) * shut(t)
    S['gold'] = S['sky'] = None                                                                                # 금빛을 지킬 자리(그 점의 빛 가운데 돌아 번진 날개에서 온 몫). 없으면 6장이 깊이로 스스로 찾는다
    if psi < .03: return rgb, z
    h, w = z.shape; q = w / K.W; c, d = K.px(np.array([[0, P.YT, P.AX[2]]])); cx, cy = c[0] * q; f = K.SC().camera.data.lens / 36 * w; Rp = f * R6 / d[0]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = xx + .5 - cx, yy + .5 - cy; ro = np.hypot(dx, dy); X = K.where(z); rad = np.hypot(X[..., 0], X[..., 2] - P.AX[2]); M = ((rad < 5.3) & (z < d[0] + 1.9) & (z > d[0] - 5.)).astype(np.float32); Mb = cv2.GaussianBlur(cv2.dilate(M, np.ones((3, 3), np.uint8), iterations=max(2, round(5 * q))), (0, 0), .8); M = cv2.GaussianBlur(M, (0, 0), .55)                 # Mb: 배경에서 뺄 자리(빛나는 가장자리까지)
    ck = _back(t, z.shape); bg = refill(rgb, 1 - Mb); Mk = Mb
    if ck: u = 1 - float(sm(t, .72, TK - .02)); bg = bg + (ck[0] - bg) * (Mb * u)[..., None]; z = np.where(Mb * u > .5, ck[1], z); Mk = Mb * (1 - u)
    fk = float(sm(t, .16, .85)); sk = cv2.GaussianBlur((z > 900).astype(np.float32), (0, 0), max((.6 + 15 * fk) * q, .5)); far = (np.clip((z - d[0] - 2.6) / 2.4, 0, 1) * (1 - Mk))[..., None]; far = cv2.GaussianBlur(far, (0, 0), max(4 * q, .8))[..., None] if fk > 0 else far; bg = bg * (1 - far * min(fk * 3, 1)) + cv2.GaussianBlur(bg, (0, 0), max((1.2 * min(fk * 6, 1) + 7.5 * fk) * q, .3 + .9 * min(fk * 6, 1))) * far * min(fk * 3, 1); zs = cv2.GaussianBlur(np.minimum(z, 300.).astype(np.float32), (0, 0), max((2. + 9 * fk) * q, 1.4)); zk = far[..., 0] * min(fk * 3, 1); kb = float(sm(wid, 3., 26.)); inn = np.clip((Rp * 1.12 - ro) / (Rp * .10), 0, 1)[..., None] * kb; bg = bg * (1 - inn) + cv2.GaussianBlur(soften(bg, .80), (0, 0), sigmaX=(3 + 17 * kb) * q, sigmaY=(2 + 8 * kb) * q) * inn; nr, nb = int(Rp * 1.30) + 3, 4096 if w > 1000 else 2048; a = np.arange(nb) * 2 * math.pi / nb; rr = np.arange(nr); mx = (cx - .5 + rr[:, None] * np.sin(a)[None]).astype(np.float32); my = (cy - .5 - rr[:, None] * np.cos(a)[None]).astype(np.float32); inside = ((mx > -1) & (mx < w) & (my > -1) & (my < h)).astype(np.float32); s = lambda I: cv2.remap(I, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    hub = ((rad < 1.03) & (z < d[0] + .6)).astype(np.float32); hub = cv2.GaussianBlur(hub, (0, 0), .55); hp = s(hub); A = s(M) * inside * (1 - hp); inside = inside * (1 - hp); lay = np.concatenate([s(rgb) * A[..., None], A[..., None], inside[..., None]], 2); turn = (psi + 36) % 72 - 36                                                       # 72도마다 같은 날개: 가까운 쪽으로만 돌린다
    B = ringblur(lay, max(wid, .2), turn, 72.); cov = np.clip(B[..., 4:5], .08, 1.) if wid > 40 else np.maximum(B[..., 4:5], .5); A2 = np.clip(B[..., 3:4] / cov, 0, 1); C2 = np.maximum(B[..., :3], 0) / cov
    k = float(sm(wid, 16., 62.)); C2 = C2 * (1 + k * (sheen(np.degrees(a)[None, :, None], t) - 1)) * (1 + .85 * float(sm(t, .62, 1.06))); O = np.concatenate([C2, A2], 2); O = np.concatenate([O, O[:, :2]], 1).astype(np.float32)
    an = (np.arctan2(dx, -dy) % (2 * math.pi)) * nb / (2 * math.pi); O = cv2.remap(O, an.astype(np.float32), ro.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * np.clip(nr - 2 - ro, 0, 1)[..., None]; k = float(np.clip(psi / 1.5, 0, 1)); new = bg * (1 - O[..., 3:]) + O[..., :3]; new = new * (1 - hub[..., None]) + spun(rgb, X, P.AX[2], hub, psi, wid) * hub[..., None]; out = rgb * (1 - k) + new * k; Y_ = np.array([.2126, .7152, .0722], np.float32); S['gold'] = np.clip(np.maximum(np.clip((O[..., :3] @ Y_) / np.maximum(out @ Y_, 1e-4), 0, 1), hub) * k + P.gilt(z) * (1 - k), 0, 1).astype(np.float32); S['sky'] = sk * (1 - S['gold']); zf = np.exp(np.log(np.maximum(z, .01)) * (1 - zk) + np.log(np.maximum(zs, .01)) * zk); kf = 1 - np.exp(-np.maximum(zf - 12, 0) / 150.); zn = d[0] + .4                    # 6장의 먼지(깊이로 짙어진다)는 날개에서 온 빛에는 끼지 않는다: 그만큼 깊이를 줄여 돌려준다(뚝 끊긴 테두리가 생기지 않게)
    return out.astype(np.float32), np.where(zf > zn, np.maximum(12 - 150. * np.log(np.maximum(1 - kf * (1 - S['gold']), 1e-5)), zn), zf).astype(np.float32)
_g = np.random.default_rng(70); _n = 760; _sw = dict(t=np.sort(.22 + .95 * _g.random(_n) ** .62), a=_g.uniform(0, 2 * math.pi, _n), r=_g.uniform(.80, 1.02, _n) * R6, y=_g.normal(0, .45, _n), v=_g.uniform(9, 24, _n), o=_g.uniform(1.5, 7, _n), l=_g.uniform(.16, .42, _n), s=np.exp(_g.normal(math.log(.012), .45, _n)), c=_g.random(_n))
def swirl(rgb, z, S, t):
    """날개 끝에서 흩어지는 물과 금빛 먼지"""
    q = _sw; age = t - q['t']; on = (age > 0) & (age < q['l'])
    if not on.any(): return rgb
    P = S['page']; a = q['a'][on]; g = age[on]; k = np.clip(om6(t) / 1500., .3, 1.4); R_ = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); T_ = np.stack([np.cos(a), 0 * a, -np.sin(a)], 1); V = T_ * (q['v'][on] * k)[:, None] + R_ * q['o'][on][:, None] + np.stack([0 * a, -1.2 + 0 * a, 0 * a], 1); X = np.array([0, P.YT, P.AX[2]]) + R_ * q['r'][on][:, None] + np.stack([0 * a, q['y'][on], 0 * a], 1) + V * g[:, None]; u = g / q['l'][on]; f = np.clip(u / .15, 0, 1) * (1 - u) ** 1.2; c = np.where(q['c'][on][:, None] < .7, [[1., .60, .24]], [[1., .86, .66]]) * (f * 34.)[:, None]; return K.sparks(rgb, z, X, q['s'][on], c, vel=V, shutter=.024)
def out_post(S, L, t):
    P = S['page']; rgb, z = disc(S, L['rgb'], L['z'], t); return swirl(P.post(S, {**L, 'rgb': rgb, 'z': z}, t), z, S, t)
# ---------------------------------------------------------------- 7장 쪽
NA, NB = 640, 4096; AMX = math.radians(97)
def plate():
    """공의 무늬를 보는 축(FW) 둘레의 극좌표로 펴 둔 그림 (축에서 잰 각, 시계 방향 각, rgb)"""
    f = os.path.join(HERE, 'plate3.npz')
    if not os.path.exists(f):
        import p07, ball; O = p07.ORI; al = (np.arange(NA) + .0) / NA * AMX; be = np.arange(NB) / NB * 2 * math.pi; N = (-FW * np.cos(al)[:, None, None] + np.sin(al)[:, None, None] * (RT * np.sin(be)[None, :, None] + UP * np.cos(be)[None, :, None])).reshape(-1, 3); d = N @ O; h, o, s, a = ball.relief(d); col, ro = ball.paint(d, o, s, a, N); np.savez(f + '.tmp.npz', c=np.clip(col, 0, 1).reshape(NA, NB, 3).astype(np.float16)); os.replace(f + '.tmp.npz', f)
    return np.load(f)['c'].astype(np.float32)
LIT = dict(key=1.43, front=.82, rim=1.0, amb=(.086, .092, .100), red=(.42, .030, .024), wet=1.75)                                           # 등불의 몫 (fit2.py 로 쉬는 그림과 견주었다)
def lam(x, w=.34): return np.where(x > w, x, np.where(x < -w, 0, (x + w) ** 2 / (4 * w)))                                                   # 그늘의 경계를 부드럽게(도는 공은 가죽의 굴곡이 뭉개져 경계가 번진다)
def shade(N, X, t):
    """젖은 공에 떨어지는 빛 (흰 물감일 때의 밝기), 물막의 되비침"""
    import p07; o = 0.; sp = 0.; V = np.array(K.SC().camera.location, np.float32) - X; V /= np.linalg.norm(V, axis=-1, keepdims=True); nv = np.clip((N * V).sum(-1), 0, 1); fr = .04 + .96 * (1 - nv) ** 5
    for p, e, c, k, ks in ((p07.KEY, p07.EK, (1., .95, .87), LIT['key'], 1.), (p07.FRONT, p07.EF, (1., .95, .88), LIT['front'], 1.), (np.array([-58., 34., 48.]), 300000., (.76, .87, 1.), LIT['rim'], 1.)):
        l = np.asarray(p, np.float32) - X; d2 = (l * l).sum(-1); l /= np.sqrt(d2)[..., None]; nl = lam((N * l).sum(-1)); E = e / (4 * math.pi * d2) / math.pi; H = l + V; H /= np.linalg.norm(H, axis=-1, keepdims=True); nh = np.clip((N * H).sum(-1), 0, 1); o = o + (E * nl * k)[..., None] * np.array(c, np.float32); sp = sp + (E * np.minimum(nl * 4, 1) * LIT['wet'] * .62 * (.05 + .95 * (1 - np.clip((l * H).sum(-1), 0, 1)) ** 5) * 11. * nh ** 150)[..., None] * np.array(c, np.float32)
    o = o + np.array(LIT['amb'], np.float32) * (.75 + .25 * N[..., 2:3]) + np.array(LIT['red'], np.float32) * np.clip(.30 + .70 * N[..., 1:2], 0, 1) * .5; return o, sp + (fr * .24)[..., None] * np.array([.34, .034, .030], np.float32) * np.clip(1.1 - np.abs(N[..., 2:3]), 0, 1)
def painted(t): return 1. - float(sm(t, 1.80, 2.03))
def split(o, on):
    """그물 o 에서 on(점마다 참)인 잎만 떼어 새 그물로 만든다(움직일 것만 따로 두어 기억을 아낀다). 돌려주는 것: 움직일 것, 가만히 있을 것"""
    m = o.data; n = len(m.vertices); v = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 4); at = {}
    for k in ('u', 'pt'): q = np.empty(n, np.float32); m.attributes[k].data.foreach_get('value', q); at[k] = q
    q = np.empty(n * 3, np.float32); m.attributes['col'].data.foreach_get('vector', q); at['col'] = q.reshape(-1, 3); k = on(v); r = []
    for s, g in (('.live', k[f].all(1)), ('.still', ~k[f].all(1))): u = np.unique(f[g]); ix = np.zeros(n, np.int32); ix[u] = np.arange(len(u)); r.append(K.mesh(o.name + s, v[u], ix[f[g]], m.materials[0], attrs={a: b[u] for a, b in at.items()}))
    bpy.data.objects.remove(o); bpy.data.meshes.remove(m); return r
TV = 1.66                                                                                                                         # 이때부터 진짜 공이 보인다(그 전에는 그린 공만)
_OVER = []; _smear = FL.T.smear
def smear_(rgb, *a, **k):
    """움직임 번짐은 바탕에만 먹이고, 그린 공과 물은 그 뒤에 얹는다"""
    r, al = _smear(rgb, *a, **k)
    while _OVER: r = _OVER.pop(0)(r)
    return r, al
FL.T.smear = smear_
def kin(o): return [o] + [q for c in o.children for q in kin(c)]
def in_build(S):
    S['kin'] = [o for o in kin(S['ball']) if o.type in ('MESH', 'CURVES', 'CURVE')]
    S['spin'].rotation_mode = 'QUATERNION'; S['spin'].rotation_quaternion = (1, 0, 0, 0); S['g0'] = {}; near = lambda v: np.hypot(v[:, 0], v[:, 1]) < 17.
    for k in ('grass', 'line'):
        o, S[k + '.still'] = split(S[k], near); S[k] = o; v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); r = np.hypot(v[:, 0], v[:, 1]); S['g0'][k] = (v, r, np.arange(len(v))); K.live(o); print('  live', k, len(v), 'still', len(S[k + '.still'].data.vertices))
    S['plate'] = plate(); S['gs'] = None
def wave(S, t):
    """공이 닿을 때 잔디가 바깥으로 눕는 물결"""
    if S.get('fast'): return
    q = t - TL; on = -.10 < q < .62
    if not on and S['gs'] is None: return
    for k, (v, r, i) in S['g0'].items():
        x = v.copy()
        if on: p = v[i]; ri = r[i]; hh = np.clip(p[:, 2] / 3., 0, 1.3) ** 1.6; front = 5.5 + 46 * max(q, 0); a = 1.25 * np.exp(-((ri - front) / 3.6) ** 2) * math.exp(-max(q, 0) / .22) * min(max(q + .10, 0) / .10, 1) + .8 * np.exp(-ri / 9.) * math.exp(-max(q, 0) / .12) * math.sin(min(max(q + .1, 0) / .16, 1) * math.pi * .5) * math.cos(max(q, 0) * 17); a = a * hh * (1 - float(sm(q, .40, .62))) * np.clip((17.5 - ri) / 5., 0, 1); n = p[:, :2] / np.maximum(ri, .5)[:, None]; x[i, :2] = p[:, :2] + n * a[:, None]; x[i, 2] = p[:, 2] - .32 * a * a / np.maximum(p[:, 2], .8)
        K.move(S[k], x)
    S['gs'] = True if on else None
def hop(S, t):
    """공이 떨어지면 '나'가 펄쩍 뛰어올라, 쉬는 그림의 꼭대기에서 멎는다. 바닥의 등불은 그대로 있다"""
    P = S['page']; u = min(max((t - TL - .08) / .56, 0.), 1.); d = -(P.UPM + .455 * P.MS) * (1 - u) ** 2; S['me'].location[2] += d
    for o in S['me'].children:
        if o.name.startswith('lantern'): S.setdefault('lan', {}).setdefault(o.name, o.location[2]); o.location[2] = S['lan'][o.name] - d / P.MS
def in_pose(S, t):
    P = S['page']; P.pose(S, 0.); hop(S, t); loc, ax, ay = cam7(t); [setattr(o, 'visible_camera', t >= TV - 1e-4) for o in S['kin']]; B, e = ball7(t); dist = float((B - loc) @ FW); K.camera(loc=tuple(loc), look=tuple(loc + FW * DB7), lens=F7 / K.W * 36, shift=((K.W / 2 - ax) / K.W, (ay - K.H / 2) / K.W), fstop=P.CAM['fstop'], focus=dist - R7 * .80); S['ball'].location = tuple(B); S['ball'].scale = (1 + e * .45, 1 + e * .45, 1 - e); S['drops'].scale = (mixv(.962, 1., float(sm(t, 1.78, 2.01))),) * 3; S['spin'].rotation_quaternion = Quaternion(Vector(FW), math.radians(ph7(max(t, TV)))); wave(S, t)
def paint_ball(S, rgb, z, t, w_):
    h, w = z.shape; c = K.SC().camera; X1 = K.where(np.ones_like(z)); O = np.array(c.location, np.float32); d = X1 - O; ln = np.linalg.norm(d, axis=2); d /= ln[..., None]; B, e = ball7(t); sc = np.array([1 + e * .45, 1 + e * .45, 1 - e], np.float32); o_ = ((O - B) / sc).astype(np.float32); u = d / sc; uu = (u * u).sum(-1); b = (u @ o_); cc = float(o_ @ o_) - R7 ** 2; D_ = b * b - uu * cc; near = np.sqrt(np.maximum(float(o_ @ o_) - b * b / uu, 0)); f = c.data.lens / 36 * w; cov = np.clip((R7 - near) * f / float(np.linalg.norm(B - O)) + .5, 0, 1); s = (-b - np.sqrt(np.maximum(D_, 0))) / uu; n = o_ + u * s[..., None]; N = n / np.linalg.norm(n, axis=2, keepdims=True); X = O + d * s[..., None]; zz = s / ln; tol = .35 if t < TV - .15 else .9; vis = (z > zz - tol).astype(np.float32); vis = cv2.GaussianBlur(vis, (0, 0), .6); m = cov * vis * w_
    box = m > .002; ys = np.flatnonzero(box.any(1)); xs = np.flatnonzero(box.any(0))
    if not len(ys): return rgb, z
    q = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; N, X = N[q], X[q]; al = np.arccos(np.clip(-(N @ FW.astype(np.float32)), -1, 1)); an = np.arctan2(N @ RT.astype(np.float32), N @ UP.astype(np.float32)) % (2 * math.pi); A = ringblur(S['plate'], max(om7(t) * shut(t), .15), ph7(t)); A = np.concatenate([A, A[:, :2]], 1); col = np.maximum(cv2.remap(A, (an * NB / (2 * math.pi)).astype(np.float32), (al / AMX * NA).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0); E, sp = shade(N, X, t)
    g = 1 - float(sm(t, TA, TB + .22)); gold = mixv(np.ones(3), np.array([2.3, 1.28, .42]), g); ang = np.degrees(an)[..., None]; pole = (1 - np.exp(-(al / .42) ** 2))[..., None]; E = E * gold * (1 + g * pole * (sheen(ang, t, .9) - 1)) + g * np.array([.55, .30, .10]) * (.80 + pole * (sheen(ang, t, 1.2) - .80)); sp = sp * (1 - .72 * g) * mixv(np.ones(3), np.array([1.25, .84, .42]), g); I = col * E + sp; r = rgb.copy(); k = m[q][..., None]; r[q] = rgb[q] * (1 - k) + I.astype(np.float32) * k; return r, np.where(m > .5, np.minimum(z, zz), z).astype(np.float32)
# 물: 도는 공에서 흩날리는 방울, 왕관
_h = np.random.default_rng(71); _m = 1500; _fl = dict(t=TA + .02 + .66 * _h.random(_m) ** .9, a=_h.uniform(0, 2 * math.pi, _m), y=_h.normal(0, .30, _m), v=_h.uniform(14, 44, _m), o=_h.uniform(3, 17, _m), l=_h.uniform(.14, .40, _m), s=np.exp(_h.normal(math.log(.045), .45, _m)))
def crown(n, seed, v, up, t0, k):
    g = np.random.default_rng(seed); a = g.uniform(0, 2 * math.pi, n); lay = g.random(n); lob = .62 + .38 * np.abs(np.cos(a * 8.5 + .8)) ** 1.6; vo = (v[0] + (v[1] - v[0]) * lay) * lob * g.normal(1, .10, n); vu = (up[0] + (up[1] - up[0]) * lay ** .8) * lob * g.normal(1, .12, n); r = g.uniform(4.6, 6.2, n); return dict(t=t0 + g.uniform(0, .035, n), p=np.stack([r * np.cos(a), r * np.sin(a), g.uniform(1., 1.9, n)], 1), v=np.stack([vo * np.cos(a), vo * np.sin(a), vu], 1), s=np.exp(g.normal(math.log(.050 * k), .55, n)), i=g.uniform(.5, 1.4, n))
CR = [crown(2800, 5, (12, 25), (21, 39), TL, 1.), crown(900, 6, (26, 50), (8, 22), TL, .8), crown(420, 7, (8, 15), (32, 44), TL, 1.3), crown(420, 8, (7, 14), (6, 13), TL2, .7)]
def water(rgb, z, t):
    q = _fl; age = t - q['t']; on = (age > 0) & (age < q['l'])
    if on.any(): B, _ = ball7(t); a = q['a'][on]; g = age[on]; tb = q['t'][on]; k = np.interp(tb, _T, _W7) / 2200.; B0 = np.stack([ball7(x)[0] for x in tb]); y = q['y'][on]; rr = np.sqrt(np.maximum(1 - y * y, .1)) * R7 * 1.01; R_ = np.sin(a)[:, None] * RT + np.cos(a)[:, None] * UP; T_ = np.cos(a)[:, None] * RT - np.sin(a)[:, None] * UP; V = T_ * (q['v'][on] * k)[:, None] + R_ * q['o'][on][:, None]; X = B0 + R_ * rr[:, None] - FW * (y * R7)[:, None] + V * g[:, None] - np.array([0, 0, G / 2]) * (g * g)[:, None]; u = g / q['l'][on]; rgb = K.sparks(rgb, z, X, q['s'][on], np.array([[1., .93, .84]]) * (16. * np.clip(u / .1, 0, 1) * (1 - u))[:, None], vel=V, shutter=.016)
    for c in CR:
        g = t - c['t']; X = c['p'] + c['v'] * g[:, None] - np.array([0, 0, G / 2]) * (g * g)[:, None]; on = (g > 0) & (X[:, 2] > .8)
        if on.any(): V = c['v'][on] - np.array([0, 0, G]) * g[on][:, None]; f = np.clip(g[on] / .02, 0, 1) * np.exp(-g[on] / .55); s = c['s'][on]; rgb = K.sparks(rgb, z, X[on], s, np.array([[1., .95, .90]]) * (c['i'][on] * f * 21. * (s / .05) ** 1.3 * (1 - float(sm(t, 2.14, 2.37))))[:, None], vel=V, shutter=.017)
    q = t - TL
    if 0 < q < .30: n = 420; g = np.random.default_rng(9); a = g.uniform(0, 2 * math.pi, n); rr = 5.6 + (13 + 15 * g.random(n)) * (1 - math.exp(-q / .13)) * g.uniform(.6, 1, n); X = np.stack([rr * np.cos(a), rr * np.sin(a), 1.7 + g.random(n) * 3.4 * (1 - math.exp(-q / .08))], 1); rgb = K.sparks(rgb, z, X, .85, np.array([[.85, .88, .95]]) * 1.9 * math.sin(math.pi * min(q / .30, 1) ** .55), soft=1.)                     # 안개처럼 부서진 물
    return rgb
def in_post(S, L, t):
    P = S['page']; w = painted(t); z = L['z']; cam = K.SC().camera
    def over(r):
        r, zz = paint_ball(S, r, z, t, w) if w > .001 else (r, z); return water(r, zz, t).astype(np.float32)
    rgb = P.post(S, L, t)
    if S.get('fast'): _OVER.append(over); return rgb
    return over(rgb)
# ---------------------------------------------------------------- 겹치기
# size=False: 도는 날개를 깊이로 오려 내므로 열쇠를 작게 그리지 않는다
SHOTS = {'clean': dict(scene='p06', t=(0, TK), size=False, pose=out_pose, build=clean_build, post=lambda S, L, t: L['rgb'], blur=0., keepz=True, start=dict(bounces=4)), 'out': dict(scene='p06', t=(0, TB), size=False, pose=out_pose, post=out_post, start=dict(bounces=4)), 'in': dict(scene='p07', t=(TA, DUR), pose=in_pose, post=in_post, build=in_build, start=dict(bounces=4))}
def mix(t, G_):
    o, i = G_.get('out'), G_.get('in')
    if i is None or t < TA: return o['rgb']
    if o is None or t >= TB: return i['rgb']
    h, w = o['rgb'].shape[:2]; cx, cy, r = c7(t) * w / K.W; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ro = np.hypot(xx + .5 - cx, yy + .5 - cy) / r; u = (t - TA) / (TB - TA); f = mixv(-.42, 1.75, u * u * (3 - 2 * u)); m = np.clip((f - ro) / .36 + .5, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; g = (np.exp(-((ro - f) / .16) ** 2) * .55 * math.sin(math.pi * u) ** .7)[..., None] * np.array([1., .70, .34], np.float32); return o['rgb'] * (1 - m) + i['rgb'] * m + g
LOOKT = (TA, TB + .1)
if __name__ == '__main__': FL.main(globals())
