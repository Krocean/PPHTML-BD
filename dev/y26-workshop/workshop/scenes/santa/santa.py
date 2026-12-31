"""산타가 지나간다: 0.85초, 60fps, 51장, 1280x720. 왼쪽 아래 밖에서 들어와 별 (640,360) 위로 휘어(시계 방향) 오른쪽 위 밖으로 나간다.

  P santa.py keys                      열쇠 그림 여섯 장(640x360) -> look/santa-keys.jpg
  P santa.py at 24 --w 1280 --spp 12   한 장
  P santa.py all --w 1280 --spp 10     51장 -> scenes/santa/raw/ (이어서 그린다: 있는 장은 건너뛴다)
  P santa.py cook                      빛 원본에 가루와 빛 꼬리를 얹고 색/가림 폴더로 나눈다 -> color/ mask/, 그리고 deck/media/santa.mp4
  P santa.py sil 24                    그 순간의 까만 실루엣(확인용, 640) -> look/santa-sil.png
  P santa.py shadow                    옆모습 그림자 512x512 -> assets/santa-shadow.png
  P santa.py path                      썰매 날 뒤끝이 지나는 자리(px, dt 초 간격) -> path.json. 덱에서 뒤에 남는 가루를 같은 길에 깔 때 쓴다
색 폴더는 가림으로 나눈 색(가장자리 밖까지 번져 있어 테두리에 검은 띠가 없다). 가림은 덱이 smoothstep(.06,.94) 로 읽는 것을 되돌려 적는다."""
import sys, os, math, time, subprocess
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; HERE = os.environ.get('SANTA', os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [Y + '/k', os.environ.get('PEOPLE', Y + '/assets')]
import numpy as np, cv2, bpy, k26 as K, people
from mathutils import Matrix, Quaternion, Vector
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
N, FPS, LENS = 51, 60, 50.; FPX = LENS / 36 * 1280; STAR = (640., 360.)

# ---------------------------------------------------------------- 길: 화면의 px 로 적고 깊이는 크기(px/m)로 정한다
_K = [((-40., 960.), 53.), ((668., 442.), 25.), ((1560., 128.), 9.)]                                  # 썰매 가운데가 지나는 자리와 그때의 기울기(도)
def _curve():
    P = np.array([k[0] for k in _K]); A = np.radians([k[1] for k in _K]); d = np.stack([np.cos(A), -np.sin(A)], 1); L = np.linalg.norm(np.diff(P, axis=0), axis=1); u = np.r_[0, np.cumsum(L)]; q = CubicHermiteSpline(u, P, d)(np.linspace(0, u[-1], 4001)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return q, s, s[np.argmin(np.hypot(*(q - P[1]).T))]
CQ, CS, CMID = _curve()
TC = .405                                                                                             # 가운데를 지나는 순간
def _clock():
    """빠르게 -> 가운데서 느리게(0.2초) -> 빠르게"""
    t = np.linspace(-.05, .95, 5001); x = t - TC; g = np.where(x < 0, np.clip((-x - .080) / .20, 0, 1), np.clip((x - .085) / .185, 0, 1)); g = g * g * (3 - 2 * g); v = 1. + np.where(x < 0, 2.9, 4.2) * g; s = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(t))]; s -= np.interp(TC, t, s); return t, s
_T, _S = _clock(); _KV = CMID / -np.interp(0., _T, _S)                                                 # 0초에 길의 처음에 있도록
def at(t):
    """t 초의 (화면 px, 기울기 라디안, px/m)"""
    s = CMID + _KV * np.interp(t, _T, _S); p = np.array([np.interp(s, CS, CQ[:, k]) for k in (0, 1)]); e = 2.; q = np.array([np.interp(s + e, CS, CQ[:, k]) - np.interp(s - e, CS, CQ[:, k]) for k in (0, 1)])
    if s > CS[-1]: d = CQ[-1] - CQ[-2]; d /= np.linalg.norm(d); p = CQ[-1] + d * (s - CS[-1]); q = d
    if s < 0: d = CQ[1] - CQ[0]; d /= np.linalg.norm(d); p = CQ[0] + d * s; q = d
    return p, math.atan2(-q[1], q[0]), float(PchipInterpolator([-.1, 0, .22, TC, .60, .76, 1.], [92, 100, 150, 190, 146, 100, 84])(t))
