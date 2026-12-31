"""film: 넘김 영화와 되풀이 영상을 만든다. 장면 파일(pNN.py)을 그대로 불러 카메라와 물체만 움직이고, 열쇠 그림 몇 장만 그린 뒤 60fps 로 잇는다.

영화 파일의 꼴 (scenes/tNN/tNN.py, NN = 도착하는 장):
    import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k']; import film as FL, k26 as K, numpy as np
    DUR = 2.2                                             # 초
    def out_pose(S, t): S['page'].pose(S, t); K.camera(**FL.fly([(0, S['page'].CAM), (.9, dict(loc=.., look=.., lens=..)), ...], t))
    def in_pose(S, t):  S['page'].pose(S, t - DUR); K.camera(**FL.fly([... , (DUR, S['page'].CAM)], t))      # 마지막 순간 = 그 장의 쉬는 그림(pose(S,0))
    SHOTS = {'out': dict(scene='p02', t=(0, 1.3), pose=out_pose, cut=lambda S, L, t: 1 - FL.portal(S, L, 가운데, 법선, 반지름)),
             'in':  dict(scene='p03', t=(.8, DUR), pose=in_pose)}
    # 앞에 적은 장면이 위에 온다. cut(S,L,t) = 그 장면이 보이는 자리(1)와 뚫린 자리(0). 없으면 다 보인다
    def mix(t, G): ...                                    # 선택. G['out'], G['in'] = dict(rgb, a, z) 또는 없음 -> 선형 rgb
    if __name__ == '__main__': FL.main(globals())
  shots 에 더 적을 수 있는 것: post(S,L,t)(없으면 장면의 post), key(초당 열쇠 그림 수. 기본 15. 거울·물에 비친 것이 빨리 움직이면 20~30), build(S)(장면을 만든 뒤 더 놓을 것), look=dict(...)
쓰기:
    P t03.py                         빠른 시험(480x270, 표본 6, 15fps, 열쇠 7.5/초): look/t03.mp4 + look/t03-sheet.jpg
    P t03.py --mid                   960x540, 표본 10, 30fps
    P t03.py --only in --at 1.2      그 순간 한 장만: look/t03-in-1.20.jpg (구도 잡을 때)
    P t03.py --final                 1600x900, 표본 16, 60fps (컴퓨터 전체를 쓴다. 감독이 차례를 정한다). --resume 끊긴 데서 이어서
pose 는 t 의 함수여야 하고 물체를 새로 만들거나 지우지 않는다(점 수도 그대로). 앞뒤 순간의 pose 를 불러 정확한 움직임을 잰다.
움직임이 재어지는 것: 물체·부모의 자리와 회전, K.move() 로 옮긴 그물(다른 방법으로 점을 옮기면 K.live(o) 를 한 번 불러 둔다). 재어지지 않는 것: 머리카락 곡선(K.tubes)의 점 바꾸기(→ K.ribbons 를 쓴다), 움직이는 물체의 거울 비침."""
import sys, os, time, subprocess, argparse, importlib, math, glob, json, fcntl
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes') if Y + d not in sys.path]
import numpy as np, cv2, bpy, k26 as K, tween as T, sheet; sheet.install(T)
from mathutils import Vector, Quaternion, Euler
SHIFT = True                                                    # still() 이 shift 의 움직임을 더한다(t10, t11 의 임시 보정은 이것을 보면 스스로 꺼진다)

# ---------------------------------------------------------------- 카메라 길
def ease(t, a, b, p=3.):
    """a 에서 b 초 사이 0..1. 부드럽게 떠나고 부드럽게 닿는다. p 가 클수록 가운데가 빠르다"""
    u = min(max((t - a) / (b - a), 0.), 1.); return u ** p / (u ** p + (1 - u) ** p)
