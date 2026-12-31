"""6장(5월): 거제 마른 도크, 해 질 녘. 지름 10m 청동 프로펠러.
손잡이: S['prop'] 축 가운데의 빈 물체(옮기기·기울이기), S['spin'] y축 돌림(시계 방향 +), S['blades'] S['hub'] S['hull'] S['me'] S['workers'] S['sun'] S['key'] ..."""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', HERE]
import k26 as K, people, prop, dock, kit, bake, numpy as np, bpy, cv2
from mathutils import Vector
CIRCLE = (860, 330, 270); FLAME = (610, 640); QUIET = [(50, 60, 540, 450)]
LOOK = dict(ev=0., bloom=.12, vignette=.25); START = dict(world=(.01, .01, .012), bounces=5); PERIOD = 6.
PXM = CIRCLE[2] / prop.R; DIST = 15.; EYE = 1.25; CLEAR = .85; F = PXM * DIST            # 프로펠러 자리의 px/m, 카메라 거리, 눈높이, 날 끝과 바닥 사이, 초점거리(px)
AX = np.array([0, 0, CLEAR + prop.R]); YT = -1.03                                     # 축 가운데, 날 끝이 놓인 면
CX = 1.5                                                                              # 카메라의 x (축보다 오른쪽: 왼쪽 앞이 열린다)
VP = (CIRCLE[0] + CX * PXM, CIRCLE[1] + (AX[2] - EYE) * PXM); CAMP = np.array([CX, YT - DIST, EYE])
SUNPX = (712, 490); SUN = np.array([(SUNPX[0] - VP[0]) / F, 1., (VP[1] - SUNPX[1]) / F]); SUN = SUN / np.linalg.norm(SUN)
PHASE = 47.
CAM = dict(loc=(CX, YT - DIST, EYE), look=(CX, 0., EYE), lens=F / K.W * 36, shift=((K.W / 2 - VP[0]) / K.W, (VP[1] - K.H / 2) / K.W))              # 쉬는 카메라
MPX, MD, MS, MR = 650., 14.5, 1.12, math.radians(-52)                                  # '나': 화면 x(px), 거리(m), 크기, 돌아선 각(해와 프로펠러를 보고 외친다)
LAN = np.array([-.70, -.05])                                                          # 바닥에 내려놓은 등불: 발에서 왼쪽으로(m)
def at(px, d, z=0.):
    """화면 x(px), 카메라에서 앞쪽 거리 d(m) → 월드 자리"""
    return (CX + (px - VP[0]) * d / F, CAMP[1] + d, z)
class World(K.N):
    def __init__(s): s.t = K.SC().world.node_tree; s.t.nodes.clear(); s.o = s.t.nodes.new('ShaderNodeOutputWorld')
def sky():
    n = World(); d = n('TexCoord').outputs['Generated']; q = n('SeparateXYZ', [d]); z = q.outputs[2]; v = n('VectorMath', [d, tuple(SUN)]); v.operation = 'DOT_PRODUCT'; c = v.outputs['Value']
    g = lambda p, k: n.math('MULTIPLY', n.math('POWER', n.math('MAXIMUM', c, 0.), p), k)
    base = n.ramp(n.map(z, -.02, .75), (0., (.40, .15, .05)), (.10, (.25, .10, .05)), (.30, (.07, .045, .05)), (1., (.012, .018, .035)))
    side = n.map(c, -1., 1., .25, 1.); a = n.mix(1., base.outputs[0], side, 'MULTIPLY')
    cl = n('TexNoise', Vector=n('Mapping', [d, None, None, (2.2, 2.2, 26.)]), Scale=1.6, Detail=6, Roughness=.55).outputs[0]; a = n.mix(1., a, n.map(cl, .35, .68, .62, 1.25), 'MULTIPLY')
    glow = n.math('ADD', n.math('ADD', g(9., .55), g(70., 1.7)), g(1100., 8.)); a = n.mix(1., a, n.mix(1., (1., .43, .12), glow, 'MULTIPLY'), 'ADD')
    disc = n.math('MULTIPLY', n.math('GREATER_THAN', c, math.cos(math.radians(.80))), 260.); a = n.mix(1., a, n.mix(1., (1., .62, .26), disc, 'MULTIPLY'), 'ADD'); n.set(n.o, 'Surface', n('Background', [a, 1.]))