def rig(t):
    """t 초의 자세 행렬(4x4). 앞 = 길의 방향, 카메라에서 조금 돌아서 있다(뒤옆이 보인다)"""
    p, th, s = at(t); f = lambda k: float(PchipInterpolator([-.1, 0, .25, TC, .58, .80, 1.], k)(t)); yaw, roll, dp = math.radians(f([6, 8, 14, 21, 30, 46, 50])), math.radians(f([-14, -14, -7, 2, 9, 16, 16])), math.radians(f([3, 3, 2, -2, -1, 3, 3]))
    th = th + dp; Rz = Matrix.Rotation(yaw, 3, 'Z'); Ry = Matrix.Rotation(-th, 3, 'Y'); Rx = Matrix.Rotation(roll, 3, 'X'); M = np.eye(4); M[:3, :3] = np.array(Ry @ Rz @ Rx); M[:3, 3] = [(p[0] - 640) / s, FPX / s, (360 - p[1]) / s]; return M
def xf(M, P): return np.asarray(P) @ M[:3, :3].T + M[:3, 3]
_TAB = {}
def rigs(t):
    """많은 순간을 한꺼번에: (n,) -> (n,3,4). 표를 한 번 만들어 두고 사이를 잇는다"""
    if not _TAB: _TAB['t'] = np.linspace(-.1, 1., 1321); _TAB['m'] = np.array([rig(x)[:3] for x in _TAB['t']])
    T, M = _TAB['t'], _TAB['m']; x = np.clip((np.asarray(t, float) - T[0]) / (T[1] - T[0]), 0, len(T) - 1.001); i = x.astype(int); f = (x - i)[:, None, None]; return M[i] * (1 - f) + M[i + 1] * f
def xfs(M, P): return np.einsum('nij,nj->ni', M[:, :, :3], np.broadcast_to(P, (len(M), 3))) + M[:, :, 3]

