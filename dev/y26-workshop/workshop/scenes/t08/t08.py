"""7 → 8. 공이 납작 눌렸다가 하늘로 튀어 오른다. 카메라가 고개를 젖혀 따라 솟고, 공은 점이 되어 지붕의 둥근 구멍 한가운데로 사라진다. 그 자리에서 햇살이 터지며 금빛 종이 가루가 쏟아지고, 잔디로 내려앉으면 두 선수의 포옹과 '나'가 아래에서 들어온다."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', os.path.join(HERE, '../t09')]
import film as FL, k26 as K, numpy as np, math, cv2, alpha, numba as nb
from mathutils import Matrix, Vector, Euler
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
DUR = 2.4; KICK = .15; SWAP = (.74, .90); HIT = 1.40              # 차는 순간, 두 세상이 바뀌는 사이, 공이 구멍으로 사라지는 순간
CUES = [(0., 'splash', .30), (KICK, 'hit', 1.), (KICK + .02, 'splash', .75), (.24, 'launch', .55), (.80, 'rush', .65), (HIT, 'crowd', 1.), (HIT + .02, 'shimmer', .7)]
u01 = lambda t, a, b: min(max((t - a) / (b - a), 0.), 1.); sm = lambda x: x * x * (3 - 2 * x)
_B = PchipInterpolator([0, KICK, .28, .45, .65, .85, 1.10, HIT, HIT + .10], [[396, 392, math.log(272)], [396, 392, math.log(272)], [410, 372, math.log(236)], [470, 330, math.log(158)], [560, 300, math.log(92)], [615, 292, math.log(50)], [638, 304, math.log(20)], [640, 318, math.log(5.5)], [640, 318, math.log(3.)]])
_TILT = PchipInterpolator([0, KICK, .28, .43, .65, .80, .94], [0, 0, 2.2, 6.6, 13.2, 19.5, 27.])          # 공을 따라 드는 고개(도): 붉은 관중석이 0.8초까지 화면 아래로 천천히 멀어진다
def spin(t): a = max(t - KICK, 0.); return -(6.2 * a + 1.5 * a * a), 1.3 * a, 0.          # 공의 돌기: 열쇠 그림 사이에서도 둥근 채로 이어질 만큼만
def bat(t): x, y, r = _B(min(max(t, 0.), HIT + .10)); return float(x), float(y), math.exp(r)         # 화면 위의 공
# ---------------------------------------------------------------- 7장: 차올린 공
GR = -150.                                                        # 물방울이 느끼는 무게(느린 화면)
def drops(S):
    """젖은 공에서 튀는 물. 굵은 방울은 멀리 날고, 고운 방울은 공기에 붙들려 이내 안개처럼 뜬다. 겉에서 터지는 물줄기와 물먼지, 바닥에서 왕관처럼 솟는 것, 도는 공이 흩뿌리며 남기는 꼬리"""
    q = np.random.default_rng(3); M = S['page']; R = M.R; X = []; ln = lambda m, s, n: np.exp(q.normal(math.log(m), s, n)); nm = lambda d: d / np.linalg.norm(d, axis=1)[:, None]; wv, wp = q.normal(0, 1, (28, 3)) * q.uniform(2.5, 8., 28)[:, None], q.uniform(0, 6.28, 28); lump = lambda d: np.exp(1.05 * np.cos(d @ wv.T + wp).sum(1) / math.sqrt(14)); Z_ = np.array([0, 0, 1.])
    def add(P, V, r, t0, A=1.): X.append(np.c_[P, V, np.clip(r, .008, .11), t0, ln(.80, 1.05, len(P)) * A])
    J = 130; d = q.normal(0, 1, (J, 3)); d[:, 2] = d[:, 2] * .9 - .15; d = nm(d); vj = ln(135, .45, J); j = q.integers(0, J, 9500); n = len(j); e = q.random(n) ** .8; w = nm(d[j] + q.normal(0, 1, (n, 3)) * (.035 + .16 * (1 - e) ** 2)[:, None]); add(M.BALL + nm(d[j] + q.normal(0, .05, (n, 3))) * R * 1.01, w * (vj[j] * (.10 + 1.0 * e))[:, None] + Z_ * q.uniform(0, 40, n)[:, None], ln(.0175, .52, n) * (.65 + .75 * e), KICK - .010 + q.exponential(.010, n))          # 끊어지며 뻗는 물줄기
    n = 15000; d = nm(q.normal(0, 1, (n, 3)) - [0, 0, .3]); add(M.BALL + d * R * 1.01, nm(d + .5 * q.normal(0, 1, (n, 3))) * ln(48, .65, n)[:, None] + Z_ * q.uniform(0, 70, n)[:, None], ln(.0145, .45, n), KICK - .010 + q.exponential(.022, n), lump(d))          # 물먼지
    n = 8500; J = 26; ja = q.uniform(0, 2 * np.pi, J); jv = ln(95, .35, J); ju = np.radians(np.clip(q.normal(40, 10, J), 15, 68)); j = q.integers(0, J, n); e = q.random(n) ** .8; a = ja[j] + q.normal(0, 1, n) * (.05 + .30 * (1 - e)); up = ju[j] + q.normal(0, .10, n); r0 = q.uniform(.30, .95, n) * R; sp = jv[j] * (.15 + 1.05 * e); add(np.stack([r0 * np.cos(a), r0 * np.sin(a), np.full(n, .6)], 1), np.stack([np.cos(a) * np.cos(up), np.sin(a) * np.cos(up), 1.2 * np.sin(up)], 1) * sp[:, None], ln(.0185, .58, n) * (.7 + .6 * e), KICK - .008 + q.exponential(.016, n))          # 바닥의 물 왕관
    k = 11000; tb = KICK + .02 + .64 * q.random(k) ** 1.2; T_ = np.linspace(KICK, 1., 90); B = np.array([ball_at(S, x)[0] for x in T_]); dB = np.gradient(B, T_, axis=0); at = lambda A: np.stack([np.interp(tb, T_, A[:, i]) for i in range(3)], 1); d = q.normal(0, 1, (k, 3)); d[:, 0] *= .55; d = nm(d); tan = np.cross([-1., .2, 0], d); add(at(B) + d * R * 1.01, at(dB) * q.uniform(.50, .95, k)[:, None] + tan * ln(62, .45, k)[:, None] + d * q.uniform(3, 34, k)[:, None] + q.normal(0, 6, (k, 3)), ln(.0155, .55, k), tb, lump(d))          # 도는 공의 겉에서 스치듯 떨어져 나가는 물: 소용돌이 꼬리
    X = np.concatenate(X); S['wet'] = dict(P=X[:, :3], V=X[:, 3:6], r=X[:, 6], t0=X[:, 7], A=X[:, 8], k=np.clip(7.5 * (.034 / X[:, 6]) ** .85, 1.1, 22.)); f = q.permutation(np.where(X[:, 6] < .020)[0])[:2000]; S['mist'] = dict(i=f, s=ln(.95, .45, len(f)), A=ln(1., .8, len(f)) * lump(nm(X[f, :3] - M.BALL)))
    S['base'] = {k: S[k].matrix_basis.copy() for k in ('key', 'rim', 'front', 'fill') if k in S}; n = 700; b = q.uniform(0, 1, (n, 3)); el = np.radians(4 + 40 * b[:, 0]); az = np.radians(-48 + 96 * b[:, 1]); S['farP'] = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], 1) * (90. + 380 * b[:, 2:]); S['farA'] = np.exp(q.normal(-.4, 1.0, n)); S['farS'] = np.clip(np.exp(q.normal(math.log(.13), .45, n)), .05, .34)
def wet_at(w, t):
    """t 초의 물방울 자리: 공기의 끌림으로 느려지고 가라앉는다"""
    a = np.maximum(t - w['t0'], 0); k = w['k']; s = (1 - np.exp(-k * a)) / k; return w['P'] + w['V'] * s[:, None] + np.array([0, 0, 1.]) * (GR * (a - s) / k)[:, None], a
def glow(P, S, g=.72):
    """뒤에서 오는 빛: 조명탑을 등진 방울일수록 환하다(앞으로 쏠린 흩어짐)"""
    M = S['page']; C = np.array(K.SC().camera.matrix_world.translation); d = P - C; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.full(len(P), .20)
    for c, w in zip(M.crowd.TOWERS, (1., .9)): u = M.CAMP + M.ray(*c[:2]) * 330 - C; o += w * .27 * (1 - g * g) / (1 + g * g - 2 * g * np.clip(d @ (u / np.linalg.norm(u)), -1, 1)) ** 1.5
    return o
def squash(t): return sm(u01(t, 0, KICK * .80)) * (1 - u01(t, KICK * .80, KICK + .03))
def ball_at(S, t):
    """공의 자리(월드)와 카메라 자리"""
    M = S['page']; x, y, r = bat(t); u = u01(t, KICK, 1.0); cam = M.CAMP + np.array([0, -7. * u, 30. * u ** 1.8]); el0 = math.asin((M.BALL[2] - M.CAMP[2]) / M.DB); el = el0 + math.radians(max(float(_TILT(t)), 0.)); D = math.sqrt((M.F * M.R / r) ** 2 + M.R ** 2); return cam + D * np.array([0, math.cos(el), math.sin(el)]), cam, x, y
def out_cam(S, t):
    """그 순간의 카메라를 놓는다. 공의 자리, 카메라 자리, 눌린 정도를 돌려준다"""
    M = S['page']; P, cam, x, y = ball_at(S, t); sq = squash(t); look = P - np.array([0, 0, .07 * sq * M.R]); K.camera(tuple(cam), tuple(look), lens=M.CAM['lens'], shift=((640 - x) / 1280, (y - 360) / 1280), fstop=M.CAM['fstop'] * (1 + 9 * u01(t, KICK, .5)), focus=float(np.linalg.norm(P - cam)) - M.R * .8, roll=.10 * math.sin(math.pi * u01(t, KICK, 1.05))); return P, cam, sq
def ball_tf(S, t):
    """공의 자리와 눌린 크기(out_pose 와 같은 셈)"""
    M = S['page']; P = ball_at(S, t)[0]; sq = squash(t); st = .20 * math.exp(-max(t - KICK - .02, 0) / .10) * u01(t, KICK, KICK + .04); z = 1 - .23 * sq + st; w = 1 + .13 * sq - .5 * st; return P - np.array([0, 0, M.R * (1 - z)]) * (1 - sm(u01(t, KICK, KICK + .06))), np.array([w, w, z])
@nb.njit(cache=True, fastmath=True)
def _flow(Z, A, C, B, R, out):
    """A 지금 카메라, C[2] 앞뒤 순간의 카메라, B[3] 공의 자리·크기·돌기(지금, 앞, 뒤). 카메라 한 줄 = 돌기 9, 자리 3, 초점거리 px, 틀 밀기 2"""
    h, w = Z.shape; q = np.zeros(2); X = np.zeros(3); L = np.zeros(3)
    for y in range(h):
        for x in range(w):
            z = min(Z[y, x], 1e4); a, b = ((x + .5 - w / 2 + A[13] * w) / A[12] * z, -(y + .5 - h / 2 - A[14] * w) / A[12] * z)
            for i in range(3): X[i] = A[3 * i] * a + A[3 * i + 1] * b - A[3 * i + 2] * z + A[9 + i]
            on = (X[0] - B[0, 0]) ** 2 + (X[1] - B[0, 1]) ** 2 + (X[2] - B[0, 2]) ** 2 < R * R
            if on:
                a, b, z = (X[0] - B[0, 0]) / B[0, 3], (X[1] - B[0, 1]) / B[0, 4], (X[2] - B[0, 2]) / B[0, 5]
                for i in range(3): L[i] = B[0, 6 + i] * a + B[0, 9 + i] * b + B[0, 12 + i] * z
            for s in range(2):
                D = C[s]; p0, p1, p2 = X[0], X[1], X[2]
                if on: E = B[s + 1]; p0 = E[0] + E[3] * (E[6] * L[0] + E[7] * L[1] + E[8] * L[2]); p1 = E[1] + E[4] * (E[9] * L[0] + E[10] * L[1] + E[11] * L[2]); p2 = E[2] + E[5] * (E[12] * L[0] + E[13] * L[1] + E[14] * L[2])
                p0 -= D[9]; p1 -= D[10]; p2 -= D[11]
                d = max(-(D[2] * p0 + D[5] * p1 + D[8] * p2), 1e-2); u = w / 2 + (D[0] * p0 + D[3] * p1 + D[6] * p2) / d * D[12] - D[13] * w; v = h / 2 - (D[1] * p0 + D[4] * p1 + D[7] * p2) / d * D[12] + D[14] * w
                if s == 0: q[0], q[1] = u, v
                else: out[y, x, 0] = min(max(u - q[0], -400), 400); out[y, x, 1] = min(max(v - q[1], -400), 400)
def flow(S, L, t, dt=.005):
    """화면의 점마다 셔터가 열린 0.01초 동안의 움직임(px). 물보라를 얹기 전에 뒤 그림과 공에만 움직임 흐림을 준다: 물방울은 제 빠르기만큼만 줄을 긋는다"""
    w = L['z'].shape[1]; T_ = (t, max(t - dt, 0.), t + dt); C = []; B = []
    for v in T_: out_cam(S, v); m, ln, sh = grab(); C.append(np.r_[m[:3, :3].ravel(), m[:3, 3], ln / 36 * w, sh]); P, s = ball_tf(S, v); B.append(np.r_[P, s, np.array(Euler(spin(v), 'XYZ').to_matrix()).ravel()])
    out_cam(S, t); m = np.zeros((*L['z'].shape, 2), np.float32); _flow(L['z'].astype(float), C[0], np.array(C[1:]), np.array(B), S['page'].R * 1.18, m); return m
def grab(): c = K.SC().camera; return np.array(c.matrix_world), c.data.lens, np.array([c.data.shift_x, c.data.shift_y])
def drift(P1, P0, C0, C1, dt):
    """지금 카메라에서 보이는 빠르기(월드 값): 점의 움직임에 카메라가 고개를 젖히는 움직임까지 더한다. 물방울이 줄을 긋는다"""
    (M0, l0, s0), (M1, l1, s1) = C0, C1; q = (P0 - M0[:3, 3]) @ M0[:3, :3]; z = np.maximum(-q[:, 2:], .5); q[:, :2] = (q[:, :2] / z * l0 / 36 + (s1 - s0)) * z * 36 / l1; return (P1 - (q @ M1[:3, :3].T + M1[:3, 3])) / dt
def out_pose(S, t):
    M = S['page']; M.pose(S, t); b = S['ball']; S['spin'].rotation_euler = spin(t)
    if t < 1e-6: b.location = tuple(M.BALL); b.scale = (1, 1, 1); return
    P, cam, sq = out_cam(S, t); st = .20 * math.exp(-max(t - KICK - .02, 0) / .10) * u01(t, KICK, KICK + .04); z = 1 - .23 * sq + st; w = 1 + .13 * sq - .5 * st; b.scale = (w, w, z); P = P - np.array([0, 0, M.R * (1 - z)]) * (1 - sm(u01(t, KICK, KICK + .06))); b.location = tuple(P)
    el = math.asin(min(max((P[2] - cam[2]) / np.linalg.norm(P - cam), -1), 1)); el0 = math.asin((M.BALL[2] - M.CAMP[2]) / M.DB); R = Matrix.Translation(Vector(P)) @ Matrix.Rotation(el - el0, 4, 'X') @ Matrix.Translation(-Vector(M.BALL))          # 등은 공을 따라가며 눈길과 함께 돈다: 공은 끝까지 앞빛을 받는다
    for k, p in S['base'].items(): S[k].matrix_basis = R @ p
def out_post(S, L, t):
    M = S['page']; at = lambda c: tuple(K.px((M.CAMP + M.ray(*c) * 330)[None])[0][0]); rgb = M.post(S, L, t)
    Z = L['z']; h, w = Z.shape; k = w / 1280; u = u01(t, KICK + .05, .60)
    if u > 0:                                                    # 멀어지는 관중석은 흐릿하게, 조명탑의 빛은 안개로 번진다: 공이 경기장 밖으로 솟는다는 것이 끝까지 보인다
        far = np.clip((Z - 120) / 60, 0, 1).astype(np.float32); s = max(4.2 * u * k, .3); q = cv2.GaussianBlur(far, (0, 0), s); B = cv2.GaussianBlur(rgb * far[..., None], (0, 0), s) / np.maximum(q, .02)[..., None]; rgb = rgb * (1 - far * u)[..., None] + B * (far * u)[..., None]
        D = K.where(np.ones_like(Z)) - np.array(K.SC().camera.matrix_world.translation, np.float32); D /= np.linalg.norm(D, axis=-1, keepdims=True); el = np.degrees(np.arcsin(np.clip(D[..., 2], -1, 1))); air = np.exp(-np.clip(el - 5, 0, 90) / 6.)[..., None] * np.array([.060, .0095, .011], np.float32) + np.exp(-np.clip(el - 6, 0, 90) / 20.)[..., None] * np.array([.010, .008, .011], np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        for c, a_ in zip(M.crowd.TOWERS, (1., .8)): X, Y_ = at(c[:2]); r2 = ((x + .5) / k - X) ** 2 + ((y + .5) / k - Y_) ** 2; air = air + (a_ * (.11 * np.exp(-r2 / 130. ** 2) + .022 * np.exp(-r2 / 360. ** 2)))[..., None] * np.array([.88, .94, 1.05], np.float32)
        rgb = rgb + air * u * np.clip((Z - 60) / 120, .12, 1)[..., None]
    if t > 1e-6: rgb = FL.T.smear(np.ascontiguousarray(rgb, np.float32), flow(S, L, t), 1., z=Z)
    rgb = np.ascontiguousarray(rgb, np.float32)
    if t > KICK - .01: spray(S, rgb, Z, t)
    return rgb.astype(np.float32)
def fog(rgb, Z, P, z, size, col, soft=6., n=9):
    """크고 부드러운 안개 덩이는 깊이로 나눈 작은 그림(1/4)에 모아 그린 뒤 키워 얹는다. 앞을 가리는 것(공, 풀)은 제 크기의 깊이로 또렷하게 자른다"""
    h, w = Z.shape; k = w / 1280; e = np.geomspace(9., 160., n + 1); q = 4 if w > 700 else 2; hh, ww = -(-h // q), -(-w // q); xy, zz = K.px(P); c = K.SC().camera; f = c.data.lens / 36 * 1280 * k / q
    for a, b in zip(e[:-1], e[1:]):
        i = np.where((z >= a) & (z < b))[0]
        if not len(i): continue
        g = np.zeros((hh, ww, 3), np.float32); u = lambda v: np.ascontiguousarray(v, np.float32); K._splat(g, np.full((hh, ww), 1e6, np.float32), u(xy[i, 0] * k / q), u(xy[i, 1] * k / q), u(zz[i]), u(np.maximum(size[i] * f / z[i], .8)), u(col[i] * (k / q) ** 2), 1.); g = cv2.resize(g, (ww * q, hh * q), interpolation=cv2.INTER_CUBIC)[:h, :w]; rgb += np.maximum(g, 0) * np.clip((Z - z[i].mean()) / soft + .5, 0, 1)[..., None]
def spray(S, rgb, Z, t):
    """물보라: 고운 안개, 초점이 나간 가까운 방울, 또렷한 방울과 그 안의 반짝임. 줄은 빠른 것만, 셔터가 짧아 길지 않다"""
    M = S['page']; h, w = Z.shape; k = w / 1280; dt, sh = .003, .0030 + .0022 * u01(t, .22, .40); C1 = grab(); out_cam(S, t - dt); C0 = grab(); out_cam(S, t); cam, lens, _ = C1; f = lens / 36 * 1280; Z = Z.astype(np.float32); col = lambda E, gl: E[:, None] * (np.array([[1., .975, .94]]) - np.exp(-gl * 1.6)[:, None] * np.array([[0., .30, .30]]))          # 등에서 먼 방울은 붉은 관중석을 비춘다
    W_ = S['wet']; P, a = wet_at(W_, t); v = drift(P, wet_at(W_, t - dt)[0], C0, C1, dt); z = (P - cam[:3, 3]) @ -cam[:3, 2]; zf = float((ball_at(S, t)[0] - cam[:3, 3]) @ -cam[:3, 2]); gl = glow(P, S); r = W_['r']; up = P[:, 2] > .3
    m = S['mist']; i = m['i']; j = (a[i] > .003) & (z[i] > 9) & up[i]; i = i[j]; s = m['s'][j] * (1 + 5.5 * (1 - np.exp(-a[i] / .16))); veil = np.where(z[i] < zf - .4 * M.R, .45, 1.);          # 공을 가리는 앞쪽 안개는 옅게
    fog(rgb, Z, P[i], z[i], s, col(m['A'][j] * veil * gl[i] * MIST * 1.73 * (s * f / z[i]) ** 2 * (1 - np.exp(-a[i] / .012)) * np.exp(-a[i] / .15) * (m['s'][j] / s) ** 1.3, gl[i]))
    lum = W_['A'] * gl * LUM / (1 + (r / .045) ** 2) * np.exp(-a / (.095 + 1.9 * r)) * np.clip(a / .005, 0, 1); E = lum * math.pi * (r * f / np.maximum(z, 1.)) ** 2; coc = .20 * np.abs(1 - z / zf); ok = (a > 0) & up & (z > 4.); big = coc * f / np.maximum(z, 1.) > 3.2
    i = np.where(ok & big & (E > .10))[0]; q, zz = K.px(P[i]); R_ = (np.hypot(r[i], coc[i]) * f / z[i]).clip(0, 34); g = np.zeros_like(rgb); M.crowd._discs(g, (q[:, 0] * k).astype(np.float32), (q[:, 1] * k).astype(np.float32), (R_ * k).astype(np.float32), (col(E[i], gl[i]) / (math.pi * R_[:, None] ** 2)).clip(0, .8).astype(np.float32), np.full(len(i), -1, np.float32), .8, np.ones(len(i), np.float32)); rgb += cv2.GaussianBlur(g, (0, 0), max(.9 * k, .5))          # 초점이 나간 방울은 둥근 빛망울
    i = np.where(ok & ~big & (E > .012))[0]; K.sparks(rgb, Z, P[i], np.hypot(r[i], coc[i]), col(E[i], gl[i]), vel=v[i], shutter=sh, soft=1.2); i = i[(r[i] > .036)]; K.sparks(rgb, Z, P[i] + cam[:3, 1] * (r[i] * .42)[:, None], r[i] * .26, col(np.minimum(lum[i] * 5., 9.), gl[i] + 1), vel=v[i], shutter=sh, soft=1.2)          # 굵은 방울 안의 작은 반짝임
    g_ = u01(t, .24, .46); farp = lambda t: S['farP'] + M.CAMP - [0, 0, 60. * t]; P = farp(t); v = drift(P, farp(t - dt), C0, C1, dt); K.sparks(rgb, np.where(Z > 250, 1e5, Z).astype(np.float32), P, S['farS'], np.array([[.95, .97, 1.]]) * (S['farA'] * glow(P, S, .80) * .8 * g_)[:, None], vel=v, shutter=sh, soft=2.)          # 조명에 걸린 먼 물먼지
MIST, LUM = .0034, .62
# ---------------------------------------------------------------- 8장: 구멍 속으로 사라지는 공, 터지는 햇살
_X = [.70, .95, 1.20, HIT, 1.64, DUR]                            # 고개(도)와 렌즈: 낮은 관중석에서 홱 젖혀 50도를 조금 넘었다가 내려앉는다. 구멍은 바꿔치기가 끝날 때쯤 위에서 미끄러져 들어온다
_EL = CubicHermiteSpline(_X, [2., 19., 38.5, 48.4, 50.7, 50.], [58., 80., 68., 27., 1., 0.]); _LN = CubicHermiteSpline(_X, np.log([37., 26.5, 18., 14.6, 12.9, 12.]), [-1., -1.5, -1.3, -.75, -.30, 0.])
def floor(S):
    """쉬는 그림에는 안 보이는 아래쪽: 아래 관중석, 광고판 띠, 잔디밭. 카메라 눈에만 보인다(빛을 바꾸지 않아 마지막 장이 쉬는 그림과 같다)"""
    M = S['page']; t = np.linspace(0, 2 * np.pi, 480, endpoint=False); E = M.circ(760, 11., t); xy = E * [1, 1, 0]; n = K.N('bowl t08'); c = n.coord('Object'); v = n('TexVoronoi', Vector=c, Scale=1.5); m = n.out(n.bsdf(Base_Color=n.mix(n.map(v.outputs[0], .15, .5, 1., 0.), (.010, .009, .010), (.16, .10, .07)), Roughness=.8)); o1 = M.strip('bowl', [E + [0, 0, .4], xy * .97 + [0, 0, 7.4], xy * .965 + [0, 0, 7.0], xy * .93 + [0, 0, 1.3]], m)
    o2 = M.strip('board', [xy * .925 + [0, 0, 1.3], xy * .925], K.glow('board', (1., .50, .16), .5)); n = K.N('pitch t08'); c = n.coord('Object'); t_ = n('TexNoise', Vector=c, Scale=2.4, Detail=8, Roughness=.7).outputs[0]; m = n.out(n.bsdf(Base_Color=n.mix(t_, (.0035, .0070, .0018), (.014, .024, .0055)), Roughness=.8)); o3 = K.mesh('pitch', [(-420, -420, 0), (420, -420, 0), (420, 420, 0), (-420, 420, 0)], [[0, 1, 2, 3]], m)
    for o in (o1, o2, o3): o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_shadow = False
def fly_ball(S):
    import fig; floor(S); M = S['page']; V, Fc, C = fig.ball(R=.112); n = K.N('ball t08'); o = K.mesh('fly', V, Fc, n.out(n.bsdf(Base_Color=n('Attribute', attribute_name='col').outputs['Color'], Roughness=.35, Coat_Weight=.4)), attrs=dict(col=C)); o.rotation_mode = 'XYZ'; S['fly'] = o; S['flyL'] = K.light('AREA', (0, 0, 0), (0, 0, 1), e=60, col=(1., .95, .87), size=.5, name='flyL', cam=False); q = np.random.default_rng(5); n = 3600; x, y = q.uniform(-160, 1440, n), q.uniform(-260, 760, n); d = 2.8 + 15 * q.random(n) ** 1.1
    S['conf0'] = dict(x=x, y=y, d=d, tau=q.uniform(.15, .40, n), born=.11 * q.random(n) ** 1.4, die=q.random(n), w=q.uniform(.045, .075, n), h=q.uniform(.075, .125, n), ph=q.uniform(0, 6.28, n), sp=q.uniform(5., 15., n), sway=np.stack([q.normal(.2, .7, n), q.normal(0, .4, n), -q.uniform(1.8, 4.2, n)], 1), jit=np.stack([x - 640, y - 318], 1) * (.09 * q.random(n) ** 1.5)[:, None], amp=np.exp(q.normal(-.25, .75, n))); nr = np.clip((d - .6) / 7.6, .38, 1.); S['conf0']['w'] *= nr; S['conf0']['h'] *= nr; S['conf'] = dict(P=np.zeros((n, 3)), w=S['conf0']['w'].copy(), h=S['conf0']['h'].copy(), ax=q.normal(0, 1, (n, 3)), sp=np.zeros(n), ph=np.zeros(n), v=np.zeros((n, 3)), tone=q.random(n))
def conf_at(q, a, M): e = 1 - np.exp(-a / q['tau']); X, Y_ = 640 + q['jit'][:, 0] * (1 - e) + (q['x'] - 640) * e, 318 + q['jit'][:, 1] * (1 - e) + (q['y'] - 318) * e; return M.CAM + M.ray(X, Y_) * (17. * (1 - e) + q['d'] * e)[:, None] + q['sway'] * (a - q['tau'] * e)[:, None]
def in_pose(S, t):
    M = S['page']; M.pose(S, t - DUR); last = t >= DUR - 1e-4; S['confetti'] = 0.; S['burst'] = None; S['skyk'] = S['shaft'] = 1.; S['gain'] = np.ones(3)
    if last: S['fly'].location = (0, -50, -20); S['flyL'].data.energy = 0.; return
    v = (1 - u01(t, 1.05, DUR)) ** 3; loc = M.CAM + np.array([0, 1.3 * v, 5.2 * v]); el = math.radians(float(_EL(t))); lens = math.exp(float(_LN(t))); K.camera(tuple(loc), tuple(loc + [0, math.cos(el), math.sin(el)]), lens=lens); H = M.ray(640, 318)[()]; hx, hy = K.px(M.CAM + H * (M.ZH / H[2]))[0][0]
    if t < 1.22: S['hug'].location.z -= 40; S['me'].location.z -= 40          # 카메라가 높을 때는 땅 위에 떠 보이므로 내려 둔다(어차피 화면 밖이다)
    x, y, rb = bat(t); k = sm(u01(t, .92, HIT)); x, y = x + (hx - x) * k, y + (hy - y) * k; f = lens / 36 * 1280;          # 공은 구멍 한가운데로 간다
    cam = K.SC().camera; Mx = np.array(cam.matrix_world); dz = f * .112 / rb; P = Mx[:3, :3] @ np.array([(x - 640) / f * dz, (360 - y) / f * dz, -dz]) + Mx[:3, 3]; gone = t > HIT + .06; S['fly'].location = (0, -50, -20) if gone else tuple(P); S['fly'].rotation_euler = spin(t); S['flyL'].location = tuple(P + Mx[:3, :3] @ np.array([.7, .8, .5])); K.aim(S['flyL'], P); S['flyL'].data.energy = 0. if gone else 60. * (1 - u01(t, .92, 1.2))
    b = math.exp(-max(t - HIT, 0) / .20) * (t >= HIT - .02) + .35 * u01(t, HIT - .12, HIT) * (t < HIT - .02); S['skyk'] = .80 + .20 * u01(t, HIT - .1, HIT) + 1.3 * b; S['shaft'] = .30 + .40 * u01(t, .85, 1.2) + .30 * u01(t, HIT, HIT + .1) + 2.2 * b; S['gain'] = (.20 + .40 * u01(t, .95, 1.25) + .40 * u01(t, HIT - .1, HIT + .05) + .40 * b) * np.ones(3); S['phones'] = 1.
    # 터진 자리에서 쏟아지는 종이 가루: 구멍 한가운데에서 사방으로 튀며 다가오고, 나풀나풀 내리다가 옆으로 서며 사라진다
    if t > HIT - .02:
        c, q = S['conf'], S['conf0']; a = np.maximum(t - HIT - q['born'], 0); P = conf_at(q, a, M); k = np.clip(a / .05, 0, 1) * np.clip((DUR - .06 - .55 * q['die'] - t) / .16, 0, 1); hide = k < .02; P[hide] = (0, -30, -30); c['P'] = P; c['w'] = q['w'] * np.maximum(k, .02); c['ph'] = q['ph'] + q['sp'] * a * (1 - .35 * np.clip(a, 0, 1)); S['burst'] = b; S['confA'] = np.where(hide, 9., a)
def in_post(S, L, t):
    M = S['page']; rgb = M.post(S, L, t - DUR); b = math.exp(-max(t - HIT, 0) / .22) * u01(t, HIT - .05, HIT)
    if S.get('burst') is not None:                               # 터지는 순간에는 조각 하나하나가 빛을 받아 금빛으로 튀고, 빠른 동안은 줄을 긋는다
        Z = np.where(L['a'] < .5, 1e5, L['z']).astype(np.float32); so = M.sunlit
        try: M.sunlit = lambda S_, P: np.maximum(so(S_, P), .22 + 2.6 * b); M.draw_confetti(S, rgb, Z, 0., 1.)
        finally: M.sunlit = so
        a = S['confA']; go = a < .45
        if go.any(): c, q = S['conf'], S['conf0']; P = c['P'][go]; v = (P - conf_at(q, np.maximum(a - .004, 0), M)[go]) / .004; K.sparks(rgb, Z, P, q['w'][go] * .36, np.where(c['tone'][go][:, None] < .85, [[1., .47, .085]], [[1., .74, .36]]) * (230. * q['amp'][go] * np.exp(-a[go] / .14) * np.clip(a[go] / .02, 0, 1))[:, None], vel=v, shutter=.016, soft=1.)
    if b > .02:                                                  # 구멍에서 터져 나오는 빛: 살은 아래로만 쏟아지고(사방으로 뻗으면 욱일기로 보인다) 위로는 고른 빛무리만 번진다
        cx, cy, r = K.circle_fit(K.px(S['page'].rim(S))[0])[:3]; h, w = L['z'].shape; k = w / 1280; y, x = np.mgrid[0:h, 0:w].astype(np.float32); x, y = (x + .5) / k - cx, (y + .5) / k - cy; R = np.hypot(x, y) / r; th = np.arctan2(y, x) + .10 * (t - HIT); g = .5 + .5 * np.sin(th * 9 + 1.3 * np.sin(th * 4 + .7)); g = g * (.55 + .45 * np.sin(th * 23 + 2. * np.sin(th * 5))); g = np.clip(.10 + 1.7 * g ** 2.2, 0, 2.2); dn = np.clip((np.sin(th) - .12) / .42, 0, 1); dn = dn * dn * (3 - 2 * dn); g = dn * g + (1 - dn) * .16; M_ = (np.clip((1 - R) * 6, 0, 1) * g)[..., None] * np.array([2.6, 1.35, .42], np.float32) * (L['z'] > 100)[..., None]
        far = (.30 + .70 * np.clip((L['z'] - 4) / 20, 0, 1))[..., None]          # 가까이 선 사람들은 빛살에 묻히지 않고 검은 윤곽으로 남는다
        rgb = rgb + far * K.rays(M_.astype(np.float32), (cx, cy), amount=1.25 * b, length=.84, decay=.978, n=64, tint=(1., .62, .26)) * np.clip((R - .55) / .5, .15, 1)[..., None] + (7. * b * np.exp(-(R / .15) ** 2) + .8 * b * np.exp(-(R / .55) ** 2))[..., None] * np.array([1., .78, .46], np.float32)
    return rgb.astype(np.float32)
def mix(t, G):
    if 'in' not in G: return G['out']['rgb']
    if 'out' not in G: return G['in']['rgb']
    w = sm(u01(t, *SWAP)); return G['out']['rgb'] * (1 - w) + G['in']['rgb'] * w
SHOTS = alpha.use({'out': dict(scene='p07', t=(0, SWAP[1] + .02), key=20, blur=0, pose=out_pose, build=drops, post=out_post), 'in': dict(scene='p08', t=(SWAP[0] - .02, DUR), pose=in_pose, build=fly_ball, post=in_post)})
LOOKT = SWAP
if __name__ == '__main__': FL.main(globals())
