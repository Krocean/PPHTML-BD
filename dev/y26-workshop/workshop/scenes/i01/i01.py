"""i01: 1장이 열리는 영화. 칠흑 → 말의 눈에 불씨 → 불이 온몸으로 번지며 내달린다 → 숫자 뒤를 나란히 달리다 → 카메라가 첫 0의 구멍을 뒤로 빠져나온다 → 2·0·2·6이 차례로 켜지고 거대한 등 안이 드러난다 → 1장의 첫 순간"""
import sys, os; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p01']
import film as FL, k26 as K, numpy as np, p01 as P, animals as A
H = .75; DUR = 5.4 + H + (P.U0 - .215) * P.PERIOD; FIRE = .50                                   # H: 눈을 더 바라보는 동안. 아래의 때는 모두 H 를 뺀 시간(q)이고, 눈의 때만 영화의 시간(t)이다. FIRE: 불이 번지기 시작하는 때(q)
CUES = [(.14, 'ignite', .4), (.62, 'ignite', .6), (H + .50, 'ignite', 1.), (H + 1.15, 'rush', .9), (H + 2.86, 'rush', 1.), (H + 3.10, 'bell', .5), (H + 3.34, 'bell', .6), (H + 3.58, 'bell', .7), (H + 3.82, 'bell', .8), (H + 3.45, 'rush', .7), (DUR - .72, 'hit', .6), (DUR - .70, 'ignite', .8)]
def frame(t):
    """말의 몸틀: 자리, 앞, 왼쪽(안쪽), 위"""
    u = (P.U0 + (t - DUR) / P.PERIOD) % 1; p, d = P.track(u); return u, p, d, np.array([-d[1], d[0], 0.]), np.array([0, 0, 1.])
def eye(t):
    u = (P.U0 + (t - DUR) / P.PERIOD) % 1; h = A.horse(((t - DUR) / P.PERIOD * P.STRIDES + .30) % 1); return P.place(h['eye'][0:1] if h['eye'][0][1] > 0 else h['eye'][1:2], u)[0]
def soft(t):
    """눈의 자리에서 발걸음의 흔들림을 덜어 낸 길"""
    return np.mean([eye(t + q) for q in np.linspace(-1 / 3, 1 / 3, 9)[:-1]], 0)
def ride(t):
    """말과 나란히 달리는 카메라: 눈앞에서 시작해 점점 떨어진다"""
    u, p, d, n, z = frame(t); k = FL.ease(t - H, .30, 1.45, 2.2); e = eye(t) * (1 - .5 * k) + soft(t) * .5 * k; far = .66 * np.exp(np.log(6.2 / .66) * k)
    c = e + n * far * (1 - .10 * k) + d * far * (.16 - .62 * k) + z * far * (.03 + .03 * k); at = e - d * (.02 + .387 * far * k) - z * (.218 * far * k); return c, at, 62 * np.exp(np.log(27 / 62) * k)
X0 = P.CX0; WAY = [(1.0, dict(loc=(18.6, 3.0, 3.6), look=(20.5, 9.5, 3.2), lens=27)), (1.6, dict(loc=(11.0, 4.9, 3.3), look=(14.6, 12, 3.6), lens=22.5)), (2.15, dict(loc=(2.4, 5.0, 4.0), look=(4.9, 12, 3.7), lens=23)), (2.62, dict(loc=(-3.0, 3.1, 4.9), look=(-3.6, 12, 4.1), lens=24)), (2.92, dict(loc=(X0, -1.0, 5.0), look=(X0, 12, 4.7), lens=24)),
    (3.4, dict(loc=(X0 + .5, -12.5, 4.7), look=(X0 + 1.4, 4, 5.1), lens=24.5)), (4.25, dict(loc=(-1.6, -21.5, 3.3), look=(-.3, 0, 5.5), lens=25.)), (DUR - H, dict(loc=P.CAM['loc'], look=P.CAM['look'], lens=P.CAM['lens']))]
