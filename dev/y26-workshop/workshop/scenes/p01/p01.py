"""1장: 거대한 등 안. 자개를 박은 검은 옻칠의 2026, 그 둘레를 달리는 불의 말, 작은 '나'."""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/horse']
import k26 as K, numpy as np, bpy
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity as A
R = 5.0; SW = 2.35                                         # 0의 반지름, 획의 굵기 (m)
def arc(cx, cy, r, a0, a1, n=96): t = np.radians(np.linspace(a0, a1, n)); return np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)
def digit(ch):
    """모두 같은 원에서 나온 숫자. 가운데가 x=0, 바닥이 y=0, 높이 2R"""
    q = R - SW / 2; w = SW / 2
    if ch == '0': return Point(0, R).buffer(R, 128).difference(Point(0, R).buffer(R - SW, 128))
    if ch == '6':
        r = R * .70 - w; c = (0, r + w); ring = Point(*c).buffer(r + w, 128).difference(Point(*c).buffer(r - w, 128))
        L = 2.05 * R; cx = -(r) + L; t = arc(cx, c[1], L, 180, 180 - math.degrees(math.asin(min(1, (2 * R - c[1]) / L))) - 6, 60); tail = LineString(t).buffer(w, cap_style=2, resolution=48).intersection(box(-R, c[1] - .01, 2 * R, 2 * R)); return unary_union([ring, tail])
    if ch == '2':
        r = R * .66 - w * .55; cy = 2 * R - r - w; xl = -r - w * 1.18; from scipy.optimize import brentq                  # 비스듬한 획은 둥근 획에 매끈하게 닿고, 바깥 모서리가 왼쪽 아래 끝에 온다
        def miss(a): t = math.radians(a); p = np.array([r * math.cos(t), cy + r * math.sin(t)]); d = np.array([math.sin(t), -math.cos(t)]); o = p + np.array([d[1], -d[0]]) * -w * -1; return o[0] + d[0] * (-o[1] / d[1]) - xl
        a1 = brentq(miss, -80, -5); top = arc(0, cy, r, 176, a1, 110); d = np.array([math.sin(math.radians(a1)), -math.cos(math.radians(a1))]); body = LineString(np.concatenate([top, [top[-1] + d * 3 * R]])).buffer(w, cap_style=2, join_style=1, resolution=64)
        return unary_union([body, box(xl, 0, r + w * 1.02, SW * .94)]).intersection(box(xl, 0, 3 * R, 3 * R)).buffer(.001)
def word(s, gap=.62):
    out = []; x = 0
    for ch in s:
        g = digit(ch); a, _, b, _ = g.bounds; out.append(A.translate(g, x - a, 0)); x += b - a + gap
    return [A.translate(g, -(x - gap) / 2, 0) for g in out], x - gap

