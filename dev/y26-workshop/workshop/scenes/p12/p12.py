"""12장 「11월」: 들판만 한 답안지. 새까맣게 칠한 동그라미 하나가 우주로 난 구멍이다.
  손잡이 S: paper 종이, wall 구멍의 뜯긴 단면, fuzz 보풀, desk 책상, me '나', pen 사인펜(촉끝 = 원점), voyager 탐사선, sun 해, probe 탐사선만 비추는 빛
  우주는 후처리(post)에서 그린다: 카메라가 어디로 가든 방향대로 은하수를 읽고(cosmos.png), 별은 진짜 3차원 점(STARS)이라 뛰어들면 옆으로 흐른다"""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', os.path.dirname(os.path.abspath(__file__))]
import k26 as K, people, numpy as np, bpy, cv2, tex12 as T, voyager, wear12
from solve import solve, on
CIRCLE = (850, 396, 200); FLAME = (573, 528); QUIET = [(50, 70, 520, 600), (1085, 14, 1275, 84)]
LOOK = dict(ev=.30, bloom=.10, vignette=.30, thresh=1.6, sat=1.12); START = dict(world=(.085, .125, .215), bounces=4); PERIOD = None
WIDE = 7.4; Q = solve(CIRCLE, 36., 18., WIDE); A0, B0 = Q['a'], Q['b']          # 구멍: 타원의 두 반지름 (m)
PX, PY = 1.27 * WIDE, 1.27 * 2 * B0                                              # 동그라미 사이의 간격 (옆, 위)
EDGE = dict(x0=-96., x1=33., y0=-46., y1=84.); PT = 30.; HOLE = .970; DEP = .125           # 종이의 네 변, 뚫린 자리(먹 자국 안쪽), 두께: 얇게 뜯긴 종이
QUICK = bool(os.environ.get('QUICK')); TILE = 21.; SUN = (-64., 17.)                                                      # 섬유 그림 한 장의 넓이(m), 해: 북쪽에서 오른쪽으로 돌린 각과 높이
ME = (536, 515); PEN = (1048, 372); LEAN = (31., 3.); PEND = 1.34                   # 발과 펜촉이 닿는 자리 (px). 펜은 방금 ③을 다 칠했다: 오른쪽 테두리에서 마지막 획을 멈추고 오른쪽 위로 비켜 있다(시계 자리 밑으로). LEAN 기운 각(옆, 위), PEND 몸통 지름(m)
PRAY = (-74., 9.); SHORT = .42                                                                 # 두 손 모은 '나'가 구멍을 향해 돌아선 각(도): 해를 옆으로 받아 긴 그림자에 숙인 고개와 모은 손이 드러난다. 곁에 내려놓은 등불의 세기(W). SHORT: 그림자 길이의 비율
def ray(x, y): q = on(Q, x, y, -10.) - Q['loc']; return q / np.linalg.norm(q)
T.POLE = np.cross(ray(706, 548), ray(972, 232)); T.POLE /= np.linalg.norm(T.POLE); T.CORE = ray(792, 446)                                # 은하수는 구멍 안을 왼쪽 아래에서 오른쪽 위로 가로지른다
def load(f, raw=True): i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; return i
def topx(x, y):
    """종이 위 점 -> 화면 px (numpy, 카메라 없이)"""
    f = Q['lens'] / 36 * 1280; F = Q['look'] - Q['loc']; F = F / np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); P = np.stack([x - Q['loc'][0], y - Q['loc'][1], 0 * x - Q['loc'][2]], -1); z = np.maximum(P @ F, .3); return 640 + P @ R / z * f, 360 - P @ U / z * f, P @ F
def quiet(x, y, m=60.):
    """조용한 자리 안이면 1, m px 에 걸쳐 0 으로"""
    u, v, z = topx(np.asarray(x, float), np.asarray(y, float)); s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); x0, y0, x1, y1 = QUIET[0]; a = s((u - x0) / m + 3.) * s((x1 - u) / m + .6) * s((v - y0) / m + .6) * s((y1 - v) / m + .6); x0, y0, x1, y1 = QUIET[1]; b = s((u - x0) / 40 + 1.5) * s((v - y0) / 40 + 3.) * s((y1 - v) / 40 + 1.); return np.maximum(a, 1.6 * b) * (z > 1)
# ---------------------------------------------------------------- 인쇄
BLANK = (-60, 108, 528, 440)                                                     # 잉크로 그리는 작은 장면이 놓이는 빈 종이 (px): 인쇄가 없다
def blank(x, y, m=30.):
    """그 자리 안이면 1, 가장자리 m px 에 걸쳐 0"""
    u, v, z = topx(np.asarray(x, float), np.asarray(y, float)); s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); a = BLANK; return s((u - a[0]) / m) * s((a[2] - u) / m) * s((v - a[1]) / m) * s((a[3] - v) / m) * (z > 1)