# ---------------------------------------------------------------- 장면
S = {}; CROP = None                                                                                  # CROP: 한 부분만 크게 볼 때
def build(w=640, spp=10, threads=3):
    K.start(w, w * 9 // 16, spp, threads=threads, world=(.010, .015, .034), bounces=4, clamp=4.); s = K.SC(); s.render.film_transparent = True; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5
    try: s.cycles.motion_blur_position = 'CENTER'
    except Exception: s.render.motion_blur_position = 'CENTER'
    K.camera((0, 0, 0), (0, 10, 0), LENS); o = people.santa('ride', 0.); S['o'] = o; o.rotation_mode = 'QUATERNION'; q0 = None; s.frame_start, s.frame_end = -2, N + 2
    for f in range(-2, N + 3):
        M = Matrix(rig(f / FPS).tolist()); q = M.to_quaternion()
        if q0 is not None and q.dot(q0) < 0: q.negate()
        q0 = q; o.location = M.to_translation(); o.rotation_quaternion = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    try: C = [c for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
    except Exception: C = list(o.animation_data.action.fcurves)
    for c in C:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    # 별이 뒤에서 비춘다(제자리). 나머지 등은 산타를 따라간다. 머리카락은 제 등을 따로 받는다(검은 채로 윤과 테두리만 빛나게)
    pick = lambda *n: [q for q in s.objects if q.parent == o and q.name.startswith(n)]; col = {}
    for k, st, who in (('hair', 'INCLUDE', pick('santa.hair')), ('rest', 'EXCLUDE', pick('santa.hair')), ('hat', 'INCLUDE', pick('santa.pom', 'santa.hatband')), ('cone', 'INCLUDE', pick('santa.hat'))):
        c = col[k] = bpy.data.collections.new('link-' + k)
        for q in who: c.objects.link(q)
        for q in c.collection_objects: q.light_linking.link_state = st
    S['star'] = K.light('AREA', (0, 15.5, .0), (0, 0, 0), e=5200, col=(1., .56, .17), size=1.4, name='star', cam=False); S['star'].visible_glossy = False; S['star'].light_linking.receiver_collection = col['rest']; S['set'] = []
    for i, (who, v, e, c, z) in enumerate((('rest', (-1.9, 3.4, 2.7), 1700, (1., .60, .20), 1.0), ('rest', (2.7, 2.9, .5), 1150, (1., .56, .18), .9), ('rest', (-3.4, -4.6, 3.4), 330, (.70, .80, 1.), 2.6), ('rest', (2.4, -4.4, -.6), 60, (1., .62, .34), 2.2),
                                             ('hair', (-.9, 4.2, 2.6), 2100, (1., .62, .24), .5), ('hair', (-.6, 3.8, -.9), 160, (1., .58, .20), .6), ('hair', (-2.2, -2.2, 5.4), 1350, (.86, .91, 1.), .5), ('hair', (.8, -5.5, .6), 60, (1., .72, .50), 1.6), ('hat', (-1.7, 3.2, 3.0), 1500, (1., .80, .50), .7), ('hat', (-2.6, -4.2, 3.4), 520, (1., .95, .86), 1.4), ('cone', (-2.0, -3.6, 4.2), 260, (1., .84, .70), 1.2))):
        l = K.light('AREA', (0, 0, 0), e=e, col=c, size=z, name='k%d' % i, cam=False); l.light_linking.receiver_collection = col[who]; S['set'].append((l, np.array(v)))
    n = K.N('mask'); S['mask'] = n.out(n('Emission', Color=(1, 1, 1), Strength=1.)); S['spp'] = spp; return S
def pose(f):
    s = K.SC(); s.frame_set(f); people.hair(f / FPS, S['o']); M = rig(f / FPS); c = xf(M, [(-.30, 0, .85)])[0]
    for l, v in S['set']: l.location = c + v; K.aim(l, c)
    K.aim(S['star'], c); s.cycles.seed = f * 13 + 5; bpy.context.view_layer.update()
def box(f, pad=26):
    """그 장에서 산타가 차지하는 네모(px). 화면 밖이면 None"""
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in K.SC().objects:
        if o.type in ('MESH', 'CURVES') and o.parent == S['o']:
            e = o.data; n = len(e.vertices) if o.type == 'MESH' else len(e.points); a = np.zeros(n * 3, np.float32); (e.vertices if o.type == 'MESH' else e.points).foreach_get('co' if o.type == 'MESH' else 'position', a); P.append(a.reshape(-1, 3)[::7])
    P = np.concatenate(P); Q = [K.px(xf(rig((f + d) / FPS), P))[0] for d in (-.25, .25)]; q = np.concatenate(Q); x0, y0, x1, y1 = *(q.min(0) - pad), *(q.max(0) + pad); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, 1280), min(y1, 720); return None if x1 - x0 < 2 or y1 - y0 < 2 else (x0, y0, x1, y1)
def shoot(f, spp=None):
    """한 장의 빛(가림이 곱해진 선형 색), 깊이, 가림. 가림은 흰 재질로 따로 그려 매끈하다"""
    s = K.SC(); vl = s.view_layers[0]; pose(f); b = CROP or box(f); h, w = s.render.resolution_y, s.render.resolution_x
    if b is None: return dict(rgb=np.zeros((h, w, 3), np.float32), z=np.full((h, w), 1e5, np.float32), a=np.zeros((h, w), np.float32)), 0.
    r = s.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0] / 1280, b[2] / 1280, 1 - b[3] / 720, 1 - b[1] / 720; t = time.time(); L = K.shoot(spp=spp or S['spp'])
    vl.material_override = S['mask']; m = s.cycles.max_bounces; s.cycles.max_bounces = 0; wd = s.world; s.world = None; hide = [l for l, _ in S['set']] + [S['star']]; [setattr(l, 'hide_render', True) for l in hide]
    try: A = K.shoot(spp=max(20, 2 * (spp or S['spp'])))
    finally: vl.material_override = None; s.cycles.max_bounces = m; s.world = wd; [setattr(l, 'hide_render', False) for l in hide]; r.use_border = False
    return dict(rgb=np.nan_to_num(L['rgb']), z=np.where(L['a'] > .02, L['z'], 1e5).astype(np.float32), a=np.clip(A['rgb'][..., 0], 0, 1)), time.time() - t