WORD, WIDE = word('2026'); CX0 = float(WORD[1].centroid.x)                                                     # 첫 0 의 가운데 x
# ---------------------------------------------------------------- 자개 무늬
def nacre_maps(polys=None, res=112, seed=7, cache='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p01/nacre2.npz'):
    """자개: (h,w,4) = 있음, 빛깔 자리, 기울기 x, 기울기 y. 테두리를 따라 도는 끊음질 띠 두 줄 + 거북등무늬"""
    import os, cv2
    if os.path.exists(cache): return np.load(cache)['m'].astype(np.float32) / 255
    w, h = int((WIDE + 1) * res), int((2 * R + 1) * res); m = np.zeros((h, w), np.uint8)
    for g in WORD:
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            T = lambda r: np.array([[(x + WIDE / 2 + .5) * res, (y + .5) * res] for x, y in r.coords]).round().astype(np.int32); cv2.fillPoly(m, [T(q.exterior)], 255); [cv2.fillPoly(m, [T(i)], 0) for i in q.interiors]
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / res; y, x = np.mgrid[0:h, 0:w].astype(np.float32) / res; rng = np.random.default_rng(seed); hs = lambda a, b, k: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.547))[0]
    aa = lambda v: np.clip(v * res + .5, 0, 1)
    # 거북등: 육각형마다 여섯 조각, 가운데 작은 꽃
    s = .30; q = (x * 2 / 3) / s; r_ = (-x / 3 + y * math.sqrt(3) / 3) / s; a, b, c = q, r_, -q - r_; ra, rb, rc = np.round(a), np.round(b), np.round(c); da, db, dc = abs(ra - a), abs(rb - b), abs(rc - c); i1 = (da > db) & (da > dc); i2 = ~i1 & (db > dc); ra = np.where(i1, -rb - rc, ra); rb = np.where(i2, -ra - rc, rb)
    hx = x - s * 1.5 * ra; hy = y - s * math.sqrt(3) * (rb + ra / 2); ang = np.arctan2(hy, hx); sec = np.floor((ang + math.pi) / (math.pi / 3)); la = (ang + math.pi) % (math.pi / 3) - math.pi / 6; rad = np.hypot(hx, hy); apo = rad * np.cos((ang + math.pi + math.pi / 6) % (math.pi / 3) - math.pi / 6) ; ed = s * math.sqrt(3) / 2 - np.abs(rad * np.cos((ang + math.pi) % (math.pi / 3) - math.pi / 6)); sp = rad * np.abs(np.sin((ang + math.pi) % (math.pi / 3)) ); spoke = np.minimum(rad * np.abs(np.sin((ang + math.pi) % (math.pi / 3))), rad * np.abs(np.sin(math.pi / 3 - (ang + math.pi) % (math.pi / 3))))
    petal = np.minimum(aa(ed - .020), aa(spoke - .010)); core = aa(.062 - rad); ringgap = aa(np.abs(rad - .088) - .012); hexm = np.maximum(petal * ringgap * aa(rad - .076), core); kid = hs(ra, rb, sec); kc = hs(ra, rb, 9.); keep = hs(ra, rb, 3.)
    hexm = hexm * (keep > .06); ph = np.where(rad < .07, kc, kid); tx, ty = hs(ra + sec, rb, 11.), hs(ra, rb + sec, 13.)
    inner = aa(d - .60); M = hexm * inner
    # 테두리 띠: 길이로 잘게 끊은 가는 조각
    th = np.arctan2(np.gradient(d, axis=0), np.gradient(d, axis=1) + 1e-6); along = x * -np.sin(th) + y * np.cos(th)
    for lo, hi, ln, k in ((.17, .245, .34, 21.), (.40, .435, .9, 22.)):
        cell = np.floor(along / ln); gap = np.minimum(along / ln - cell, 1 - along / ln + cell) * ln; band = np.minimum(aa(d - lo), aa(hi - d)) * aa(gap - .008); id_ = hs(cell, np.round(th * 3), k); M = np.maximum(M, band); sel = band > .02; ph = np.where(sel, id_, ph); tx = np.where(sel, hs(cell, np.round(th * 3), k + 1), tx); ty = np.where(sel, hs(cell, np.round(th * 3), k + 2), ty)
    out = np.stack([M, ph, tx, ty], -1).astype(np.float32); np.savez_compressed(cache, m=(np.clip(out, 0, 1) * 255).round().astype(np.uint8)); return out
SHADE = (-10.0, .95, 2.6, 2.2)                                    # 카메라에서 볼 때 나그네의 뒤가 되는 자리(x, z)와 두 반지름
def nacre(img, wide, high, name='nacre', off=(0, 0)):
    """검은 옻칠에 박힌 자개. img: (있음, 빛깔 자리, 기울기, 기울기), 물체 좌표 x 0..wide, y 0..high 에 펴 바른다"""
    n = K.N(name); c = n.coord('Object'); m = n('Mapping', [c]); m.inputs['Location'].default_value = (off[0] / wide, off[1] / high, 0); m.inputs['Scale'].default_value = (1 / wide, 1 / high, 1)
    t = n('TexImage', [m]); t.image = img; t.extension = 'CLIP'; t.interpolation = 'Cubic'; s = n('SeparateColor', [t.outputs[0]]); mask, ph, tx = s.outputs[0], s.outputs[1], s.outputs[2]; ty = t.outputs['Alpha']
    g = n('NewGeometry'); fc = n('LayerWeight', Blend=.35).outputs['Facing']; w = n('TexNoise', Vector=c, Scale=7., Detail=3, Distortion=1.2).outputs[0]
    u = n.math('FRACT', n.math('ADD', n.math('ADD', n.math('MULTIPLY', ph, 1.), n.math('MULTIPLY', fc, 1.3)), n.math('MULTIPLY', w, .7)))
    col = n.ramp(u, (0., (.95, .62, .70)), (.18, (.98, .86, .62)), (.36, (.58, .95, .78)), (.55, (.42, .82, .98)), (.72, (.62, .60, .98)), (.88, (.95, .60, .86)), (1., (.95, .62, .70)))
    tilt = n('CombineXYZ', [n.map(tx, 0, 1, -.26, .26), 0., n.map(ty, 0, 1, -.26, .26)]); nm = n('VectorMath', [g.outputs['Normal'], tilt.outputs[0]]); nm.operation = 'ADD'; nn = n('VectorMath', [nm.outputs[0]]); nn.operation = 'NORMALIZE'; wavy = n.bump(w, .12, .02, nn.outputs[0])
    po = n('SeparateXYZ', [g.outputs['Position']]); dx, dz = (n.math('MULTIPLY', n.math('SUBTRACT', po.outputs[i], c_), 1 / r_) for i, c_, r_ in ((0, SHADE[0], SHADE[2]), (2, SHADE[1], SHADE[3]))); far = n.map(n.math('SQRT', n.math('ADD', n.math('MULTIPLY', dx, dx), n.math('MULTIPLY', dz, dz))), .50, 1.15, 0, 1)    # 나그네 뒤의 자개는 어둡다(dusk: 0..1)
    dk = n('Value'); dk.name = 'dusk'; dk.outputs[0].default_value = 0.; col = n('VectorMath', [col]); col.operation = 'SCALE'; n.set(col, 'Scale', n.math('SUBTRACT', 1., n.math('MULTIPLY', n.math('MULTIPLY', dk.outputs[0], .90), n.math('SUBTRACT', 1., far)))); col = col.outputs[0]
    shell = n.bsdf(Base_Color=col, Metallic=.92, Roughness=.2, Coat_Weight=1., Coat_Roughness=.04, Normal=wavy)
    l = n('TexNoise', Vector=c, Scale=.7, Detail=3); black = n.bsdf(Base_Color=(.006, .005, .006), Roughness=.085, Coat_Weight=1., Coat_Roughness=.03, Normal=n.bump(l.outputs[0], .035, .3))
    return n.out(n('MixShader', [mask, black, shell]))