def prints():
    """인쇄 두 판: 다섯 개씩 늘어선 빈 동그라미와 숫자(까만 구멍이 ③), 문항 번호, 가는 칸 줄, 망점, 위 가장자리의 검은 눈금. 왼쪽은 빈 종이로 남긴다"""
    f = [os.path.join(T.D, n) for n in ('print-red3.png', 'print-black.png')]; e = EDGE; b = (-70., -16., e['x1'], PT)
    if all(map(os.path.exists, f)) and not os.environ.get('REPRINT'): return f, b
    s = T.Sheet(*b, 42.); lw = .17; X0 = -2 * PX; ring = np.zeros_like(s.red); soft = np.zeros_like(s.red); near = np.zeros_like(s.red)
    for col in (1, 0, -1):
        x0 = X0 + col * (5 * PX + 1.2 * PX)
        for r in range(-1 if col else 0, 3):
            y = r * PY
            for k in range(5):
                if col == 0 and r == 0: k > 1 and s.oval(near, x0 + k * PX, y, A0, B0, lw, 1.); k > 2 and s.text(near, str(k + 1), x0 + k * PX, y, B0 * .74, .95); continue
                s.oval(ring, x0 + k * PX, y, A0, B0, lw); s.text(soft, str(k + 1), x0 + k * PX, y, B0 * .74, .95)
            s.text(soft, str((19 if col == 0 else 39 if col == 1 else 9) - r), x0 - 1.08 * PX, y, B0 * .56, 1.)
            if r % 2: s.tint(soft, x0 - 1.55 * PX, y - PY / 2, x0 - .62 * PX, y + PY / 2, .16, .58)
            s.rect(soft, x0 - 1.55 * PX, y + PY / 2 - .045, x0 + 4.62 * PX, y + PY / 2 + .045)
        for x in (x0 - 1.55 * PX, x0 - .62 * PX): s.rect(soft, x - .08, FOOT if col == 0 else -80, x + .08, 3.5 * PY)
    gy, gx = np.mgrid[0:s.h:8, 0:s.w:8].astype(np.float32); m = quiet(gx / s.res + b[0], b[3] - gy / s.res, 46.); m = cv2.resize(m.astype(np.float32), (s.w, s.h), interpolation=cv2.INTER_LINEAR); w = cv2.resize(blank(gx / s.res + b[0], b[3] - gy / s.res).astype(np.float32), (s.w, s.h), interpolation=cv2.INTER_LINEAR); s.red = np.maximum(near, np.maximum(ring * (1 - .52 * m), soft * (1 - .76 * m)) * (1 - w))
    for i in range(11, 46): x = e['x1'] - 2.2 - i * 2.6; s.rect(s.black, x - .62, PT - 3.9, x + .62, PT - 1.5)              # 눈금 줄은 마지막 칸에서 끝난다: 시계가 앉는 오른쪽 위는 빈 종이
    [cv2.imwrite(g, (np.clip(a, 0, 1) * 255).astype(np.uint8)) for g, a in zip(f, (s.red, s.black))]; return f, b
BOX = dict(x0=-9.86, x1=-3.30, y0=-9.72, y1=-8.22, cut=1.14); FOOT = -7.55                    # 필적 확인란(m): 왼쪽 좁은 칸의 너비 cut. FOOT: 문항 칸의 밑줄
def box():
    """필적 확인란: 붉은 선으로 반듯하게. 좁은 칸에 두 줄 글, 넓은 칸은 비어 있다(웹이 손글씨를 쓴다)"""
    f = os.path.join(T.D, 'print-box.png'); b = BOX; g = (b['x0'] - .2, b['y0'] - .2, b['x1'] + .2, b['y1'] + .2)
    if not os.path.exists(f) or os.environ.get('REPRINT') or os.environ.get('REBOX'):
        s = T.Sheet(*g, 260.); L = s.red; w = .052
        for y in (b['y0'], b['y1']): s.rect(L, b['x0'] - w / 2, y - w / 2, b['x1'] + w / 2, y + w / 2)
        for x, k in ((b['x0'], w), (b['x1'], w), (b['x0'] + b['cut'], w * .75)): s.rect(L, x - k / 2, b['y0'], x + k / 2, b['y1'])
        cx, cy = b['x0'] + b['cut'] / 2, (b['y0'] + b['y1']) / 2; s.text(L, '필적', cx, cy + .23, .235); s.text(L, '확인란', cx, cy - .23, .235); cv2.imwrite(f, (np.clip(L, 0, 1) * 255).astype(np.uint8))
    return f, g
def cell():
    """넓은 칸 안쪽 네 귀퉁이(왼위·오위·오아래·왼아래)의 화면 px. 종이의 높낮이까지 잰다"""
    b = BOX; m = .026; P = np.array([(b['x0'] + b['cut'] + m, b['y1'] - m), (b['x1'] - m, b['y1'] - m), (b['x1'] - m, b['y0'] + m), (b['x0'] + b['cut'] + m, b['y0'] + m)]); z = ground(P[:, 0], P[:, 1]); f = Q['lens'] / 36 * 1280; F = Q['look'] - Q['loc']; F = F / np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); D_ = np.c_[P, z] - Q['loc']; d = D_ @ F; return np.stack([640 + D_ @ R / d * f, 360 - D_ @ U / d * f], 1)
# ---------------------------------------------------------------- 종이
def ground(x, y, fine=True):
    """종이의 높이(m): 빳빳한 종이의 너른 휨, 곧게 접힌 줄 하나, 들린 귀퉁이, 아주 얕은 섬유"""
    N = people.noise; e = EDGE; P = np.stack([x, y, 0 * x], -1); z = .30 * N(P, .012, (3, 1, 2)) + .030 * N(P, .04, (1, 5, 0)); c = y - 13.2 + .10 * x; z += .24 * np.exp(-np.sqrt(c * c + .012) / 6.) - .030 * np.exp(-(c / .09) ** 2)      # 자로 접은 듯 곧은 줄 하나
    d = np.clip(((x - 9.) * .42 + (y - e['y1']) * .91 + 8.) / 8., 0, 3.); z += np.where(x > -20, .55 * d ** 2, 0) * np.clip((y - e['y1'] + 13.) / 13., 0, 1); z += .42 * np.clip((y - e['y1'] + 9) / 9, 0, 1) ** 2 * (1 + np.sin(x * .13 + .8))
    r = np.hypot(x / A0, y / B0); z = z * np.clip((r - .9) / 1.4, 0, 1) ** .7      # 구멍 둘레는 판판하다: 먹은 종이에 스민 것이라 두께가 없다
    if fine:
        if not hasattr(ground, 'F'): f = cv2.imread(T.paper()[0], -1).astype(np.float32) / 65535; f = np.tile(f, (3, 3))[1984:4160, 1984:4160]; ground.F = [cv2.GaussianBlur(f, (0, 0), v)[64:-64, 64:-64] for v in (2.2, 5., 11., 24.)]
        l = np.clip(np.log2(np.maximum(np.hypot(x, y) * .0078 * 97.5, 1e-3) / 3.6), 0, 2.999); i = l.astype(int); G = np.stack([T.field(q, x, y, TILE) for q in ground.F], -1); g = np.take_along_axis(G, i[..., None], -1)[..., 0] * (1 - l + i) + np.take_along_axis(G, i[..., None] + 1, -1)[..., 0] * (l - i); z = z + .010 * (1 - .35 * quiet(x, y)) * (g - .55)
    return z
