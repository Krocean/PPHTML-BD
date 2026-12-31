import sys, os, math; _H = os.path.dirname(os.path.abspath(__file__)); _Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [_Y + '/k', _Y + '/assets', _Y + '/scenes', _H, _Y + '/scenes/p05']
import k26 as K, people, moon, gate, flora, numpy as np, bpy, cv2
CIRCLE = (850, 296, 262); FLAME = (318, 561); QUIET = [(50, 60, 560, 440)]
LOOK = dict(ev=0., bloom=.13, vignette=.20, sat=1.18); START = dict(world=(.0016, .0008, .0008), bounces=4, clamp=4.); PERIOD = None
LENS = 40.; F = LENS / 36 * 1280; PXM = 13.0; HC = 6.8; FOOT = 582; HOR = FOOT - HC * PXM; YG = -7.4; DG = F / PXM; CX = -(CIRCLE[0] - 640) / PXM; CY = YG - DG; DM = 5000.   # 카메라 (CX, CY, HC). 광화문 앞면까지 DG
CAM = np.array([CX, CY, HC])
ME = (269, 24.54, .97, -52.)                                                              # '나': 화면 x, 거리(m), 크기, 도는 각
# 난간에 왼팔을 얹고 기대서서, 오른손으로 등불을 가슴 높이에 들고 광화문을 본다. 두 발은 땅에 붙인다 (앞 +y, 오른쪽 +x)
people.POSE['m04'] = dict(wear=None, fit=.86, hz=.620, pel=(.0, .0, .925), che=(-.020, .125, 1.198), nek=(-.036, .232, 1.368), roll=2., sr=-2., yaw=0., head=(-12, 14, 3), fl=(-.090, -.220, 0, 6), fr=(.115, -.050, 0, 20), hl=(-.206, .387, 1.020), pl=(-1., -.35, -.5), palml=((.60, .80, .0), (0, .1, -1.), .25), hr=(.290, .560, 1.135), pr=(.6, -.5, -.8), tipr=(.345, .780, 1.425), hem=(.0, .0))
def at(px, py, d): return CAM + np.array([(px - 640) / F * d, d, -(py - HOR) / F * d])
MC, MR = None, None
def crowd_points(seed=1, dens=3.1):
    """광장에 선 사람들의 자리 (n,2). 가운데 어도(길)는 비운다"""
    g = np.random.default_rng(seed); s = 1 / math.sqrt(dens); x = np.arange(-78, 82, s); y = np.arange(CY + 24, YG - 3.0, s); X, Y = np.meshgrid(x, y); X = X + (np.arange(len(y)) % 2)[:, None] * s / 2; P = np.stack([X.ravel(), Y.ravel()], 1) + g.normal(0, .17, (X.size, 2)); d = P[:, 1] - CY; m = np.abs((P[:, 0] - CX) / d) < .56
    m &= np.abs(P[:, 0]) > 3.5 + .5 * people.noise(np.c_[P[:, 1], 0 * d, np.sign(P[:, 0])], .2) + g.exponential(.25, len(P)); m &= g.random(len(P)) < .93; return P[m]
