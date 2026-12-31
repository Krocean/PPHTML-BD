"""9장 「8월」: 스페인 고원의 밀밭 위, 대낮에 꺼진 해. 코로나와 다이아몬드 한 알, 고개 든 사람들, 양산을 쓴 '나'."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', HERE, os.path.join(HERE, '../p08')]
import k26 as K, people, fig, corona as CO, numpy as np, bpy, cv2
from mathutils import Matrix, Vector
rng = np.random.default_rng
CIRCLE = (806, 262, 150); FLAME = (352, 560); QUIET = [(50, 60, 560, 430)]
LOOK = dict(ev=0., bloom=.07, thresh=1., bsize=1.4, vignette=.22, power=1.16, sat=1.15); START = dict(world=(.01, .012, .02), bounces=4, clamp=4.); PERIOD = None
VENUS, JUPITER = (1010, 372), (596, 214)                         # 웹에서 켤 별 자리(px). 그림에는 넣지 않았다
# ---------------------------------------------------------------- 렌즈
LENS = 28.; F = LENS / 36 * K.W; HOR = 575.; CZ = .75; PITCH = math.atan((HOR - 360) / F); CAM = np.array([0, 0, CZ]); FW = np.array([0, math.cos(PITCH), math.sin(PITCH)]); UPV = np.array([0, -math.sin(PITCH), math.cos(PITCH)]); RT = np.array([1., 0, 0])
def ray(x, y): x, y = np.asarray(x, float)[..., None], np.asarray(y, float)[..., None]; return RT * (x - 640) / F + UPV * (360 - y) / F + FW
SUN_D = 3000.; SUN = CAM + ray(*CIRCLE[:2]) * SUN_D; SUN_R = CIRCLE[2] / F * SUN_D; SDIR = (SUN - CAM) / np.linalg.norm(SUN - CAM); AZ = math.atan2(SDIR[0], SDIR[1])
def ground(x, y):
    """땅의 높이(m): 가까이는 고르고 멀수록 너울진다"""
    x, y = np.asarray(x, float), np.asarray(y, float); f = np.clip((y - 18) / 60, 0, 1); return f * (.55 * np.sin(x * .021 + y * .013) + .40 * np.sin(x * .047 - y * .026 + 1.3)) - .25 * np.clip((y - 60) / 200, 0, 1) + .012 * np.sin(x * 2.1 + y * .7) * np.sin(x * .6 - y * 1.7)
def spot(px, d):
    """화면 px 의 세로줄 위, 앞으로 d(m) 떨어진 땅의 점"""
    x = 0.
    for _ in range(4): z = float(ground(x, d)); dep = d * math.cos(PITCH) + (z - CZ) * math.sin(PITCH); x = (px - 640) / F * dep
    return np.array([x, d, z])
# ---------------------------------------------------------------- 하늘
def sky_dir(D):
    """방향(…,3) -> 개기일식 하늘의 빛: 해 둘레의 짙은 남색, 사방 지평선의 노을 띠"""
    D = np.asarray(D, np.float32); e = np.degrees(np.arcsin(np.clip(D[..., 2], -1, 1))); az = np.degrees(np.arctan2(D[..., 0], D[..., 1])) - math.degrees(AZ); s = np.clip(D @ SDIR.astype(np.float32), -1, 1); ang = np.degrees(np.arccos(s)); side = .78 + .30 * (1 - np.exp(-(az / 26.) ** 2)); wob = 1 + .10 * np.sin(np.radians(az * 5.3 + 20)) + .06 * np.sin(np.radians(az * 13. + 80)); h = np.maximum(e, 0) / wob; g = lambda a, p=1.: np.exp(-(h / a) ** p)[..., None]
    c = np.array([.0036, .0066, .0175]) * (1 + .5 * np.exp(-h / 30.))[..., None] + np.array([.010, .017, .030]) * g(17., 1.4) + side[..., None] * (np.array([.085, .062, .055]) * g(8.5, 1.6) + np.array([.30, .125, .040]) * g(4.6, 1.5) + np.array([.62, .20, .035]) * g(2.0, 1.3))
    return (c * (e > -.8)[..., None] + np.array([.012, .010, .010]) * (e <= -.8)[..., None]).astype(np.float32)
def clouds(D):
    """지평선 위의 얇은 띠구름 (가려진 정도, 밑면의 빛)"""
    e = np.degrees(np.arcsin(np.clip(D[..., 2], -1, 1))); az = np.degrees(np.arctan2(D[..., 0], D[..., 1])); q = rng(31); n = np.zeros((256, 1024), np.float32)
    for sx, sy, w in ((46, 5, 1.), (18, 2.4, .6), (7, 1.2, .35)): a = cv2.GaussianBlur(q.standard_normal(n.shape).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy); n += w * a / a.std()
    v = cv2.remap(n, ((az + 50) / 100 * 1024).astype(np.float32), ((12 - e) / 12 * 256).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); b = np.exp(-((e - 3.6) / 1.5) ** 2) + .8 * np.exp(-((e - 6.4) / 1.) ** 2); return np.clip((v - .55) * .9, 0, 1) * np.clip(b, 0, 1)
def world():
    h, w = 128, 256; v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing='ij'); e = (.5 - v) * math.pi; a = -(u - .5) * 2 * math.pi; D = np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1); im = np.clip(sky_dir(D), 0, 4); t = K.SC().world.node_tree; b = t.nodes['Background']; n = t.nodes.new('ShaderNodeTexEnvironment'); n.image = K.image(im, 'sky9', srgb=False); t.links.new(n.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.
# ---------------------------------------------------------------- 들판
ROW = .17
def rowc(x, y): return x * math.cos(AZ) - y * math.sin(AZ)       # 이랑을 가로지르는 거리. 이랑은 검은 해 아래로 모인다
def m_field():
    n = K.N('field'); c = n.coord('Object'); m = n('Mapping', [c]); m.inputs['Rotation'].default_value = (0, 0, AZ); s = n('SeparateXYZ', [m]); big = n('TexNoise', Vector=c, Scale=.10, Detail=5).outputs[0]; mid = n('TexNoise', Vector=n('Mapping', [m, None, None, (3., .55, 1.)]), Scale=1.6, Detail=6).outputs[0]; fine = n('TexNoise', Vector=c, Scale=34., Detail=5, Roughness=.7).outputs[0]
    w = n.math('ADD', .5, n.math('MULTIPLY', .5, n.math('SINE', n.math('MULTIPLY', s.outputs[0], 2 * math.pi / ROW)))); lane = n.math('ADD', .5, n.math('MULTIPLY', .5, n.math('SINE', n.math('MULTIPLY', n.math('ADD', s.outputs[0], n.math('MULTIPLY', big, .8)), 2 * math.pi / 5.2)))); straw = n.math('MULTIPLY', n.math('ADD', n.math('MULTIPLY', w, .55), n.math('MULTIPLY', fine, .8)), n.map(mid, .3, .7, .55, 1.2)); straw = n.math('MULTIPLY', straw, n.map(lane, 0, 1, .62, 1.15))
    col = n.ramp(straw, (.15, (.055, .038, .022)), (.5, (.21, .145, .070)), (.85, (.42, .30, .145))); return n.out(n.bsdf(Base_Color=col, Roughness=.9, Normal=n.bump(n.math('ADD', w, n.math('MULTIPLY', fine, 1.4)), .9, .05), Sheen_Weight=.25))
def m_straw(name='straw', a=(.36, .24, .10), b=(.62, .46, .22)):
    n = K.N(name); i = n('HairInfo'); c = n.mix(i.outputs['Random'], a, b); return n.out(n('MixShader', [.35, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)]))
def field(S):
    ny, nx = 340, 300; y = 1.2 * (900. / 1.2) ** (np.arange(ny) / (ny - 1)); u = np.linspace(-1, 1, nx); X = u[None] * (y[:, None] * 1.05 + 5); Y_ = np.repeat(y[:, None], nx, 1); Z = ground(X, Y_); S['field'] = K.mesh('field', np.stack([X, Y_, Z], -1).reshape(-1, 3), people.grid_faces(nx, ny, False)[:, ::-1], m_field())
    q = rng(3); n = 62000; d = 2.6 * (62. / 2.6) ** q.random(n) ** .86; x = q.uniform(-1, 1, n) * (d * .78 + .5); k = np.round(rowc(x, d) / ROW) * ROW + q.normal(0, .016, n) - rowc(x, d); x = x + k; h = q.uniform(.085, .17, n) * (1 - .55 * (np.abs((rowc(x, d) % 5.2) - 2.6) < .30)); r = np.where(q.random(n) < .12, .45, .12); tl = q.normal(0, 1, (n, 2)) * (r * h)[:, None]; b = np.stack([x, d, ground(x, d) - .01], 1); P = np.stack([b, b + np.c_[tl * .4, h * .55], b + np.c_[tl, h]], 1); S['stubble'] = K.tubes('stubble', P, .0016 * (1 + d / 13.), m_straw(), taper=False)
    m = 9000; d = 2.6 * (30. / 2.6) ** q.random(m) ** .9; x = q.uniform(-1, 1, m) * (d * .78 + .5); a = q.uniform(0, 6.28, m); l = q.uniform(.06, .20, m); b = np.stack([x, d, ground(x, d) + q.uniform(.004, .07, m)], 1); e = np.stack([np.cos(a) * l, np.sin(a) * l, q.normal(0, .03, m)], 1); K.tubes('litter', np.stack([b - e, b + [0, 0, .008], b + e], 1), .0015 * (1 + d / 13.), m_straw('litter', (.42, .30, .14), (.70, .54, .28)), taper=False)
def bale_mesh(seed=0, R=.72, W=1.22, hair=2600):
    """둥근 짚더미: 말린 짚의 나선, 눌린 굴곡, 삐져나온 짚"""
    q = rng(seed); nu, nw = 128, 26; t = np.linspace(0, 2 * np.pi, nu, endpoint=False); w = np.linspace(-1, 1, nw); r = R * (1 - .055 * np.abs(w) ** 7)[:, None] * (1 + .012 * np.sin(5 * t + seed) + .010 * np.sin(11 * t + 2 * seed) + q.normal(0, .004, (nw, nu))); z = r * np.sin(t); z = np.where(z < -R * .86, -R * .86 + (z + R * .86) * .3, z); V = np.stack([np.repeat(w[:, None] * W / 2, nu, 1), r * np.cos(t), z + R * .90], -1).reshape(-1, 3); F_ = [people.grid_faces(nu, nw)]; n = len(V); Vs = [V]
    for s in (-1, 1):                                    # 양 끝 면: 나선으로 말린 켜
        k = 22; rr = np.linspace(1, .02, k)[:, None]; e = V[(0 if s < 0 else nw - 1) * nu:][:nu]; c = np.array([s * W / 2, 0, R * .9]); f = c + (e - c) * rr[..., None]; f[..., 0] += s * (.030 * np.sin(rr * 40 + t) * (1 - rr ** 6) + q.normal(0, .010, (k, nu)) + .02 * (1 - rr)); Vs.append(f.reshape(-1, 3)); g = people.grid_faces(nu, k) + n; F_.append(g if s > 0 else g[:, ::-1]); n += nu * k
    m = hair; a = q.uniform(0, 2 * np.pi, m); x = q.uniform(-1, 1, m) * W / 2; sd = q.random(m) < .25; rr = np.where(sd, np.sqrt(q.random(m)) * R, R * .995); x = np.where(sd, np.sign(x) * W / 2, x); b = np.stack([x, rr * np.cos(a), rr * np.sin(a) + R * .9], 1); o = np.stack([np.where(sd, np.sign(x), 0), np.where(sd, 0, np.cos(a)), np.where(sd, 0, np.sin(a))], 1); g = np.stack([q.normal(0, .5, m), -np.sin(a), np.cos(a)], 1) * q.choice([-1, 1], m)[:, None]; l = q.uniform(.03, .11, m)[:, None]; hp = np.stack([b, b + (o * .35 + g * .6) * l, b + (o * .7 + g) * l + [0, 0, -.01]], 1); hp = hp[b[:, 2] > .03]; return np.concatenate(Vs), np.concatenate(F_), hp
def m_bale():
    n = K.N('bale'); c = n.coord('Object'); s = n('SeparateXYZ', [c]); y, z = s.outputs[1], n.math('SUBTRACT', s.outputs[2], .65); r = n.math('SQRT', n.math('ADD', n.math('MULTIPLY', y, y), n.math('MULTIPLY', z, z))); a = n.math('ARCTAN2', z, y); v = n('CombineXYZ', [n.math('MULTIPLY', s.outputs[0], 9.), n.math('MULTIPLY', r, 60.), n.math('MULTIPLY', a, 3.)]); t = n('TexNoise', Vector=v, Scale=1.6, Detail=7, Roughness=.7).outputs[0]; f = n('TexNoise', Vector=c, Scale=70., Detail=4).outputs[0]; net = n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', s.outputs[0], 9.)), .93)
    k = n.math('ADD', n.math('MULTIPLY', t, .7), n.math('MULTIPLY', f, .3)); return n.out(n.bsdf(Base_Color=n.ramp(k, (.30, (.075, .048, .022)), (.5, (.30, .20, .085)), (.72, (.52, .38, .18))), Roughness=.85, Normal=n.bump(k, .9, .03), Sheen_Weight=.3))
BALES = [(1138, 9.6, 62), (1010, 27, 20), (548, 33, 75), (690, 58, 40), (905, 74, 100), (240, 46, 15), (120, 72, 60), (1230, 50, 95), (470, 96, 30), (1110, 105, 45), (770, 130, 80), (60, 120, 10), (350, 150, 70), (1000, 170, 20)]
def bales(S):
    m, st = m_bale(), m_straw('bale.straw'); V, Fc, hp = bale_mesh(0, hair=5200); o = K.mesh('bale', V, Fc, m); h = K.tubes('bale.hair', hp, .0017, st, taper=False); V2, F2, hp2 = bale_mesh(5, hair=1500); o2 = K.mesh('bale2', V2, F2, m); h2 = K.tubes('bale2.hair', hp2, .0045, st, taper=False); S['bales'] = []
    for i, (px, d, a) in enumerate(BALES):
        p = spot(px, d); e = people._empty('bale%d' % i); e.location = p; e.rotation_euler = (0, 0, math.radians(a))
        for src in ((o, h) if i == 0 else (o2, h2)): c = src if i in (0, 1) else bpy.data.objects.new(src.name, src.data); c.name = '%s.%d' % (src.name, i); (i in (0, 1)) or K.link(c); c.parent = e
        S['bales'].append(e)
def hills(S):
    """먼 언덕과 고원: 겹겹의 윤곽"""
    def ridge(name, y, base, amp, seed, col, flat=0.):
        q = rng(seed); n = 700; x = np.linspace(-1.1, 1.1, n) * y; h = np.zeros(n)
        for f, a in ((1.3, 1.), (2.9, .55), (6.1, .28), (13., .12), (29., .05), (61., .03)): h += a * np.sin(f * x / y * 3.1 + q.uniform(0, 6.28))
        h = base + amp * (np.tanh(h * (1 + 2 * flat)) if flat else h) * (1 - .0 * x); h += q.normal(0, amp * .012, n); V = np.concatenate([np.stack([x, np.full(n, y), h], 1), np.stack([x, np.full(n, y), np.full(n, -60.)], 1)]); i = np.arange(n - 1); return K.mesh(name, V, np.stack([i, i + 1, i + n + 1, i + n], 1), K.plain(name, col, .95), False)
    S['hill0'] = ridge('hill0', 950., 7., 7.5, 3, (.035, .028, .020)); S['hill1'] = ridge('hill1', 2600., 40., 28., 8, (.03, .027, .028), .5); S['hill2'] = ridge('hill2', 7000., 150., 85., 14, (.03, .03, .035), 1.2)
def village(S):
    """지평선 위의 작은 마을: 네모난 종탑의 교회, 박공지붕 집들. 어두워지자 저절로 켜진 가로등"""
    q = rng(41); V, Fc, o = [], [], 0; Dv = 420.; pxm = F / Dv; xc = (474 - 640) / pxm; lamp = []
    def box(x, w, z0, h, gable=0., d=5.):
        nonlocal o; a = np.array([[x - w / 2, Dv, z0], [x + w / 2, Dv, z0], [x + w / 2, Dv, z0 + h], [x, Dv, z0 + h + gable], [x - w / 2, Dv, z0 + h]]); b = a + [0, d, 0]; V.append(np.vstack([a, b])); Fc.extend([[o, o + 1, o + 2, o + 4], [o + 4, o + 2, o + 3], [o + 2, o + 7, o + 8, o + 3], [o + 4, o + 3, o + 8, o + 9]]); o += 10
    for i in range(20): x = q.normal(0, 13) + (6 if i % 2 else -5); w = q.uniform(3.6, 7.5); box(xc + x, w, -2, q.uniform(4.0, 6.2), w * .20)
    t = xc + 3.5; box(t - 6.6, 12.5, -2, 8.6, 2.2); box(t, 3.5, -2, 14.6, 0); box(t, 4.0, 12.5, .5, 0); box(t, 2.5, 12.9, 2.5, 0); box(t, 2.6, 15.2, .25, 2.4); box(t, .16, 17.6, 1.5, 0, .2)
    K.mesh('village', np.concatenate(V), Fc, K.plain('village', (.010, .008, .007), .9), False); xs = np.r_[xc + q.normal(0, 15, 13), t + 3, t - 11]; S['streetP'] = np.c_[xs, np.full(len(xs), Dv - 2), q.uniform(1.2, 3.0, len(xs))]; S['streetA'] = q.uniform(.4, 1.3, len(xs))
def trees(S):
    """참나무 몇 그루: 둥글고 넓은 갓"""
    q = rng(52); m = K.plain('oak', (.016, .015, .010), .95); base = []
    for j in range(3):
        c = np.c_[q.normal(0, 1.25, 9), q.normal(0, .9, 9), q.uniform(2.6, 4.3, 9)]; r = q.uniform(.85, 1.45, 9); f = lambda p, c=c, r=r, j=j: np.min(np.stack([np.linalg.norm((p - a) / [1.15, 1.1, .82], axis=1) - b for a, b in zip(c, r)]), 0).astype('f4') + (.34 * people.noise(p, (1.7,) * 3, (j, 3, 5)) + .20 * people.noise(p, (4.2,) * 3, (j, 8, 2))).astype('f4'); v, g = people.iso(f, np.array([-4., -3.2, 1.0]), np.array([4., 3.2, 6.2]), .14, .4); tr = np.array([[-.2, 0, -.3], [.2, 0, -.3], [.14, 0, 2.6], [-.14, 0, 2.6], [.55, 0, 3.4], [.38, 0, 3.4], [-.6, 0, 3.4], [-.42, 0, 3.4]]); k = len(v); g = np.concatenate([g if g.shape[1] == 3 else np.concatenate([g[:, :3], g[:, [0, 2, 3]]]), k + np.array([[0, 1, 2], [0, 2, 3], [3, 2, 4], [3, 4, 5], [3, 2, 7], [2, 7, 6]])]); base.append(K.mesh('oak%d' % j, np.vstack([v, tr]), g, m, False).data)
    S['oaks'] = []
    for i, (px, d, k) in enumerate([(884, 205, 1.1), (922, 260, 1.), (1068, 175, 1.15), (1172, 300, 1.2), (1262, 220, 1.), (742, 330, 1.1), (560, 380, 1.2), (431, 240, .9), (392, 330, 1.1), (196, 215, 1.05), (88, 290, 1.2), (24, 190, 1.)]): o = bpy.data.objects.new('oak.%d' % i, base[i % 3]); K.link(o); o.location = spot(px, d); o.rotation_euler = (0, 0, q.uniform(0, 6.28)); o.scale = (k, k, k * q.uniform(.9, 1.1)); S['oaks'].append(o)
    for j in range(3): bpy.data.objects.remove(bpy.data.objects['oak%d' % j])
# ---------------------------------------------------------------- 사람들
Q = dict(pel=(-.012, .018, .948), che=(-.006, -.016, 1.250), nek=(-.002, -.018, 1.452), roll=2., sr=-1., yaw=0., head=(-34, 2, -2), fl=(-.100, .0, 0, 10), fr=(.118, .050, 0, 20), hl=(-.235, .030, .800), pl=(-.4, -1., .1), hr=(.240, .035, .800), pr=(.4, -1., .1), sh=-.01)
WATCH = dict(look={}, glass=dict(hl=(-.065, .175, 1.615), hr=(.065, .175, 1.615), pl=(-1, -.1, -.7), pr=(1, -.1, -.7), head=(-30, 0, 0)), clap=dict(hl=(-.040, .270, 1.400), hr=(.040, .285, 1.415), pl=(-1, -.1, -.5), pr=(1, -.1, -.5)), high=dict(hl=(-.055, .090, 1.985), hr=(.055, .100, 2.0), pl=(-1, .1, 0), pr=(1, .1, 0), head=(-28, 0, 2)), cheer=dict(hl=(-.36, .05, 1.93), hr=(.38, .03, 1.95), pl=(-1, .2, -.4), pr=(1, .2, -.4)), point=dict(hr=(.215, .43, 1.70), pr=(1, -.2, -.6), head=(-30, -6, 3)), hip=dict(hl=(-.215, .02, 1.02), pl=(-1, -.55, .1), hr=(.14, .16, 1.60), pr=(1, -.2, -.6), head=(-30, 5, 0)), arm=dict(hr=(.42, -.10, 1.36), pr=(.3, -1., .3), head=(-32, -8, 6)))
STYLE = dict(look=('trousers', 'short', 1.), glass=('shorts', 'short', 1.), clap=('skirt', 'long', .93), high=('trousers', 'curly', .97), cheer=('shorts', 'short', .95), point=('trousers', 'short', 1.04), hip=('skirt', 'curly', .92), arm=('trousers', 'short', 1.02))
def watcher(kind):
    people.POSE['w9'] = {**Q, **WATCH[kind]}; J = people._pose('w9'); lg, hr, k = STYLE[kind]; j = dict(face=np.array([0, 1., 0]), pel=J['pel'], wai=(J['pel'] + J['che']) / 2, che=J['che'], nek=J['nek'], hc=J['head'], RH=J['RH'], legs=lg, bare=True, hem=.5, hb=.010, hh=.008, sleeve=.62)
    for s, sg in (('l', -1), ('r', 1)):
        for a in 'SEWHKA': j[a + s] = J[a + s]
        t = math.radians(J['F' + s][1]); j['T' + s] = np.array([math.sin(t), math.cos(t), 0]); d = people._n(j['W' + s] - j['E' + s]); up = {'clap': [-sg, 0, .1], 'high': [-sg, 0, 0]}.get(kind, [-sg * .8, .5, .2]); j['hd' + s] = d + ([0, .3, .9] if kind in ('clap', 'high') else [0, 0, 0]); j['hu' + s] = np.array(up, float); j['hc' + s] = .35 if kind != 'cheer' else .1
    parts = fig.athlete(j, .96 * k, hr, list(WATCH).index(kind) + 1, .016); V, Fc, M = [], [], []; o = 0
    for n, v, f, m in parts: V.append(v); Fc.append(f + o); M.append(np.full(len(v), dict(skin=0, hair=1, jersey=2, shorts=3, boots=4, socks=0)[m], 'f4')); o += len(v)
    return kind, np.concatenate(V), np.concatenate(Fc), np.concatenate(M)
def crowd9():
    f = os.path.join(HERE, 'crowd.npz')
    if not os.path.exists(f): R = [watcher(k) for k in WATCH]; np.savez_compressed(f, **{a + k: x for k, v, fc, m in R for a, x in (('v', v.astype('f4')), ('f', fc.astype(np.uint32)), ('m', m.astype('u1')))})
    z = np.load(f); return {k: (z['v' + k], z['f' + k].astype(np.int64), z['m' + k].astype('f4')) for k in WATCH}
def m_folk():
    n = K.N('folk'); a = n('Attribute', attribute_name='part').outputs['Fac']; r = n('ObjectInfo').outputs['Random']; shirt = n.ramp(r, (0., (.30, .29, .27)), (.2, (.10, .025, .02)), (.4, (.035, .045, .075)), (.6, (.30, .22, .10)), (.8, (.06, .06, .065)), (1., (.22, .25, .27)), mode='CONSTANT'); pant = n.ramp(n.math('FRACT', n.math('MULTIPLY', r, 7.3)), (0., (.03, .035, .055)), (.4, (.10, .085, .06)), (.7, (.02, .02, .022)), mode='CONSTANT'); c = n.mix(n.math('GREATER_THAN', a, .5), (.20, .115, .07), (.012, .009, .008)); c = n.mix(n.math('GREATER_THAN', a, 1.5), c, shirt); c = n.mix(n.math('GREATER_THAN', a, 2.5), c, pant); c = n.mix(n.math('GREATER_THAN', a, 3.5), c, (.02, .018, .016)); return n.out(n.bsdf(Base_Color=c, Roughness=.75, Sheen_Weight=.2))
FOLK = [(700, 21, 'look'), (738, 21.6, 'arm'), (764, 21.7, 'clap'), (838, 25, 'high'), (872, 24, 'glass'), (925, 19.5, 'cheer'), (960, 30, 'point'), (985, 31, 'look'), (1050, 23, 'clap'), (1240, 17, 'glass'), (1190, 26, 'look'), (1215, 27, 'hip'), (618, 40, 'glass'), (640, 41, 'look'), (580, 52, 'cheer'), (660, 62, 'high'), (532, 44, 'clap'), (560, 45, 'look'), (600, 74, 'point'), (400, 90, 'look'), (240, 52, 'glass'), (212, 53, 'clap'), (180, 50, 'look'), (100, 38, 'hip'), (72, 37, 'arm'), (46, 37.5, 'look'), (150, 80, 'high'), (300, 88, 'look')]
def folk(S):
    M = m_folk(); base = {k: K.mesh('folk.' + k, v, f, M, attrs=dict(part=m)) for k, (v, f, m) in crowd9().items()}; q = rng(17); L = list(FOLK); ks = list(WATCH)
    for _ in range(46): d = 45 + 150 * q.random() ** 1.4; L.append((q.uniform(20, 1260), d, ks[q.integers(len(ks))]))
    S['folk'] = []
    for i, (px, d, k) in enumerate(L):
        p = spot(px, d); o = bpy.data.objects.new('folk%d' % i, base[k].data); K.link(o); o.location = p; o.rotation_euler = (0, 0, -math.atan2(SUN[0] - p[0], SUN[1] - p[1]) + q.normal(0, .16)); s = q.uniform(.92, 1.06) if q.random() > .14 else q.uniform(.62, .75); o.scale = (s, s, s * q.uniform(.98, 1.02)); S['folk'].append(o)
    for i, k in ((2, .60), (9, .56), (18, .62)): a = S['folk'][i]; o = bpy.data.objects.new('kid%d' % i, base['cheer' if i != 9 else 'point'].data); K.link(o); s = a.scale[2]; o.location = np.array(a.location) + [0, 0, s * 1.47 - .93 * k]; o.rotation_euler = a.rotation_euler; o.scale = (k,) * 3; S['folk'].append(o)          # 목말 탄 아이
    for o in base.values(): bpy.data.objects.remove(o)
# ---------------------------------------------------------------- 장면
def build():
    S = dict(corona=1., diamond=1., swell=0., unfurl=1., twist=0., skyk=1., sunpos=SUN, sun_r=SUN_R); K.SC().render.film_transparent = True; world(); field(S); bales(S); hills(S); folk(S); S['me'] = people.me(page=9, power=34.)
    S['key'] = K.light('SUN', (0, 0, 0), tuple(-SDIR), e=.30, col=(.84, .92, 1.), size=10., name='corona', cam=False); b = spot(1138, 9.6); S['dusk'] = K.light('AREA', (b[0] - 4.4, b[1] - 2.0, .9), tuple(b + [0, -.5, .8]), e=11., col=(1., .48, .20), size=1.2, name='dusk', cam=False); village(S); trees(S); return S
def pose(S, t=0.):
    K.camera(tuple(CAM), tuple(CAM + FW), lens=LENS); p = spot(291, 12.1); S['me'].location = p; S['me'].rotation_euler = (0, 0, -math.atan2(SUN[0] - p[0], SUN[1] - p[1]) * .55)
def disc(S):
    """지금 카메라에서 본 해의 자리(px)와 반지름(px)"""
    q, z = K.px(S['sunpos']); return q[0, 0], q[0, 1], S['sun_r'] * K.SC().camera.data.lens / 36 * K.W / z[0]
def silk(S, X, Y_, R, ppr):
    """코로나. unfurl 0 -> 1: 테두리에서 비단처럼 풀려 나온다(그동안 twist 라디안만큼 감겨 있다가 펴진다)"""
    if S['unfurl'] >= 1 and not S['twist']: return CO.at(X, Y_, ppr, swell=S['swell'])
    u = S['unfurl']; far = np.abs((np.arctan2(Y_, X) - math.radians(CO.DIAMOND) + np.pi) % (2 * np.pi) - np.pi) / np.pi; w_ = np.clip(1.75 * u - .75 * far, 0, 1) if u < 1 else np.ones_like(far)          # 다이아몬드에서 시작해 양쪽으로 감싸며 풀린다
    a = S['twist'] * (1 - u) * np.clip(R - 1, 0, 6) ** .7; c, s = np.cos(a), np.sin(a); reach = 1. + .22 * min(u * 4, 1) + 6.4 * w_ ** 1.5; C = CO.at(X * c - Y_ * s, X * s + Y_ * c, ppr, swell=S['swell'])
    if u >= 1: return C
    lum = C @ np.array([.3, .5, .2]); thr = (lum / (lum + .16 * np.maximum(R, 1.) ** -2.2)) - .5; m = np.clip((reach * (1 + .30 * thr) - R) / (.16 + .80 * (reach - 1)), 0, 1); return C * (m * m * (3 - 2 * m) * (1 + 1.0 * (1 - w_) * np.exp(-((R - reach * .8) / (.15 + .30 * reach)) ** 2)))[..., None]          # 밝은 줄기가 먼저 뻗는다
def rim(S): M = np.array(K.SC().camera.matrix_world); t = np.linspace(0, 6.28, 60)[:, None]; return S['sunpos'] + S['sun_r'] * (np.cos(t) * M[:3, 0] + np.sin(t) * M[:3, 1])
def post(S, L, t=0.):
    Z = L['z']; h, w = Z.shape; k = w / K.W; a = np.clip(L['a'], 0, 1)[..., None]; D = K.where(np.ones_like(Z)) - np.array(K.SC().camera.location, np.float32); D /= np.linalg.norm(D, axis=-1, keepdims=True); sk = sky_dir(D); cl = clouds(D)[..., None]; sk = sk * (1 - .55 * cl) + cl * np.array([.030, .016, .016], np.float32)
    cx, cy, r = disc(S); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = ((xx + .5) / k - cx) / r; Y_ = -((yy + .5) / k - cy) / r; R = np.hypot(X, Y_); m = np.clip((1 - R) * r * k + .5, 0, 1)[..., None]; low = np.clip((np.degrees(np.arcsin(np.clip(D[..., 2], -1, 1))) + .35) / 5.2, 0, 1)[..., None] ** .6; C = silk(S, X, Y_, R, r * k) * S['corona']; sk = sk * S['skyk']; sk = (sk + C * low) * (1 - m) + m * CO.moon(X, Y_)[..., None] * np.array([.0005, .0008, .0017])
    rgb = L['rgb']; Zg = np.where(L['a'] < .5, 0, np.where(Z > 9e4, cv2.erode(Z, np.ones((3, 3), np.uint8)), Z)); hz = sky_dir(np.stack([D[..., 0], D[..., 1], np.full(D.shape[:2], .012, np.float32)], -1)); f = 1 - np.exp(-np.maximum(Zg - 60, 0) / 5200.); f = (cv2.GaussianBlur(f.astype(np.float32), (0, 0), .8) * .92)[..., None]; rgb = rgb * (1 - f) + hz * .55 * f; rgb = (rgb + (1 - a) * sk).astype(np.float32); K.sparks(rgb, np.where(L['a'] < .5, 1e5, Z).astype(np.float32), S['streetP'], .9, np.array([[1., .60, .24]]) * (S['streetA'] * 5.)[:, None], soft=6.); rgb = (rgb + CO.diamond(X, Y_, S['diamond']) * (1 - a)).astype(np.float32); return rgb - .93 * m * (1 - a) * (K.bloom(rgb, LOOK['bloom'], LOOK['thresh'], LOOK['bsize']) - rgb)
if __name__ == '__main__': K.page(globals())