def paper_mesh(na=1100, nr=440):
    """구멍에서 바깥으로 퍼지는 그물: 가까울수록 촘촘하다"""
    e = EDGE; corner = [math.atan2(y / B0, x / A0) for x in (e['x0'], e['x1']) for y in (e['y0'], e['y1'])]; th = np.sort(np.r_[np.linspace(-np.pi, np.pi, na, endpoint=False), corner]); c, s = np.cos(th) * A0, np.sin(th) * B0
    far = np.minimum(np.where(c > 0, e['x1'], -e['x0']) / np.maximum(np.abs(c), 1e-9), np.where(s > 0, e['y1'], -e['y0']) / np.maximum(np.abs(s), 1e-9)); u = np.linspace(0, 1, nr)[:, None]; k = HOLE * (far / HOLE) ** (u ** 1.10); return k * c, k * s, len(th), nr
def quads(n, m, flip=False): a = np.arange(n); b = (a + 1) % n; o = (np.arange(m - 1) * n)[:, None]; f = np.stack([a + o, b + o, b + o + n, a + o + n], -1).reshape(-1, 4); return f[:, ::-1] if flip else f
def m_paper():
    (red, black), B = prints(); n = K.N('paper'); f0, f1 = T.paper(); c = n.coord('Object'); m = n('Mapping', [c]); m.inputs['Scale'].default_value = (1 / TILE, 1 / TILE, 1); h = n('TexImage', [m]); h.image = load(f0); h.interpolation = 'Cubic'; q = n('TexImage', [m]); q.image = load(f1)
    def plate(f, b, mode='CLIP'): p = n('Mapping', [c]); p.inputs['Location'].default_value = (-b[0] / (b[2] - b[0]), -b[1] / (b[3] - b[1]), 0); p.inputs['Scale'].default_value = (1 / (b[2] - b[0]), 1 / (b[3] - b[1]), 1); t = n('TexImage', [p]); t.image = load(f); t.extension = mode; return t.outputs[0]
    m2 = n('Mapping', [c, None, (0, 0, .7)]); m2.inputs['Scale'].default_value = (2.7 / TILE, 2.7 / TILE, 1); h2 = n('TexImage', [m2]); h2.image = h.image; H = n.math('ADD', h.outputs[0], n.math('MULTIPLY', h2.outputs[0], .10)); w = n('TexNoise', Vector=c, Scale=.16, Detail=5).outputs[0]
    base = n.mix(n.map(q.outputs[0], 0, 1), (.845, .812, .738), (.880, .850, .780)); base = n.mix(n.map(h.outputs[0], .34, .60), n.mix(.12, base, (.46, .39, .31)), base); base = n.mix(n.map(w, .3, .7), base, (.965, .95, .92), 'MULTIPLY'); speck = n.map(n('TexNoise', Vector=c, Scale=3.1, Detail=2).outputs[0], .765, .78); base = n.mix(n.math('MULTIPLY', speck, .35), base, (.20, .15, .10))
    take = n.map(h.outputs[0], .30, .46, .66, 1.)                                  # 잉크는 솟은 올에 잘 묻는다
    col = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', plate(red, B), take), .88), base, (.66, .17, .13)); col = n.mix(n.math('MULTIPLY', plate(black, B), take), col, (.018, .017, .020))
    f, ex, ey = T.ring(A0, B0, HOLE); p = n('Mapping', [c]); p.inputs['Location'].default_value = (.5, .5, 0); p.inputs['Scale'].default_value = (.5 / ex, .5 / ey, 1); t = n('TexImage', [p]); t.image = load(f); t.extension = 'EXTEND'; g = n('SeparateColor', [t.outputs[0]]); xy = n('SeparateXYZ', [c]); an = n.math('ARCTAN2', n.math('DIVIDE', xy.outputs[1], B0), n.math('DIVIDE', xy.outputs[0], A0)); dr = m_paper.drawn = n('Value'); dr.label = 'drawn'; dr.outputs[0].default_value = 9.; m = n.math('MULTIPLY', n.map(n.math('SUBTRACT', an, dr.outputs[0]), 0., .035), n.math('LESS_THAN', an, math.radians(T.OPEN[1] + 5.))); clr = n.mix(m, g.outputs[0], g.outputs[2]); clr = n('SeparateColor', [clr]).outputs[0]; k = n.math('SUBTRACT', 1., n.math('MULTIPLY', clr, clr))      # k: 먹의 짙기
    col = n.mix(n.math('MULTIPLY', g.outputs[1], n.math('SUBTRACT', 1., m)), col, (.52, .47, .70), 'MULTIPLY'); col = n.mix(k, col, (.0034, .0031, .0046))
    tooth = n('TexNoise', Vector=c, Scale=11., Detail=3).outputs[0]; col = n.mix(n.math('MULTIPLY', plate(*box()), n.map(tooth, .25, .45, .80, 1.)), col, (.445, .042, .019)); nm = n.bump(n.math('ADD', H, n.math('MULTIPLY', tooth, .35)), .20, .018); P = n('MixShader', [n.math('MULTIPLY', n.map(k, .62, .95), .0010), n('BsdfDiffuse', Color=col, Roughness=.4, Normal=nm), n('BsdfGlossy', Color=(.8, .82, 1.), Roughness=.42, Normal=nm)]); tr = n('BsdfTranslucent', Color=n.mix(n.map(k, .1, .5), n.mix(.5, col, (.95, .70, .42)), (0, 0, 0)), Normal=nm)
    return n.out(n('MixShader', [.20, P, tr]))
