"""5 → 6: 철망이 구멍에서부터 튕겨 열리고, 5장의 늑대가 그 구멍으로 우리에게 뛰어들어 코앞을 오른쪽으로 스쳐 간다(leap.py). 화면이 그의 어두운 옆구리로 꽉 찼다가 꼬리가 빠져나가면 우리는 이미 새벽 조선소의 하늘에 떠 있다:
5장의 그 달 앞에 배 한 척이 통째로 도크에 앉아 있다(골리앗 크레인이 배를 타고 넘는다). 카메라가 크레인 다리 사이를 뚫고 배 옆구리를 훑어 내려가 배 밑으로 들어가면
모로 선 프로펠러가 달이 차오르듯 둥글게 열리며 6장이 된다. 카메라 길은 way.py 하나이고, 달은 처음부터 끝까지 같은 하늘의 같은 자리에 있다"""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', Y26 + '/scenes', Y26 + '/scenes/p05', Y26 + '/scenes/p06', Y26 + '/scenes/t04', HERE]
import film as FL, alpha, blur, way, yard, leap, k26 as K, numpy as np, cv2, bpy
DUR = way.DUR; H0 = way.H0; sm = way.sm; TW = 1.365; TD = 13 / 15; W_IN = 4 / 3; W_OUT = 1.40; TR = 31 / 15; TS = .316; TL = .6                                         # 기둥이 화면을 쓸고 지나가는 때, 급강하가 시작되는 때, 6장이 시작되고 조선소가 끝나는 때, 6장에서 느려지는 때, 늑대가 화면을 꽉 채운 사이에 5장이 조선소로 바뀌는 때, 늑대를 따라 돌던 고개가 제자리에 오는 때
CUES = [(.05, 'launch', .6), (.28, 'rush', .8), (.46, 'bell', .8), (1.0, 'dive', .8), (1.16, 'rush', 1.), (TW, 'hit', .55), (1.58, 'shimmer', .8), (2.2, 'shimmer', .3)]
def thrift(k, tree=True):
    """빨리 지나가는 토막은 표본을 k 배로 줄인다(흐려져서 티가 나지 않는다). 빛 나무는 켜 둔다: 끄면 1할 남짓 싸지만 바닥에 비친 노을이 쉬는 그림과 조금 달라진다"""
    def go(S): c = K.SC().cycles; c.samples = min(c.samples, max(8, round(c.samples * k))); c.use_light_tree = tree
    return go
# ---------------------------------------------------------------- 하늘: 5장의 밤하늘과 달 → 새벽
def cam(t):
    """조선소에 들어선 뒤의 카메라: 늑대가 간 오른쪽으로 끌려가듯 돌아 way.cam 에 가라앉는다"""
    c = dict(way.cam(t)); e = min(max(TL - t, 0) / (TL - TS), 1.) ** 3; c['h'] -= 27. * e; c['roll'] = 9. * e; c['pit'] += 2.5 * e; return c
def rays_(w, h, c):
    B = way.basis(c['h'], c['pit'], c['roll']); y, x = np.mgrid[0:h, 0:w].astype(np.float32); k = 1280 / w; X = ((x + .5) * k - 640 + c['sx'] * 1280) / c['F']; Y = -((y + .5) * k - 360 - c['sy'] * 1280) / c['F']; d = X[..., None] * B[0].astype('f4') + Y[..., None] * B[1].astype('f4') + B[2].astype('f4'); return d / np.linalg.norm(d, axis=2, keepdims=True)
_R = [(-4, (.30, .165, .17)), (0, (.46, .245, .22)), (3, (.44, .235, .25)), (7, (.30, .20, .30)), (13, (.155, .15, .285)), (24, (.065, .090, .21)), (45, (.022, .036, .105)), (90, (.010, .018, .06))]
def dawn(d):
    """새벽 하늘빛: 해의 맞은편은 장밋빛 띠, 위는 푸르다"""
    e = np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1))); X = [a for a, _ in _R]; C = np.stack([np.interp(e, X, [c[i] for _, c in _R]) for i in range(3)], -1).astype(np.float32); c = np.clip(d @ yard.SUN.astype(np.float32), 0, 1)[..., None]; return C * (1 - .35 * c) + np.array([1., .42, .13], np.float32) * (c ** 6 * .55 + c ** 60 * 1.5)
