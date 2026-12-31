"""strands: 1월 과자의 가는 올(머리카락 곡선)을 같은 모양의 가는 관 그물로 바꾼다. 곡선으로 두면 그리는 시간의 아홉에 여덟이 올을 찾는 데 든다(잰 값: 가까이에서 79 CPU초 가운데 72).
    import strands; strands.meshes(S)      영화를 그릴 때만 쓴다. 판(film/p02.png)은 곡선으로 그렸고, 같은 자리 같은 굵기 같은 빛깔이다"""
import bpy, numpy as np, k26 as K
def _fine(P):
    """점 사이마다 하나씩 더(Catmull-Rom)"""
    Q = np.concatenate([P[:, :1], P, P[:, -1:]], 1); m = (-Q[:, :-3] + 9 * Q[:, 1:-2] + 9 * Q[:, 2:-1] - Q[:, 3:]) / 16; o = np.empty((len(P), P.shape[1] * 2 - 1, *P.shape[2:]), P.dtype); o[:, 0::2] = P; o[:, 1::2] = m; return o
def _lin(a): o = np.empty((len(a), a.shape[1] * 2 - 1), a.dtype); o[:, 0::2] = a; o[:, 1::2] = (a[:, 1:] + a[:, :-1]) / 2; return o
def tube(P, r, sides):
    """(n,k,3), (n,k) -> 점, 네모. 양 끝은 한 점으로 오므려 막는다"""
    n, k = P.shape[:2]; T = np.gradient(P, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); a = np.where(np.abs(T[:, :1, 2:]) < .9, np.array([0, 0, 1.], 'f4'), np.array([1., 0, 0], 'f4')); N = np.empty_like(P); q = np.cross(T[:, 0], a[:, 0])
    for i in range(k): q = q - (q * T[:, i]).sum(1, keepdims=True) * T[:, i]; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); N[:, i] = q
    B = np.cross(T, N); w = np.arange(sides) * 2 * np.pi / sides; P, N, B = (np.concatenate([q[:, :1], q, q[:, -1:]], 1) for q in (P, N, B)); r = np.concatenate([0 * r[:, :1], r, 0 * r[:, -1:]], 1); k += 2
    V = P[:, :, None] + r[:, :, None, None] * (np.cos(w)[:, None].astype('f4') * N[:, :, None] + np.sin(w)[:, None].astype('f4') * B[:, :, None])
    s = np.arange(sides); e = (s + 1) % sides; b = (np.arange(n)[:, None, None] * k + np.arange(k - 1)[None, :, None]) * sides; F = np.stack([b + s, b + e, b + sides + e, b + sides + s], -1).reshape(-1, 4); return V.reshape(-1, 3).astype('f4'), F.astype('i4')
def _hash(i):
    """Cycles 가 곡선 하나하나에 주는 난수(HairInfo Random): hash_uint2_to_float(i, 0)"""
    M = 0xffffffff; i = i.astype('u8'); a = (i + 0xdeadbeef + 8 + 13) & M; b = c = np.full_like(a, (0xdeadbeef + 8 + 13) & M); rot = lambda x, k: ((x << np.uint64(k)) | (x >> np.uint64(32 - k))) & M
    c = c ^ b; c = (c - rot(b, 14)) & M; a = a ^ c; a = (a - rot(c, 11)) & M; b = b ^ a; b = (b - rot(a, 25)) & M; c = c ^ b; c = (c - rot(b, 16)) & M; a = a ^ c; a = (a - rot(c, 4)) & M; b = b ^ a; b = (b - rot(a, 14)) & M; c = c ^ b; c = (c - rot(b, 24)) & M; return (c / M).astype('f4')
def _mat(m, seen={}):
    """HairInfo 의 난수를 그물의 값 'rd' 로 바꾼 재질"""
    if m is None: return None
    if m.name not in seen:
        q = m.copy(); t = q.node_tree
        for h in [n for n in t.nodes if n.type == 'HAIR_INFO']:
            a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rd'
            for l in [l for l in t.links if l.from_node == h and l.from_socket.name == 'Random']: t.links.new(a.outputs['Fac'], l.to_socket)
        seen[m.name] = q
    return seen[m.name]
def meshes(S, sides=5, fine=('threads', 'strands')):
    done = {}; swap = {}; H = [o for o in bpy.context.scene.objects if o.type == 'CURVES']
    for o in H:
        d = o.data
        if d.name not in done:
            n = len(d.curves); N = len(d.points); k = N // n; P = np.empty(N * 3, 'f4'); d.attributes['position'].data.foreach_get('vector', P); P = P.reshape(n, k, 3); r = np.empty(N, 'f4'); d.attributes['radius'].data.foreach_get('value', r); r = r.reshape(n, k); A = {}
            for q in d.attributes:
                if q.data_type != 'FLOAT' or q.name == 'radius' or q.name.startswith('.'): continue
                v = np.empty(len(q.data), 'f4'); q.data.foreach_get('value', v); A[q.name] = v.reshape(n, k) if q.domain == 'POINT' else np.repeat(v[:, None], k, 1)
            A['rd'] = np.repeat(_hash(np.arange(n))[:, None], k, 1); s = sides if d.name in fine else 4
            if d.name in fine: P, r = _fine(P), _lin(r); A = {x: _lin(v) for x, v in A.items()}
            V, F = tube(P, r, s); A = {x: np.repeat(np.concatenate([v[:, :1], v, v[:, -1:]], 1)[:, :, None], s, 2).ravel() for x, v in A.items()}; q = K.mesh(d.name + '.tube', V, F, _mat(o.material_slots[0].material if o.material_slots else None), smooth=True, attrs=A); done[d.name] = q.data; print(f'  올 {d.name}: {n} 가닥 → 네모 {len(F):,}', flush=True); first = q
        else: first = bpy.data.objects.new(o.name + '.tube', done[d.name]); K.link(first)
        for g in bpy.data.collections:                                   # 이 과자만 비추는 빛(p02.linked)의 모둠에도 같이 넣는다
            if o.name in g.objects and first.name not in g.objects: g.objects.link(first)
        first.parent = o.parent; first.matrix_parent_inverse = o.matrix_parent_inverse.copy(); first.matrix_local = o.matrix_local.copy(); first.hide_render = bool(o.hide_render); swap[o] = first
    def put(x):
        if isinstance(x, list): return [put(q) for q in x]
        if isinstance(x, tuple): return tuple(put(q) for q in x)
        return swap.get(x, x) if isinstance(x, bpy.types.Object) else x
    for k_ in list(S):
        if isinstance(S[k_], (list, tuple, bpy.types.Object)): S[k_] = put(S[k_])
    for o in H: bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