# ---------------------------------------------------------------- 가루와 빛 꼬리 (같은 순간이면 언제나 같은 그림)
def _dust(n=10500, seed=5):
    g = np.random.default_rng(seed); u = lambda a, b: g.uniform(a, b, n); tb = u(-.02, .80); k = g.choice(4, n, p=[.50, .17, .21, .12]); j = g.normal(0, 1, (n, 3)); P = np.zeros((n, 3)); V = np.zeros((n, 3)); loc = np.zeros((n, 3))
    for q, a in enumerate((np.c_[u(-.95, -.55), g.choice([-.245, .245], n), u(-.24, -.13)], np.c_[u(-.9, .6), u(-.26, .26), u(-.25, .05)], np.c_[u(-1.05, -.30), u(-.30, .20), u(.20, 1.05)], np.c_[u(-1.55, -.45), u(-.1, .1), u(.95, 1.80)])): loc[k == q] = a[k == q]
    M, M2 = rigs(tb), rigs(tb + .004); P = xfs(M, loc + j * [.03, .022, .022]); V = (xfs(M2, loc) - xfs(M, loc)) / .004
    sp = np.linalg.norm(V, axis=1, keepdims=True); V = V * u(.02, .24)[:, None] + g.normal(0, 1, (n, 3)) * (.35 + .034 * sp) * u(.25, 1.25)[:, None]; big = g.random(n) < .035
    return dict(tb=tb, P=P, V=V, life=u(.14, .60) * np.where(g.random(n) < .12, 1.4, 1.), size=np.exp(g.normal(math.log(.0060), .45, n)) * np.where(big, 2.3, 1.), pw=np.exp(g.normal(-.25, .85, n)) * np.where(big, 4.5, 1.), ph=g.random(n) * 6.28, fr=u(9, 22), ice=g.random(n) < .12, sw=g.random((n, 3)) * 6.28)
def _where(D, t):
    a = t - D['tb']; m = (a > 0) & (a < D['life']); a = a[m][:, None]; tau = .16; P = D['P'][m] + D['V'][m] * tau * (1 - np.exp(-a / tau)); P[:, 2] -= .9 * a[:, 0] ** 2; w = D['sw'][m]; r = .11 * np.clip(a / .3, 0, 1.5) ** 1.3; P += r * np.sin(w + a * [7., 6., 8.]); V = D['V'][m] * np.exp(-a / tau); V[:, 2] -= 1.8 * a[:, 0]; return m, a[:, 0], P, V
def sparkle(L, Z, t, cov, k=1.):
    """가루 + 날이 그은 두 줄의 빛 + 옅은 금빛 안개. 끝나기 전에 모두 사라진다"""
    Z = cv2.medianBlur(Z.astype(np.float32), 5)                                                        # 머리카락 올 사이로 가루가 부스러져 보이지 않게
    if 'D' not in S: S['D'] = _dust(); S['mist'] = np.random.default_rng(8).normal(0, 1, (400, 5))
    D = S['D']; end = max(1 - np.clip((t - .725) / .105, 0, 1) ** 1.2, 0.) ** 1.3; m, a, P, V = _where(D, t); u = a / D['life'][m]; tw = .40 + .60 * np.sin(D['ph'][m] + D['fr'][m] * a * 6.28) ** 2; b = 30. * k * end * D['pw'][m] * (1 - u) ** 1.6 * np.minimum(1, a / .008 + .3) * tw; c = K.fire(.02 + .50 * u); ice = D['ice'][m]; c[ice] = (.80, .90, 1.); b[ice] *= .5
    _, z = K.px(P); near = np.clip((FPX / np.maximum(z, 1.)) / 190., .3, 1.2); K.sparks(L, Z, P, D['size'][m], c * (b * near ** 2)[:, None], vel=V, shutter=.5 / FPS, soft=.12, minpx=.60)
    # 안개: 날과 옷자락 뒤로 번지는 금빛
    q = S['mist']; ts = np.linspace(-.02, .80, len(q)); a = t - ts; m = (a > 0) & (a < .42); M = xfs(rigs(ts), np.stack([-.85 + .10 * q[:, 0], .10 * q[:, 1], -.12 + .16 * np.abs(q[:, 2]) + .55 * (np.arange(len(q)) % 4 == 0)], 1))[m]
    if len(M): a = a[m]; w = np.linalg.norm(np.gradient(K.px(xfs(rigs(ts), (-.8, 0, -.1)))[0], axis=0), axis=1)[m]; K.sparks(L, Z, M + q[m][:, 2:5] * .10 * a[:, None] / .3, .085 + .42 * a, np.array([1., .52, .15]) * (w * 5.2 * k * end * np.exp(-a / .13) * (1 - a / .43) * np.minimum(a / .02, 1))[:, None], soft=.5)
    # 날 두 줄: 태어난 순간을 촘촘히 놓아 이어진 선으로
    ts = np.linspace(max(t - .44, -.03), t, 3000); age = t - ts; R = rigs(ts)
    for sy, g0 in ((-.245, 1.), (.245, .55)):
        P = xfs(R, (-.80, sy, -.165)); P[:, 2] -= .5 * age ** 2; q_, z = K.px(P); d = np.linalg.norm(np.gradient(q_, axis=0), axis=1); b = k * end * g0 * (np.exp(-age / .035) + .42 * np.exp(-age / .15)) * (1 - age / .45).clip(0) * d * 2.4; K.sparks(L, Z, P, .0068, K.fire(np.clip(age / .60, 0, .55)) * b[:, None], soft=.12, minpx=.75)
    # 별 앞을 지나는 순간: 가려진 별빛이 윤곽 둘레로 쏟아진다
    e = math.exp(-((t - .445) / .062) ** 2)
    if e > .012: h, w = cov.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(x - STAR[0] * w / 1280, y - STAR[1] * w / 1280) * 1280 / w; G = ((9. * np.exp(-(r / 20) ** 2) + .42 * np.exp(-(r / 80) ** 2)) * e * k * (1 - cov))[..., None] * np.float32([1., .70, .34]); L += .20 * G + K.rays(G.astype(np.float32), STAR, 1.5, .70, .968, 60, (1., .74, .40))
    return L

