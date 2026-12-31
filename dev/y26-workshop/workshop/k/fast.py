"""찰흙 장면을 빨리 그리는 그리개(느린 그리개의 1/8 남짓한 계산). K.shoot() 과 같은 꼴(rgb 선형, a, z)을 돌려준다.
  import fast as F;  L = F.shoot()          지금 자세를 지금 카메라(렌즈 밀기 shift 도 됨)와 빛으로 그린다
알아듣는 것
  물건: 그물(MESH, 고치개가 붙은 것도), K.tubes(CURVES), K.shape(CURVE)
  물감: P.clay, K.plain, K.glow. 금속(넓은 빛의 흐린 반사만), 광칠(Coat), 보풀(Sheen), 비침(Alpha, BsdfTransparent 와 섞은 것), 더해지는 빛(AddShader + BsdfTransparent)
  색 무늬: Attribute(꼭짓점 색·값), TexCoord(Object, Generated), Math, MapRange, ramp, mix, SeparateXYZ, Value, RGB 로 만든 것. 꼭짓점마다 셈해 사이를 잇는다 -> 무늬의 경계는 그물 눈만큼 무디다
  빛: AREA, POINT, SUN. use_shadow 를 끈 빛은 그림자가 없다. 약한 점 빛은 그림자를 만들지 않는다
빼고 그리는 것(한 번 알린다): 잔 요철(Bump, Normal)
못 알아듣는 것(유리, 그림 무늬, 노이즈 색, SPOT, 연기, 인스턴스)이 보이면 까닭을 적고 멈춘다(SystemExit). play.py 는 그러면 느린 그리개로 돌아간다."""
import os, sys, ctypes, math, zlib, numpy as np, bpy
D = os.path.dirname(os.path.abspath(__file__)); C = ctypes.CDLL(D + '/rast2.so'); fp = ctypes.POINTER(ctypes.c_float); ip = ctypes.POINTER(ctypes.c_int); up = ctypes.POINTER(ctypes.c_ubyte)
LD = np.dtype([('P', 'f4', 3), ('D', 'f4', 3), ('U', 'f4', 3), ('V', 'f4', 3), ('L', 'f4', 3), ('size', 'f4'), ('area', 'f4'), ('kind', 'i4'), ('shadow', 'i4')])
MESH, SURF, TOLD, SU = {}, {}, set(), []; UNIT, BOUNCE, LIMIT, UNI = .012, .70, 2., -2 ** 31                  # 되비침을 내는 조각 하나의 넓이(m2), 세기(느린 그림 여덟 장에 맞춘 값), 비친 빛의 한도
def no(why): raise SystemExit(f'빠른 그리개가 모르는 것: {why}')
def tell(x):
    if x not in TOLD: TOLD.add(x); print('빠른 그리개:', x, flush=True)
def get(d, k, n, t=np.float32): a = np.empty(n, t); d.foreach_get(k, a); return a
def size():
    """장면의 크기(사람 장면 = 1). 작은 과자 장면이나 큰 놀이터 장면에서 그림자 여유와 되비침 조각을 여기에 맞춘다. 처음 한 번 정하면 그대로 둔다"""
    if not SU:
        p = sys.modules.get('play'); s = bpy.context.scene; cam = s.camera; W, H = s.render.resolution_x, s.render.resolution_y; w = (getattr(p, 'CAM', {}) or {}).get('wide')
        if not w: at = np.mean([np.array(o.matrix_world)[:3, 3] for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render] or [(0, 0, 0)], 0); w = np.linalg.norm(np.array(cam.matrix_world)[:3, 3] - at) * cam.data.sensor_width / cam.data.lens
        u = max(w, w * H / W * 1.2 if H > W else w) / 4; SU.append(1. if .8 < u < 1.5 else float(np.clip(u, .005, 30)))
    return SU[0]