# ---------------------------------------------------------------- 무대
HS = 4.3                                                            # 말의 어깨 높이 (m)
TRACK = (23.0, 10.4, 1.3)                                           # 달리는 길: 타원의 두 반지름, 가운데 y
def track(u):
    """u 0..1 한 바퀴. 시계 방향(앞에서는 왼쪽에서 오른쪽... 반대는 뒤에서). 길이가 고르게 흐르도록"""
    a, b, cy = TRACK
    if not hasattr(track, 't'):
        t = np.linspace(0, 2 * np.pi, 4001); p = np.stack([-a * np.cos(t), cy - b * np.sin(t)], 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); track.t = t; track.s = s / s[-1]; track.len = s[-1]
    t = np.interp(u % 1, track.s, track.t); p = np.array([-a * np.cos(t), cy - b * np.sin(t), 0]); d = np.array([a * np.sin(t), -b * np.cos(t), 0]); return p, d / np.linalg.norm(d)
def place(v, u, lean=.12):
    """말의 자리로 옮긴다: 앞(+x)이 달리는 쪽, 안쪽으로 조금 기울어 돈다"""
    p, d = track(u); n = np.array([-d[1], d[0], 0]); up = np.array([0, 0, 1.]); up = up + n * lean; up /= np.linalg.norm(up); side = np.cross(up, d); side /= np.linalg.norm(side); M = np.stack([d, side, np.cross(d, side)], 1); return (np.asarray(v) * HS) @ M.T + p
