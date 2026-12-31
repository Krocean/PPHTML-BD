"""t03 (2장 → 3장): 맨 앞 0 이 몸을 틀며 기우뚱, 코코아 가루를 튀기며 바퀴처럼 굴러온다 → 우리를 타고 넘는다(쿵): 둥글고 짙은 아랫자락이 화면 위로 걷혀 올라간다 → 그 밑에 남은 자국이 곧 하프파이프다. 쏟아지던 코코아 가루는 눈가루로 바뀐다 → 눈보라를 뚫고 미끄러져 내려앉는 동안, 선수의 빛이 시계 방향으로 돌아 원을 닫는다"""
import sys, math; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p02', Y + '/scenes/p03', Y + '/scenes/t03']
import rimfix as RF, film as FL, k26 as K, people, numpy as np, cv2, bpy
from mathutils import Matrix, Vector
nz = people.noise
DUR = 2.5; HIT = .88; SWAP = .82; GONE = 1.07; BURST = 1.24; SPLIT = 10 / 15            # 공이 우리를 타고 넘는 순간, 둘레가 사막에서 파이프로 바뀌는 순간(공이 화면을 다 덮었을 때), 아랫자락이 화면을 벗어난 뒤, 눈구름을 뚫는 순간, 여기부터는 확대가 빨라 60장/초를 모두 그린다
CUES = [(.02, 'roll', .5), (.34, 'roll', .9), (HIT, 'hit', 1.), (.94, 'snow', .4), (BURST, 'snow', 1.), (BURST + .04, 'rush', .9), (1.62, 'rush', .6), (1.88, 'launch', .3), (2.30, 'shimmer', .8)]      # 1.88 선수가 왼쪽 턱을 박차고 난다, 2.30 원이 닫힌다
def ss(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
_h = {}
# ================================================================ 나가는 쪽: 굴러와 타고 넘는 0
from scipy.interpolate import PchipInterpolator
C0 = np.array([11.86, 38.20]); E1 = np.array([-.2, 2.2]); LN = float(np.linalg.norm(E1 - C0)); D_ = (E1 - C0) / LN; BR = 12.                # 떠나는 자리, 우리의 자리, 굴러올 길
way = PchipInterpolator((-1., .0, .05, .28, .48, .66, .80, .88, 1.00, 1.08, 1.2, 1.6), (0., 0., .0, 2.4, 10.5, 20.5, 27.6, 30.6, 34.8, 37.6, 41.5, 54.))     # 굴러온 길이(m)
def spin(t): z = ss(-.08, .48, 0.); return (ss(-.08, .48, t) - z) / (1 - z)                  # 몸 트는 비율(누르자마자 움직인다)
def hop(t):
    """바닥에서 뜬 높이: 우리 앞의 둔덕을 타고 튀어 올라 머리 위로 넘는다"""
    q = (LN - float(way(t))) / 9.5; return 0. if q >= 1 else 4.4 * (1 - q * q) ** .9 if q > 0 else 4.4 - 1.9 * q
def turn(ax, a): return np.array(Matrix.Rotation(a, 3, Vector(tuple(ax))))
def ball(S, t):
    """0 의 자리와 몸: 자른 면을 옆으로 보내며 바퀴처럼 굴러온다. 굴러오는 동안 자른 면이 우리 쪽으로 기울어 속이 내내 보인다"""
    q = S['q']; X = float(way(t)); a = float(spin(t)); u = min(t / .42, 1.); lean = math.radians(9.) * math.sin(math.pi * u) ** 2; th = X / q['R']; Sq = q['Sq'] * (1 - a) + np.eye(3) * q['s1'] * a
    b = math.radians(33. - 18. * float(ss(.52, .80, t))); n1 = turn(q['ax'], -q['th0']) @ (-q['ax'] * math.cos(b) + np.array([*D_, 0.]) * math.sin(b)); tw = np.cross(q['n0'], n1); an = math.atan2(np.linalg.norm(tw), float(q['n0'] @ n1)); M = np.eye(4); M[:3, :3] = Sq @ turn((0, 1, 0), lean) @ turn(q['ax'], th) @ turn(tw / np.linalg.norm(tw), an * a) @ q['Q']; xy = q['c0'][:2] + D_ * X; M[:3, 3] = [xy[0] + q['R'] * math.sin(lean) * .5, xy[1], q['c0'][2] + (q['R'] - q['c0'][2]) * min(X / 12., 1.) + hop(t)]; return M
KC = [(0, (0, 0), 0., 0.), (.42, (.2, -.3, 4.3), 12., 10.6), (.80, (-.15, 1.5, 2.7), 18.5, 12.), (.95, (-.2, 3.0, 2.6), 18.5, 12.), (1.12, (-.2, 5.5, 2.6), 18.5, 11.)]
def cam_out(t):
    import p02 as B; k = 1.0 * FL.ease(t, HIT - .05, HIT + .02, 2.) * math.exp(-max(t - HIT, 0) / .07); A = [(0, B.CAM)]
    for x, p, yw, pt in KC[1:]: yw, pt = math.radians(yw), math.radians(pt); A.append((x, dict(loc=p, look=tuple(np.array(p) + 10 * np.array([math.sin(yw) * math.cos(pt), math.cos(yw) * math.cos(pt), math.sin(pt)])), lens=24., shift=(0, 0))))
    c = FL.fly(A, t); c['loc'] = (c['loc'][0], c['loc'][1], c['loc'][2] - .22 * k); return c
def out_build(S):
    B = S['page']; e = S['zeroA']; A = np.array(e.matrix_world); L = A[:3, :3]; w, V = np.linalg.eigh(L @ L.T); w = np.sqrt(w); P = V @ np.diag(w) @ V.T; c0 = A[:3, 3].copy(); s1 = float(np.sort(w)[1]); Q = np.linalg.inv(P) @ L; n0 = -Q[:, 1] / np.linalg.norm(Q[:, 1]); d = np.array([*D_, 0.]); ax = np.array([-d[1], d[0], 0.])
    S['q'] = dict(Q=Q, Sq=P, c0=c0, d=D_, len=LN, R=s1, s1=s1, ax=ax, n0=n0, th0=float(way(.52)) / s1); print('  굴러올 거리 %.1f m, 도는 각 %.0f도' % (LN, math.degrees(LN / s1)))
    sk = next(c for c in e.children if c.name.startswith('skin')); me = sk.data; v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); me.calc_loop_triangles(); tr = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', tr); S['hull'] = (sk, v.reshape(-1, 3).astype(float), tr.reshape(-1, 3))      # 윤곽을 다시 그을 그물
    S['lead'] = B.linked(K.light('SUN', (30, -10, 30), (0, 0, 0), e=0., col=(1., .74, .45), size=9., name='lead', cam=False), recv=list(e.children)); S['lit'] = bpy.context.scene.world.node_tree.nodes['lit']; S['lit0'] = S['lit'].inputs[3].default_value
    # 비켜 뛰는 사람들
    Pq = np.array([o.location for o in S['queue']]); r = np.random.default_rng(3); rel = Pq[:, :2] - c0[:2]; al = rel @ D_; sd = np.array([-D_[1], D_[0]]); lat = rel @ sd; need = 8.4 + r.uniform(0, 3.2, len(Pq)); go = (al > -7) & (al < LN + 3) & (np.abs(lat) < need); S['dodge'] = dict(P=Pq, R=np.array([o.rotation_euler for o in S['queue']]), go=go, by=np.where(go, np.sign(lat) * (need - np.abs(lat)), 0.)[:, None] * sd, t0=r.uniform(.02, .16, len(Pq)) + np.clip(al, 0, 30) * .006, far=np.linalg.norm(rel, axis=1), ph=r.uniform(0, 1, len(Pq))); print('  비켜 뛰는 사람', int(go.sum()), '/', len(Pq))