def rush(t, a, b, k=3.): u = min(max((t - a) / (b - a), 0.), 1.); return (math.exp(k * u) - 1) / (math.exp(k) - 1)          # 점점 빨라진다
def settle(t, a, b, k=4.): u = min(max((t - a) / (b - a), 0.), 1.); return (1 - math.exp(-k * u)) / (1 - math.exp(-k))      # 빠르게 와서 스르르 멎는다
def lerp(a, b, u): return np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def fly(keys, t):
    """카메라 자리들 [(초, dict(loc, look, lens, roll=0, shift=(0,0)))] 을 매끈한 곡선으로 잇는다(처음과 끝은 속도 0)"""
    from scipy.interpolate import CubicHermiteSpline
    X = [k[0] for k in keys]; V = np.array([[*c['loc'], *c['look'], math.log(c.get('lens', 35)), c.get('roll', 0.), *c.get('shift', (0, 0)), 1 / (c.get('focus') or 1e4)] for _, c in keys], float); n = len(X); D = np.zeros_like(V)
    for i in range(1, n - 1): a, b = (V[i] - V[i - 1]) / (X[i] - X[i - 1]), (V[i + 1] - V[i]) / (X[i + 1] - X[i]); D[i] = (a * (X[i + 1] - X[i]) + b * (X[i] - X[i - 1])) / (X[i + 1] - X[i - 1])
    v = CubicHermiteSpline(X, V, D)(min(max(t, X[0]), X[-1])) if n > 1 else V[0]; f = next((c.get('fstop') for _, c in reversed(keys) if c.get('fstop')), None)
    return dict(loc=tuple(v[:3]), look=tuple(v[3:6]), lens=math.exp(v[6]), roll=float(v[7]), shift=(float(v[8]), float(v[9])), fstop=f, **({'focus': float(1 / max(v[10], 1e-4))} if f else {}))
def portal(S, L, c, n, r, soft=.02, squash=None):
    """화면의 점마다, 그 눈길이 둥근 문(가운데 c, 법선 n, 반지름 r m)을 지나 더 먼 곳을 보고 있으면 1"""
    Z = L['z']; h, w = Z.shape; P = K.where(np.full((h, w), 1., np.float32)); C = np.array(K.SC().camera.location); d = P - C.astype(np.float32); n = np.asarray(n, float); n = n / np.linalg.norm(n); q = (d @ n.astype(np.float32)); s = float((np.asarray(c, float) - C) @ n) / np.where(np.abs(q) < 1e-6, 1e-6, q); X = d * s[..., None] + (C - np.asarray(c, float)).astype(np.float32); D = np.linalg.norm(X, axis=2); m = np.clip((r - D) / (soft * r) + .5, 0, 1); return (m * (s > 0) * (Z > s * .999)).astype(np.float32)

# ---------------------------------------------------------------- 한 장면(shot)의 열쇠 그림
def _vec(sc, on): sc.view_layers[0].use_pass_vector = on
def shoot(vector=True):
    import OpenEXR; f = os.path.join(K.TMP, f'film-{os.getpid()}.exr'); L = K.shoot(keep=f); g = f if os.path.exists(f) else f + '.exr'; ch = {}; [ch.update(q.channels) for q in OpenEXR.File(g, separate_channels=True).parts]; k = {n.split('.', 1)[-1]: n for n in ch}
    if vector: m = np.stack([np.array(ch[k['Vector.' + c]].pixels, np.float32) for c in 'XYZW'], -1); m[..., 0] *= -1; m[..., 2] *= -1; L['m'] = np.clip(np.nan_to_num(m), -4000, 4000)
    os.remove(g); return L
def _samples(L, base, kr, w):
    """다음 열쇠에 쓸 표본 수. 여기서 다음 열쇠까지의 움직임(1600 폭, 60장/초로 친 한 장의 px)을 보고, 화면의 열에 일곱이 그보다 빨리 흐르면 적게 쓴다: 멎어 있으면 1.25배, 12px 넘게 흐르면 절반"""
    v = np.linalg.norm(L['m'][::4, ::4, 2:], axis=-1) * (1600 / w) * kr / 60.; u = float(np.percentile(v, 8)); v = float(np.percentile(v, 30)); _samples.size = 100 if u < 6 else 84 if u < 11 else 70;       # 크기는 화면의 거의 다(92%)가 빨리 흐를 때만 줄인다: 화면에 붙어 가는 주인공은 늘 제 크기
    return int(max(4, round(base * float(np.interp(v, (0., 1.5, 4., 12.), (1.25, 1., .75, .5))))))