_C = {}
def clouds(d):
    """옅은 새털구름의 밝기"""
    if 'n' not in _C: g = np.random.default_rng(4); n = 0; [n := n + cv2.resize(cv2.GaussianBlur(np.pad(g.normal(0, 1, (16 * k, 32 * k)).astype('f4'), 2, 'wrap'), (0, 0), .8), (1024, 512), interpolation=cv2.INTER_CUBIC) / k ** .75 for k in (1, 2, 4, 8)]; _C['n'] = (n - n.mean()) / n.std()
    a = np.degrees(np.arctan2(d[..., 0], d[..., 1])); e = np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1))); n = cv2.remap(_C['n'], ((a + 1.7 * e) * 5.2 % 1023).astype('f4'), (e * 26. % 511).astype('f4'), cv2.INTER_LINEAR); return (np.clip(n * .5 + .15, 0, 1) * np.clip(e / 4, 0, 1) * np.clip((30 - e) / 14, 0, 1)).astype('f4')
def sky(w, h, t, u=1., moonly=False):
    """(하늘, 달빛, 달이 덮는 자리). 달은 5장의 그 달이다. u 0 = 5장의 밤, 1 = 새벽"""
    import p05, moon; c = cam(t) if u else way.cam(t); q = K.SC().camera; keep = (q.location.copy(), q.rotation_quaternion.copy(), q.data.lens, q.data.shift_x, q.data.shift_y, q.data.clip_end); p05._fit(); K.camera(**way.place(c, -H0, (0, 0, 0))); mx, my, mr, mz = way.moon(c); rot = moon.facing(p05.MC, tilt=p05.TILT); on = mz > 0 and mx + mr > -40 and mx - mr < 1320 and my + mr > -40 and my - mr < 760
    M, ma = moon.disc(w, h, p05.MC, p05.MR, rot, sun=moon.SUN, gain=1.22, ss=3 if w <= 1400 else 2) if on else (np.zeros((h, w, 3), 'f4'), np.zeros((h, w), 'f4')); S = None
    if not moonly:
        S = p05.heaven(w, h, rot, (mx, my, mr), 1 - u) * (1 - u) if u < 1 else 0.
        if u > 0: d = rays_(w, h, c); D = dawn(d); S = S + (D + clouds(d)[..., None] * np.array([.30, .16, .15], 'f4')) * u
        if on: Y, X = np.mgrid[0:h, 0:w].astype('f4') * (1280 / w); S = S + u * np.exp(-(np.hypot(X - mx, Y - my) / (1.55 * mr)) ** 2)[..., None] * np.array([.10, .085, .085], 'f4')
    q.location, q.rotation_quaternion = keep[0], keep[1]; q.data.lens, q.data.shift_x, q.data.shift_y, q.data.clip_end = keep[2:]; bpy.context.view_layer.update(); return S, np.asarray(M, np.float32), np.asarray(ma, np.float32)
def withmoon(S, M, ma, u): ma = ma[..., None]; return S * (1 - ma * (1 - .90 * u)) + M * (1 - .30 * u) * (1 + u * np.array([.10, -.02, -.10], 'f4'))      # 새벽에는 달의 그늘에 하늘빛이 비친다
# ---------------------------------------------------------------- 5장 쪽: 언덕이 발밑으로 떨어진다
HO = np.array([306., 452.]); DF = 3.2; TF = .40; FENCE = Y26 + '/scenes/p05/tmp/fence-light.npz'
def zoomf(t): return math.exp(math.log(12.) * max(t, 0) / TF * (max(t, 0) / TF) ** 1.1)                                         # 철망이 커지는 배수
def gone(t): return 1 - 1 / zoomf(min(t, TF + .02))
def alone(S):
    """늑대는 leap 이 따로 그린다"""
    S['W'].skin.hide_render = True; S['W'].hair.hide_render = True
def out_pose(S, t):
    P = S['page']; S['t'] = t; P.pose(S, t); go = 11. * max(t - .05, 0) ** 2 / .1; o = P.at(HO[0], HO[1], DF) * gone(t) * .96 + np.array([.12 * go, go, .06 * go]); K.camera(**way.place(way.cam(t), -H0, o))