def hairline(L, t, gain=2.4):
    """머리카락 자리에서만 테두리의 금빛과 윤을 더 살린다(검은 속은 그대로 검다)"""
    h, w = L['a'].shape; H = people._santa_dyn(t, 'ride')['hair'][::3] @ people._SW.T; m = np.zeros((h, w), np.float32)
    for d in (-.25, 0., .25):
        q = K.px(xf(rig(t + d / FPS), H.reshape(-1, 3)))[0].reshape(len(H), -1, 2) * w / 1280; I = np.zeros((h, w), np.uint8); cv2.polylines(I, list(np.round(q * 8).astype(np.int32)), False, 255, 1, cv2.LINE_AA, 3); m += K.blur(I.astype(np.float32) / 255, 1.6 * w / 1280)
    m = np.clip(m * .9, 0, 1); c = L['rgb']; lum = c.max(2); u = np.clip((c[..., 1] / np.maximum(c[..., 0], 1e-5) - .28) / .20, 0, 1); e = m * u * u * (3 - 2 * u); v = np.clip((lum - .020) / .075, 0, 1); v = v * v * (3 - 2 * v); k = 1 + e * ((gain - 1) * v * np.clip(1.25 - lum / .40, 0, 1) - .10 * (1 - v)); B = K.blur(np.minimum(lum, .6) * m, 7. * w / 1280) / np.maximum(K.blur(m, 7. * w / 1280), .08); B = np.clip((B - .045) / .10, 0, 1); k = k * (1 - .72 * e * B * B * (3 - 2 * B)); g = (e * v)[..., None];                                                                                  # 넓게 누렇게 뜬 곳은 누르고 가는 금선만 남긴다
    L['rgb'] = c * k[..., None] * (1 - g + g * np.float32([1.10, .93, .62])); return L