def people_mesh(P, seed=2):
    """멀리서 보는 사람들: 머리와 어깨, 치켜든 팔. 그물 하나"""
    g = np.random.default_rng(seed); n = len(P); hgt = g.normal(1.68, .08, n); yaw = g.normal(0, .25, n) + np.arctan2(-P[:, 0], 40.); A = gate.Acc(); A.ball('a', np.zeros(3), (.105, .115, .135), 7, 5); bh, fh = A.d['a'][0]; B = gate.Acc(); B.ball('a', np.zeros(3), (.25, .165, .42), 8, 5); bb, fb = B.d['a'][0]; C = gate.Acc(); C.tube('a', [(0, 0, 0), (0, 0, .5), (0, 0, 1.)], [.062, .055, .045], 5); ba, fa = C.d['a'][0]; ba = ba[:15]; fa = fa[:10]
    V, Fc, k = [], [], 0; R = np.stack([np.stack([np.cos(yaw), -np.sin(yaw)], -1), np.stack([np.sin(yaw), np.cos(yaw)], -1)], -2); rot = lambda b: np.concatenate([np.einsum('nij,kj->nki', R, b[:, :2]), np.broadcast_to(b[None, :, 2:], (n, len(b), 1))], -1); O = np.c_[P, hgt]
    for b, f, off in ((bh, fh, (0, 0, -.13)), (bb, fb, (0, 0, -.62))): q = rot(b) + (O + off)[:, None]; V.append(q.reshape(-1, 3)); Fc.append((f[None] + (np.arange(n) * len(b))[:, None, None]).reshape(-1, 4) + k); k += n * len(b)
    sd = np.where(g.random(n) < .75, 1., -1.); sh = np.c_[sd * .19, 0 * sd, 0 * sd]; sh = np.einsum('nij,nj->ni', R, sh[:, :2]); S = np.c_[P + sh, hgt - .30]; ang = g.normal(.18, .22, n); az = g.uniform(0, 6.28, n); L = g.uniform(.50, .68, n); E = S + np.c_[np.sin(ang) * np.cos(az), np.sin(ang) * np.sin(az) + .10, np.cos(ang)] * L[:, None]; q = S[:, None] + (E - S)[:, None] * ba[None, :, 2:] + np.concatenate([ba[:, :2], 0 * ba[:, :1]], 1)[None]; V.append(q.reshape(-1, 3)); Fc.append((fa[None] + (np.arange(n) * len(ba))[:, None, None]).reshape(-1, 4) + k); return np.concatenate(V), np.concatenate(Fc), E + [0, 0, .16]
def lights(S):
    """응원봉: 월드 자리 (n,3), 색 (n,3) 선형(빛의 양), 크기 (n,) m, 웹에서 물결치게 쓸 것"""
    return S['lights'][:3]
HALO = np.array([(.555, .080, 1.62), (1.16, .82, 1.24), (1.38, .14, .66)]); CORE = np.array([(1.08, .74, 1.42), (1.34, 1.06, 1.32), (1.46, .70, 1.05)])         # 보라, 흰빛, 분홍: 번지는 빛과 심지
def _lights(E, seed=4):
    """광화문에서 퍼져 나오는 동심원의 물결: 깊은 보라 7할, 흰빛 2할, 분홍 1할. 자리, 번지는 빛(깊은 색), 크기, 물결의 때, 심지의 빛(거의 흰 연보라)"""
    g = np.random.default_rng(seed); n = len(E); d = E[:, 1] - CY; r = np.hypot(E[:, 0], E[:, 1] - YG); Q = np.c_[E[:, :2], 0 * E[:, 0]]; q = people.noise(Q, .045, (3, 1, 0)); ph = r / 13. * 2 * np.pi + q * 1.3; up = .5 + .5 * np.cos(ph); z = people.noise(Q, .022, (1, 5, 2)) + .55 * people.noise(Q, .07, (2, 0, 7)); hi, lo = np.quantile(z, [.83, .09]); k = np.where(z > hi, 1, np.where(z < lo, 2, 0)); k = np.where(g.random(n) < .14, g.choice(3, n, p=[.50, .35, .15]), k); c = HALO[k]; w = CORE[k]; f = np.exp(g.normal(0, .60, n)) * (.15 + 1.75 * up ** 2.2) * (62. / d) ** 1.75; f *= np.where(g.random(n) < .012, 5., 1.) * np.where(g.random(n) < .10, .12, 1.); E = E + np.c_[0 * d, 0 * d, .24 * up]; return E, (c * f[:, None]).astype('f4'), np.full(n, .047, 'f4') * np.exp(g.normal(0, .16, n)).astype('f4'), ph.astype('f4'), (w * f[:, None]).astype('f4')
