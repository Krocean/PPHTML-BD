"""k26: 그림 공방. Blender(Cycles)로 그리고, 선형 빛(HDR) 그대로 받아서 불꽃·번짐·빛줄기·색을 입혀 그림으로 낸다.

  import sys; sys.path.insert(0,'/tmp/claude-0/s/062179889096/scratchpad/y26/k'); import k26 as K
  K.start(w=640,h=360,spp=24,threads=2)                 # 새 장면. 배율: 1 단위 = 1 m, z 위쪽
  cam=K.camera((0,-12,2.2),(0,0,4),lens=28,fstop=2.8,focus=12)
  L=K.shoot()                                           # {'rgb':(h,w,3) 선형, 'z':(h,w) 거리 m, 'a':(h,w)}
  img=K.finish(L['rgb'],ev=0.,bloom=.12)                # 0..1 화면값
  K.save(img,'out.png')
화면 좌표는 언제나 1280x720 기준(px). K.px(점들) 로 월드 → 화면(px), 거리.
"""
import bpy, math, os, sys, time, tempfile
import numpy as np, cv2
from mathutils import Vector, Matrix, Euler
W, H = 1280, 720
SC = lambda: bpy.context.scene
TMP = '/dev/shm' if os.path.isdir('/dev/shm') else tempfile.gettempdir()

# ---------------------------------------------------------------- 장면
def _room(w):
    """메모리가 모자라면 자리가 날 때까지 기다렸다가 시작한다(한꺼번에 여럿이 시작하지 않게 한 줄로 들어간다). 큰 그림일수록 넉넉히"""
    if os.nice(0) < 10:                       # 시험 그림: 메모리가 바닥나면 마지막 그림(nice 10 줄)보다 먼저 꺼지게 한다
        try: open('/proc/self/oom_score_adj', 'w').write('600')
        except OSError: pass
    if getattr(_room, 'done', 0) or w < 200: return
    import fcntl, threading; _room.done = 1; f = open('/dev/shm/room.lock', 'w'); fcntl.flock(f, fcntl.LOCK_EX); need = 2900 + max(0, w - 1280) * 1.1; t = time.time(); free = lambda: int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) / 1024
    while free() < need and time.time() - t < 900: time.sleep(1.5)
    if time.time() - t > 2: print(f'메모리 자리를 {time.time() - t:.0f}초 기다렸다', flush=True)
    q = threading.Timer(8, f.close); q.daemon = True; q.start()
def start(w=640, h=360, spp=24, threads=None, denoise=True, world=(0, 0, 0), bounces=6, volume=False, clamp=6., animate=False):
    _room(w)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = SC(); s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = spp >= 48; c.adaptive_threshold = .02
    if os.environ.get('K26_ADAPT'): c.use_adaptive_sampling = True; c.adaptive_threshold = float(os.environ['K26_ADAPT']); c.adaptive_min_samples = int(os.environ.get('K26_MIN', 4))   # 시험: 어두운 곳은 적게
    c.use_denoising = denoise; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    try: c.denoising_prefilter = 'FAST'; c.denoising_quality = 'HIGH' if spp >= 64 else 'BALANCED'
    except Exception: pass
    c.max_bounces = bounces; c.diffuse_bounces = min(3, bounces); c.glossy_bounces = min(4, bounces); c.transmission_bounces = bounces; c.transparent_max_bounces = 12; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1.; c.sample_clamp_indirect = clamp; c.sample_clamp_direct = 0; c.use_light_tree = True; c.seed = 1
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.threads_mode = 'FIXED' if threads else 'AUTO'
    if threads: s.render.threads = threads
    s.render.use_persistent_data = animate; s.view_settings.view_transform = 'Raw'
    vl = s.view_layers[0]; vl.use_pass_z = True; vl.use_pass_combined = True
    i = s.render.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; i.exr_codec = 'ZIPS' if 'ZIPS' in [e.identifier for e in i.bl_rna.properties['exr_codec'].enum_items] else 'ZIP'
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; sky(world); return s
def sky(col, strength=1.):
    b = SC().world.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = strength
def hdri(name, strength=1., rot=0.):
    """bpy 안의 하늘 사진(CC0): city courtyard forest interior night studio sunrise sunset. 반사용 환경으로"""
    f = os.path.join(os.path.dirname(bpy.__file__), '%d.%d' % bpy.app.version[:2], 'datafiles/studiolights/world', name + '.exr'); t = SC().world.node_tree; b = t.nodes['Background']
    e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f); m = t.nodes.new('ShaderNodeMapping'); q = t.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value[2] = rot
    t.links.new(q.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength
def camera(loc, look, lens=35, fstop=None, focus=None, roll=0., shift=(0, 0), clip=(.05, 5000)):
    s = SC(); c = s.camera
    if c is None: d = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', d); s.collection.objects.link(c); s.camera = c
    d = c.data; c.location = loc; q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y'); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
    d.lens = lens; d.sensor_width = 36; d.sensor_fit = 'HORIZONTAL'; d.clip_start, d.clip_end = clip; d.shift_x, d.shift_y = shift; d.dof.use_dof = bool(fstop)
    if fstop: d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(look) - Vector(loc)).length
    bpy.context.view_layer.update(); return c
