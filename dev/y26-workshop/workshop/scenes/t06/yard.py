"""새벽의 조선소(t06 에서만 쓴다): 마른 도크에 앉은 300 m 배 전체, 배를 타고 넘은 골리앗 크레인, 도크 벽과 바다. 월드는 6장과 같다(배는 +y 가 뱃머리, 프로펠러가 원점, 해의 방향도 같다).
필름은 투명하고 하늘(5장의 밤 → 새벽)과 달은 t06.py 가 그린다"""
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', Y26 + '/scenes/p06', HERE]
import k26 as K, prop, dock, kit, numpy as np, bpy
from scipy.interpolate import PchipInterpolator as PC
LOOK = dict(ev=.12, bloom=.12, vignette=.22); START = dict(world=(.01, .01, .012), bounces=3, clamp=4.)
SUN = np.array([-.283, 1., .109]); SUN = SUN / np.linalg.norm(SUN); HB = 26.; ZG = 12.4                                             # 해(6장과 같다), 배의 반폭, 도크 밖 땅의 높이
ceil = lambda y: np.interp(y, [-12, 2, 12, 24, 40, 64, 110, 400], [14.6, 13.7, 12.5, 10.9, 9.35, 6.2, 1.7, 1.7]); deck = lambda y: 30. + 6.5 * np.clip((y - 262) / 46, 0, 1) ** 1.6
STEM = PC([1.5, 6., 11.6, 20., 30., 37.], [284., 288., 291., 297., 304.5, 309.5]); ENT = PC([1.5, 11.6, 20., 30., 37.], [118., 96., 78., 60., 54.]); POW = PC([1.5, 11.6, 30., 37.], [1.9, 2.1, 2.7, 2.9])
def half(y, z):
    """높이 z 에서 배의 반폭"""
    a = np.clip((STEM(np.clip(z, 1.5, 37)) - y) / ENT(np.clip(z, 1.5, 37)), 0, 1); f = 1 - (1 - a) ** POW(np.clip(z, 1.5, 37)); st = np.clip((y + 12) / 46., 0, 1); return HB * f * (.90 + .10 * (1 - (1 - st) ** 2)) + .02
def ship(n=190, m=64, k=34):
    """배의 겉: 배 밑(가운데 지느러미 포함) + 둥근 옆구리 + 옆면. 반쪽을 만들어 접는다"""
    ys = np.unique(np.r_[np.linspace(-12, 1.70, 8), np.linspace(1.72, 44, 34), np.linspace(44, 200, 60), np.linspace(200, 309.4, n - 102)]); P = []
    for y in ys:
        zc = float(ceil(y)); zk = 1.5; R = float(np.interp(y, [-12, 60, 130, 230, 300], [2.4, 4., 5., 6., 5.])); zl = 1.5
        lo = max(zl, np.interp(y, [283, 309.5], [1.5, 36.])) if y > 284 else 1.5
        if y > 284: zz = np.linspace(1.5, 37, 400); g = zz[STEM(zz) >= y]; lo = float(g[0]) if len(g) else 36.9
        b0 = max(float(half(y, max(zc, lo) + R)) - R, .02); x = np.linspace(0, 1, k) ** 1.0 * b0; w = float(np.interp(y, [1.7, 40, 100, 130], [.2, 2.6, 13., 24.])); a = float(np.interp(y, [1.7, 40, 110], [2.6, 9., 7.])); u = np.clip((x - w) / a, 0, 1); s = u * u * (3 - 2 * u)
        zb = np.full(k, max(zc, lo)) if y <= 1.71 or y > 284 else zk + (zc - zk) * s; z0 = zb[-1]; zd = float(deck(y)); v = np.linspace(0, 1, m); t = z0 + (max(zd - z0, .05)) * np.where(v < .35, (v / .35) ** 1.6 * .22, .22 + (v - .35) / .65 * .78); q = np.clip(1 - (t - z0) / R, 0, 1); cut = R * (1 - np.sqrt(np.maximum(1 - q * q, 0))); xs = np.maximum(half(y, t) - cut, .02); P.append(np.concatenate([np.stack([x, 0 * x + y, zb], 1), np.stack([xs, 0 * xs + y, t], 1)]))
    P = np.array(P); N, M = P.shape[:2]; i, j = np.meshgrid(np.arange(N - 1), np.arange(M - 1), indexing='ij'); F = np.stack([i * M + j, i * M + j + 1, (i + 1) * M + j + 1, (i + 1) * M + j], -1).reshape(-1, 4); V = P.reshape(-1, 3); W = V * [-1, 1, 1]
    D = np.stack([P[:, -1] * [q, 1, 1] + [0, 0, .5 * (1 - q * q)] for q in np.linspace(-1, 1, 9)], 1); e = D.shape[1]; i, j = np.meshgrid(np.arange(N - 1), np.arange(e - 1), indexing='ij'); G = np.stack([i * e + j, i * e + j + 1, (i + 1) * e + j + 1, (i + 1) * e + j], -1).reshape(-1, 4)
    T = np.concatenate([P[0], (P[0] * [-1, 1, 1])[::-1]]); return np.concatenate([V, W]), np.concatenate([F, F[:, ::-1] + len(V)]), D.reshape(-1, 3) - [0, 0, .35], G, T
