"""늑대: 겉에 털 수만 가닥을 심고, 자세가 바뀌면 살갗을 따라 털도 따라간다(점 수 고정, 움직임이 재어진다).
   W = wolf.Wolf(pose(...), 1.15, eye=카메라 자리);  W.root 를 옮기고 돌린다;  W.set(다른 자세)"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import k26 as K, people, animals as A, numpy as np, bpy
R_ = np.radians
sm = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1))
LOW, HEAD, EARS, MUZ, TAIL = .13, 1.31, 1.05, 1.18, .88                                       # 다리를 줄이는 정도, 머리와 귀를 키우는 정도, 주둥이와 꼬리의 길이
THICK, WIDE, TAPER, EARW = .19, .20, 1.5, 1.80                                                                          # 주둥이를 굵게 하는 정도(위아래, 옆)
def _low(z): t = np.linspace(-.1, 1.4, 601); k = LOW * sm(t, .07, .14) * (1 - sm(t, .50, .62)); q = t - np.r_[0, np.cumsum((k[1:] + k[:-1]) / 2 * np.diff(t))]; return np.interp(z, t, q)
FORE = dict(z=(.02, .07, .12, .17, .22, .27, .32, .37, .42, .47, .52, .60), c=(.350, .3355, .312, .3005, .298, .296, .2895, .2825, .2785, .2735, .268, .268), x=((0, 1.24), (.05, 1.28), (.09, 1.46), (.13, 1.62), (.20, 1.56), (.24, 1.50), (.30, 1.66), (.40, 1.72), (.48, 1.56), (.56, 1.26), (.64, 1.)), y=((0, 1.34), (.05, 1.36), (.12, 1.46), (.30, 1.46), (.45, 1.36), (.56, 1.16), (.64, 1.)))
HIND = dict(z=(.02, .07, .12, .17, .22, .27, .32, .37, .42, .47, .52, .60), c=(-.3815, -.3945, -.417, -.421, -.424, -.4305, -.4245, -.401, -.361, -.350, -.332, -.332), x=((0, 1.22), (.05, 1.27), (.09, 1.50), (.15, 1.76), (.22, 1.74), (.28, 1.46), (.32, 1.32), (.37, 1.42), (.42, 1.36), (.48, 1.22), (.56, 1.08), (.64, 1.)), y=((0, 1.34), (.05, 1.36), (.15, 1.50), (.25, 1.48), (.32, 1.40), (.42, 1.36), (.52, 1.12), (.64, 1.)))
MOUTH = []
def shape():
    """동물 묶음의 늑대는 다리가 사슴처럼 가늘고 길다. 겨울 늑대의 몸으로 고쳐 빚는다: 굵고 낮은 다리, 큰 발, 조금 큰 머리와 귀. 묶음 파일은 그대로 두고 이 프로그램 안에서만 바꾼다"""
    D = dict(A._load('wolf')); v, J, part, B = D['v'].astype(float), D['joints'].astype(float), D['part'], str(D['bones']).split(','); ix = {b: i for i, b in enumerate(B)}; wi, ww = D['wi'].astype(int), D['ww'] / D['ww'].sum(1, keepdims=True); on = lambda *b: (np.isin(wi, [ix[q] for q in b if q in ix]) * ww).sum(1)
    for L, m in ((FORE, (part == 3) | (part == 5) & (v[:, 0] > 0)), (HIND, (part == 4) | (part == 5) & (v[:, 0] < 0))):
        z = v[m, 2]; k = lambda q: np.interp(z, *zip(*q)); c = np.interp(z, L['z'], L['c']); sg = np.sign(v[m, 1]); v[m, 0] = c + (v[m, 0] - c) * k(L['x']); v[m, 1] = sg * (.074 + (np.abs(v[m, 1]) - .072) * k(L['y']))
    low = lambda P, w=0.: np.c_[P[:, :2], (1 - w) * _low(P[:, 2]) + w * (P[:, 2] + _low(.9) - .9)]; tl = [b for b in B if b[:4] == 'tail']; v = low(v, on(*tl)); jt = np.array([float(b[:4] == 'tail') for b in B]); J = low(J, jt); pt = lambda q: low(np.atleast_2d(np.asarray(q, float)))
    q = J[ix['tail']].copy(); w = on(*tl); v = v + (v - q) * ((TAIL - 1) * w)[:, None]; J = J + (J - q) * ((TAIL - 1) * jt)[:, None]
    eye, nose = pt(D['eye'])[0], pt(D['nose'])[0]; C = J[ix['head']].copy(); ax = nose - eye * [1, 0, 1]; ax /= np.linalg.norm(ax); e0 = eye * [1, 0, 1]; far = lambda P: np.maximum((P - e0) @ ax - .012, 0.); hd = on('head', 'jaw', 'earL', 'earR'); v = v + ax * (far(v) * (MUZ - 1) * hd)[:, None]; nose = nose + ax * far(nose) * (MUZ - 1)
    big = lambda P, w=1.: P + (P - C) * ((HEAD - 1) * w)[..., None] if np.ndim(w) else P + (P - C) * (HEAD - 1) * w
    for e in ('earL', 'earR'):                                                               # 귀: 길쭉한 잎이 아니라 밑이 넓고 끝이 뾰족한 세모
        c = J[ix[e]].copy(); w = on(e); m = w > .5; c[0] = (v[m, 0].min() + v[m, 0].max()) / 2; top = v[m, 2].max() - c[2]; u_ = np.clip((v[:, 2] - c[2]) / top, 0, 1); d_ = v - c; sx = EARW * (1 - u_) ** .8 + .62 * u_; v = v + np.c_[d_[:, 0] * (sx - 1), d_[:, 1] * (EARS - 1), d_[:, 2] * (EARS - 1)] * w[:, None]
    lm = low(np.array([(.792, 0, .991), (.70, 0, 1.0), (.912, 0, .986), (.60, 0, .99)])); lm = lm + ax * far(lm)[:, None] * (MUZ - 1); MOUTH[:] = [big(q) for q in lm]
    up_ = np.array([-ax[2], 0, ax[0]]); f_ = lambda P: (P - e0) @ ax; mz = (hd > .5) & (f_(v) > .0); q = np.linspace(.0, f_(v)[mz].max(), 12); mid = []                 # 주둥이의 가운데 줄을 따라 둘레를 살찌운다
    for i in range(11): m = mz & (f_(v) >= q[i]) & (f_(v) < q[i + 1]); h_ = (v[m] - e0) @ up_; mid.append((h_.min() + h_.max()) / 2)
    qc = (q[1:] + q[:-1]) / 2; mid = np.convolve(np.r_[mid[0], mid, mid[-1]], [.25, .5, .25], 'valid')
    def fat(P, w=1.): P = np.atleast_2d(np.asarray(P, float)); a_ = f_(P); h_ = (P - e0) @ up_; c_ = np.interp(a_, qc, mid); g_ = sm(a_, -.030, .055) * w * (1 - TAPER * sm(a_ / q[-1], .28, 1.)); return P + ((h_ - c_) * THICK * g_)[:, None] * up_ + np.c_[P[:, 1] * WIDE * g_, 0 * a_, 0 * a_][:, [1, 0, 2]]
    v = fat(v, hd); nose = fat(nose)[0]; MOUTH[:] = [big(fat(q_)[0]) for q_ in lm]
    v = big(v, on('head', 'jaw', 'earL', 'earR')); eye, nose = big(eye), big(nose)
    for b in ('jaw', 'earL', 'earR'): J[ix[b]] = big(J[ix[b]])
    D.update(v=v, joints=J.astype('f4'), eye=eye, nose=nose, sole=pt(D['sole']), toe=pt(D['toe'])); A._CACHE['wolf'] = A.Species(D)
shape()
SLOPE = 0.; GROUND = (0., 0., 0., 0.)                                                                 # 네 발(왼앞, 오른앞, 왼뒤, 오른뒤)이 디딘 땅의 높이(늑대 자로). 장면이 세울 때 정한다
def plant(s, q, off, h):
    """발마다 높이가 다른 땅(바위 등)에 선다: 묶음의 _standing 에 발 높이만 더했다"""
    for i, l in enumerate(A.LEGS):
        k = l[1]; toe = s.toe[0 if k == 'F' else 1]; pas = (s.F if k == 'F' else s.H)['pas']; Rb, p = A._trunk_joint(s, q, l); F = np.array([toe[0] + off[i], h[i]]) + A._r2(s.c2t[k], 0.) - A._r2(pas, 0.)
        if k == 'F': S = (p + Rb @ (s.F['S'] - s.F['piv']))[[0, 2]]; sc = np.clip(.30 * (A._ang(F - S) + .12), -.2, .2); Sj = (p + Rb @ A._rp(sc) @ (s.F['S'] - s.F['piv']))[[0, 2]]; a, st = s.fore(Sj, F, 0.); q['leg'][i] = np.r_[sc, a, 0., 0.]
        else: a, st = s.hind(p[[0, 2]], F); q['leg'][i] = np.r_[0, a, 0., 0., 0]
        q['con'][i] = 1.; q.setdefault('_st', {})[l] = st
    return q
def still(ph=.1, u=1.):
    """달을 보고 운다: 고개를 젖혀 주둥이를 하늘로 뻗고 입술 끝만 둥글게 벌린다. 귀는 뒤로 눕히고 앞가슴을 내밀고 꼬리를 늘어뜨렸다. ph 숨(0..1), u 0(그냥 서 있다) -> 1(고개를 다 들었다)"""
    s = A._sp('wolf'); b = A._c(ph, .25); L = lambda a, c: R_(np.array(a, float) * (1 - u) + np.array(c, float) * u); q = A._merge(A._q0(), z=-.020 - .016 * u + .0022 * b + (GROUND[0] + GROUND[1] + GROUND[2] + GROUND[3]) / 4, pitch=R_(3.2 * u + SLOPE), flex=R_(1. + 3. * u), neck=L([-3, -2, -1, 0], [16, 13, 11, 8]) + R_(1. * b) * A._NW, head=R_(4. + 17. * u + b), jaw=R_(1. * u), heady=R_(TURN[0] * u), headr=R_(TURN[1] * u), ear=L([2, 0], TURN[2:4]), eary=L([0, 0], TURN[4:6]), tail=L([-10, -8, 2], [-23, -10, 9]) + R_(np.array([0, 1.5, 2.]) * b), taily=R_(np.array([3 * A._c(ph, .4), 4 * A._c(ph, .3), 5 * A._c(ph, .2)])))
    return gape(A._out('wolf', plant(s, q, (.080 + .020 * u, -.050, .055, -.100 - .030 * u), GROUND), ph, 'stand'), OPEN * sm(u, .55, 1.))
TURN = (-10., 15., -28., -10., -15., 0.)                                                         # 운다: 고개를 우리 쪽으로 돌린 각, 기울인 각, 귀(왼, 오른)를 눕힌 각, 벌린 각
OPEN, LIPS = 6.2, .54                                                                         # 입을 벌리는 각(도), 입꼬리에서 이만큼 앞까지는 다물려 있다
def gape(p, deg):
    """입술 끝만 둥글게 벌린다(하울링). 묶음의 그물에는 벌어진 입이 없어서, 아래턱을 관절에 걸어 돌리고 앞쪽 두 입술 사이의 얇은 살만 안으로 접어 넣는다. 코와 턱의 두께는 그대로다"""
    deg = min(deg, OPEN)
    if deg <= .1: return p
    s = A._sp('wolf'); R, t = [q[s.ix['head']] for q in p['bones']]; J = s.J['head']; C, H, T, B = MOUTH; g = R.T @ (np.asarray(p['v']) - t).T; X = g.T + J; w = ((np.isin(s.wi, [s.ix['head'], s.ix['jaw']])) * s.ww).sum(1) * sm(X[:, 0], B[0], H[0] + .3 * (C[0] - H[0])); m = w > .02; Q = X[m].copy(); w = w[m]; e = (T - C)[[0, 2]]; L = np.linalg.norm(e); e = e / L; n = np.array([-e[1], e[0]]); d = Q[:, [0, 2]] - C[[0, 2]]; a, b = d @ e, d @ n; a2 = LIPS * L
    th = np.radians(deg) * w * np.where(b < 0, 1., 0.) * sm(a, -.35 * L, .10 * L); c_, q_ = np.cos(th), np.sin(th); fr = sm(a, a2, a2 + .16 * L); u = np.clip(np.abs(b) / .0070, 0, 1); k = 1 - (1 - u ** 1.5) * fr * .95; A2 = a2 + (a - a2) * k; rd = fr * np.exp(-np.maximum(np.abs(b) - .004, 0) / .014) * .0060 * np.sin(np.pi * np.clip((a - a2) / (1.10 * L - a2), 0, 1)) ** .5; B2 = b + np.sign(b) * rd; Q[:, 0] = C[0] + A2 * e[0] + B2 * n[0]; Q[:, 2] = C[2] + A2 * e[1] + B2 * n[1]
    x, z = Q[:, 0] - H[0], Q[:, 2] - H[2]; Q[:, 0], Q[:, 2] = H[0] + x * c_ + z * q_, H[2] - x * q_ + z * c_; v = np.array(p['v'], float); v[m] = (R @ (Q - J).T).T + t; return {**p, 'v': v}
def walk(ph): return A.wolf(ph, 'walk')
def mix(a, b, u): return a if u <= 0 else b if u >= 1 else A.mix(a, b, u)
def fur_mat():
    n = K.N('fur'); u = n('Attribute', attribute_name='u').outputs['Fac']; r = n('Attribute', attribute_name='rnd').outputs['Fac']; t = n('Attribute', attribute_name='tone').outputs['Fac']; q = n.math('ADD', t, n.math('MULTIPLY', n.math('SUBTRACT', r, .5), .50)); col = n.ramp(q, (.0, (.028, .024, .021)), (.35, (.120, .098, .076)), (.65, (.32, .265, .205)), (1., (.66, .61, .53))); tip = n.math('MULTIPLY', n.map(u, .55, 1.), n.map(t, .75, .2)); c = n.mix(tip, col, (.030, .026, .023))
    return n.out(n('MixShader', [.14, n('MixShader', [.62, n('BsdfDiffuse', Color=c), n('BsdfTranslucent', Color=n.mix(.45, c, (.80, .74, .64)))]), n('BsdfGlossy', Color=(.75, .72, .68), Roughness=.38)]))
class Wolf:
    def __init__(s, p, scale=1., n=84000, seed=1, eye=(0, -18, 0), L=1., k=5, name='wolf'):
        s.k = scale; V, F, part = np.asarray(p['v'], float), np.asarray(p['f'])[:, :3], np.asarray(p['part']); g = np.random.default_rng(seed); t = V[F]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(N, axis=1); fp = part[F[:, 0]]; ball = np.asarray(p['eyeball'], bool)[F[:, 0]] if 'eyeball' in p and len(np.atleast_1d(p['eyeball'])) == len(V) else np.zeros(len(F), bool); tb = np.asarray(p['tail'], float).reshape(-1)[:3]; ft = (fp == 0) & (t[:, :, 0].mean(1) < tb[0] - .02); w = a * np.array([1., 1.7, 3.2, 2.2, 1.9, 1.2, 2.6])[np.clip(fp, 0, 6)] * np.where(ft, 2.6, 1.) * ~ball; ed = t - np.roll(t, 1, 1); w = w * (2. * np.sqrt(3.) * a / ((ed ** 2).sum((1, 2)) + 1e-12) > .30); s.i = i = g.choice(len(F), n, p=w / w.sum()); s.b = b = g.dirichlet((1, 1, 1), n); s.F = F; q = fp[i]
        s.vn = lambda V: s._norm(V); P, N = s._at(V); nose = np.asarray(p['nose'], float).reshape(-1)[:3]; nb = V[part == 1]; base = nb[nb[:, 0] > np.percentile(nb[:, 0], 88)].mean(0); hx = base - nose; hx /= np.linalg.norm(hx); tail = np.asarray(p['tail'], float).reshape(-1)[:3]; td = np.asarray(p['tail_dir'], float).reshape(-1)[:3]; isT = (q == 0) & (P[:, 0] < tail[0] - .01) & (P[:, 2] < tail[2] + .05)
        E2 = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); vn_ = s._norm(V); cnt = np.bincount(E2.ravel(), minlength=len(V))[:, None] + 1.
        for _ in range(14): vn_ = vn_ + np.stack([np.bincount(E2[:, 0], vn_[E2[:, 1], j], len(V)) + np.bincount(E2[:, 1], vn_[E2[:, 0], j], len(V)) for j in range(3)], 1); vn_ /= cnt * 0 + np.linalg.norm(vn_, axis=1)[:, None] + 1e-12
        Ns = (vn_[F[i]] * b[:, :, None]).sum(1); Ns /= np.linalg.norm(Ns, axis=1)[:, None] + 1e-12; Ns = .76 * Ns + .24 * N; Ns /= np.linalg.norm(Ns, axis=1)[:, None] + 1e-12; under = np.clip((-Ns[:, 2] - .1) / .6, 0, 1); up = np.clip(Ns[:, 2], 0, 1); G = np.zeros((n, 3)); ln = np.zeros(n); tone = np.zeros(n)
        m = q == 0; G[m] = np.c_[np.full(m.sum(), -1.), 0 * P[m, 0], -.42 - .3 * (1 - up[m])]; ch = sm(P[m, 0], .20, .36); ln[m] = .040 + .012 * up[m] - .014 * under[m] * (1 - ch) + .056 * ch * (1 - .45 * up[m]); tone[m] = .40 - .20 * up[m] + .42 * under[m]
        far = np.clip(np.linalg.norm(P - tail, axis=1) / .5, 0, 1); m = isT; G[m] = np.array([-.62, 0, -.80]); ln[m] = np.interp(far[m], [0, .22, .55, .82, 1.], [.044, .070, .092, .084, .056]); tone[m] = .36 - .27 * np.clip((far[m] - .72) / .2, 0, 1)
        m = q == 1; G[m] = np.c_[np.full(m.sum(), -.80), .25 * np.sign(P[m, 1]), np.full(m.sum(), -.66)]; nk = sm(np.linalg.norm(P[m] - base, axis=1), .04, .20); ln[m] = (.060 + .046 * nk) * (1 - .20 * up[m]) + .034 * under[m] * nk; tone[m] = .42 - .20 * up[m] + .36 * under[m]
        m = q == 2; e = np.clip(np.linalg.norm(P - nose, axis=1) / np.linalg.norm(base - nose), 0, 1.4); G[m] = hx; ln[m] = .011 + .046 * np.clip(e[m] - .50, 0, 1) ** 1.2 * 1.6 + .040 * sm(e[m], .72, 1.02); tone[m] = .44 - .16 * up[m] + .38 * under[m]
        for c in (3, 4): m = q == c; G[m] = [-.24 if c == 4 else -.12, 0, -1.]; h = np.clip(P[m, 2] / .52, 0, 1); ln[m] = (.011 + .021 * h ** 1.6) * (1 + .40 * np.clip(-N[m, 0], 0, 1) * sm(h, .28, .7)); tone[m] = .52 + .10 * (1 - h)
        m = q == 5; G[m] = [.4, 0, -.6]; ln[m] = .010; tone[m] = .6; m = q == 6; G[m] = np.array([-.2, 0, 1.]) * .8 + hx * .3; ln[m] = .0085; tone[m] = .26
        cl = people.noise(P, 11., (2, 1, 0)); cl2 = np.stack([people.noise(P, 16., (c, 3, 1)) for c in range(3)], 1); G /= np.linalg.norm(G, axis=1)[:, None]; T = G - (G * Ns).sum(1)[:, None] * Ns; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; lift = np.where(isT, .52, np.where(q == 1, .60, np.where(q == 0, .30 + .26 * sm(P[:, 0], .16, .36), np.where(q == 2, .30, .26)))); D = T + Ns * (lift + .16 * cl)[:, None] + cl2 * (.13 + .07 * (q == 1))[:, None] + g.normal(0, .075, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; ln *= L * np.exp(np.minimum(g.normal(0, .17, n), .26)) * (1 + .17 * cl); u = np.linspace(0, 1, k)[None, :, None]; O = (D[:, None] * u + T[:, None] * .22 * u ** 2 + np.array([0, 0, -.14]) * u ** 2) * ln[:, None, None] - N[:, None] * .004
        E = s._frame(V); s.O = np.einsum('nki,nij->nkj', O, E); s.root = bpy.data.objects.new(name, None); K.link(s.root); mi = None; s.skin = K.mesh(name + '.skin', V * scale, F, K.plain('hide', (.040, .034, .029), .85)); K.live(s.skin); s.skin.parent = s.root; s.eye = np.asarray(eye, float); rad = np.where(q == 2, .0013, .0019) * scale * np.exp(g.normal(0, .2, n)); s.hair = K.ribbons(name + '.fur', s._lines(V), rad, fur_mat(), eye=s.eye); at = s.hair.data.attributes.new('tone', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(np.clip(tone + .14 * cl, 0, 1), k * 2).astype('f4')); s.hair.parent = s.root; s.nose = nose * scale; s.root['nose'] = tuple(float(x) for x in s.nose)
    def _norm(s, V): t = V[s.F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n = np.stack([np.bincount(s.F.ravel(), np.repeat(f[:, j], 3), len(V)) for j in range(3)], 1); return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    def _at(s, V): t = s.F[s.i]; P = (V[t] * s.b[:, :, None]).sum(1); N = (s._norm(V)[t] * s.b[:, :, None]).sum(1); return P, N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
    def _frame(s, V):
        """털이 난 세모마다의 틀 (n,3,3): 열 = 모서리, 옆, 법선"""
        t = V[s.F[s.i]]; e = t[:, 1] - t[:, 0]; e /= np.linalg.norm(e, axis=1)[:, None] + 1e-12; _, n = s._at(V); e = e - (e * n).sum(1)[:, None] * n; e /= np.linalg.norm(e, axis=1)[:, None] + 1e-12; return np.stack([e, np.cross(n, e), n], 2)
    def _lines(s, V): P, _ = s._at(V); return (P[:, None] + np.einsum('nkj,nij->nki', s.O, s._frame(V))) * s.k
    def set(s, p): V = np.asarray(p['v'], float); K.move(s.skin, V * s.k); K.ribbons_move(s.hair, s._lines(V), eye=s.eye); s.nose = np.asarray(p['nose'], float).reshape(-1)[:3] * s.k
if __name__ == '__main__':
    import time; w = 640; K.start(w, w * 9 // 16, 16, threads=2, world=(.02, .025, .035)); t = time.time(); W = Wolf(still(), 1., eye=(.15, -6, .75)); print('build', time.time() - t); t = time.time(); W.set(mix(walk(.3), still(), .0 if len(sys.argv) > 2 else 1.)); print('set', time.time() - t); K.light('AREA', (-6, 6, 4), (0, 0, .5), e=1200, size=4); K.light('AREA', (3, -6, 3), (0, 0, .5), e=70, size=3); bpy.ops.mesh.primitive_plane_add(size=30); K.camera((.15, -6, .75), (.12, 0, .62), lens=95); L = K.shoot(); K.save(K.finish(L['rgb'], vignette=0), sys.argv[1]); print(L['sec'])
