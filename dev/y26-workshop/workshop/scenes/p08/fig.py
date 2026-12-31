"""사람 만들기: 뼈대(관절 자리) -> 부피를 녹여 붙임 -> 그물. 8장의 포옹하는 두 선수, 9장의 들판 사람들이 함께 쓴다.
  parts = hug()            [(이름, V, F, 재질이름)] 두 선수. 원점 = 두 사람 발 사이, +x 화면 오른쪽, 카메라는 -y 쪽
  put(parts, name, par)    Blender 물체로"""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import numpy as np
import people as P
from people import Chain, union, iso, relax, smin, smax, noise, bounds, ik, _n, _rot
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = lambda *a: np.array(a, float); UP = V3(0, 0, 1)
def frame(f, up=UP):
    """얼굴 방향 f, 정수리 쪽 up -> 행렬(오른쪽, 앞, 위)"""
    f = _n(f); z = _n(np.asarray(up, float) - (np.asarray(up, float) @ f) * f); return np.stack([np.cross(f, z), f, z], 1)
def folds(amp, seed=0, dirs=(3., 3., 8.)):
    """천의 주름: 관을 따라 도는 잡음 두 겹"""
    return lambda v, th, p, q: amp * (noise(q, dirs, (seed, 2, 1)) * .75 + .55 * noise(q, (6., 6., 17.), (seed, 5, 3)) + .8 * noise(p, (2.2, 2.2, 2.6), (seed, 7, 7)))
def hand(W, d, up, side, curl=.5, k=.88, spread=0., thumb=1.):
    """맨손: 손목 W, 뻗는 쪽 d, 손바닥이 보는 쪽 up, side +1/-1 엄지 자리"""
    d, up = _n(d), _n(np.asarray(up, float)); up = _n(up - (up @ d) * d); sd = np.cross(d, up) * side; r = lambda *a: [x * k for x in a]
    ps = [(Chain([(*(W - d * .03 * k), *r(.030, .027)), (*(W + d * .012 * k), *r(.031, .023)), (*(W + d * .060 * k - up * .003), *r(.041, .017)), (*(W + d * .090 * k - up * .001), *r(.040, .014))], sd, 8), .010)]
    for i in range(4):
        b = W + d * .086 * k + sd * (.030 - .0200 * i) * k; L = (.036, .041, .038, .030)[i] * k; q = [b]; a = 0.; dd = _n(d + sd * spread * (.30 - .20 * i))
        for m in range(3): a += curl * (.30 + .25 * m); q.append(q[-1] + L * (1 - .20 * m) * (dd * math.cos(a) + up * math.sin(a)))
        ps.append((Chain([(*c, *r(.0100 - .0009 * m, .0095 - .0009 * m)) for m, c in enumerate(q)], sd, 7), .005))
    if thumb: t = W + d * .024 * k + sd * .026 * k; ps.append((Chain([(*t, *r(.0135, .0125)), (*(t + (sd * (.022 + .02 * spread) + d * .028 + up * .010) * k), *r(.0120, .0112)), (*(t + (sd * (.030 + .03 * spread) + d * .058 + up * .020) * k), *r(.0098, .0092))], up, 6), .010))
    return ps
def boot(A, toe, lift, k=1.):
    """축구화: 복사뼈 A, 발끝 방향 toe(바닥 평면), 뒤꿈치 들림 lift(도). 앞꿈치는 땅에 남는다"""
    y = _n(toe); x = np.cross(y, UP); a = math.radians(lift); yb = .118 * k; M0 = np.stack([x, y, UP], 1); Rl = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); ball = V3(A[0], A[1], 0) + M0 @ V3(0, yb, 0)
    def q(px, py, pz):
        if py <= yb: return tuple(ball + M0 @ (Rl @ V3(px, py - yb, pz)))
        return tuple(ball + M0 @ V3(px, py - yb, pz))
    X = M0[:, 0]; w = [(0, -.052, .046, .029, .036), (0, -.005, .053, .033, .043), (.002, .06, .049, .039, .036), (.004, .118, .036, .042, .027), (.003, .158, .029, .034, .020), (.001, .182, .024, .022, .015)]
    c = [Chain([(*q(a_, b * k, h * k), r1 * k, r2 * k) for a_, b, h, r1, r2 in w], X, 14), Chain([(*q(0, -.012 * k, .060 * k), .036 * k, .044 * k), (*q(0, -.012 * k, .108 * k), .035 * k, .040 * k)], X, 4)]
    st = []
    for sx, sy in ((-.024, -.045), (.024, -.045), (-.030, .085), (.032, .080), (-.024, .135), (.026, .130)): st.append(Chain([(*q(sx * k, sy * k, .020 * k), .0050, .0050), (*q(sx * k, sy * k, .0105), .0046, .0046)], X, 3))          # 징: 1 cm 굵기, 바닥에 거의 묻힌다
    ankle = V3(*q(0, 0, .088 * k)); return [(c[0], .012), (c[1], .02)] + [(s, .003) for s in st], ankle
