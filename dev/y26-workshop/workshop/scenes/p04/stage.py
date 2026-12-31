"""4장의 무대. 광장에 정말로 선 높이 3m 무대: 주름진 검은 치마, 가느다란 빛 테두리, 가운데 빛나는 계단, 앞줄 사람들에게 쏟아지는 빛, 뒤의 안개와 빛기둥.
4장의 장면(p04)에 세워서 그리므로 앞줄의 사람과 응원봉이 치마 아랫단을 제대로 가린다. 판(p04.png)과 넘김에는 들어가지 않는다: 일곱 사람과 함께 얹히는 그림이다
  python stage.py --final [--spp 96] [--threads 2]        -> film/c04-seven/v2/stage.png (RGBA, 화면의 2배, BOX 자리. 작은 그림이라 1~3분)
  python stage.py --frames                                -> film/c04-seven/v2/0000.png ... 0155.png (이미 그린 사람들을 .85배로 줄여 새 무대에 세운다. 다시 그리지 않는다. stand.py)
  그다음  tools/media.py seven ../film/c04-seven/v2 ../deck/media/c04-seven.mp4,  deck/src/pages/p04.js 의 BOX = [672, 440, 1016, 668]"""
import sys, os, math, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p04', Y + '/scenes/p05']
import numpy as np, cv2, bpy, k26 as K, p04, gate, people
from p04 import START, LOOK, CIRCLE, pose
XC, HOR, F = 845., p04.HOR, p04.F; BOX = (672, 440, 1016, 668); SC_, FOOT_ = .85, 602.                                   # 무대의 가운데 x, 새 네모, 사람의 크기와 앞줄의 발
D0, D1, ZD, HW = 47.5, 56.5, 3.03, 3.95; T0, ZT, TW = 46.72, 2.30, 4.46; SX, RISE, RUN, NS = 1.36, .25, .30, 11                # 앞 끝, 뒤 끝, 바닥 높이, 반 너비 / 아랫단 / 계단
WARM, GOLD, LINE = (1., .60, .27), (.66, .42, 1.), (1., .46, .125)                              # GOLD = 문에서 오는 빛(보랏빛)
def W(x, d, z): x, d, z = np.broadcast_arrays(np.asarray(x, float), d, z); return np.stack([p04.CX + (XC - 640) / F * d + x, p04.CY + d, z], -1)   # 무대 자리 -> 월드. 깊이로 가는 줄은 화면의 x=845 로 모인다
def local(P): d = P[:, 1] - p04.CY; return P[:, 0] - p04.CX - (XC - 640) / F * d, d
class Boxes:
    def __init__(s): s.V, s.F = [], []
    def add(s, x0, x1, d0, d1, z0, z1):
        n = len(s.V) * 8; s.V.append(np.array([W(x, d, z) for z in (z0, z1) for d in (d0, d1) for x in (x0, x1)])); s.F += [[n + a for a in f] for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]; return s
    def out(s, name, mat): o = K.mesh(name, np.concatenate(s.V).astype('f4'), np.array(s.F, np.int32), mat, False); return o
def deck_mat():
    """검은 광택 바닥판. 판과 판 사이의 이음매가 문 쪽으로 모인다"""
    n = K.N('deck'); c = n.coord(); q = n('SeparateXYZ', [c]); a = n('TexNoise', Vector=c, Scale=1.6, Detail=5); b = n('TexNoise', Vector=c, Scale=18., Detail=3); sx = n.math('SUBTRACT', q.outputs[0], n.math('MULTIPLY', q.outputs[1], (XC - 640) / F)); f = lambda v, w: n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('ADD', v, 50.5)), .5)), w); g = n.math('MAXIMUM', f(n.math('DIVIDE', sx, .98), .016), f(n.math('DIVIDE', q.outputs[1], 1.22), .016))
    return n.out(n.bsdf(Base_Color=n.mix(g, (.050, .040, .052), (.006, .005, .007)), Roughness=n.math('ADD', n.map(a.outputs[0], .3, .7, .20, .34), n.math('MULTIPLY', b.outputs[0], .06)), Specular_IOR_Level=.6))
def cloth_mat(name, col=(.022, .015, .030)):
    n = K.N(name); m = n.bsdf(Base_Color=col, Roughness=.82, Sheen_Weight=.5, Sheen_Roughness=.45, Sheen_Tint=(.72, .55, 1., 1.)); return n.out(m)