def strandlight(L, t, k=.80):
    """긴 머리의 결: 가닥마다 빛(앞의 금빛 별, 위의 찬 빛)을 받아 반들거린다. 그려 둔 그림에서는 검은 덩어리라 밤하늘에 묻힌다. 가닥 자리는 그때의 머리 그대로"""
    h, w = L['a'].shape; q_ = w / 1280; H = people._santa_dyn(t, 'ride')['hair'][::2] @ people._SW.T; n, m = H.shape[:2]; g = np.random.default_rng(3); r1 = g.random(n); c0 = H[:, 0]; cl = .5 + .5 * np.sin(c0 @ np.array([310., 190., 240.]) + 2.4 * np.sin(c0 @ np.array([90., 170., 60.])))      # 다발마다 밝기가 다르다
    u = np.linspace(0, 1, 130); x = u * (m - 1); i = np.minimum(x.astype(int), m - 2); f = (x - i)[None, :, None]; P = H[:, i] * (1 - f) + H[:, i + 1] * f; A = np.zeros((h, w, 3), np.float32); W = np.zeros((h, w), np.float32)
    for d in (-.25, 0., .25):
        M = rig(t + d / FPS); X = xf(M, P.reshape(-1, 3)).reshape(n, -1, 3); T = np.gradient(X, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); V = -X / np.linalg.norm(X, axis=2, keepdims=True); I = 0.
        for pos, col, e, pw in (((.9, 13., -.3), (1., .36, .10), .95, 52.), ((-3.4, 5.4, 6.2), (1., .62, .42), .55, 70.), ((-5.0, 9.0, -1.0), (1., .46, .18), .42, 34.)):
            D = np.array(pos) - X; D /= np.linalg.norm(D, axis=2, keepdims=True); tl, tv = (T * D).sum(2), (T * V).sum(2); sl, sv = np.sqrt(np.maximum(1 - tl ** 2, 0)), np.sqrt(np.maximum(1 - tv ** 2, 0)); sp = np.maximum(sl * sv - tl * tv, 0) ** pw; I = I + e * (.010 * sl + .30 * sp)[..., None] * np.float32(col)
        b = (.06 + 1.25 * cl[:, None] ** 4 + .9 * r1[:, None] ** 6) * (.35 + .65 * np.clip(u * 5, 0, 1))[None] * (1 + .9 * np.clip((u - .72) / .28, 0, 1) ** 2)[None]; I = I * b[..., None]; p, z = K.px(X.reshape(-1, 3)); p = p.reshape(-1, 2) * q_; z = np.asarray(z).reshape(-1); ix = np.round(p).astype(int); ok = (ix[:, 0] >= 0) & (ix[:, 0] < w) & (ix[:, 1] >= 0) & (ix[:, 1] < h); ix = ix[ok]; z = z[ok]; J = I.reshape(-1, 3)[ok]; lin = ix[:, 1] * w + ix[:, 0]
        near = np.full(h * w, 1e9); np.minimum.at(near, lin, z); wt = np.exp(-np.clip(z - near[lin], 0, 1) / .035) * (z < L['z'].reshape(-1)[lin] + .10)                                             # 앞의 가닥이 뒤의 가닥을 가린다. 모자와 옷 뒤는 안 보인다
        W += np.bincount(lin, wt, h * w).reshape(h, w).astype(np.float32); A += np.stack([np.bincount(lin, wt * J[:, j], h * w).reshape(h, w) for j in range(3)], 2).astype(np.float32)
    s = .75 * q_; A = K.blur(A, s); W = K.blur(W, s); cov = np.clip(W * 2.4, 0, 1)[..., None]; C = A / np.maximum(W, 1e-4)[..., None]; L['rgb'] = L['rgb'] + k * C * cov * np.clip(L['a'], 0, 1)[..., None]; return L

# ---------------------------------------------------------------- 색과 가림으로 나누기
LOOK = dict(ev=0., bloom=.16, thresh=.9, bsize=1.1, vignette=0., power=1.14, sat=1.18)
def split(L):
    """화면값의 색(가림으로 나눈 것), 가림, 까만 배경에 얹은 모습"""
    P = K.finish(L['rgb'].astype(np.float32), **LOOK); cov = L['a']; A = np.maximum(cov, P.max(2)); A = np.where(A < .004, 0, A); C = P / np.maximum(A, 1e-3)[..., None]; w = np.clip((A - .02) / .10, 0, 1)[..., None]; acc = P * 1.; al = A[..., None] * 1.; F = np.zeros_like(P); left = np.ones_like(w)
    for s in (2., 5., 12., 30., 80.):                                                                 # 가림 밖으로 색을 번지게 해 둔다
        n = K.blur(acc, s); d = K.blur(al[..., 0], s)[..., None]; q = np.clip(d * 25, 0, 1); F += left * q * n / np.maximum(d, 1e-5); left = left * (1 - q)
    return np.clip(C * w + F * (1 - w), 0, 1), A, P
def enc(A): x = np.clip(A, 0, 1); y = .5 - np.sin(np.arcsin(1 - 2 * x) / 3); return np.where(x <= .004, 0., .06 + .88 * y)      # 덱의 smoothstep(.06,.94) 을 거꾸로
def seen(m): x = np.clip((m - .06) / .88, 0, 1); return x * x * (3 - 2 * x)                            # 덱이 가림을 읽는 법 그대로
def star_bg(h, w):
    """시험용 배경: 칠흑 + 별"""
    B = np.zeros((h, w, 3), np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32); k = w / 1280; r = np.hypot(x - STAR[0] * k, y - STAR[1] * k) / k; B += (np.exp(-(r / 3.2) ** 2)[..., None] * [1, .92, .70] + .22 * np.exp(-r / 16)[..., None] * [1., .62, .25]); return np.clip(B, 0, 1)