def _grow(L, w, h):
    """작게 그린 열쇠를 제 크기로 늘린다(빨리 흐르는 순간은 셔터가 뭉개므로 작게 그려도 같다): 색은 매끈하게, 깊이와 움직임은 가까운 점의 값으로"""
    k = w / L['z'].shape[1]; big = lambda x, how: cv2.resize(x.astype(np.float32), (w, h), interpolation=how); L['rgb'] = np.maximum(big(L['rgb'], cv2.INTER_CUBIC), 0); L['z'] = big(L['z'], cv2.INTER_NEAREST); L['m'] = big(L['m'], cv2.INTER_NEAREST) * k
    if 'a' in L: L['a'] = np.clip(big(L['a'], cv2.INTER_LINEAR), 0, 1)
def _behind(L, CM, i):
    """이웃 열쇠에서 카메라 뒤로 넘어가는 점(발밑으로 지나가는 지붕 따위)은 Cycles 의 움직임 값이 뒤집혀 나온다(아래로 갈 것이 위로 천 px 넘게 튄다).
    가만히 있는 점을 뒤집어 비춘 값과 맞아떨어질 때만 그런 점으로 보고, 반대쪽 움직임을 이어서 쓴다(카메라와 함께 날아가는 물체는 건드리지 않는다)"""
    z, m = L['z'], L['m']; h, w = z.shape; y, x = np.mgrid[0:h, 0:w]; d = np.minimum(z, 1e5).astype('f8'); M, ln, sx, sy = CM[i]; f = ln / 36 * w; P = np.stack([((x + .5 - w / 2) / f + sx * 36 / ln) * d, (-(y + .5 - h / 2) / f + sy * 36 / ln) * d, -d], -1) @ M[:3, :3].T + M[:3, 3]
    def go(j, v, s):
        M, ln, sx, sy = CM[j]; q = (P - M[:3, 3]) @ M[:3, :3]; f = ln / 36 * w; e = -q[..., 2]; n = np.where(np.abs(e) > 1e-4, e, 1e-4); X = s * np.stack([w / 2 + q[..., 0] / n * f - sx * w - x - .5, h / 2 - q[..., 1] / n * f + sy * w - y - .5], -1); return (e < .12 * d) & (z < 9e4) & (np.abs(v - np.clip(X, -4000, 4000)).max(-1) < 1.2 * np.abs(v).max(-1) + 10)
    p, n = m[..., :2].copy(), m[..., 2:].copy(); a, b = go(i - 1, p, -1.), go(i + 1, n, 1.)
    if a.any() or b.any(): m = m.copy(); m[b & ~a, 2:] = 3 * p[b & ~a]; m[a & ~b, :2] = 3 * n[a & ~b]; m[a & b] = 0; L['m'] = m