def out_post(S, L, t):
    P = S['page']; P._fit(); F, a = P.fore(S, L, t); h, w = L['z'].shape; q, M, ma = sky(w, h, t, 0.); return (F + withmoon(q, M, ma, 0.) * (1 - a)[..., None]).astype(np.float32)
RH = np.array([152., 122.])                                                                    # 구멍의 반 너비, 반 높이(5장의 철망 그대로)
def spring(t):
    """구멍이 얼마나 튕겨 열렸나(구멍 반지름의 배수로 더 벌어진 만큼): 넘쳤다가 떤다"""
    return 1.55 * float(sm(t, .045, .20)) + .10 * math.sin((t - .16) * 75.) * float(sm(t, .13, .17)) if t > .045 else 0.
def _hole(X, Y_, t):
    """지금 화면의 (X, Y)(구멍 반지름을 1로 잰 자리)에 와 있는 철사가 처음에 있던 자리: 구멍 둘레가 바깥으로 밀려나고 멀수록 덜 밀린다. 기둥 쪽(오른쪽)은 뻣뻣하다"""
    A = spring(t)
    if A == 0.: return X, Y_
    r = np.hypot(X, Y_) + 1e-6; th = np.arctan2(Y_, X); A = A * (1 + .16 * np.sin(3 * th + .7) + .10 * np.sin(5 * th + 2.)) * (1 - .40 * np.clip(np.cos(th), 0, 1) ** 2); A = A + .05 * float(sm(t, .07, .15)) * np.sin(5. * r - 70. * t + 2 * th); q = np.maximum(r - A, .35)
    for _ in range(5): e = A * np.exp(-np.maximum(q - 1, 0) / 2.6); q = q - (q + e - r) / np.where(q > 1, np.maximum(1 - e / 2.6, .3), 1.)
    k = np.where(r > .35 + A, np.maximum(q, .35), .35 * r / (.35 + A)) / r; th = .16 * A * np.exp(-np.maximum(q - 1, 0) / 1.2) * np.sin(4 * th + 1.); c, d = np.cos(th), np.sin(th); return k * (X * c - Y_ * d), k * (X * d + Y_ * c)