def mesh_of(parts, h, pad=-.03, it=2, band=.03):
    lo, hi = bounds([c for c, _ in parts], pad); v, f = iso(union(parts), lo, hi, h, band); return relax(v, f, it), f
def athlete(J, g=1., hair='short', seed=0, h=.0095):
    """축구옷 입은 몸 하나. J: 관절 자리(m). g: 굵기 배율"""
    out = []; f, lt = _n(J['face']), _n(np.cross(_n(J['face']), UP)); pel, wai, che, nek = J['pel'], J['wai'], J['che'], J['nek']; X = lt; upc = che * .45 + nek * .55; gl = g * J.get('gl', 1.)
    # 저지: 몸통 + 반소매
    hang = J.get('hang', V3(0, 0, 0)); hem = pel + (pel - wai) * J.get('hem', .55); drape = lambda v, th, p, q: folds(.0105, seed)(v, th, p, q) + np.clip((.16 - v) / .16, 0, 1) * (.014 * np.sin(4 * th + seed) + .010 * np.sin(7 * th + 2. * seed))
    tor = Chain([(*(hem + hang), .194 * g, .160 * g), (*(pel + hang * .7), .187 * g, .150 * g), (*(wai + hang * .4), .166 * g, .128 * g), (*(che + hang * .1), .184 * g, .136 * g), (*upc, .172 * g, .112 * g), (*(nek - _n(nek - che) * .035), .100 * g, .084 * g), (*nek, .068 * g, .068 * g)], X, 20, cap=(None, .02), disp=drape, flat=(.02, None)); js = [(tor, .03)]; skin = []; hands = []
    for k in 'lr': js.append((Chain([(*(nek - UP * .006), .052 * g, .050 * g), (*(nek * .45 + J['S' + k] * .55 + UP * .018), .050 * g, .056 * g), (*(J['S' + k] + UP * .004), .052 * g, .060 * g)], f, 6, cap=(.02, .04)), .035))
    for k in 'lr':
        S, E, W = J['S' + k], J['E' + k], J['W' + k]; s = -1 if k == 'l' else 1; ex = _n(np.cross(E - S, W - E) + 1e-4 * UP); d = _n(E - S); cut = J.get('sleeve', .60); e = S + (E - S) * cut; S0 = S * .72 + upc * .28
        js.append((Chain([(*S0, .080 * g, .080 * g), (*S, .076 * g, .080 * g), (*(S * .5 + e * .5 - UP * .006), .072 * g, .078 * g), (*(e - UP * .010), .074 * g, .084 * g)], ex, 10, cap=(None, .05), disp=folds(.0085, seed + 3 + s, (3., 3., 11.)), flat=(None, .012)), .040))
        fa = _n(W - E); skin.append((Chain([(*(S * .6 + E * .4), .050 * g, .052 * g), (*(S * .3 + E * .7), .049 * g, .051 * g), (*E, .040 * g, .041 * g), (*(E * .72 + W * .28), .044 * g, .043 * g), (*(E * .3 + W * .7), .034 * g, .032 * g), (*W, .0275 * g, .0235 * g)], ex, 16, cap=(None, .02)), .012))
        if 'hd' + k in J: hands.append(hand(W, J['hd' + k], J['hu' + k], J.get('hs' + k, -s), J.get('hc' + k, .5), .90 * g, J.get('sp' + k, .3)))
    v, F = mesh_of(js, h); out.append(('jersey', v, F, J.get('jm', 'jersey')))
    # 반바지
    sh = [(Chain([(*(pel * .3 + wai * .7), .138 * g, .098 * g), (*pel, .165 * g, .122 * g), (*(pel + (pel - wai) * (.75 - .40 * J.get('split', 0.))), .150 * g, .118 * g)], X, 8), .04)]; leg = []; sock = []; shoe = []
    for k in 'lr':
        H, Kn, A = J['H' + k], J['K' + k], J['A' + k]; e = H + (Kn - H) * .66; bk = -f; ca = _n(Kn - A); out_ = lt * (1 if k == 'r' else -1)
        wd = J.get('split', 0.); r3 = ((.100, .112), (.108, .118), (.122, .134)) if not wd else ((.094, .108), (.098, .108), (.100, .110)); ls = (Chain([(*(H + (H - Kn) * .05 + out_ * .006 * wd), r3[0][0] * gl, r3[0][1] * gl), (*(H * .55 + e * .45 + out_ * (.010 - .004 * wd)), r3[1][0] * gl, r3[1][1] * gl), (*(e + out_ * (.018 - .014 * wd) - UP * .016), r3[2][0] * gl, r3[2][1] * gl)], X, 9, disp=folds(.0105 - .004 * wd, seed + 11 + (k == 'r'), (3., 3., 8.)), flat=(None, .012)), .035 - .023 * wd); sh.append(ls)
        kind = J.get('legs', 'shorts')
        if kind == 'trousers':
            sh.append((Chain([(*(H * .6 + Kn * .4), .092 * g, .100 * g), (*Kn, .068 * g, .076 * g), (*(Kn * .5 + A * .5 + bk * .008), .062 * g, .070 * g), (*(A + UP * .012), .060 * g, .070 * g)], X, 14, disp=folds(.007, seed + 21, (3., 3., 9.)), flat=(None, .008)), .02)); shoe += boot(A, J['T' + k], J.get('lift' + k, 0.), .98 * g ** .5)[0]; continue
        leg.append((Chain([(*(H * .5 + Kn * .5), .078 * gl, .086 * gl), (*(H * .22 + Kn * .78 + f * .006), .064 * gl, .070 * gl), (*(Kn + f * .008), .053 * gl, .056 * gl), (*(Kn * .90 + A * .10), .049 * gl, .051 * gl), (*(Kn * .72 + A * .28 + bk * .012), .050 * gl, .055 * gl)], X, 14), .01))
        sock.append((Chain([(*(Kn * .885 + A * .115 + f * .002), .0540 * gl, .0560 * gl), (*(Kn * .84 + A * .16 + bk * .004), .0545 * gl, .0585 * gl), (*(Kn * .68 + A * .32 + bk * .016), .0560 * gl, .0635 * gl), (*(Kn * .42 + A * .58 + bk * .010), .0455 * gl, .0500 * gl), (*(Kn * .16 + A * .84), .0365 * gl, .0410 * gl), (*(A + UP * .004), .0370 * gl, .0430 * gl)], X, 18, disp=lambda v_, th, p, q: .0016 * noise(q, (3., 3., 22.), (seed, 1, 8)) + .0035 * np.exp(-((v_ - .012) / .010) ** 2), flat=(.006, None)), .006))
        b, _ = boot(A, J['T' + k], J.get('lift' + k, 0.), .98 * gl ** .5); shoe += b
    if J.get('legs') == 'skirt': a_ = (J['Hl'] + J['Hr']) / 2; b_ = (J['Kl'] + J['Kr']) / 2 - UP * J.get('skirt', .06); sp = abs(J['Kl'] - J['Kr']).max() * .5; sh = [(Chain([(*(pel * .3 + wai * .7), .150 * g, .115 * g), (*a_, .185 * g, .150 * g), (*(a_ * .5 + b_ * .5), .215 * g + sp * .4, .185 * g + sp * .3), (*b_, .235 * g + sp * .7, .205 * g + sp * .5)], X, 14, disp=lambda v, th, p, q: (.016 * np.sin(9 * th + seed) + .012 * np.sin(5 * th + 2 * seed)) * np.clip(v / .4, 0, 1), flat=(None, .012)), .02)]
    v, F = mesh_of(sh, h); out.append(('shorts', v, F, J.get('sm', 'shorts')))
    if leg: v, F = mesh_of(leg + ([(c, k_) for c, k_ in sock] if J.get('bare') else []), h); out.append(('legs', v, F, 'skin'))
    if sock and not J.get('bare'): v, F = mesh_of(sock, h * .8); out.append(('socks', v, F, J.get('km', 'socks')))
    v, F = mesh_of(shoe, J.get('hb', .0055)); out.append(('boots', v, F, J.get('bm', 'boots')))
    v, F = mesh_of(skin, h * .8); out.append(('arms', v, F, 'skin'))
    for i, hp in enumerate(hands): v, F = mesh_of(hp, J.get('hh', .0045), band=.02); out.append((f'hand{i}', v, F, 'skin'))
    # 머리: 두상, 턱, 코, 귀, 목
    H, c = J['RH'], J['hc']; q = lambda *a: tuple(c + H @ np.array(a)); hx = H[:, 0]
    ps = [(Chain([(*q(0, -.020, .026), .072, .080), (*q(0, .018, .026), .071, .078)], hx, 3), .02), (Chain([(*q(0, .030, -.032), .056, .058), (*q(0, .050, -.080), .038, .040)], hx, 4), .035), (Chain([(*q(0, .088, .004), .010, .010), (*q(0, .106, -.026), .012, .012)], hx, 3), .014), (Chain([(*q(0, -.030, -.035), .053, .060), (*(nek * .5 + (c + H @ V3(0, -.03, -.035)) * .5), .054 * g, .058 * g), (*(nek - UP * .03), .064 * g, .062 * g)], hx, 6), .03)]
    for s in (1, -1): ps.append((Chain([(*q(s * .077, -.012, .016), .008, .017), (*q(s * .075, -.004, -.026), .007, .010)], hx, 4), .006))
    v, F = mesh_of(ps, .006); out.append(('head', v, F, 'skin'))
    t, am, fr = dict(short=(.010, .0035, 26.), curly=(.021, .0105, 30.), long=(.016, .004, 14.))[hair]
    def hf(p):
        l = (p - c) @ H; d = np.sqrt((l[:, 0] / (.074 + t)) ** 2 + ((l[:, 1] + .004) / (.100 + t)) ** 2 + ((l[:, 2] - .026) / (.082 + t * 1.25)) ** 2); d = (d - 1) * .085 - am * noise(p, (fr, fr, fr), (seed, 3, 3)) * .6 - am * .5 * noise(p, (fr * .4,) * 3, (3, seed, 1))
        line = l[:, 1] * .80 - (l[:, 2] - .052) * .62 - .036; return np.maximum(smax(d, line, .010), -.075 - l[:, 2] - l[:, 1] * .35).astype('f4')          # 이마선 뒤, 목덜미 위
    lo = c - .16; hi = c + .16; v, F = iso(hf, lo, hi, .0058, .02); out.append(('hair', relax(v, F, 1), F, 'hair')); return out