def dawnlight():
    n = object.__new__(p06w()); n.t = K.SC().world.node_tree; n.t.nodes.clear(); n.o = n.t.nodes.new('ShaderNodeOutputWorld'); d = n('TexCoord').outputs['Generated']; z = n('SeparateXYZ', [d]).outputs[2]; v = n('VectorMath', [d, tuple(SUN)]); v.operation = 'DOT_PRODUCT'; c = v.outputs['Value']
    a = n.ramp(n.map(z, -.02, .75), (0., (.46, .27, .27)), (.10, (.40, .25, .30)), (.28, (.17, .17, .32)), (1., (.045, .075, .17))); g = lambda q, k: n.math('MULTIPLY', n.math('POWER', n.math('MAXIMUM', c, 0.), q), k); s = n.mix(1., (1., .46, .15), n.math('ADD', g(6., .9), g(60., 3.)), 'MULTIPLY'); n.set(n.o, 'Surface', n('Background', [n.mix(1., a.outputs[0], s, 'ADD'), 1.]))
def p06w(): import p06; return p06.World
def paint():
    """붉은 방오 도료, 흰 물금, 검푸른 옆구리, 철판 이음매와 녹물"""
    n = K.N('ship'); c = n.coord('Object'); q = n('SeparateXYZ', [c]); z = q.outputs[2]; v = n('CombineXYZ', [q.outputs[1], z, 0.]).outputs[0]; a = n('TexNoise', Vector=n('Mapping', [c, None, None, (.3, .3, .05)]), Scale=1., Detail=6, Roughness=.65).outputs[0]; f = n('TexNoise', Vector=c, Scale=.35, Detail=5).outputs[0]
    b = n('TexBrick', Vector=v, Color1=(1, 1, 1, 1), Color2=(.72, .72, .72, 1), Mortar=(0, 0, 0, 1), Scale=1., Mortar_Size=.05, Brick_Width=11., Row_Height=2.9); g = n('RGBToBW', [b.outputs[0]]).outputs[0]; red = n.mix(n.map(a, .3, .72), (.40, .045, .026), (.20, .022, .016)); red = n.mix(n.map(f, .52, .75, 0., .5), red, (.50, .16, .09)); blk = n.mix(n.map(a, .3, .7), (.010, .017, .030), (.030, .040, .058)); k = n.map(z, 11.5, 11.6); col = n.mix(k, red, blk); w = n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', z, 11.95)), .34); col = n.mix(w, col, (.62, .60, .55)); col = n.mix(n.map(g, 0., 1., .45, 0.), col, (.01, .008, .008)); return n.out(n.bsdf(Base_Color=col, Roughness=n.map(a, .3, .7, .34, .55), Specular_IOR_Level=.5, Normal=n.bump(g, .35, .08)))