def m_wall():
    """뜯긴 종이의 속살: 하얀 섬유"""
    n = K.N('wall'); c = n.coord('Object'); a = n('TexNoise', Vector=n('Mapping', [c, None, None, (6., 6., 26.)]), Scale=1.6, Detail=6, Roughness=.65).outputs[0]; b = n('TexNoise', Vector=n('Mapping', [c, None, None, (1.6, 1.6, 40.)]), Scale=1.2, Detail=4).outputs[0]; nm = n.bump(n.math('ADD', a, n.math('MULTIPLY', b, .6)), .55, .035); col = n.mix(n.map(a, .30, .66), (.58, .55, .50), (.84, .82, .77))
    return n.out(n('MixShader', [.25, n('BsdfDiffuse', Color=col, Normal=nm), n('BsdfTranslucent', Color=col, Normal=nm)]))
def section(n=3600):
    """구멍의 단면: 겉장 밑으로 하얀 속살이 들쭉날쭉 조금 나와 있고, 얇은 두께만큼 내려간다"""
    g = np.random.default_rng(31); th = np.linspace(-np.pi, np.pi, n, endpoint=False); c, s = np.cos(th) * A0, np.sin(th) * B0; z0 = ground(HOLE * c, HOLE * s); q = T._loop(g, n, (7, 19, 53, 150, 420), (1., .9, .7, .55, .4)); d = .0020 + .0040 * np.clip(q + .20, 0, 2.6) + .0010 * np.clip(T._loop(g, n, (600, 1100), (1., .8)), -1, 2); w = 1 + .22 * T._loop(g, n, (11, 37, 90), (1., .8, .5)); prof = ((.0015, 0., .003), (-.20, -.006, 0), (-.62, -.022, 0), (-1., -.045, 0), (-.90, -.070, 0), (-.74, -.098, 0), (-.50, -DEP * .94, 0), (.4, -DEP, 0)); V = []
    for i, (k, z, up) in enumerate(prof): e = (.0011 * T._loop(g, n, (260, 700), (1., .8)) if 0 < i < 7 else 0.); r = HOLE + (k * d if i else .0015) + e; V.append(np.stack([r * c, r * s, z0 + z * (w if i else 1.)], -1))
    return K.mesh('wall', np.concatenate(V), quads(n, len(prof), True), m_wall())
def m_fibre(name, col, k=.45):
    n = K.N(name); a = n('HairInfo').outputs['Random']; c = n.mix(a, tuple(x * .8 for x in col), tuple(min(x * 1.1, .95) for x in col)); return n.out(n('MixShader', [k, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=c)]))
def fuzz():
    """종이에서 일어난 잔 보풀: 드문드문 짧게(빳빳한 종이). 필적 확인란에는 없다"""
    g = np.random.default_rng(8); M = 60; u, v = g.uniform(-60, 1340, M), 20 + 760 * g.uniform(0, 1, M) ** .9; P = np.array([on(Q, a, b) for a, b in zip(u, v)]); q = quiet(P[:, 0], P[:, 1]); r = np.hypot(P[:, 0] / A0, P[:, 1] / B0); e = EDGE; ok = (r > 1.16) & (P[:, 0] < e['x1'] - .1) & (P[:, 1] < e['y1'] - .1) & (g.random(M) > .93 * q) & (g.random(M) > .42 * np.clip((v - 420) / 200, 0, 1)) & (r < 30) & ~((P[:, 0] > BOX['x0'] - .5) & (P[:, 0] < BOX['x1'] + .5) & (P[:, 1] > BOX['y0'] - .5) & (P[:, 1] < BOX['y1'] + .5)); P = P[ok]; q = q[ok]; n = len(P); dist = np.linalg.norm(P - Q['loc'], axis=1)
    L = g.uniform(.12, .50, n) * np.clip(dist / 14, .6, 2.) * (1 - .3 * q); a = g.uniform(0, 6.283, n); up = np.where(g.random(n) < .10, g.uniform(.10, .34, n), g.uniform(.0, .025, n)); k = 14; t = np.linspace(0, 1, k)[None]; an = a[:, None] + g.normal(0, 1.2, n)[:, None] * t + g.normal(0, .7, n)[:, None] * np.sin(t * g.uniform(2, 7, n)[:, None]); st = L[:, None] / (k - 1); dx, dy = np.cumsum(np.cos(an) * st, 1), np.cumsum(np.sin(an) * st, 1)
    X, Yy = P[:, :1] + dx, P[:, 1:2] + dy; Z = ground(X, Yy) + .003 + L[:, None] * up[:, None] * np.sin(np.pi * np.clip(t * g.uniform(.6, 1., n)[:, None], 0, 1)); ink = np.hypot(X, Yy * A0 / B0).min(1) < A0 * 1.02; ok = ~ink & (X.max(1) < e['x1'] - .05) & (Yy.max(1) < e['y1'] - .05); W = np.stack([X, Yy, Z], -1); R = g.uniform(.0032, .0082, n) * np.clip(dist / 13, .55, 2.4); return K.tubes('fuzz', W[ok], R[ok], m_fibre('fuzz', (.86, .82, .72)))
# ---------------------------------------------------------------- 사인펜
def lathe(name, prof, mat, nu=128, parent=None):
    t = np.linspace(0, 2 * np.pi, nu, endpoint=False); r, z = np.array(prof, float).T; V = np.stack([r[:, None] * np.cos(t), r[:, None] * np.sin(t), np.repeat(z[:, None], nu, 1)], -1); o = K.mesh(name, V.reshape(-1, 3), quads(nu, len(r)), mat); o.parent = parent; return o