def over(C, A, B): return C * A[..., None] + B * (1 - A[..., None])
def raw(f): return f'{HERE}/raw/{f:03d}.npz'
def load(p, w=1280):
    """그려 둔 빛 원본. 빨리 지나가는 장은 작게 그려 두고 여기서 키운다(어차피 움직임에 번진다)"""
    d = np.load(p); L = dict(rgb=d['rgb'].astype(np.float32), z=d['z'].astype(np.float32), a=d['a'].astype(np.float32)); h = w * 9 // 16
    if L['a'].shape[1] != w: L['rgb'] = np.maximum(cv2.resize(L['rgb'], (w, h), interpolation=cv2.INTER_CUBIC), 0); L['a'] = np.clip(cv2.resize(L['a'], (w, h), interpolation=cv2.INTER_CUBIC), 0, 1); L['z'] = cv2.resize(L['z'], (w, h), interpolation=cv2.INTER_NEAREST)
    return L
def shadow(out, size=512, f=24):
    """1장의 벽에 드물게 비칠 그림자: 영화의 가운데 순간과 똑같은 실루엣. 흰 바탕에 까만색"""
    build(640, 48, 3); s = K.SC(); s.render.use_motion_blur = False; s.view_layers[0].material_override = S['mask']; s.world = None; s.cycles.max_bounces = 0
    for l in [l for l, _ in S['set']] + [S['star']]: l.hide_render = True
    pose(f); b = box(f, 4); w = max(b[2] - b[0], b[3] - b[1]) * 1.07; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; k = size * 2 / w; W2 = round(1280 * k); H2 = W2 * 9 // 16; r = s.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0] / 1280, b[2] / 1280, 1 - b[3] / 720, 1 - b[1] / 720
    A = np.clip(K.shoot(w=W2, h=H2)['rgb'][..., 0], 0, 1); A = np.pad(A, 2 * size); x, y = int((cx - w / 2) * k) + 2 * size, int((cy - w / 2) * k) + 2 * size; A = cv2.resize(A[y:y + 2 * size, x:x + 2 * size], (size, size), interpolation=cv2.INTER_AREA); cv2.imwrite(out, ((1 - A) * 255).round().astype(np.uint8)); print(out, A.shape, '덮은 넓이 %.1f%%' % (A.mean() * 100))
def sil(F, w, out):
    """확인용: 흰 바탕에 까만 실루엣(영화의 그 순간 그대로, 흐림 없이)"""
    build(w, 12, 3); s = K.SC(); s.render.use_motion_blur = False; s.view_layers[0].material_override = S['mask']; s.world = None; s.cycles.max_bounces = 0; I = []
    for l in [l for l, _ in S['set']] + [S['star']]: l.hide_render = True
    for f in F: pose(f); L = K.shoot(); I.append(1 - np.clip(L['rgb'][..., 0], 0, 1)); print(f, '%.1f초' % L['sec'], flush=True)
    cv2.imwrite(out, (np.concatenate(I, 0) * 255).astype(np.uint8))
