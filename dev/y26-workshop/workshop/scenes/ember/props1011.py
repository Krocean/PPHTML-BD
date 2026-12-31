"""props1011: 10·11장 불씨 장면이 함께 쓰는 소품 (둥근 상자, 돌린 그릇, 종이 떼, 만화의 충격선)"""
import sys, math; sys.path[:0] = [q for q in ('/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets') if q not in sys.path]
import numpy as np, bpy, k26 as K
from mathutils import Matrix
import play as _P
_shape = K.shape
def _s(*a, **k):
    """모양 도형을 곡선이 아니라 그물로(빠른 그리개는 그물만 안다). 쓰는 법과 놓이는 꼴은 같다"""
    o = _shape(*a, **k); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n = bpy.data.objects.new(o.name, me); K.link(n); n.rotation_euler, n.location = o.rotation_euler, o.location; ms = [m for m in o.data.materials]; bpy.data.objects.remove(o)
    if not len(me.materials): [me.materials.append(m) for m in ms]
    return n
K.shape = _s
_write = _P.write
def _w(*a, **k):
    """완성 그림: 표본 6에 앞 장의 짜임을 이어 쓴다(그림 차이 0.002, 시간 40% 줄어듦)"""
    if '--full' in sys.argv: q = bpy.context.scene; q.cycles.samples = 6; q.render.use_persistent_data = True
    return _write(*a, **k)
_P.write = _w
rad = math.radians
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def nrm(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def put(o, at=(0, 0, 0), R=None, s=1.):
    """물건을 놓는다: 자리, 돌림(3x3), 크기(수 하나 또는 셋)"""
    m = np.eye(4); m[:3, :3] = (np.eye(3) if R is None else np.asarray(R, float)) * np.broadcast_to(np.asarray(s, float), 3)[None]; m[:3, 3] = at; o.matrix_world = Matrix(m.tolist()); return o
def show(objs, on=True):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o.hide_render = not on
def bake(o):
    """덧붙인 꼴(두께 따위)을 그물에 굽는다"""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; return o
def paints(o, mats, idx):
    """면마다 다른 물감"""
    me = o.data; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', np.asarray(idx, np.int32)); me.update(); return o
def empty(name): e = bpy.data.objects.new(name, None); K.link(e); return e
def rbox(name, half, r, mat, loc=(0, 0, 0), parent=None):
    """모서리가 둥근 상자"""
    V, F, o = [], [], 0; h = np.array(half, float); r = min(r, h.min() * .98); q = [np.unique(np.r_[-a, -a + .3 * r, -a + .65 * r, -a + r, a - r, a - .65 * r, a - .3 * r, a]) for a in h]
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3; u, v = np.meshgrid(q[i], q[j], indexing='ij'); m, n = u.shape; f = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel()
        for g in (1, -1): p = np.zeros((m * n, 3)); p[:, i] = u.ravel(); p[:, j] = v.ravel(); p[:, k] = g * h[k]; c = np.clip(p, -(h - r), h - r); d = p - c; p = c + r * d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); V.append(p); w = np.stack([f, f + n, f + n + 1, f + 1], 1) + o; F.append(w if g > 0 else w[:, ::-1]); o += m * n
    b = K.mesh(name, np.concatenate(V), np.concatenate(F), mat); b.location = loc; b.parent = parent; return b