def pleats(name, x0, x1, d, z0, z1, mat, per=.30, amp=.075, seed=3):
    """주름진 천. 주름마다 너비와 깊이가 조금씩 다르고, 아래로 갈수록 벌어진다"""
    g = np.random.default_rng(seed); m = max(int((x1 - x0) / .022), 8); x = np.linspace(x0, x1, m); w = np.cumsum(np.r_[0, np.exp(g.normal(0, .22, int((x1 - x0) / per) + 6))]) * per; ph = np.interp(x - x0 + .1, w, np.arange(len(w))) * 2 * np.pi; am = np.interp(x - x0 + .1, w, g.uniform(.65, 1.25, len(w))); zz = np.linspace(z1, z0, 9); V = []
    for k, z in enumerate(zz): u = k / 8; q = np.sin(ph + .25 * np.sin(2.1 * u + ph * .13)); V.append(W(x, d - amp * am * (.55 + .45 * u) * (.5 + .5 * np.sign(q) * np.abs(q) ** .8), z))
    i = np.arange(m - 1); Fc = np.concatenate([np.stack([k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i], 1) for k in range(8)]); return K.mesh(name, np.concatenate(V).astype('f4'), Fc[:, ::-1], mat, smooth=True)
def off(P):
    """무대가 선 자리의 사람은 비켜 선다"""
    x, d = local(P); return ((np.abs(x) < TW + .45) & (d > T0 - .55) & (d < D1 + 1.0)) | ((np.abs(x) < SX + .42) & (d > D0 - RUN * NS - .5) & (d < D0))
def crowd(S):
    """사람마다의 점을 갈라: 무대 자리의 사람은 지우고, 무대 가까이 선 사람은 옷이 빛을 받는다"""
    P = p04.crowd_points(); n = len(P); A = gate.Acc(); A.ball('a', np.zeros(3), (.105, .115, .135), 7, 5); h = len(A.d['a'][0][0]); B = gate.Acc(); B.ball('a', np.zeros(3), (.25, .165, .42), 8, 5); b = len(B.d['a'][0][0]); who = np.concatenate([np.repeat(np.arange(n), h), np.repeat(np.arange(n), b), np.repeat(np.arange(n), 15)]); o = S['crowd']; m = o.data; V = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', V); V = V.reshape(-1, 3); assert len(V) == len(who), (len(V), len(who))
    out = off(P); V[out[who], 2] -= 60.; m.vertices.foreach_set('co', V.ravel()); x, d = local(P); r = np.hypot(np.maximum(np.abs(x) - TW, 0), np.maximum(np.maximum(T0 - d, d - D1), 0)); near = np.exp(-(r / 4.2) ** 1.6); at = m.attributes.new('near', 'FLOAT', 'POINT'); at.data.foreach_set('value', near[who].astype('f4')); k = K.N('crowd2'); f = k('Attribute', attribute_name='near').outputs['Fac']; g = np.random.default_rng(8); at = m.attributes.new('own', 'FLOAT', 'POINT'); at.data.foreach_set('value', g.random(n)[who].astype('f4')); ow = k('Attribute', attribute_name='own').outputs['Fac']; m.materials.clear(); m.materials.append(k.out(k.bsdf(Base_Color=k.mix(f, (.016, .015, .017), k.mix(ow, (.05, .042, .055), (.26, .21, .20))), Roughness=.75))); m.update(); keep = ~out; S['lights0'] = S['lights']; S['lights'] = tuple(q[keep] for q in S['lights'])