def stage(horse=True, walls=True):
    img = K.image(nacre_maps()[::-1], 'nacre', srgb=False); out = {}
    for i, g in enumerate(WORD):
        out[f'd{i}'] = K.shape(f'd{i}', g, depth=2.6, bevel=.13, seg=5, mat=nacre(img, WIDE + 1, 2 * R + 1, f'n{i}', (WIDE / 2 + .5, .5)))
    # 바닥: 거울 같은 옻칠 위에 시계판처럼 돌아가는 고리 상감
    bpy.ops.mesh.primitive_circle_add(vertices=256, radius=60, fill_type='NGON'); f = bpy.context.object; f.data.materials.append(K.lacquer('floor', (.0035, .003, .0035), .055)); out['floor'] = f
    n = K.N('ring'); c = n.coord('Object'); v = n('TexVoronoi', Vector=c, Scale=5.); u = n.math('FRACT', n.math('ADD', v.outputs['Color'], n.math('MULTIPLY', n('LayerWeight', Blend=.3).outputs['Facing'], .8))); cr = n.ramp(u, (0., (.95, .70, .42)), (.35, (.70, .92, .70)), (.6, (.45, .75, .95)), (.85, (.92, .60, .75)), (1., (.95, .70, .42))); rg = n.out(n.bsdf(Base_Color=cr, Metallic=.95, Roughness=.26))
    def annulus(a, b, wd, z=.004, m=720, cy=TRACK[2]):
        t = np.linspace(0, 2 * np.pi, m, endpoint=False); V = np.concatenate([np.stack([(a + s * wd) * np.cos(t), cy + (b + s * wd) * np.sin(t), np.full(m, z)], 1) for s in (0, 1)]); i = np.arange(m); j = (i + 1) % m; return K.mesh('ring', V, np.stack([i, i + m, j + m, j], 1), rg, smooth=False)
    a, b, cy = TRACK
    for k, wd in ((-2.7, .09), (-2.45, .03), (2.45, .03), (2.7, .12), (5.2, .05), (9.5, .05)): annulus(a + k, b + k, wd)
    for m in range(60):                                             # 눈금: 달 12, 날 60
        t = 2 * np.pi * m / 60; big = m % 5 == 0; L0, L1 = 3.05, 4.9 if big else 3.7; wd = .10 if big else .035; e = np.array([np.cos(t), np.sin(t)]); p0 = np.array([(a + L0) * e[0], cy + (b + L0) * e[1]]); p1 = np.array([(a + L1) * e[0], cy + (b + L1) * e[1]]); q = np.array([-(p1 - p0)[1], (p1 - p0)[0]]); q = q / np.linalg.norm(q) * wd; K.mesh('tick', [[*(p0 - q), .004], [*(p1 - q), .004], [*(p1 + q), .004], [*(p0 + q), .004]], np.array([[0, 1, 2, 3]]), rg, smooth=False)
    if walls: wall(out)
    return out
def ticks(k=None):
    """0 의 앞면에 도는 눈금 60개. k: 눈금마다 자란 정도(0..1)"""
    r0 = R - SW + .13; V = []; B = np.array([[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1], [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]], float)
    for i in range(60):
        big = i % 5 == 0; L, w = (.80, .135) if i == 0 else (.62, .085) if big else (.30, .032); g = 1. if k is None else max(float(k[i]), 1e-3); t = math.radians(i * 6); v = B * [w * g, .05 * g, L / 2 * g] + [0, 0, r0 + L / 2]; V.append(np.stack([v[:, 0] * math.cos(t) + v[:, 2] * math.sin(t) + CX0, v[:, 1] - 1.36, -v[:, 0] * math.sin(t) + v[:, 2] * math.cos(t) + R], 1))
    return np.concatenate(V)
def clock(S):
    """첫 0 은 시계다. 23시 59분 59초: 시침과 분침은 이미 12에 가 있고, 불타는 초침만 마지막 한 칸 앞에서 떤다. 바늘은 dial() 이 빛으로 그린다"""
    Q = np.array([[0, 1, 2], [0, 2, 3], [5, 4, 7], [5, 7, 6], [4, 0, 3], [4, 3, 7], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [4, 5, 1], [4, 1, 0]]); S['tick60'] = K.mesh('tick60', ticks(), np.concatenate([Q + 8 * i for i in range(60)]), K.glow('tick60', (1., .62, .24), 5.), smooth=False)
def hands(t):
    """쉬는 때의 바늘: (각도(12시에서 시계 방향, 도), 1초에 도는 각도, 길이, 뿌리 반폭, 끝 반폭, 꼬리, 색, 세기)"""
    e = 1e-3; return [(359.55, 0., 2.02, .30, .17, .42, (1., .60, .25), 3.4), (354.0, 0., 3.02, .19, .085, .55, (1., .66, .33), 5.2), (tremble(t), (tremble(t + e) - tremble(t - e)) / 2 / e, 3.72, .062, .036, 1.15, (1., .075, .004), 7.)]
