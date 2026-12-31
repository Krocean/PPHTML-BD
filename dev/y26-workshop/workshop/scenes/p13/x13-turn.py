"""별이 등불의 불꽃이 된다: 불꽃 → 종이벽 안쪽(1장의 거대한 벽과 같은 눈높이) → 종이를 지나 밖으로 → 두 손에 들린 작은 등. 한 번의 촬영 4.2초.
첫 장 = t13 의 끝(칠흑 + 별 640,360), 마지막 장 = lantern.py 의 쉬는 그림(각도 0) = l13 의 첫 장"""
import sys, os, math, bpy; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import film as FL, k26 as K, lantern as M, numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'
from star13 import star
DUR = 4.2; TX = 2.42                                                      # 렌즈가 종이를 지나는 순간
CUES = [(.10, 'ignite', .35), (.55, 'ignite', .7), (2.25, 'rush', .6), (2.42, 'shimmer', .5), (2.75, 'rush', .35)]
A = M.AT; FC = A[2] + M.FL0 + .36 * (M.FL1 - M.FL0)                           # 불꽃이 태어나는 점(높이)
def P(x, y, z): return (x, y, A[2] + z)
FZ = FC - A[2]
KEYS = [(0., dict(loc=P(0, -.068, FZ), look=P(0, .1, FZ), lens=30.)), (.48, dict(loc=P(0, -.073, FZ), look=P(0, .1, FZ), lens=30.)), (1.30, dict(loc=P(-.006, -.105, -.094), look=P(.004, .15, -.048), lens=25.5)), (2.05, dict(loc=P(-.004, -.135, -.086), look=P(.002, .15, -.038), lens=21.5)),
        (TX, dict(loc=P(0, -.165, -.070), look=P(0, .15, -.038), lens=20.5)), (2.86, dict(loc=(*(np.array(M.CAM['loc']) * [1, .62, 0])[:2], A[2] + .115), look=P(0, 0, -.004), lens=27., shift=(.135, -.004))), (DUR, {**{k: v for k, v in M.CAM.items() if k not in ('fstop', 'focus')}})]
def _path():
    """자리들을 멈칫하거나 되돌아가지 않게 잇는다(처음과 끝의 속도만 0)"""
    from scipy.interpolate import CubicHermiteSpline
    X = np.array([k for k, _ in KEYS]); V = np.array([[*c['loc'], *c['look'], math.log(c['lens']), *c.get('shift', (0, 0))] for _, c in KEYS], float); h = np.diff(X)[:, None]; d = np.diff(V, axis=0) / h; D = np.zeros_like(V); a, b = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(all='ignore'): m = (a + b) / (a / d[:-1] + b / d[1:])
    D[1:-1] = np.where(d[:-1] * d[1:] > 0, m, 0); D[-2] = (V[-1] - V[-2]) * NE / h[-1]; f = CubicHermiteSpline(X, V, D); return lambda t: f(t) if t < X[-2] else V[-2] + (V[-1] - V[-2]) * (1 - (1 - (t - X[-2]) / (X[-1] - X[-2])) ** NE)
NE = 3.0; PATH = _path()                                                    # 나와서는 빠르게 물러나다가 스르르 멎는다
def cam(t): v = PATH(min(max(t, 0.), DUR)); return dict(loc=tuple(v[:3]), look=tuple(v[3:6]), lens=math.exp(v[6]), shift=(float(v[7]), float(v[8])))
def angle(t): return np.pi * 2 / 3 * (1 - FL.ease(t, .35, DUR, 1.7))               # 네 칸을 시계 방향으로 돌며 멎는다
# ---------------------------------------------------------------- 주마등: 열두 달의 그림이 종이 위를 스쳐 간다
def strip(flip):
    """둘레 한 바퀴의 띠(선형 빛, 흰 자리는 1). 칸 p 에는 l13 과 같은 달: 정면 칸(0)이 11월, 그 오른쪽이 12월, 1월 ..."""
    if flip not in _S:
        C = []
        for p in range(12): m = (p + 10) % 12 + 1; a = cv2.imread(f"{Y}/deck/media/m{m:02d}.webp")[..., ::-1].astype(np.float32) / 255; a = cv2.resize(a, (176, 600), interpolation=cv2.INTER_AREA); a = a[:, ::-1] if flip else a; C.append(np.pad(a ** 2.2, ((0, 0), (12, 12), (0, 0)), constant_values=1.))
        q = np.concatenate(C, 1); _S[flip] = np.concatenate([q[:, -40:], q, q[:, :40]], 1).astype(np.float32)
    return _S[flip]