def rustplate(name, a, b): n = K.N(name); f = n('TexNoise', Vector=n.coord('Object'), Scale=.22, Detail=7, Roughness=.65).outputs[0]; return n.out(n.bsdf(Base_Color=n.mix(n.map(f, .35, .68), a, b), Roughness=.6, Normal=n.bump(f, .3, .1)))
def house():
    """선교루: 흰 벽, 줄지은 창, 양쪽으로 뻗은 다리 날개, 돛대, 굴뚝"""
    W = [(0, 50, 47, 42, 14, 34), (0, 57.6, 54, 30, 3, 20), (0, 50, 66.4, 47, 11, 4.6), (0, 51.5, 67.2, 58, 5.5, 3.2), (0, 49, 70.6, 16, 8, 3.6), (0, 48, 78, 1.4, 1.4, 14), (0, 48, 81, 11, .8, .8), (0, 48, 84.6, 6, .8, .8), (-20, 41, 38, 6, 6, 16), (20, 41, 38, 6, 6, 16)]; G = []; L = []; rg = np.random.default_rng(5)
    for i, z in enumerate(np.arange(33.6, 63.5, 3.)):
        for x in np.arange(-19, 19.1, 2.7): (L if rg.random() < .42 else G).append((x, 57.1 if abs(x) > 15.2 else 59.2, z, 1.35, .3, 1.25))
        for y in np.arange(45, 56, 2.7): (L if rg.random() < .35 else G).append((-21.05, y, z, .3, 1.35, 1.25))
    G += [(0, 55.6, 66.9, 45, .3, 1.9), (-23.6, 50, 66.9, .3, 9.6, 1.9), (0, 54.4, 67.9, 57, .3, 1.5)]; k = np.array([1, 1, 1, 1, 1, 1.]); mv = lambda B: [(x, y + 12, z, a, b, c) for x, y, z, a, b, c in B]; return mv(W), mv(G), mv(L)
def crane(y=200., x=86., h=100., col=None):
    """골리앗 크레인: 겹 도리, 앞뒤로 벌린 다리 두 틀, 매달린 배 토막"""
    B = [(0, y - 4.2, h + 6, 2 * x + 26, 3.2, 12), (0, y + 4.2, h + 6, 2 * x + 26, 3.2, 12), (-x - 6, y, h + 15, 16, 12, 6), (22, y, h + 14, 15, 13, 5), (-34, y, h + 14, 12, 12, 4.4)]; T = []; S = []
    for s in (-1, 1):
        for d in (-1, 1): T += [((s * x, y + d * 4., h + 3), (s * x, y + d * 19, ZG + 3))]
        B += [(s * x, y, ZG + 3, 5, 46, 4.4), (s * x, y, h - 1.5, 7.5, 13, 5), (s * x, y, ZG + 36, 3.2, 27, 3.2)]
        for d in (-19, -10, 10, 19): S.append((s * x, y + d, ZG + .6, 3, 5, 1.8))
    return B, np.array(T), S
BLOCK = np.array([-6., 200., 66.])
def blockmesh():
    """매달린 배 토막: 굽은 바깥 철판과 안쪽 갈비"""
    u = np.linspace(-1, 1, 15); V = []; F = []
    for yy in (-7., 7.): V.append(np.stack([13. * u, 0 * u + yy, -5.5 + 5.5 * np.abs(u) ** 2.6], 1)); V.append(np.stack([13. * u, 0 * u + yy, 0 * u + 6.], 1))
    n = 15; V = np.concatenate(V); q = lambda a, b: [[a * n + i, a * n + i + 1, b * n + i + 1, b * n + i] for i in range(n - 1)]; F = q(0, 1) + q(3, 2) + q(2, 0) + q(1, 3); return V, np.array(F)