def pave():
    """월대의 넓은 돌: 윗면은 큰 판, 옆면은 쌓은 돌. 비 갠 뒤처럼 물기가 있다"""
    n = K.N('pave'); c = n.coord(); g = n('NewGeometry'); up = n.map(n('SeparateXYZ', [g.outputs['True Normal']]).outputs[2], .5, .6); q = n('SeparateXYZ', [c]); side = n('CombineXYZ', [q.outputs[1], q.outputs[2], 0.]); v = n.mix(up, side, c); w = n('TexNoise', Vector=c, Scale=1.3, Detail=3); v = n('VectorMath', [v, n('VectorMath', [w.outputs[1], (.5, .5, .5)], operation='SUBTRACT')], operation='ADD') if 0 else v
    b = n('TexBrick', Vector=v, Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1., Mortar_Size=.020, Mortar_Smooth=.35, Brick_Width=1.7, Row_Height=.86, Bias=0.); a = n('TexNoise', Vector=c, Scale=.9, Detail=7, Roughness=.62); s = n('TexVoronoi', Vector=c, Scale=70.); col = n.mix(b.outputs[0], (.115, .108, .101), (.270, .256, .240)); col = n.mix(n.map(a.outputs[0], .35, .68), n.mix(.28, col, (.05, .047, .044)), col); col = n.mix(n.map(s.outputs[1], .70, .80), col, (.060, .057, .055)); col = n.mix(b.outputs['Fac'], col, (.018, .016, .015))
    r = n.math('ADD', n.map(a.outputs[0], .36, .64, .30, .56), n.math('MULTIPLY', b.outputs['Fac'], .3)); h = n.math('ADD', n.math('MULTIPLY', b.outputs['Fac'], -1.), n.math('ADD', n.math('MULTIPLY', b.outputs[0], .10), n.math('MULTIPLY', n('TexNoise', Vector=c, Scale=38., Detail=4).outputs[0], .22))); return n.out(n.bsdf(Base_Color=col, Roughness=r, Normal=n.bump(h, .55, .012)))
OPEN = 84.
def doors(M, par):
    """홍예마다 두 짝의 널문. 가운데 문은 안으로 활짝 열려 있다"""
    A = gate.Acc()
    for j, (cx, w, h) in enumerate(gate.ARCH):
        for sx in (-1, 1):
            a = math.radians(OPEN if j == 0 else 0.); R = np.array([[math.cos(a), sx * math.sin(a), 0], [-sx * math.sin(a), math.cos(a), 0], [0, 0, 1.]]).T; H = np.array([cx + sx * w / 2, -3.3, 0.]); L = lambda p: H + R @ np.array(p, float); n = 6; W = w / 2 + .02
            for i in range(n): A.box('door', L((-sx * W * (i + .5) / n, 0, h / 2)), (W / n - .018, .11, h), R)
            for z in np.linspace(.55, h - .9, 5): A.box('dark', L((-sx * W / 2, -.065, z)), (W * .97, .03, .17), R); [A.ball('gold', L((-sx * W * (i + .5) / n, -.085, z)), (.055, .05, .055), 8, 5) for i in range(n)]
    M['door'] = gate.paint('door', (.135, .034, .020), .55, .45); return A.out(M, par, ())
def bright(me, k):
    """멀리서도 등불로 보이게 등의 창호지만 k 배 밝힌다(둘레에 닿는 빛은 그대로)"""
    for o in me.children_recursive:
        if o.name.startswith('lantern.paper') and 'lit' not in o.active_material:
            mt = o.active_material; mt['lit'] = 1; nt = mt.node_tree
            for i in [n.inputs['Strength'] for n in nt.nodes if n.type == 'EMISSION']:
                if i.is_linked: f = i.links[0].from_socket; h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; h.inputs[1].default_value = k; nt.links.new(f, h.inputs[0]); nt.links.new(h.outputs[0], i)
                else: i.default_value *= k
def family(o):
    q = [o]
    for x in q: q += list(x.children)
    return q
def only(l, objs, name):
    """빛 l 이 objs 만 비추게 한다"""
    c = bpy.data.collections.new(name); [c.objects.link(x) for x in objs if x.type != 'EMPTY']; l.light_linking.receiver_collection = c; return l