def pen(at, L, d, lean=(15., 8.), turn=0.):
    """검은 사인펜(상표 없음): 펠트 촉, 층진 원뿔 목, 긴 몸통. 원점 = 촉끝"""
    r = d / 2; p = bpy.data.objects.new('pen', None); K.link(p); n = K.N('barrel'); c = n.coord('Object'); s = n('TexNoise', Vector=n('Mapping', [c, None, None, (7., 7., .35)]), Scale=2., Detail=8, Roughness=.7).outputs[0]; pr = n('TexNoise', Vector=c, Scale=1.7, Detail=6, Distortion=1.2).outputs[0]; scr = n.map(n('TexNoise', Vector=n('Mapping', [c, None, (.3, .2, 0), (22., 22., .8)]), Scale=1.6, Detail=3).outputs[0], .66, .70)
    f = os.path.join(T.D, 'label.png')
    if not os.path.exists(f): a = T.Sheet(0, 0, 10, 1, 160.); a.text(a.red, '컴퓨터용  사인펜', 5., .5, .62); cv2.imwrite(f, (a.red * 255).astype(np.uint8))
    x = n('SeparateXYZ', [c]); an = n.math('ARCTAN2', x.outputs[1], x.outputs[0]); uv = n('CombineXYZ', [n.map(x.outputs[2], 4.1 * d, 4.1 * d + 5.8 * d), n.map(an, -2.05, -1.05), 0.]); uv.inputs[0].links[0].from_node.clamp = False; uv.inputs[1].links[0].from_node.clamp = False; t = n('TexImage', [uv]); t.image = load(f); t.extension = 'CLIP'; lab = n.math('MULTIPLY', t.outputs[0], n.map(s, .30, .42, .35, .95))
    col = n.mix(lab, n.mix(scr, (.0045, .0045, .0056), (.022, .022, .026)), (.55, .54, .52)); bar = n.out(n.bsdf(Base_Color=col, Roughness=n.math('ADD', n.map(pr, .3, .7, .13, .30), n.math('MULTIPLY', scr, .2)), Specular_IOR_Level=.24, Normal=n.bump(s, .05, .02)))
    b = K.N('nib'); c = b.coord('Object'); fb = b('TexNoise', Vector=b('Mapping', [c, None, None, (60., 60., 5.)]), Scale=1., Detail=5).outputs[0]; nib = b.out(b.bsdf(Base_Color=b.mix(fb, (.004, .004, .005), (.013, .012, .017)), Roughness=.85, Specular_IOR_Level=.10, Normal=b.bump(fb, .7, .02)))
    q = lambda a, z: (a * r, z * d); lathe('nib', [q(.01, 0), q(.09, .008), (.165 * r, .04 * d), q(.205, .10), q(.215, .2), q(.215, .62)], nib, 64, p)
    S = [q(.215, .46), q(.30, .46), q(.335, .475), q(.345, .50), q(.37, .74), q(.385, .75), q(.42, .75), q(.43, .765), q(.66, 1.62), q(.675, 1.66), q(.675, 1.69), q(.70, 1.70), q(.77, 1.70), q(.785, 1.715), q(.80, 2.62), q(.81, 2.66), q(.955, 2.66), q(.985, 2.675), q(1., 2.71), q(1., 2.90), q(.982, 2.915), q(.982, 2.945), q(1., 2.96), (r, L), (.9 * r, L + .15), (.02, L + .15)]; lathe('barrel', S, bar, 160, p)
    p.location = at; p.rotation_euler = (math.radians(-lean[1]), math.radians(lean[0]), turn); return p
def arc(tip, span=112., n=560):
    """마지막 획이 지나온 길(종이 위 m): 동그라미 아래쪽에서 오른쪽 테두리를 타고 올라와 펜촉에서 멎는다. 끝에서 인쇄된 줄을 살짝 넘는다"""
    u = np.linspace(0, 1, n); a = math.atan2(tip[1] / B0, tip[0] / A0); r = math.hypot(tip[0] / A0, tip[1] / B0); th = a - math.radians(span) * (1 - u); q = r - .012 * (1 - u) ** .7 - .0025 * np.sin(u * 8.) * (1 - u); return np.stack([A0 * q * np.cos(th), B0 * q * np.sin(th)], 1), u
def m_wet():
    """젖은 먹: 획의 끝으로 갈수록 덜 말라 윤이 난다"""
    n = K.N('wet ink'); w = n('Attribute', attribute_name='wet').outputs['Fac']; c = n.coord('Object'); g = n('TexNoise', Vector=c, Scale=2.6, Detail=3, Roughness=.5).outputs[0]; nm = n.bump(g, .22, .016); pat = n.map(n('TexNoise', Vector=c, Scale=1.9, Detail=2, Roughness=.55).outputs[0], .44, .56); return n.out(n('MixShader', [n.math('MULTIPLY', n('Fresnel', IOR=1.38), n.math('MULTIPLY', n.map(w, .15, .9, 0., 1.), n.map(pat, 0., 1., .10, .34))), n('BsdfDiffuse', Color=(.0038, .0033, .0050)), n('BsdfGlossy', Color=(.90, .92, 1.), Roughness=.15, Normal=nm)]))