def build():
    import p06
    S = {}; dawnlight(); bg = [q for q in K.SC().world.node_tree.nodes if q.type == 'BACKGROUND'][0]; S['bg'] = bg.inputs[1]; rg = np.random.default_rng(11)
    V, F, D, G, T = ship(); S['hull'] = K.mesh('yhull', V, F, paint()); red = rustplate('ydeck', (.17, .050, .030), (.095, .034, .024)); S['deck'] = K.mesh('ydeck', D, G, red); K.mesh('transom', T, [list(range(len(T)))], S['hull'].data.materials[0], smooth=False)
    # 뱃머리 구근
    t = np.linspace(0, 1, 26); r = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); a = np.linspace(0, 2 * np.pi, 41)[:-1]; R = np.stack([np.stack([3.5 * q * np.cos(a), 302.6 - 26 * p + 0 * a, 6.2 + 4.3 * q * np.sin(a) * (1 + .12 * np.sin(a))], 1) for p, q in zip(t, r)]); n = 40; i, j = np.meshgrid(np.arange(25), np.arange(n), indexing='ij'); K.mesh('bulb', R.reshape(-1, 3), np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n], -1).reshape(-1, 4), S['hull'].data.materials[0])
    box = lambda name, B, m: K.mesh(name, *kit.boxes(np.array(B, float)), m, smooth=False)
    W, Gx, L = house(); white = rustplate('white', (.74, .72, .67), (.52, .49, .44)); box('house', W, white); box('glass', Gx, K.plain('yglass', (.012, .018, .026), .12)); S['lit'] = box('lit', L, K.glow('ylit', (1., .62, .28), 5.))
    box('funnel', [(0, 26, 43, 12, 17, 27)], rustplate('fun', (.70, .36, .05), (.50, .24, .035))); box('funneltop', [(0, 26, 58.4, 12.4, 17.4, 5)], K.plain('funt', (.012, .012, .014), .5)); K.tubes('stacks', np.array([[(q, 25, 58), (q, 23.5, 66)] for q in (-3, 0, 3)]), .8, K.plain('stk', (.02, .02, .02), .5), taper=False)
    # 갑판: 해치 뚜껑과 묶음 다리, 앞 돛대, 닻 감개
    H = [(0, y, 32.1, 44 if y < 236 else 44 - (y - 236) * .55, 11.4, 2.6) for y in np.arange(86, 266, 14.2)]; box('hatch', H, rustplate('hatch', (.30, .085, .045), (.20, .055, .035))); B = []
    for y in np.arange(78.9, 262, 14.2): B += [(x, y, 34.6, .9, 1.1, 8.4) for x in (-23.6, -14, -4.8, 4.8, 14, 23.6)] + [(0, y, 38.6, 48, 1.4, .7), (0, y, 35.6, 48, 1.2, .5)]
    box('lash', B, K.plain('lash', (.46, .44, .40), .6)); box('mast', [(0, 287, 46, 1.4, 1.4, 20), (0, 287, 51, 8, .8, .8), (-6, 278, 37, 4, 5, 3), (6, 278, 37, 4, 5, 3), (0, 284, 36.6, 12, 3, 2)], white)
    # 골리앗 크레인
    B, T_, w = crane(); org = rustplate('crane', (.86, .20, .035), (.66, .13, .025)); box('crane', B, org); C = T_.mean(1); d = T_[:, 1] - T_[:, 0]; V = []; F = []
    for q, e in zip(C, d):
        L_ = np.linalg.norm(e); v, f = kit.boxes(np.array([[0, 0, 0, 5.2, 4.2, L_]])); a = math.atan2(e[1], e[2]); v = v @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); F.append(f + 8 * len(V)); V.append(v + q)
    K.mesh('cranelegs', np.concatenate(V), np.concatenate(F), org, smooth=False); box('bogie', w, K.plain('bogie', (.05, .05, .055), .5)); box('stripe', [(q, 200 + s * 5.86, 106, 9, .1, 12.02) for q in (-70, -24, 24, 70) for s in (-1, 1)], white)
    V, F = blockmesh(); S['block'] = K.mesh('block', V, F, rustplate('block', (.36, .075, .045), (.22, .05, .035)), smooth=False); S['block'].location = BLOCK; c = np.array([[(q, s, 6), (q * .7, s * .3, 40)] for q in (-11, -4, 4, 11) for s in (-6, 6)], float); S['rope'] = K.tubes('rope', c, .22, K.plain('rope', (.05, .05, .05), .5), taper=False); S['rope'].location = BLOCK
    # 도크와 땅
    con = K.N('ycon'); cc = con.coord('Object'); f = con('TexNoise', Vector=cc, Scale=.05, Detail=8, Roughness=.62).outputs[0]; e = con('TexNoise', Vector=cc, Scale=.012, Detail=3).outputs[0]; con = con.out(con.bsdf(Base_Color=con.mix(con.map(f, .3, .7), (.055, .050, .046), (.155, .142, .126)), Roughness=con.map(e, .44, .58, .16, .72))); ap = K.N('apron'); cc = ap.coord('Object'); f = ap('TexNoise', Vector=cc, Scale=.06, Detail=8, Roughness=.62).outputs[0]; e = ap('TexNoise', Vector=ap('Mapping', [cc, None, None, (1., .5, 1.)]), Scale=.028, Detail=4).outputs[0]; bk = ap('TexBrick', Vector=cc, Color1=(1, 1, 1, 1), Color2=(.8, .8, .8, 1), Mortar=(0, 0, 0, 1), Scale=1., Mortar_Size=.09, Brick_Width=9., Row_Height=9., offset=0.); g = ap('RGBToBW', [bk.outputs[0]]).outputs[0]; pd = ap.map(e, .53, .57); apron = ap.out(ap.bsdf(Base_Color=ap.mix(ap.math('MULTIPLY', pd, .7), ap.mix(ap.map(g, 0., .9), (.03, .028, .026), ap.mix(ap.map(f, .3, .7), (.085, .078, .072), (.20, .185, .165))), (.03, .028, .028)), Roughness=ap.map(pd, 0., 1., .62, .07), Normal=ap.bump(f, ap.math('MULTIPLY', ap.math('SUBTRACT', 1., pd), .3), .05))); wall = rustplate('ywall', (.23, .21, .185), (.11, .10, .09))
    q = lambda name, x0, x1, y0, y1, z, m: K.mesh(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [[0, 1, 2, 3]], m, smooth=False)
    q('yfloor', -61, 62, -90, 336, 0, con); box('ywalls', [(-61.5, 123, 6.2, 3, 426, 12.4), (63.5, 123, 6.2, 3, 426, 12.4), (0, 337, 6.2, 130, 3, 12.4), (0, -88, 6.5, 126, 9, 13), *[(s * 61.2, y, 11.7, 4.4, .5, 1.6) for s in (-1, 1.03) for y in np.arange(-70, 330, 20)]], wall)
    q('apW', -3000, -61, -90, 2500, ZG - .02, apron); q('apE', 63, 900, -90, 2500, ZG - .02, apron); q('apN', -61, 63, 337, 2500, ZG - .02, apron); box('rail', [(s * 86, 120, ZG + .06, w_, 900, .12) for s in (-1, 1) for w_ in (.5,)] + [(-66, 120, ZG + .5, .3, 420, 1.), (67, 120, ZG + .5, .3, 420, 1.)], K.plain('rail', (.22, .20, .17), .35, .8))
    box('blocks', [(x, y, .85, 1.6, 1.6, 1.7) for x in (-18, -9, 0, 9, 18) for y in np.arange(112, 270, 7.)] + [(0, y, .75, 1.6, 1.1, 1.5) for y in np.arange(3.2, 110, 2.6)], K.plain('yblock', (.042, .035, .031), .85))                 # 배 밑 받침: 비계 사이로 점점이 반짝이지 않게 어둡게
    # 옆구리 비계와 버팀목
    B = []; tb = []
    for y0, y1 in ((60, 102), (206, 236)):
        for y in np.arange(y0, y1 + .1, 7.): tb += [[(-28.6, y, 0), (-28.6, y, 25)], [(-30.4, y, 0), (-30.4, y, 25)]]
        for z in np.arange(3, 25, 3.2): B.append((-29.5, (y0 + y1) / 2, z, 1.7, y1 - y0 + .6, .12)); tb += [[(-30.4, y0, z + 1), (-30.4, y1, z + 1)]]
    K.tubes('yscaf', np.array(tb, float), .11, K.plain('yscaf', (.42, .40, .36), .5, .6), taper=False); box('yplank', B, rustplate('yplank', (.34, .24, .13), (.22, .15, .09)))
    T_ = [[(-61.5, y, ZG), (-61.5, y, ZG + 9)] for y in np.arange(-70, 330, 20)] + [[(64, y, ZG), (64, y, ZG + 9)] for y in np.arange(-70, 330, 20)]; K.tubes('poles', np.array(T_, float), .17, K.plain('pole', (.10, .10, .10), .5, .5), taper=False); box('heads', [(x + (1.2 if x < 0 else -1.2), y, ZG + 9, 2.6, .5, .35) for x in (-61.5, 64) for y in np.arange(-70, 330, 20)], K.glow('head', (1., .60, .26), 9.))
    K.tubes('yposts', np.array([[(x, y, 0), (x, y, 10. if x > -27 else 12.)] for x in (-28, -20, -12.5) for y in (31., 38.)], float), .26, K.plain('ypost', (.055, .045, .040), .5, .6), taper=False); box('road', [(x, 100, ZG + .02, .4, 880, .05) for x in (-74, -100, 74, 100)], K.plain('road', (.55, .42, .10), .7))
    # 땅 위: 조립 공장, 배 토막 더미, 다른 크레인, 먼 배
    far = rustplate('hall', (.24, .23, .23), (.15, .145, .15)); roof = rustplate('roof', (.13, .17, .20), (.08, .10, .12)); H = [(210, 60, 32, 90, 230, 40), (330, 40, 36, 110, 260, 48), (200, 330, 30, 80, 170, 36), (-250, -20, 28, 90, 120, 32), (470, 210, 34, 130, 200, 44)]; box('halls', H, far); box('roofs', [(x, y, z + c / 2 + 1.2, a + 3, b + 3, 2.6) for x, y, z, a, b, c in H], roof); box('door', [(x - a / 2 - .1, y + d, ZG + 7, .3, 13, 14) for x, y, z, a, b, c in H for d in (-60, 0, 60) if abs(d) < b / 2 - 8], K.glow('door', (1., .52, .20), .55))
    B = [(rg.uniform(98, 150), rg.uniform(-60, 320), 0, *rg.uniform((8, 9, 6), (17, 20, 13)), rg.uniform(-.1, .1)) for _ in range(26)] + [(rg.uniform(-175, -112), rg.uniform(-85, 90), 0, *rg.uniform((6, 9, 3), (12, 18, 7)), rg.uniform(-.06, .06)) for _ in range(9)]; B = np.array(B); B[:, 2] = ZG + B[:, 5] / 2; box('stock', B[::2], S['block'].data.materials[0]); box('stock2', B[1::2], rustplate('stock2', (.36, .33, .29), (.22, .19, .16)))
    TR = [(-92, 262, .1), (-78, 118, 1.5), (-122, 210, .05), (-150, 128, 1.55), (-108, 60, .1), (78, 240, .1), (-84, 20, 0.)]; box('trucks', [(x, y, ZG + 1.9, 2.6, 7.4, 2.7, r) for x, y, r in TR], K.plain('truck', (.78, .52, .05), .4)); box('cabs', [(x + 5.2 * math.sin(r), y + 5.2 * math.cos(r), ZG + 1.6, 2.5, 2.2, 2.6, -r) for x, y, r in TR], K.plain('cab', (.75, .73, .68), .35)); W = kit.workers(); S['workers'] = [kit.place(W[k], 'yworker', (x + rg.normal(0, 1.2), y + rg.normal(0, 1.2), ZG), rg.uniform(0, 6)) for k, x, y in zip(('look', 'point', 'walk', 'hips', 'walk', 'carry', 'look', 'point', 'walk', 'look', 'hips', 'walk'), (-70, -71, -76, -96, -112, -118, -84, -69, -88, -130, -134, -72), (232, 230, 186, 226, 178, 176, 150, 130, 98, 238, 240, 64))]
    dk = rustplate('farcrane', (.52, .16, .06), (.40, .11, .05)); BB = []; TT = []
    for x, y, sp, h in ((420, -40, 150, 92), (760, 150, 160, 96), (640, -330, 140, 84)): b, t = dock.goliath(x, y, sp, h); BB.append(b); TT += t
    box('fcranes', np.concatenate(BB), dk); K.tubes('fclegs', np.array(TT), 2.2, dk, taper=False); box('jibs', [(x, y, ZG + 24, 5, 5, 48) for x, y in ((110, 250), (104, 20))], K.plain('jib', (.62, .46, .06), .6)); K.tubes('jibarm', np.array([[(x, y, ZG + 46), (x + dx, y + dy, ZG + 46 + dz)] for x, y, dx, dy, dz in ((110, 250, 22, 40, 34), (104, 20, 10, -46, 30))]), 1.3, bpy.data.materials['jib'], taper=False)
    V2 = V * 0; S['far'] = K.plain('farhull', (.05, .06, .075), .5); o = bpy.data.objects.new('ship2', S['hull'].data); K.link(o); o.location = (330, -420, -2); o.rotation_euler[2] = math.radians(62); o.scale = (.8,) * 3; o2 = bpy.data.objects.new('house2', bpy.data.objects['house'].data); K.link(o2); o2.location = o.location; o2.rotation_euler = o.rotation_euler; o2.scale = o.scale
    # 바다와 건너편 산
    sea = K.N('sea'); w = sea('TexNoise', Vector=sea('Mapping', [sea.coord('Object'), None, None, (1., .45, 1.)]), Scale=.09, Detail=6, Roughness=.6).outputs[0]; sea = sea.out(sea.bsdf(Base_Color=(.010, .020, .032), Roughness=.13, Normal=sea.bump(w, .5, .5))); q('sea', -9000, 9000, -14000, -91, 8.5, sea); q('sea2', 901, 9000, -91, 9000, 8.5, sea); import people
    for i, (d, h, s) in enumerate(((1700, 120, 3), (2700, 230, 9), (4300, 360, 21))):
        a = np.radians(np.linspace(75, 215, 420)); n = people.noise(np.stack([a * 7, 0 * a + i, 0 * a], 1), 1., (s, 1, 0)) + .5 * people.noise(np.stack([a * 7, 0 * a, 0 * a + i], 1), 2.3, (1, s, 0)) + .22 * people.noise(np.stack([a * 7, 0 * a + i, 0 * a], 1), 6., (1, s, 3)) + .08 * people.noise(np.stack([a * 7, 0 * a + i, 0 * a], 1), 21., (2, s, 3)); z = 8 + h * np.clip(.42 + .40 * n, .03, 2); D_ = d * (1 + .1 * np.sin(a * 5 + i)); P = np.stack([np.sin(a) * D_, np.cos(a) * D_, z], 1); Q = P * [1, 1, 0]; k = np.arange(419); K.mesh(f'hill{i}', np.r_[P, Q], np.stack([k, k + 1, k + 421, k + 420], 1), K.plain(f'hill{i}', (.020, .032, .030), 1.))
    # 프로펠러와 방향타(6장과 같은 자리)
    br = K.plain('ybronze', (.92, .52, .18), .26, 1.); e = bpy.data.objects.new('yspin', None); K.link(e); e.location = p06.AX; S['spin'] = e; V, F, uv, at_ = prop.blade(); b = K.mesh('yblade', V, F, br); b.parent = e
    for i in range(1, 5): o = bpy.data.objects.new(f'yblade{i}', b.data); K.link(o); o.parent = e; o.rotation_euler[1] = 2 * math.pi * i / 5
    V, F = prop.revolve(prop.hub()); K.mesh('yhub', V, F, br).parent = e; V, F = dock.boss(prop.revolve); K.mesh('yboss', V, F, S['hull'].data.materials[0]).location = p06.AX; V, F = dock.rudder(); r = K.mesh('yrud', V, F, S['hull'].data.materials[0]); r.location = (8.7, 4., .75); r.rotation_euler[2] = math.radians(-4)
    S['sun'] = K.light('SUN', (0, 0, 0), tuple(-SUN), e=11., col=(1., .54, .23), size=1.2, name='ysun'); S['fill'] = K.light('SUN', (0, 0, 0), (.55, -.62, -.62), e=.9, col=(.66, .66, 1.), size=80, name='yfill'); S['key'] = K.light('AREA', (-9, -11, 3.2), (0, -1, 5.5), e=2600, col=K.kelvin(3000), size=7, size_y=3.5, cam=False, name='ykey')
    K.SC().render.film_transparent = True; return S
def lamps():
    """등불들: (자리, 빛)"""
    rg = np.random.default_rng(3); P = []; C = []
    for x in (-66, 68): P += [(x, y, ZG + 9) for y in np.arange(-70, 335, 25)]; C += [(1., .60, .26)] * len(np.arange(-70, 335, 25))
    n = 150; P += [(x, y, ZG + z) for x, y, z in zip(rg.uniform(110, 800, n), rg.uniform(-85, 420, n), rg.uniform(4, 14, n))]; C += [((1., .66, .32), (1., .82, .56), (.85, .93, 1.))[k] for k in rg.integers(0, 3, n)]; P += [(x, 200, 113) for x in (-96, -40, 0, 40, 96)]; C += [(1., .10, .05)] * 5; return np.array(P, float), np.array(C) * np.exp(rg.normal(0, .35, len(P)))[:, None]
WELD = np.array([(-26.6, 218, 15.), (-26.4, 86, 9.), (-20, 128, 34.), (-7., 193., 62.), (-22, 250, 9.), (120, 60, 20.)])
def pose(S, t=0.): pass
def post(S, L, t=0.): return L['rgb']
