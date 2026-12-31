"""6, 7장의 불씨 그림이 같이 쓰는 것: 자세 섞기, 굽이치는 관 다발, 축구공, 수건"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np, bpy
E = P.ease; lerp = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def back(u, k=1.6): u = float(np.clip(u, 0, 1)); return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2                           # 살짝 넘쳤다가 돌아온다
def mixq(a, b, u):
    """몸짓 값 두 벌을 u(0..1)로 섞는다. 없는 값은 편히 선 자세"""
    q = {}
    for n in set(a) | set(b):
        x, y = a.get(n, A.REST.get(n)), b.get(n, A.REST.get(n))
        if x is None or y is None or isinstance(x, str) or isinstance(y, str): q[n] = x if (u < .5 and x is not None) or y is None else y; continue
        r = lerp(x, y, u); q[n] = float(r) if r.ndim == 0 else tuple(r)
    return q
def put(a, at, face, q, **k): return a.pose(at=at, face=face, **{**q, **k})
class Lines:
    """같은 점 수의 굽은 줄 여러 개를 한 그물로. set((줄, 점, 3) [, 굵기]) 로 움직인다"""
    def __init__(s, name, n, m, mat, r=.016, k=5):
        s.n, s.m, s.k, s.r = n, m, k, r; i = np.arange(m - 1)[:, None] * k + np.arange(k); j = np.arange(m - 1)[:, None] * k + (np.arange(k) + 1) % k; F = np.stack([i, i + k, j + k, j], -1).reshape(-1, 4); F = (F[None] + (np.arange(n) * m * k)[:, None, None]).reshape(-1, 4); s.o = K.mesh(name, np.random.default_rng(1).normal(size=(n * m * k, 3)), F, mat)
    def set(s, L, r=None):
        L = np.asarray(L, float); T = np.gradient(L, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; ref = np.where(np.abs(T[..., 1:2]) < .9, [[[0, 1., 0]]], [[[1., 0, 0]]]); X = np.cross(T, ref); X /= np.linalg.norm(X, axis=2, keepdims=True) + 1e-9; Y = np.cross(T, X); a = np.arange(s.k) / s.k * 2 * np.pi; r = np.broadcast_to(np.asarray(s.r if r is None else r, float), L.shape[:2])[..., None, None]; V = L[:, :, None] + r * (np.cos(a)[None, None, :, None] * X[:, :, None] + np.sin(a)[None, None, :, None] * Y[:, :, None]); K.move(s.o, V.reshape(-1, 3).astype(np.float32))
def painted(name, V, F, c, rough=.5, glow=.05):
    """점마다 다른 색 → 면마다 물감 한 가지(빠른 그리개가 알아듣는다). 가장 많이 쓰인 색 넷까지"""
    c = np.asarray(c, np.float32); u, n = np.unique(np.round(c, 3), axis=0, return_counts=True); u = u[np.argsort(-n)[:4]] if len(u) < 9 else np.stack([c[c.sum(1).argmax()], c[c.sum(1).argmin()]]); o = K.mesh(name, V, F, P.clay(name + '0', tuple(u[0]), rough, glow)); me = o.data; [me.materials.append(P.clay(f'{name}{k}', tuple(q), rough, glow)) for k, q in enumerate(u) if k]; k = len(me.polygons); s = np.empty(k, np.int32); v = np.empty(len(me.loops), np.int32); me.polygons.foreach_get('loop_start', s); me.loops.foreach_get('vertex_index', v); m = np.add.reduceat(c[v], s, axis=0) / np.diff(np.r_[s, len(v)])[:, None]; me.polygons.foreach_set('material_index', np.linalg.norm(m[:, None] - u[None], axis=2).argmin(1).astype(np.int32)); me.update(); return o
def football(name='fb', r=.17, white=(1., .98, .94), black=(.03, .035, .06)):
    V, F = A.ball((0, 0, 0), 1., 96, 73); V /= np.linalg.norm(V, axis=1, keepdims=True); p = (1 + 5 ** .5) / 2; I = np.array([(0, a, b * p) for a in (-1, 1) for b in (-1, 1)]); I = np.concatenate([I, I[:, [2, 0, 1]], I[:, [1, 2, 0]]]) / math.sqrt(1 + p * p); d = (V @ I.T).max(1); k = np.clip((d - .925) / .02, 0, 1)[:, None]; return painted(name, V * r, F, np.array(white) * (1 - k) + np.array(black) * k, .35, .10)
class Towel:
    """머리에 얹은 물수건 ↔ 날아가는 천"""
    def __init__(s, name='towel', col=(1., 1., 1.), nu=13, nv=17):
        s.nu, s.nv = nu, nv; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); s.u, s.v = u, v; i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); q = (i * nv + j).ravel(); F = np.stack([q, q + nv, q + nv + 1, q + 1], 1); n = nu * nv; st = np.abs(v - .12) < .035; st |= np.abs(v - .88) < .035; c = np.where(st.ravel()[:, None], (.25, .55, 1.), col); s.o = painted(name, np.random.default_rng(2).normal(size=(2 * n, 3)), np.concatenate([F, F[:, ::-1] + n, s.side(nu, nv, n)]), np.concatenate([c, c]), .7, .18)
    @staticmethod
    def side(nu, nv, n): b = np.concatenate([np.arange(nv), (np.arange(1, nu)) * nv + nv - 1, (nu - 1) * nv + np.arange(nv - 2, -1, -1), np.arange(nu - 2, -1, -1) * nv]); return np.stack([b[:-1], b[1:], b[1:] + n, b[:-1] + n], 1)
    def on(s, a):
        """머리에 얹혔을 때의 점들(월드)"""
        e, h = a.e, a.h; w = math.radians(38) + s.v * math.radians(74); x = s.u * .083; rr = .1065 + .0035 * np.cos(s.u * 5 + s.v * 3); y = np.cos(w) * rr * 1.02; z = .070 + np.sin(w) * rr; z = z - .026 * np.abs(s.u) ** 2.4; q = np.stack([x * (1 + .03 * np.sin(s.v * 7)), y, z], -1) * e; return a.p[4] + (q @ a.R[4].T) * h, q              # 네 겹으로 접은 네모난 수건이 이마 위에 얹혔다
    def flat(s, t, size=(.30, .46)): x = s.u * size[0] / 2; y = (s.v - .5) * size[1]; z = .045 * np.sin(s.v * 7 - t * 17) * (.4 + s.v) + .025 * np.sin(s.u * 3 + t * 13); return np.stack([x, y, z], -1)
    def set(s, W, th=.009):
        W = np.asarray(W, float); a = np.gradient(W, axis=0); b = np.gradient(W, axis=1); n = np.cross(a, b); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; K.move(s.o, np.concatenate([(W + n * th).reshape(-1, 3), (W - n * th).reshape(-1, 3)]).astype(np.float32))
def steam(L, base, t, k=1., h=.42, seed=0, up=(0, 0, 1.)):
    """머리에서 오르는 김: 굽이치며 오르는 줄. L: Lines(n, m)"""
    g = np.random.default_rng(seed); n, m = L.n, L.m; u = np.linspace(0, 1, m); P3, R3 = [], []
    for i in range(n): ph = g.uniform(0, 6); x0 = (i - (n - 1) / 2) * .085; c = (t * .9 + i / n) % 1.; y = u * h * (.75 + .25 * math.sin(i * 2.1)); w = .035 * np.sin(u * 7.5 - t * 7 + ph) * (.3 + u); P3.append(np.stack([base[0] + x0 + w + .05 * u * (i - (n - 1) / 2), base[1] + 0 * u + .02 * np.cos(ph), base[2] + y], 1)); R3.append((.006 + .026 * np.sin(np.pi * u) ** .7 * (.72 + .28 * np.sin(u * 9 - t * 9 + ph))) * k + 1e-4)
    P3 = np.array(P3); L.set(P3 if k > .04 else P3 - [0, 0, 60.], np.array(R3))                     # 다 가시면 화면 밖에 둔다(가는 점이 남지 않게)
def waves(name, y, z, amp, n, col, x0=4.6, glow=.06):
    """무대 그림 같은 물결 한 줄(굵은 띠). location.x 로 좌우로 흔든다"""
    x = np.linspace(-x0, x0, 260); top = z + amp * (np.abs(np.sin(x * n)) ** .75); r = .06; V = np.concatenate([np.stack([x, 0 * x + y - r, top], 1), np.stack([x, 0 * x + y + r, top], 1), np.stack([x, 0 * x + y - r, top - .11], 1), np.stack([x, 0 * x + y + r, top - .11], 1)]); m = len(x); i = np.arange(m - 1); q = lambda a, b: np.stack([a * m + i, a * m + i + 1, b * m + i + 1, b * m + i], 1); return K.mesh(name, V, np.concatenate([q(0, 1), q(2, 0), q(1, 3), q(3, 2)]), P.clay(name, col, .5, glow))
def slab(name, c, s, col, glow=0., bevel=.02, rough=.5):
    """모서리를 조금 깎은 상자. c 가운데, s 크기"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = s; o.location = c; bpy.ops.object.transform_apply(location=False, scale=True); m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3; bpy.ops.object.modifier_apply(modifier='b'); o.data.materials.append(P.clay(name, col, rough, glow)); return o
def emit(o, k): o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = float(k)
