"""아끼기: 한 번 퍼진 빛이 두 번째로 닿는 자리에서는 무거운 무늬를 셈하지 않고 그 재질의 평균 색만 쓴다. 카메라와 거울이 보는 자리는 그대로다.
use(pose_ready=True): 지금 놓인 장면을 작게 한 번 그려 재질마다의 평균 색을 재고, 마디가 min_nodes 개를 넘는 재질에 '퍼진 빛이면 평균 색' 갈림을 넣는다."""
import bpy, numpy as np, k26 as K
def _heavy(m, lim):
    if not m or not m.node_tree: return False
    w = {'ShaderNodeTexNoise': 1, 'ShaderNodeTexVoronoi': 1, 'ShaderNodeTexWave': 1, 'ShaderNodeTexMusgrave': 1, 'ShaderNodeBump': 2}; return sum(w.get(q.bl_idname, 0) for q in m.node_tree.nodes) >= lim
def _albedo(M, w=480, spp=3):
    s = K.SC(); v = bpy.context.view_layer; r = s.render; c = s.cycles; old = (r.resolution_x, r.resolution_y, c.samples, c.use_denoising, c.max_bounces, c.use_adaptive_sampling, v.use_pass_diffuse_color, v.use_pass_material_index); idx = [(m, m.pass_index) for m in M]
    for i, m in enumerate(M): m.pass_index = i + 1
    v.use_pass_diffuse_color = True; v.use_pass_material_index = True; c.use_denoising = False; c.max_bounces = 0; c.use_adaptive_sampling = False
    try:
        import OpenEXR, os; f = os.path.join(K.TMP, f'thrift-{os.getpid()}.exr'); r.resolution_x, r.resolution_y, c.samples = w, w * 9 // 16, spp; r.filepath = f; bpy.ops.render.render(write_still=True); f = f if os.path.exists(f) else f + '.exr'; ch = {}; [ch.update(q.channels) for q in OpenEXR.File(f, separate_channels=True).parts]; g = lambda e: next(np.array(ch[n].pixels, np.float32) for n in ch if n.endswith(e)); I = g('Material Index.X') if any(n.endswith('Material Index.X') for n in ch) else next(np.array(ch[n].pixels, np.float32) for n in ch if 'Index' in n or 'IndexMA' in n)
        C = np.stack([next(np.array(ch[n].pixels, np.float32) for n in ch if ('Diffuse Color' in n or 'DiffCol' in n) and n.endswith('.' + x)) for x in 'RGB'], -1); os.remove(f)
    finally:
        r.resolution_x, r.resolution_y, c.samples, c.use_denoising, c.max_bounces, c.use_adaptive_sampling, v.use_pass_diffuse_color, v.use_pass_material_index = old
        for m, i in idx: m.pass_index = i
    o = {}
    for i, m in enumerate(M):
        k = np.abs(I - (i + 1)) < .02
        if k.sum() > 40: o[m] = C[k].mean(0)
    return o
def use(lim=4, say=True, skip=()):
    M = [m for m in bpy.data.materials if m.users and _heavy(m, lim) and m.name not in skip and not m.get('thrift')]; A = _albedo(M); done = []
    for m in M:
        t = m.node_tree; out = next((q for q in t.nodes if q.bl_idname == 'ShaderNodeOutputMaterial' and q.inputs['Surface'].links), None)
        if m not in A or out is None: continue
        if any(q.bl_idname == 'ShaderNodeEmission' or (q.bl_idname == 'ShaderNodeBsdfPrincipled' and (q.inputs['Emission Strength'].links or q.inputs['Emission Strength'].default_value > 0) and (q.inputs['Emission Color'].links or max(q.inputs['Emission Color'].default_value[:3]) > 0)) for q in t.nodes): continue   # 빛나는 것은 그대로
        l = out.inputs['Surface'].links[0]; src = l.from_socket; lp = t.nodes.new('ShaderNodeLightPath'); d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (*[float(x) for x in np.clip(A[m], 0, 1)], 1); x = t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Diffuse Ray'], x.inputs[0]); t.links.new(src, x.inputs[1]); t.links.new(d.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], out.inputs['Surface']); m['thrift'] = 1; done.append((m.name, tuple(round(float(v), 3) for v in A[m])))
    if say: print('  아끼기:', done, flush=True)
    return done