# ---------------------------------------------------------------- 물감: 마디를 따라가며 꼭짓점마다 셈한다. 수는 (n,), 색은 (n,3). 어디나 같으면 n = 1
def F1(x): return x if x.ndim == 1 else x @ np.array([.2126, .7152, .0722], np.float32)
def F3(x): return x if x.ndim == 2 else np.repeat(x[:, None], 3, 1)
OP = dict(ADD=lambda a, b, c: a + b, SUBTRACT=lambda a, b, c: a - b, MULTIPLY=lambda a, b, c: a * b, DIVIDE=lambda a, b, c: np.where(b == 0, 0, a / np.where(b == 0, 1, b)), MULTIPLY_ADD=lambda a, b, c: a * b + c, POWER=lambda a, b, c: np.power(np.maximum(a, 0), b), ABSOLUTE=lambda a, b, c: np.abs(a), MINIMUM=lambda a, b, c: np.minimum(a, b), MAXIMUM=lambda a, b, c: np.maximum(a, b), LESS_THAN=lambda a, b, c: (a < b) * 1., GREATER_THAN=lambda a, b, c: (a > b) * 1.,
          SINE=lambda a, b, c: np.sin(a), COSINE=lambda a, b, c: np.cos(a), SQRT=lambda a, b, c: np.sqrt(np.maximum(a, 0)), EXPONENT=lambda a, b, c: np.exp(a), FRACT=lambda a, b, c: a - np.floor(a), FLOOR=lambda a, b, c: np.floor(a), CEIL=lambda a, b, c: np.ceil(a), ROUND=lambda a, b, c: np.round(a), MODULO=lambda a, b, c: np.fmod(a, np.where(b == 0, 1, b)), SIGN=lambda a, b, c: np.sign(a), COMPARE=lambda a, b, c: (np.abs(a - b) <= np.maximum(c, 1e-5)) * 1., PINGPONG=lambda a, b, c: np.abs(np.mod(a + b, 2 * np.where(b == 0, 1, b)) - b))