def cam(t):
    t = t - H; w = FL.fly(WAY, max(t, 1.0)); s = FL.ease(t, 1.0, 1.75, 2.)
    if s < 1: c, at, ln = ride(t + H); w = dict(w, loc=tuple(FL.lerp(c, w['loc'], s)), look=tuple(FL.lerp(at, w['look'], s)), lens=float(np.exp(FL.lerp(np.log(ln), np.log(w['lens']), s))))
    x, y, zz = w['loc']; m = 4.2 * np.clip((19.2 - x) / 1.8, 0, 1) ** .7 * FL.ease(t, .62, .95) if .62 < t < 2.3 else -99.; w['loc'] = (x, .5 * (y + m + np.hypot(y - m, .25)) if m > 0 else y, zz)                     # 숫자 6 의 뒤로 돌아간다(뚫고 지나지 않게)
    g = np.clip((DUR - H - 1.4 - t) / 1.5, 0, 1) * .055 * (.25 + .75 * FL.ease(t, .3, 1.2)); ph = 2 * np.pi * (t + H - DUR) / P.PERIOD * P.STRIDES; w['loc'] = tuple(np.array(w['loc']) + g * np.array([.5 * np.sin(ph * .5 + 1), .3 * np.sin(ph + 2), np.sin(ph)])); w['roll'] = float(.055 * FL.ease(t, .8, 1.5) * (1 - FL.ease(t, 1.7, 2.7))); w['fstop'] = None; return w
SPIN = (3.45, DUR - H - .72)                                        # 바늘이 한 해를 달려 23시 59분에 닿는 동안
def clock(S, T, t):
    """0 이 켜지면 눈금이 한 바퀴 돌며 켜지고, 바늘이 미친 듯이 돌다가 자정 1초 전에 멎는다. 마지막에 불타는 초침이 돋는다"""
    K.move(S['tick60'], P.ticks([FL.ease(t, 3.36 + .55 * (i / 60) ** .85, 3.50 + .55 * (i / 60) ** .85, 2.) for i in range(60)])); S['tick60'].hide_render = bool(t < 3.34); a, b = SPIN; s = lambda q: FL.settle(q, a, b, 4.2); e = 2e-3; w = (s(t + e) - s(t - e)) / 2 / e; h = P.hands(T - DUR); r = 1 - s(t); g = float(FL.settle(t, b + .02, b + .24, 4.))
    S['hands'] = [(h[0][0] - 540 * r, 540 * w, *h[0][2:]), (h[1][0] - 3240 * r, 3240 * w, *h[1][2:]), (h[2][0], h[2][1], h[2][2] * g, *h[2][3:7], h[2][7] * g * (1 + 2.5 * np.exp(-max(t - b, 0) / .10)))]; S['dial'] = float(FL.ease(t, 3.40, 3.62, 2.))
STRIKE = [3.10, 3.34, 3.58, 3.82]                                  # 2 · 0 · 2 · 6 이 켜지는 때
def build(S):
    K.SC().cycles.transparent_max_bounces = 48; S['hit'] = []; import bpy; from shapely import affinity; from shapely.ops import unary_union
    w = unary_union(P.WORD); x0, y0, x1, y1 = w.bounds; w = affinity.scale(affinity.translate(w, -(x0 + x1) / 2, -(y0 + y1) / 2), 1 / (x1 - x0), 1 / (x1 - x0), origin=(0, 0)); import shapely; tr = [np.array(g.exterior.coords)[:3] for g in shapely.constrained_delaunay_triangles(w.simplify(.0012)).geoms]; v = np.concatenate(tr); v = np.c_[v, np.zeros(len(v))]; S['see0'] = v; S['see'] = o = K.mesh('see2026', v, np.arange(len(v)).reshape(-1, 3), K.glow('see2026', (1., .74, .40), 1.), smooth=False)   # 눈동자에 비치는 2026 (너비 1)
    for q in ('camera', 'diffuse', 'transmission', 'volume_scatter', 'shadow'): setattr(o, 'visible_' + q, False)
    for i in range(4):
        col = bpy.data.collections.new(f'only{i}'); col.objects.link(S[f'd{i}']); x = float(P.WORD[i].centroid.x); a = K.light('AREA', (x - 5, -20, 25), (x, 0, 5), e=1., col=(1., .80, .55), size=9, cam=False); a.visible_glossy = True; a.light_linking.receiver_collection = col; S['hit'].append(a)
    S['e0'] = dict(hl=S['hl'].data.energy, top=S['cool'].data.energy, **{n: o.data.energy for n, o in S['keys'].items()})