def _tube(P, r, sides, grow):
    """선 (n,k,3), 굵기 (n,k) -> 각진 대롱의 점과 면. 올마다 틀이 비틀리지 않게 한 방향을 끌고 간다"""
    n, k = P.shape[:2]; d = np.gradient(P, axis=1); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-12); a = np.where(np.abs(d[:, 0, 2:3]) < .9, np.array([[0, 0, 1.]]), np.array([[1., 0, 0]])); U = np.empty_like(P); u = np.cross(d[:, 0], a)
    for i in range(k): u = u - (u * d[:, i]).sum(1, keepdims=True) * d[:, i]; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12); U[:, i] = u
    V = np.cross(d, U); t = np.arange(sides) / sides * 2 * np.pi; Q = P[:, :, None] + (r * grow)[:, :, None, None] * (np.cos(t)[None, None, :, None] * U[:, :, None] + np.sin(t)[None, None, :, None] * V[:, :, None]); b = (np.arange(n)[:, None, None] * k + np.arange(k - 1)[None, :, None]) * sides; j = np.arange(sides)[None, None]; j2 = (j + 1) % sides
    return Q.reshape(-1, 3).astype(np.float32), np.stack([b + j, b + j2, b + sides + j2, b + sides + j], -1).reshape(-1, 4).astype(np.int32)
def tubes(match, sides=3, grow=None, say=True):
    """머리카락 꼴(CURVES)로 그리던 올을 같은 굵기의 그물 대롱으로 바꾼다: 뭉친 올에서 빛이 길을 찾는 셈이 몇 배 빠르다. match(o) 가 참인 것만. 재질의 HairInfo Random 은 올마다의 속성 rnd 로"""
    grow = grow or {3: 1.21, 4: 1.11, 5: 1.07, 6: 1.05}[sides]; made, done, mats = {}, [], set()
    for o in [o for o in K.SC().objects if o.type == 'CURVES' and match(o)]:
        c = o.data
        if c.name not in made:
            n = np.empty(len(c.curves), np.int32); c.curves.foreach_get('points_length', n); k = int(n[0]); assert (n == k).all(), '올마다 점 수가 다르다'
            P = np.empty(len(c.points) * 3, np.float32); c.attributes['position'].data.foreach_get('vector', P); P = P.reshape(-1, k, 3); r = np.empty(len(c.points), np.float32); c.attributes['radius'].data.foreach_get('value', r); V, F = _tube(P, r.reshape(-1, k), sides, grow); at = {'rnd': np.repeat(np.random.default_rng(3).random(len(P)), k * sides)}
            for a in c.attributes:
                if a.data_type != 'FLOAT' or a.name == 'radius': continue
                q = np.empty(len(a.data), np.float32); a.data.foreach_get('value', q); at[a.name] = np.repeat(q, sides) if a.domain == 'POINT' else np.repeat(q, k * sides)
            m = c.materials[0]; w = K.mesh(c.name + '.tube', V, F, m, smooth=True, attrs=at); made[c.name] = w.data; bpy.data.objects.remove(w); mats.add(m)
        w = bpy.data.objects.new(o.name + '.tube', made[c.name]); [g.objects.link(w) for g in o.users_collection] or K.link(w); w.parent = o.parent; w.matrix_parent_inverse = o.matrix_parent_inverse; w.matrix_basis = o.matrix_basis; w.hide_render = bool(o.hide_render); [setattr(w, p, getattr(o, p)) for p in ('visible_camera', 'visible_shadow', 'visible_diffuse', 'visible_glossy')]; o.hide_render = True; done.append(o.name)
    for m in mats:
        t = m.node_tree
        for h in [q for q in t.nodes if q.bl_idname == 'ShaderNodeHairInfo']:
            for l in list(h.outputs['Random'].links): a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rnd'; to = l.to_socket; t.links.remove(l); t.links.new(a.outputs['Fac'], to)
    if say: print('  올을 그물로:', done, sum(len(q.polygons) for q in made.values()), '면', flush=True)
    return done
