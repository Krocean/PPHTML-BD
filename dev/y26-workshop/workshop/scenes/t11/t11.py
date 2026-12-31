"""넘김 10→11: 강강술래가 빨라져 다섯 빛깔이 한 줄기 흰 띠로 뭉개지고, 등불에서 저녁 볕이 터져 나와 밤을 밀어낸다. 볕이 띠를 지나는 순간 띠는 돌이 된다.
고리는 화면에 그대로 선 채 세상이 통째로 일어선다: 위에서 내려다보던 물마당·사람·긴 그림자·연기·로켓이 한 몸으로 기울며 지평선 하나가 고리 안팎을 함께 훑고 내려와 멎는다."""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/scenes/p10', Y + '/scenes/p11']
import math, numpy as np, cv2, bpy, film as FL, k26 as K
from mathutils import Matrix
sys.path.append(Y + '/scenes/t11'); import shiftfix; shiftfix.install()
DUR = 2.4; T0, TIN, TX, T1 = .92, 1.15, 1.28, 1.53                 # 대낮이 터지는 때, 고리 안쪽을 채운 때, 띠를 건넌 때, 화면을 다 덮는 때
CUES = [(.02, 'rush', .45), (.55, 'rush', .8), (T0 - .06, 'ignite', 1.), (T0 + .02, 'launch', .9), (1.24, 'stone', .9), (1.45, 'rush', .5), (1.95, 'shimmer', .4)]
BAND = 1.09                                                 # 치마까지의 바깥 반지름 / 맞잡은 손의 반지름
ss = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
def circle(t):
    """화면의 원: 가운데와 고리의 바깥 반지름(px). 10장 (836,362,258*1.09) → 11장 (468,322,232)"""
    u = FL.ease(t, .10, 2.15, 2.3); b = math.sin(math.pi * min(max((t - .05) / 2.1, 0), 1)) ** 2; return 836 + (468 - 836) * u, 362 + (322 - 362) * u, 258 * BAND + (232 - 258 * BAND) * FL.ease(t, .8, 2.3, 2.) + 46 * b
def omega(t): return 3.2 * min(max(t, 0) / .95, 1.) ** 1.25                                             # 사람 고리를 더 돌리는 빠르기 rad/s (눈에 보이는 빠르기는 뭉갬이 더한다)
def psi(t): x = max(t, 0) / .95; return 3.2 * .95 * (min(x, 1.) ** 2.25 / 2.25 + max(x - 1, 0))
def beta(t): return -1.44 * (1 - min(max((t - 1.) / 1.33, 0), 1)) ** 3                                      # 돌고리의 각도(남은 만큼 음수). 스르르 멎는다
def arc(t):
    """돌며 뭉개지는 길이(rad): 사람 고리"""
    return .055 * min(t / .3, 1.) + 1.5 * ss((t - .22) / .80) ** 2.1
def arc2(t): return 1.2 * (1 - min(max((t - 1.05) / .72, 0), 1)) ** 2                                       # 돌고리