def cover_build(S):
    """화면을 다 덮은 뒤에는 과자만 그린다: 둘레는 비워 두고(투명) 그 자리에 3장이 보인다"""
    out_build(S); own = set(S['zeroA'].children_recursive); S['rest'] = [(o, o.hide_render) for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVES', 'CURVE') and o not in own]
def out_pose(S, t):
    """껍질을 비추는 빛은 카메라의 오른쪽 위에서 낮게 스친다. 넘어가는 동안 따뜻한 빛이 밤의 푸른빛으로 식는다"""
    S['page'].pose(S, 0.); K.camera(**cam_out(t)); S['zeroA'].matrix_world = Matrix(ball(S, t).tolist()); on = float(ss(.34, .74, t)); w = float(ss(.90, 1.06, t)); C = np.array(K.SC().camera.matrix_world)[:3, :3]; v = C @ np.array([.66, .10 - .50 * w, .52]); o = S['lead']; o.rotation_euler = Vector(-v).to_track_quat('-Z', 'Y').to_euler(); o.data.color = tuple(np.array([1., .80, .58]) * (1 - w) + np.array([.60, .80, 1.]) * w); o.data.energy = on * 19.; S['lit'].inputs[3].default_value = S['lit0'] * (1 - .45 * float(ss(.70, 1.0, t)))
    away = t >= SWAP - 1e-6; K.SC().render.film_transparent = bool(away and S.get('rest'))
    for o, h in S.get('rest', []): o.hide_render = h or away
    q = S['dodge']; u = np.clip((t - q['t0']) / .34, 0, 1); k = 1 - (1 - u) ** 2.2; X = q['P'][:, :2] + q['by'] * k[:, None]; hp = q['go'] * np.sin(np.pi * u) * (.8 + q['ph'] * .7); sh = np.clip((t - .10 - q['far'] / 85) / .30, 0, 1); sh2 = np.clip((t - .46 - q['far'] / 95) / .26, 0, 1); hp = hp + (~q['go']) * (np.sin(np.pi * sh) * .22 + np.sin(np.pi * sh2) * .38) * (.4 + q['ph'])
    for i, o in enumerate(S['queue']): o.location = (X[i, 0], X[i, 1], q['P'][i, 2] + hp[i]); o.rotation_euler = (q['R'][i, 0], q['R'][i, 1] - q['go'][i] * .5 * math.sin(math.pi * u[i]) * np.sign(q['by'][i, 0]) * -1, q['R'][i, 2])
def puffs(rgb, Z, P, size, rad, tint, soft=1.5, big=230):
    """부연 덩어리 가루: rad = 한가운데의 밝기"""
    f = K.SC().camera.data.lens / 36 * 1280; q, z = K.px(P); r = size * f / np.maximum(z, .1); ok = (z > 2.) & (r < big) & (r > .4); return K.sparks(rgb, Z, P[ok], size[ok], (np.asarray(tint)[None] * (rad * np.pi * r * r / .55 * .55)[:, None])[ok].astype(np.float32), soft=soft) if ok.any() else rgb
def tidy(S, L, t):
    """열쇠 사이의 장에서만: 굴러오는 공의 윤곽에 흩어진 점(보풀, 겹줄)을 지운다. 떠나는 순간에는 서서히 듣는다"""
    if not S.get('fast') or 'hull' not in S or not .03 < t < SPLIT: return L                                    # SPLIT 부터는 모든 장을 그리므로 흠이 없고, 공이 렌즈에 닿아 그물로 윤곽을 잴 수도 없다
    o, v, tr = S['hull']; c = K.SC().camera; rgb, z = RF.fix(L['rgb'].astype(np.float32), L['z'].astype(np.float32), v, tr, np.array(o.matrix_world), np.array(c.matrix_world), (c.data.lens, c.data.shift_x, c.data.shift_y), float(ss(.03, .16, t))); return dict(L, rgb=rgb, z=z)
def out_post(S, L, t):
    """바퀴가 지나간 자리에서 코코아 가루가 양옆으로 튄다"""
    if t >= SWAP - 1e-6: return (L['rgb'] * (L['z'] < 9e4)[..., None]).astype(np.float32)
    L = tidy(S, L, t); rgb = S['page'].post(S, L, 0.); Z = L['z']; M = [np.zeros_like(rgb), np.zeros_like(rgb)]; q = S['q']; r = np.random.default_rng(7); d = np.array([*D_, 0.]); e = np.array([-d[1], d[0], 0.]); up = np.array([0, 0, 1.])
    for n, kind in ((14000, 0), (1500, 1)):
        tb = np.where(r.random(n) < .30, r.random(n) * .16, .10 + r.random(n) * .70); a = t - tb; life = r.uniform(.35, 1.0, n); lat = r.normal(0, 3.6, n); al = r.normal(1., 2.4, n); c = C0 + D_ * way(tb)[:, None]; sp = (way(tb + .02) - way(tb - .02)) / .04; g = r.random((n, 4)); V = e * (np.sign(lat) * (3 + 11 * g[:, 0] ** 2) * (.7 + sp / 45))[:, None] + d * (r.normal(1., 3., n) + sp * .25 * g[:, 3])[:, None] + up * ((1.5 + 9 * g[:, 1] ** 1.6) * (.7 + sp / 60))[:, None]
        ok = (a > 0) & (a < life)
        if not ok.any(): continue
        dr = 1.7 if kind == 0 else 2.6; G = (1 - np.exp(-dr * a)) / dr; P = np.c_[c, 0 * tb + .15] + d * al[:, None] + e * lat[:, None] + V * G[:, None] - up * (5.5 * a * a * (kind == 0))[:, None]; P[:, 2] = np.maximum(P[:, 2], .05); f = (1 - a / life) * np.minimum(a / .04, 1)
        if kind == 0: K.sparks(M[0], Z, P[ok], .030 + .07 * g[ok, 2] ** 3, (np.ones(3) * (f * r.pareto(1.8, n).clip(.1, 9) * 1.5)[:, None])[ok].astype(np.float32), vel=(V * np.exp(-dr * a)[:, None])[ok], shutter=1 / 160, soft=.4)
        else: puffs(M[1], Z, P[ok], (.6 + 1.6 * g[ok, 2] + 3.4 * a[ok]), f[ok] * .10 * (.4 + g[ok, 3]), (1., 1., 1.))
    for m, c in zip(M[::-1], ((.86, .50, .28), (.30, .135, .058))): k = 1 - np.exp(-m); rgb = rgb * (1 - k) + k * np.array(c, np.float32)          # 부연 가루는 햇빛을 머금고, 굵은 알갱이는 짙다
    return rgb.astype(np.float32)
# ================================================================ 들어오는 쪽: 자국 속으로, 하프파이프로
T0 = SWAP - .03; RIDE = 1.40
def cam_in(t):
    """바퀴가 남긴 골을 따라 앞으로 내달린다: 왼쪽 벽을 타고 내려와 가운데로 미끄러져 멎는다. 몸은 벽을 따라 기운다"""
    import p03 as B; u = min(max((t - T0) / (DUR - T0), 0.), 1.); k = (1 - u) ** 3.2; w = .92 * (1 - u) ** 2.0 * math.sin(math.pi * min(u / .62, 1.) ** .8) if u < .62 else 0.; w = w + .22 * (1 - u) ** 5; ph = math.radians(46.) * w; r = -B.EYE; cm = B.CAM; x, z = -r * math.sin(ph) * (1 + .10 * w), -r * math.cos(ph); y = -56. * k
    return dict(loc=(x, y, z), look=(x + 1.5 * w, y + 10, z + (.55 - 0.) * w), lens=24. - 3.5 * (1 - u) ** 3, roll=-ph * .62, shift=cm['shift'])
def head_at(t):
    import p03 as B; q = min(max((t - RIDE) / (DUR - RIDE), 0.), 1.); return B.HEAD + 2 * math.pi * (1 - q) ** 1.95 if q < 1 else B.HEAD
def in_build(S):
    """카메라 뒤쪽으로 파이프를 거울처럼 잇는다(쉬는 그림에는 안 보이고, 빛도 안 돌려준다)"""
    def twin(o, y): q = bpy.data.objects.new(o.name + '.back', o.data); K.link(q); q.scale = (1, -1, 1); q.location.y = y; q.visible_diffuse = q.visible_glossy = q.visible_shadow = False; return q
    for o in S.get('back', []): bpy.data.objects.remove(o)
    for o in S.get('run', []): bpy.data.objects.remove(o)
    S['back'] = [twin(S['wall'], 4.4), *[twin(o, 3.0) for o in S['deck']], twin(S['rails'], 28.5)]
    # 골을 비추는 긴 등: 세상에 붙박여 있어 열쇠 사이가 깨끗이 이어진다. 앞의 둘은 카메라 뒤에 이어 붙인 벽만 비추므로 쉬는 그림을 건드리지 않고, 뒤의 둘은 이음매를 넘어 고르게 비추다가 눈구름 속에서 꺼진다. 새벽빛은 groove 에서 입힌다
    def strip(n, x, y, ln, e, recv): o = K.light('AREA', (x, y, 3.4), (-x * .55, y, -5.6), e=e * ln, col=(.62, .82, 1.), size=ln, size_y=1.2, name=n, cam=False); g = bpy.data.collections.new(n); [g.objects.link(q) for q in recv]; o.light_linking.receiver_collection = g; return o
    real = [S['wall'], *S['deck'], S['rails']]; S['run'] = [strip('run0', -7.2, -40., 44., 87., S['back']), strip('run1', 7.2, -40., 44., 32., S['back']), strip('run2', -7.2, 8., 48., 80., S['back'] + real), strip('run3', 7.2, -6., 20., 32., S['back'] + real)]
    g = S['word'].light_linking.receiver_collection; [g.objects.link(o) for o in S['back'][:1] if o.name not in g.objects]             # 새긴 말을 비추는 등도 이음매를 넘어 이어진다
def in_pose(S, t):
    B = S['page']; h = head_at(t); K.camera(**(cam_in(t) if t < DUR - 1e-6 else B.CAM)); S['head'] = h; B.draw_ring(S, h); B.ride(S, h, 1.75 + (2.6 - 1.75) * float(ss(-.3, .6, math.sin(h)))); S['spray'] = (1 + .8 * float(ss(DUR, DUR - .3, t))) * float(ss(RIDE - .04, RIDE + .06, t))
    for o in [S['rider'], *S['rider'].children_recursive]: o.hide_render = t < RIDE - .05
    on = 1 - float(ss(1.20, 1.70, t))
    for o, e in zip(S['run'][2:], (48 * 80., 20 * 32.)): o.data.energy = e * on; o.hide_render = on <= 0
def in_post(S, L, t):
    rgb = S['page'].post(S, L, 0.); Z = L['z']; h, w = Z.shape; k = w / 1280; c = cam_in(t); v = (np.array(cam_in(t + .01)['loc']) - np.array(cam_in(t - .01)['loc'])) / .02; r = np.random.default_rng(9); fade = float(ss(.90, 1.20, t)) * (1 - float(FL.ease(t, 1.55, DUR - .08, 2.)))
    if fade > 0:                                                   # 파이프 안에 떠 있는 눈: 카메라가 뚫고 지나간다
        n = 15000; y = r.uniform(-34, 34, n); rr = 6.8 * np.sqrt(r.random(n)); a = r.uniform(0, 6.283, n); P = np.stack([rr * np.cos(a), y, rr * np.sin(a)], 1) + np.array([.6, -1.5, -.8]) * (t - BURST); K.sparks(rgb, Z, P, .010 + .016 * r.random(n) ** 3, (np.array([.70, .85, 1.]) * (fade * r.pareto(1.8, n).clip(.1, 9) * .55)[:, None]).astype(np.float32), vel=np.repeat(-v[None] * .8, n, 0), shutter=1 / 90, soft=.5)
    return rgb.astype(np.float32)
def fogged(rgb, u, amount=1., tint=(1., 1., 1.)):
    """터진 눈가루의 구름: 가운데에서 바깥으로 밀려 나가며 걷힌다. 뒤에서 오는 빛에 덩어리의 가장자리가 밝다"""
    if u > .80: return rgb
    h, w = rgb.shape[:2]; s = 3; H, W = h // s, w // s; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x + .5) / W * 1.778 - .889; y = (y + .5) / H - .56; r = np.hypot(x, y); a = np.arctan2(y, x); go = 2.6 * (1 - math.exp(-u * 3.6)); q = np.stack([np.cos(a) * 1.5, np.sin(a) * 1.5, np.log(r + .06) * 1.5 - go * 2.2], -1); d = nz(q, 1.) * .52 + nz(q, 2.3, (3, 1, 2)) * .32 + nz(q * [1, 1, .6], 5., (1, 5, 2)) * .20 + nz(q * [1, 1, .5], 11., (4, 2, 2)) * .08
    lv = 1.12 * math.exp(-max(u, 0) / .16) - .62 * float(ss(.10, .75, u)); f = np.clip(lv + d * .72 - 1.15 * float(ss(.03, .55, u)) * np.exp(-(r / .60) ** 2), 0, 1) * float(1 - ss(.45, .80, u)); f = 1 - np.exp(-2.6 * f * f * (1 + f)); D = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.); gy, gx = np.gradient(D); k = H / 240; sh = np.clip(.58 - 7. * k * (gx * x + gy * y) / (r + .15) * (.4 + r) + .10 * D, .16, 1.35); up = lambda m: cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    f, sh = up(f).clip(0, 1) * amount, up(sh).clip(.1, 1.4); v = (sh * (.62 + .38 * np.clip(1 - up(r) / 1.1, 0, 1)))[..., None]; return rgb * (1 - f[..., None]) + f[..., None] * (np.array([.045, .115, .270], np.float32) + np.array([1.00, 1.38, 1.72], np.float32) * v ** 1.5) * np.array(tint, np.float32)