def dial(S, L, rgb, H, on=1., y0=-1.47):
    """바늘을 빛으로 그린다: 시계 판 위의 자리를 화면의 점마다 되짚어, 도는 만큼 번지게. 거울 바닥에 비친 것도 같이"""
    if on <= 0 or not H: return rgb
    Z = L['z']; h, w = Z.shape; C = np.array(K.SC().camera.location, np.float32); d = (K.where(np.full((h, w), 1., np.float32)) - C).astype(np.float32); f = K.SC().camera.data.lens / 36 * w; out = rgb.copy()
    for mir in (0, 1):
        c, q = (C * [1, 1, -1], d * np.array([1, 1, -1], np.float32)) if mir else (C, d); s = (y0 - c[1]) / np.where(np.abs(q[..., 1]) < 1e-6, 1e-6, q[..., 1]); x, z = c[0] + q[..., 0] * s - CX0, c[2] + q[..., 2] * s - R; ok = (s > .05) & (x * x + z * z < 14.6)
        if mir: P = C[2] + d[..., 2] * Z; ok &= (np.abs(P) < .06) & (s > Z)
        else: ok &= s < Z + .12
        if not ok.any(): continue
        yy, xx = np.nonzero(ok); a, b = slice(yy.min(), yy.max() + 1), slice(xx.min(), xx.max() + 1); X, Y_, M = x[a, b], z[a, b], ok[a, b]; px_ = np.maximum(s[a, b] / f, 1e-5) * .8; base = out[a, b] * 1.; add = base
        def blade(ang, L_, w0, w1, tail, soft=1.):
            t = math.radians(ang); u = X * math.sin(t) + Y_ * math.cos(t); v = np.abs(X * math.cos(t) - Y_ * math.sin(t)); k = np.clip(u / L_, 0, 1); hw = (w0 + (w1 - w0) * k) * np.clip((L_ - u) / (.10 * L_), 0, 1) ** .7; hw = np.where(u < 0, w0 * .8 * (u > -tail), hw); aa = px_ * soft; return np.clip((hw - v) / aa + .5, 0, 1) * (hw > 0) * np.clip((L_ - u) / aa + .5, 0, 1)
        for ang, om, L_, w0, w1, tail, col, e in H:
            if L_ <= .05 or e <= 0: continue
            sp = abs(om) * .010; n = int(np.clip(math.ceil(sp / .9), 1, 40)); g = sum(blade(ang + om * .010 * ((i + .5) / n - .5), L_, w0, w1, tail) for i in range(n)) / n
            if abs(om) > 120: m = 30; g = g * min(1., .35 + 1.6 / max(n, 1)) + sum(blade(ang - np.sign(om) * min(abs(om) * .075, 330.) * (i + .5) / m, L_, w0, w1, 0., 2.5) * (1 - i / m) ** 2 for i in range(m)) / m * min(abs(om) / 700., 1.) * .9
            al = np.clip(g, 0, 1)[..., None]; add = add * (1 - al) + (np.maximum(g, 0) * e)[..., None] * np.array(col, np.float32)
        r = np.hypot(X, Y_); hb = np.clip((.24 - r) / px_ + .5, 0, 1)[..., None]; hi = np.clip((.11 - r) / px_ + .5, 0, 1)[..., None]; add = add * (1 - hb) + hb * np.array((1., .60, .25), np.float32) * 3.6; add = add * (1 - hi) + hi * np.array((1., .075, .004), np.float32) * 5.; add = (add - base) * M[..., None]
        if mir: add = K.blur(add, 1.2 * w / 1280) * .34
        out[a, b] += add * on
    return out
def tremble(t):
    """초침의 각도(도, 12시에서 시계 방향). 1초마다 60으로 넘어가려다 못 넘고 되돌아와 떤다"""
    q = t % 1.; return 353.4 + 3.9 * math.exp(-q / .16) * math.sin(q / .028) * (1 - math.exp(-q / .012))
RW, HW, NW = 44., 38., 12                                           # 등의 벽: 열두 칸 = 열두 달 (13장에서 손에 든 작은 등과 같은 꼴)
def boxes(name, rows, mat):
    """상자 여러 개를 한 덩어리로: (가운데 xyz, 크기 xyz, z축 회전)"""
    c = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); F = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); V, G = [], []
    for k, (p, q, r) in enumerate(rows): v = c * q; V.append(np.stack([v[:, 0] * np.cos(r) - v[:, 1] * np.sin(r), v[:, 0] * np.sin(r) + v[:, 1] * np.cos(r), v[:, 2]], 1) + p); G.append(F + 8 * k)
    return K.mesh(name, np.concatenate(V), np.concatenate(G), mat, smooth=False)