def _shot(g, name, a, only=None):
    """장면 하나: 열쇠 그림을 그리고 사이를 이어 dir/fr/<name>-<장>.npz 로 남긴다"""
    s = g['SHOTS'][name]; sheet.ROW[0] = bool(s.get('row')); sc_name = s['scene']; [sys.path.insert(0, d) for d in (f'{Y}/scenes/{sc_name}',)]; mod = importlib.import_module(s.get('module', sc_name)); t0, t1 = s['t']; h = a.w * 9 // 16; st = dict(getattr(mod, 'START', {})); st.update(s.get('start', {})); tt = time.time()
    K.start(a.w, h, a.spp, threads=a.threads or None, animate=True, **st); S = mod.build(); S['page'] = mod; s.get('build') and s['build'](S); sc = K.SC(); pose = s.get('pose') or mod.pose; post = s.get('post') or getattr(mod, 'post', None); print(f'  {name} ({sc_name}) 만들기 {time.time() - tt:.1f}s', flush=True); view = bpy.context.view_layer
    def frame(L, t): rgb = post(S, L, t) if post else L['rgb']; return rgb.astype(np.float32), (np.broadcast_to(np.asarray(s['cut'](S, L, t), np.float32), L['z'].shape) if s.get('cut') else np.ones(L['z'].shape, np.float32))
    if only is not None:
        pose(S, only); view.update(); L = K.shoot(); rgb, al = frame(L, only); img = K.finish(rgb * al[..., None], **{**getattr(mod, 'LOOK', {}), **s.get('look', {})}); o = f"{Y}/look/{g['NAME']}-{name}-{only:.2f}.jpg"; K.save(img, o); print(' ', o, round(L['sec'], 1), 's'); return
    kr = s.get('key', 15) * a.keymul; n = max(1, math.ceil((t1 - t0) * kr - 1e-6)); D = a.dir; os.makedirs(D + '/keys', exist_ok=True); os.makedirs(D + '/fr', exist_ok=True); S['fast'] = False; now = lambda f: t0 + f / kr
    CM = {}
    def on(x, dg=None): pose(S, now(x.frame_current_final)); c = sc.camera; CM[x.frame_current] = (np.array(c.matrix_basis), c.data.lens, c.data.shift_x, c.data.shift_y)
    def still(L, i):
        """움직임이 재어지지 않는 자리(하늘, 등)는 카메라의 움직임만으로 채운다"""
        bad = (np.abs(L['m']).max(2) < 1e-6) | (L['z'] > 9e4)
        if all(q in CM for q in (i - 1, i, i + 1)):                     # Cycles 의 Vector 층은 렌즈 틀 밀기(shift)의 변화를 재지 않는다: 더해 준다
            (_, _, x0, y0), (_, _, x1, y1), (_, _, x2, y2) = (CM[q] for q in (i - 1, i, i + 1)); L['m'] = L['m'] + (np.array([x0 - x1, y1 - y0, x1 - x2, y2 - y1], np.float32) * L['z'].shape[1])
        if all(q in CM for q in (i - 1, i, i + 1)): _behind(L, CM, i)
        if not bad.any() or not all(q in CM for q in (i - 1, i, i + 1)): return
        h, w = L['z'].shape; y, x = np.nonzero(bad); z = np.minimum(L['z'][y, x], 1e5); M, ln, sx, sy = CM[i]; f = ln / 36 * w; P = np.stack([((x + .5 - w / 2) / f + sx * 36 / ln) * z, (-(y + .5 - h / 2) / f + sy * 36 / ln) * z, -z], 1) @ M[:3, :3].T + M[:3, 3]
        def at(j): M, ln, sx, sy = CM[j]; q = (P - M[:3, 3]) @ M[:3, :3]; f = ln / 36 * w; d = np.where(-q[:, 2] > 1e-3, -q[:, 2], 1e-3); return np.stack([w / 2 + q[:, 0] / d * f - sx * w, h / 2 - q[:, 1] / d * f + sy * w], 1)
        a, b, c = at(i - 1), at(i), at(i + 1); L['m'][y, x] = np.clip(np.concatenate([b - a, c - b], 1), -4000, 4000)
    if a.stage == 'fr': pose(S, t1); view.update()                                          # 열쇠를 그린 뒤와 같은 상태에서 잇기만 한다(여럿이 나누어)
    bpy.app.handlers.frame_change_pre.append(on); _vec(sc, True); KF = []; tt = time.time()
    loop = bool(s.get('loop'))                                      # 끝이 처음과 같은 영상: 마지막 열쇠를 따로 그리지 않고 첫 열쇠를 쓴다
    want = 0
    for i in range(0 if a.stage == 'fr' else n if loop else n + 1):
        f = f'{D}/keys/{name}-{i:04d}.npz'
        if not os.path.exists(f):
            if a.final and want: sc.cycles.samples = want                       # 빨리 지나가는 순간은 적게, 멎는 순간은 많이
            pc = getattr(_samples, 'size', 100) if a.final and want and a.w >= 1200 and s.get('size', True) else 100; sc.render.resolution_percentage = pc
            sc.cycles.seed = i * 7 + 1; sc.frame_set(i); L = shoot(); still(L, i); used = f'{sc.cycles.samples} 크기 {pc}%'; pc < 100 and _grow(L, a.w, h); want = 0 if loop or a.spp >= 48 else _samples(L, a.spp, kr, a.w); np.savez(f + '.tmp.npz', rgb=np.minimum(L['rgb'], 6e4).astype(np.float16), z=L['z'].astype(np.float32), m=L['m'].astype(np.float16)); os.replace(f + '.tmp.npz', f)
            if i % 5 == 0 or i == n: print(f'  {name} 열쇠 {i}/{n}  {L["sec"]:.1f}s/장  표본 {used}  {time.time() - tt:.0f}s', flush=True)
    bpy.app.handlers.frame_change_pre.remove(on)
    sc.render.resolution_percentage = 100
    if a.stage == 'keys': return
    def load(i):
        if loop: i %= n
        if not 0 <= i <= n: return None
        d = {k: v.astype(np.float32) for k, v in np.load(f'{D}/keys/{name}-{i:04d}.npz').items()}; d['m'] = T._edge(d['z'], d['m'], .03); return d
    raw, done = {}, {}; S['fast'] = True; tt = time.time()                                    # S['fast']: 그리지 않고 자리만 잡는다(무거운 그물은 건너뛰어도 된다)
    def key(i):
        if i in done: return done[i]
        for j in (i - 1, i, i + 1):
            if j not in raw: raw[j] = load(j)
        r = [raw[i - 1], raw[i], raw[i + 1]]; done[i] = T.steady(r, 1) if s.get('steady', True) and a.spp < 64 else raw[i]
        for q in [q for q in done if q < i - 1]: del done[q]
        for q in [q for q in raw if q < i - 2]: del raw[q]
        return done[i]
    FR = list(range(math.ceil(t0 * a.fps - 1e-6), min(math.ceil(t1 * a.fps - 1e-6), round(g['DUR'] * a.fps)))); p_, q_ = map(int, a.slice.split('/'))
    for f in FR[len(FR) * p_ // q_:len(FR) * (p_ + 1) // q_]:
        o = f'{D}/fr/{name}-{f:05d}.npz'
        if os.path.exists(o): continue
        t = f / a.fps; x = (t - t0) * kr; i = min(int(x + 1e-6), n); u = x - i; r = key(i) if i >= n or u < 1e-4 else T.between(key(i), key(i + 1), u); pose(S, t); view.update(); L = dict(rgb=r['rgb'], z=r['z'], a=np.ones(r['z'].shape, np.float32), sec=0.); rgb, al = frame(L, t)
        if s.get('blur', .6): rgb, al = T.smear(rgb, (r['m'][..., :2] + r['m'][..., 2:]) * .5 * kr / a.fps, s.get('blur', .6) * a.fps / 60., a=al, z=r['z'])
        np.savez(o + '.tmp.npz', rgb=np.minimum(rgb, 6e4).astype(np.float16), a=(np.clip(al, 0, 1) * 255).round().astype(np.uint8), z=r['z'].astype(np.float16) if s.get('keepz') else np.zeros(1)); os.replace(o + '.tmp.npz', o)
    print(f'  {name} 잇기 {a.slice} {time.time() - tt:.0f}s', flush=True)

# ---------------------------------------------------------------- 겹치고 굽기
def _looks(g):
    """장면마다의 색(LOOK). 첫 장면의 것에서 마지막 장면의 것으로 옮겨 간다"""
    r = {}
    for n, s in g['SHOTS'].items(): sys.path.insert(0, f"{Y}/scenes/{s['scene']}"); r[n] = {**dict(ev=0., bloom=.1, thresh=1., bsize=1., vignette=.25, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.), **getattr(importlib.import_module(s.get('module', s['scene'])), 'LOOK', {}), **s.get('look', {})}
    return r
def blend(a, b, u): return {k: tuple(lerp(a[k], b[k], u)) if isinstance(a[k], (tuple, list)) else a[k] * (1 - u) + b[k] * u for k in a}
_PIC = None
def _pic(i): return _PIC(i)
def _one(): cv2.setNumThreads(1)
def _compose(g, a):
    LK = _looks(g); N = round(g['DUR'] * a.fps); F0 = int(g.get('FROM', 0)); names = list(g['SHOTS']); h = a.w * 9 // 16; W = a.w; first, last = min(names, key=lambda n: g['SHOTS'][n]['t'][0]), max(names, key=lambda n: g['SHOTS'][n]['t'][1]); ta, tb = g.get('LOOKT', (g['SHOTS'][last]['t'][0], g['SHOTS'][first]['t'][1])); loop = g.get('LOOP', False)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{h}', '-r', str(a.fps), '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slower' if a.final else 'medium', '-crf', str(a.crf), '-bf', '0', '-refs', '2', '-g', '9999', '-keyint_min', '9999', '-sc_threshold', '0', '-x264-params', 'aq-mode=3:aq-strength=0.9:deblock=-1,-1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', a.out + '.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); pick = np.unique(np.linspace(F0, N - 1, min(20, N - F0)).round().astype(int)); C = []
    def pic(i):
        t = i / a.fps; G = {}
        for n in names:
            f = f'{a.dir}/fr/{n}-{i:05d}.npz'
            if os.path.exists(f): d = np.load(f); G[n] = dict(rgb=d['rgb'].astype(np.float32), a=d['a'].astype(np.float32) / 255); d['z'].size > 1 and G[n].update(z=d['z'].astype(np.float32))
        if 'mix' in g: L = g['mix'](t, G)
        else:
            L = np.zeros((h, W, 3), np.float32); left = np.ones((h, W, 1), np.float32)
            for n in names:
                if n in G: q = G[n]['a'][..., None]; L += G[n]['rgb'] * q * left; left = left * (1 - q)
        u = ease(t, ta, tb, 2.) if tb > ta else float(t >= ta); lk = g['look'](t, LK) if 'look' in g else blend(LK[first], LK[last], u); img = T.fxaa(K.finish(L.astype(np.float32), **lk)); b = (np.clip(img, 0, 1) * 255 + np.random.default_rng(i % 7).random((h, W, 1)) - .5).round().clip(0, 255).astype(np.uint8)[..., ::-1]; return np.ascontiguousarray(b)
    global _PIC; _PIC = pic; import multiprocessing as mp; hire = lambda: mp.get_context('fork').Pool(3, initializer=_one); a.final and cv2.setNumThreads(1); pool = hire() if a.final else None          # 색을 입히는 일은 셋이 나누어 한다(한 장에 2초 남짓). setNumThreads: 장면 파일이 이미 cv2 를 썼으면(t11 의 _noise) 갈라져 나온 일꾼이 없는 실을 기다리며 멈춘다
    def pics():
        """셋이 나누어 만든 장을 차례로. 갈라져 나온 일꾼이 잠긴 채 태어나 멈추는 일이 드물게 있다(2분 동안 한 장도 안 오면 그 장부터 새 일꾼에게)"""
        nonlocal pool; it = pool.imap(_pic, range(F0, N)) if pool else None
        for i in range(F0, N):
            while pool:
                try: b = it.next(timeout=120); break
                except mp.TimeoutError: print('일꾼이 멈췄다. 새로 부른다', i, flush=True); pool.terminate(); pool = hire(); it = pool.imap(_pic, range(i, N))
            yield b if pool else pic(i)
    for i, b in enumerate(pics(), F0):
        t = i / a.fps; p.stdin.write(b.tobytes())
        if i in (F0, N - 1): cv2.imwrite(f'{a.out}-{"first" if i == F0 else "last"}.png', b)
        if i in pick: c = cv2.resize(b, (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(c, f'{t:.2f}', (6, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); C.append(c)
    pool and pool.terminate()
    p.stdin.close(); p.wait(); C += [np.zeros_like(C[0])] * (-len(C) % 4); cv2.imwrite(a.out + '-sheet.jpg', np.concatenate([np.concatenate(C[q:q + 4], 1) for q in range(0, len(C), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(f'{a.out}.mp4  {N}장  {os.path.getsize(a.out + ".mp4") / 1e6:.2f}MB   {a.out}-sheet.jpg')
def main(g):
    file = os.path.abspath(sys.argv[0]); g['NAME'] = name = os.path.splitext(os.path.basename(file))[0]; p = argparse.ArgumentParser(); [p.add_argument('--' + n, type=t, default=d) for n, t, d in (('w', int, 480), ('spp', int, 6), ('fps', float, 15), ('threads', int, 2), ('keymul', float, .5), ('crf', float, 21), ('dir', str, ''), ('out', str, ''), ('shot', str, ''), ('only', str, ''), ('at', float, -1), ('stage', str, ''), ('slice', str, '0/1'))]; [p.add_argument('--' + n, action='store_true') for n in ('mid', 'final', 'keep', 'resume')]; a = p.parse_args()
    if a.mid: a.w, a.spp, a.fps, a.keymul = 960, 10, 30, 1.
    if a.final: a.w, a.spp, a.fps, a.keymul, a.threads = 1600, (a.spp if '--spp' in sys.argv else 16), (a.fps if '--fps' in sys.argv else 60), 1., 4
    if a.at >= 0: return _shot(g, a.only or next(iter(g['SHOTS'])), a, only=a.at)
    tag = f'{name}-{a.w}-{a.spp}-{int(a.fps)}'; a.dir = a.dir or f'{Y}/film/{tag}'; a.out = a.out or (f'{Y}/film/{name}' if a.final else f'{Y}/look/{name}')
    if a.shot == '_mix': return _compose(g, a)
    if a.shot: return _shot(g, a.shot, a)
    import shutil
    if not a.keep and not a.resume: shutil.rmtree(a.dir, ignore_errors=True)
    os.makedirs(a.dir, exist_ok=True); t = time.time(); lock = open('/dev/shm/film.lock', 'w'); a.final and not os.environ.get('FILM_NOLOCK') and fcntl.flock(lock, fcntl.LOCK_EX)
    pas = [x for x in sys.argv[1:] if x not in ('--keep', '--resume')]
    def run(*more, env={}): return subprocess.Popen([sys.executable, file, *pas, *more, '--dir', a.dir, '--out', a.out], stderr=subprocess.PIPE, text=True, env={**os.environ, **env})
    def done(L):
        E = [(p.communicate()[1], p.returncode) for p in L]
        for e, c in E:
            if c: print('\n'.join(q for q in e.splitlines() if 'CUEW' not in q)[-3000:], flush=True); sys.exit(1)
    free = lambda: int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) / 1048576
    for n in [*(a.only.split(',') if a.only else g['SHOTS']), '_mix']:
        if not a.final or n == '_mix': done([run('--shot', n)]); continue
        done([run('--shot', n, '--stage', 'keys')]); k = max(1, min(int(os.environ.get('FILM_JOIN', 3)), int(free() / 2.6))); done([run('--shot', n, '--stage', 'fr', '--slice', f'{i}/{k}', env=dict(NUMBA_NUM_THREADS='2', OMP_NUM_THREADS='1')) for i in range(k)])          # 사이를 잇는 일은 셋이 나누어 한다
    if not a.keep: shutil.rmtree(a.dir, ignore_errors=True)
    print(f'{name} 모두 {time.time() - t:.0f}s')