def walker(S):
    zt = S['terrace_z']; x, d, k, r = ME; me = S['me'] = people.me(page=4, power=95., scale=k); me.rotation_euler[2] = math.radians(r); me.location = (CX + (x - 640) / F * d, CY + d, zt + .02); bright(me, 2.7)
    p = np.array(me.location); F_ = family(me); S['me_rim'] = only(K.light('AREA', tuple(p + [3.4, 4.6, 3.1]), tuple(p + [0, 0, 1.1]), e=300, col=(1., .30, .12), size=2.6, name='me_rim', cam=False), F_, 'me_rim'); S['me_fill'] = only(K.light('AREA', tuple(p + [-3.2, -5.2, 2.6]), tuple(p + [0, 0, 1.]), e=60, col=(1., .84, .70), size=4.5, name='me_fill', cam=False), F_, 'me_fill')
def but(l, objs):
    """빛 l 이 objs 만은 비추지 않게 한다"""
    c = bpy.data.collections.new(l.name + '.but'); [c.objects.link(x) for x in objs if x.type != 'EMPTY']; l.light_linking.receiver_collection = c
    for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    return l
def passage(S):
    """가운데 문은 활짝 열려 있고, 무대 뒤의 보랏빛이 통로의 안개에 풀려 부드럽게 새어 나온다. 아래 가운데가 밝고 천장과 가장자리로 갈수록 어둡다"""
    V = (.50, .20, 1.); S['gap'] = K.light('AREA', (0, 6.2, 2.4), (0, -8., 1.0), e=640, col=V, size=4.2, size_y=4.0, name='gap', cam=False); S['spill'] = K.light('AREA', (0, -7.0, 4.4), (0, -13., 0.), e=300, col=V, size=3.6, size_y=1.6, name='spill', cam=False)
    n = K.N('inner'); q = n('SeparateXYZ', [n.coord()]); x, z = q.outputs[0], q.outputs[2]; r = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('DIVIDE', x, 2.6), 2.), n.math('POWER', n.math('DIVIDE', n.math('SUBTRACT', z, .9), 3.6), 2.))); u = n.map(r, .0, 1.35, 1., 0.); f = n('TexNoise', Vector=n.coord(), Scale=.55, Detail=3).outputs[0]; k = n.math('MULTIPLY', n.math('POWER', u, 1.7), n.map(f, .3, .7, .72, 1.25))
    m = n.out(n('Emission', Color=n.mix(u, (.13, .035, .42), (.58, .34, 1.)), Strength=n.math('ADD', n.math('MULTIPLY', k, .62), .020))); m.cycles.emission_sampling = 'NONE'; S['inner'] = K.mesh('inner', np.array([(-4., 7.3, -.2), (4., 7.3, -.2), (4., 7.3, 7.), (-4., 7.3, 7.)]), np.array([[0, 1, 2, 3]]), m, smooth=False)