def wall(out):
    """한지 열두 칸, 나무 기둥, 띠살 창살, 위의 테"""
    pm = K.hanji('wall', (.82, .72, .57), .35, 1., .55); wood = K.plain('wood', (.016, .008, .0045), .42); rows = []; V, F = [], []
    for i in range(NW):
        t0, t1 = [2 * np.pi * (i + q) / NW + np.pi / 12 for q in (0, 1)]; p, p1 = [np.array([RW * np.cos(t), RW * np.sin(t), 0]) for t in (t0, t1)]; e = p1 - p; le = np.linalg.norm(e); r = np.arctan2(e[1], e[0]); g = 24; n0 = sum(len(v) for v in V)
        V.append(np.array([p + e * (k / g) + [0, 0, z] for z in np.linspace(0, HW, 30) for k in range(g + 1)])); F.append(n0 + np.array([[q * (g + 1) + k, q * (g + 1) + k + 1, (q + 1) * (g + 1) + k + 1, (q + 1) * (g + 1) + k] for q in range(29) for k in range(g)]))
        rows.append((np.array([*p[:2] * .994, HW / 2]), (1.5, 1.5, HW), t0)); m = p + e / 2
        for z, h, d in ((.9, 1.8, .7), (3.2, .35, .4), (12.6, .55, .5), (24.6, .55, .5), (36.4, 1.6, .7)): rows.append((np.array([*m[:2] * .994, z]), (le, d, h), r))
        for z in (4.1, 4.8, 5.5, 11., 11.7, 13.5, 14.2, 23., 23.7, 25.5, 26.2, 34.6): rows.append((np.array([*m[:2] * .9965, z]), (le, .16, .10), r))
        for k in range(1, 12): q = p + e * k / 12; rows.append((np.array([*q[:2] * .9965, HW / 2]), (.20 if k % 4 else .42, .2, HW), r))
    out['wall'] = K.mesh('wall', np.concatenate(V), np.concatenate(F), pm); out['wood'] = boxes('wood', rows, wood)
    bpy.ops.mesh.primitive_torus_add(major_radius=RW * .93, minor_radius=1.3, major_segments=96, location=(0, 0, HW - 1.)); bpy.context.object.data.materials.append(wood)
def horse_light(v, e=52000):
    c = v.mean(0); o = K.light('POINT', c, e=e, col=(1., .36, .085), size=1.5, name='horse'); o.visible_camera = False; o.visible_glossy = False; return o
CAM = dict(loc=(-2.4, -27., 1.3), look=(-.5, 0, 5.6), lens=25.5, fstop=None)
# ---------------------------------------------------------------- 장면 파일의 약속
PERIOD = 6.; STRIDES = 9; U0 = .30                                 # 6초에 한 바퀴, 아홉 걸음. t=0 에 말은 첫 0 앞
CIRCLE = (527, 383, 167); FLAME = (325, 529)
LOOK = dict(ev=0., bloom=.15, vignette=.32); START = dict(world=(.0006, .0009, .0016), bounces=5)
ME = (-8.6, -6., 0.)
KEYS = dict(                                                         # 숫자만 비추는 빛(다른 것에는 닿지 않는다): 높이 떠 있어 옻칠의 평평한 면에는 비치지 않고, 기울어진 자개와 둥근 모서리만 잡는다
    warm=((-17, -25, 27), (-5, 0, 5), 7000, (1., .74, .46), 12, None), cool=((17, -25, 28), (5, 0, 5), 7000, (.48, .72, 1.), 12, None), rose=((0, -14, 33), (0, 0, 4), 4200, (1., .52, .66), 14, None),
    softL=((-19, -38, 8), (-19, 0, 8), 400, (1., .80, .58), 42, 22), softR=((22, -38, 8), (22, 0, 8), 400, (.62, .78, 1.), 42, 22),           # 자개의 바탕빛: 금속 같은 자개에만 비치고 옻칠은 그대로 검다
    rimL=((-24, 13, 22), (-4, 0, 6), 3000, (1., .60, .28), 9, None), rimR=((24, 13, 22), (6, 0, 6), 3000, (.62, .74, 1.), 9, None))
def digit_lights(S):
    col = bpy.data.collections.new('digits'); [col.objects.link(S[f'd{i}']) for i in range(4)]; r = {}
    for n, (loc, at, e, c, size, sy) in KEYS.items(): o = K.light('AREA', loc, at, e=e, col=c, size=size, size_y=sy, name=n, cam=False); o.visible_glossy = True; o.light_linking.receiver_collection = col; r[n] = o
    return r