def add(S):
    crowd(S); cl = cloth_mat('skirt'); R = []; put = R.append
    put(Boxes().add(-HW, HW, D0, D1, ZD - .10, ZD).out('deck', deck_mat())); put(pleats('skirt1', -HW + .04, HW - .04, D0 + .10, ZT - .02, ZD - .09, cl)); put(Boxes().add(-HW + .08, HW - .08, D0 + .12, D1 - .1, 0, ZD - .11).out('core', K.plain('core', (.006, .005, .008), .9)))
    st = K.plain('step', (.020, .015, .023), .34); put(Boxes().add(-TW, TW, T0, D0 + .12, ZT - .08, ZT).out('tier', st)); put(pleats('skirt2', -TW + .04, TW - .04, T0 + .09, 0., ZT - .07, cl, seed=5))
    B = Boxes(); [B.add(-SX, SX, D0 - RUN * (i + 1), D0 + .05, 0, ZD - RISE * (i + 1)) for i in range(NS)]; put(B.out('steps', st))
    # 빛 테두리: 바닥판의 앞과 옆, 아랫단, 계단코마다
    L = lambda name, e, col=LINE: K.glow(name, col, e); q = Boxes().add(-HW - .02, HW + .02, D0 - .030, D0 + .01, ZD - .040, ZD - .006); [q.add(s * HW - .014, s * HW + .014, D0, D1, ZD - .02, ZD + .010) for s in (-1, 1)]; put(q.out('led1', L('led1', 5.2)))
    q = Boxes(); [q.add(a, b, T0 - .028, T0 + .01, ZT - .030, ZT - .006) for a, b in ((-TW, -SX - .02), (SX + .02, TW))]; put(q.out('led2', L('led2', 2.6)))
    for i in range(NS): q = Boxes().add(-SX, SX, D0 - RUN * (i + 1) - .024, D0 - RUN * (i + 1) + .01, ZD - RISE * (i + 1) - .032, ZD - RISE * (i + 1) - .008); put(q.out(f'nose{i}', L(f'nose{i}', 3.4 * .88 ** i)))
    for o in R: [setattr(m.cycles, 'emission_sampling', 'NONE') for m in o.data.materials if m.name[:3] in ('led', 'nos')]
    S['stage'] = R; mine = bpy.data.collections.new('stage_lit'); [mine.objects.link(o) for o in R]; fans = bpy.data.collections.new('stage_fans'); fans.objects.link(S['crowd']); wall = lambda l, c: (setattr(l.light_linking, 'receiver_collection', c), l)[1]; V = lambda x, d, z: tuple(W(x, d, z))
    S['s_door'] = wall(K.light('AREA', V(0, D1 + 5.5, 7.4), V(0, D0 + 3.6, ZD), e=1500, col=GOLD, size=2.6, name='s_door', cam=False), mine)                                                     # 문에서 바닥판으로 쏟아지는 빛
    S['s_edge'] = wall(K.light('AREA', V(0, T0 - .30, ZD + .25), V(0, T0 - 3.6, .9), e=760, col=WARM, size=7.6, size_y=.25, name='s_edge', cam=False), fans)                                     # 앞줄로 쏟아지는 빛
    for s in (-1, 1): S[f's_side{s}'] = wall(K.light('AREA', V(s * (HW + .45), D0 + 3.2, ZD + .35), V(s * (HW + 3.6), D0 + 2.2, 1.2), e=300, col=WARM, size=5., size_y=.25, name='s_side', cam=False), fans)
    S['s_wash'] = wall(K.light('AREA', V(0, D0 - .22, ZD - .02), V(0, D0 + .16, ZD - .62), e=80, col=WARM, size=7.6, size_y=.05, name='s_wash', cam=False), mine); S['s_wash2'] = wall(K.light('AREA', V(0, T0 - .20, ZT - .02), V(0, T0 + .14, ZT - .55), e=52, col=WARM, size=8.6, size_y=.05, name='s_wash2', cam=False), mine)
    S['s_rim'] = wall(K.light('AREA', V(0, D0 - 1.0, ZD + 4.2), V(0, D0 + .2, 2.0), e=900, col=(.50, .26, 1.), size=7., size_y=.8, name='s_rim', cam=False), mine)                                   # 치마의 주름을 살리는 보랏빛
    return S