_S = {}
def whirl(t): return math.radians(245) * (1 - FL.ease(t, .75, 3.72, 1.8))             # 그림의 고리는 등보다 빨리 돌다가 제 칸에 내려앉는다
HOLD = 1.                                                                   # 1: 끝 장에도 그림이 남는다("돌아보니, 전부 동그라미였다." 를 그림 위에서 읽는다. 웹이 l13 첫 장으로 천천히 바꾼다)  0: 3.5~4.12초에 사라져 끝 장이 l13 첫 장과 같다
def show(t): return (.66 + .20 * FL.ease(t, 2.9, 3.8, 1.6)) * FL.ease(t, .84, 1.24, 1.6) * (1 - (1 - HOLD) * FL.ease(t, 3.50, 4.12, 1.6))
def months(S, L, rgb, t, flip):
    """종이와 살에 비친 그림: 점마다 등의 둘레 어디인지 재어 띠에서 읽는다"""
    e = float(show(t))
    if e < .004: return rgb
    q = K.where(L['z']) - A.astype(np.float32); r = np.hypot(q[..., 0], q[..., 1]); s = lambda v: np.clip(v, 0, 1); hh = M.H / 2; m = s((r - .1425) / .003) * s((.1700 - r) / .003) * s((hh - .010 - np.abs(q[..., 2])) / .003)
    if m.max() < .01: return rgb
    B = strip(flip); th = np.degrees(np.arctan2(q[..., 1], q[..., 0])); v = ((hh - .012 - q[..., 2]) / (M.H - .025) * 600 - .5).astype(np.float32); out = np.zeros_like(rgb)
    for k in (-.375, -.125, .125, .375): x = t + k * .7 / 60; c = np.mod(th + 105 - np.degrees(angle(x) + whirl(x)), 360.) / 30 * 200 + 39.5; out += cv2.remap(B, c.astype(np.float32), v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(1., 1., 1.)) / 4
    w = np.clip((1 - out.min(2) - .07) / .42, 0, 1); w = (e * m * w * w * (3 - 2 * w))[..., None]; Yv = (rgb @ np.array([.30, .55, .15], np.float32))[..., None]; return rgb * (1 - w) + Yv * np.array([1.22, .98, .76], np.float32) * out * 1.18 * w      # 흰 자리는 등불빛 그대로, 그림 자리는 제 빛깔로
def grow(t): return .012 + .988 * FL.ease(t, .10, 1.02, 2.0)
def fire(S, t):
    """불씨에서 촛불로: 불꽃이 크면서 벽이 밝아진다. 끝은 등의 쉬는 불빛 그대로"""
    g = grow(t); M.burn(S, 1.); o = S['flame']; h = (M.FL1 - M.FL0) * g; o.scale = (h, h, h); o.location = (.0012 * g, 0, FZ - .36 * h); v = FL.ease(t, .34, 1.30, 2.); S['ember'].outputs[0].default_value = 26. * v * g ** 4; S['coal'].data.energy = 1e-9; S['light'].data.energy = 6.5 * v + 1e-7; S['light'].location = tuple(A + [0, 0, FZ + .14 * h]); S['waxglow'].outputs[0].default_value = 1.1 * v; [setattr(l.data, 'energy', e * v + 1e-7) for l, e in S['spill']]
    if t >= DUR - 1e-6: M.burn(S, 1.); o.location = (.0012, 0, M.FL0); S['light'].location = tuple(A + [0, 0, (M.FL0 + M.FL1) / 2])