def fence(rgb, t, sh=.014):
    """철망 한 겹: 구멍에서부터 튕겨 열리면서, 구멍을 가운데로 커지며 지나간다(번짐까지)"""
    if t > TS or not os.path.exists(FENCE): return rgb
    h, w = rgb.shape[:2]
    if not hasattr(fence, 'o'): d = np.load(FENCE); fence.o = np.dstack([d['rgb'].astype(np.float32), d['a'].astype(np.float32)])
    F = fence.o; fh, fw = F.shape[:2]; B0 = way.basis(H0, way.PIT5); D = B0.T @ np.array([(HO[0] - 640) / way.F5, -(HO[1] - 360) / way.F5, 1.]); n = 1 if t < .02 else int(np.clip(3 + 110 * (zoomf(t + sh / 2) / zoomf(max(t - sh / 2, 0)) - 1) + 90 * abs(spring(t + sh / 2) - spring(t - sh / 2)), 5, 28)); acc = 0.; m = 4; y, x = np.mgrid[0:h // m + 2, 0:w // m + 2].astype(np.float32) * m * K.W / w
    for j in range(n):
        s = max(t + ((j + .5) / n - .5) * sh, 0.) if n > 1 else t; c = way.cam(s); hx, hy, _ = way._proj(c['loc'] + D * 1e5, c['loc'], c['h'], c['pit'], c['F'], c['sx'], c['sy']); a = math.radians(1.1 * math.sin(s * 46) * math.exp(-((s - .20) / .10) ** 2)); z = zoomf(s) * c['F'] / way.F5; X, Y_ = (x - hx) / z, (y - hy) / z; X, Y_ = _hole((X * math.cos(a) + Y_ * math.sin(a)) / RH[0], (-X * math.sin(a) + Y_ * math.cos(a)) / RH[1], s); u, v = ((q * r + o) * fw / K.W for q, r, o in zip((X, Y_), RH, HO)); g = lambda q: cv2.warpAffine(q.astype(np.float32), np.array([[1. / m, 0, .5 / m], [0, 1. / m, .5 / m]]), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); acc = acc + cv2.remap(F, g(u) - .5, g(v) - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    acc = acc / n; return rgb * (1 - acc[..., 3:]) + acc[..., :3]
# ---------------------------------------------------------------- 조선소
def yard_pose(S, t): K.camera(**way.place(cam(t))); S['spin'].rotation_euler[1] = turn(t); S['block'].location = yard.BLOCK + np.array([.5 * math.sin(t * 1.7), 0, 1.2 * t])
def turn(t): return math.radians(47. + 12. * (t - DUR) - 210. * (1 - float(sm(t, .9, 2.5))))
_rg = np.random.default_rng(8); _DU = np.stack([_rg.uniform(-1, 1, 260), _rg.uniform(-1, 1, 260), _rg.uniform(-1, 1, 260)], 1)
def streaks(rgb, z, t):
    """빠른 때 코앞을 스치는 먼지와 불티(카메라가 움직이는 만큼 길게)"""
    v = (way.cam(t + .004)['loc'] - way.cam(t - .004)['loc']) / .008; sp = np.linalg.norm(v); k = float(np.clip((sp - 220) / 420, 0, 1))
    if k <= 0: return rgb
    c = way.cam(t); B = way.basis(c['h'], c['pit']); cell = np.array([34., 34., 16.]); P = np.mod(_DU * cell - c['loc'] + cell, 2 * cell) - cell + c['loc']; P[:, 2] = np.abs(P[:, 2]) + .3; col = np.where((np.arange(len(P)) % 3 == 0)[:, None], np.array([[1., .50, .16]]), np.array([[.60, .44, .36]])); return K.sparks(rgb, z, P, .03, col * 17. * k, vel=np.broadcast_to(-v, P.shape), shutter=.010)
def yard_post(S, L, t):
    h, w = L['z'].shape; a = np.clip(L['a'], 0, 1); z = np.where(a > .4, np.minimum(L['z'], 9000.), 1e6).astype(np.float32); rgb = L['rgb'].astype(np.float32); P, C = yard.lamps(); d = np.linalg.norm(P - way.cam(t)['loc'], axis=1); rgb = K.sparks(rgb.copy(), z, P, .55, (C * 30. * np.clip(180 / d, .22, 3.)[:, None]).astype('f4'), soft=2.)
    f = np.array([.55 + .45 * math.sin(t * q * 41 + i * 2) * math.sin(t * q * 67 + i) for i, q in enumerate((1., 1.13, .93, 1.21, .87, 1.05))]); W = np.repeat(yard.WELD, 2, 0); rgb = K.sparks(rgb, z, W, np.tile([.5, 2.2], 6), np.tile([[.80, .91, 1.]], (12, 1)) * (np.repeat(f, 2) * np.tile([110., 60.], 6))[:, None], soft=4.); hz = np.array([.38, .215, .21], 'f4')
    H = lambda q, col: K.haze(q, np.where(a > .4, L['z'], 0.), 900., col, height=60., base=0., start=120.); k = 1 - H(np.ones((h, w, 1), 'f4'), (0., 0., 0.))[..., 0]; rgb = rgb * (1 - k[..., None]) + hz * (k * a)[..., None]
    sk, M, ma = sky(w, h, t); out = withmoon(sk, M, ma, 1.) * (1 - a[..., None]) + rgb; return streaks(out.astype(np.float32), z, t)
# ---------------------------------------------------------------- 6장 쪽
def in_pose(S, t): P = S['page']; P.pose(S, t - DUR); S['spin'].rotation_euler[1] = turn(t); K.camera(**way.place(way.cam(t)))
def in_post(S, L, t):
    P = S['page']; rgb = L['rgb']; h, w = L['z'].shape
    if t < 1.72:
        _, M, ma = sky(w, h, t, moonly=True); far = np.clip((np.minimum(L['z'], 1e4) - 1500) / 1500, 0, 1)[..., None] * (1 - float(sm(t, 1.56, 1.70)))
        if ma.max() > 0: rgb = rgb + far * M * .55 * np.array([1., .74, .52], 'f4')
    return streaks(P.post(S, dict(L, rgb=rgb.astype(np.float32)), t - DUR), np.minimum(L['z'], 3000.).astype(np.float32), t).astype(np.float32)
_Y = dict(scene='t06', module='yard', pose=yard_pose, post=yard_post); _P = dict(scene='p06', pose=in_pose, post=in_post)
# 빠르게 움직이는 토막은 열쇠 그림을 두 배로(사이 그림이 겹쳐 보이지 않게)
SHOTS = {'hill': dict(scene='p05', t=(0, 1 / 3), key=30, size=False, build=alone, pose=out_pose, post=out_post), 'leap': dict(scene='t06', module='leap', t=(0, leap.T1), key=60, size=False, pose=leap.pose, post=leap.post, cut=leap.cut),
         'land': dict(_Y, t=(.3, TL), key=30, build=thrift(.6)), 'yard': dict(_Y, t=(TL, TD), build=thrift(.75)), 'dive': dict(_Y, t=(TD, W_OUT), key=30, build=thrift(.5)),
         'hull': dict(_P, t=(W_IN, TR), key=30, build=thrift(.55), start=dict(bounces=4)), 'rest': dict(_P, t=(TR, DUR), start=dict(bounces=4))}; SHOTS = blur.use(alpha.use(SHOTS), FL.T)
# ---------------------------------------------------------------- 겹치기
def column(w, h, t, sub=48, sh=.0085):
    """코앞을 지나는 강관 기둥(오른쪽 → 왼쪽): (덮는 정도, 빛, 기둥 오른쪽인가 0..1)"""
    x = (np.arange(w, dtype=np.float32) + .5) * 1280 / w; cov = np.zeros(w, 'f4'); col = np.zeros((w, 3), 'f4'); right = np.zeros(w, 'f4')
    for j in range(sub):
        c = 640 - (t + ((j + .5) / sub - .5) * sh - TW) * 27000.; u = (x - c) / 360.; m = np.clip((1 - np.abs(u)) * 14, 0, 1); n = np.sqrt(np.clip(1 - u * u, 0, 1)); L = np.array([.015, .034, .040], 'f4') * (.25 + n[:, None]) + np.array([1.4, .56, .17], 'f4') * (.62 * np.exp(-((u + .93) / .07) ** 2) + .30 * np.exp(-((u - .9) / .06) ** 2))[:, None]; cov += m; col += L * m[:, None]; right += (u > 0)
    return cov / sub, col / sub, right / sub
THRU = .182                                                                                    # 늑대의 머리와 앞발이 철망을 지나는 때: 그 전에는 철망 뒤에, 그 뒤로는 앞에
SEAY = .70                                                                                     # 조선소 마당에 씌우는 바닷빛의 세기
def tint(rgb):
    """이미 이어 붙인 마당 그림(land·yard·dive)에 6장과 같은 색 나누기를 씌운다. hull·rest 는 p06.post 가 이미 씌웠다(이을 때마다 저절로)"""
    import p06; return p06.sea(rgb, None, SEAY)
def mix(t, G):
    i = G.get('hull') if t < TR else G.get('rest'); wf = G.get('leap'); over = lambda L: L if wf is None else L * (1 - wf['a'][..., None]) + wf['rgb']
    if t < TS: L = G['hill']['rgb']; L = fence(over(L), t) if t < THRU else over(fence(L, t) * (1 - float(sm(t, TS - .03, TS))))
    elif t < W_OUT:
        L = tint((G.get('land') if t < TL - 1e-6 else G.get('yard') if t < TD - 1e-6 else G.get('dive'))['rgb']); L = over(L * float(sm(t, TS - .001, TS + .03))) if wf is not None else L
    else: return i['rgb']
    if i is not None: h, w = L.shape[:2]; cov, col, rt = column(w, h, t); L = L * (1 - rt)[None, :, None] + i['rgb'] * rt[None, :, None]; L = L * (1 - cov)[None, :, None] + col[None]
    return L.astype(np.float32)
def look(t, LK): return LK['hill'] if t < TS else FL.blend(LK['yard'], LK['rest'], float(sm(t, 1.25, 1.5)))
if __name__ == '__main__': FL.main(globals())
