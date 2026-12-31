"""불의 말: 숯처럼 검은 몸, 갈라진 틈의 불, 온몸에서 뒤로 날리는 불꽃 올, 갈기와 꼬리.
  F = fire.Horse(hs=4.3)                       # 장면에 물체를 만든다 (어깨 높이 hs m)
  F.pose(phase, place, t, period, gait='gallop')   # place(v)-> 월드. t 초, 불꽃은 period 초마다 되풀이
  F.burn(front=9., heat=1., eye=1.)                # 불이 눈에서 몸으로 번지는 만큼(front: 눈에서 잰 거리, 어깨 높이 1), 불의 세기, 눈동자의 빛
"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets')]
import numpy as np, bpy, k26 as K, animals as A
def _burn(n, far):
    """불이 번진 자리만 탄다. 번지는 앞줄은 더 밝다"""
    f = n('Value', name='front'); f.outputs[0].default_value = 9.; h = n('Value', name='heat'); h.outputs[0].default_value = 1.; d = n.math('SUBTRACT', f.outputs[0], far); on = n.map(d, 0., .10); edge = n.math('MULTIPLY', on, n.map(d, .34, .06)); return n.math('MULTIPLY', h.outputs[0], n.math('ADD', on, n.math('MULTIPLY', edge, 2.2)))
GHOST = False                                                      # True: 타서 사라질 수 있는 말 (burn(gone=0..1))
def _gone(n, sh, u=None):
    if not GHOST: return sh
    g = n('Value', name='gone'); g.outputs[0].default_value = 0.; q = n('TexNoise', Vector=n('Attribute', attribute_name='rest').outputs['Vector'], Scale=4.5, Detail=6).outputs[0] if u is None else u; f = n.map(n.math('SUBTRACT', n.math('MULTIPLY', g.outputs[0], 1.3), q), 0., .08); return n('MixShader', [f, sh, n('BsdfTransparent')])
TUNE = dict(grain=0., base=-.10, lick=.82, rim=.56, shade=1., face=.76, hoof=0., fine=.5)                            # 쉬는 말의 몸(grain 1): 바탕의 뜨거움, 불결, 가장자리, 근육의 명암, 얼굴의 어두움, 발굽, 잔 금
FLOW = dict(fa=0., fb=.26, fw=0., fn=1.); SPEED, LAP = .36, 1.5                                                    # 불결이 몸 위를 뒤로 흐르는 빠르기(어깨 높이/초)와, 두 겹이 번갈아 드는 박자(초). 되풀이의 끝과 처음이 이어진다
def _grain(n, c, hot, fine):
    """쉬는 말의 몸: 얼룩이 아니라 몸의 결을 따라 뒤로 흐르는 불. 근육의 볼록한 데는 밝고 고랑은 어둡다 -> (뜨거움 0..1, 명암)"""
    M = n.math; val = {}
    for q_ in TUNE: o = n('Value', name=q_); o.outputs[0].default_value = TUNE[q_]; val[q_] = o.outputs[0]
    V = lambda v, s: n('VectorMath', [v, s], operation='MULTIPLY').outputs[0]; mix = lambda a, b, w: M('ADD', M('MULTIPLY', a, M('SUBTRACT', 1., w)), M('MULTIPLY', b, w)); sp = n('SeparateXYZ', [c]); x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    leg = n.map(z, .66, .46); nk = M('MULTIPLY', n.map(x, .34, .54), n.map(z, .82, 1.0)); diag = n('CombineXYZ', [M('ADD', M('MULTIPLY', x, .62), M('MULTIPLY', z, .78)), y, M('SUBTRACT', M('MULTIPLY', z, .62), M('MULTIPLY', x, .78))]).outputs[0]
    for q_ in FLOW: o = n('Value', name=q_); o.outputs[0].default_value = FLOW[q_]; val[q_] = o.outputs[0]
    add = lambda v, *k: n('VectorMath', [v, n('CombineXYZ', list(k)).outputs[0]], operation='ADD').outputs[0]; warp = n('VectorMath', [n('VectorMath', [n('TexNoise', Vector=c, Scale=2.1, Detail=2).outputs['Color'], (.5, .5, .5)], operation='SUBTRACT').outputs[0], (.10, .22, .30)], operation='MULTIPLY').outputs[0]
    w_ = lambda v: n('VectorMath', [v, warp], operation='ADD').outputs[0]; body, neck, limb = w_(c), w_(diag), w_(c); tex = lambda v, s, sc, dt: M('SUBTRACT', n('TexNoise', Vector=V(v, s), Scale=sc, Detail=dt, Distortion=.9).outputs[0], .5)
    def fl(v, ax, s, sc, dt):
        """두 겹이 번갈아 뒤로 흐른다: 한 겹이 처음으로 돌아갈 때는 다른 겹만 보인다"""
        L = [tex(add(v, *[(M('MULTIPLY', val[k], ax[i]) if ax[i] else 0.) if i != 1 else off for i in range(3)]), s, sc, dt) for k, off in (('fa', 0.), ('fb', 7.3))]; return M('ADD', .5, M('MULTIPLY', mix(L[0], L[1], val['fw']), val['fn']))
    f = mix(mix(fl(body, (1., 0, 0), (1.1, 5., 5.), 2.3, 7), fl(neck, (1., 0, 0), (1.1, 5., 5.), 2.3, 7), nk), fl(limb, (0, 0, -1.), (5.5, 5.5, 1.5), 2.2, 6), leg); lick = n.map(f, .36, .66)
    N = n('NewGeometry').outputs['Normal']; dot = n('VectorMath', [N, (-.30, -.52, .80)], operation='DOT_PRODUCT').outputs['Value']; sh = n.map(dot, -.45, .90, 0., 1.); lw = n('LayerWeight', Blend=.32).outputs['Facing']; rim = M('MULTIPLY', lw, lw)
    head = M('MULTIPLY', n.map(x, .74, .88), n.map(z, .92, 1.06)); hoof = n.map(z, .125, .085)
    e = M('ADD', val['base'], M('ADD', M('MULTIPLY', lick, val['lick']), M('MULTIPLY', hot, .18))); e = M('MULTIPLY', e, M('SUBTRACT', 1., M('MULTIPLY', head, val['face']))); e = M('ADD', e, M('ADD', M('MULTIPLY', M('MULTIPLY', rim, M('SUBTRACT', 1., M('MULTIPLY', head, .55))), val['rim']), M('MULTIPLY', M('MULTIPLY', fine, lick), val['fine']))); e = M('ADD', e, M('MULTIPLY', hoof, val['hoof']))
    return val['grain'], e, mix(1., M('ADD', .42, M('MULTIPLY', sh, .85)), M('MULTIPLY', val['shade'], M('SUBTRACT', 1., hoof))), mix
def _ember(name, k=1.):
    n = K.N(name); c = n('Attribute', attribute_name='rest').outputs['Vector']
    q = n('TexNoise', Vector=c, Scale=5.2, Detail=9, Distortion=1.1).outputs[0]; wob = lambda sc, am: n('VectorMath', [c, n('VectorMath', [n('VectorMath', [n('TexNoise', Vector=c, Scale=sc, Detail=5).outputs['Color'], (.5, .5, .5)], operation='SUBTRACT').outputs[0], (am, am, am)], operation='MULTIPLY').outputs[0]], operation='ADD').outputs[0]
    v = n('TexVoronoi', Vector=wob(9., .085), Scale=11., feature='DISTANCE_TO_EDGE').outputs[0]; v2 = n('TexVoronoi', Vector=wob(26., .034), Scale=39., feature='DISTANCE_TO_EDGE').outputs[0]; wd = n('TexNoise', Vector=c, Scale=7.5, Detail=4).outputs[0]
    c1 = n.math('MULTIPLY', n('MapRange', [v, n.map(wd, .34, .66, .014, .062), 0., 0., 1.]), n.map(q, .38, .58)); c2 = n.math('MULTIPLY', n.map(v2, .040, .0), n.math('MULTIPLY', n.map(wd, .46, .60), .72)); crack = n.math('MAXIMUM', c1, c2)                      # 갈라진 틈: 굵은 것은 굵기가 들쭉날쭉, 그 사이로 잔 금
    hot = n('Attribute', attribute_name='hot').outputs['Fac']; e = n.math('ADD', n.math('MULTIPLY', crack, 1.35), n.math('MULTIPLY', n.map(q, .52, .80), hot)); gr, e2, sh, mix = _grain(n, c, hot, c2); e = mix(e, e2, gr); sh = mix(1., sh, gr); col = n.ramp(e, (0., (.0, .0, .0)), (.30, (.10, .004, .0)), (.52, (1., .13, .010)), (.8, (1., .48, .10)), (1., (1., .80, .40)))
    bump = n('Bump', Strength=.55, Distance=.05, Height=n.math('ADD', n('TexNoise', Vector=c, Scale=38., Detail=6).outputs[0], n.map(v, .0, .10)).outputs[0] if hasattr(n.math('ADD', 0, 0), 'outputs') else n.math('ADD', n('TexNoise', Vector=c, Scale=38., Detail=6).outputs[0], n.map(v, .0, .10)))
    on = _burn(n, n('Attribute', attribute_name='far').outputs['Fac']); body = n.bsdf(Base_Color=(.012, .008, .007), Roughness=.62, Normal=bump.outputs[0], Emission_Color=col, Emission_Strength=n.math('MULTIPLY', n.math('MULTIPLY', on, 8. * k), sh))
    # 눈: 젖은 검은 구슬 안의 불씨. 가로로 긴 눈동자 둘레로 홍채가 결을 따라 탄다
    s = n('SeparateXYZ', [n('Attribute', attribute_name='iris').outputs['Vector']]); x, z = n.math('MULTIPLY', s.outputs[0], .74), s.outputs[2]; r = n.math('SQRT', n.math('ADD', n.math('MULTIPLY', x, x), n.math('MULTIPLY', z, z))); a = n.math('ARCTAN2', z, x); fb = n('TexNoise', Vector=n('CombineXYZ', [n.math('MULTIPLY', n.math('COSINE', a), 7.), n.math('MULTIPLY', n.math('SINE', a), 7.), n.math('MULTIPLY', r, 30.)]).outputs[0], Scale=2.2, Detail=5).outputs[0]
    ring = n.math('MULTIPLY', n.map(r, .0055, .0085), n.map(r, .0205, .0150)); e = n.math('MULTIPLY', ring, n.map(fb, .32, .72)); ic = n.ramp(e, (0., (0., 0., 0.)), (.25, (.42, .02, .001)), (.6, (1., .22, .015)), (1., (1., .66, .22))); v = n('Value', name='eye'); v.outputs[0].default_value = 1.
    ball = n.bsdf(Base_Color=(.004, .002, .0015), Roughness=.05, Coat_Weight=1., Coat_Roughness=.02, Emission_Color=ic, Emission_Strength=n.math('MULTIPLY', v.outputs[0], 7.)); return n.out(_gone(n, n('MixShader', [n('Attribute', attribute_name='ball').outputs['Fac'], body, ball])))
def _iris(name):
    """가까이서 보는 눈: 젖은 검은 구슬 속에서 타는 홍채. ev = 눈틀 안의 자리(x 앞뒤, z 위아래, 반지름 1)"""
    n = K.N(name); s = n('SeparateXYZ', [n('Attribute', attribute_name='ev').outputs['Vector']]); x, z = s.outputs[0], s.outputs[2]; M = n.math; sq = lambda a, b: M('SQRT', M('ADD', M('MULTIPLY', a, a), M('MULTIPLY', b, b)))
    pu = n('Value', name='pupil'); pu.outputs[0].default_value = 1.; r = sq(x, z); rp = M('DIVIDE', sq(M('MULTIPLY', x, 1 / .37), M('MULTIPLY', z, 1 / .205)), pu.outputs[0]); a = M('ARCTAN2', z, M('MULTIPLY', x, .62)); ca, sa = M('COSINE', a), M('SINE', a); rp = M('SUBTRACT', rp, M('MULTIPLY', n.map(sa, .15, .8), n.map(n('TexNoise', Vector=n('CombineXYZ', [M('MULTIPLY', ca, 3.4), 7., 0.]).outputs[0], Scale=2.6, Detail=1).outputs[0], .46, .70, 0., .15)))
    fib = lambda k, q, sc: n('TexNoise', Vector=n('CombineXYZ', [M('MULTIPLY', ca, k), M('MULTIPLY', sa, k), M('MULTIPLY', r, q)]).outputs[0], Scale=sc, Detail=4, Distortion=.35).outputs[0]
    f = M('ADD', M('MULTIPLY', n.map(fib(6., 1.6, 1.9), .34, .68), .62), M('MULTIPLY', n.map(fib(17., 2.4, 2.1), .38, .66), .38)); cr = n.map(M('ADD', r, M('MULTIPLY', M('SUBTRACT', fib(4., .4, 1.7), .5), .10)), .66, .40)
    ring = M('MULTIPLY', n.map(rp, 1., 1.16), n.map(r, .705, .60)); e = M('MULTIPLY', ring, M('ADD', M('MULTIPLY', f, M('ADD', .42, M('MULTIPLY', cr, .75))), M('MULTIPLY', n.map(rp, 1.75, 1.05), .22)))
    col = n.ramp(e, (0., (0., 0., 0.)), (.10, (.05, .002, .0)), (.32, (.62, .045, .002)), (.62, (1., .27, .022)), (.92, (1., .68, .25))); v = n('Value', name='eye'); v.outputs[0].default_value = 1.
    return n.out(_gone(n, n.bsdf(Base_Color=(.004, .002, .0015), Roughness=.08, Coat_Weight=1., Coat_Roughness=.012, Emission_Color=col, Emission_Strength=M('MULTIPLY', v.outputs[0], 5.6))))
EYE_R = .0236                                                      # 눈알의 반지름(어깨 높이 1)
def _eye_rest(e, tilt=.50):
    """서 있는 말의 눈 자리에 놓는 눈알 하나: 가운데와 세 축(앞, 바깥, 위)"""
    sg = np.sign(e[1]); y = np.array([.10, sg, .04]); y /= np.linalg.norm(y); x = np.array([np.cos(tilt), 0, -np.sin(tilt)]); x -= y * (x @ y); x /= np.linalg.norm(x); z = np.cross(x, y) * sg; return np.asarray(e, float) - y * EYE_R * .70, np.stack([x, y, z])
def _ball(nu=144, nv=48):
    u, w = np.meshgrid(np.arange(nu) / nu * 2 * np.pi, np.linspace(0, .62 * np.pi, nv)); P = np.stack([np.sin(w) * np.cos(u), np.cos(w), np.sin(w) * np.sin(u)], -1).reshape(-1, 3); i = np.arange(nu); q = [np.stack([j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i], 1) for j in range(nv - 1)]; return P, np.concatenate(q)
NT, NS = 168, 30; RO = 2.15
def _socket(v, f, frame):
    """눈 둘레 살갗의 높이: 눈틀의 평면(x, z)에서 바깥으로 도는 격자마다, 머리 겉면이 눈알 가운데에서 얼마나 나와 있는가(반지름 1)"""
    from mathutils.bvhtree import BVHTree; c, M = frame; q = (v - c) @ M.T / EYE_R; near = np.linalg.norm(q, axis=1) < 6; g = f[near[f].all(1)]; tr = BVHTree.FromPolygons(q.tolist(), g.tolist()); th = np.arange(NT) / NT * 2 * np.pi; R = np.linspace(.9, RO + .1, 24); H = np.full((24, NT), -2.)
    for i, r in enumerate(R):
        for j, t in enumerate(th):
            h = tr.ray_cast((r * np.cos(t), 4., r * np.sin(t)), (0, -1, 0), 8.)[0]
            if h is not None: H[i, j] = h.y
    return R, H
def _lids(op, sock):
    """눈꺼풀: 눈알에 붙은 도톰한 테두리에서 둘레의 살갗까지 이어지는 고리 하나. op 0 감음, 1 뜸"""
    th = np.arange(NT) / NT * 2 * np.pi; c, q = np.cos(th), np.sin(th); xe = .93 * np.sign(c) * np.abs(c) ** .86; ze = np.where(q >= 0, (.60 * op) * np.abs(q) ** 1.1 - .012 * (1 - op), -(.47 * op) * np.abs(q) ** 1.1); s = np.linspace(0, 1, NS)[:, None]; k = np.clip((s - .10) / .90, 0, 1) ** 1.25
    x = (1 - k) * xe + k * RO * c; z = (1 - k) * ze + k * RO * q; r = np.hypot(x, z); rim = np.sin(np.clip(s / .12, 0, 1) * np.pi / 2); rho = 1.010 + .085 * rim * (.20 + .80 * np.clip(op, 0, 1) ** .7) + .030 * np.exp(-((s - .26) / .08) ** 2) - .022 * np.exp(-((s - .40) / .05) ** 2); ys = np.sqrt(np.maximum(rho ** 2 - r ** 2, 0)) - 2.2 * np.maximum(r - rho, 0)
    R, H = sock; t = np.clip((r - R[0]) / (R[-1] - R[0]) * (len(R) - 1), 0, len(R) - 1.001); i = t.astype(int); a = np.arctan2(z, x) % (2 * np.pi) / (2 * np.pi) * NT; j = a.astype(int) % NT; j1 = (j + 1) % NT; fa, ft = a - np.floor(a), t - i; yh = (H[i, j] * (1 - fa) + H[i, j1] * fa) * (1 - ft) + (H[i + 1, j] * (1 - fa) + H[i + 1, j1] * fa) * ft
    m = .16; S = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); y = ys + (np.logaddexp(ys / m, (yh + .015) / m) * m - ys) * S((r - .35) / .55) * S((s - .06) / .20); y = y - .10 * np.clip((s - .82) / .18, 0, 1) ** 2; return np.stack([np.broadcast_to(x, y.shape), y, np.broadcast_to(z, y.shape)], -1).reshape(-1, 3)
def _lidf():
    j, i = np.meshgrid(np.arange(NS - 1), np.arange(NT), indexing='ij'); a, b = (j * NT + i).ravel(), (j * NT + (i + 1) % NT).ravel(); return np.stack([a, a + NT, b + NT, b], 1)
NL, ML = 96, 9
def _lashes(L):
    """속눈썹: 윗눈꺼풀의 테두리에서 바깥으로 뻗어 살짝 처진다"""
    r = np.random.default_rng(12); t = np.sort(r.uniform(.045, .455, NL)) * NT; i = t.astype(int); f = (t - i)[:, None]; row = L.reshape(NS, NT, 3)[4]; p = row[i] * (1 - f) + row[(i + 1) % NT] * f; ln = (.42 + .62 * r.random(NL)) * np.sin(t / NT * 2 * np.pi) ** .35; d = np.stack([.42 * np.cos(t / NT * 2 * np.pi) + r.normal(0, .09, NL), np.full(NL, .80), .30 + r.normal(0, .10, NL)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.linspace(0, 1, ML)[None, :, None]
    return p[:, None] + d[:, None] * ln[:, None, None] * u + np.array([0, 0, -1.]) * (ln[:, None, None] * u ** 2 * .50) + np.array([0, .16, .24]) * (ln[:, None, None] * u ** 4)
def _hair(name, k, tongue=False):
    """불꽃 올: 뿌리는 노랗고 끝은 붉다. tongue: 카메라가 가까우면(near) 곧게 잘린 띠가 아니라 가장자리가 녹아 사라지는 불의 혀가 된다"""
    n = K.N(name); u = n('Attribute', attribute_name='u').outputs['Fac']; r = n('Attribute', attribute_name='rnd').outputs['Fac']; s = n.math('ADD', u, n.math('MULTIPLY', n.math('SUBTRACT', r, .5), .5)); col = n.ramp(s, (0., (1., .62, .20)), (.25, (1., .36, .06)), (.6, (.95, .12, .012)), (1., (.35, .02, .002)))
    st = n.ramp(s, (0., (1., 1., 1.)), (.5, (.55, .55, .55)), (1., (.10, .10, .10)))
    if tongue:
        M = n.math; near = n('Value', name='near'); near.outputs[0].default_value = 0.; flow = n('Value', name='flow'); flow.outputs[0].default_value = 0.; near, flow = near.outputs[0], flow.outputs[0]; sd = n('Attribute', attribute_name='side').outputs['Fac']; across = M('SUBTRACT', 1., M('MULTIPLY', sd, sd)); along = M('MULTIPLY', n.map(u, 0., .24), n.map(u, 1.02, .50))
        q = n('TexNoise', Vector=n('CombineXYZ', [M('SUBTRACT', M('MULTIPLY', u, 3.0), flow), M('MULTIPLY', sd, .50), M('MULTIPLY', r, 60.)]).outputs[0], Scale=1.7, Detail=2).outputs[0]; body = M('ADD', M('MULTIPLY', across, along), M('MULTIPLY', M('SUBTRACT', q, .5), 1.05)); a = n.map(body, .10, .92)
        a.interpolation_type = 'SMOOTHSTEP'; hc = n.ramp(M('MULTIPLY', a, M('SUBTRACT', 1.12, M('MULTIPLY', u, .75))), (0., (.30, .012, .001)), (.28, (.80, .050, .003)), (.60, (1., .15, .010)), (.86, (1., .29, .030)), (1., (1., .46, .10))); col = n.mix(near, col.outputs[0], hc.outputs[0]); st = M('MULTIPLY', st.outputs[0], M('SUBTRACT', 1., M('MULTIPLY', near, M('SUBTRACT', 1., M('ADD', .04, M('MULTIPLY', M('POWER', M('MULTIPLY', a, M('SUBTRACT', 1., M('MULTIPLY', u, .42))), 3.), .72))))))
        sh = n('Emission', Color=col, Strength=M('MULTIPLY', M('MULTIPLY', st, k), _burn(n, n('Attribute', attribute_name='far').outputs['Fac']))); al = M('SUBTRACT', 1., M('MULTIPLY', near, M('SUBTRACT', 1., a))); return n.out(_gone(n, n('MixShader', [al, n('BsdfTransparent'), sh]), r))
    return n.out(_gone(n, n('Emission', Color=col, Strength=n.math('MULTIPLY', n.math('MULTIPLY', st, k), _burn(n, n('Attribute', attribute_name='far').outputs['Fac']))), r))
def _far(o, d, m):
    """올마다 눈에서 잰 거리"""
    a = o.data.attributes.new('far', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.repeat(np.asarray(d, np.float32), m * 2)); a = o.data.attributes.new('side', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(np.array([-1, 1], np.float32), len(d) * m))
class Horse:
    def __init__(F, hs=4.3, fur=15000, mane=3200, tail=2600, glow=1.):
        F.wide = {}; F.near = 0.; F.hs = hs; F.n = (fur, mane, tail); p = A.horse(0.); v0, f = p['v'], p['f']; F.f = f; r = np.random.default_rng(5); nv = len(v0)
        rest = A.horse(0., 'stand')['v']; F.rest = rest; hot = np.clip(1.15 - (rest[:, 2] - .25) / 1.05, .18, 1.) * (.6 + .4 * np.clip(-rest[:, 0] + .5, 0, 1))
        s0 = A.horse(0., 'stand'); E = np.asarray(s0['eye'], float); E = E if E[0, 1] > 0 else E[::-1]; bl = np.asarray(s0['eyeball'], bool); L = rest[:, 1] > 0; F.eye0 = E.mean(0) * [1, 0, 1] + [0, (E[0, 1] - E[1, 1]) / 2, 0]; ir = rest - np.where(L[:, None], E[0], E[1]); ir = np.where(bl[:, None], ir, 9.); far = np.minimum(np.linalg.norm(rest - F.eye0, axis=1), np.linalg.norm(rest - F.eye0 * [1, -1, 1], axis=1) + .02); F.far = far; F.front = 9.
        F.bl = bl; F.frames = [_eye_rest(q) for q in E]; B, bf = _ball(); F.B = B; V, a = zip(*[(c + (B * EYE_R) @ M, B) for c, M in F.frames]); F.eb = K.mesh('eyeball', np.concatenate(V) * hs, np.concatenate([bf + len(B) * i for i in range(2)]), _iris('iris'), attrs=dict(ev=np.concatenate(a)))
        F.lid = 1.; F.gaze = (0., 0.); fb = f[~bl[f].any(1)]; F.sock = [_socket(rest, fb, q) for q in F.frames]; Ls = [_lids(1., q) for q in F.sock]; F.nl = len(Ls[0]); V = np.concatenate([c + (L_ * EYE_R) @ M for L_, (c, M) in zip(Ls, F.frames)]); F.el = K.mesh('eyelid', V * hs, np.concatenate([_lidf()[:, ::1 if np.linalg.det(M) * 1 > 0 else -1] + F.nl * i for i, (c, M) in enumerate(F.frames)]), _ember('emberlid', glow), attrs=dict(rest=V, hot=np.full(len(V), .35), far=np.tile(np.repeat(np.linspace(.012, .05, NS), NT), 2), ball=np.zeros(len(V)), iris=np.full((len(V), 3), 9.)))
        F.la = K.ribbons('lash', np.zeros((NL * 2, ML, 3)), .00031 * hs * (.6 + .7 * np.random.default_rng(77).random(NL * 2)), _hair('lash', 6. * glow)); _far(F.la, np.full(NL * 2, .02), ML)
        inn = np.zeros(nv, bool)                                          # 새 눈꺼풀이 덮는 자리의 본래 살갗과 눈알은 뺀다(감은 눈꺼풀을 뚫고 나온다)
        for c_, M_ in F.frames: q_ = (rest - c_) @ M_.T / EYE_R; inn |= (np.hypot(q_[:, 0], q_[:, 2]) < 1.80) & (np.abs(q_[:, 1]) < 2.6)
        F.o = K.mesh('horse', v0 * hs, f[~inn[f].all(1)], _ember('ember', glow), attrs=dict(rest=rest, hot=hot, far=far, ball=bl.astype(np.float32), iris=ir))
        tri = rest[f]; ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); c = tri.mean(1)
        nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); edge = .16 + 1.5 * np.clip(nn[:, 2] - .25, 0, 1) + 1.1 * np.clip(-nn[:, 0] - .2, 0, 1); w = ar * edge * np.where(c[:, 2] < .30, .35, 1.) * np.where((c[:, 0] > .72) & (c[:, 2] > .95), .30, 1.); F.t = r.choice(len(f), fur, p=w / w.sum()); b = r.random((fur, 2)); s = np.sqrt(b[:, 0]); F.b = np.stack([1 - s, s * (1 - b[:, 1]), s * b[:, 1]], 1); F.rnd = r.random((fur, 6))
        cc = (rest[f[F.t]] * F.b[..., None]).sum(1); F.len = (.05 + .30 * F.rnd[:, 0] ** 2.2) * np.where(cc[:, 2] > .85, 1.25, 1.) * np.where(cc[:, 2] < .45, .42, 1.) * np.where((cc[:, 0] > .7) & (cc[:, 2] > .95), .45, 1.)
        g = nn[F.t]; F.edge = np.clip(1.6 * np.clip(g[:, 2] - .35, 0, 1) * (cc[:, 2] > .80) + 1.0 * np.clip(-g[:, 0] - .45, 0, 1), 0, 1) * np.clip((cc[:, 2] - .52) / .22, 0, 1) * ~((cc[:, 0] > .66) & (cc[:, 2] > .92)); F.sleek = 0.; F.tune = {}          # 등줄기와 뒤쪽 가장자리일수록 1
        m = 10; F.m = m; F.h = K.ribbons('fur', np.zeros((fur, m, 3)), .0017 * hs * (.45 + 1.1 * F.rnd[:, 1] ** 2), _hair('fur', 7. * glow, True)); F.hm = K.ribbons('mane', np.zeros((mane, 14, 3)), .0021 * hs * (.5 + r.random(mane)), _hair('mane', 8. * glow, True)); F.ht = K.ribbons('tail', np.zeros((tail, 14, 3)), .0023 * hs * (.5 + r.random(tail)), _hair('tail', 6.5 * glow, True))
        F.d = [np.linalg.norm(cc - F.eye0 * np.sign(cc[:, 1:2] + 1e-9) ** [[0, 1, 0]], axis=1), *[np.linalg.norm(A.strands(s0, k, q)[:, 0] - F.eye0 * [1, 0, 1], axis=1) for k, q in (('mane', mane), ('tail', tail))]]; [_far(o, d, w) for o, d, w in zip((F.h, F.hm, F.ht), F.d, (m, 14, 14))]
    def burn(F, front=9., heat=1., eye=1., gone=0., pupil=1.):
        F.front = front
        for o in (F.o, F.h, F.hm, F.ht, F.eb, F.el, F.la):
            for q in o.data.materials[0].node_tree.nodes:
                if q.name in ('front', 'heat', 'eye', 'gone', 'pupil'): q.outputs[0].default_value = dict(front=front, heat=heat, eye=eye, gone=gone, pupil=pupil)[q.name]
    def shorn(F):
        """올마다 남는 길이(0..1). sleek 이 크면 몸통의 올은 사라지고 가장자리의 올은 조금 길어진다"""
        if F.sleek <= 0: return 1.
        k = np.clip((F.edge * 1.5 + .10 - F.rnd[:, 4] * .75) / .12, 0, 1); return (1 - F.sleek) + F.sleek * k * (.55 + .85 * F.edge)
    def fur(F, p, t, period, wind):
        v = p['v']; f = F.f[F.t]; q = v[f]; P = (q * F.b[..., None]).sum(1); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); w = np.asarray(wind, float); W = w / np.linalg.norm(w); m = F.m; s = np.linspace(0, 1, m); T = 2 * np.pi * t / period; r = F.rnd
        cyc = np.maximum(1, np.round(period * (1.2 + 2.2 * r[:, 2])));                                              # 올마다 다른 박자로 일렁인다(되풀이에 맞춰)
        life = .62 + .38 * np.sin(T * cyc + r[:, 3] * 6.283); L = F.len * life * F.shorn(); d = n * .62 + W * .55; out = np.empty((len(P), m, 3)); out[:, 0] = P - n * .004; cur = d / np.linalg.norm(d, axis=1, keepdims=True); up = np.array([0, 0, 1.])
        e2 = np.cross(W, up); e2 /= np.linalg.norm(e2)
        for j in range(1, m):
            cur = cur + W * (.34 + .25 * s[j]) + up * .07; k = (W * cur).sum(1); cur /= np.linalg.norm(cur, axis=1, keepdims=True); out[:, j] = out[:, j - 1] + cur * (L / (m - 1))[:, None]
        a = (np.sin(T * cyc - s[None].T * 5.5 + r[:, 4] * 6.283)).T * (s ** 1.3)[None] * (.10 * L)[:, None]; b = (np.sin(T * cyc * 1. - s[None].T * 4.3 + r[:, 5] * 6.283)).T * (s ** 1.3)[None] * (.085 * L)[:, None]; return out + a[..., None] * up + b[..., None] * e2
    def pose(F, phase, place, t=0., period=6., gait='gallop', wind=(-1, 0, .12), p=None, fast=False):
        p = p or A.horse(phase, gait); F.p = p; F.place = place
        if fast: return p
        lap = period / max(1, round(period / LAP)); a_ = (t / lap) % 1; b_ = (a_ + .5) % 1; wb = abs(2 * a_ - 1); fv = dict(fa=SPEED * lap * (a_ - .5), fb=SPEED * lap * (b_ - .5), fw=wb, fn=1 / np.hypot(1 - wb, wb))
        for o in (F.o, F.el):
            for q in o.data.materials[0].node_tree.nodes:
                if q.name in FLOW: q.outputs[0].default_value = float(fv[q.name])
                if q.name in TUNE: q.outputs[0].default_value = F.tune.get(q.name, F.sleek if q.name == 'grain' else TUNE[q.name])
        K.move(F.o, place(p['v'])); a, b = F.rest[F.bl], p['v'][F.bl]; ca, cb = a.mean(0), b.mean(0); U, _, W = np.linalg.svd((a - ca).T @ (b - cb)); D = np.diag([1, 1, np.sign(np.linalg.det(U @ W))]); R = U @ D @ W; mv = lambda q: (q - ca) @ R + cb                    # 머리의 단단한 움직임
        ya, pi = F.gaze; cy, sy, cp, sp = np.cos(ya), np.sin(ya), np.cos(pi), np.sin(pi); G = np.array([[cy, sy, 0], [-sy, cy, 0], [0, 0, 1.]]) @ np.array([[1, 0, 0], [0, cp, sp], [0, -sp, cp]])                                     # 눈길: 앞뒤(ya), 위아래(pi)
        F.eyes = [(place(mv(c[None]))[0], place(mv((c + M[1] * EYE_R)[None]))[0]) for c, M in F.frames]                                     # 월드: 눈알의 가운데, 눈동자의 자리
        K.move(F.eb, place(mv(np.concatenate([c + (F.B * EYE_R) @ G @ M for c, M in F.frames])))); Ls = [_lids(F.lid, q) for q in F.sock]; K.move(F.el, place(mv(np.concatenate([c + (L * EYE_R) @ M for L, (c, M) in zip(Ls, F.frames)])))); la = np.concatenate([c + (_lashes(L).reshape(-1, 3) * EYE_R) @ M for L, (c, M) in zip(Ls, F.frames)]); K.ribbons_move(F.la, place(mv(la)).reshape(-1, ML, 3), tuple(K.SC().camera.location) if K.SC().camera else (0, -30, 3))
        S = [F.fur(p, t, period, wind), A.strands(p, 'mane', F.n[1], wind=tuple(1.25 * x for x in wind), t=t, period=period / max(1, round(period / 1.1)), length=.46), A.strands(p, 'tail', F.n[2], wind=wind, t=t, period=period / max(1, round(period / 1.1)), length=1.08)]
        if F.front < 5.: S = [s[:, :1] + (s - s[:, :1]) * (lambda u: u * u * (3 - 2 * u))(np.clip((F.front - d) / .30, 0, 1))[:, None, None] for s, d in zip(S, F.d)]                # 불이 닿은 올부터 자라난다
        cam = K.SC().camera; e = tuple(cam.location) if cam else (0, -30, 3); D = min(float(np.linalg.norm(q[1] - np.array(e))) for q in F.eyes); near = float(np.clip((7. - D) / 4., 0, 1)); near = near * near * (3 - 2 * near); F.near = near
        for o in (F.h, F.hm, F.ht):
            if o.name not in F.wide: F.wide[o.name] = K.RIB[o.name].copy()
            u_ = np.clip(np.linspace(0, 1, F.wide[o.name].shape[1]) / .62, 0, 1); K.RIB[o.name] = F.wide[o.name] * (1 + .8 * near) * (1 - near * (1 - u_ * u_ * (3 - 2 * u_)))[None]          # 가까이서는 뿌리도 뾰족하게: 잘린 지푸라기로 보이지 않는다
            for q in o.data.materials[0].node_tree.nodes:
                if q.name in ('near', 'flow'): q.outputs[0].default_value = dict(near=near, flow=t * 3.4)[q.name]
        for o, s in zip((F.h, F.hm, F.ht), S): K.ribbons_move(o, place(s.reshape(-1, 3)).reshape(s.shape), e)
        F.place = place; return p