# ---------------------------------------------------------------- 돌며 뭉개기 (극좌표)
def spin(rgb, c, ell, r0, r1, soft=.05, p=1., out=1.):
    """(cx,cy) 둘레 r0..r1 px 의 고리만 시계 방향으로 ell rad 만큼 흐린다. p>1 이면 밝은 빛깔이 이긴다(도는 색팽이가 희어지듯). r1 밖은 out 만큼(고르게)"""
    h, w = rgb.shape[:2]; k = w / 1280
    if ell < .004: return rgb
    cx, cy = c[0] * k, c[1] * k; R = math.hypot(max(cx, w - cx), max(cy, h - cy)); nr, nt = int(R), int(min(2 * math.pi * r1 * k * 1.15, 4096)); a = np.arange(nt, dtype=np.float32) * 2 * math.pi / nt; r = np.arange(nr, dtype=np.float32)[:, None] + .5; mx, my = cx + r * np.cos(a), cy + r * np.sin(a)
    pol = np.maximum(cv2.remap(rgb, mx.astype(np.float32) - .5, my.astype(np.float32) - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 1e-5); wt = ((mx > 0) & (mx < w) & (my > 0) & (my < h)).astype(np.float32) + 1e-3; n = min(max(1, int(round(ell / (2 * math.pi) * nt))), nt); pw = 1 + (p - 1) * (1 - ss((r / k - r1 * .98) / (.10 * r1)))[..., None]; q = np.concatenate([pol ** pw * wt[..., None], wt[..., None]], 2); e = np.concatenate([q[:, :1] * 0, q, q[:, :n]], 1, dtype=np.float64); s = np.cumsum(e, 1); q = s[:, n:n + nt] - s[:, :nt]; q = (np.roll((q[..., :3] / q[..., 3:]).astype(np.float32), n // 2, 1)) ** (1 / pw)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = x + .5 - cx, y + .5 - cy; rr = np.hypot(dx, dy); th = np.arctan2(dy, dx) % (2 * math.pi); q = np.concatenate([q, q[:, :2]], 1).astype(np.float32); b = cv2.remap(q, (th / (2 * math.pi) * nt).astype(np.float32), rr - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = ss((rr / k - r0) / (soft * r0) + .5); m = m * (1 - (1 - out) * ss((rr / k - r1) / (soft * r1) + .5)); return rgb * (1 - m[..., None]) + b * m[..., None]

# ---------------------------------------------------------------- 10장: 점점 빨라진다
def out_build(S):
    import p10 as P; S['e'] = (S['fire'].data.energy, S['fire2'].data.energy)
    rg = np.random.default_rng(5); n = 1500; S['sp'] = dict(t0=np.where(rg.random(n) < .45, rg.uniform(.15, .95, n), T0 - .05 + np.abs(rg.normal(0, .05, n))), th=rg.uniform(0, 2 * math.pi, n), v=rg.gamma(2.2, 5.5, n), w=rg.uniform(1.5, 5., n), z=rg.uniform(.6, 2.6, n), life=rg.uniform(.35, 1.1, n), a=rg.uniform(.3, 1., n) ** 2, r0=rg.uniform(.1, .5, n))
def out_pose(S, t):
    import p10 as P; shiftfix.BOX['S'] = S; tau = t + .9 * t * t; S['tau'] = tau; S['spin'] = -psi(t); S['calm'] = 1 - FL.ease(t, .05, .7, 2.); S['dust'] = 1 + .9 * ss((t - .2) / .8)
    if not S.get('fast'): P.dance(S, tau)
    S['ring'].rotation_euler[2] = S['spin']; g = 1 + 1.6 * ss((t - .25) / .75) ** 1.5; S['fire'].data.energy, S['fire2'].data.energy = S['e'][0] * g, S['e'][1] * g; c = circle(t); P.frame(c[0], c[1], c[2] / BAND); bpy.context.view_layer.update()
def out_post(S, L, t):
    import p10 as P; rgb = P.post(S, L, t); c = circle(t); r = c[2] / BAND; p = 1 + 1.8 * ss((t - .35) / .6); h, w = rgb.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); q = np.hypot((x + .5) * 1280 / w - c[0], (y + .5) * 1280 / w - c[1]) / r; far = ss((q - 1.12) / 1.3) * float(ss((t - .15) / .7)); rgb = spin(rgb, c, arc(t), r * .82, r * 1.17, .06, p, 1.) * (1 - .72 * far)[..., None] * (1 - far[..., None] * np.array([.35, .12, -.25], np.float32))
    q = S['sp']; age = t - q['t0']; m = (age > 0) & (age < q['life'])
    if m.any():
        u = (age / q['life'])[m]; a = age[m]; v = q['v'][m] * np.where(q['t0'][m] > T0 - .3, 5., .45); rad = q['r0'][m] + v * (1 - np.exp(-3 * a)) / 3; th = q['th'][m] - q['w'][m] * a; P_ = np.stack([S['lamp'][0] + rad * np.cos(th), S['lamp'][1] + rad * np.sin(th), q['z'][m] + 1.2 * a], 1); dv = v * np.exp(-3 * a); V = np.stack([dv * np.cos(th) + rad * q['w'][m] * np.sin(th), dv * np.sin(th) - rad * q['w'][m] * np.cos(th), 0 * a + 1.2], 1); rgb = K.sparks(rgb.astype(np.float32), L['z'], P_, .006, K.fire(.15 + .7 * u) * (26. * q['a'][m] * (1 - u) ** 1.2)[:, None], V, 1 / 40)
    return rgb

# ---------------------------------------------------------------- 11장
def rig(a):
    """고리와 카메라를 함께 뒤로 눕힌다(고리 뒤쪽 아래 모서리를 축으로 a rad). 고리는 화면에 그대로 있고 세상만 기운다"""
    return Matrix.Translation((0, 6.2, 0)) @ Matrix.Rotation(-a, 4, 'X') @ Matrix.Translation((0, -6.2, 0))
def tilt(t): return math.radians(84) * (1 - FL.ease(t, .98, 1.93, 1.9))
def day(S, t):
    import p11 as P; shiftfix.BOX['S'] = S; a = tilt(t); u = FL.settle(t, 1.02, 2.0, 3.); ratio = .815 + (P.R_IN / P.R_OUT - .815) * FL.ease(t, 1.1, 2.1, 2.); S['ratio'] = ratio
    if not S.get('fast'): P.ring_size(S, P.R_OUT * ratio, P.R_OUT)
    c = circle(t); s = c[2] / 232; P.frame(*c, lens=P.LENS * s); cam = K.SC().camera; M = rig(a); S['ring'].matrix_world = M @ Matrix.Translation((0, 0, P.ZC)) @ Matrix.Rotation(beta(t), 4, 'Y')
    if a: cam.matrix_world = M @ cam.matrix_world
    S['rake'].matrix_world = M @ S['rake0']; S['wet'](math.sin(a) ** 1.3); S['loose'] = .035 * min(abs(tilt(t + .01) - tilt(t - .01)) / .02 / 2.4, 1.)
    bpy.context.view_layer.update(); launch(S, P, cam, a, c[0], c[1] + (P.TAILY - P.CIRCLE[1]) * s * FL.settle(t, T0, DUR, 3.)); bpy.context.view_layer.update()
def launch(S, P, cam, a, x, y):
    """로켓·불기둥·연기는 한 덩이 모형이다. 노즐 끝은 늘 화면의 (x, y), 연기는 늘 그 밑의 땅. 위에서 볼 때는 고리 바로 밑에 작게, 세상이 일어서면 물 건너 제자리에 제 크기로 (화면에서의 크기는 그대로)"""
    W = np.array(cam.matrix_world); d = cam.data; f = d.lens / 36 * 1280; v = W[:3, :3] @ np.array([(x - 640) / f + d.shift_x * 1280 / f, -(y - 360) / f + d.shift_y * 1280 / f, -1.]) * P.ROCKET_D; o = W[:3, 3]; q = 1 - .58 * float(ss((75 - math.degrees(a)) / 50)); e = q * S['tail'][2] - v[2]; k = min(o[2] / e, 1.) if e > 0 else 1.; R = o + v * k; S['k'] = k
    S['rocket'].rotation_euler[2] = math.atan2(o[0] - R[0], R[1] - o[1])                                         # 태극기는 늘 카메라를 본다(끝에서는 11장의 각도 그대로)
    S['launch'].matrix_world = Matrix.Translation(R) @ Matrix.Diagonal((k, k, k, 1)); g = k * (.26 + .74 * float(ss((84 - math.degrees(a)) / 48))); S['smoke'].matrix_world = Matrix.Translation((R[0], R[1], -g)) @ Matrix.Diagonal((g, g * (1 + 1.1 * math.sin(a)), g, 1)); S['fireglow'].data.energy = S['glow0'] * k * k * (1 + 1.2 * math.sin(a) ** 2); S['g'] = g
def zenith(S):
    """위에서 본 젖은 마당에는 한복판 하늘의 짙은 파랑이 비친다: 바닥 재질에 손잡이를 단다. S['wet'](0..1) 로 돌린다"""
    m = S['pool'].data.materials[0]; T_ = m.node_tree; b = next(n for n in T_.nodes if n.type == 'BSDF_PRINCIPLED'); v = T_.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; q = b.inputs['Base Color']; T_.links.new(q.links[0].from_socket, v.inputs[0]); T_.links.new(v.outputs[0], q); b.inputs['Emission Color'].default_value = (.12, .36, 1., 1.); m.cycles.emission_sampling = 'NONE'
    def turn(w): v.inputs[1].default_value = tuple(1 - w + w * np.array([.30, .58, 1.24])); b.inputs['Emission Strength'].default_value = .088 * w; b.inputs['Coat Weight'].default_value = 1 - .86 * w
    S['wet'] = turn; turn(0.)
def day_build(S):
    bpy.context.view_layer.update(); zenith(S)                  # 고리 등불의 방향이 셈해진 뒤에 제자리(rake0)를 적어 둔다
    S['glow0'] = S['fireglow'].data.energy; S['rake0'] = S['rake'].matrix_world.copy(); rg = np.random.default_rng(12); n = 700; S['grit'] = dict(t0=1.16 + .42 * rg.random(n) ** 1.4, th=rg.uniform(0, 2 * math.pi, n), r=np.where(rg.random(n) < .7, 20., rg.uniform(15, 20, n)), vt=rg.gamma(4., 6.5, n), vr=rg.gamma(2., 3.6, n), vy=rg.normal(-2., 3., n), life=rg.uniform(.18, .55, n), a=rg.uniform(.10, 1., n) ** 2, s=rg.uniform(.02, .07, n))
def grit(S, L, rgb, t, M):
    """띠가 돌로 굳는 순간 테두리에서 시계 방향으로 튀는 흰 돌가루"""
    import p11 as P; q = S['grit']; a = t - q['t0']; m = (a > 0) & (a < q['life'])
    if not m.any(): return rgb
    a = a[m]; th = q['th'][m]; e = np.stack([np.cos(th), 0 * th, np.sin(th)], 1); g = np.stack([np.sin(th), 0 * th, -np.cos(th)], 1); v = e * q['vr'][m][:, None] + g * q['vt'][m][:, None] + np.stack([0 * th, q['vy'][m], 0 * th], 1); G9 = np.array([0, 0, -9.8]); X = np.array([0, -.2, P.ZC]) + e * q['r'][m][:, None] + v * a[:, None] + G9 * a[:, None] ** 2 / 2; V = v + G9 * a[:, None]; M = np.array(M); X = X @ M[:3, :3].T + M[:3, 3]; V = V @ M[:3, :3].T; return K.sparks(rgb.astype(np.float32), L['z'], X, q['s'][m], np.array([[1., .90, .72]]) * (7. * q['a'][m] * (1 - a / q['life'][m]) ** 1.5)[:, None], V, 1 / 24)
def day_post(S, L, t):
    import p11 as P; a = tilt(t); rgb = P.post(S, L, t); c = circle(t); rgb = spin(rgb, c, arc2(t), c[2] * S['ratio'] * 1.01, c[2], .02, 1., 0.); h, w = L['z'].shape; k = w / 1280
    if a > .02:
        X = K.where(np.minimum(L['z'], 6e3))
        T_, g, Mi = S['launch'].matrix_world.translation, S['g'], np.array(rig(a).inverted()); y, x = np.mgrid[0:h, 0:w].astype(np.float32); Q = X @ Mi[:3, :3].T + Mi[:3, 3]; rq = np.hypot(Q[..., 0], Q[..., 2] - P.ZC); ring = (Q[..., 1] > -1.2) & (Q[..., 1] < 7.4) & (rq > P.R_OUT * S['ratio'] - .7) & (rq < P.R_OUT + .8)
        m = ((X[..., 2] > np.maximum(min(.3, 4 * g), .006 * L['z'])) & (X[..., 2] < 90 * g) & (((X[..., 0] - T_[0]) / (138 * g)) ** 2 + ((X[..., 1] - T_[1]) / (52 * g * (1 + 1.1 * math.sin(a)))) ** 2 < 1) & (L['z'] < 5e3) & ~ring).astype(np.float32); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(6 * k) + 1,) * 2)) * ~ring; j = float(ss((math.degrees(a) - 6) / 34))
        if m.sum() > 9 and j > 0:                                                                        # 위에서 본 연기는 땅에 낮게 퍼지는 김: 가장자리를 풀어 마당에 스미게 한다
            r = math.sqrt(m.sum() / math.pi); q = lambda f, s_: K.blur(f, max(s_ * r, .8)); a1, a2 = q(m, .07), q(m, .26); soft = q(rgb * m[..., None], .07) / np.maximum(a1, 1e-3)[..., None]; wide = q(rgb * m[..., None], .26) / np.maximum(a2, 1e-3)[..., None]; bare = K.blur(rgb * (1 - m)[..., None], .5 * r) / np.maximum(K.blur(1 - m, .5 * r), 1e-3)[..., None]; n = cv2.remap(N2, ((x / r * 60 + 200 * t) % 512).astype(np.float32), ((y / r * 60) % 256).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            base = rgb * (1 - m)[..., None] + bare * m[..., None]; e1, e2 = ss((a1 - .12) / .80) * .92, ss((a2 - .02 + .10 * n * a2) / .85) * .60; g1 = soft.mean(2, keepdims=True); pale = lambda c: c * .45 + c.max(2, keepdims=True) * np.array([.52, .52, .56], np.float32); v = base * (1 - e2[..., None]) + pale(wide) * e2[..., None]; v = v * (1 - e1[..., None]) + pale(soft) * e1[..., None]; rgb = rgb * (1 - j) + v * j
    u = (t - 1.86) / .46                                                                                # 멎어 갈 때 안쪽 금빛을 한 번 훑는 빛
    if 0 < u < 1:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = (x + .5) / k - c[0], (y + .5) / k - c[1]; r = np.hypot(dx, dy); th = np.arctan2(dy, dx); d = (th - (-math.pi * 1.05 + 1.35 * math.pi * u) + math.pi) % (2 * math.pi) - math.pi; gold = np.clip((rgb[..., 0] - 1.35 * rgb[..., 2]) / np.maximum(rgb[..., 0], 1e-3) * 2.5, 0, 1) * ss((r - c[2] * .56) / 12) * ss((c[2] * S['ratio'] * 1.02 - r) / 6); rgb = rgb * (1 + (2.6 * math.sin(math.pi * u) * gold * np.exp(-(d / .20) ** 2))[..., None])
    return grit(S, L, rgb, t, rig(a))
J1, J2 = 78 / 60, 119 / 60                                    # 세상이 일어서고 감나무가 솟는 사이(swing)는 영화의 모든 장을 바로 그린다: 이은 그림이 없으니 바닥, 고리 둘레, 가는 가지가 깨끗하다
_11 = dict(scene='p11', pose=day, post=day_post, build=day_build)
SHOTS = {'out': dict(scene='p10', t=(0, T1 + .03), pose=out_pose, post=out_post, build=out_build),
         'world': dict(_11, t=(T0 - .02, J1 + .02), key=28), 'swing': dict(_11, t=(J1, J2), key=60),
         'in': dict(_11, t=(1.92, DUR))}

# ---------------------------------------------------------------- 겹치기: 대낮의 앞머리
def _noise(seed, n=512, m=256, o=(6, 14, 34)):
    rg = np.random.default_rng(seed); a = np.zeros((m, n), np.float32)
    for q in o: b = rg.standard_normal((max(q // 2, 2), q)).astype(np.float32); b = np.concatenate([b, b, b], 1); a += cv2.resize(b, (3 * n, m), interpolation=cv2.INTER_CUBIC)[:, n:2 * n] / q ** .5
    return a / a.std()
N1, N2 = _noise(3), _noise(8, o=(16, 40, 90))
def front(t):
    if t < T0: return -30.
    c = circle(t)[2]; a, b = c * .80, c * 1.06; u = (t - T0) / (TIN - T0)
    if t < TIN: return 6 + (a - 6) * (1 - (1 - u) ** 1.7) * (.35 + .65 * u)                                  # 등불 → 고리 안쪽
    if t < TX: v = (t - TIN) / (TX - TIN); return a + (b - a) * v ** 1.6                                       # 띠를 건넌다: 사람 → 돌
    v = (t - TX) / (T1 - TX); s0 = (b - a) * 1.6 / (TX - TIN) * (T1 - TX); return b + s0 * v + (980 - b - s0) * v ** 1.7
def ev(LK, t): return LK['out']['ev'] + (LK['in']['ev'] - LK['out']['ev']) * float(ss((t - T0) / (T1 - T0)))
def look(t, LK): return FL.blend(LK['out'], LK['in'], float(ss((t - T0) / (T1 - T0))))
def mix(t, G):
    g = next(iter(G.values()))['rgb']; h, w = g.shape[:2]; k = w / 1280; c = circle(t); y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y_ = (x + .5) / k - c[0], (y + .5) / k - c[1]; q = np.hypot(X, Y_); th = np.arctan2(Y_, X); E = .35 + (-.15 - .35) * float(ss((t - T0) / (T1 - T0))); L = np.zeros((h, w, 3), np.float32); D = None
    W = G.get('world' if t < J1 - 1e-6 else 'swing')
    if 'in' in G: D = G['in']['rgb']
    if W: m = float(ss((t - 1.93) / .04)); D = W['rgb'] if D is None else W['rgb'] * (1 - m) + D * m
    R = front(t); amp = .035 * max(R, 0) * min(max(R, 0) / 130, 1.) + .8; u = ((th / (2 * math.pi)) % 1) * 512; v = (t * 160 + np.clip(q - R, -200, 200) * .10) % 250; n1 = cv2.remap(N1, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); n2 = cv2.remap(N2, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); e = q - R - amp * (n1 + .5 * n2)
    if 'out' in G:
        A = G['out']['rgb']
        if 0 < R < 900: s = 26 + .10 * R; d = (.5 * s * np.exp(-((q - R - s) / s) ** 2) / np.maximum(q, 1)).astype(np.float32); A = cv2.remap(A, x - X * d * k, y - Y_ * d * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)                      # 앞머리에 밀려 휘는 밤
        L = A * 2 ** (.35 - E)
        # 등불이 별이 된다
        a = float(ss((t - .45) / .55)) ** 2; L = L + (a * (14 * np.exp(-(q / (5 + 9 * a)) ** 2) + 2.2 * np.exp(-q / (16 + 26 * a)) + .10 * np.exp(-q / 150)))[..., None] * np.array([1., .66, .30], np.float32)
        if R > 0:                                                                                         # 밤으로 새어 나가는 빛: 가까이는 불빛, 멀리는 고른 빛무리(사방으로 뻗는 빛살로 보이지 않게)
            ry = cv2.remap(N2, u.astype(np.float32), np.full_like(u, 40 + 30 * t).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); ry = ss(.35 + .45 * ry) ** 1.5; f = np.maximum(e, 0); L = L + (np.exp(-f / (10 + .07 * R)) * 1.2 + (.24 + .14 * ry) * np.exp(-f / (40 + .42 * R)))[..., None] * np.array([1., .43, .11], np.float32)
    if D is not None and R > 0:
        m = ss(.5 - e / (3 + .02 * R))[..., None]; over = 1 + 2.4 * math.exp(-((t - T0) / .20) ** 2); L = L * (1 - m) + D * 2 ** (-.15 - E) * over * m
        if 'out' in G: v2 = .10 + 1.1 * ss(.42 + .42 * n2 + .30 * n1); fade = 1 - .7 * float(ss((t - 1.3) / .22)); L = L + fade * ((np.exp(-(e / (1.8 + .006 * R)) ** 2) * 6. * v2)[..., None] * np.array([1., .88, .68], np.float32) + (np.exp(-(e / (9 + .045 * R)) ** 2) * (.7 + 1.2 * v2))[..., None] * np.array([1., .60, .24], np.float32)); core = 9 * math.exp(-R / 30.) + .9 * math.exp(-R / 90.); L = L + (core * np.exp(-(q / (10 + .85 * R)) ** 2))[..., None] * np.array([1., .85, .60], np.float32)
    return L
if __name__ == '__main__': FL.main(globals())