def main():
    import argparse; p = argparse.ArgumentParser(); p.add_argument('what'); p.add_argument('f', nargs='*'); p.add_argument('--w', type=int, default=640); p.add_argument('--spp', type=int, default=8); p.add_argument('--threads', type=int, default=3); p.add_argument('--out', default=''); p.add_argument('--crop', default=''); p.add_argument('--crf', type=int, default=21); a = p.parse_args(); global CROP; CROP = tuple(float(x) for x in a.crop.split(',')) if a.crop else None; h = a.w * 9 // 16; os.makedirs(HERE + '/raw', exist_ok=True)
    if a.what in ('keys', 'at'):
        F = [int(x) for x in a.f] or [8, 15, 21, 26, 33, 41]; t0 = time.time(); build(a.w, a.spp, a.threads); print('만들기 %.1f초' % (time.time() - t0), flush=True); I = []
        for f in F:
            L, sec = shoot(f); CROP or np.savez(f'{HERE}/raw/t{a.w}-{f:03d}.npz', rgb=L['rgb'].astype(np.float16), z=L['z'], a=L['a']); sparkle(L['rgb'], L['z'], f / FPS, L['a']); C, A, P = split(L); I.append(over(C, A, star_bg(h, a.w))); print(f, '%.1f초' % sec, flush=True); k = a.w / 1280; K.save(I[-1] if not CROP else I[-1][int(CROP[1] * k):int(CROP[3] * k), int(CROP[0] * k):int(CROP[2] * k)], f'{Y}/look/santa-{f:02d}{"c" if CROP else ""}.jpg', 94)
        if len(F) > 1: I += [np.zeros_like(I[0])] * (-len(I) % 2); K.save(np.concatenate([np.concatenate(I[i:i + 2], 1) for i in range(0, len(I), 2)]), a.out or f'{Y}/look/santa-keys.jpg', 92)
    elif a.what == 'recook':                                                                          # 이미 그린 열쇠 그림에 가루와 색만 다시
        F = [int(x) for x in a.f] or [8, 15, 21, 26, 33, 41]; K.start(64, 36, 1); K.camera((0, 0, 0), (0, 10, 0), LENS); I = []
        for f in F: L = load(f'{HERE}/raw/t{a.w}-{f:03d}.npz', a.w); sparkle(L['rgb'], L['z'], f / FPS, L['a']); C, A, P = split(L); I.append(over(C, A, star_bg(h, a.w))); K.save(I[-1], f'{Y}/look/santa-{f:02d}.jpg', 94)
        I += [np.zeros_like(I[0])] * (-len(I) % 2); K.save(np.concatenate([np.concatenate(I[i:i + 2], 1) for i in range(0, len(I), 2)]), a.out or f'{Y}/look/santa-keys.jpg', 92)
    elif a.what == 'all':
        F = [f for f in ([int(x) for x in a.f] or range(N)) if not os.path.exists(raw(f))]; t0 = time.time(); build(a.w, a.spp, a.threads); print('만들기 %.1f초' % (time.time() - t0), flush=True)
        for f in F:
            if os.path.exists(raw(f)): continue
            L, sec = shoot(f); np.savez(raw(f) + '.part.npz', rgb=L['rgb'].astype(np.float16), z=L['z'], a=L['a']); os.replace(raw(f) + '.part.npz', raw(f)); print(f, '%.1f초' % sec, round(time.time() - t0), flush=True)
    elif a.what == 'path':
        import json; K.start(64, 36, 1); K.camera((0, 0, 0), (0, 10, 0), LENS); q = K.px(xfs(rigs(np.arange(0, .8501, .025)), (-.80, 0, -.165)))[0]; json.dump(dict(dt=.025, tail=[[int(x), int(y)] for x, y in q.round()]), open(HERE + '/path.json', 'w'))
    elif a.what == 'part':                                                                            # cook 이 나눠 부르는 일: 몇 장의 색과 가림
        K.start(64, 36, 1); K.camera((0, 0, 0), (0, 10, 0), LENS)
        for f in [int(x) for x in a.f]: L = strandlight(hairline(load(raw(f)), f / FPS), f / FPS); sparkle(L['rgb'], L['z'], f / FPS, L['a']); C, A, P = split(L); K.save(C, f'{HERE}/color/{f:03d}.png'); K.save(np.repeat(enc(A)[..., None], 3, 2), f'{HERE}/mask/{f:03d}.png'); print(f, flush=True)
    elif a.what == 'cook':
        [os.makedirs(HERE + d, exist_ok=True) for d in ('/color', '/mask')]; q = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'part', *map(str, range(k, N, 3))]) for k in range(3)]; assert not any([x.wait() for x in q]); pv = []
        for f in range(0, N, 2): C, m = [cv2.resize(cv2.imread(f'{HERE}/{d}/{f:03d}.png')[..., ::-1], (426, 240), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 for d in ('color', 'mask')]; pv.append(over(C, seen(m[..., 0]), star_bg(240, 426)))
        pv += [np.zeros_like(pv[0])] * (-len(pv) % 5); K.save(np.concatenate([np.concatenate(pv[i:i + 5], 1) for i in range(0, len(pv), 5)]), f'{Y}/look/santa-sheet.jpg', 88); subprocess.run([sys.executable, Y + '/tools/media.py', 'santa', HERE + '/color', HERE + '/mask', a.out or Y + '/deck/media/santa.mp4', '--crf', str(a.crf)], check=True)
    elif a.what == 'sil': sil([int(x) for x in a.f] or [24], a.w, a.out or Y + '/look/santa-sil.png')
    elif a.what == 'shadow': shadow(a.out or Y + '/assets/santa-shadow.png')
    else: raise SystemExit(__doc__)
if __name__ == '__main__': main()