def build(): return add(p04.build())
BEAMS = [(-3.6, -31, .9), (-2.2, -17, 1.), (-.9, -6, .8), (.9, 6, .8), (2.2, 17, 1.), (3.6, 31, .9)]
def air(S, h, w, Z):
    """무대 뒤의 안개와 부챗살 빛기둥 (h,w,3) 과 안개가 덮는 정도. 무대보다 먼 곳에만 깔린다"""
    k = w / 1280; Y_, X = np.mgrid[0:h, 0:w].astype('f4') / k; sm = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1)); far = sm(Z, D1 - 1.5, D1 + 1.); g = np.zeros((h, w, 3), 'f4'); yb = HOR + (p04.HC - ZD) * F / D1; px = F / D1
    q = np.stack([X / 90., Y_ / 60., 0 * X + .7], -1); n = people.noise(q, 1., (1, 2, 3)) + .5 * people.noise(q, 2.3, (3, 1, 0))
    for x0, an, e in BEAMS:
        a = math.radians(an); ox, oy = XC + x0 * px, yb + 1.; dx, dy = X - ox, oy - Y_; s = dx * math.sin(a) + dy * math.cos(a); t = dx * math.cos(a) - dy * math.sin(a); wd = 2.6 + .115 * np.maximum(s, 0); I = np.exp(-(t / wd) ** 2) * sm(s, -3., 26.) * (1 - sm(s, 40, 136)) * (3.2 / wd) ** .55 * e * (1 + .22 * n); g += I[..., None] * np.array([.50, .30, .74], 'f4') * .46
    r = np.exp(-((X - XC) / 104.) ** 4 - (np.maximum(566. - Y_, 0) / 34.) ** 2 - (np.maximum(Y_ - 566., 0) / 60.) ** 2); q = np.stack([X / 34., Y_ / 19., 0 * X + 3.1], -1); p = np.clip(.5 + .42 * n + .34 * people.noise(q, 1., (2, 1, 1)) + .16 * people.noise(q, 2.7, (1, 4, 2)), .12, 1.6); g += (r * p)[..., None] * np.array([.300, .150, .430], 'f4');                        # 사람들 바로 뒤에 깔린 연기: 뒤에서 온 빛을 머금어 검은 몸이 또렷이 떠오른다
    cov = np.exp(-((X - XC) / 118.) ** 4 - (np.maximum(530. - Y_, 0) / 40.) ** 2 - (np.maximum(Y_ - 575., 0) / 30.) ** 2) * .46
    return g * far[..., None], cov * far
def post(S, L, t=0.):
    p04._fit(); h, w = L['z'].shape; M, ma = p04.moon.disc(w, h, p04.MC, p04.MR, p04.moon.facing(p04.MC, tilt=p04.TILT), eclipse=p04.ECL, mix=0., gain=2.0, ss=3 if w <= 1400 else 2); F_, a = p04.fore(S, L, t); I = F_ + p04.veil(*p04.heaven(w, h), M, ma) * (1 - a)[..., None]; g, c = air(S, h, w, np.where(a > .5, L['z'], 1e5)); return I * (1 - c)[..., None] + g + c[..., None] * np.array([.030, .014, .030], 'f4')
def clear(S):
    """세운 무대를 걷고 사람들을 제자리로(시험용)"""
    for o in S.pop('stage', []) + [S.pop(k) for k in [k for k in S if k[:2] == 's_']]: bpy.data.objects.remove(o, do_unlink=True)
    m = S['crowd'].data; 'v0' in S and m.vertices.foreach_set('co', S['v0']); [m.attributes.remove(m.attributes[k]) for k in ('near', 'own') if k in m.attributes]; S['lights'] = S.pop('lights0', S['lights'])
def raw(w):
    """판을 그릴 때 남긴 빛 원본(네모 밖의 빛이 번져 들어오는 것까지 같게)"""
    q = np.load(Y + '/film/p04-light.npz'); h = w * 9 // 16; z = q['z'].astype('f4'); n = z.shape[1] // w; return dict(rgb=cv2.resize(q['rgb'].astype('f4'), (w, h), interpolation=cv2.INTER_AREA), a=cv2.resize(q['a'].astype('f4'), (w, h), interpolation=cv2.INTER_AREA), z=z[n // 2::n, n // 2::n].copy() if n > 1 else z)
def shoot(w, spp, box=BOX):
    """네모 자리만 그려 판의 빛 원본에 끼운다"""
    s = K.SC(); r = s.render; h = w * 9 // 16; k = w / 1280; r.resolution_x, r.resolution_y = w, h; s.cycles.samples = spp; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / 1280, box[2] / 1280, 1 - box[3] / 720, 1 - box[1] / 720; bpy.context.view_layer.update(); q = K.shoot(); r.use_border = r.use_crop_to_border = False; L = raw(w); y, x = round(box[1] * k), round(box[0] * k); c = q['z'].shape; sl = (slice(y, y + c[0]), slice(x, x + c[1])); L['z0'] = L['z'].copy()
    for n in ('rgb', 'a', 'z'): L[n][sl] = q[n]
    L['sec'] = q['sec']; return L