def paper_horses(t, n=12, late=1.06):
    """벽 앞을 도는 종이 말(진짜 주마등처럼): 한 되풀이에 한 칸씩 나아간다. 여덟 마리를 돌려 쓰고 뒤쪽 벽에 보이는 여섯 칸에만 세운다(나머지 둘은 점으로 줄여 둔다).
    같은 점은 늘 같은 말의 것이라 되풀이의 이음매에서도 움직임이 이어진다. 여는 영화(t<0)는 5/12 걸음 앞선 채 그려졌으므로 마지막 late 초 동안 맞춰 간다"""
    import animals; f = t / PERIOD; V, F, m = [], [], 0; h = 5.6; u = float(np.clip(-t / late, 0, 1)); off = 5 / 12 * u * u * (3 - 2 * u)
    for c in range(8):                                               # 왼쪽 끝에서 들어와 오른쪽 끝으로 나간다(위에서 보면 시계 방향)
        s = (c + f) % 8; i = round(s - f); a = np.radians(180 + 15) - 2 * np.pi * s / n; p = animals.horse((i * 5 / 12 + f * (5 / 12 + 10) + off) % 1); v = p['v'][:, [0, 2]] * h * (1. if s < 6 else 1e-3); r = RW - 2.2; ang = a - v[:, 0] / r
        V.append(np.stack([np.cos(ang) * r, np.sin(ang) * r, v[:, 1] + 15.6 + RUN['rise']], 1)); F.append(p['f'] + m); m += len(v)
    return np.concatenate(V), np.concatenate(F)
def build():
    import fire, people; S = stage(); S['F'] = fire.Horse(HS); S['hl'] = K.light('POINT', (0, 0, 5), e=52000, col=(1., .36, .085), size=1.4, name='horse'); S['hl'].visible_camera = S['hl'].visible_glossy = False
    S['cool'] = K.light('AREA', (0, -9, 36.5), (0, 0, 2), e=5200, col=(.34, .55, 1.), size=24, cam=False); S['cool'].visible_glossy = True
    S['keys'] = digit_lights(S); clock(S)
    S['me'] = people.me('lookup', lantern=True); S['me'].location = ME; man_lights(S); wall_lights(S); S['lamp'] = next((o, o.data.energy) for o in bpy.data.objects if o.name.startswith('lantern.light')); S['F'].burn(heat=RUN['heat'], eye=RUN['eye'], pupil=RUN['pupil']); S['pm'] = K.plain('cut', (.012, .006, .003), .8); K.camera(**CAM); return S
OLD = dict(du=0., k=1., sleek=0., heat=1., eye=1., pupil=1., wall=0., lamp=1., rise=0., dusk=0., man=0.)                   # 여는 영화의 앞부분(5초까지)은 이렇게 그렸다
REST = dict(du=-.0165, k=.90, sleek=1., heat=.42, eye=10., pupil=.3, wall=1., lamp=10., rise=3., dusk=1., man=2.6)              # 쉬는 때: 길 위의 자리를 옮긴 만큼, 말의 크기, 몸의 올을 걷은 정도, 뜨거움, 종이 말 뒤의 벽빛, 나그네의 등불, 종이 말이 올라간 만큼(m)
RUN = dict(REST)
WALL = 430.
def man_lights(S):
    """나그네만 비추는 빛 둘(어깨와 머리의 테, 앞섶과 목도리). 바닥과 숫자에는 닿지 않는다"""
    col = bpy.data.collections.new('me.only'); [col.objects.link(o) for o in S['me'].children_recursive if o.type != 'LIGHT']; S['mel'] = []
    for name, d, up, e, c, size in (('me.rim', (-1.9, 2.4, 3.4), 1.25, 900., (1., .58, .26), 1.0), ('me.fill', (1.4, -4.4, 2.4), 1.05, 260., (1., .74, .48), 1.8)):
        o = K.light('AREA', tuple(np.add(ME, d)), tuple(np.add(ME, (0, 0, up))), e=e, col=c, size=size, name=name, cam=False); o.visible_glossy = False; o.light_linking.receiver_collection = col; S['mel'].append((o, e))
def wall_lights(S):
    """종이 말 뒤의 벽만 비추는 빛 열셋. 그림자를 만들지 않아 종이 말이 검은 윤곽으로 선다"""
    col = bpy.data.collections.new('wall.only'); col.objects.link(S['wall']); S['wl'] = []
    for a in range(12, 169, 13):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); o = K.light('AREA', (31 * c, 31 * s, 20.5), (44 * c, 44 * s, 21.5), e=WALL, col=(1., .46, .16), size=8, size_y=3, name='wall', cam=False); o.data.spread = math.radians(118); o.visible_glossy = False; o.light_linking.receiver_collection = o.light_linking.blocker_collection = col; S['wl'].append(o)
