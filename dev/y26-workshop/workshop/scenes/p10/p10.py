"""10장 9월: 추석 달밤의 억새밭. 등불 하나를 가운데 두고 도는 강강술래, 바퀴살처럼 뻗는 그림자."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', HERE]
import k26 as K, people, ring as G, maps as MP, numpy as np, bpy, cv2
CIRCLE = (836, 362, 258); FLAME = (836, 362); QUIET = [(50, 60, 500, 560)]; PERIOD = G.PERIOD
LOOK = dict(ev=.35, bloom=.10, vignette=.30, sat=1.30); START = dict(world=(.0055, .0110, .0250), bounces=3)
R = 7.4; ZR = 1.13 * G.SCL; SEC = 2 * math.pi * G.M / G.N                                          # 고리의 반지름, 맞잡은 손의 높이 (m)
LENS = 28; F = LENS / 36 * 1280; D = R * F / CIRCLE[2]      # 손 높이 면에서 1 m = 258/7.4 px
CAMX, CAMY = -2.2, -8.6                                     # 카메라가 떠 있는 자리(고리 가운데 기준). 렌즈는 똑바로 아래, 틀만 민다: 고리는 언제나 완전한 원
HF = 2.45                                                  # 그림자를 만드는 불빛의 높이. 낮을수록 그림자가 길다
AMBER = (1., .47, .14); MOON = (.34, .54, 1.)

def instances(name, P, rot, scl, idx, coll, extra=None):
    """점마다 coll 안의 물체 하나를 놓는다(기하 노드, 가볍다). rot (n,3) 오일러는 나중에 바꿔도 된다. extra: 점마다의 값(재질에서 INSTANCER 속성)"""
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    for k, v, ty in (('rot', rot, 'FLOAT_VECTOR'), ('scl', scl, 'FLOAT'), ('idx', idx, 'INT'), *[(k, v, 'FLOAT') for k, v in (extra or {}).items()]):
        a = me.attributes.new(k, ty, 'POINT'); a.data.foreach_set('vector' if ty == 'FLOAT_VECTOR' else 'value', np.asarray(v, np.int32 if ty == 'INT' else np.float32).ravel())
    o = bpy.data.objects.new(name, me); K.link(o); g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = g.nodes.new; L = g.links.new
    gi, go, ci, ip, er = n('NodeGroupInput'), n('NodeGroupOutput'), n('GeometryNodeCollectionInfo'), n('GeometryNodeInstanceOnPoints'), n('FunctionNodeEulerToRotation'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    def attr(k, ty): q = n('GeometryNodeInputNamedAttribute'); q.data_type = ty; q.inputs['Name'].default_value = k; return next(s for s in q.outputs if s.enabled and s.name == 'Attribute')
    ip.inputs['Pick Instance'].default_value = True; L(gi.outputs[0], ip.inputs['Points']); L(ci.outputs[0], ip.inputs['Instance']); L(attr('idx', 'INT'), ip.inputs['Instance Index']); L(attr('rot', 'FLOAT_VECTOR'), er.inputs[0]); L(er.outputs[0], ip.inputs['Rotation']); L(attr('scl', 'FLOAT'), ip.inputs['Scale']); L(ip.outputs[0], go.inputs[0])
    m = o.modifiers.new('inst', 'NODES'); m.node_group = g; return o

# ---------------------------------------------------------------- 재질
def m_silk():
    """비단: 등불 쪽에서 비쳐 오르는 색, 가는 결"""
    n = K.N('silk'); c = n('Attribute', attribute_name='col').outputs['Color']; q = n('Attribute', attribute_name='weave').outputs['Vector']; w = n('TexNoise', Vector=n('Mapping', [q, None, None, (1, 1, .22)]), Scale=30., Detail=3.); b = n.bump(w.outputs[0], .4, .007); c2 = n.mix(.5, c, n.mix(w.outputs[0], (.7, .7, .7), (1.25, 1.25, 1.25)), 'MULTIPLY')
    return n.out(n('MixShader', [.30, n.bsdf(Base_Color=c2, Roughness=.46, Specular_IOR_Level=.4, Sheen_Weight=.35, Sheen_Roughness=.35, Normal=b), n('BsdfTranslucent', Color=c2, Normal=b)]))
def m_hair(): n = K.N('hair'); c = n('Attribute', attribute_name='col').outputs['Color']; return n.out(n.bsdf(Base_Color=c, Roughness=.58, Specular_IOR_Level=.45, Sheen_Weight=.35, Sheen_Roughness=.4))
def _img(n, arr, name, size, org):
    """땅 그림: 월드 xy 로 붙인다. 행 0 = 아래"""
    a = np.ascontiguousarray(arr); a = a[..., None].repeat(3, 2) if a.ndim == 2 else a; h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2).astype(np.float32).ravel()); i.update(); i.pack(); q = n('TexImage', Vector=n('Mapping', [n.coord('Object'), (-org[0] / size[0], -org[1] / size[1], 0), None, (1 / size[0], 1 / size[1], 1)])); q.image = i; q.extension = 'EXTEND'; return q
def m_soil():
    """밟아 다진 흙마당: 춤추는 발이 닦아 놓은 길, 발자국, 잔돌"""
    n = K.N('soil'); a = MP.soil(R); im = _img(n, np.concatenate([a, a[..., :1] * 0], 2), 'soil', (2 * MP.SOIL,) * 2, (-MP.SOIL,) * 2); s = n('SeparateColor', [im.outputs[0]]); c = n.coord('Object'); f = n('TexNoise', Vector=c, Scale=26., Detail=4, Roughness=.7)
    col = n.ramp(s.outputs[1], (.18, (.060, .034, .018)), (.45, (.175, .108, .058)), (.75, (.33, .22, .125))); col = n.mix(.35, col, n.mix(f.outputs[0], (.75, .75, .75), (1.25, 1.25, 1.25)), 'MULTIPLY'); h = n.math('ADD', s.outputs[0], n.math('MULTIPLY', f.outputs[0], .03)); return n.out(n.bsdf(Base_Color=col, Roughness=.9, Specular_IOR_Level=.22, Normal=n.bump(h, .6, .10)))
def wave(n, S):
    """바람의 물결 0..1 (재질 안에서). 시계 방향으로 휘돌며 밖으로 번진다"""
    v = n('Value'); S.setdefault('phase', []).append(v.outputs[0]); c = n('SeparateXYZ', [n('NewGeometry').outputs['Position']]); x, y = c.outputs[0], c.outputs[1]; r = n.math('SQRT', n.math('ADD', n.math('MULTIPLY', x, x), n.math('MULTIPLY', y, y))); th = n.math('ARCTAN2', y, x); s = n.math('ADD', n.math('MULTIPLY', r, .78), n.math('MULTIPLY', th, 2.)); s = n.math('ADD', s, n.math('MULTIPLY', n.math('SINE', n.math('ADD', n.math('MULTIPLY', x, .31), n.math('MULTIPLY', y, .22))), 1.3)); s = n.math('SINE', n.math('SUBTRACT', s, v.outputs[0])); return n.math('POWER', n.math('ADD', n.math('MULTIPLY', s, .5), .5), 1.5)
def wave_np(P, t): x, y = P[:, 0], P[:, 1]; return (.5 + .5 * np.sin(.78 * np.hypot(x, y) + 2 * np.arctan2(y, x) + 1.3 * np.sin(.31 * x + .22 * y) - 2 * math.pi * t / PERIOD)) ** 1.5
def stand(n, nor, k):
    """서 있는 잎은 옆에서 오는 등불을 정면으로 받는다: 법선을 가운데 등불 쪽으로 k 만큼 기울인다"""
    p = n('VectorMath', [n('VectorMath', [n('NewGeometry').outputs['Position'], (1, 1, 0)], operation='MULTIPLY')], operation='NORMALIZE'); s = n('VectorMath', [p], operation='SCALE'); s.inputs['Scale'].default_value = -k; return n('VectorMath', [n('VectorMath', [nor, s], operation='ADD')], operation='NORMALIZE')
def m_grass(S):
    """바람에 빗겨진 억새 잎"""
    n = K.N('grass'); im = _img(n, MP.grass(), 'grass', (MP.X1 - MP.X0, MP.Y1 - MP.Y0), (MP.X0, MP.Y0)); q = wave(n, S); col = n.ramp(im.outputs[0], (.18, (.018, .020, .016)), (.48, (.084, .080, .058)), (.72, (.22, .20, .15)), (.95, (.44, .41, .34))); col = n.mix(1., col, n.mix(q, (.50, .50, .52), (1.55, 1.55, 1.6)), 'MULTIPLY'); return n.out(n.bsdf(Base_Color=col, Roughness=.62, Specular_IOR_Level=.35, Sheen_Weight=.2, Normal=stand(n, n.bump(im.outputs[0], .5, .09), .85)))
def m_blade(name, a, b, tr=.35, wav=False):
    n = K.N(name); i = n('ObjectInfo'); w = n('Attribute', attribute_name='u'); c = n.mix(i.outputs['Random'], a, b); c = n.mix(n.map(w.outputs['Fac'], 0., .6), n.mix(.5, c, (.02, .02, .012)), c)
    if wav: q = n('Attribute', attribute_type='INSTANCER', attribute_name='q'); c = n.mix(1., c, n.mix(q.outputs['Fac'], (.55, .55, .58), (1.25, 1.25, 1.28)), 'MULTIPLY')
    return n.out(n('MixShader', [tr, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)]))

# ---------------------------------------------------------------- 억새
def blades(name, P, r, mat, col, taper=True):
    """가는 잎(얇은 띠 그물): 위에서도 남쪽에서도 보이게 비스듬히 선다. 재질의 Attribute 'u' = 뿌리 0 → 끝 1"""
    P = np.asarray(P, np.float32); n, k = P.shape[:2]; r = np.broadcast_to(np.asarray(r, np.float32) if np.ndim(r) == 2 else np.full((1, 1), r, np.float32), (n, k)) * ((1 - np.linspace(0, 1, k) ** 2 * .9)[None] if taper else 1.); a = (np.arange(n)[:, None] * k + np.arange(k - 1)[None]).ravel() * 2; return K.mesh(name, K._ribbon(P, r, (0, -26, 40)), np.stack([a, a + 1, a + 3, a + 2], 1), mat, smooth=False, col=col, attrs=dict(u=np.repeat(np.tile(np.linspace(0, 1, k), n), 2)))
def tufts(nv=6, seed=3):
    """가장자리의 잎 포기(tuft)와 한쪽(+x)으로 눕는 은빛 이삭(plume)"""
    rg = np.random.default_rng(seed); col = bpy.data.collections.new('tufts'); leaf = m_blade('leaf', (.050, .068, .036), (.15, .125, .062)); plume = m_blade('plume', (.40, .39, .36), (.66, .63, .57), .45, True)
    for v in range(nv):
        n = 30; u = np.linspace(0, 1, 7); a = rg.normal(0, .95, n); L = rg.uniform(.30, .66, n); r0 = rg.uniform(0, .12, n); b = rg.uniform(0, 6.28, n); q = (L[:, None] * (.35 * u + .55 * u ** 2)); P = np.stack([r0[:, None] * np.cos(b)[:, None] + q * np.cos(a)[:, None], r0[:, None] * np.sin(b)[:, None] + q * np.sin(a)[:, None], L[:, None] * (.85 * u - .52 * u ** 2.2)], -1); blades(f'leaf{v}', P, .0068, leaf, col)
        Q = []; W = []; ln = rg.uniform(.42, .56); q = np.linspace(0, 1, 7); spine = lambda u: np.stack([ln * u * (1 - .06 * u), 0 * u, .10 * u - .22 * u ** 2.2], -1)
        for j in range(15): u0 = (j / 15) ** .9 * .72; e = (1 if j % 2 else -1) * rg.uniform(.10, .26) * (1 - .5 * u0); s = ln * rg.uniform(.24, .36) * (1.1 - .5 * u0); Q.append(spine(np.array(u0)) + np.stack([s * q * math.cos(e), s * (q * math.sin(e) * (1 - .45 * q)), rg.uniform(-.02, .03) * q - .10 * s * q ** 2], 1)); W.append((.0075 * np.sin(np.pi * np.clip(q * .84 + .12, 0, 1)) ** .7 + .001) * (1.1 - .5 * u0))
        Q.append(spine(q)); W.append(.006 * (1 - .8 * q)); Q.append(np.stack([-.22 * (1 - q) ** 1.6, 0 * q, -.34 * (1 - q)], 1)); W.append(np.full(7, .0035)); blades(f'plume{v}', np.array(Q), np.array(W) * 1.1, plume, col, False)
    return col
def field(S, seed=11):
    nx, ny = 401, 289; xs = np.linspace(MP.X0, MP.X1, nx); ys = np.linspace(MP.Y0, MP.Y1, ny); X, Y = np.meshgrid(xs, ys); g = cv2.GaussianBlur(MP.grass(), (0, 0), 4); g = cv2.remap(g, ((X - MP.X0) * MP.PPM - .5).astype(np.float32), ((Y - MP.Y0) * MP.PPM - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); up = np.clip((np.hypot(X, Y) - MP.edge(np.arctan2(Y, X)) + .15) / .8, 0, 1) ** .7; Z = -.10 + up * (.32 + .10 * (g - .5)); S['H'] = Z
    f = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None])[..., None] + np.array([0, 1, nx + 1, nx]); S['grass'] = K.mesh('grass', np.stack([X, Y, Z], -1).reshape(-1, 3), f.reshape(-1, 4), m_grass(S)); h = lambda P: cv2.remap(Z.astype(np.float32), ((P[:, 0] - MP.X0) / (MP.X1 - MP.X0) * (nx - 1)).astype(np.float32), ((P[:, 1] - MP.Y0) / (MP.Y1 - MP.Y0) * (ny - 1)).astype(np.float32), cv2.INTER_LINEAR).ravel()
    rg = np.random.default_rng(seed); c = tufts(); names = [o.name for o in sorted(c.objects, key=lambda o: o.name)]
    P = np.stack([rg.uniform(MP.X0, MP.X1, 9800), rg.uniform(MP.Y0, MP.Y1, 9800)], 1); r = np.hypot(*P.T); den = .5 + .5 * np.sin(P[:, 0] * .9 + 2 * np.sin(P[:, 1] * .5)) * np.sin(P[:, 1] * .8 + 1.7 * np.sin(P[:, 0] * .37)); P = P[(r > MP.edge(np.arctan2(P[:, 1], P[:, 0])) + .25) & (rg.random(len(P)) < (.35 + .65 * den) * np.clip((P[:, 0] + 15.) / 6., .22, 1))]; n = len(P); a = np.arctan2(*MP.flow(P[:, 0], P[:, 1])[::-1]) + rg.normal(0, .20, n); S['plume_a'], S['plume_t'], S['plume_xy'] = a, rg.uniform(-.10, .10, n), P; k = rg.integers(0, 6, n)
    S['plume'] = instances('plume', np.c_[P, h(P) + rg.uniform(.06, .22, n)], np.zeros((n, 3)), rg.uniform(.75, 1.2, n), np.array([names.index(f'plume{i}') for i in range(6)])[k], c, dict(q=np.zeros(n)))
    th = rg.uniform(0, 2 * math.pi, 1500); e = MP.edge(th) + np.abs(rg.normal(0, .65, 1500)) - .10; P = np.stack([e * np.cos(th), e * np.sin(th)], 1); a = np.arctan2(*MP.flow(P[:, 0], P[:, 1])[::-1]) + rg.normal(0, .5, 1500); k = rg.integers(0, 6, 1500); S['tuft'] = instances('tuft', np.c_[P, np.maximum(h(P), -.02)], np.c_[0 * a, 0 * a, a], rg.uniform(.6, 1.15, 1500), np.array([names.index(f'leaf{i}') for i in range(6)])[k], c); return n
def blow(S, t):
    q = wave_np(S['plume_xy'], t); a = S['plume_a']; rot = np.stack([0 * a, -.30 + .62 * q + S['plume_t'], a], 1).astype(np.float32); m = S['plume'].data; m.attributes['rot'].data.foreach_set('vector', rot.ravel()); m.attributes['q'].data.foreach_set('value', q.astype(np.float32)); m.update()
    for v in S['phase']: v.default_value = 2 * math.pi * t / PERIOD

# ---------------------------------------------------------------- 빛
NEARLY = (8.0, 10.0, .015); MOONE = 4.2                            # 등불은 고리 안을 보름달처럼 채우고, 사람들 뒤로 한 키쯤에서 스러진다(다 비추는 거리, 스러지는 거리, 남는 만큼 m). 바깥 들판은 달빛
def falloff(o, quad=0., lin=0., const=0., far=None):
    """빛이 멀어지며 약해지는 정도를 섞는다 (quad = 실제 물리). far = (다 비추는 거리, 스러지는 거리, 남는 만큼)"""
    d = o.data; d.use_nodes = True; T = d.node_tree; em = T.nodes['Emission']; s = None
    for k, v in (('Quadratic', quad), ('Linear', lin), ('Constant', const)):
        if v: q = T.nodes.new('ShaderNodeLightFalloff'); q.inputs['Strength'].default_value = v; a = T.nodes.new('ShaderNodeMath'); a.operation = 'ADD'; T.links.new(q.outputs[k], a.inputs[0]); a.inputs[1].default_value = 0.; (s is not None) and T.links.new(s, a.inputs[1]); s = a.outputs[0]
    if far: q = T.nodes.new('ShaderNodeLightPath'); m = T.nodes.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHERSTEP'; [setattr(m.inputs[i], 'default_value', v) for i, v in ((1, far[0]), (2, far[1]), (3, 1.), (4, far[2]))]; T.links.new(q.outputs['Ray Length'], m.inputs[0]); a = T.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; T.links.new(s, a.inputs[0]); T.links.new(m.outputs[0], a.inputs[1]); s = a.outputs[0]
    T.links.new(s, em.inputs['Strength'])
def exclude_shadow(lt, objs, name):
    """이 빛은 objs 의 그림자를 만들지 않는다"""
    c = bpy.data.collections.new(name); [c.objects.link(o) for o in objs]; lt.light_linking.blocker_collection = c
    for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'

# ---------------------------------------------------------------- 장면
def night():
    """카메라가 보는 밤하늘(지평선이 옅은 남색). 둘레의 빛은 START 의 world 그대로"""
    t = K.SC().world.node_tree; b = t.nodes['Background']; o = next(n for n in t.nodes if n.type == 'OUTPUT_WORLD'); g = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); c = t.nodes.new('ShaderNodeBackground'); m = t.nodes.new('ShaderNodeMixShader'); p = t.nodes.new('ShaderNodeLightPath'); L = t.links.new; L(g.outputs['Generated'], s.inputs[0]); L(s.outputs[2], r.inputs[0]); L(r.outputs[0], c.inputs[0]); L(p.outputs['Is Camera Ray'], m.inputs[0]); L(b.outputs[0], m.inputs[1]); L(c.outputs[0], m.inputs[2]); L(m.outputs[0], o.inputs[0]); e = r.color_ramp.elements; e[0].position = 0.; e[0].color = (.030, .050, .105, 1); e[1].position = .55; e[1].color = (.0022, .0045, .0135, 1); q = e.new(.10); q.color = (.014, .026, .062, 1)
def hills():
    """들판을 두른 낮은 산의 윤곽 (카메라가 눈높이로 내려갈 때 보인다)"""
    a = np.linspace(0, 2 * math.pi, 720, endpoint=False); v = []
    for r, h, s in ((150., 7., 1.), (230., 16., 2.), (340., 30., 3.)): z = h * (.55 + .25 * np.sin(5 * a + s) + .16 * np.sin(11 * a + 2 * s) + .08 * np.sin(29 * a + s) + .03 * np.sin(83 * a)); v += [np.stack([r * np.cos(a), r * np.sin(a), 0 * a - 3], 1), np.stack([r * np.cos(a), r * np.sin(a), z], 1)]
    i = np.arange(720); j = (i + 1) % 720; f = np.concatenate([np.stack([i, j, j + 720, i + 720], 1) + k * 1440 for k in range(3)]); return K.mesh('hills', np.concatenate(v), f, K.plain('hills', (.030, .040, .034), .95))
def build():
    S = {}; night(); S['hills'] = hills(); s = MP.SOIL; S['soil'] = K.mesh('soil', [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 1, 2, 3)], m_soil(), smooth=False); S['far'] = K.mesh('far', [(-420, -420, -.12), (420, -420, -.12), (420, 420, -.12), (-420, 420, -.12)], [(0, 1, 2, 3)], K.plain('far grass', (.05, .06, .036), .8), smooth=False); S['plumes'] = field(S)
    S['ring'] = people._empty('ring', R); S['group'] = []; mats = (m_silk(), people.m_skin(), m_hair()); g = G.group(0., R)
    for (v, f, c, w), m, nm in zip(g, mats, ('cloth', 'skin', 'hair')):
        o = K.mesh('ring.' + nm, v, f, m, attrs=dict(col=c, weave=w)); o.parent = S['ring']; S['group'].append(o)
        for k in range(1, G.N // G.M): q = bpy.data.objects.new(f'ring.{nm}.{k}', o.data); K.link(q); q.parent = S['ring']; q.rotation_euler[2] = SEC * k
    S['me'] = people.me(page=10, power=7., scale=1.22); lx, ly, lz = S['me']['lantern']; a, u = math.radians(-20), (ZR - lz) / D; S['lamp'] = X_, Y_, _ = -CAMX * u, -CAMY * u, lz; S['me'].rotation_euler[2] = a; S['me'].location = (X_ - (lx * math.cos(a) - ly * math.sin(a)), Y_ - (lx * math.sin(a) + ly * math.cos(a)), 0); S['lantern_z'] = lz          # 大 자로 누운 사람. 머리맡 땅에 놓인 등불이 화면에서 정확히 고리 한가운데
    S['fire'] = K.light('POINT', (0, 0, HF), e=1180, col=(1., .585, .245), size=.05, name='fire', cam=False); falloff(S['fire'], 0., .42, .046, NEARLY); exclude_shadow(S['fire'], [o for o in S['me'].children_recursive if o.type != 'EMPTY'] + [S['plume'], S['tuft'], S['grass']], 'fire.block')
    S['fire2'] = K.light('SPOT', (X_, Y_, 3.0), (X_, Y_, 0), e=1900, col=AMBER, size=.07, spot=100, blend=1., name='fire2', cam=False)                       # 발치를 밝히고 '나'의 짧은 그림자를 만든다
    S['moon'] = K.light('SUN', (-14, 9, 13), e=MOONE, col=MOON, size=14, name='moon')
    S['lift'] = K.light('SUN', (-5, 7, 13), e=1.5, col=(1., .90, .78), size=8, name='lift'); c = bpy.data.collections.new('lift.on'); [c.objects.link(o) for o in S['ring'].children]; S['lift'].light_linking.receiver_collection = c                  # 사람들에게만 드는 옅은 빛: 정수리와 어깨, 바깥 자락
    return S
def _shift(cx, cy, k, camx=CAMX, camy=CAMY): return (-(cx - 640 + camx * k) / 1280, (cy - 360 - camy * k) / 1280)
CAM = dict(loc=(CAMX, CAMY, ZR + D), look=(CAMX, CAMY, 0), lens=LENS, shift=_shift(CIRCLE[0], CIRCLE[1], F / D), roll=0.)
def frame(cx=CIRCLE[0], cy=CIRCLE[1], r=CIRCLE[2], camx=CAMX, camy=CAMY, lens=LENS):
    """똑바로 내려다보는 카메라: 맞잡은 손의 고리가 화면의 (cx,cy) 에 반지름 r px 의 완전한 원으로 선다. lens 를 그대로 두면 다가가고, 바꾸면 당긴다"""
    k = r / R; d = lens / 36 * 1280 / k; K.camera((camx, camy, ZR + d), (camx, camy, 0), lens=lens, shift=_shift(cx, cy, k, camx, camy)); K.SC().camera.rotation_quaternion = (1, 0, 0, 0); return d
def dance(S, t):
    """사람들의 걸음과 억새의 물결만 t 초의 자세로"""
    for o, q in zip(S['group'], G.group(t, R)): K.move(o, q[0])
    blow(S, t)
def pose(S, t=0.): dance(S, t); frame(); bpy.context.view_layer.update()
def rim(S): t = np.linspace(0, 2 * math.pi, 60, endpoint=False); return np.stack([R * np.cos(t), R * np.sin(t), 0 * t + ZR], 1)
def gobo(t, nu=720, nv=192):
    """등불에서 본 춤추는 사람들의 그림자판 (다섯 칸). 행 = 기울기 (z-HF)/거리 -.30..0, 열 = 각도"""
    m = np.zeros((nv, nu), np.uint8); a0 = None
    for v, f, c, w in G.group(t, R, .5):
        r = np.hypot(v[:, 0], v[:, 1]); th = np.arctan2(v[:, 1], v[:, 0]); s = (v[:, 2] - HF) / r; u = (th % SEC) / SEC * nu; y = (s + .30) / .30 * nv; q = np.stack([u, y], 1)[f].astype(np.float32); wide = np.ptp(q[..., 0], axis=1) > nu / 2; q[wide, :, 0] = np.where(q[wide, :, 0] < nu / 2, q[wide, :, 0] + nu, q[wide, :, 0]); q = (q * 8).round().astype(np.int32)
        for p in q: cv2.fillConvexPoly(m, p, 255, shift=3)
        for p in q[wide]: cv2.fillConvexPoly(m, p - [nu * 8, 0], 255, shift=3)
    return cv2.GaussianBlur(np.concatenate([m] * 3, 1), (0, 0), 1.6)[:, nu:2 * nu].astype(np.float32) / 255
def beams(Z, t, spin=0., zs=np.linspace(.35, 1.25, 8)):
    """먼지 낀 공기 속의 빛줄기: 사람들 사이로 새어 나간 등불 (h,w). Z = 깊이, spin = 고리를 더 돌린 각(rad)"""
    g = gobo(t); nv, nu = g.shape; h, w = Z.shape; C = np.array(K.SC().camera.location, np.float32); d = K.where(np.ones((h, w), np.float32)) - C; dz = np.where(np.abs(d[..., 2]) < 1e-4, -1e-4, d[..., 2]); wt = np.minimum(1 / np.abs(dz), 3.) * np.clip(np.abs(dz) * 4, 0, 1); o = np.zeros((h, w), np.float32); g = np.concatenate([g, g[:, :2]], 1); q = SEC
    for z in zs:
        s = (z - C[2]) / dz; ok = (s > 0) & (s < Z + .4); P = C + d * np.where(ok, s, 1.)[..., None]; r = np.hypot(P[..., 0], P[..., 1]); th = np.arctan2(P[..., 1], P[..., 0]) - spin; u = ((th % q) / q * nu).astype(np.float32); v = (((z - HF) / np.maximum(r, .3) + .30) / .30 * nv).astype(np.float32); b = cv2.remap(g, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = np.clip((r - R + .1) / .5, 0, 1); d2 = r * r + (z - HF) ** 2; o += ok * (1 - b * k) * (.5 + .75 * np.sqrt(d2)) / d2 * np.clip((NEARLY[1] - np.sqrt(d2)) / (NEARLY[1] - NEARLY[0]), 0, 1) ** 2
    return o * wt / len(zs)
LUNA = dict(on=1., deep=1.1, pale=.80, gain=1.25, turn=0., size=7.10)
def luna(S, rgb, P, r):
    """고리 안은 보름달이다: 땅에 달의 무늬(NASA 의 달 지도, 가운데가 우리가 보는 앞면)가 옅게 비치고, 흙빛이 달빛 쪽으로 하얘진다. 사람과 등불에는 닿지 않는다"""
    on = LUNA['on'] * S.get('luna', 1.)
    if on <= 0: return rgb
    if 'A' not in LUNA: LUNA['A'] = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'luna.npy'))
    A = LUNA['A']; n = A.shape[0]; c, s_ = math.cos(LUNA['turn']), math.sin(LUNA['turn']); x, y = P[..., 0] / LUNA['size'], P[..., 1] / LUNA['size']; u, v = x * c - y * s_, x * s_ + y * c
    a = cv2.remap(A, ((u * .5 + .5) * n - .5).astype(np.float32), ((.5 - v * .5) * n - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q = np.clip((LUNA['size'] * 1.02 - r) / .9, 0, 1); q = (q * q * (3 - 2 * q) * np.clip((.16 - P[..., 2]) / .08, 0, 1) * on).astype(np.float32)
    g = np.maximum(a, .2) ** LUNA['deep']; Y_ = (rgb @ np.array([.2126, .7152, .0722], np.float32)); pale = Y_[..., None] * np.array([1.24, .95, .60], np.float32); o = (rgb * (1 - LUNA['pale']) + pale * LUNA['pale']) * (g * LUNA['gain'])[..., None]
    return rgb * (1 - q)[..., None] + o * q[..., None]
def post(S, L, t=0.):
    """S 에 적으면 쓰는 손잡이: calm(글자 자리의 고요 0..1), tau(춤의 시각), spin(고리를 더 돌린 각), dust(빛줄기의 세기)"""
    rgb, Z = L['rgb'], np.minimum(L['z'], 600.).astype(np.float32); h, w = Z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); px = (x + .5) * 1280 / w; ss = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); P = K.where(Z); r = np.hypot(P[..., 0], P[..., 1]); rgb = luna(S, rgb.astype(np.float32), P, r)
    b = cv2.resize(beams(cv2.resize(Z, (w // 2, h // 2), interpolation=cv2.INTER_NEAREST), S.get('tau', t), S.get('spin', 0.)), (w, h), interpolation=cv2.INTER_LINEAR); rgb = rgb + (.16 * S.get('dust', 1.) * b)[..., None] * np.array([1., .46, .15], np.float32)                         # 먼지 속의 빛줄기
    py = (y + .5) * 1280 / w; q = np.maximum(ss((680 - px) / 390), .75 * np.exp(-(np.maximum(1200 - px, 0) / 110) ** 2 - (np.maximum(py - 20, 0) / 55) ** 2)) * S.get('calm', 1.); k = np.maximum(ss((r - 11.5) / 11.) * .55 * (L['z'] < 500), q * .72); fog = np.array([.0075, .0155, .036], np.float32); rgb = (rgb * (1 - k)[..., None] + fog * k[..., None]) * (1 - .20 * q)[..., None]                    # 밤안개: 멀수록, 글자 자리일수록 잦아든다
    c, zc = K.px(np.array([S['lamp']])); R_ = .16 * K.SC().camera.data.lens / 36 * 1280 / max(float(zc[0]), .05); d = np.hypot(px - c[0, 0], py - c[0, 1]) / max(R_, .5); rgb = rgb + (min(1., 9. / R_) * (1.7 * np.exp(-(d / .95) ** 2) + .42 * np.exp(-d / 2.2) + .05 * np.exp(-d / 9.)))[..., None] * np.array([1., .74, .36], np.float32)                    # 땅에 놓인 등불의 불빛(지붕에 가려도 새어 나온다)
    return rgb.astype(np.float32)
if __name__ == '__main__': K.page(globals())