TURN = 5.35                                                          # 말이 그림 밖에 있는 사이(4.3~5.55초)에 쉬는 때의 말로 바꾼다. 벽빛, 등불, 종이 말의 높이는 그때부터 1초에 걸쳐 스민다
def rest(T):
    P.RUN.update(P.OLD)
    if T < TURN: return
    w = float(FL.ease(T, TURN, TURN + 1.)); R = P.REST; P.RUN.update({k: P.OLD[k] + (R[k] - P.OLD[k]) * w for k in ('wall', 'lamp', 'rise', 'dusk', 'man')}); P.RUN.update({k: R[k] for k in ('k', 'sleek', 'heat', 'eye', 'pupil')}); P.RUN['du'] = R['du'] * float(FL.ease(T, TURN, TURN + .85)); P.RUN['kt'] = 1 + (R['k'] - 1) * w
def pose(S, t):
    T, t = t, t - H; u = t - FIRE; front = 9. if u > 1.0 else max(0., .02 + 2.25 * FL.rush(u, 0, .85, 1.6)) if u > 0 else 0.; iris = .0 if T < .1 else float(np.clip((T - .1) / .42, 0, 1)) ** 2 * (1 + .35 * np.exp(-((T - .62) / .08) ** 2)); heat = 1 + .9 * np.exp(-((u - .55) / .22) ** 2)
    rest(T); heat *= P.RUN['heat']
    F = S['F']; F.lid = float(FL.ease(T, .08, .56, 2.2)) * (1 + .10 * np.exp(-((T - .60) / .09) ** 2)) - .10 * float(FL.ease(T, .82, 1.1)); F.gaze = (.30 * (1 - float(FL.ease(T, .50, .74, 3.))), -.05 * (1 - float(FL.ease(T, .50, .74, 3.))))   # 눈을 뜨고, 이쪽을 본다
    F.burn(front=front, heat=heat, eye=1.3 * iris if T < TURN else P.RUN['eye'], pupil=1.22 - .40 * float(FL.ease(T, .60, 1.05, 2.)) if T < TURN else P.RUN['pupil']); S['born'] = max(0., u); w = cam(T); K.camera(**w); P.pose(S, T - DUR); K.camera(**w); clock(S, T, t); see(S, T, w['loc'])
    e = S['e0']; lit = np.clip(u / .75, 0, 1) ** 2.2; S['hl'].data.energy = e['hl'] * lit * heat / max(P.RUN['heat'], 1e-6)   # the light on the ground keeps its strength when the horse at rest burns lower, as on the plate
    up = FL.ease(t, 2.95, 4.4, 2.); S['cool'].data.energy = e['top'] * (.15 + .85 * up)
    for n in S['keys']: S['keys'][n].data.energy = e[n] * (up if not n.startswith('rim') else FL.ease(t, 2.4, 3.6, 2.))
    for a, s in zip(S['hit'], STRIKE): q = t - s; a.data.energy = 6500 * (min(q / .05, 1) * np.exp(-q / .42) if q > 0 else 0.) + 1e-3