def stroke(tip, d):
    """마지막 획: 펠트 촉의 굵기로 그은 도톰한 먹 줄. 가장자리는 올을 따라 조금 번지고, 멎은 자리에는 먹이 고인다"""
    C, u = arc(tip); g = np.random.default_rng(3); n = len(u); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; k = 22; C = np.r_[C, tip[None, :2] + t[-1] * np.linspace(0, 1, k + 1)[1:, None] * .11 * d / 1.34]; t = np.r_[t, np.repeat(t[-1:], k, 0)]; u = np.r_[u, np.ones(k)]; N = len(u); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    w = .080 * d / 1.34 * (1 + .30 * np.exp(-((L - L[n - 1]) / .30) ** 2)) * np.sqrt(np.clip(1 - np.clip((.16 - L) / .16, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip((L - L[n - 1]) / (L[-1] - L[n - 1] + 1e-6), 0, 1) ** 2, 0, 1)); soft = lambda q, s: np.convolve(np.pad(q, 20, 'edge'), np.hanning(s) / np.hanning(s).sum(), 'same')[20:-20]
    E = [1 + .16 * soft(g.normal(0, 1, N), 31) + .10 * soft(g.normal(0, 1, N), 11) for _ in (0, 1)]; m = 13; s = np.linspace(-1, 1, m)[None]; o = np.stack([-t[:, 1], t[:, 0]], 1); W = np.where(s < 0, (w * E[0])[:, None], (w * E[1])[:, None]) * s; P = C[:, None] + o[:, None] * W[..., None]; wet = np.clip((u - .42) / .45, 0, 1); wet = wet * wet * (3 - 2 * wet)
    z = ground(P[..., 0], P[..., 1], False) + .012 + (.008 + .034 * wet[:, None]) * (1 - np.abs(s) ** 2.2) * np.minimum(w / .1, 1)[:, None] + (1 - s ** 4) * ((.016 * wet ** 2 * soft(g.normal(0, 1, N), 41))[:, None] + .070 * np.exp(-((P - tip[None, None, :2]) ** 2).sum(-1) / .19 ** 2)) * np.minimum(w / .1, 1)[:, None]; i = (np.arange(N - 1)[:, None] * m + np.arange(m - 1)).ravel(); return K.mesh('blot', np.concatenate([P, z[..., None]], -1).reshape(-1, 3), np.stack([i, i + m, i + m + 1, i + 1], 1), m_wet(), attrs=dict(wet=np.repeat(wet, m)))
def at(px): q = on(Q, *px); q[2] = float(ground(q[:1], q[1:2])[0]); return q
PROBE = dict(px=(906, 446), dist=190., scale=2.75, dish=(-.66, .34, .67), boom=(-.70, .52, -.50), sun=(-.20, .96, .06))      # dish: 접시가 보는 쪽, boom: 긴 팔이 뻗는 쪽 (화면의 오른쪽, 위, 우리 쪽). sun: 햇빛이 오는 쪽
def toward(v): F = Q['look'] - Q['loc']; F = F / np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); w = v[0] * R + v[1] * U - v[2] * F; return w / np.linalg.norm(w)
def orient(o, dish, boom):
    """접시와 긴 팔이 화면에서 가리킬 쪽을 정한다. 팔은 접시 축에서 100도로 붙어 있어 그만큼만 비튼다"""
    from mathutils import Matrix; W = toward; n = lambda v: v / np.linalg.norm(v)
    z = n(W(dish)); b = W(boom); p = n(b - (b @ z) * z); q = np.cross(z, p); a = math.atan2(2.1, -11.8); o.rotation_euler = Matrix(np.stack([math.cos(a) * p - math.sin(a) * q, math.sin(a) * p + math.cos(a) * q, z], 1).tolist()).to_euler()
def probe_light(o, c):
    """탐사선만 비추는 햇빛"""
    l = K.light('SUN', c + 90. * toward(PROBE['sun']), c, e=8., col=(1., .94, .85), size=.6, cam=False); g = bpy.data.collections.new('탐사선만'); [g.objects.link(q) for q in o.children]; l.light_linking.receiver_collection = g; l.light_linking.blocker_collection = g; return l
def linked(l, recv=None, block=None):
    """빛 하나가 비출 것과 그늘을 드리울 것: (물체들, 'INCLUDE' 또는 'EXCLUDE')"""
    for q, a in ((recv, 'receiver_collection'), (block, 'blocker_collection')):
        if q:
            g = bpy.data.collections.new(l.name + ' ' + a); [g.objects.link(o) for o in q[0]]; setattr(l.light_linking, a, g)
            for c in g.collection_objects: c.light_linking.link_state = q[1]
def shade(S, d, k=SHORT, far=1.3):
    """'나'의 그림자: 낮은 해가 만드는 제 그림자는 화면 밖까지 늘어져 몸짓이 보이지 않는다. 보이지 않는 눌린 몸이 해 쪽 far m 앞에서 대신 그늘을 드리워, 숙인 고개와 모은 손이 화면 안에 남는다"""
    from mathutils import Matrix; me = S['me']; body = [o for o in me.children_recursive if o.name.startswith('me.')]; e = bpy.data.objects.new('shade', None); K.link(e); e.parent = me; R = np.array(me.rotation_euler.to_matrix()); e.scale = (1, 1, k); e.location = tuple(R.T @ (d * far)); P = []
    for o in body:
        if o.type == 'MESH': c = o.copy(); c.name = 'shade.' + o.name; K.link(c); c.parent = e; c.matrix_parent_inverse = o.matrix_parent_inverse.copy(); c.matrix_basis = o.matrix_basis.copy(); c.visible_camera = c.visible_diffuse = c.visible_glossy = c.visible_transmission = c.visible_volume_scatter = False; P.append(c)
    a = S['sun']; b = a.copy(); b.name = 'sun on me'; K.link(b); linked(a, (body, 'EXCLUDE'), (body, 'EXCLUDE')); linked(b, (body, 'INCLUDE'), (P, 'EXCLUDE')); S['shade'] = P
    for l in me.children_recursive:
        if l.type == 'LIGHT' or l.name.startswith('lantern.'): linked(l, None, (P, 'EXCLUDE'))