def px(P, cam=None):
    """월드 점 (n,3) -> 화면 px (n,2) (1280x720 기준), 카메라에서 앞쪽 거리 (n,)"""
    c = cam or SC().camera; M = np.array(c.matrix_world.inverted()); P = np.atleast_2d(np.asarray(P, float)); q = P @ M[:3, :3].T + M[:3, 3]; z = -q[:, 2]; f = c.data.lens / 36 * W
    zz = np.where(z > 1e-4, z, 1e-4); return np.stack([W / 2 + q[:, 0] / zz * f - c.data.shift_x * W, H / 2 - q[:, 1] / zz * f + c.data.shift_y * W], 1), z
def link(o, col=None): (col or SC().collection).objects.link(o); return o
def group(name):
    c = bpy.data.collections.new(name); SC().collection.children.link(c); return c
def mesh(name, v, f, mat=None, smooth=True, col=None, uv=None, attrs=None):
    m = bpy.data.meshes.new(name); v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray) and f.ndim == 2:
        m.vertices.add(len(v)); m.vertices.foreach_set('co', v.ravel()); k = f.shape[1]; m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); m.update(calc_edges=True); m.validate()
    else: m.from_pydata(v.tolist(), [], [list(map(int, x)) for x in f]); m.update()
    if smooth: m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool))
    if uv is not None: l = m.uv_layers.new(name='UVMap'); vi = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.asarray(uv, np.float32)[vi].ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32); t = m.attributes.new(k, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR', 'POINT'); t.data.foreach_set('value' if a.ndim == 1 else 'vector', a.ravel())
    o = bpy.data.objects.new(name, m); link(o, col)
    if mat: m.materials.append(mat)
    return o
def live(o):
    """점이 움직이는 그물이라고 알려 준다(움직임 재기·움직임 흐림에 필요하다)"""
    if not o.modifiers: m = o.modifiers.new('live', 'SIMPLE_DEFORM'); m.angle = 0
    return o
def move(o, v): live(o); o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update()       # 같은 그물의 새 자세
def shape(name, poly, depth=1., bevel=.04, seg=4, mat=None, col=None):
    """shapely 도형(구멍 가능, xy) -> 앞이 -y를 보는 두꺼운 물체 (x 오른쪽, z 위). 앞면이 y=0, 뒤로 depth"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(depth / 2 - bevel, 0); cu.bevel_depth = bevel; cu.bevel_resolution = seg; cu.offset = -bevel
    for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        for r in [g.exterior, *g.interiors]:
            p = np.array(r.coords)[:-1]; s = cu.splines.new('POLY'); s.points.add(len(p) - 1); s.points.foreach_set('co', np.concatenate([p, np.zeros((len(p), 1)), np.ones((len(p), 1))], 1).astype(np.float32).ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); link(o, col); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, depth / 2, 0)
    if mat: cu.materials.append(mat)
    return o
def tubes(name, lines, radius, mat=None, col=None, taper=True):
    """선 여러 개 (n,k,3) -> 머리카락 곡선 (Cycles가 가늘게 직접 그린다). radius: 수, (n,) 또는 (n,k)"""
    P = np.asarray(lines, np.float32); n, k = P.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([k] * n); h.attributes['position'].data.foreach_set('vector', P.ravel())
    r = np.broadcast_to(np.asarray(radius, np.float32).reshape((-1, 1) if np.ndim(radius) == 1 else np.shape(radius) or (1, 1)), (n, k)).copy()
    if taper: r *= (1 - np.linspace(0, 1, k) ** 2 * .9)[None]
    a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r.astype(np.float32).ravel()); o = bpy.data.objects.new(name, h); link(o, col)
    if mat: h.materials.append(mat)
    return o
def _ribbon(P, r, eye):
    """선 (n,k,3) -> 눈을 향해 넓적한 띠의 점 (n*k*2,3)"""
    d = np.gradient(P, axis=1); v = P - np.asarray(eye, np.float32); s = np.cross(d, v); s /= np.maximum(np.linalg.norm(s, axis=2, keepdims=True), 1e-9); w = s * r[..., None]; return np.stack([P - w, P + w], 2).reshape(-1, 3)
def ribbons(name, lines, radius, mat=None, eye=(0, -30, 3), taper=True, col=None):
    """tubes 와 같지만 얇은 띠 그물이라 점을 옮겨도 움직임이 재어진다. 재질에서 Attribute 'u'(뿌리 0 → 끝 1), 'rnd'(올마다 0..1). 옮길 때 ribbons_move(o, 새 선, eye)"""
    P = np.asarray(lines, np.float32); n, k = P.shape[:2]; r = np.broadcast_to(np.asarray(radius, np.float32).reshape(-1, 1) if np.ndim(radius) == 1 else np.asarray(radius, np.float32).reshape(np.shape(radius) or (1, 1)), (n, k)).copy(); r = r * (1 - np.linspace(0, 1, k) ** 2 * .9)[None] if taper else r
    a = (np.arange(n)[:, None] * k + np.arange(k - 1)[None]).ravel() * 2; F = np.stack([a, a + 1, a + 3, a + 2], 1); u = np.repeat(np.tile(np.linspace(0, 1, k), n), 2); q = np.repeat(np.random.default_rng(9).random(n), k * 2); o = mesh(name, _ribbon(P, r, eye), F, mat, smooth=False, col=col, attrs=dict(u=u, rnd=q)); live(o); RIB[o.name] = r; return o
RIB = {}
def ribbons_move(o, lines, eye=(0, -30, 3)): move(o, _ribbon(np.asarray(lines, np.float32), RIB[o.name], eye))
def scatter(name, obj, P, scale=1., rot=None, col=None):
    """obj 를 점마다 놓는다(인스턴스, 가볍다). scale: 수나 (n,), rot: (n,3) 오일러"""
    P = np.asarray(P, float); n = len(P); sc = np.broadcast_to(scale, (n,)); out = []
    for i in range(n):
        o = bpy.data.objects.new(f'{name}{i}', obj.data); o.location = P[i]; o.scale = (sc[i],) * 3
        if rot is not None: o.rotation_euler = rot[i]
        link(o, col); out.append(o)
    return out

# ---------------------------------------------------------------- 빛
def aim(o, at): o.rotation_euler = (Vector(at) - o.location).to_track_quat('-Z', 'Y').to_euler()
def light(kind, loc, at=(0, 0, 0), e=100., col=(1, 1, 1), size=1., size_y=None, spot=60, blend=.3, name='light', cam=True):
    """kind: AREA SPOT POINT SUN. e: W (SUN 은 W/m2)"""
    d = bpy.data.lights.new(name, kind); d.energy = e; d.color = col
    if kind == 'AREA': d.size = size; d.shape = 'RECTANGLE' if size_y else 'DISK'; d.size_y = size_y or size
    elif kind == 'SUN': d.angle = math.radians(size)
    else: d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = blend
    o = bpy.data.objects.new(name, d); o.location = loc; link(o); bpy.context.view_layer.update(); aim(o, at); o.visible_camera = cam; return o
def kelvin(t):
    t /= 100.; r = 1. if t <= 66 else (329.7 * (t - 60) ** -.1332) / 255; g = (99.47 * math.log(t) - 161.1) / 255 if t <= 66 else (288.1 * (t - 60) ** -.0755) / 255; b = 1. if t >= 66 else 0. if t <= 19 else (138.5 * math.log(t - 10) - 305.) / 255
    return tuple(min(max(x, 0), 1) ** 2.2 for x in (r, g, b))

# ---------------------------------------------------------------- 재질
class N:
    """노드를 짧게 쓰기: n=N('이름'); t=n('TexNoise',Scale=4,Detail=8); n.out(n.bsdf(Base_Color=t['Color'],Roughness=.4))"""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.t.nodes.new('ShaderNodeOutputMaterial')
    def __call__(s, kind, _in=None, **k):
        q = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            n = a.replace('_', ' ')
            if n not in q.inputs and hasattr(q, a): setattr(q, a, v); continue
            s.set(q, n, v)
        for i, v in enumerate(_in or []):
            if v is not None: s.set(q, i, v)
        return q
    def set(s, q, i, v):
        p = q.inputs[i]
        if isinstance(v, bpy.types.Node): v = next(o for o in v.outputs if o.enabled)
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, p)
        elif hasattr(p, 'default_value'): p.default_value = (*v, 1) if p.type == 'RGBA' and len(v) == 3 else v
    def math(s, op, a, b=0., c=0., clamp=False): q = s('Math', [a, b, c]); q.operation = op; q.use_clamp = clamp; return q
    def ramp(s, f, *stops, mode='LINEAR'):
        q = s('ValToRGB', [f]); e = q.color_ramp.elements; q.color_ramp.interpolation = mode
        while len(e) < len(stops): e.new(1.)
        for x, (p, col) in zip(list(e), stops): x.position = p; x.color = (*col, 1) if len(np.shape(col)) and len(col) == 3 else col if len(np.shape(col)) else (col, col, col, 1)
        return q
    def map(s, v, a, b, c=0., d=1.): q = s('MapRange', [v, a, b, c, d]); return q
    def mix(s, f, a, b, mode='MIX'):
        q = s('Mix'); q.data_type = 'RGBA'; q.blend_type = mode; I = [i for i in q.inputs if i.enabled]; s.set(q, list(q.inputs).index(I[0]), f)
        for i, v in zip(I[1:], (a, b)): s.set(q, list(q.inputs).index(i), v)
        return next(o for o in q.outputs if o.enabled)
    def coord(s, kind='Object', scale=None, rot=None, loc=None):
        c = s('TexCoord').outputs[kind]
        if scale is None and rot is None and loc is None: return c
        m = s('Mapping', [c]);
        if scale is not None: m.inputs['Scale'].default_value = (scale,) * 3 if np.ndim(scale) == 0 else scale
        if rot is not None: m.inputs['Rotation'].default_value = rot
        if loc is not None: m.inputs['Location'].default_value = loc
        return m
    def bump(s, h, strength=.3, dist=.02, normal=None): q = s('Bump', Strength=strength, Distance=dist, Height=h); (normal is not None) and s.set(q, 'Normal', normal); return q
    def bsdf(s, **k): return s('BsdfPrincipled', **k)
    def out(s, sh=None, volume=None, disp=None):
        if sh is not None: s.set(s.o, 'Surface', sh)
        if volume is not None: s.set(s.o, 'Volume', volume)
        if disp is not None: s.set(s.o, 'Displacement', disp); s.m.displacement_method = 'BOTH'
        return s.m
def image(arr, name='img', srgb=True):
    """numpy (h,w,3|4) 0..1 -> Blender 그림 (위가 위)"""
    a = np.asarray(arr, np.float32); a = a[..., None].repeat(3, 2) if a.ndim == 2 else a; h, w = a.shape[:2]
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)
    i = bpy.data.images.new(name, w, h, alpha=True, float_buffer=not srgb); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; i.pixels.foreach_set(a[::-1].ravel()); i.update(); i.pack(); return i
def glow(name, col, e): n = N(name); return n.out(n('Emission', Color=col, Strength=e))
def plain(name, col, rough=.5, metal=0., **k): n = N(name); return n.out(n.bsdf(Base_Color=col, Roughness=rough, Metallic=metal, **k))
def lacquer(name='lacquer', col=(.004, .0035, .004), rough=.06):
    """옻칠: 깊은 검정, 얇게 물결치는 윤, 아주 가는 긁힘"""
    n = N(name); c = n.coord(); w = n('TexNoise', Vector=c, Scale=.6, Detail=3); f = n('TexNoise', Vector=c, Scale=140, Detail=2); r = n.map(n('TexNoise', Vector=c, Scale=3.2, Detail=8).outputs[0], .35, .75, rough * .6, rough * 2.2)
    return n.out(n.bsdf(Base_Color=col, Roughness=r, Coat_Weight=1., Coat_Roughness=rough * .5, Normal=n.bump(w.outputs[0], .05, .3, n.bump(f.outputs[0], .02, .002))))
def hanji(name='hanji', col=(.86, .80, .68), trans=.6, fibres=1., scale=1.):
    """한지: 긴 섬유가 얽힌 종이, 빛이 비친다"""
    n = N(name); c = n.coord(scale=scale); d = n('TexNoise', Vector=c, Scale=2.2, Detail=4, Distortion=.6); f = None
    for a, r in ((0, 26), (.9, 34), (2.1, 30)):
        w = n('TexNoise', Vector=n('Mapping', [c, None, (0, a, a * .7), (r, r, 1.4)]), Scale=1.2, Detail=5, Distortion=1.6); q = n.ramp(w.outputs[0], (.60, 0.), (.66, 1.), (.70, 0.)); f = q.outputs[0] if f is None else n.math('MAXIMUM', f, q.outputs[0])
    g = n('TexNoise', Vector=c, Scale=9, Detail=10, Roughness=.65); t = n.math('ADD', n.math('MULTIPLY', g.outputs[0], .5), n.math('MULTIPLY', f, .32 * fibres)); base = n.mix(n.map(t, .2, .75), tuple(x * .72 for x in col), col)
    b = n.bump(t, .35, .01); D = n('BsdfDiffuse', Color=base, Normal=b); T = n('BsdfTranslucent', Color=n.mix(n.map(t, .15, .8), col, tuple(x * y for x, y in zip(col, (.62, .46, .30)))), Normal=b); return n.out(n('MixShader', [trans, D, T]))
def fog(density=.01, col=(1, 1, 1), g=.3, size=(80, 80, 40), loc=(0, 0, 15), name='fog', noise=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; n = N(name); d = density
    if noise: d = n.math('MULTIPLY', n.map(n('TexNoise', Vector=n.coord('Object', noise), Scale=1., Detail=4).outputs[0], .38, .7), density)
    o.data.materials.append(n.out(volume=n('VolumeScatter', Color=col, Density=d, Anisotropy=g))); return o

# ---------------------------------------------------------------- 찍기
def shoot(w=None, h=None, spp=None, keep=None, passes=()):
    """한 장 그려서 선형 빛으로 돌려준다. passes: 더 받을 층 이름의 앞부분('Emit', 'Normal' ...; 미리 view layer 에서 켠다)"""
    import OpenEXR
    s = SC()
    if w: s.render.resolution_x, s.render.resolution_y = w, h or round(w * 9 / 16)
    if spp: s.cycles.samples = spp
    f = keep or os.path.join(TMP, f'k26-{os.getpid()}.exr'); s.render.filepath = f; t = time.time()
    fd = os.dup(1); nul = os.open(os.devnull, os.O_WRONLY); sys.stdout.flush(); os.dup2(nul, 1)
    try: bpy.ops.render.render(write_still=True)
    finally: sys.stdout.flush(); os.dup2(fd, 1); os.close(fd); os.close(nul)
    f = f if os.path.exists(f) else f + '.exr'; ch = {}; [ch.update(q.channels) for q in OpenEXR.File(f, separate_channels=True).parts]; G = lambda *q: np.stack([np.array(ch[x].pixels, np.float32) for x in q], -1); k = {n.split('.', 1)[-1]: n for n in ch}
    out = {'rgb': G(*[k['Combined.' + c] for c in 'RGB']), 'a': G(k['Combined.A'])[..., 0], 'sec': time.time() - t}
    z = next((k[n] for n in k if n.startswith('Depth')), None)
    if z: out['z'] = np.minimum(G(z)[..., 0], 1e5)
    for p in passes: out[p] = G(*[k[f'{p}.{c}'] for c in ('RGB' if f'{p}.R' in k else 'XYZ')])
    return out

# ---------------------------------------------------------------- 후처리 (모두 선형 빛에서)
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > .3 else a
def bloom(L, amount=.1, thresh=1., size=1., tint=(1, .96, .9)):
    """밝은 곳이 번진다. 여러 크기를 겹쳐 렌즈의 번짐처럼"""
    h, w = L.shape[:2]; m = L.max(2, keepdims=True); B = L * np.clip((m - thresh) / np.maximum(m, 1e-6), 0, 1); B = np.minimum(B, 60.); out = np.zeros_like(L); cur = B; k = size * h / 720
    for i, g in enumerate((.30, .26, .20, .14, .10)):
        s = 2 ** (i + 1); d = cv2.resize(B, (max(w // s, 8), max(h // s, 8)), interpolation=cv2.INTER_AREA); d = blur(d, 3.2 * k); out += g * cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    return L + amount * np.maximum(out, 0) * np.array(tint, np.float32)
def rays(M, at, amount=.6, length=.6, decay=.965, n=48, tint=(1, .55, .22)):
    """빛줄기: M(선형 빛 가운데 빛나는 것만, 가려진 곳은 0)을 화면 점 at(px)에서 바깥으로 번지게. n 장을 겹치던 것을 두 배씩 접어 512장을 겹친 것과 같게 한다(점무늬가 없고 네 배 빠르다). 전체 밝기와 잦아듦은 n, decay 로 정하던 때와 같다"""
    h, w = M.shape[:2]; k = 2; m = cv2.resize(M, (w // k, h // k), interpolation=cv2.INTER_AREA); hh, ww = m.shape[:2]; cx, cy = float(at[0]) / W * ww, float(at[1]) / H * hh; y, x = np.mgrid[0:hh, 0:ww].astype(np.float32)
    J = 9; N = 2 ** J; q = (1 - min(length, .98)) ** (1 / N); d = (decay ** n * (1 - min(length, .98))) ** (1 / N); out = m
    for j in range(J): s = q ** (2 ** j); out = out + d ** (2 ** j) * cv2.remap(out, (x - cx) * s + cx, (y - cy) * s + cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out = out * ((1 - decay ** n) / max(1 - decay, 1e-6) / n / ((1 - d ** N) / (1 - d)))
    return cv2.resize(out.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * amount * np.array(tint, np.float32)
_A = np.array([[.842479062253094, .0784335999999992, .0792237451477643], [.0423282422610123, .878468636469772, .0791661274605434], [.0423756549057051, .0784336, .879142973793104]], np.float32)
_B = np.linalg.inv(_A).astype(np.float32)
def tone(L, ev=0., power=1.18, sat=1.22, slope=(1., 1., 1.)):
    """AgX: 불은 타지 않고 노랗게 하얘지고, 어둠은 깊다. 돌려주는 값은 화면값(sRGB) 0..1"""
    c = np.maximum(L * 2 ** ev, 0) @ _A.T; x = np.clip((np.log2(np.maximum(c, 1e-10)) + 12.47393) / (12.47393 + 4.026069), 0, 1); x2 = x * x; x4 = x2 * x2
    v = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232; v = np.maximum(v, 0) * np.array(slope, np.float32); v = v ** power; g = v @ np.array([.2126, .7152, .0722], np.float32); v = g[..., None] + sat * (v - g[..., None])
    return np.clip(v @ _B.T, 0, 1)
def finish(L, ev=0., bloom=.1, thresh=1., bsize=1., vignette=.25, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.):
    h, w = L.shape[:2]
    if bloom: L = globals()['bloom'](L, bloom, thresh, bsize)
    if vignette: y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = ((x / w - .5) ** 2 * 1.6 + (y / h - .5) ** 2) / .65; L = L * (1 - vignette * np.clip(r, 0, 1) ** 1.3 * 1.6).clip(.02, 1)[..., None]
    v = tone(L.astype(np.float32), ev, power, sat, slope)
    if sharpen: v = np.clip(v + sharpen * (v - blur(v, 1.1 * h / 720)), 0, 1)
    return v
def save(img, path, q=92):
    a = (np.clip(img, 0, 1) * 255 + np.random.default_rng(1).random(img.shape[:2])[..., None] - .5).round().clip(0, 255).astype(np.uint8); cv2.imwrite(path, a[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q] if path.endswith('.webp') else [cv2.IMWRITE_JPEG_QUALITY, q] if path.endswith('.jpg') else []); return path
def sheet(files, out, cols=3, w=640):
    I = [cv2.imread(f) for f in files]; I = [cv2.resize(i, (w, round(i.shape[0] * w / i.shape[1])), interpolation=cv2.INTER_AREA) for i in I]; h = max(i.shape[0] for i in I); R = math.ceil(len(I) / cols); S = np.zeros((R * h, cols * w, 3), np.uint8)
    for k, i in enumerate(I): S[k // cols * h:k // cols * h + i.shape[0], k % cols * w:k % cols * w + w] = i
    cv2.imwrite(out, S, [cv2.IMWRITE_JPEG_QUALITY, 90])

# ---------------------------------------------------------------- 불꽃·입자 (그림 위에 빛으로 더한다. 앞의 물체에 가려진다)
import numba as nb
@nb.njit(cache=True, fastmath=True)
def _splat(img, zb, x, y, z, r, c, soft):
    h, w = zb.shape
    for i in range(len(x)):
        R = r[i]
        if z[i] <= 0 or R <= 0: continue
        k = int(math.ceil(R * 2.2)); X, Y = x[i], y[i]
        if X < -k or Y < -k or X > w + k or Y > h + k or X != X: continue
        x0, y0 = int(math.floor(X)), int(math.floor(Y)); ir = 1. / (R * R); nrm = ir * .55
        for v in range(max(0, y0 - k), min(h, y0 + k + 2)):
            dy = v + .5 - Y
            for u in range(max(0, x0 - k), min(w, x0 + k + 2)):
                dx = u + .5 - X; d = (dx * dx + dy * dy) * ir
                if d > 4.6: continue
                o = (zb[v, u] - z[i]) / soft + .5
                if o <= 0: continue
                g = math.exp(-d) * nrm * (1. if o > 1 else o)
                img[v, u, 0] += c[i, 0] * g; img[v, u, 1] += c[i, 1] * g; img[v, u, 2] += c[i, 2] * g
@nb.njit(cache=True, fastmath=True)
def _streak(img, zb, x0, y0, z0, x1, y1, z1, r, c, soft):
    """한 줄로 이어진 자국: 지나간 길 전체에 고르게 묻은 빛(점을 찍지 않으므로 아무리 길어도 끊기지 않는다). 빛의 양은 _splat 과 같다"""
    h, w = zb.shape
    for i in range(len(x0)):
        R = r[i]
        if min(z0[i], z1[i]) <= 0 or R <= 0: continue
        ax, ay = x0[i], y0[i]; dx, dy = x1[i] - ax, y1[i] - ay; l = math.sqrt(dx * dx + dy * dy); k = R * 2.2 + 1.
        if ax != ax or dx != dx or l > 3 * w: continue
        X0, X1, Y0, Y1 = min(ax, x1[i]) - k, max(ax, x1[i]) + k, min(ay, y1[i]) - k, max(ay, y1[i]) + k
        if X1 < 0 or Y1 < 0 or X0 > w or Y0 > h: continue
        ex, ey = (dx / l, dy / l) if l > 1e-3 else (1., 0.); ir = 1. / R; hor = abs(ex) >= abs(ey)
        nrm = ir * .55 * (1.7724539 / 2 / l if l > .25 * R else ir)                                                        # 가로 단면은 _splat 과 같고, 길이로 나눈다
        for a in range(int(max(0, math.floor(X0 if hor else Y0))), int(min(w if hor else h, math.ceil(X1 if hor else Y1) + 1))):
            t = ((a + .5 - (ax if hor else ay)) / (ex if hor else ey)) if l > 1e-3 else 0.; t = min(max(t, -k), l + k); m = (ay + ey * t) if hor else (ax + ex * t); q = k / max(abs(ex), abs(ey))
            for b in range(int(max(0, math.floor(m - q))), int(min(h if hor else w, math.ceil(m + q) + 1))):
                u, v = (a, b) if hor else (b, a); px, py = u + .5 - ax, v + .5 - ay; s = px * ex + py * ey; n = (px * ey - py * ex) * ir; d = n * n
                if d > 4.6: continue
                if l > .25 * R: g = math.erf(s * ir) - math.erf((s - l) * ir)
                else: g = math.exp(-(s - l * .5) ** 2 * ir * ir)
                if g < .004: continue
                z = z0[i] + (z1[i] - z0[i]) * min(max(s / max(l, 1e-3), 0.), 1.); o = (zb[v, u] - z) / soft + .5
                if o <= 0: continue
                g = g * math.exp(-d) * nrm * (1. if o > 1 else o); img[v, u, 0] += c[i, 0] * g; img[v, u, 1] += c[i, 1] * g; img[v, u, 2] += c[i, 2] * g
def sparks(L, Z, P, size, col, vel=None, shutter=0., soft=.15, cam=None, minpx=.55, steps=0):
    """L 위에 빛나는 알갱이를 더한다. P (n,3) 월드, size (n,) m, col (n,3) 알갱이 하나가 내는 빛의 양(px 넓이 1에 모았을 때의 선형값), vel (n,3) m/s 와 shutter(초)를 주면 길게 그어진다"""
    h, w = Z.shape; k = w / W; c = cam or SC().camera; f = c.data.lens / 36 * W * k; col = np.broadcast_to(np.asarray(col, np.float32), (len(P), 3)); size = np.broadcast_to(np.asarray(size, np.float32), (len(P),)); n = 1
    if vel is not None and shutter: q0, z0 = px(P, c); q1, _ = px(P + vel * shutter, c); ln = np.linalg.norm(q1 - q0, axis=1) * k; n = steps or int(np.clip(np.percentile(ln, 95) / 2.2, 1, 24))
    if vel is not None and shutter and not steps and len(P):
        q0, z0 = px(P - vel * shutter * .5, c); q1, z1 = px(P + vel * shutter * .5, c); r = np.maximum(size * f / np.maximum((z0 + z1) / 2, .05), minpx * max(k, .75)); a32 = lambda x: np.ascontiguousarray(x, np.float32); _streak(L, Z.astype(np.float32), a32(q0[:, 0] * k), a32(q0[:, 1] * k), a32(z0), a32(q1[:, 0] * k), a32(q1[:, 1] * k), a32(z1), a32(r), a32(col * k * k), soft); return L
    for j in range(n):
        p = P if n == 1 else P + vel * shutter * ((j + .5) / n - .5); q, z = px(p, c); r = np.maximum(size * f / np.maximum(z, .05), minpx * max(k, .75)); _splat(L, Z.astype(np.float32), (q[:, 0] * k).astype(np.float32), (q[:, 1] * k).astype(np.float32), z.astype(np.float32), r.astype(np.float32), (col / n * k * k).astype(np.float32), soft)
    return L
def fire(u):
    """불의 색: u 0(갓 태어난 흰 노랑) -> 1(꺼져 가는 검붉음). 선형 rgb"""
    u = np.clip(np.asarray(u, np.float32), 0, 1)[..., None]; a = np.array([[1.0, .78, .42], [1.0, .42, .10], [.85, .13, .015], [.28, .02, .004]], np.float32); t = u * 3; i = np.minimum(t.astype(int), 2); f = t - i; return (a[i[..., 0]] * (1 - f) + a[i[..., 0] + 1] * f)

# ---------------------------------------------------------------- 공기 (그림을 그린 뒤, 깊이로 더한다)
def where(Z, cam=None):
    """화면의 점마다 월드 좌표 (h,w,3). Z = 깊이(shoot 의 z)"""
    h, w = Z.shape; c = cam or SC().camera; f = c.data.lens / 36 * w; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = (x + .5 - w / 2) / f + c.data.shift_x * 36 / c.data.lens; v = -(y + .5 - h / 2) / f + c.data.shift_y * 36 / c.data.lens; M = np.array(c.matrix_world, np.float32); z = np.minimum(Z, 1e5)
    return np.stack([u * z, v * z, -z], -1) @ M[:3, :3].T + M[:3, 3]
def haze(L, Z, dist, col, height=None, base=0., start=0., amount=1.):
    """안개: dist(m) 거리에서 63% 덮인다. col 선형 빛. height 를 주면 땅(base)에서 그 높이만큼만 짙다"""
    d = np.maximum(Z - start, 0) / dist
    if height: P = where(Z); zc = SC().camera.location.z - base; zp = np.clip(P[..., 2] - base, 0, 1e5); e = lambda q: np.exp(-np.clip(q, 0, 60 * height) / height); dz = zp - zc; m = np.where(np.abs(dz) > .01, (e(np.minimum(zc, zp)) - e(np.maximum(zc, zp))) * height / np.maximum(np.abs(dz), .01), e(zc)); d = d * m
    k = (amount * (1 - np.exp(-d)))[..., None].astype(np.float32); return L * (1 - k) + np.array(col, np.float32) * k
def circle_fit(q):
    """화면 점들에 가장 잘 맞는 원 (cx, cy, r, 가장 크게 어긋난 px)"""
    A = np.c_[2 * q, np.ones(len(q))]; s = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; r = math.sqrt(s[2] + s[0] ** 2 + s[1] ** 2); return s[0], s[1], r, float(np.abs(np.hypot(*(q - s[:2]).T) - r).max())

# ---------------------------------------------------------------- 장면 파일의 명령줄
def page(g):
    """장면 파일 끝에  if __name__=='__main__': K.page(globals())
      python p02.py --out look.jpg --guide                 멈춘 그림 (640x360, 표본 24)
      python p02.py --w 1600 --spp 128 --out big.png --hdr  큰 그림 + 빛 원본(npz)
      python p06.py --frames 0:180:12 --out DIR             되풀이 영상의 몇 장 (PERIOD 초를 fps 로)
      --raw /dev/shm/p02.npz   처음엔 그린 빛 원본을 남기고, 파일이 있으면 다시 그리지 않고 후처리(post, LOOK)만 새로 한다(몇 초)"""
    import argparse; a = argparse.ArgumentParser(); [a.add_argument('--' + n, type=t, default=d) for n, t, d in (('w', int, 640), ('spp', int, 24), ('threads', int, 2), ('t', float, 0.), ('fps', float, 30.), ('out', str, ''), ('frames', str, ''), ('q', int, 92), ('raw', str, ''))]; a.add_argument('--guide', action='store_true'); a.add_argument('--hdr', action='store_true'); a = a.parse_args()
    name = os.path.splitext(os.path.basename(sys.argv[0]))[0]; t0 = time.time(); h = a.w * 9 // 16; start(a.w, h, a.spp, threads=a.threads or None, animate=bool(a.frames), **g.get('START', {})); S = g['build'](); print(name, 'build', round(time.time() - t0, 1), 's')
    def one(t, out, seed=1):
        g['pose'](S, t); SC().cycles.seed = seed; bpy.context.view_layer.update()
        if a.raw and os.path.exists(a.raw): L = dict(np.load(a.raw)); L['sec'] = 0.; L['rgb'] = L['rgb'].astype(np.float32)          # 이미 그린 빛 원본으로 후처리만 다시
        else:
            L = shoot()
            if a.raw: np.savez(a.raw, rgb=L['rgb'].astype(np.float16), z=L['z'], a=L['a'])
        rgb = g['post'](S, L, t) if 'post' in g else L['rgb']; img = finish(rgb.astype(np.float32), **g.get('LOOK', {})); save(img, out, a.q)
        if a.hdr: np.savez_compressed(os.path.splitext(out)[0] + '.npz', rgb=rgb.astype(np.float16), z=L['z'].astype(np.float32))
        return img, L['sec']
    if a.frames:
        b = [int(x) for x in a.frames.split(':')]; os.makedirs(a.out, exist_ok=True); n = 0
        for i in range(b[0], b[1], b[2] if len(b) > 2 else 1): _, s = one(i / a.fps, os.path.join(a.out, f'{i:04d}.png'), i + 1); n += 1; print(i, round(s, 1), 's', flush=True)
        return
    out = a.out or name + '.jpg'; img, s = one(a.t, out); print('render', round(s, 1), 's', out)
    if 'rim' in g: c = circle_fit(px(g['rim'](S))[0]); print('circle cx %.0f cy %.0f r %.0f (max off %.1f px), want' % c, g.get('CIRCLE'))
    lum = img @ np.array([.2126, .7152, .0722]); k = a.w / W
    for q in g.get('QUIET', []): x0, y0, x1, y1 = [int(v * k) for v in q]; r = lum[y0:y1, x0:x1]; print('quiet', q, 'mean %.3f  p95 %.3f  p5 %.3f  texture %.3f' % (r.mean(), np.percentile(r, 95), np.percentile(r, 5), float(np.abs(r - blur(r, 3 * k * 2)).mean())))
    if a.guide:
        v = (np.clip(img, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy()
        if 'CIRCLE' in g: cx, cy, r = g['CIRCLE']; cv2.circle(v, (int(cx * k), int(cy * k)), int(r * k), (60, 220, 255), 1, cv2.LINE_AA)
        if 'FLAME' in g: cv2.drawMarker(v, tuple(int(q * k) for q in g['FLAME']), (80, 255, 80), cv2.MARKER_CROSS, 12, 1)
        for q in g.get('QUIET', []): x0, y0, x1, y1 = [int(u * k) for u in q]; cv2.rectangle(v, (x0, y0), (x1, y1), (255, 160, 60), 1)
        cv2.imwrite(os.path.splitext(out)[0] + '-guide.jpg', v)