def grains(rgb, tau, n=5200):
    """터지며 튀는 고운 눈가루(화면 위에서 바깥으로)"""
    h, w = rgb.shape[:2]; k = w / 1280; r = np.random.default_rng(12); v = r.uniform(.8, 2.6, n); u = max(tau, 0) * v * 3.1; s = 1 / np.maximum(1 - u * (1 + .5 * u), 1e-3); a = r.uniform(0, 6.283, n); q = (20 + 560 * r.random(n) ** .9) * s ** 1.5; x, y = 640 + q * np.cos(a), 350 + q * np.sin(a); rad = (.8 + 2.6 * r.random(n) ** 4) * np.minimum(s, 6) ** .8; ok = (s < 12) & (np.abs(x - 640) < 700) & (np.abs(y - 360) < 420); br = r.pareto(1.6, n).clip(.15, 7) * .55 * math.exp(-max(tau, 0) / .13) * rad ** 1.2 * 2.2; c = (np.array([.80, .92, 1.]) * br[:, None] * k * k).astype(np.float32)
    K._splat(rgb, np.full((h, w), 1e5, np.float32), (x[ok] * k).astype(np.float32), (y[ok] * k).astype(np.float32), np.ones(ok.sum(), np.float32), (rad[ok] * max(k, .4)).astype(np.float32), c[ok], .1); return rgb
