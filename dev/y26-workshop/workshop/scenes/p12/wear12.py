"""12장의 '나': 매끈한 짧은 패딩을 입고, 두 손을 모아 입가에 대고, 팔꿈치를 벌린 채 고개를 조금 든 사람. 이 장에서만 입는다: people.py 는 그대로 두고 몸짓과 옷 한 벌을 보탠다.
    어깨와 소매는 밝은 청회색, 몸판은 남색이라 위에서 보아도 팔이 몸과 갈라져 보인다"""
import math, numpy as np, bpy, people as P, k26 as K
VER = 2; TURN = -74.                                                                     # 옷본을 고치면 VER 를 올린다(짜 둔 몸을 다시 짠다)
P.POSE['m12'] = dict(wear='puffer', ver=VER, pel=(.0, -.030, .945), che=(.0, -.020, 1.245), nek=(.0, .020, 1.444), roll=1.5, sr=0., yaw=0., head=(-14, 0, 0), fl=(-.090, -.02, 0, 8), fr=(.100, .055, 0, 14), hhl=(-.024, .205, -.205), pl=(-1., .05, -.95), hhr=(.024, .205, -.205), pr=(1., .05, -.95), palml=((.02, -.10, 1.), (1., 0, 0), .03), palmr=((-.02, -.10, 1.), (-1., 0, 0), .03), ground=(.480, .560))
P.WEAR['puffer'] = dict(low=[(-.120, .180, .142)], h=.0070); P.CLOTH['m12'] = dict(top=(.030, .050, .095), pants=(.020, .021, .026), shoe=(.105, .058, .030), sole=(.42, .38, .32))
_c = {}
def puffer(J):
    """짧은 패딩: 허리 밴드 위로 부푼 몸판, 통통한 두 소매, 조인 소맷부리, 낮은 깃"""
    n = P._n; pel, che, nek, Rs = J['pel'], J['che'], J['nek'], J['Rs']; u1, u2, X1, X2 = P._spine(J); low = [(-.120, .178, .140), (-.094, .200, .158), (-.040, .206, .162), (.040, .200, .156)]
    nd = [(*(pel + u1 * t), a, b) for t, a, b in low] + [(*((pel + che) / 2 + u1 * .03), .198, .150), (*(che - u2 * .01), .208, .154), (*(che * .42 + nek * .58 - u2 * .012), .194, .132), (*(nek - u2 * .030), .124, .108), (*(nek + u2 * .048), .088, .092)]; lat = np.array([X1] * 4 + [n(X1 + X2)] + [X2] * 4)
    def disp(v, th, Q, q): e = np.exp(-((v - .050) / .030) ** 2); return .0060 * P.noise(Q, (5.5, 5.5, 5.5), (3, 1, 2)) + .0036 * P.noise(q, (4., 4., 9.), (6, 1, 4)) + .0042 * e * np.cos(34 * th + 3 * P.noise(q, (2., 2., 2.), (1, 1, 1))) - .0030 * (np.cos(64 * th) > 0) * np.clip((.030 - v) / .008, 0, 1)
    body = P.Chain(nd, lat, 20, cap=(None, .03), disp=disp, flat=(.014, None)); parts = [(body, .010)]; arms = []
    for k, s in (('l', -1), ('r', 1)):
        S, E, W = J['S' + k], J['E' + k], J['W' + k]; d = n(W - E); S0 = S + Rs @ np.array([-s * .045, 0, .0]); out = n(np.cross(E - S, W - S) + 1e-6)
        def el(v, th, Q, q, E=E): r = np.linalg.norm(Q - E, axis=1); return .0048 * P.noise(q, (4., 4., 6.), (1, 7, 2)) + .0085 * np.exp(-(r / .10) ** 2) * P.noise(q, (3., 3., 17.), (1, 7, 2))
        a = P.Chain([(*S0, .070, .072), (*S, .0790, .0810), (*(S * .5 + E * .5), .0760, .0770), (*E, .0710, .0720), (*(E * .45 + W * .55), .0670, .0670), (*(W - d * .050), .0590, .0590), (*(W - d * .026), .0450, .0450), (*(W + d * .004), .0420, .0420)], out, 18, cap=(None, .010), disp=el); arms.append(a); parts.append((a, .010))
    _c['body'], _c['arms'] = body, arms; f = P.union(parts); lo, hi = P.bounds([c for c, _ in parts]); return f, lo, hi, [body] + arms
_top = P._top
P._top = lambda J, w: puffer(J) if w == 'puffer' else _top(J, w)
def cloth():
    """매끈한 나일론: 옅은 구김과 은은한 윤. arm 1 = 소매와 어깨(청회색), 0 = 몸판(남색), 갈라지는 자리에 박음선"""
    n = K.N('puffer'); c = n.coord('Object'); a = n('Attribute', attribute_name='arm').outputs['Fac']; w = n('TexNoise', Vector=n('Mapping', [c, None, None, (1., 1., .6)]), Scale=15., Detail=4, Roughness=.55, Distortion=.6).outputs[0]; f = n('TexNoise', Vector=c, Scale=46., Detail=3).outputs[0]; col = n.mix(n.map(a, .44, .56), (.013, .021, .044), (.070, .110, .175)); seam = n.math('MULTIPLY', n.map(a, .30, .46), n.map(a, .54, .70, 1., 0.)); col = n.mix(n.math('MULTIPLY', seam, .85), col, (.008, .012, .022)); h = n.math('ADD', w, n.math('MULTIPLY', f, .22))
    return n.out(n.bsdf(Base_Color=col, Roughness=n.map(w, .3, .7, .46, .60), Specular_IOR_Level=.22, Sheen_Weight=.0, Normal=n.bump(h, .50, .012)))
def make(power, turn=TURN):
    """기도하는 '나'. 바닥에 내려놓은 등불의 자리는 turn 과 상관없이 그대로다"""
    a = math.radians(-66. - turn); r = lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)); P.POSE['m12']['ground'] = r(.480, .560); P.POSE['m12']['rod'] = r(.20, -.40); m = P.me(page=12, power=power); o = next(q for q in m.children_recursive if q.name.startswith('me.coat')); V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); d = np.minimum(*[q.field(V) for q in _c['arms']]) - _c['body'].field(V); J = P._pose('m12'); yoke = (V - J['che']) @ P._n(J['nek'] - J['che']) - .105; e = np.maximum(-d, yoke) / .016
    t = o.data.attributes.new('arm', 'FLOAT', 'POINT'); t.data.foreach_set('value', np.clip(.5 + e * .5, 0, 1).astype(np.float32)); o.data.materials.clear(); o.data.materials.append(cloth()); return m