def joints():
    """경기 뒤의 포옹에서 두 선수의 관절 자리. 허리는 떨어지고 가슴과 어깨만 맞닿는다(A 자 꼴)"""
    ua, fa, th, sh = .286, .250, .425, .410
    O = dict(face=V3(1, 0, 0), pel=V3(-.268, 0, .900), wai=V3(-.226, 0, 1.036), che=V3(-.166, .004, 1.206), nek=V3(-.106, .022, 1.396), hang=V3(-.006, 0, 0), hem=.52, jm='jerseyO', sm='shortsO', km='socksO', bm='bootsO', sleeve=.58, split=1., gl=1.10)
    O['hc'] = V3(.040, .130, 1.574); O['RH'] = frame(V3(.90, .10, -.42), V3(.42, .06, .90))
    O['Sr'], O['Sl'] = V3(-.116, -.214, 1.364), V3(-.134, .222, 1.342); O['Hr'], O['Hl'] = V3(-.274, -.106, .872), V3(-.274, .106, .872); O['Ar'], O['Al'] = V3(-.352, -.204, .086), V3(-.250, .196, .086); O['Tr'], O['Tl'] = V3(1, -.40, 0), V3(1, .30, 0)
    O['Wr0'], O['pr'] = V3(.078, -.180, 1.612), (.42, -.80, -.42); O['Er'], O['Wr'] = ik(O['Sr'], O['Wr0'], ua, fa, O['pr']); O['hdr'], O['hur'], O['hcr'], O['spr'], O['hsr'] = V3(-.46, .22, .86), V3(-.80, -.02, -.52), .30, .55, 1          # 오른손으로 청년의 뒤통수를 감싼다
    O['Wl0'], O['pl'] = V3(.330, .110, 1.236), (.1, 1., -.40); O['El'], O['Wl'] = ik(O['Sl'], O['Wl0'], ua, fa, O['pl']); O['hdl'], O['hul'], O['hcl'], O['spl'], O['hsl'] = V3(.02, -.98, .16), V3(-1., 0, .10), .14, .75, -1          # 왼손은 등을 두드린다
    for k, p in (('r', (1, -.16, .1)), ('l', (1, .14, .1))): O['K' + k], _ = ik(O['H' + k], O['A' + k], th, sh, p)
    ua, fa, th, sh = .300, .264, .456, .440
    Y_ = dict(face=V3(-1, 0, 0), pel=V3(.282, 0, .954), wai=V3(.240, 0, 1.096), che=V3(.170, -.004, 1.272), nek=V3(.098, -.026, 1.458), hang=V3(.006, 0, 0), hem=.50, jm='jerseyY', sm='shortsY', km='socksY', bm='bootsY', sleeve=.56, split=1., gl=1.17)
    Y_['hc'] = V3(-.070, -.136, 1.592); Y_['RH'] = frame(V3(-.80, -.10, -.59), V3(-.56, -.06, .82))
    Y_['Sl'], Y_['Sr'] = V3(.120, -.206, 1.396), V3(.116, .204, 1.420); Y_['Hl'], Y_['Hr'] = V3(.288, -.102, .926), V3(.288, .102, .926); Y_['Al'], Y_['Ar'] = V3(.262, -.198, .086), V3(.372, .204, .086); Y_['Tl'], Y_['Tr'] = V3(-1, -.32, 0), V3(-1, .40, 0)
    Y_['Wl0'], Y_['pl'] = V3(-.318, -.104, 1.118), (-.1, -1., -.55); Y_['El'], Y_['Wl'] = ik(Y_['Sl'], Y_['Wl0'], ua, fa, Y_['pl']); Y_['Er'], Y_['Wr'] = ik(Y_['Sr'], V3(-.256, .120, 1.402), ua, fa, (0, 1., .3))
    Y_['hdl'], Y_['hul'], Y_['hcl'], Y_['spl'] = V3(.02, .98, .16), V3(1., 0, -.1), .16, .70; Y_['hdr'], Y_['hur'], Y_['hcr'], Y_['spr'] = V3(-.06, -.94, -.32), V3(.96, -.06, -.22), .22, .55; Y_['hsl'], Y_['hsr'] = 1, -1
    for k, p in (('l', (-1, -.14, .1)), ('r', (-1, .16, .1))): Y_['K' + k], _ = ik(Y_['H' + k], Y_['A' + k], th, sh, p)
    return O, Y_