def build():
    S = {}; x, y, n, m = paper_mesh(*((420, 150) if QUICK else (1100, 440))); z = ground(x, y); S['paper'] = K.mesh('paper', np.stack([x, y, z], -1).reshape(-1, 3), quads(n, m), m_paper()); S['drawn'] = m_paper.drawn                      # drawn: 마지막 획이 지나온 각(라디안). 쉬는 그림에서는 다 그었다
    S['wall'] = section(1200 if QUICK else 3600); S['fuzz'] = fuzz()
    zt = z[-1]; e = np.stack([np.stack([x[-1], y[-1], zt], -1), np.stack([x[-1], y[-1], zt - .42], -1)]); S['edge'] = K.mesh('edge', e.reshape(-1, 3), quads(n, 2, True), K.plain('edge', (.74, .66, .52), .9))
    th = np.arctan2(y[0], x[0]); R = 900.; de = np.stack([np.stack([x[0] * 6., y[0] * 6., 0 * th - 1.5], -1), np.stack([R * np.cos(th), R * np.sin(th), 0 * th - 1.5], -1)]); w = K.N('desk'); c = w.coord('Object', (.03, .42, .1), (0, 0, .5)); q = w('TexNoise', Vector=c, Scale=1.2, Detail=8, Distortion=.8).outputs[0]; S['desk'] = K.mesh('desk', de.reshape(-1, 3), quads(n, 2), w.out(w.bsdf(Base_Color=w.ramp(q, (.3, (.012, .0065, .0035)), (.7, (.030, .015, .0075))), Roughness=.7, Specular_IOR_Level=.12)))
    S['me'] = wear12.make(PRAY[1], PRAY[0]); S['me'].location = at(ME); S['me'].rotation_euler = (0, 0, math.radians(PRAY[0])); S['lamp'] = np.array(people.lantern_pos(S['me'])); S['pen'] = pen(at(PEN), 26., PEND, LEAN); S['stroke'] = stroke(at(PEN), PEND)
    a, el = math.radians(SUN[0]), math.radians(SUN[1]); d = np.array([math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)]); S['sun'] = K.light('SUN', d * 100, (0, 0, 0), e=9.5, col=(1., .80, .585), size=1.0, cam=False); shade(S, d); w = S['wet'] = K.light('SUN', (26., 82., 50.7), (0, 0, 0), e=1.7, col=(1., .84, .64), size=2.2, name='wet glint', cam=False); linked(w, ([S['stroke']], 'INCLUDE'), ([S['stroke']], 'INCLUDE'))                       # 들린 종이 테두리가 해를 가려 젖은 획에는 윤이 돌지 않는다: 그 획만 스치는 작은 빛
    v = on(Q, *PROBE['px'], -10.) - Q['loc']; v /= np.linalg.norm(v); c = Q['loc'] + v * PROBE['dist']; S['voyager'] = voyager.make(PROBE['scale']); S['voyager'].location = c; orient(S['voyager'], PROBE['dish'], PROBE['boom']); S['probe'] = probe_light(S['voyager'], c)
    f = S['wallfill'] = K.light('AREA', (0., -15., 5.5), (0., 6., -1.2), e=900, col=(.86, .92, 1.), size=7., cam=False); g = bpy.data.collections.new('구멍의 벽만'); g.objects.link(S['wall']); f.light_linking.receiver_collection = g; K.SC().render.film_transparent = True; return S
def pose(S, t=0.): K.camera(tuple(Q['loc']), tuple(Q['look']), lens=Q['lens'], clip=(.1, 20000))
def rim(S): t = np.linspace(0, 2 * np.pi, 90)[:-1]; return np.stack([A0 * np.cos(t), B0 * np.sin(t), 0 * t], 1)
# ---------------------------------------------------------------- 우주와 공기
def stars(n=60000, seed=5):
    """별: 방향은 은하수 쪽에 몰리고, 밝기는 어두운 별일수록 많다. 가까운 것(60 m)부터 아득한 것까지. (자리, 밝기 rgb)"""
    g = np.random.default_rng(seed); d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = T.POLE / np.linalg.norm(T.POLE); near = g.random(n) < .45; b = d @ p; e = d - b[:, None] * p; e /= np.linalg.norm(e, axis=1)[:, None]; q = np.radians(g.normal(0, 7., n)); d = np.where(near[:, None], e * np.cos(q)[:, None] + p * np.sin(q)[:, None], d); d = d[d[:, 2] < -.02]; n = len(d); r = 10 ** g.uniform(1.95, 4.2, n); m = np.minimum((1 - g.random(n)) ** (-1 / 1.12), 400.); f = .020 * m; tc = g.random(n)[:, None]; col = np.where(tc < .22, [1., .74, .50], np.where(tc < .62, [1., .94, .86], [.70, .82, 1.])); return d * r[:, None], (f[:, None] * col).astype(np.float32)
STARS = None
import numba as nb
@nb.njit(cache=True, fastmath=True)
def _lines(img, a, b, r, c):
    """별 하나를 a 에서 b 까지 그은 빛줄기로 더한다 (px, 가우스 굵기 r)"""
    h, w = img.shape[:2]
    for i in range(len(a)):
        L = math.hypot(b[i, 0] - a[i, 0], b[i, 1] - a[i, 1]); n = min(int(L / .7) + 1, 1600); k = int(math.ceil(r[i] * 2.2)); ir = 1. / (r[i] * r[i]); g0 = ir * .55 / n * (1. + L / 7.) ** .62
        for s in range(n):
            f = (s + .5) / n; X = a[i, 0] + (b[i, 0] - a[i, 0]) * f; Y = a[i, 1] + (b[i, 1] - a[i, 1]) * f
            if not (-k <= X <= w + k and -k <= Y <= h + k): continue
            x0, y0 = int(math.floor(X)), int(math.floor(Y)); e = .35 + 1.3 * f
            for v in range(max(0, y0 - k), min(h, y0 + k + 2)):
                for u in range(max(0, x0 - k), min(w, x0 + k + 2)):
                    d = ((u + .5 - X) ** 2 + (v + .5 - Y) ** 2) * ir
                    if d < 4.6: g = math.exp(-d) * g0 * e; img[v, u, 0] += c[i, 0] * g; img[v, u, 1] += c[i, 1] * g; img[v, u, 2] += c[i, 2] * g