def build():
    K.camera(tuple(CAM), tuple(CAM + [0, 1, 0]), lens=LENS, shift=(0, (HOR - 360) / 1280), clip=(.1, 20000)); _fit()
    S = gate.build(); M = S['mats']; S['doors'] = doors(M, S['gate']); rg = np.random.default_rng(5)
    bpy.ops.mesh.primitive_plane_add(size=900); o = S['ground'] = bpy.context.object; n = K.N('plaza'); c = n.coord(); b = n('TexBrick', Vector=c, Color1=(.075, .070, .066), Color2=(.052, .050, .048), Mortar=(.02, .02, .02), Scale=1., Mortar_Size=.012, Brick_Width=1.2, Row_Height=.6); t = n('TexNoise', Vector=c, Scale=.5, Detail=8); o.data.materials.append(n.out(n.bsdf(Base_Color=b.outputs[0], Roughness=n.map(t.outputs[0], .38, .62, .07, .34), Normal=n.bump(b.outputs['Fac'], -.3, .02))))
    # 사람들과 응원봉
    P = crowd_points(); V, Fc, E = people_mesh(P); S['crowd'] = K.mesh('crowd', V, Fc, K.plain('crowd', (.016, .015, .017), .8), smooth=True); S['lights'] = _lights(E); print('people', len(P))
    # 돌난간과 '나'의 자리
    A = gate.Acc(); px, dm = 105 / 1.72, F * 1.72 / 105; zt = HC - (590 + .735 * px - HOR) / px; y1 = CY + dm + 1.9; x1 = CX + (452 - 640) / F * (dm + 1.9); x0 = CX - 24; S['terrace_z'] = zt; A.box('slab', ((x0 + x1) / 2, (y1 + CY + 2) / 2, zt - 4), (x1 - x0, y1 - CY - 2, 8.)); A.box('slab', ((x0 + x1) / 2, y1 + .1, zt - .12), (x1 - x0 + .3, .5, .24))
    A.box('pave', ((x0 + x1) / 2, (y1 + CY + 2) / 2, zt - 3.99), (x1 - x0, y1 - CY - 2.02, 8.02)); M['pave'] = pave()
    def rail(a, b):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); m = max(1, round(L / 1.75)); t = (b - a) / L
        for i in range(m + 1):
            p = a + (b - a) * i / m; A.box('slab', p + [0, 0, .52], (.23, .23, 1.04), None, .93); A.box('slab', p + [0, 0, 1.07], (.30, .30, .07)); A.ball('slab', p + [0, 0, 1.15], (.13, .13, .06), 12, 6); A.ball('slab', p + [0, 0, 1.27], (.105, .105, .13), 12, 9); A.ball('slab', p + [0, 0, 1.40], (.035, .035, .05), 8, 5)
        for i in range(m): p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; A.tube('slab', [p + [0, 0, .86], q + [0, 0, .86]], .088, 8); A.beam('slab', p + [0, 0, .12], q + [0, 0, .12], .18, .24); c = (p + q) / 2; A.box('slab', c + [0, 0, .40], (.12, .13, .34), None, 1.); A.ball('slab', c + [0, 0, .66], (.20, .085, .12), 10, 6); A.box('slab', c + [0, 0, .30], (L / m - .3, .05, .13))
    rail((x0 + (x1 - x0) % 1.75, y1 - .25, zt), (x1 - .2, y1 - .25, zt)); S['terrace'] = bpy.data.objects.new('terrace', None); K.link(S['terrace']); A.out(M, S['terrace'], ('slab',)); S['terrace_box'] = (x0, x1, y1, zt)
    # '나': 겨울 외투. 난간에 기대서서 등불을 들고 광화문을 본다
    walker(S)
    # 북악산과 인왕산의 먼 능선
    x = np.linspace(-900, 900, 300); h = 58 + 95 * np.exp(-((x + 95) / 92) ** 2) + 40 * np.exp(-((x + 40) / 170) ** 2) + 62 * np.exp(-((x + 470) / 120) ** 2) + 34 * np.exp(-((x - 330) / 200) ** 2) + 5 * people.noise(np.c_[x, 0 * x, 0 * x], .012) + 1.6 * people.noise(np.c_[x, 0 * x, 0 * x], .09); sx = 640 + (x - CX) / (1500. - CY) * F; free = np.clip((np.abs(sx - CIRCLE[0]) - CIRCLE[2] - 14) / 95, 0, 1); h = h * (free * free * (3 - 2 * free)) + 22 * (1 - free * free * (3 - 2 * free)); V = np.r_[np.c_[x, np.full(300, 1500.), h * 1.0 - 60], np.c_[x, np.full(300, 1500.), 0 * x - 200]]; i = np.arange(299); S['hills'] = K.mesh('hills', V, np.stack([i + 300, i + 301, i + 1, i], 1), K.plain('hill', (.004, .003, .003), 1.), smooth=False)
    # 담 너머 소나무
    pr = [flora.pine(f'pine{i}', 21 + 5 * i, 7.2, (.9 - 1.6 * i, .2), .19, 10, .40, 2.5, 4, 26, 12, rad=.012) for i in range(2)]; S['pines'] = pr
    for i in range(20): x = [-74, -69, -63.5, -59, -55, -49.5, -46, -41, -37.5, -31.5, -27, -22.5, 20.5, 24.5, 28.5, 33, 38, 43, 48, 54][i]; o = pr[i] if i < 2 else flora.plant(pr[i % 2], f'pp{i}', (0, 0, 0)); o.location = (x, 13 + 9 * rg.random(), 0); o.scale = (rg.uniform(.95, 1.45),) * 3; o.rotation_euler[2] = rg.uniform(0, 6.28)
    # 빛: 처마 밑 등(두 층), 육축 아래 등, 홍예 안, 응원봉의 반사, 달의 붉은 뒷빛
    W = K.kelvin(2600); W2 = K.kelvin(3100); E1 = 2300.
    S['eave1'] = K.light('AREA', (0, -6.3, 9.25), (0, -5.2, 12.5), e=E1, col=W, size=26, size_y=.25, name='eave1', cam=False); S['eave2'] = K.light('AREA', (0, -4.9, 14.05), (0, -3.7, 17.), e=E1 * .8, col=W, size=22, size_y=.22, name='eave2', cam=False)
    S['sign_l'] = only(K.light('AREA', (0, -10.2, 12.9), (0, -4.9, 15.1), e=112, col=K.kelvin(3300), size=6.5, size_y=1.5, name='sign_l', cam=False), S['sign'], 'sign_l'); but(S['eave2'], S['sign'])
    S['base_l'] = [K.light('SPOT', (x, YG - 1.5, .15), (x, YG + .1, 6.2), e=1500, col=W2, size=.10, spot=60, blend=1., name=f'base{i}', cam=False) for i, x in enumerate((-16.2, -13.5, -6.5, -4.1, 4.1, 6.5, 13.5, 16.2))]
    S['base_fill'] = K.light('AREA', (0, YG - 5., 1.2), (0, YG, 6.), e=330, col=W2, size=34, size_y=1.2, name='base_fill', cam=False)
    S['wall_l'] = [K.light('SPOT', (x, 1.3, .15), (x, 3.0, 4.2), e=900, col=W, size=.10, spot=66, blend=1., name='wl', cam=False) for x in (-70, -61, -52, -43, -34, -25, 25, 34)]
    for i, (cx, aw, ah) in enumerate(gate.ARCH): S[f'arch{i}'] = K.light('AREA', (cx, -4.6, .15), (cx, -4.3, 5.), e=130 if i == 0 else 85, col=W, size=aw * .7, size_y=.8, name='arch', cam=False)
    passage(S)
    S['sea'] = K.light('AREA', (0, -52, 7.5), (0, -50, 0), e=4200, col=(1., .60, .42), size=110, size_y=70, name='sea', cam=False)
    S['moonlight'] = K.light('SUN', (0, 0, 0), tuple(CAM - MC), e=2.4, col=(1., .20, .06), size=8., name='moonlight', cam=False); S['rim'] = K.light('SUN', (0, 0, 0), (.25, -1., -1.05), e=2.6, col=(1., .34, .17), size=12., name='rim', cam=False); S['city'] = K.light('SUN', (0, 0, 0), (.80, 1., -.55), e=1.5, col=(1., .56, .36), size=50., name='city', cam=False); only(S['city'], [S[q] for q in ('tile', 'tilek', 'lime') if q in S], 'roofs')
    # 젖은 돌에 비치는 달(거울 빛에만 보인다)
    t = np.linspace(0, 2 * np.pi, 64, endpoint=False); v = MC - CAM; v = v / np.linalg.norm(v); e = np.cross(v, [0, 0, 1.]); e /= np.linalg.norm(e); u = np.cross(e, v); o = S['mirror_moon'] = K.mesh('mirror_moon', np.r_[[MC], MC + MR * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * u)], np.array([[0, i + 1, (i + 1) % 64 + 1] for i in range(64)]), K.glow('mirror_moon', (1., .235, .055), .85), smooth=False); o.visible_camera = o.visible_diffuse = o.visible_transmission = o.visible_shadow = o.visible_volume_scatter = False; o.data.materials[0].cycles.emission_sampling = 'NONE'
    K.SC().render.film_transparent = True; return S