def hug():
    """경기가 막 끝난 두 축구 선수의 포옹. 저마다 발을 앞뒤로 어긋나게 벌려 단단히 딛고, 가슴과 어깨만 맞대고 허리는 뗀다. 턱은 상대의 어깨 위.
    O: 조금 작은 어른(왼쪽). 오른손으로 청년의 뒤통수를 감싸고 왼손은 등을 두드린다. Y: 7 cm 큰 청년(오른쪽). 왼팔은 어른의 겨드랑이 밑으로 등을, 오른팔은 어깨 너머로 감는다"""
    O, Y_ = joints(); a = athlete(O, 1.10, 'short', 1); b = athlete(Y_, .99, 'curly', 5); return [('O.' + n_, *r) for n_, *r in a] + [('Y.' + n_, *r) for n_, *r in b]
def ball(R=.112, n=5, seed=3):
    """축구공: 오각형 열두 쪽과 육각형 스무 쪽, 바느질 골. (V, F, 색)"""
    import bpy, bmesh
    m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=6, radius=1.); m.verts.ensure_lookup_table(); V = np.array([v.co[:] for v in m.verts]); F = np.array([[v.index for v in f.verts] for f in m.faces]); m.free(); g = (1 + 5 ** .5) / 2; p = np.array([(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)], float); p /= np.linalg.norm(p[0]); T = [(i, j, k) for i in range(12) for j in range(i) for k in range(j) if min(p[i] @ p[j], p[j] @ p[k], p[i] @ p[k]) > .4]; h = np.array([p[list(t)].sum(0) for t in T]); h /= np.linalg.norm(h, axis=1)[:, None]
    A = np.concatenate([V @ p.T / .9393, V @ h.T / .9149], 1); o = np.sort(A, 1); e = o[:, -1] - o[:, -2]; dark = A.argmax(1) < 12; q = np.random.default_rng(seed).normal(0, 1, (3, 3)); q, _ = np.linalg.qr(q); groove = np.exp(-(e / .012) ** 2); C = np.where(dark[:, None], [[.018, .018, .02]], [[.62, .60, .56]]) * (1 - .75 * groove)[:, None]; return (V * (1 - .035 * groove)[:, None] * R) @ q.T, F, C