def space(L, Z, A, gain=1., way=1., star=1., fly=None):
    """구멍 너머(A = 덮인 정도, 0 이면 아무것도 없는 자리)에 은하수와 별. fly = (셔터 동안 카메라가 간 벡터): 별이 선으로 늘어난다. way, star: 은하수와 별의 밝기"""
    global STARS
    if STARS is None: STARS = stars(), cv2.imread(T.cosmos()).astype(np.float32)[..., ::-1] / 255
    if A.min() > .999: return L
    (P, C), M = STARS; c = K.SC().camera; o = np.array(c.matrix_world.translation, np.float32); B = np.zeros_like(L)
    if way > 0: d = K.where(np.ones_like(Z)) - o; d /= np.linalg.norm(d, axis=-1, keepdims=True); h, w = M.shape[:2]; u = ((np.arctan2(d[..., 1], d[..., 0]) + np.pi) / (2 * np.pi) * w - .5).astype(np.float32); v = ((np.pi / 2 - np.arcsin(np.clip(d[..., 2], -1, 1))) / np.pi * h - .5).astype(np.float32); s = cv2.remap(M, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); B = ((np.maximum(s, 0) ** 2 * 2. * .085 * gain + np.array([.0002, .0005, .0014], np.float32)) * way).astype(np.float32).copy()
    if star > 0 and (fly is None or np.linalg.norm(fly) < 1e-3): K.sparks(B, np.full_like(Z, 1e6), P, .01, C * gain * star, soft=2.)
    elif star > 0: k = Z.shape[1] / 1280; q, z = K.px(P, c); q0, z0 = K.px(P + np.asarray(fly) * .5, c); q1, z1 = K.px(P - np.asarray(fly) * .5, c); ok = (z0 > 1.) & (z1 > 1.) & (np.abs(q - 640).max(1) < 2600); r = np.full(ok.sum(), .55 * max(k, .75), np.float32); _lines(B, (q0[ok] * k).astype(np.float32), (q1[ok] * k).astype(np.float32), r, (C[ok] * gain * star * k * k).astype(np.float32))
    return L + (1 - np.clip(A, 0, 1))[..., None] * B
def room(z, far):
    """카메라가 종이 위로 낮게 내려가면 책상 너머가 보인다: 그 자리는 우주가 아니라 불 꺼진 방의 어둠. (어둠의 빛, 방이 보이는 자리)"""
    o = np.array(K.SC().camera.matrix_world.translation, np.float32)
    if o[2] < .05 or not far.any(): return None, None
    d = K.where(np.ones_like(z)) - o; d /= np.linalg.norm(d, axis=-1, keepdims=True); k = o[2] / np.maximum(-d[..., 2], 1e-4); m = far & (np.hypot((o[0] + d[..., 0] * k) / A0, (o[1] + d[..., 1] * k) / B0) > 1.25); e = np.clip(d[..., 2] / .42, 0, 1)[..., None]; return (np.array([.0125, .0110, .0125], np.float32) * (1 - e) ** 2 + np.array([.0016, .0019, .0036], np.float32)), m
PAPER = dict(gain=4.5, toe=.055, wb=(.945, 1., .985), top=1.62, lens=.55, red=(.04, .40, .38))      # 종이의 끝손질: 얼마나 밝히나, 어둠을 붙드는 정도(먹과 인쇄가 또렷해진다), 색의 균형, 등불빛이 눌리기 시작하는 밝기, 귀퉁이 그늘을 얼마나 되돌리나, 붉은 인쇄를 얼마나 짙게 하나
def grade(rgb, a, z, up, low):
    """종이와 그 위의 것만 한낮의 미색으로 밝힌다. 구멍 너머(우주와 탐사선)는 그대로 둔다. 옅은 것은 옅게, 까만 것은 까맣게: 밝힐수록 어둠이 뜨지 않게 발끝을 눌러 준다"""
    g = PAPER; h, w = z.shape; m = np.clip((.80 - rgb[..., 1] / np.maximum(rgb[..., 0], 1e-6)) / .20, 0, 1) * np.clip((rgb[..., 2] / np.maximum(rgb[..., 1], 1e-6) - .56) / .14, 0, 1) * low; rgb = rgb * (1 - m[..., None] * np.array(g['red'], np.float32)); y = (rgb @ np.array([.2126, .7152, .0722], np.float32)) / np.maximum(a, .08); q = g['gain'] * y * y / (y + g['toe']); e = np.maximum(q - g['top'], 0); q = np.minimum(q, g['top']) + e / (1 + e / 3.2); v, u = np.mgrid[0:h, 0:w].astype(np.float32); r = ((u / w - .5) ** 2 * 1.6 + (v / h - .5) ** 2) / .65; back = (1 - LOOK['vignette'] * np.clip(r, 0, 1) ** 1.3 * 1.6) ** -g['lens']
    return np.where(up[..., None], rgb * (q / np.maximum(y, 1e-6) * back)[..., None] * np.array(g['wb'], np.float32), rgb).astype(np.float32)
def post(S, L, t=0., clock=1., **sky):
    """clock: 시계가 앉는 오른쪽 위 종이를 조금 밝히는 정도(쉬는 자세에서 1, 카메라가 움직이면 0 으로)"""
    # grade 의 마지막 것은 붉은 인쇄를 짙게 해도 되는 자리: 종이 위, 등불 둘레의 노란 빛은 빼고(등불은 여행자의 발에서 오른쪽 앞 .73, .29 m)
    me = S['me'].location if S and 'me' in S else (-3.63, -7.14); rgb, z = L['rgb'].copy(), L['z']; far = z > 5e4; h, w = z.shape; P = K.where(np.where(far, 1., z).astype(np.float32)); rgb = grade(rgb, L['a'], z, ~far & (P[..., 2] > -1.9), (P[..., 2] < .5) * np.clip((np.hypot(P[..., 0] - me[0] - .73, P[..., 1] - me[1] + .29) - .55) / .4, 0, 1)); dark, m = room(z, far); rgb = space(rgb, z, np.where(m, 1., L['a'] * ~far) if m is not None else L['a'] * ~far, **sky)
    if m is not None: rgb = rgb + dark * m[..., None]
    solid = np.where(far | (z > 130), 0, z); desk = ((P[..., 2] < -.9) & (np.hypot(P[..., 0] / A0, P[..., 1] / B0) > 1.6) & ~far).astype(np.float32); rgb = K.haze(rgb, solid * (1 - desk), 620., (1.50, 1.36, 1.14), height=8., start=18.); rgb = rgb * (1 - .72 * desk)[..., None]; y, x = np.mgrid[0:h, 0:w].astype(np.float32) * (1280 / w); rgb *= (1 + clock * .10 * np.exp(-(((x - 1185) / 210) ** 2 + ((y - 34) / 95) ** 2)))[..., None]; return rgb
if __name__ == '__main__': K.page(globals())