def limb(h, w, t):
    """화면의 점마다, 공의 아랫자락에서 얼마나 아래인가(1280 폭의 px. 공 안쪽은 음수). 공이 화면을 벗어난 뒤에도 이어진다"""
    c = cam_out(t); p = np.array(c['loc']); f = np.array(c['look']) - p; f /= np.linalg.norm(f); rt = np.cross(f, [0, 0, 1.]); rt /= np.linalg.norm(rt); up = np.cross(rt, f); y, x = np.mgrid[0:h, 0:w].astype(np.float32); k = w / 1280; x = (x + .5) / k - 640; y = 360 - (y + .5) / k; v = f[None, None] * 853.3 + rt * x[..., None] + up * y[..., None]; v /= np.linalg.norm(v, axis=2, keepdims=True)
    X = float(way(t)); o = np.array([*(C0 + D_ * X), BR + hop(t)]) - p; D = np.linalg.norm(o); return ((np.arccos(np.clip(v @ (o / D), -1, 1)) - math.asin(min(BR / D, .999))) * 853.3).astype(np.float32), x.astype(np.float32)
def curtain(rgb, t):
    """타고 넘은 자락에서 가루가 흩날려 떨어진다: 자락 가까이는 코코아, 아래로 갈수록, 늦을수록 눈가루. 골이 늘 비쳐 보일 만큼만"""
    on = float(ss(.83, .90, t)) * (1 - float(ss(1.06, 1.26, t)))
    if on <= 0: return rgb
    h, w = rgb.shape[:2]; s = 2; d, x = limb(h // s, w // s, t); fall = 4.6 * (t - .8); q = np.stack([x / 210, d / 300 - fall, 0 * x + t * 1.5], -1); n = nz(q, 1.1) * .55 + nz(q * [1.2, 1.1, 1], 2.6, (3, 1, 2)) * .34 + nz(q * [1.3, 1.1, 1], 6.0, (1, 5, 2)) * .18; ln = 55 + 330 * float(ss(.88, 1.10, t)); m = np.exp(-np.maximum(d, 0) / ln) * ss(-10, 8, d) * np.clip(.40 + .60 * n, 0, 1.2); m = 1 - np.exp(-.62 * on * m)
    c = np.clip(ss(.98, 1.12, t) * 1.1 + .35 * ss(60, 420, d) * ss(.94, 1.06, t) + .16 * n, 0, 1)[..., None]; lit = np.clip(.80 + .45 * n, .3, 1.4)[..., None]; col = (np.array([.40, .195, .088], np.float32) * (1 - c) + np.array([.80, 1.06, 1.32], np.float32) * .70 * c) * lit; up = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); m, col = up(m).clip(0, 1)[..., None], up(col).clip(0, 9); out = (rgb * (1 - m) + col * m).astype(np.float32)
    # 알갱이: 자락에서 떨어져 카메라 쪽으로 스친다
    r = np.random.default_rng(31); k = w / 1280; N = 9000; b = r.uniform(.83, 1.10, N); a = t - b; g = r.random((N, 4)); pw = r.pareto(1.7, N).clip(.2, 7); ok = (a > 0) & (a < .36)
    if ok.any():
        X = (g[ok, 0] - .5) * 1560; A = a[ok]; yb = np.array([_edge(b_, x_) for b_, x_ in zip(b[ok], X)]); vy = 220 + 760 * g[ok, 2]; vx = X * 2.2 * (.4 + g[ok, 1]); cw = np.clip((t - 1.0) / .14 + .5 * (g[ok, 3] - .5), 0, 1)[:, None]; br = (1 - A / .36) * pw[ok] * 1.5; cl = (np.array([.80, .40, .18]) * (1 - cw) + np.array([.82, .95, 1.1]) * cw) * br[:, None]; rad = (.75 + 1.7 * g[ok, 1] ** 3) * (1 + 2.2 * A) ** .7
        for e in np.linspace(-.006, .006, 5):                      # 짧은 꼬리: 떨어지는 쪽으로 번진다
            T_ = A + e; px = 640 + X + vx * T_; py = yb + vy * T_ + 1500 * T_ ** 2; q2 = (py < 740) & (py > -10) & (np.abs(px - 640) < 660); K._splat(out, np.full((h, w), 1e5, np.float32), (px[q2] * k).astype(np.float32), (py[q2] * k).astype(np.float32), np.ones(q2.sum(), np.float32), (rad[q2] * max(k, .4)).astype(np.float32), (cl[q2] * k * k * (rad[q2] ** 1.2)[:, None] * .34).astype(np.float32), .1)
    return out