def pose(S, t=0.):
    K.camera(tuple(CAM), tuple(CAM + [0, 1, 0]), lens=LENS, shift=(0, (HOR - 360) / 1280), clip=(.1, 20000)); _fit()
def _fit():
    global MC, MR
    if MC is not None: return
    c = K.SC().camera; keep = (c.location.copy(), c.rotation_quaternion.copy(), c.data.lens, c.data.shift_x, c.data.shift_y); c = K.camera(tuple(CAM), tuple(CAM + [0, 1, 0]), lens=LENS, shift=(0, (HOR - 360) / 1280), clip=(.1, 20000)); px, py = CIRCLE[:2]; R = DM * math.sin(math.atan(CIRCLE[2] / F))
    for _ in range(6): v = at(px, py, 1.) - CAM; MC = CAM + v / np.linalg.norm(v) * DM; MR = R; x, y, r, _e = K.circle_fit(K.px(_rim())[0]); px += CIRCLE[0] - x; py += CIRCLE[1] - y; R *= CIRCLE[2] / r
    c.location, c.rotation_quaternion, c.data.lens, c.data.shift_x, c.data.shift_y = keep; bpy.context.view_layer.update()
def _rim():
    o = np.array(K.SC().camera.matrix_world)[:3, 3]; v = MC - o; d = np.linalg.norm(v); v /= d; a = math.asin(MR / d); e = np.cross(v, [0, 0, 1.]); e /= np.linalg.norm(e); u = np.cross(e, v); t = np.linspace(0, 2 * np.pi, 72, endpoint=False); L = d * math.cos(a); return o + L * (math.cos(a) * v + math.sin(a) * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * u))