BL = dict(MIX=lambda a, b: b, MULTIPLY=lambda a, b: a * b, ADD=lambda a, b: a + b, SUBTRACT=lambda a, b: a - b, SCREEN=lambda a, b: 1 - (1 - a) * (1 - b), LIGHTEN=np.maximum, DARKEN=np.minimum)
class Paint:
    """물감 하나를 물건 하나의 꼭짓점에서 셈한다. at(이름) = 꼭짓점 값, co = 물건 안의 자리"""
    def __init__(s, m, at, co): s.m, s.at, s.co, s.memo = m, at, co, {}
    def val(s, p):
        if p.is_linked: return s.out(p.links[0].from_socket)
        v = getattr(p, 'default_value', 0.); return np.array([v], np.float32) if np.isscalar(v) else np.array(v[:3], np.float32)[None]
    def out(s, o):
        q = o.node; k = (q.name, o.name)
        if k not in s.memo: s.memo[k] = np.asarray(s._out(q, o), np.float32)
        return s.memo[k]
    def _out(s, q, o):
        t, I = q.type, q.inputs
        if t == 'ATTRIBUTE': a = s.at(q.attribute_name); return F3(a) if o.name in ('Color', 'Vector') else (a.mean(1) if a.ndim == 2 else a)
        if t == 'TEX_COORD' and o.name == 'Object' and q.object is None: return s.co()
        if t == 'TEX_COORD' and o.name == 'Generated': c = s.co(); a, b = c.min(0), c.max(0); return (c - a) / np.maximum(b - a, 1e-9)
        if t == 'MAPPING': from mathutils import Euler; R = np.array(Euler(I['Rotation'].default_value).to_matrix(), np.float32); return (F3(s.val(I['Vector'])) * np.array(I['Scale'].default_value, np.float32)) @ R.T + np.array(I['Location'].default_value, np.float32)
        if t in ('VALUE', 'RGB'): v = o.default_value; return np.array([v]) if np.isscalar(v) else np.array(v[:3])[None]
        if t in ('SEPXYZ', 'SEPARATE_XYZ', 'SEPARATE_COLOR', 'SEPRGB') and getattr(q, 'mode', 'RGB') == 'RGB': return F3(s.val(I[0]))[:, list(q.outputs).index(o)]
        if t in ('COMBXYZ', 'COMBINE_XYZ', 'COMBINE_COLOR', 'COMBRGB') and getattr(q, 'mode', 'RGB') == 'RGB': return np.stack(np.broadcast_arrays(*[F1(s.val(I[i])) for i in range(3)]), 1)
        if t == 'MATH' and q.operation in OP: v = [F1(s.val(x)) for x in list(I)[:3]]; r = OP[q.operation](v[0], v[1], v[2] if len(v) > 2 else 0.); return np.clip(r, 0, 1) if q.use_clamp else r
        if t == 'MAP_RANGE' and q.data_type == 'FLOAT' and q.interpolation_type in ('LINEAR', 'SMOOTHSTEP'):
            v, a, b, c, d = [F1(s.val(x)) for x in list(I)[:5]]; u = (v - a) / np.where(b == a, 1, b - a); u = np.clip(u, 0, 1) if q.clamp or q.interpolation_type != 'LINEAR' else u; u = u * u * (3 - 2 * u) if q.interpolation_type != 'LINEAR' else u; return c + (d - c) * u
        if t == 'VALTORGB' and o.name == 'Color':
            x = F1(s.val(I[0])); r = q.color_ramp; e = r.elements; p = np.array([y.position for y in e]); c = np.array([y.color[:3] for y in e]); i = np.argsort(p, kind='stable'); p, c = p[i], c[i]
            if r.interpolation == 'CONSTANT': return c[np.clip(np.searchsorted(p, x, 'right') - 1, 0, len(p) - 1)]
            if r.interpolation != 'LINEAR': p = np.linspace(0, 1, 129); c = np.array([r.evaluate(y)[:3] for y in p])
            return np.stack([np.interp(x, p, c[:, j]) for j in range(3)], 1)
        if t in ('MIX', 'MIX_RGB'):
            J = [i for i in I if i.enabled]; f, a, b = [s.val(i) for i in J[:3]]; f = np.clip(F1(f), 0, 1); m = getattr(q, 'blend_type', 'MIX') if getattr(q, 'data_type', 'RGBA') == 'RGBA' else 'MIX'
            if m in BL: a, b = (F3(a), F3(b)) if a.ndim + b.ndim > 2 or t == 'MIX_RGB' or q.data_type == 'RGBA' else (a, b); f = f[:, None] if a.ndim == 2 else f; return a * (1 - f) + BL[m](a, b) * f
        if t == 'INVERT': f = np.clip(F1(s.val(I[0])), 0, 1)[:, None]; c = F3(s.val(I[1])); return c * (1 - f) + (1 - c) * f
        if t == 'GAMMA': return np.power(np.maximum(F3(s.val(I[0])), 0), F1(s.val(I[1]))[:, None])
        if t == 'RGBTOBW': return F1(s.val(I[0]))
        if t == 'CLAMP': return np.clip(F1(s.val(I[0])), F1(s.val(I[1])), F1(s.val(I[2])))
        no(f'물감 {s.m.name} 의 무늬 마디 {t}' + (f' ({q.operation})' if t == 'MATH' else ''))
    def shader(s, p):
        """물감 한 겹: t 비침, w 무게, c 색(x w), e 내는 빛, r 거칠기, m 금속, f 앞면 반사, k 광칠, kr, h 보풀"""
        Z = lambda *n: np.zeros((1, *n), np.float32); z = dict(t=Z(), w=Z(), c=Z(3), e=Z(3), r=Z() + .5, m=Z(), f=Z(), k=Z(), kr=Z() + .1, h=Z())
        if not p.is_linked: return z
        q = p.links[0].from_node; I = q.inputs; V = lambda n, d=0.: s.val(I[n]) if n in I else np.array([d], np.float32); T = q.type
        if T == 'BSDF_PRINCIPLED':
            if F1(V('Transmission Weight')).max() > .02: no(f'물감 {s.m.name} (유리)')
            if I['Normal'].is_linked: tell(f'{s.m.name} 의 잔 요철은 빼고 그린다')
            a = np.clip(F1(V('Alpha', 1.)), 0, 1); return dict(t=1 - a, w=a, c=F3(V('Base Color')) * a[:, None], e=F3(V('Emission Color')) * (F1(V('Emission Strength')) * a)[:, None], r=np.clip(F1(V('Roughness')), .02, 1), m=np.clip(F1(V('Metallic')), 0, 1), f=.08 * F1(V('Specular IOR Level', .5)) * a, k=F1(V('Coat Weight')) * a, kr=np.clip(F1(V('Coat Roughness', .03)), .02, 1), h=F1(V('Sheen Weight')) * a)
        if T == 'EMISSION': return {**z, 'e': F3(V('Color')) * F1(V('Strength'))[:, None]}
        if T == 'BSDF_TRANSPARENT': return {**z, 't': F1(V('Color'))}
        if T == 'BSDF_DIFFUSE': return {**z, 'w': Z() + 1, 'c': F3(V('Color')), 'r': Z() + 1}
        if T in ('BSDF_GLOSSY', 'BSDF_ANISOTROPIC'): return {**z, 'w': Z() + 1, 'c': F3(V('Color')), 'r': np.clip(F1(V('Roughness')), .02, 1), 'm': Z() + 1}
        if T in ('MIX_SHADER', 'ADD_SHADER'):
            mix = T == 'MIX_SHADER'; A, B = s.shader(I[1 if mix else 0]), s.shader(I[2 if mix else 1]); g = np.clip(F1(s.val(I[0])), 0, 1) if mix else None; a, b = (1 - g, g) if mix else (np.ones(1, np.float32),) * 2; x = lambda k, n: n[:, None] if A[k].ndim == 2 or B[k].ndim == 2 else n; R = {k: A[k] * x(k, a) + B[k] * x(k, b) for k in 'twcefkh'}; R['t'] = np.minimum(R['t'], 1); W = A['w'] * a + B['w'] * b
            for k in ('r', 'm', 'kr'): R[k] = np.where(W > 1e-4, (A[k] * A['w'] * a + B[k] * B['w'] * b) / np.maximum(W, 1e-4), A[k])
            return R
        no(f'물감 {s.m.name} ({T})')
    def row(s):
        """(1 또는 n, 16) 물감 칸"""
        if s.m is None or not s.m.node_tree: r = np.zeros((1, 16), np.float32); r[0, :3] = s.m.diffuse_color[:3] if s.m else .8; r[0, 6], r[0, 8], r[0, 13] = .5, .04, 1; return r
        o = next((q for q in s.m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL' and q.is_active_output), None) or no(f'물감 {s.m.name} (나가는 곳이 없음)')
        if o.inputs['Volume'].is_linked: no(f'물감 {s.m.name} (연기)')
        d = s.shader(o.inputs['Surface']); n = max(len(x) for x in d.values()); r = np.zeros((n, 16), np.float32); r[:, :3], r[:, 3:6] = d['c'], d['e']
        for i, k in ((6, 'r'), (7, 'm'), (8, 'f'), (9, 't'), (10, 'k'), (11, 'kr'), (12, 'h'), (13, 'w')): r[:, i] = d[k]
        return r
# ---------------------------------------------------------------- 물건
def topo(me, key):
    """세모, 세모가 나온 면, 납작하게 칠할 면인가. 이음새가 그대로면 다시 세지 않는다. 그대로인지는 점과 면의 수, 그리고 이음새 전체의 지문(crc)으로 안다: 장마다 그물을 새로 만드는 장면은 수가 우연히 같아도 이음새가 다르다"""
    k = (len(me.vertices), len(me.polygons), zlib.crc32(get(me.loops, 'vertex_index', len(me.loops), np.int32)))
    if key not in MESH or MESH[key][0] != k: me.calc_loop_triangles(); n = len(me.loop_triangles); t = get(me.loop_triangles, 'vertices', n * 3, np.int32).reshape(-1, 3); q = get(me.loop_triangles, 'polygon_index', n, np.int32); MESH[key] = (k, t, q, (~get(me.polygons, 'use_smooth', len(me.polygons), bool)[q]).astype(np.uint8))
    _, t, q, fl = MESH[key]; return t, get(me.polygons, 'material_index', len(me.polygons), np.int32)[q], fl, k
def spread(a, idx, n): r = np.zeros((n, *a.shape[1:]), np.float32); c = np.bincount(idx, minlength=n).astype(np.float32); np.add.at(r, idx, a); return r / np.maximum(c, 1).reshape(-1, *(1,) * (a.ndim - 1))
def attrs(me, nv, grow=None):
    """이름 -> 꼭짓점마다의 값. grow: 곡선의 점(이나 올)마다의 값을 관의 꼭짓점으로 옮긴다"""
    def f(name):
        a = me.attributes.get(name)
        if a is None: tell(f"'{name}' 값이 없어 0 으로 둔다"); return np.zeros(1, np.float32)
        n = len(a.data); T = a.data_type
        if T in ('FLOAT', 'INT', 'BOOLEAN'): v = get(a.data, 'value', n, dict(FLOAT=np.float32, INT=np.int32, BOOLEAN=bool)[T]).astype(np.float32)
        elif T in ('FLOAT_VECTOR', 'FLOAT_COLOR', 'BYTE_COLOR'): v = get(a.data, 'vector' if T == 'FLOAT_VECTOR' else 'color', n * (3 if T == 'FLOAT_VECTOR' else 4)).reshape(n, -1)[:, :3]
        else: no(f"꼭짓점 값 '{name}' ({T})")
        if grow is not None: return grow(v, a.domain)
        if a.domain == 'POINT': return v
        if a.domain == 'CORNER': return spread(v, get(me.loops, 'vertex_index', len(me.loops), np.int32), nv)
        no(f"꼭짓점 값 '{name}' ({a.domain})")
    return f
def tube(o):
    """K.tubes 의 곡선 -> 둥근 관. (점, 세모, 물감 칸, 납작, 열쇠, 값 읽기)"""
    h = o.data; n, m = len(h.points), len(h.curves); P = get(h.attributes['position'].data, 'vector', n * 3).reshape(-1, 3); r = get(h.attributes['radius'].data, 'value', n) if 'radius' in h.attributes else np.full(n, .01, np.float32); key = ('tube', o.name, n, m)
    if key not in MESH:
        L = get(h.curves, 'points_length', m, np.int32); s = 10 if n < 1500 else 7 if n < 12000 else 5; off = np.r_[0, np.cumsum(L)]; T = []; cv = np.repeat(np.arange(m), L)
        i = np.setdiff1d(np.arange(n), off[1:] - 1)[:, None] * s; j = np.arange(s)[None]; k = (j + 1) % s; T += [np.stack(np.broadcast_arrays(i + j, i + s + j, i + s + k), -1).reshape(-1, 3), np.stack(np.broadcast_arrays(i + j, i + s + k, i + k), -1).reshape(-1, 3)]
        a = off[:-1, None] * s; b = (off[1:, None] - 1) * s; c = n * s + np.arange(m)[:, None]; T += [np.stack(np.broadcast_arrays(c, a + k, a + j), -1).reshape(-1, 3), np.stack(np.broadcast_arrays(c + m, b + j, b + k), -1).reshape(-1, 3)]; t = np.concatenate(T).astype(np.int32); MESH[key] = (t, off, s, cv)
    t, off, s, cv = MESH[key]; a, b = off[:-1], off[1:] - 1; T = np.zeros_like(P); T[1:-1] = P[2:] - P[:-2]; T[a] = P[np.minimum(a + 1, b)] - P[a]; T[b] = P[b] - P[np.maximum(b - 1, a)]; T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    X = np.zeros_like(P); w = T[a]; x = np.cross(w, np.where(np.abs(w[:, 2:]) < .9, (0, 0, 1.), (1., 0, 0))); X[a] = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
    for q in range(1, int((b - a).max()) + 1): i = a[a + q <= b] + q; x = X[i - 1] - (X[i - 1] * T[i]).sum(1, keepdims=True) * T[i]; X[i] = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
    Yv = np.cross(T, X); th = np.arange(s) / s * 2 * np.pi; ring = np.cos(th)[None, :, None] * X[:, None] + np.sin(th)[None, :, None] * Yv[:, None]; v = (P[:, None] + ring * r[:, None, None]).reshape(-1, 3); v = np.concatenate([v, P[a] - T[a] * r[a, None] * .4, P[b] + T[b] * r[b, None] * .4]).astype(np.float32)
    grow = lambda x, dom: np.concatenate([np.repeat(x if dom == 'POINT' else x[cv], s, 0), x[a] if dom == 'POINT' else x, x[b] if dom == 'POINT' else x]); return v, t, np.zeros(len(t), np.int32), np.zeros(len(t), np.uint8), key, attrs(h, len(v), grow)
def surf(k, v, t):
    """물건마다 되비침을 낼 세모를 고르게 뽑아 둔다. 늘 같은 세모라 장마다 어른거리지 않는다"""
    k, sig = k; old = SURF.get(k)
    if not old or old[0] != sig: a = v[t]; A = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) * .5; c = np.cumsum(A); n = int(np.clip(math.ceil(c[-1] / (UNIT * size() ** 2)), 4, 900)); j, r = np.unique(np.searchsorted(c, (np.arange(n) + .5) * c[-1] / n).clip(0, len(t) - 1), return_counts=True); q = (j.astype(np.int32), (r * (c[-1] / n) / np.maximum(A[j], 1e-9)).astype(np.float32)); SURF[k] = (sig, q if c[-1] > 1e-4 * size() ** 2 else None)
    return SURF[k][1]
def gather():
    V, T, M, Fl, J, S, mats, mk, moff, vat, o0, t0, a0 = [], [], [], [], [], [], [], [], [], [], 0, 0, 0; dg = None
    for o in bpy.data.objects:
        if o.hide_render or o.type in ('LIGHT', 'CAMERA', 'EMPTY', 'SPEAKER') or not o.users_collection or all(c.hide_render for c in o.users_collection): continue
        if o.instance_type != 'NONE' or not o.visible_camera: no(f'물건 {o.name} (인스턴스이거나 카메라에 안 보임)')
        ev = None
        if o.type == 'CURVES': v, t, m, fl, k, at = tube(o)
        else:
            plain = o.type == 'MESH' and not o.data.shape_keys and all(x.type == 'SIMPLE_DEFORM' and x.angle == 0 for x in o.modifiers if x.show_render)
            if plain: me = o.data
            elif o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE'): dg = dg or bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
            else: no(f'물건 {o.name} ({o.type})')
            if me is None or not len(me.polygons):
                if ev: ev.to_mesh_clear()
                continue
            v = get(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3); t, m, fl, k = topo(me, me.name if plain else ('ev', o.name)); at = attrs(me, len(v))
        w = np.array(o.matrix_world, np.float32); co = v; v = v @ w[:3, :3].T + w[:3, 3]; sl = [x.material for x in o.material_slots] or [None]; base = len(mats); q = surf((o.name, k), v, t)
        for x in sl:
            r = Paint(x, at, lambda: co).row(); mats.append(r[0]); mk.append(int(r[:, 9].max() > .004))
            if len(r) == 1: moff.append(UNI)
            else: vat.append(r); moff.append(a0 - o0); a0 += len(r)
        if ev: ev.to_mesh_clear()
        V.append(v); T.append(t + o0 if np.linalg.det(w[:3, :3]) >= 0 else t[:, ::-1] + o0); M.append(np.clip(m, 0, len(sl) - 1) + base); Fl.append(fl); o0 += len(v)
        if q: J.append(q[0] + t0); S.append(q[1])
        t0 += len(t)
    if not V: V, T, M, Fl = [np.zeros((3, 3))], [np.zeros((0, 3))], [np.zeros(0)], [np.zeros(0)]; mats, mk, moff = [np.zeros(16)], [0], [UNI]
    G = lambda x, d, e=(0,): np.ascontiguousarray(np.concatenate(x) if x else np.zeros(e), d); return G(V, np.float32), G(T, np.int32), G(M, np.int32), G(Fl, np.uint8), np.array(mats, np.float32), np.array(mk, np.int32), np.array(moff, np.int32), G(vat, np.float32, (1, 16)), G(J, np.int32), G(S, np.float32)
def lights(cen):
    L, on, how = [], [], []
    for o in bpy.data.objects:
        if o.type != 'LIGHT' or o.hide_render or not o.users_collection or o.data.energy <= 0: continue
        d = o.data; m = np.array(o.matrix_world); u = lambda i: m[:3, i] / max(np.linalg.norm(m[:3, i]), 1e-9); a = np.zeros((), LD); a['P'] = m[:3, 3]; a['U'], a['V'], a['D'] = u(0), u(1), -u(2); c = np.array(d.color) * d.energy; r2 = max(((m[:3, 3] - cen) ** 2).sum(), (.3 * size()) ** 2)
        if d.type == 'AREA': a['size'] = d.size; a['L'] = c * .25; a['kind'] = 0; a['V'] = a['V'] * (d.size_y / max(d.size, 1e-6) if d.shape in ('RECTANGLE', 'ELLIPSE') else 1); how.append(a['L'].max() / r2)
        elif d.type == 'POINT': a['size'] = d.shadow_soft_size * 2; a['L'] = c / (4 * math.pi); a['kind'] = 1; how.append(a['L'].max() / r2)
        elif d.type == 'SUN': a['size'] = 2 * math.tan(min(d.angle, 2.) / 2); a['L'] = c; a['kind'] = 2; how.append(a['L'].max())
        else: no(f'빛 {o.name} ({d.type})')
        L.append(a); on.append(d.use_shadow)
    if L: how = np.array(how); L = np.array(L, LD); L['shadow'] = np.array(on) & (how > np.where(L['kind'] == 1, .08, .03) * how.max()); return L
    return np.zeros(0, LD)
def shoot(**k):
    try: return _shoot()
    except SystemExit: raise
    except Exception as e: import traceback; raise SystemExit(f'빠른 그리개가 넘어짐: {type(e).__name__} {e} ({traceback.extract_tb(e.__traceback__)[-1].lineno}째 줄)')
def _shoot():
    s = bpy.context.scene; W, H = s.render.resolution_x, s.render.resolution_y; cam = s.camera; d = cam.data; m = np.array(cam.matrix_world)
    if d.type != 'PERSP' or d.dof.use_dof: no('카메라(초점 흐림이나 나란한 눈)')
    fw = max(W, H) if d.sensor_fit == 'AUTO' else W; q = np.r_[m[:3, :3].ravel(), m[:3, 3], d.lens / d.sensor_width * fw].astype(np.float32); v, t, tm, fl, mats, mk, moff, vat, sj, sw = gather(); L = lights(np.median(v, 0)); rgb, a, z = np.empty((H, W, 3), np.float32), np.empty((H, W), np.float32), np.empty((H, W), np.float32); P = lambda x, y=fp: x.ctypes.data_as(y); opt = np.array([BOUNCE, size(), LIMIT, -d.shift_x * fw, d.shift_y * fw], np.float32)
    C.render3(len(v), P(v), len(t), P(t, ip), P(tm, ip), P(fl, up), P(mats), P(mk, ip), P(moff, ip), P(vat), P(q), W, H, len(L), L.ctypes.data_as(ctypes.c_void_p), len(sj), P(sj, ip), P(sw), P(opt), P(rgb), P(a), P(z)); return dict(rgb=rgb, a=a, z=z)
