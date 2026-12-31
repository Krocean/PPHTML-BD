"""cut: 작은 장면(scenes/ember/cNN-*.py)의 몸짓을 그대로 두고 '등불에 비친 종이 그림자'로 오린다.
  P k/cut.py c04-dino --try 0.2,1.1,2.3        몇 순간만: look/cut/c04-dino.jpg
  P k/cut.py c04-dino                           모두: film/cut/c04-dino/0000.png .. (흰 종이 위의 그림자, 배경은 희다) + look/cut/c04-dino.jpg
  P k/cut.py c04-dino --names                   물건과 물감의 이름, 색
그림 = 빛이 지나가는 만큼(0 = 검은 종이, 1 = 빛). 앞에 있는 조각이 뒤 조각을 가리는 곳에는 가는 빛 틈이 난다(오려 붙인 종이처럼). 색종이(비치는 물감)는 scenes/ember/paper.py 의 표에서 고른다."""
import os, sys, math, re, time, runpy, ctypes, importlib.util, zlib; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/ember']
import numpy as np, cv2, bpy, play as P, fast as F, k26 as K
C = ctypes.CDLL(Y + '/k/cut.so'); fp, ip = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_int); cv2.setNumThreads(1)
SIZE = dict(wide=(960, 640), tall=(640, 960), band=(2048, 256)); SS = 2; INK = np.array([.030, .014, .008], np.float32)
ARGV = sys.argv[:]; arg = lambda n, d=None: (ARGV + [''])[ARGV.index('--' + n) + 1] if '--' + n in ARGV else d
base = lambda s: re.sub(r'(\.\d{3})?(\.m)?(\.\d{3})?$', '', s, count=1); mx = lambda p: cv2.max(cv2.max(p[..., 0], p[..., 1]), p[..., 2])

def gather():
    """지금 장면의 모든 세모(월드 좌표) -> 점, 세모, 세모마다 조각 번호, 조각마다 (물건 이름, 물감 이름, 색, 빛, 비침), 꼭짓점 색(있으면)"""
    V, T, M, parts, vc, o0 = [], [], [], [], [], 0; dg = None
    for o in bpy.data.objects:
        if o.hide_render or o.type in ('LIGHT', 'CAMERA', 'EMPTY', 'SPEAKER') or not o.users_collection or all(c.hide_render for c in o.users_collection): continue
        ev = None
        if o.type == 'CURVES': v, t, m, _, _, at = F.tube(o)
        else:
            plain = o.type == 'MESH' and not o.data.shape_keys and all(x.type == 'SIMPLE_DEFORM' and x.angle == 0 for x in o.modifiers if x.show_render)
            if plain: me = o.data
            elif o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE'): dg = dg or bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
            else: continue
            if me is None or not len(me.polygons):
                if ev: ev.to_mesh_clear()
                continue
            v = F.get(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3); t, m, _, _ = F.topo(me, me.name if plain else ('ev', o.name)); at = F.attrs(me, len(v))
        w = np.array(o.matrix_world, np.float32); co = v; v = v @ w[:3, :3].T + w[:3, 3]; sl = [x.material for x in o.material_slots] or [None]; b = len(parts); col = np.zeros((len(v), 3), np.float32) - 1
        for i, x in enumerate(sl):
            try: r = F.Paint(x, at, lambda: co).row()
            except SystemExit as e: r = np.zeros((1, 16), np.float32); r[0, :3] = .5; F.tell(f'{o.name}: {e}')
            k = r.mean(0); parts.append((base(o.name), base(x.name) if x else '', k[:3].copy(), k[3:6].copy(), float(k[9]), o.name))
            if len(r) > 1: q = np.unique(t[np.clip(m, 0, len(sl) - 1) == i]); col[q] = np.maximum(r[q, :3], r[q, 3:6])
        if ev: ev.to_mesh_clear()
        V.append(v); T.append(t + o0); M.append(np.clip(m, 0, len(sl) - 1) + b); vc.append(col); o0 += len(v)
    J = lambda x, d: np.ascontiguousarray(np.concatenate(x), d); return J(V, np.float32), J(T, np.int32), J(M, np.int32), parts, J(vc, np.float32)

