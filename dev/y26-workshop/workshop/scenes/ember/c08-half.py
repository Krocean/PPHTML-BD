"""c08-half: 잔디의 둥근 원 안에서 빨간 옷 일곱이 박자에 딱 맞춰 춤춘다. 층층이 앉은 관중과 앞줄이 다 같이 금빛 노를 영차영차 젓는다. 마지막 박에 일곱이 부채처럼 활짝"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, math, bpy
from mathutils import Matrix
DUR = 2.8; B = .45; E, KY = P.ease, P.keys; rad = math.radians                                                                              # 한 박 .45 초. 노는 두 박에 한 번
CUES = [(0., 'beat'), *[(round(B * k, 2), 'row' if k % 2 else 'beat') for k in range(1, 5)], (2.25, 'hit'), (2.3, 'crowd')]
P.stage(wide=5.7, at=(0, .55, .95), size='tall', pitch=27, key=1.05, rim=.9, fill=2.4)

# ---- 잔디 원: 깎은 줄무늬와 흰 테
def disc(r0, r1, z, n=96, m=1): a = np.arange(n) / n * 2 * np.pi; R = np.linspace(r0, r1, m + 1); V = np.stack([np.outer(R, np.cos(a)), np.outer(R, np.sin(a)), np.full((m + 1, n), z)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m), np.arange(n), indexing='ij'); f = lambda x, y: x * n + y % n; return V, np.stack([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], -1).reshape(-1, 4)
R0, NB = 2.04, 9; TV, TF, TM = [], [], []
for b in range(NB):                                                                                                                      # 깎은 줄 아홉
    x = np.linspace(-R0 + 2 * R0 * b / NB, -R0 + 2 * R0 * (b + 1) / NB, 9); y = np.sqrt(np.maximum(R0 ** 2 - x * x, 0)); o = 18 * b; TV += [(p, -q, 0) for p, q in zip(x, y)] + [(p, q, 0) for p, q in zip(x, y)]; TF += [(o + k, o + k + 1, o + k + 10, o + k + 9) for k in range(8)]; TM += [b % 2] * 8
turf = K.mesh('turf', np.array(TV, float), TF, P.clay('t1', (.10, .50, .10), .8, .10), False); turf.data.materials.append(P.clay('t2', (.22, .72, .16), .8, .12)); turf.data.polygons.foreach_set('material_index', np.array(TM, np.int32)); white = P.clay('line', (.97, .97, .95), .6, .9)
for a, b, z in ((R0 - .02, R0 + .07, .004), (.62, .67, .004)): V, F = disc(a, b, z, 96, 1); K.mesh('line', V, F, white)
V, F = disc(R0 + .07, R0 + .071, 0, 96, 1); V[96:, 2] = -.14; K.mesh('side', V, F, P.clay('side', (.08, .34, .08), .8, .05))

# ---- 빨간 옷 일곱: 산처럼 선다(가운데가 맨 뒤). 바깥으로 뻗은 팔이 옆 사람 얼굴을 가리지 않는다
RED = (.95, .030, .040); HAIR = [((.86, .62, .30), 'short'), ((.09, .06, .05), 'short'), ((.42, .22, .10), 'short'), ((.14, .08, .06), 'short'), ((.09, .06, .05), 'short'), ((.30, .16, .09), 'short'), ((.09, .06, .05), 'short')]
PD = [(0, 1.12), (-.58, .58), (.58, .58), (-1.12, -.04), (1.12, -.04), (-1.52, -.74), (1.52, -.74)]
D = [A.actor('man', h=1.66, wear='suit pants', hair=h, hair_col=c, top=RED, bottom=(.82, .02, .03), shoes=(.97, .96, .92), skin=(.95, .60, .43), glow=.09, name=f'd{i}') for i, (c, h) in enumerate(HAIR)]
SW = lambda q: dict(q, arm_r=q['arm_l'], arm_l=q['arm_r'], hip=(-q['hip'][0], *q['hip'][1:]), lean=(q['lean'][0], -q['lean'][1]), twist=-q['twist'], head=(q['head'][0], -q['head'][1], -q['head'][2]), foot_r=(-q['foot_l'][0], *q['foot_l'][1:]), foot_l=(-q['foot_r'][0], *q['foot_r'][1:]))
PA = dict(arm_r=(172, 12, 4, 0), arm_l=(-18, 44, 96, 40), hip=(.085, 0, -.075), lean=(-2, -9), twist=-8., head=(-12, 10, 8), foot_r=(.130, 0, 0, 0), foot_l=(-.150, -.05, 0, -36), lift=0.)                         # 한 손은 하늘, 한 손은 허리, 엉덩이는 쑥
UP = dict(arm_r=(172, 14, 6, 0), arm_l=(172, 14, 6, 0), hip=(0, 0, 0), lean=(-6, 0), twist=0., head=(-14, 0, 0), foot_r=(.120, -.04, .05, -40), foot_l=(-.120, -.04, .05, -40), lift=.15)
LO = dict(arm_r=(36, 26, 62, 0), arm_l=(36, 26, 62, 0), hip=(0, -.06, -.215), lean=(34, 0), twist=0., head=(10, 0, 0), foot_r=(.160, 0, 0, 0), foot_l=(-.160, 0, 0, 0), lift=0.)
def fan(x):
    """마지막 자세. 바깥 팔은 비스듬히 하늘로, 안쪽 손은 허리에. 가운데는 두 팔을 활짝"""
    k = x / 1.52; o = 0 if abs(x) < .1 else 1 if x > 0 else -1; big, sm = (146, 48, 4, 0), (-18, 44, 96, 40); c = (152, 40, 4, 0)                 # 화면 오른쪽(x > 0)에 선 사람의 바깥 팔 = 왼팔(카메라를 보고 서 있다)
    return dict(arm_r=c if o == 0 else sm if o > 0 else big, arm_l=c if o == 0 else big if o > 0 else sm, hip=(.05 * k, 0, -.045), lean=(-6, 13 * o * (.6 + .4 * abs(k))), twist=0., head=(-14, 5 * o, 0), foot_r=(.165, 0, 0, 0), foot_l=(-.165, 0, 0, 0), lift=0.)
def dancer(a, i, t):
    x, y = PD[i]; p, q = PA, SW(PA); T = [(-.2, p), (B - .15, p), (B, q), (2 * B - .15, q), (2 * B, p), (3 * B - .17, p), (3 * B - .02, UP), (3 * B + .13, UP), (4 * B - .02, LO), (5 * B - .13, LO), (5 * B + .02, fan(x))]
    k = A.keyed(t, *T); h = k['hip']; g = math.sin(math.pi * (t / B % 1)) * (t < 5 * B - .1); k['hip'] = (h[0], h[1], h[2] - .018 * g); k['lift'] = k.get('lift', 0.) + .08 * math.sin(math.pi * float(np.clip((t - 5 * B + .12) / .16, 0, 1))); a.pose(at=(x, y, 0), face=0., grip_r='point' if t < 2.6 * B or t > 4.7 * B else 'open', grip_l='point' if t < 2.6 * B or t > 4.7 * B else 'open', toe=16., **k)

# ---- 관중석: 층층의 긴 걸상과, 옆으로 줄지어 앉아 노 젓는 사람들(다섯 사람을 나눠 앉힌다. 모두 한 박자). 찬 빛깔만 써서 빨강이 도드라진다
H = 1.80; SKIN = (.95, .60, .43); NAVY = (.20, .34, .80); KD = [dict(kind='man', hair='short', top=(.06, .36, .98), bottom=(.62, .72, .92)), dict(kind='woman', hair='ponytail', top=(.96, .96, .94), bottom=NAVY, hair_col=(.34, .17, .08)), dict(kind='man', hair='cap', top=(.10, .66, .72), bottom=NAVY, bag=(.96, .96, .94)), dict(kind='woman', hair='bun', top=(.34, .70, .99), bottom=(.62, .72, .92), hair_col=(.12, .07, .05)), dict(kind='man', hair='beanie', top=(.96, .96, .94), bottom=(.10, .40, .80), bag=(.06, .36, .98))]
C = [A.actor(h=H, wear='tee pants', skin=SKIN, glow=.09, name=f'c{i}', **k) for i, k in enumerate(KD)]; OL = 1.42
V1, F1 = A.limb(1., ((0, .030), (1, .030)), 10); V1[:, 2] = (V1[:, 2] - V1[:, 2].min()) / np.ptp(V1[:, 2]) * -(OL - .30); V2, F2 = A.ball((0, 0, -(OL - .16)), (.125, .032, .200), 16, 11); V3, F3 = A.ball((0, 0, .01), (.045, .045, .045), 10, 7); tri = lambda F: np.concatenate([np.asarray(F)[:, [0, 1, 2]], np.asarray(F)[:, [0, 2, 3]]]) if np.shape(F)[1] == 4 else np.asarray(F)
PV, PF = np.concatenate([V1, V2, V3]), np.concatenate([tri(F1), tri(F2) + len(V1), tri(F3) + len(V1) + len(V2)]); OAR = [K.mesh(f'oar{i}', PV + .001 * i, PF, P.clay('oar', (1., .76, .22), .4, 1.6)) for i in range(len(C))]
TIER = [(2.95, .36, -.10, 5, -.34, 2.74), (3.55, 1.24, -.09, 5, -.02, 2.82), (4.15, 2.12, -.08, 5, -.34, 2.90), (-2.62, -.40, .10, 4, -.34, 2.02)]; SEAT = []; step = P.clay('step', (.16, .24, .46), .7, .10)
for n, (y0, z, c, m, dx, sw) in enumerate(TIER):
    X = np.linspace(-sw, sw, 25); q = np.array([(.42, -.02), (-.40, -.02), (-.40, -.13), (.42, -.13)]); V = np.array([(x, y0 + c * x * x + a, z + b) for x in X for a, b in q]); K.mesh('step', V, [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(24) for j in range(4)], step, False)
    for j, x in enumerate((np.arange(m) - (m - 1) / 2) * (1.02 if m == 5 else .92) + dx): SEAT.append((x, y0 + c * x * x, z, 90 + math.degrees(math.atan(2 * c * x)), (j * 2 + n * 3 + (n == 3) + (j == 5)) % 5))
for j, (x, y, z, f, k) in enumerate(SEAT):
    for src, nm in ((C[k].o, 'row'), (OAR[k], 'oar')): o = bpy.data.objects.new(f'{nm}-{j}', src.data); K.link(o); M = np.eye(4); M[:3, :3] = A.rz(rad(f)); M[:3, 3] = (x, y, z); o.matrix_world = Matrix(M.tolist())
[c.hide() for c in C]; [setattr(o, 'hide_render', True) for o in OAR]
def rower(a, oar, u, w):
    """u 0 = 앞으로 숙여 두 팔을 뻗음 .. 1 = 뒤로 젖히며 가슴까지 당김. w: 노 끝을 물에서 들어 올린 만큼. 자리는 몸의 (오른쪽, 앞, 위) -> 월드(face 0 은 -y 를 본다)"""
    l = lambda p, q: p + (q - p) * u; s = H / 1.80; a.pose(at=(0, 0, 0), face=0, hip=(0, 0, -.415), lean=(l(36, -20), 0), hunch=l(15, 2), head=(l(-18, 4), 0, 0), legs=(l(124, 104), 10, l(100, 72), 0), arm_r=(60, 10, 30, 0), arm_l=(60, 10, 30, 0)); X = lambda p: np.array([-p[0], -p[1], p[2]]) * s
    h = np.array((-.13, l(.86, .24), l(.58, .70) - .12 * w)); o = np.array((.46, l(.62, .50), .44)); d = A._n(o - h); a.hand('l', X(h + d * .07), 'fist'); a.hand('r', X(h + d * .30), 'fist'); z = -A._n(X(o) - X(h)); x = A._n(np.cross((0, 0, 1), z)); M = np.stack([x, np.cross(z, x), z], 1); K.move(oar, X(h) + PV @ M.T)
def pose(t):
    """노: 박자(0, .9 ..)에 앞으로 숙였다가 '영차'(.45, 1.35, 2.25)에 힘껏 당긴다. 마지막 당김은 일곱이 활짝 펴는 순간과 같다"""
    [dancer(a, i, t) for i, a in enumerate(D)]; p = t / (2 * B) % 1; q = p + 1 if p < .38 else p; u, w = (1 - E(q, .80, 1.30), math.sin(math.pi * float(np.clip((q - .80) / .50, 0, 1)))) if q > .80 else (E(p, .42, .72), 0.)
    if t > 4 * B + .72 * 2 * B: u, w = 1., 0.
    [rower(a, o, u, w) for a, o in zip(C, OAR)]
if __name__ == '__main__': P.write('c08-half', DUR, pose, only=[0, .45, .9, 1.4, 1.95, 2.6] if '--try' in sys.argv else None)