def ramp(u, *st): p = [a for a, _ in st]; return np.stack([np.interp(u, p, [b[k] for _, b in st]) for k in range(3)], -1).astype(np.float32) if isinstance(st[0][1], tuple) else np.interp(u, p, [b for _, b in st]).astype(np.float32)
def candle(S, L, rgb, t):
    """안쪽에서 보이는 촛불: 열쇠 그림에 넣지 않고 장마다 그린다(빠르게 자라도 겹쳐 보이지 않고, 살아서 흔들린다). 빛의 모양은 lantern.m_flame 그대로"""
    g = float(grow(t)); H_ = M.FL1 - M.FL0; zb = FZ - .36 * H_ * float(.012 + .988 * FL.ease(t, .10, .52, 2.0)); h = FZ + .64 * H_ * g - zb; b = A + [.0012 * g, 0, zb]; c = np.array(K.SC().camera.location); d = K.where(np.ones_like(L['z'])) - c.astype(np.float32); o = c - b; q = d[..., 0] ** 2 + d[..., 1] ** 2; s = -(o[0] * d[..., 0] + o[1] * d[..., 1]) / q; lat = (o[0] * d[..., 1] - o[1] * d[..., 0]) / np.sqrt(q)
    live = float(FL.ease(t, .7, 1.3)); u = (o[2] + s * d[..., 2]) / (h * (1 + .035 * live * math.sin(t * 13.) + .02 * live * math.sin(t * 29. + 1))); v = np.clip(u, 0, 1); lat = lat / h - live * v ** 2 * (.050 * math.sin(t * 7.3 + .6) + .022 * np.sin(t * 17. + 5. * v)); r = lambda v: .150 * np.sin(np.pi * v ** .62) ** .82 * (1 - .30 * v) + .0004; R_ = r(v); tilt = 1 / np.sqrt(1 + ((r(np.clip(v + .01, 0, 1)) - r(np.clip(v - .01, 0, 1))) / .02) ** 2)
    core = np.sqrt(np.clip(1 - (lat / R_) ** 2, 0, 1)) * tilt * ((u > 0) & (u < 1)) * np.clip((L['z'] - s) / .006 + .5, 0, 1); I = 26. * core ** 1.5 * ramp(v, (0., .05), (.12, .07), (.34, .85), (.6, 1.), (1., .5)); C = ramp(v, (0., (.02, .08, .30)), (.10, (.06, .10, .24)), (.20, (.95, .30, .045)), (.42, (1., .62, .20)), (.75, (1., .66, .24)), (1., (1., .38, .06))); return rgb + (I[..., None] * C).astype(np.float32)