def tex(n, name, vec, srgb=False, ext='REPEAT'):
    t = n('TexImage', [vec]); t.image = bpy.data.images.load(os.path.join(HERE, name + ('.png' if name.endswith('-h') else '.jpg')), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; t.extension = ext; t.interpolation = 'Linear'; return t.outputs[0]
def bronze():
    """니켈알루미늄 청동의 날: 깎은 띠, 날을 따라 흐르는 문지른 결, 얼룩과 물 자국, 거울처럼 닦인 가장자리 (bake.py 가 그린 그림)"""
    n = K.N('bronze'); uv = n('UVMap'); uv.uv_map = 'pic'; tan = n('Tangent'); tan.direction_type = 'UV_MAP'; tan.uv_map = 'UVMap'; h = tex(n, 'bronze-h', uv); return n.out(n.bsdf(Base_Color=tex(n, 'bronze-c', uv, True), Metallic=1., Roughness=tex(n, 'bronze-r', uv), Anisotropic=.62, Tangent=tan.outputs[0], Normal=n.bump(h, 1., .013)))
def bronze_hub():
    """허브: 돌려 깎은 결. 72도마다 같은 좌표라 되풀이 영상이 이어진다"""
    n = K.N('bronze.hub'); o = n.coord('Object'); q = n('SeparateXYZ', [o]); an = n.math('MULTIPLY', n.math('ARCTAN2', q.outputs[0], q.outputs[2]), 5.); rr = n('VectorMath', [n('CombineXYZ', [q.outputs[0], 0., q.outputs[2]]).outputs[0]]); rr.operation = 'LENGTH'; r = rr.outputs['Value']; o = n('CombineXYZ', [n.math('MULTIPLY', n.math('SINE', an), n.math('MULTIPLY', r, .3)), n.math('MULTIPLY', n.math('COSINE', an), n.math('MULTIPLY', r, .3)), n.math('ADD', q.outputs[1], r)]).outputs[0]
    ln = n('TexNoise', Vector=n('CombineXYZ', [0., 0., n.math('ADD', q.outputs[1], n.math('MULTIPLY', r, 1.7))]).outputs[0], Scale=70., Detail=4, Roughness=.7).outputs[0]; tan = n('Tangent', axis='Y'); tan.direction_type = 'RADIAL'; mid = n('TexNoise', Vector=o, Scale=3.4, Detail=6, Roughness=.66).outputs[0]; st = n.map(mid, .52, .70)
    col = n.mix(n.map(mid, .3, .7), (.88, .52, .195), (.70, .385, .135)); col = n.mix(n.math('MULTIPLY', st, .6), col, (.28, .15, .065)); col = n.mix(n.map(ln, .3, .7, 0., .3), col, (1., .70, .34)); ro = n.math('ADD', n.map(mid, .3, .75, .14, .30), n.map(ln, .3, .7, -.04, .06)); return n.out(n.bsdf(Base_Color=col, Metallic=1., Roughness=ro, Anisotropic=.6, Tangent=tan.outputs[0], Normal=n.bump(ln, .16, .004)))
def propeller(S):
    e = bpy.data.objects.new('prop', None); K.link(e); e.location = AX; sp = bpy.data.objects.new('spin', None); K.link(sp); sp.parent = e; S['prop'], S['spin'] = e, sp; m = bronze(); mh = bronze_hub()
    V, Fc, uv, at_ = prop.blade(); b = K.mesh('blade0', V, Fc, m, uv=uv); sd = at_['side']; s_ = uv[:, 0] - sd * 7.; pic = np.stack([((s_ - bake.S0) / (bake.S1 - bake.S0)) * .5 + (sd < 0) * .5, (uv[:, 1] - bake.R0) / (bake.R1 - bake.R0)], 1).astype(np.float32); me_ = b.data; l = me_.uv_layers.new(name='pic'); vi = np.zeros(len(me_.loops), np.int32); me_.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', pic[vi].ravel()); b.parent = sp; S['blades'] = [b]
    for i in range(1, 5): o = bpy.data.objects.new(f'blade{i}', b.data); K.link(o); o.parent = sp; o.rotation_euler[1] = 2 * math.pi * i / 5; S['blades'].append(o)
    V, Fc = prop.revolve(prop.hub()); h = K.mesh('hub', V, Fc, mh); h.parent = sp; V, Fc = prop.bolt_ring(); q = K.mesh('bolts', V, Fc, K.plain('bolt', (.50, .33, .17), .28, 1.), smooth=False); q.parent = sp; S['hub'], S['bolts'] = h, q
def steel(name='hull', wl=11.6, uvmap=True):
    """선체: 붉은 방오 도료 위로 검은 도료, 용접 이음매, 늑골 사이가 살짝 꺼진 철판, 흘러내린 자국"""
    n = K.N(name); c = n.coord('Object'); q = n('SeparateXYZ', [c]); z = q.outputs[2]; HY, HA = bake.HY, bake.HA; s = (1 / (HY[1] - HY[0]), 1 / (HA[1] - HA[0]), 1.); v = n('Mapping', [n('UVMap').outputs[0] if uvmap else n('CombineXYZ', [q.outputs[1], z, 0.]).outputs[0], (-HY[0] * s[0], -HA[0] * s[1], 0), None, s]).outputs[0]
    red = tex(n, 'hull-c', v, True); h = tex(n, 'hull-h', v); g = n('RGBToBW', [red]).outputs[0]; blk = n.mix(n.map(g, .01, .06), (.007, .008, .011), (.030, .032, .038)); k = n.map(z, wl - .03, wl + .03); w = n.mix(n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', z, wl)), .10), n.mix(k, red, blk), (.20, .19, .17)); return n.out(n.bsdf(Base_Color=w, Roughness=tex(n, 'hull-r', v), Specular_IOR_Level=.45, Normal=n.bump(h, 1., .10)))
def concrete(name, wet=True):
    """도크 바닥: 물기 밴 콘크리트, 웅덩이, 이음매, 금"""
    n = K.N(name); c = n.coord('Object'); f = n('TexNoise', Vector=c, Scale=9., Detail=4, Roughness=.7).outputs[0]
    if not wet: a = n('TexNoise', Vector=n('Mapping', [c, None, None, (.5, .5, .12)]), Scale=1.4, Detail=5, Roughness=.62).outputs[0]; return n.out(n.bsdf(Base_Color=n.mix(n.map(a, .32, .68), (.035, .031, .028), (.13, .118, .104)), Roughness=n.map(a, .3, .7, .35, .75), Normal=n.bump(a, .5, .12)))
    X, Y_ = bake.FX, bake.FY; s = (1 / (X[1] - X[0]), 1 / (Y_[1] - Y_[0]), 1.); v = n('Mapping', [c, (-X[0] * s[0], (FY0 - Y_[0]) * s[1], 0), None, s]).outputs[0]; ro = tex(n, 'floor-r', v, ext='MIRROR'); dry = n.map(ro, .06, .30); return n.out(n.bsdf(Base_Color=tex(n, 'floor-c', v, True, 'MIRROR'), Roughness=ro, Specular_IOR_Level=.5, Normal=n.bump(tex(n, 'floor-h', v, ext='MIRROR'), dry, .030, n.bump(f, n.math('MULTIPLY', dry, .30), .012))))
FY0 = 300.
def digits(S, col=(.80, .78, .72)):
    """흘수 눈금: 방향타 뒷전과 스케그에 흰 숫자"""
    m = K.plain('mark', col, .55); f = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None; L = []
    def put(tx, loc, h, rot): cu = bpy.data.curves.new('mark', 'FONT'); cu.body = tx; cu.size = h * 1.37; cu.align_x = 'CENTER'; cu.materials.append(m); cu.extrude = .004; (f is not None) and setattr(cu, 'font', f); o = bpy.data.objects.new('mark', cu); K.link(o); o.location = loc; o.rotation_euler = rot; L.append(o)
    S['put'] = put; S['marks'] = L; return put
def build():
    S = {}; sky(); propeller(S); con = concrete('dock floor'); st = steel()
    V, Fc, uv = dock.hull(); S['hull'] = K.mesh('hull', V, Fc, st, uv=uv); V, Fc = dock.boss(prop.revolve); b = K.mesh('boss', V, Fc, steel('boss', 99., False)); b.location = AX; S['boss'] = b
    bpy.ops.mesh.primitive_plane_add(size=1400, location=(0, FY0, 0)); S['floor'] = bpy.context.object; S['floor'].data.materials.append(con)
    wall = concrete('dock wall', False); B = [(-61.5, 150, 6.2, 3, 420, 12.4), (-59.4, 150, 3.4, 1.4, 420, .8), (-58.4, 150, 1.3, 4, 420, 2.6), (62, 150, 5.2, 3, 420, 10.4), (0, 262, 5.2, 180, 4, 10.4)]; V, Fc = kit.boxes(B); S['walls'] = K.mesh('walls', V, Fc, wall, smooth=False)
    # 멀리: 골리앗 크레인과 언덕
    dark = K.plain('far', (.02, .016, .016), .9); B = []; T = []
    for px, d, span, h in ((612, 1050, 150, 88), (480, 1500, 170, 95)): q = at(px, d); b, t = dock.goliath(q[0], q[1], span, h); B.append(b); T += t
    V, Fc = kit.boxes([(-76, 63, 11., 27, 50, 22.)]); S['shed'] = K.mesh('shed', V, Fc, K.plain('shed', (.007, .005, .004), .95), smooth=False)              # 벽 너머 공장: 글자 뒤로 비치던 하늘 조각을 가려 그 자리를 어둡고 고요하게 둔다
    V, Fc = kit.boxes(np.concatenate(B)); S['cranes'] = K.mesh('cranes', V, Fc, dark, smooth=False); K.tubes('crane legs', np.array(T), 2.6, dark, taper=False)
    # 기둥: 덩이를 받치는 강관
    m = K.plain('post', (.055, .045, .040), .5, .6); T = []; B = []
    for x in (-28, -20, -12.5):                                                                       # 왼쪽 두 줄(-44, -36)은 글자 '거제 야호!' 뒤라서 비웠다(t06/yard.py 와 함께)
        for y in (31., 38.): z = float(dock.ceil(y)) + .3; T.append([(x, y, 0), (x, y, z)]); B += [(x, y, .3, 1.3, 1.3, .6), (x, y, z - .25, 1.5, 1.5, .5)]
    B += [(0, y, .75, 1.6, 1.1, 1.5) for y in np.arange(3.2, 40, 2.6)]; K.tubes('posts', np.array(T), .26, m, taper=False); V, Fc = kit.boxes(B); S['blocks'] = K.mesh('blocks', V, Fc, wall, smooth=False)
    # 방향타, 비계
    V, Fc = dock.rudder(); r = K.mesh('rudder', V, Fc, steel('rudder', 7.4, False)); r.location = (8.7, 4.0, .75); r.rotation_euler[2] = math.radians(-4); S['rudder'] = r; put = digits(S)
    for i, z in enumerate(np.arange(1.2, 9.4, .5)): put(str(int(9 - (i // 2)) % 10) + ('M' if i % 2 == 0 else '') if i % 2 == 0 else str([8, 6, 4, 2][i // 2 % 4]), (0, 0, 0), .24, (0, 0, 0))
    for i, o in enumerate(S['marks']): z = 9.4 - i * .5; o.parent = r; o.rotation_euler = (math.pi / 2, 0, -math.pi / 2); o.location = (-.40, 1.55, z)
    tube = K.plain('scaffold', (.30, .29, .27), .42, .85); wood = K.N('plank'); c = wood.coord('Object'); g = wood('TexNoise', Vector=wood('Mapping', [c, None, None, (1., 9., 9.)]), Scale=1.5, Detail=6).outputs[0]; wood = wood.out(wood.bsdf(Base_Color=wood.mix(g, (.10, .070, .042), (.26, .185, .11)), Roughness=.75)); T = []; B = []
    for a in ((10.4, 14.2, 2.4, 5.2, 13.5, 1), (-13.8, -10.2, 9.5, 12.1, 4.4, 2), (-27, -21.6, 27, 29.6, 8.6, 3)): t, b = dock.scaffold(*a[:5], seed=a[5]); T.append(t); B.append(b)
    T.append(dock.ladder(9.9, 2.6, 0, 9.5)); T.append(dock.ladder(-9.9, 9.8, 0, 3.4)); T = np.concatenate(T); S['scaffold'] = K.tubes('scaffold', T, .028, tube, taper=False); V, Fc = kit.boxes(np.concatenate(B)); S['planks'] = K.mesh('planks', V, Fc, wood, smooth=False)
    # 호스와 전선
    for i, (pts, r, col) in enumerate((([(-14, -7), (-6, -8.6), (1, -7.2), (4.5, -9.5), (12, -8.2)], .034, (.16, .105, .018)), ([(16, -3), (8, -4.6), (4, -3.0), (-2, -4.8), (-9, -2.5), (-16, 3)], .032, (.30, .028, .02)), ([(12, -10.6), (5, -10.2), (0, -11.2), (-5, -10.4)], .028, (.02, .035, .055)))): h = dock.hose(pts, seed=i, r=r); K.tubes(f'hose{i}', h[None], r, K.plain(f'hose{i}', col, .38), taper=False)
    # 사람들
    W = kit.workers(); S['workers'] = []; rg = np.random.default_rng(4)
    for k, px, d, z, yaw in (('point', 1040, 16.2, 0, .25), ('hips', 1078, 16.6, 0, .5), ('look', 1112, 15.8, 0, .9), ('walk', 402, 41, 0, -1.3), ('carry', 372, 42, 0, -1.4), ('hips', 505, 55, 0, .4), ('look', 520, 56, 0, -.6), ('walk', 455, 63, 0, 1.5), ('point', 262, 47, 0, -.4), ('look', 246, 47.6, 0, -.2), ('look', 560, 72, 0, 0), ('walk', 590, 80, 0, 1.3)): S['workers'].append(kit.place(W[k], 'worker', at(px, d, z), yaw + rg.normal(0, .15)))
    for k, x, y, z, yaw in (('look', 11.4, 3., 4.12, .6), ('point', 12.7, 3.3, 8.02, 1.), ('kneel', 11.2, 3.2, 9.97, .9), ('hips', 13., 3.1, 6.07, .5), ('kneel', -23.9, 28.2, 6.1, -.5), ('look', -12., 10.6, 2.2, -.9)): S['workers'].append(kit.place(W[k], 'worker', (x, y, z), yaw))
    S['me'] = shouter(); lights(S); return S
def shouter():
    """두 손을 입에 모으고 외치는 '나'. 등불은 그의 왼쪽 바닥에 놓여 있다"""
    o = people.me(page=6, power=170.); bpy.context.view_layer.update(); l = np.array(people.lantern_pos(o))[:2]; c, s = math.cos(-MR), math.sin(-MR); w = LAN / MS; q = np.array([w[0] * c - w[1] * s, w[0] * s + w[1] * c]) - l
    for k in o.children:
        if k.name.startswith('lantern'): k.location.x += q[0]; k.location.y += q[1]
    return o
def only(l, objs):
    """이 빛은 이 물체들만 비춘다"""
    c = bpy.data.collections.new(l.name + '.only'); [c.objects.link(o) for o in objs]; l.light_linking.receiver_collection = c
ARC = [((8.05, 4.9, 6.75), 150.), ((-23.2, 28.9, 6.55), 170.)]                                                                            # 용접 두 점: 자리, 세기
def spare(l, objs):
    """이 빛은 이 물체들만 비켜 간다"""
    c = bpy.data.collections.new(l.name + '.spare'); [c.objects.link(o) for o in objs]; l.light_linking.receiver_collection = c
    for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'
def lights(S):
    S['sun'] = K.light('SUN', (0, 0, 0), tuple(-SUN), e=9., col=(1., .46, .16), size=1.2, name='sun')
    S['key'] = K.light('AREA', (-9, -11, 3.2), (0, -1, 5.5), e=2600, col=K.kelvin(3000), size=7, size_y=3.5, cam=False, name='key'); S['top'] = K.light('AREA', (9, -13, 9), (0, 0, 6.5), e=900, col=(1., .72, .48), size=6, cam=False, name='top'); S['cool'] = K.light('AREA', (-4, -16, 15), (0, 6, 4), e=450, col=(.50, .66, 1.), size=12, cam=False, name='cool'); [spare(S[k], [o for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')]) for k in ('key', 'cool')]                    # '나'는 해를 등진 그림자로 선다
    P = [*S['blades'], S['hub'], S['bolts']]
    for k, p, a, e, c, s in (('rimL', (-8.5, 5., 9.5), (0, -.5, 7), 5200, (1., .58, .26), 2.0), ('rimR', (8., 6., 9.), (1, -.5, 7), 4600, (1., .66, .36), 1.8), ('rimT', (-1.5, 5.5, 13.), (0, -1., 8), 3800, (1., .70, .42), 2.2), ('rimD', (5.5, 4.5, 1.2), (1., -.6, 4.), 2000, (1., .56, .24), 1.5)): S[k] = K.light('AREA', p, a, e=e, col=c, size=s, cam=False, name=k); only(S[k], P)
    S['under'] = K.light('AREA', (-14, 36, .6), (-14, 30, 12), e=1300, col=(1., .42, .14), size=40, size_y=10, cam=False, name='under'); S['arc'] = [K.light('POINT', p, e=e, col=(.62, .80, 1.), size=.05, cam=False, name=f'arc{i}') for i, (p, e) in enumerate(ARC)]
def flick(i, t):
    """용접의 깜박임 0..1 (PERIOD 초마다 되풀이)"""
    w = 2 * math.pi * t / PERIOD; return .72 + .28 * math.sin(w * 47 + i * 2.1) * math.sin(w * 31 + i) * math.sin(w * 5 + 1.3 * i)
def pose(S, t=0.):
    K.camera(**CAM); S['spin'].rotation_euler[1] = math.radians(PHASE) + 2 * math.pi / 5 * t / PERIOD; S['me'].location = at(MPX, MD); S['me'].rotation_euler[2] = MR; S['me'].scale = (MS,) * 3
    for i, l in enumerate(S['arc']): l.data.energy = ARC[i][1] * flick(i, t)
def rim(S): t = np.linspace(0, 2 * math.pi, 73); return np.stack([prop.R * np.sin(t), 0 * t + YT, AX[2] + prop.R * np.cos(t)], 1)
_rg = np.random.default_rng(12); _N = 230; _WS = [dict(k=_rg.integers(6, 9, _N), b=_rg.random(_N), life=_rg.uniform(.25, .72, _N), v=np.stack([_rg.normal(0, 1.3, _N), _rg.normal(-.5, 1.1, _N), _rg.normal(.6, 1.2, _N)], 1)) for _ in ARC]
def weld(rgb, z, t):
    """용접 불꽃 두 점: 튀어 떨어지는 불티와 푸른 흰빛"""
    for i, ((p, _), s) in enumerate(zip(ARC, _WS)):
        T_ = PERIOD / s['k']; age = np.mod(t / PERIOD * s['k'] + s['b'], 1.) * T_; on = age < s['life']; a = age[on][:, None]; v0 = s['v'][on]; P = np.array(p) + v0 * a + np.array([0, 0, -4.9]) * a * a; V = v0 + np.array([0, 0, -9.8]) * a; P[:, 2] = np.abs(P[:, 2]); c = K.fire(age[on] / s['life'][on] * .8) * (9. if i == 0 else 7.); rgb = K.sparks(rgb, z, P, .008, c, vel=V, shutter=.030)
        f = flick(i, t); rgb = K.sparks(rgb, z, np.array([p, p, p]), np.array([.045, .16, .60]) * (1 if i == 0 else 1.5), np.array([[.80, .92, 1.]]) * np.array([[420.], [300.], [420.]]) * f * (1. if i == 0 else .22), soft=1.5)
    return rgb
SEA = .92                                                                             # 색 나누기의 세기(0 이면 본디의 갈색)
_LUM = np.array([.2126, .7152, .0722], np.float32)
def _ease(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gilt(z, c=None):
    """프로펠러(날과 허브)가 보이는 화면 점에서 1: 축 둘레 5 m 안, 바닥보다 위"""
    W = K.where(z); d = W - np.asarray(AX if c is None else c, np.float32); m = (np.hypot(d[..., 0], d[..., 2]) < prop.R * 1.02) & (d[..., 1] > -3.2) & (d[..., 1] < 1.6) & (W[..., 2] > .22); return cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8 * z.shape[1] / K.W)
def sea(rgb, z=None, k=SEA, c=None, reach=24., gold=None, sky=None):
    """색만 나눈다(밝기는 그대로): 그늘과 먼 곳은 깊은 바닷빛, 금빛은 프로펠러와 해에만, 하늘 틈은 푸르게. 이미 이어 붙인 그림(선형 rgb)에는 z 없이 부르면 밝기와 빛깔만 보고 나눈다"""
    if k <= 0: return rgb
    L = rgb @ _LUM; e = np.log2(np.maximum(L, 1e-5)); q = rgb[..., 0] / np.maximum(rgb[..., 1], 1e-5); near = 0. if z is None else (1 - _ease(z, 22.4, reach)) * _ease(K.where(z)[..., 2], .5, 1.2); m = k * (1 - _ease(e, -4.6, -.75)) * (1 - (.85 + .05 * near) * _ease(q, 3.7 - 1.15 * near, 5.6 - 1.9 * near)); T = np.array([.13, 1., 1.20], np.float32); T = T / (T @ _LUM)
    if z is not None:
        z = np.minimum(z, 3000.); cam = np.array(K.SC().camera.location, np.float32); d = K.where(np.ones_like(z)) - cam; d /= np.linalg.norm(d, axis=2, keepdims=True); a = np.degrees(np.arccos(np.clip(d @ SUN.astype(np.float32), -1, 1))); g = gilt(z, c) if gold is None else gold; m = m * (1 - .9 * np.exp(-(a / 8.5) ** 2)) * (1 - .84 * g)
    out = rgb * (1 - m[..., None]) + L[..., None] * T * m[..., None]
    if z is not None: B = np.array([.075, .37, .60], np.float32); B = B / (B @ _LUM); s = (min(k * 1.05, 1.) * ((z > 900) if sky is None else sky) * _ease(a, 4.5, 19.))[..., None]; out = out * (1 - s) + .92 * L[..., None] * B * s
    return out
def post(S, L, t=0.):
    rgb, z = L['rgb'], np.minimum(L['z'], 3000.); h, w = z.shape; c0 = np.array(K.SC().camera.location, np.float32); P = K.where(np.ones_like(z)) - c0; P /= np.linalg.norm(P, axis=2, keepdims=True); c = np.clip(P @ SUN.astype(np.float32), 0, 1); warm = np.array([1., .40, .11], np.float32); air = .026 + .15 * c ** 6 + .55 * c ** 40 + 1.1 * c ** 260
    k = 1 - np.exp(-np.maximum(z - 12, 0) / 150.); out = rgb * (1 - .85 * k[..., None]) + (k * air)[..., None] * warm; s, zs = K.px(c0[None] + SUN[None] * 900)
    if zs[0] > 0:
        s = s[0]; q = w / K.W; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = xx / q - s[0], yy / q - s[1]; d = np.hypot(dx, dy); far = z > 900; M = np.where(far[..., None], np.minimum(rgb, 60.), 0) * np.exp(-(d / 95.) ** 2)[..., None]; out = out + K.rays(M, s, amount=.62, length=.94, decay=.990, n=88, tint=(1., .53, .20)) * ((.22 + .78 * np.exp(-d / 270.)) * (.42 + .58 * np.clip((z - 17.) / 6., 0, 1)))[..., None]
        vis = float((far & (d < 11)).sum()) / max(float((d < 11).sum()), 1.)                                                             # 해가 날 사이로 보이는 만큼 별처럼 갈라진 빛
        for a, l, g in ((8, 150, 1.), (68, 105, .7), (128, 125, .8)): a = math.radians(a); u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); out = out + (g * vis * 2.2 * np.exp(-np.abs(v) / (1.1 + np.abs(u) * .010)) * np.exp(-np.abs(u) / (l * .32)))[..., None] * np.array([1., .66, .34], np.float32)
    return sea(weld(out.astype(np.float32), z, t).astype(np.float32), L['z'], c=None if S is None else np.array(S['prop'].matrix_world.translation), reach=24. + 40. * float(_ease(-t, .28, .85)), gold=None if S is None else S.get('gold'), sky=None if S is None else S.get('sky')).astype(np.float32)          # reach: 붉은 방오 도료를 붉은 채로 남기는 거리. 배 옆을 날아 들어오는 동안(t<0)에는 멀리까지
if __name__ == '__main__': K.page(globals())