def see(S, T, c):
    """눈동자에 비친 2026: 볼록한 거울의 법칙대로, 눈동자를 축으로 카메라의 맞은편에 거꾸로 선 글자를 둔다"""
    import bpy; o = S['see']; on = float(np.clip((T - .62) / .10, 0, 1)) * (.8 + .2 * np.sin(T * 61) * np.exp(-max(T - .62, 0) / .12)) * float(1 - FL.ease(T, H + .62, H + 1.0)); o.hide_render = bool(on <= 0)
    if on <= 0: return
    e0, e1 = max(S['F'].eyes, key=lambda q: -np.linalg.norm(q[1] - c)); y = e1 - e0; R = np.linalg.norm(y); y /= R; v = np.asarray(c, float) - e1; v /= np.linalg.norm(v); d = 2 * (y @ v) * y - v; D = 1.05; right = np.cross((0, 0, 1.), d); right /= np.linalg.norm(right); up = np.cross(d, right); wd = 1.22
    q = S['see0'] * [1, 1, 0]; K.move(o, e1 + d * D + wd * (q[:, :1] * right + q[:, 1:2] * up))
    for q in o.data.materials[0].node_tree.nodes:
        if q.type == 'EMISSION': q.inputs['Strength'].default_value = 34. * on
def post(S, L, T):
    """눈앞에서는 빛살이 눈동자에서 사방으로 번지고, 물러나면 달리는 몸에서 번진다"""
    e = eye(T); k = float(np.clip(np.log(np.linalg.norm(np.array(K.SC().camera.location) - e) / .80) / np.log(3.4 / .80), 0, 1)); k = k * k * (3 - 2 * k)
    if k >= 1: return P.post(S, L, T)
    ry, at = K.rays, K.px(e[None])[0][0]; K.rays = lambda M, q, amount, length, **w: ry(M, at * (1 - k) + np.asarray(q) * k, RAY[0] * (1 - k) + amount * k, RAY[1] * (1 - k) + length * k, **w)
    try: return P.post(S, L, T)
    finally: K.rays = ry
RAY = (.27, .58)                                                    # 눈앞에서의 빛살: 세기, 길이. 속눈썹과 눈꺼풀이 보일 만큼만
_trail = P.trail; T0 = 326 / 60
def trail(S, t, born=99., **w):
    """불티의 자리. 앞의 5.43초는 불티가 말보다 .67초 앞서 있었다(그린 때의 셈). 그 뒤에 태어난 것은 말이 지나온 자리에 남아, 마지막 그림이 1장의 판과 되풀이(l01)로 그대로 이어진다. 먼저 태어난 것은 제자리에서 스러진다"""
    A = _trail(S, t, born=born, **w)
    if t <= T0: return A
    B = _trail(S, t - DUR, born=born, **w); age = lambda Q: Q[2] * 1.5 * (.35 + .9 * Q[3][:, 0]); k, j = age(A) >= t - T0, age(B) < t - T0; return tuple(np.concatenate([p[k], q[j]]) for p, q in zip(A, B))
P.trail = trail
_S = dict(scene='p01', pose=pose, post=post, build=build, blur=.5, start=dict(bounces=5))                # 한 장면을 셋으로: 눈(느리다), 달리는 동안(빠르다), 멎은 자리. 겹치지 않고 이어진다
SHOTS = {'a': dict(_S, t=(0, 1.), key=15), 'b': dict(_S, t=(1., 4.6), key=20), 'c': dict(_S, t=(4.6, DUR), key=15)}
if os.environ.get('I01_END'): SHOTS = {'d': dict(_S, t=(5.4, DUR), key=15)}; FROM = 324                                    # 끝 1.3초만 다시 그릴 때
def mix(t, G):
    """그린 빛에 색을 다시 입힌다(regrade.py: 눈가의 살, 불씨가 된 눈동자, 매끈한 바늘, 살창 등). where-*.npz 가 없으면 where.py 를 먼저 돌린다"""
    import regrade; return regrade.grade(round(t * 60), next(iter(G.values()))['rgb'])
if __name__ == '__main__': FL.main(globals())