def cut(img, box=BOX): k = img.shape[1] / 1280; return img[round(box[1] * k):round(box[3] * k), round(box[0] * k):round(box[2] * k)]
def look(S, L): return K.finish(post(S, L).astype(np.float32), **LOOK)
def plain(S, w):
    """무대가 없는 같은 자리. 같은 길로 다시 셈한다"""
    q = dict(S); q['lights'] = S.get('lights0', S['lights']); return K.finish(p04.post(q, raw(w)).astype(np.float32), **LOOK)
def film(P, B, solid):
    """판 B 위에 얹으면 P 가 되는 (색, 가림). 무대는 온전히 가리고 빛만 번진 곳은 되도록 옅게"""
    d = P - B; a = np.maximum(d / np.maximum(1 - B, 1e-3), -d / np.maximum(B, 1e-3)).max(2); a = np.clip(np.maximum(K.blur(a.astype('f4'), 1.2), a) - .006, 0, 1); a = np.maximum(a, solid); h, w = a.shape; y, x = np.mgrid[0:h, 0:w].astype('f4'); e = np.minimum.reduce([x, w - 1 - x, y, h - 1 - y]) / (w / 40); e = np.clip(e, 0, 1); a = a * e * e * (3 - 2 * e); return np.clip(B + d / np.maximum(a, .02)[..., None], 0, 1), a
def solid(L):
    """무대가 온전히 가리는 자리: 바닥판, 치마, 아랫단, 계단의 테두리와 자리를 옮긴 사람들"""
    w = L['z'].shape[1]; k = w / 1280; px = lambda x, d, z: ((XC + x * F / d) * k, (HOR + (p04.HC - z) * F / d) * k); M = np.zeros(L['z'].shape, 'f4'); poly = lambda *q: cv2.fillPoly(M, [np.round(np.array([px(*p) for p in q]) * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); e = .02
    poly((-HW - e, D1, ZD), (HW + e, D1, ZD), (HW + e, D0 - .03, ZD), (-HW - e, D0 - .03, ZD)); poly((-HW, D0, ZD), (HW, D0, ZD), (HW, D0, ZT - .1), (-HW, D0, ZT - .1)); poly((-TW, D0, ZT), (TW, D0, ZT), (TW, T0 - .03, ZT), (-TW, T0 - .03, ZT)); poly((-TW, T0, ZT), (TW, T0, ZT), (TW, T0, .2), (-TW, T0, .2))
    for i in range(NS): poly((-SX, D0 - RUN * i, ZD - RISE * i), (SX, D0 - RUN * i, ZD - RISE * i), (SX, D0 - RUN * (i + 1), ZD - RISE * (i + 1)), (-SX, D0 - RUN * (i + 1), ZD - RISE * (i + 1))); poly((-SX, D0 - RUN * (i + 1), ZD - RISE * i), (SX, D0 - RUN * (i + 1), ZD - RISE * i), (SX, D0 - RUN * (i + 1), 0), (-SX, D0 - RUN * (i + 1), 0))
    m = (np.abs(L['z'] - L['z0']) > .02 * L['z0']) & (L['z'] < D1 + 1.); return np.maximum(cut(K.blur(np.clip(M, 0, 1), .45 * k)), K.blur(cut(m.astype('f4')), .7 * k))
def png(S, w, spp):
    """무대 한 장 (색, 가림)"""
    L = shoot(w, spp); P = cut(look(S, L)); B = cut(plain(S, w)); c, a = film(P, B, solid(L)); print('무대', round(L['sec']), 's', c.shape, flush=True); return c, a
if __name__ == '__main__':
    arg = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d; O = Y + '/film/c04-seven/v2'; os.makedirs(O, exist_ok=True)
    if '--frames' not in sys.argv or '--final' in sys.argv:
        w = arg('--w', 2560); spp = arg('--spp', 96); K.start(w, w * 9 // 16, spp, threads=arg('--threads', 2), **START); S = build(); pose(S, 0.); c, a = png(S, w, spp); c, a = [cv2.resize(q, ((BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2), interpolation=cv2.INTER_CUBIC) if w != 2560 else q for q in (c, a)]; cv2.imwrite(O + '/stage.png', (np.clip(np.dstack([c[..., ::-1], a]), 0, 1) * 255 + .5).astype('u1'))
    if '--frames' in sys.argv:
        import stand
        for f in range(156): c, a = stand.one(f); cv2.imwrite(f'{O}/{f:04d}.png', (np.dstack([c[..., ::-1], a]) * 255 + .5).astype('u1'))
        print('사람 156장', O)