def table(name):
    """scenes/ember/paper.py 의 표: 이름 -> 규칙들 [(물건/물감 이름의 정규식, 종이)], 종이 = None(지운다) | 수(비치는 정도) | (r,g,b) 색종이 | 'col'(제 색을 색종이로) | 'glow'(구멍: 빛)"""
    s = importlib.util.spec_from_file_location('paper', Y + '/scenes/ember/paper.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m, m.PAPER.get(name, {})

def pick(rules, part, m):
    o, q, c, e, tr = part[:5]
    for pat, how in list(rules) + list(m.ALL):
        if re.search(pat, o + '/' + q): return how(part) if callable(how) else how
    if e.max() > .8: return 'glow'                                                      # 스스로 환한 것은 종이에 뚫린 구멍
    return 0.

def gel(c, m):
    """제 색 -> 비치는 색종이: 가장 밝은 쪽을 살려 진하게"""
    c = np.maximum(np.asarray(c, np.float32), 1e-3); b = c.max(-1, keepdims=True); return (.06 + .94 * (c / b) ** 1.25) * np.clip(b / .30, .04, 1)

def shot(rules, m, W, H, opt, bg=None):
    s = bpy.context.scene; cam = s.camera; d = cam.data; M_ = np.array(cam.matrix_world); V, T, piece, parts, vc = gather(); w, h = W * SS, H * SS; k = w / s.render.resolution_x
    fw = max(w, h) if d.sensor_fit == 'AUTO' else w; q = np.r_[M_[:3, :3].ravel(), M_[:3, 3]].astype(np.float32); how = [pick(rules, p, m) for p in parts]
    keep = np.array([x is not None for x in how])[piece]; T, piece = np.ascontiguousarray(T[keep]), piece[keep]; idx, iz = np.empty((h, w), np.int32), np.empty((h, w), np.float32); f_ = lambda x: x.ctypes.data_as(fp); i_ = lambda x: x.ctypes.data_as(ip)
    C.idz(len(V), f_(V), len(T), i_(T), f_(q), w, h, ctypes.c_float(d.lens / d.sensor_width * fw), ctypes.c_float(-d.shift_x * fw), ctypes.c_float(d.shift_y * fw), i_(idx), f_(iz))
    on = idx >= 0; pc = np.where(on, piece[np.maximum(idx, 0)], -1); D = P.CAM['D']; wide = P.CAM['wide'] if W > H * 1.2 else P.CAM['wide'] * 1.3
    if '--pick' in ARGV:
        for q_ in arg('pick').split(';'):
            fx, fy = [float(v) for v in q_.split(',')]; i = pc[int(fy * h), int(fx * w)]; print('집은 곳', q_, '->', None if i < 0 else (parts[i][5], parts[i][1], how[i], np.round(parts[i][2], 2), np.round(parts[i][3], 2)), flush=True)
    # 종이의 비침
    tone = np.zeros((len(parts), 3), np.float32); own = np.zeros(len(parts), bool)
    for i, x in enumerate(how):
        if x is None: continue
        if isinstance(x, str): own[i] = x in ('col', 'raw'); tone[i] = 1. if x == 'glow' else gel(np.maximum(parts[i][2], parts[i][3]), m)
        else: tone[i] = np.maximum(INK, x) if np.ndim(x) == 0 else np.asarray(x, np.float32)
    pic = np.ones((h, w, 3), np.float32); pic[on] = tone[pc[on]]
    if own.any():
        tc = vc[T]; has = tc.min((1, 2)) >= 0; tc = gel(np.maximum(tc.mean(1), 0), m); g = on & own[np.maximum(pc, 0)]; g[on] &= has[idx[on]]; pic[g] = tc[idx[g]]
    if bg is not None: bg = np.broadcast_to(np.asarray(bg, np.float32), (h, w, 3)); pic[~on] = bg[~on]
    # 먼 것은 옅다(여러 겹의 종이). 검은 종이만
    z = np.where(on, 1 / np.maximum(iz, 1e-6), 1e6); far = np.clip((z - D - opt.get('far0', .20) * wide) / (opt.get('far1', .9) * wide), 0, 1); a = (opt.get('haze', .42) * far)[..., None]; hz = on & (far > 0) & (mx(pic) < .5); pic[hz] += (np.array([.86, .60, .34], np.float32) - pic[hz]) * a[hz]
    lum = mx(pic); q8 = np.uint8(np.clip(lum, 0, 1) * 255)
    # 빛 틈: 깊이가 뛰는 곳의 먼 쪽(바닥처럼 비스듬한 면은 뛰는 것이 아니다)
    thr = opt.get('gap', .035) * wide / 4 / D ** 2; r = opt.get('line', 6.5) * (h if W > 1500 else max(w, h) / 3) / 640; mark = np.zeros((h, w), np.uint8); grp = np.arange(len(parts))
    for i, pat in enumerate(opt.get('same', ())): grp[[j for j, x in enumerate(parts) if re.search(pat, x[0] + '/' + x[1])]] = len(parts) + i
    gc = np.where(on, grp[np.maximum(pc, 0)], -1)
    for ax in (0, 1):
        T_ = (lambda x: x) if ax else (lambda x: x.T); a_, on_, g_ = T_(iz), T_(on), T_(gc); dd = np.diff(a_, axis=1); g = np.abs(dd); sl = np.minimum(np.pad(g[:, :-1], ((0, 0), (1, 0)), mode='edge'), np.pad(g[:, 1:], ((0, 0), (0, 1)), mode='edge')); j = (g > thr) & (g > 3.2 * sl) & on_[:, 1:] & on_[:, :-1]
        if opt.get('same'): j &= ~((g_[:, 1:] == g_[:, :-1]) & (g_[:, 1:] >= len(parts)))
        mk = np.zeros(a_.shape, np.uint8); mk[:, :-1] |= j & (dd > 0); mk[:, 1:] |= j & (dd < 0); mark |= T_(mk)
    el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2); n = max(1, round(r)); near = cv2.dilate(iz, el(n)); gap = (cv2.dilate(mark, el(n)) > 0) & on & (near - iz > thr * .6)
    # 물감이 바뀌는 곳: 더 가는 틈(옷과 살, 띠)
    n2 = max(1, round(r * opt.get('seam', .30))); e = np.zeros((h, w), np.uint8); d1 = lambda A: (A[:, 1:] != A[:, :-1]) & on[:, 1:] & on[:, :-1]; d0 = lambda A: (A[1:] != A[:-1]) & on[1:] & on[:-1]; e[:, 1:] |= d1(gc); e[1:] |= d0(gc); seam = (cv2.dilate(e, el(n2)) > 0) & on if opt.get('seam', .30) > 0 else np.zeros_like(on)
    lit = np.broadcast_to(np.array(opt.get('light', (1., .97, .90)), np.float32), (h, w, 3)) if bg is None else np.maximum(np.array((1., .97, .90), np.float32) * .30, bg); k3 = el(n + 1); hi, lo = cv2.dilate(q8, k3), cv2.erode(np.where(on, q8, 255).astype(np.uint8), k3); hi = np.where(on, cv2.dilate(np.where(on, q8, 0).astype(np.uint8), k3), hi); both = (hi.astype(np.int16) - lo) < 115; dark, light = both & (hi < 140), both & (hi >= 140)
    # 색종이는 검은 테로 두른다(가죽 그림자 인형처럼): 불빛과 비슷한 밝은 옷도 꼴이 또렷하다. 얇은 것(김, 끈, 물결)과 빛은 두르지 않는다
    cw = opt.get('rim', 3.2) * (h if W > 1500 else max(w, h) / 3) / 640 * (1.25 if W <= 1500 else 1.); bare = re.compile(opt.get('norim', getattr(m, 'NORIM', '$^'))); soft = np.array([x is None or bool(bare.search(p[0] + '/' + p[1])) for x, p in zip(how, parts)]); hard = np.where(on, ~soft[np.maximum(pc, 0)], False)
    if cw > .3 and hard.any():
        col = (hard & (lum > opt.get('rimlum', .20))).astype(np.uint8); room = (~on if bg is None else ~on & (bg.max(-1) > .3)).astype(np.uint8); ds = cv2.distanceTransform(col, cv2.DIST_L2, 5); thick = cv2.dilate((ds > cw * 1.15).astype(np.uint8), el(max(1, round(cw * 2.4)))) > 0; do = cv2.distanceTransform(1 - room, cv2.DIST_L2, 5); near_c = cv2.distanceTransform(1 - (col * thick).astype(np.uint8), cv2.DIST_L2, 5)
        a_in = np.clip(cw - do + .5, 0, 1) * (col > 0) * thick; a_out = np.clip(cw - near_c + .5, 0, 1) * (room > 0); a_ = np.maximum(a_in, a_out)[..., None].astype(np.float32); pic = pic * (1 - a_) + INK * a_
    e_ = seam & dark & ~gap; pic[e_] = lit[e_] * opt.get('seamk', .42); pic[seam & light & ~gap] *= opt.get('dseam', .55); e_ = gap & dark; pic[e_] = lit[e_]; pic[gap & light] *= opt.get('dgap', .30)
    return cv2.resize(pic, (W, H), interpolation=cv2.INTER_AREA)

