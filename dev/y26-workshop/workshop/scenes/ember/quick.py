"""quick.py <장면 파일> [초 ...] : 그리지 않고(Cycles 없이) 자세만 재빨리 본다 -> look/<c06|c07>-quick.jpg. 초를 안 주면 처음부터 끝까지 24 장"""
import sys, os, runpy, time, math; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/ember']
import numpy as np, numba as nb, cv2, bpy, play as P, k26 as K
@nb.njit(cache=True, fastmath=True)
def raster(p, z, c, zb, im):
    h, w = zb.shape
    for i in range(len(p)):
        x0, y0, x1, y1, x2, y2 = p[i, 0, 0], p[i, 0, 1], p[i, 1, 0], p[i, 1, 1], p[i, 2, 0], p[i, 2, 1]; z0, z1, z2 = z[i, 0], z[i, 1], z[i, 2]
        if min(z0, z1, z2) < .05: continue
        d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(math.floor(min(y0, y1, y2)))), min(h - 1, int(math.ceil(max(y0, y1, y2)))) + 1):
            for x in range(max(0, int(math.floor(min(x0, x1, x2)))), min(w - 1, int(math.ceil(max(x0, x1, x2)))) + 1):
                a = ((x + .5 - x0) * (y2 - y0) - (x2 - x0) * (y + .5 - y0)) / d; b = ((x1 - x0) * (y + .5 - y0) - (x + .5 - x0) * (y1 - y0)) / d
                if a < -.02 or b < -.02 or a + b > 1.02: continue
                q = z0 + a * (z1 - z0) + b * (z2 - z0)
                if q < zb[y, x]: zb[y, x] = q; im[y, x] = c[i]
def matcol(m):
    try: b = m.node_tree.nodes['Principled BSDF']; c = b.inputs['Base Color']; g = b.inputs['Emission Strength'].default_value; return (np.array(c.default_value[:3]) if not c.is_linked else np.array([.8, .8, .8])), float(g)
    except Exception: return np.array([.8, .8, .8]), 0.
def shot(w, h):
    s = K.SC(); dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera; M = np.array(cam.matrix_world); C = M[:3, 3]; R = M[:3, :3]; f = cam.data.lens / 36 * w; zb = np.full((h, w), 1e9); im = np.zeros((h, w, 3)); loc = P.CAM['loc'] - P.CAM['at']; fw = -loc / np.linalg.norm(loc); r = np.cross(fw, [0, 0, 1.]); r /= np.linalg.norm(r); b = np.array([fw[0], fw[1], 0]); b /= np.linalg.norm(b); L = [(-3.4 * r - 1.7 * b + [0, 0, 4.2], .75), (3.2 * r + 2.8 * b + [0, 0, 2.6], .9), (-3.2 * r + 3.0 * b + [0, 0, 1.2], .6)]; L = [(l / np.linalg.norm(l), k) for l, k in L]; lines = []
    for inst in dg.object_instances:
        o = inst.object
        if o.hide_render or not getattr(o, 'visible_camera', True): continue
        W = np.array(inst.matrix_world)
        if o.type == 'MESH':
            me = o.data; n = len(me.vertices)
            if not n: continue
            v = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; me.calc_loop_triangles(); m = len(me.loop_triangles); t = np.empty(m * 3, 'i4'); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); mi = np.empty(m, 'i4'); me.loop_triangles.foreach_get('material_index', mi); T = v[t]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; vv = C - T.mean(1); nn *= np.sign((nn * vv).sum(1))[:, None]; mt = [matcol(x) for x in me.materials] or [(np.array([.8] * 3), 0.)]; bc = np.array([x[0] for x in mt])[np.clip(mi, 0, len(mt) - 1)]; ge = np.array([x[1] for x in mt])[np.clip(mi, 0, len(mt) - 1)]
            e = .22 + sum(k * np.clip(nn @ l, 0, 1) for l, k in L); col = bc * (e + ge)[:, None]; q = (T - C) @ R; z = -q[..., 2]; zz = np.maximum(z, 1e-3); p = np.stack([w / 2 + q[..., 0] / zz * f - cam.data.shift_x * w, h / 2 - q[..., 1] / zz * f + cam.data.shift_y * w], -1); raster(p.astype('f8'), z.astype('f8'), col.astype('f8'), zb, im)
        elif o.type == 'CURVES':
            v = np.empty(len(o.data.points) * 3, 'f4'); o.data.attributes['position'].data.foreach_get('vector', v); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; rd = o.data.attributes.get('radius'); rr = np.full(len(v), .01); rd and rd.data.foreach_get('value', rr); c, g = matcol(o.data.materials[0]) if len(o.data.materials) else (np.array([.8] * 3), 0); q = (v - C) @ R; z = np.maximum(-q[:, 2], 1e-3); p = np.stack([w / 2 + q[:, 0] / z * f - cam.data.shift_x * w, h / 2 - q[:, 1] / z * f + cam.data.shift_y * w], 1); a = 0
            for cu in o.data.curves: n = cu.points_length; s_ = cu.first_point_index; lines.append((p[s_:s_ + n], z[s_:s_ + n], rr[s_:s_ + n] * f / z[s_:s_ + n], c * (1. + g)))
    for p, z, r_, c in lines:
        for i in range(len(p) - 1):
            x, y = np.clip(p[i], 0, [w - 1, h - 1]).astype(int)
            if (z[i] < zb[y, x] + .05): cv2.line(im, tuple(int(v) for v in np.clip(p[i], -999, 2999)), tuple(int(v) for v in np.clip(p[i + 1], -999, 2999)), tuple(float(v) for v in c), max(1, int(round(2 * r_[i]))), cv2.LINE_AA)
    m = im.max(2, keepdims=True); im = im / np.maximum(m, 1e-6) * (1 - np.exp(-1.25 * m)); return np.clip(im, 0, 1) ** (1 / 2.2)
TS = [float(x) for x in sys.argv[2:]]
def write(name, sec, pose, fps=30, only=None, cols=6, **k):
    if '--try' in sys.argv: TS.extend(only)
    ts = TS or list(np.linspace(0, sec - 1 / 30, 24)); g = []; t0 = time.time(); w, h = round(P.W * 1.), round(P.H * 1.)
    r = K.SC().render; w, h = r.resolution_x, r.resolution_y; k_ = 384 / max(w, h) * float(os.environ.get('ZOOM', 1)); w, h = round(w * k_), round(h * k_)
    for t in ts: pose(t); bpy.context.view_layer.update(); im = np.uint8(shot(w, h)[..., ::-1] * 255); g.append(cv2.putText(np.ascontiguousarray(im), f'{t:.2f}', (5, 15), 0, .45, (200, 200, 200), 1, cv2.LINE_AA))
    cols = int(os.environ.get('COLS', 6 if len(g) > 8 else 4))
    while len(g) % cols: g.append(np.zeros_like(g[0]))
    cv2.imwrite(f'{Y}/look/{name[:3]}-quick.jpg', np.vstack([np.hstack(g[j:j + cols]) for j in range(0, len(g), cols)]), [1, 90]); print(name, len(ts), '장', round(time.time() - t0, 1), '초', flush=True)
P.write = write; sys.argv = [sys.argv[1]]; runpy.run_path(sys.argv[0], run_name='__main__')