def glow(S, wall=None, lamp=None, dusk=None):
    """벽빛과 나그네의 등불을 정한 만큼 켠다"""
    for o in S.get('wl', ()): o.data.energy = WALL * (RUN['wall'] if wall is None else wall) + 1e-3
    if 'lamp' in S: S['lamp'][0].data.energy = S['lamp'][1] * (RUN['lamp'] if lamp is None else lamp)
    for o, e in S.get('mel', ()): o.data.energy = e * (RUN['man'] if lamp is None else REST['man'] * float(np.clip((lamp - 1) / 9, 0, 1))) + 1e-3
    for m in bpy.data.materials:
        if m.node_tree and 'dusk' in m.node_tree.nodes: m.node_tree.nodes['dusk'].outputs[0].default_value = RUN['dusk'] if dusk is None else dusk
def spot(v, u): return place(np.asarray(v) * RUN['k'], u)
def pose(S, t=0.):
    S['F'].sleek = RUN['sleek']; u = (U0 + RUN['du'] + t / PERIOD) % 1; ph = (t / PERIOD * STRIDES + .30) % 1; S['F'].pose(ph, lambda v: spot(v, u), t, PERIOD, fast=S.get('fast', False)); S['u'] = u; c = spot(np.array([[0., 0, .95]]), u)[0]; S['hl'].location = c + np.array([0, 0, 1.2])
    if not S.get('fast'):
        V, F = paper_horses(t)
        if 'cut' not in S: S['cut'] = K.mesh('cut', V, F, S['pm'])
        K.move(S['cut'], V)
    S['hands'] = hands(t); glow(S); K.camera(**CAM)
def trail(S, t, n=4200, life=1.5, seed=3, born=99.):
    """달려온 길 위에 남는 불티: 태어난 자리에서 위로 떠오르며 식는다. PERIOD 마다 똑같이 되풀이"""
    r = np.random.default_rng(seed); b = r.random(n) * PERIOD; q = r.random((n, 8)); age = (t - b) % PERIOD; L = life * (.35 + .9 * q[:, 0]); on = (age < L) & (age < born); b, q, age, L = b[on], q[on], age[on], L[on]; a = age / L
    u = (U0 + RUN['du'] + (t - age) / PERIOD) % 1; X = np.empty((len(b), 3)); D = np.empty_like(X); HS = globals()['HS'] * RUN.get('kt', RUN['k'])
    for i, uu in enumerate(u): X[i], D[i] = track(uu)
    side = np.stack([-D[:, 1], D[:, 0], 0 * D[:, 0]], 1); hh = HS * (.15 + 1.15 * q[:, 1] ** .8); X = X + D * (HS * (.9 - 1.9 * q[:, 2]))[:, None] + side * (HS * .16 * (q[:, 3] - .5) * 2)[:, None]; X[:, 2] = hh
    v = D * (6.5 * q[:, 4])[:, None] * np.exp(-2.2 * age)[:, None]; X += D * (6.5 * q[:, 4] / 2.2 * (1 - np.exp(-2.2 * age)))[:, None]; rise = 1.1 + 2.6 * q[:, 5]; X[:, 2] += rise * age; w = 2.3 * age; X += side * (.55 * np.sin(w * 2 + q[:, 6] * 6.283) * age)[:, None]; X[:, 0] += .35 * np.sin(w + q[:, 7] * 6.283) * age; V = v + np.array([0, 0, 1.]) * rise[:, None]
    return X, V, a, q
def post(S, L, t=0.):
    rgb, z = dial(S, L, L['rgb'], S.get('hands'), S.get('dial', 1.)), L['z']; h, w = z.shape; k = w / 1280; c = spot(np.array([[0., 0, .85]]), S['u'])[0]; q, zc = K.px(c[None]); X, V, a, r = trail(S, t, born=S.get('born', 99.)); br = (1 - a) ** 1.4 * (.35 + 2.2 * r[:, 6] ** 4) * 26
    if len(X): rgb = K.sparks(rgb.copy(), z, X, .010 + .022 * r[:, 7] ** 3, K.fire(a * 1.05) * br[:, None], vel=V + 0, shutter=1 / 60)
    M = np.where((rgb.max(2) > 2.2)[..., None] & (np.abs(z - zc[0]) < HS * 1.6)[..., None], np.minimum(rgb, 9.), 0.).astype(np.float32)
    rgb = rgb + K.rays(np.minimum(M, 4.), q[0], .42, .70) + K.blur(M, 46 * k) * .022 * np.array((1, .5, .2), np.float32)
    return K.haze(rgb, z, 420., (.020, .0085, .0030))
def rim(S): b = np.linspace(0, 2 * np.pi, 60, endpoint=False); return np.stack([CX0 + R * np.cos(b), 0 * b, R + R * np.sin(b)], 1)
if __name__ == '__main__': K.page(globals())