def write(name, sec, pose, fps=30, only=None, after=None, **_):
    m, rules = table(name); opt = dict(m.OPT.get(name, {})); s = bpy.context.scene; r = s.render; asp = r.resolution_x / r.resolution_y; W, H = SIZE['band' if asp > 3 else 'wide' if asp > 1 else 'tall']; t0 = time.time(); n = round(sec * fps); tr = arg('try'); os.makedirs(Y + '/look/cut', exist_ok=True)
    if '--names' in ARGV:
        pose(float(arg('names') or 0)); bpy.context.view_layer.update(); seen = {}
        for p in gather()[3]: seen.setdefault((p[0].split('.')[0], p[1]), [0, p]); seen[p[0].split('.')[0], p[1]][0] += 1
        for (o, q), (k, p) in seen.items(): print(f"{k:4d} {o + '/' + q:42s} {np.round(p[2], 2)} 빛 {np.round(p[3], 2)} 비침 {p[4]:.2f}")
        return
    ts = list(np.linspace(.08, sec - .06, int(tr[1:]))) if tr and tr[0] == 'n' else [float(x) for x in tr.split(',')] if tr else [i / fps for i in range(n)]; d = f'{Y}/film/cut/{name}'; os.makedirs(d, exist_ok=True); C_ = []
    if not tr and os.path.exists(d + '/done'): os.remove(d + '/done')
    pre = getattr(m, 'POSE', {}).get(name); fix = getattr(m, 'AFTER', {}).get(name); night = getattr(m, 'NIGHT', {}).get(name); made = getattr(m, 'MAKE', {}).get(name); made and made()
    for i, t in enumerate(ts):
        pose(t); pre and pre(t); bpy.context.view_layer.update(); L = shot(rules, m, W, H, opt, night(t, W * SS, H * SS) if night else None); L = fix(L, t) if fix else L; im = np.uint8(np.clip(L, 0, 1) ** (1 / 2.2) * 255 + .5)[..., ::-1]; C_.append(im)
        if not tr: cv2.imwrite(f'{d}/{i:04d}.png', im, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    if not tr:
        for f in os.listdir(d):
            if f.endswith('.png') and int(f[:4]) >= n: os.remove(f'{d}/{f}')
        open(f'{d}/done', 'w').write(f'{n}\n')
    ks = range(len(ts)) if tr else np.unique(np.linspace(0, n - 1, 12).round().astype(int)); cols = 1 if W > 1500 else 6 if H > W else 4; cw = 1600 if W > 1500 else 300 if H > W else 460; g = []
    for k in ks: q = cv2.resize(C_[k], (cw, round(cw * H / W)), interpolation=cv2.INTER_AREA); g.append(cv2.copyMakeBorder(cv2.putText(q, f'{ts[k]:.2f}', (8, 20), 0, .5, (40, 40, 200), 1, cv2.LINE_AA), 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(90, 90, 90)))
    while len(g) % cols: g.append(np.full_like(g[0], 90))
    cv2.imwrite(f'{Y}/look/cut/{name}.jpg', np.vstack([np.hstack(g[j:j + cols]) for j in range(0, len(g), cols)]), [1, 88]); print(f'{name}: {len(ts)}장 {time.time() - t0:.1f}초 -> look/cut/{name}.jpg', flush=True)

if __name__ == '__main__':
    name = sys.argv[1]; P.write = write; P.Q = 1.; f = f'{Y}/scenes/ember/{name}.py'
    sys.argv = [f]
    if name.endswith('coaster'): f = Y + '/scenes/ember/coaster.py'; sys.argv = [f, name[:3]]
    runpy.run_path(f, run_name='__main__')