def _edge(t, x):
    """그 순간 아랫자락의 화면 높이(1280 폭의 px)"""
    i = round(float(t) * 200)
    if i not in _h: d, X = limb(90, 160, i / 200); Yy = (np.arange(90) + .5) * 8; _h[i] = [float(np.interp(0., d[:, j], Yy, left=-40, right=740)) for j in range(160)]
    return float(np.interp(x + 640, (np.arange(160) + .5) * 8, _h[i]))
def groove(b, t):
    """막 눌려 생긴 골: 자락 밑은 그늘지고 코코아가 묻어 있다가 걷힌다"""
    if t > 1.24: return b
    d, _ = limb(*b.shape[:2], t); sh = 1 - .82 * np.exp(-np.maximum(d, 0) / 70.) * float(1 - ss(1.0, 1.10, t)); br = float(1 - ss(.94, 1.19, t)) * (.80 + .20 * np.exp(-np.maximum(d, 0) / 260.)); lum = b.mean(2, keepdims=True); warm = lum * np.array([1.35, .74, .40], np.float32) * 1.15; return ((b * (1 - br[..., None]) + warm * br[..., None]) * sh[..., None]).astype(np.float32)
def mix(t, G):
    o, i = G.get('cover') or G.get('out'), G.get('in')
    if t < SWAP - 1e-6: return o['rgb']
    b = groove(i['rgb'].astype(np.float32), t); b = curtain(b, t)
    if o is not None and t < GONE: a = np.clip(o['a'], 0, 1).astype(np.float32)[..., None]; c = o['rgb'].astype(np.float32); b = c + b * (1 - a)                    # 과자는 미리 곱해진 빛(투명 바탕)
    u = t - BURST; am = .66 * float(ss(1.13, 1.235, t)); w = float(ss(1.04, 1.20, t)); tint = np.array([.52, .20, .075]) * (1 - w) + np.ones(3) * w
    if am > 0: b = fogged(b, u, am, tint)
    return (grains(b.astype(np.float32), u) if u > 0 else b).astype(np.float32)
LOOKT = (SWAP, 1.16)
_o = dict(scene='p02', pose=out_pose, post=out_post, blur=.6)
SHOTS = {'out': dict(_o, t=(0, SPLIT), build=out_build, key=24), 'cover': dict(_o, t=(SPLIT, GONE), build=cover_build, key=60, cut=lambda S, L, t: (L['z'] < 9e4).astype(np.float32) if t >= SWAP - 1e-6 else np.ones_like(L['z'])), 'in': dict(scene='p03', t=(SWAP - .02, DUR), pose=in_pose, build=in_build, post=in_post, key=24, blur=.6)}
if __name__ == '__main__': FL.main(globals())