# ---------------------------------------------------------------- 종이를 지나는 순간: 렌즈에 닿을 듯한 한지의 올
RP = M.R * math.cos(np.pi / 12) * .988                                       # 종이까지의 거리(가운데에서)
def weave(W=2400, H=1500):
    """가까이서 본 한지 60 x 37.5 mm: 길게 뜬 닥 섬유와 고르지 않은 두께 (구워 둔다)"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weave.png')
    if not os.path.exists(f) or os.environ.get('REPANE'):
        g = np.random.default_rng(12); C = np.zeros((H, W), np.float32); a = 1.; q = 0.
        for k in range(7): C += a * cv2.resize(g.random((3 * 2 ** k + 1, 5 * 2 ** k)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); q += a; a *= .6
        C = (C / q - .5) / .11; out = []
        for n, wd in ((420, (1, 3)), (150, (2, 6))):
            F = np.zeros((H, W), np.uint8)
            for i in range(n): m = 40; Ln = g.uniform(300, 1500); h = g.uniform(0, np.pi * 2) + np.cumsum(g.normal(0, .07, m)) + g.normal(0, .8) * np.linspace(0, 1, m); p = g.uniform(-.1, 1.1, 2) * [W, H] + np.cumsum(np.stack([np.cos(h), np.sin(h)], 1) * Ln / m, 0); cv2.polylines(F, [np.round(p * 16).astype(np.int32)], False, int(g.uniform(50, 235)), int(g.integers(*wd)), cv2.LINE_AA, 4)
            out.append(cv2.GaussianBlur(F.astype(np.float32) / 255, (0, 0), 1.1))
        cv2.imwrite(f, np.clip((.62 + .11 * C - .26 * out[0] - .30 * out[1]) * 255, 0, 255).astype(np.uint8))
    return cv2.imread(f, 0).astype(np.float32) / 255
def veil(S, L, rgb, t):
    """렌즈가 종이를 막 빠져나온 몇 장: 뒤에서 비친 종이의 올이 화면 가득 스친다. 밝기는 그 순간의 종이 그대로(번쩍이지 않는다)"""
    a = float(FL.ease(t, 2.335, 2.375, 1.5) * (1 - FL.ease(t, 2.43, 2.56, 1.6)))
    if a < .004: return rgb
    if 'w' not in _S: _S['w'] = weave()
    h, w = L['z'].shape; c = cam(t); d = max(-c['loc'][1] - RP, .0012); f = c['lens'] / 36 * w; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X = (x + .5 - w / 2) / f * d * 40000 + 1130 + 260 * math.degrees(angle(t) - angle(TX)) / 5; Y_ = (y + .5 - h / 2) / f * d * 40000 + 760; T = cv2.remap(_S['w'], X.astype(np.float32), Y_.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); T = cv2.GaussianBlur(T, (0, 0), max(.018 / d * w / 1280, .4))      # 렌즈에 닿을 듯 가까운 것은 초점이 나간다
    lum = rgb @ np.array([.3, .55, .15], np.float32); q = lum > np.percentile(lum, 55); col = rgb[q].mean(0) if q.any() else np.array([1., .6, .3]); return rgb * (1 - a) + (col * (np.clip(T, .02, 1.1) / .62)[..., None] ** 1.15 * a).astype(np.float32)
def in_pose(S, t):
    c = cam(t); d = max(-c['loc'][1] - M.R * math.cos(np.pi / 12) * .965, 0.); K.camera(**{**c, 'clip': (max(.012, d + .012) if t > 2.1 else .012, 20000)}); M.turn(S, angle(t)); fire(S, t)
def out_pose(S, t):
    c = cam(t); f = float(FL.ease(t, 2.9, 3.7)); K.camera(**{**c, 'clip': (.0008, 20000), **(dict(fstop=M.CAM['fstop'] / max(f, .04), focus=M.CAM['focus'] if t > 3.7 else abs(c['loc'][1]) - M.R * .9) if f > .02 else {})}); M.turn(S, angle(t)); fire(S, t)
def in_post(S, L, t): return star(candle(S, L, months(S, L, L['rgb'], t, True), t) * float(FL.ease(t, .0, .46, 1.7)), 1 - FL.ease(t, .30, .80, 1.6), r=2. + 3.5 * FL.ease(t, .0, .5, 1.6), glow=1. + 2. * FL.ease(t, 0, .5, 1.6))
def out_post(S, L, t): u = FL.ease(t, 2.5, 3.5, 1.6); L = {**L, 'rgb': veil(S, L, months(S, L, L['rgb'], t, False), t)}; return L['rgb'] * (1 - u) + M.post(S, L, t) * u
def in_build(S):
    for o in S['hands'] + [S['bar'], S['cord'], S['flame']] + list(S['me'].children_recursive) + [o for o in bpy.data.objects if o.name.startswith(('fuzz', 'cord fuzz', 'scarf'))]: o.hide_render = True            # 등 안에서는 손이 보이지 않는다
    c = K.SC().cycles; c.samples = max(3, round(c.samples * .65)); c.diffuse_bounces = 2; c.max_bounces = c.transmission_bounces = 5      # 안쪽은 빛이 여러 번 튀어 비싸다: 표본을 줄이고 고르기에 맡긴다
def near_build(S): c = K.SC().cycles; c.samples = max(4, round(c.samples * .7))          # 빠르게 물러나는 0.5초: 표본을 조금 줄인다
SHOTS = {'far': dict(scene='p13', module='lantern', t=(2.8, DUR), pose=out_pose, post=out_post, key=15, cut=lambda S, L, t: FL.ease(t, 2.80, 2.87, 1.5)),
         'near': dict(scene='p13', module='lantern', t=(140 / 60, 172 / 60), pose=out_pose, post=out_post, build=near_build, key=60, steady=False, cut=lambda S, L, t: FL.ease(t, 2.335, 2.40, 1.5)),            # 종이 바로 앞은 잇지 않고 한 장씩 진짜로 그린다(시작이 60fps 장에 딱 맞아야 한다)
         'in': dict(scene='p13', module='lantern', t=(0, 2.42), pose=in_pose, post=in_post, build=in_build, key=15)}
def look(t, LK):
    """안쪽은 1장의 벽처럼 어둑한 호박빛으로 눌러 두고, 종이를 지날 때 눈이 부시지 않게 한 번 더 낮춘다"""
    k = LK['far']; w = float(FL.ease(t, .42, .95, 1.6) * (1 - FL.ease(t, 2.45, 3.05, 1.5))); return {**k, 'ev': k['ev'] - 1.10 * w - .30 * math.exp(-((t - 2.46) / .22) ** 2), 'vignette': k['vignette'] + .16 * w}
if __name__ == '__main__': FL.main(globals())