def lathe(name, prof, mat, axis='z', n=40, loc=(0, 0, 0), parent=None):
    """(반지름, 높이) 를 돌린 것"""
    r, z = np.array(prof, float).T; t = np.arange(n) / n * 2 * np.pi; V = np.stack([r[:, None] * np.cos(t), r[:, None] * np.sin(t), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3); V = V[:, [0, 2, 1]] if axis == 'y' else V; i = (np.arange(len(r) - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(len(r) - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); o = K.mesh(name, V, np.stack([i, j, j + n, i + n], 1), mat); o.location = loc; o.parent = parent; return o
def tube(name, P, r, mat, n=10, parent=None):
    """꺾은선을 따라가는 둥근 줄. 점 수가 같으면 K.move(o, tube_v(P, r, n)) 로 움직인다"""
    P = np.asarray(P, float); m = len(P); i = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); o = K.mesh(name, tube_v(P, r, n), np.stack([i, j, j + n, i + n], 1), mat); o.parent = parent; return o
def tube_v(P, r, n=10):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.array([0, 0, 1.]) if abs(T[0, 2]) < .8 else np.array([1., 0, 0]); X = np.cross(T, u); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(T, X); a = np.arange(n) / n * 2 * np.pi; r = np.broadcast_to(np.asarray(r, float), len(P))[:, None, None]; return (P[:, None] + r * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None])).reshape(-1, 3)
class Paper:
    """날리는 종이 떼: 한 그물. go(p (n,3), R (n,3,3), s (n,)) 로 한꺼번에 놓는다"""
    def __init__(s, n, w, h, mat, bend=.10, name='paper'):
        u, v = np.meshgrid(np.linspace(-1, 1, 4), np.linspace(-1, 1, 5)); s.q = np.stack([u.ravel() * w / 2, v.ravel() * h / 2, bend * h * (v.ravel() ** 2 - .3) + bend * .4 * w * u.ravel() ** 2], 1); s.n = n; m = len(s.q); f = np.array([[r * 4 + c, r * 4 + c + 1, r * 4 + c + 5, r * 4 + c + 4] for r in range(4) for c in range(3)]); s.o = K.mesh(name, np.tile(s.q, (n, 1)) - (0, 0, 50), (f[None] + np.arange(n)[:, None, None] * m).reshape(-1, 4), mat)
    def go(s, p, R, k=1.): K.move(s.o, (np.einsum('nij,mj->nmi', R, s.q) * np.broadcast_to(np.asarray(k, float), s.n)[:, None, None] + p[:, None]).reshape(-1, 3))
def spin(ax, a):
    """축(n,3) 둘레로 a(n) rad 도는 행렬들"""
    ax = ax / np.linalg.norm(ax, axis=1, keepdims=True); c, s = np.cos(a), np.sin(a); x, y, z = ax.T; o = 1 - c; return np.stack([np.stack([c + x * x * o, x * y * o - z * s, x * z * o + y * s], 1), np.stack([y * x * o + z * s, c + y * y * o, y * z * o - x * s], 1), np.stack([z * x * o - y * s, z * y * o + x * s, c + z * z * o], 1)], 1)
class Bang:
    """만화의 충격선: 가운데에서 뻗는 짧은 쐐기들. go(at, r0, r1, 굵기)"""
    def __init__(s, n, mat, seed=1, name='bang'): rg = np.random.default_rng(seed); s.a = np.arange(n) / n * 2 * np.pi + rg.normal(0, .10, n); s.l = rg.uniform(.65, 1.25, n); s.n = n; s.o = K.mesh(name, np.zeros((n * 3, 3)) - (0, 0, 50), np.arange(n * 3).reshape(-1, 3), mat, smooth=False)
    def go(s, at, r0, r1, w, sx=1., sz=1.):
        c, q = np.cos(s.a) * sx, np.sin(s.a) * sz; at = np.asarray(at, float); d = np.stack([c, 0 * c, q], 1); t = np.stack([-q, 0 * c, c], 1); V = np.stack([at + d * r0 - t * w, at + d * r0 + t * w, at + d * (r0 + (r1 - r0) * s.l)[:, None]], 1); K.move(s.o, V.reshape(-1, 3))
    def off(s): K.move(s.o, np.zeros((s.n * 3, 3)) - (0, 0, 50))
class Many:
    """같은 물건 여러 개를 한 그물로: go(p (n,3), R (n,3,3), k) 로 한꺼번에 놓는다. o = 본보기 물건(지워진다)"""
    def __init__(s, n, o, name='many'):
        me = o.data; q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', q); s.q = q.reshape(-1, 3).astype(float); f = np.array([list(p.vertices) for p in me.polygons]); s.n = n; m = len(s.q); mat = me.materials[0]; bpy.data.objects.remove(o)
        s.o = K.mesh(name, np.tile(s.q, (n, 1)) + np.repeat(np.arange(n)[:, None] * [0, 0, 1.], m, 0) - (0, 0, 90), (f[None] + np.arange(n)[:, None, None] * m).reshape(-1, f.shape[1]), mat)
    def go(s, p, R, k=1.): K.move(s.o, (np.einsum('nij,mj->nmi', np.asarray(R, float), s.q) * np.broadcast_to(np.asarray(k, float), s.n)[:, None, None] + np.asarray(p, float)[:, None]).reshape(-1, 3))