def rim(S): _fit(); return _rim()
TILT = -12.; ECL = (1.235, -.955)                                      # 지구 그림자의 가운데(달 반지름 단위)
def heaven(w, h, hy=HOR, zoom=1.):
    """붉은 지평선 빛이 도는 하늘 (h,w,3) 과 그 세기 (h,1,1). hy = 지평선의 화면 높이, zoom = 렌즈의 배율"""
    y = HOR + (np.linspace(0, 720, h)[:, None, None] - hy) / zoom; g = np.clip((y - 230) / 270, 0, 1) ** 2.2; return np.repeat(np.array([.0016, .0009, .0012], 'f4') + np.array([.030, .0095, .0062], 'f4') * g, w, 1).astype('f4').copy(), g
def veil(sky, g, M, ma): m = ma[..., None]; return sky * (1 - m) + M * (1 - .25 * g)                 # 하늘 앞에 달. 달 앞에는 아무것도 두지 않는다(원이 온전해야 한다)
HK, CK = 2.6, 1.5                                                                         # 번지는 빛과 심지의 세기
def fore(S, L, t=0.):
    """앞 그림(미리 곱한 빛)과 덮는 정도: 문루, 사람들, 응원봉의 바다. S['glow'](t) 가 있으면 응원봉마다의 밝기(n,)를 곱한다"""
    h, w = L['z'].shape; k = w / 1280; a = np.clip(L['a'], 0, 1); Z = np.where(a > .5, L['z'], 1e5).astype('f4'); P, c, s = lights(S); e = S['glow'](t)[:, None] if 'glow' in S else 1.; g = np.zeros((h, w, 3), 'f4'); K.sparks(g, Z, P, s * 1.45, c * e * HK, soft=.35, minpx=.72); q = max(w // 320, 1); lo = cv2.resize(g, (w // q, h // q), interpolation=cv2.INTER_AREA); K.sparks(g, Z, P, s * .62, S['lights'][4] * e * CK, soft=.35, minpx=.50); near, wide = [cv2.resize(K.blur(lo, r * k / q), (w, h), interpolation=cv2.INTER_LINEAR) for r in (16, 52)]
    z = np.where(a > .02, L['z'], 1e5); f = (1 - np.exp(-np.maximum(z - 24, 0) / 70.))[..., None]; fg = K.haze(L['rgb'], np.where(z < 9e4, z, 0), 620., (.017, .0062, .0045), start=70.); wd = np.roll(wide, -int(34 * k), 0); return fg + g + (near * .16 + wd * .34) * f, a
def post(S, L, t=0.):
    _fit(); h, w = L['z'].shape; M, ma = moon.disc(w, h, MC, MR, moon.facing(MC, tilt=TILT), eclipse=ECL, mix=0., gain=2.0, ss=3 if w <= 1400 else 2); F_, a = fore(S, L, t); return F_ + veil(*heaven(w, h), M, ma) * (1 - a)[..., None]
if __name__ == '__main__': K.page(globals())