def cached(name, make):
    f = os.path.join(HERE, name + '.npz')
    if os.path.exists(f):
        z = np.load(f, allow_pickle=False); n = int(z['n']); return [(str(z[f'n{i}']), z[f'v{i}'].astype('f4'), z[f'f{i}'].astype(np.int64), str(z[f'm{i}'])) for i in range(n)]
    p = make(); d = dict(n=len(p))
    for i, (n, v, F, m) in enumerate(p): d[f'n{i}'], d[f'v{i}'], d[f'f{i}'], d[f'm{i}'] = n, np.asarray(v, 'f4'), np.asarray(F, np.uint32), m
    np.savez_compressed(f, **d); return p
def put(parts, mats, par=None, name=''):
    """그물로 놓는다. mats: 재질이름 -> 재질"""
    return {n: P.mesh(name + n, v, f, mats[m], par) for n, v, f, m in parts}
if __name__ == '__main__':
    import time, bpy, k26 as K; t = time.time(); f = os.path.join(HERE, 'hug.npz'); parts = hug(); print('hug', round(time.time() - t, 1), 's', sum(len(v) for _, v, _, _ in parts))
    if os.path.exists(f): os.replace(f, f + '.old')
    cached('hug', lambda: parts); print(os.path.getsize(f) / 1e6, 'MB')
    K.start(640, 640, 12, threads=2, world=(.05, .05, .055)); clay = K.plain('clay', (.35, .33, .31), .7); dark = K.plain('dk', (.05, .05, .06), .7); red = K.plain('rd', (.20, .03, .03), .7)
    mats = dict(jerseyY=clay, shortsY=dark, socksY=clay, bootsY=dark, jerseyO=red, shortsO=dark, socksO=red, bootsO=dark, skin=K.plain('sk', (.32, .18, .11), .55), hair=K.plain('hr', (.01, .008, .006), .5)); put(parts, mats)
    K.light('AREA', (1.5, 3.5, 4.2), (0, 0, 1.1), e=350, size=2); K.light('AREA', (-3, -4, 2), (0, 0, 1), e=60, size=3); bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(dark)
    A = sys.argv[1:] or ['0']
    out = []
    for a in A: r = math.radians(float(a)); K.camera((5.2 * math.sin(r), -5.2 * math.cos(r), 1.0), (.05, 0, .92), lens=85); L = K.shoot(640, 640); fn = f'/dev/shm/hug{a}.jpg'; K.save(K.finish(L['rgb'], ev=1.2, bloom=0, vignette=0), fn); out.append(fn)
    K.sheet(out, os.path.join(HERE, 'hug-test.jpg'), cols=3, w=640)
