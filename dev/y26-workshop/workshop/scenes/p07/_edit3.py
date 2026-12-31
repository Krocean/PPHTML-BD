import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/'
f=Y+'ball.py'; s=open(f).read()
def cut(s,a,b,new): i=s.index(a); j=s.index(b,i+5); return s[:i]+new+s[j:]
s=s.replace('"""고전 32조각 축구공의 그물: 부풀린 깎은 정이십면체. 꿰맨 골, 실, 물방울. R = 11 m (진짜 공의 백 배)"""','"""고전 32조각 축구공의 그물: 부풀린 깎은 정이십면체. 눌러 접은 V자 솔기, 골 속에 묻힌 실, 맑은 물방울 몇 개. R = 11 m (진짜 공의 백 배)"""')
s=cut(s,'def relief(d):','def cube(n):','''def prof(s):
    """솔기까지 거리(m) → 겉의 높이(m): 조각은 고르게 부풀고, 솔기는 깨끗하게 눌려 V자로 들어간다"""
    t = np.sqrt(s * s + .015 ** 2) - .015; return .17 * (1 - np.exp(-(s / 1.35) ** 1.35)) - .235 * np.exp(-(t / .135) ** 1.12)
def relief(d):
    """겉의 높낮이(m). 돌려주는 것: 높이, 조각, 골거리, 자리"""
    o, j, s, a = seams(d); return prof(s), o, s, a
''')
s=cut(s,'def skin(n=300','def paint(','''def skin(n=300, M=np.eye(3)):
    """겉의 그물. 솔기 가까운 점은 솔기 위로 당겨 붙인다: 골의 밑바닥이 톱니 없이 한 줄로 이어진다"""
    d, F = cube(n); o, j, s, a = seams(d); q = np.where(s < .52 * R * math.pi / 2 / n)[0]; nm = NN[o[q]] - NN[j[q]]; nm /= np.linalg.norm(nm, axis=1)[:, None]; e = d[q] - (d[q] * nm).sum(1)[:, None] * nm; d[q] = e / np.linalg.norm(e, axis=1)[:, None]; h, o, s, a = relief(d); V = d * (R + h)[:, None]; return V @ M.T, F, d, o, s, a
''')
s=cut(s,'def paint(','def threads(','''def paint(d, o, s, a, D, seed=5, holes=None):
    """점마다의 색과 거칠기: 매끈한 새 공. 밑동에만 젖은 흙이 옅게 묻었다. d: 공에 붙은 방향, D: 돌려 놓은 방향(위가 +z), o 조각, s 골거리"""
    from people import noise; rg = np.random.default_rng(seed); P = d * R; ss = lambda x, p, q: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1)); n = lambda f, k=0: noise(P, f, (k, k * 2.3, -k)) * .28 + .5; mx = lambda c, b, k: c * (1 - k[:, None]) + np.asarray(b) * k[:, None]
    big = (n(.10) + .5 * n(.22, 1) + .25 * n(.5, 2)) / 1.75; mid = (n(.7, 3) + .6 * n(1.5, 4) + .4 * n(3.1, 5)) / 2.; blk = o < 12; tone = rg.normal(0, .016, 32)[o]
    col = np.where(blk[:, None], np.array([.0100, .0105, .0120]), np.array([.80, .785, .75]) * (1 + tone)[:, None]) * (.965 + .07 * mid)[:, None]; ro = .33 + .05 * (big - .5) + .05 * (mid - .5) + .03 * blk
    low = ss(-D[:, 2] + (big - .5) * .55 + (mid - .5) * .30, .66, .98); col = mx(col, [.066, .046, .024], low * .72); ro = ro + low * .14                                                              # 밑동: 젖은 흙
    col = col * (1 - .22 * np.exp(-(s / .17) ** 2))[:, None]; col = mx(col, [.016, .013, .011], .95 * np.exp(-(s / .036) ** 2)); return np.clip(col, 0, 1).astype(np.float32), np.clip(ro, .08, .8).astype(np.float32)
''')
s=cut(s,'def threads(','def drops(','''def threads(M=np.eye(3), n=5):
    """골 밑바닥을 건너는 가는 실 (k, n, 3): 보일 듯 말 듯"""
    L = []; w = .062
    for i in range(32):
        for j in range(i + 1, 32):
            nm = NN[i] - NN[j]; c = C[i] @ C[j]
            if c < (.76 if (i < 12) != (j < 12) else .70 if i >= 12 else 2): continue
            nm = nm / np.linalg.norm(nm); e = np.cross(C[i], C[j]); e /= np.linalg.norm(e); m = np.cross(nm, e); m *= np.sign(m @ C[i])
            for k in range(NST): a = (k - (NST - 1) / 2) * PITCH / R; b = m * math.cos(a) + e * math.sin(a); L.append([(b + (nm * q * w + e * q * .02) / R) * (R + float(prof(np.array(abs(q) * w))) + .012 * (1 - q * q) + .003) for q in np.linspace(-1, 1, n)])
    return np.array(L) @ M.T
''')
s=cut(s,'def drops(','def cap_mesh(','''def drops(M, base, n=11, seed=6, shun=()):
    """맑은 물방울 몇 개: 서로 멀리, 작게. base: 앞에서 본 공의 (오른쪽, 위, 앞) 방향. 돌려주는 것: 방향 d (k,3), 밑면 반지름 r (m)"""
    rg = np.random.default_rng(seed); X = [np.array(q) for q in shun]; D = []; G = []
    for _ in range(4000):
        p = rg.uniform(-.84, .84, 2)
        if np.hypot(*p) > .84 or p[1] < -.50 or any(np.hypot(*(p - q)) < .34 for q in D) or any(np.hypot(*(p - q)) < .20 for q in X): continue
        d = base[0] * p[0] + base[1] * p[1] + base[2] * math.sqrt(1 - p @ p)
        if seams((d @ M)[None])[2][0] < .85: continue
        D.append(p); G.append(d)
        if len(D) == n: break
    r = np.array([.25, .15, .19, .14, .22, .13, .17, .15, .20, .13, .16, .14])[:len(G)]; return np.array(G), r
''')
s=cut(s,'def cap_mesh(','\n\n\n' if '\n\n\n' in s[s.index('def cap_mesh('):] else 'ZZZ','') if False else s[:s.index('def cap_mesh(')]+'''def cap_mesh(d, r, base, ca=66., seed=1, nr=14, ns=48):
    """물방울 그물: 둥근 뚜껑, 아래로 조금 처진다. base: 겉의 높이(m). 돌려주는 것: 점, 면, 방울 안의 자리(오른쪽, 위; 밑면 반지름이 1)"""
    rg = np.random.default_rng(seed); V = []; F = []; U = []; down = np.array([0, 0, -1.]); th = math.radians(ca); f = np.linspace(0, 2 * math.pi, ns, endpoint=False); fs = []
    for i in range(nr):
        for j in range(ns): j2 = (j + 1) % ns; fs.append([0, 1 + j, 1 + j2, 1 + j2] if i == 0 else [1 + (i - 1) * ns + j, 1 + i * ns + j, 1 + i * ns + j2, 1 + (i - 1) * ns + j2])
    fs = np.array(fs)
    for k, (D, q) in enumerate(zip(d, r)):
        dn = down - (D @ down) * D; L = np.linalg.norm(dn); dn = dn / (L + 1e-6); sd = np.cross(D, dn); sag = min(q / .30, 1.) * L; pol = np.r_[0., th * np.arange(1, nr + 1) / nr]; rad = np.sin(pol) / math.sin(th); hh = (np.cos(pol) - math.cos(th)) / math.sin(th); wob = 1 + rg.normal(0, .035) * np.cos(2 * f + rg.uniform(0, 6)); W = []; uv = []
        for i in range(nr + 1): x = q * rad[i] * np.cos(f) * wob * (1 + .10 * sag) + hh[i] * .26 * sag * q; y = q * rad[i] * np.sin(f) * wob; W.append(D * (R + base[k] + q * hh[i] - .006) + x[:, None] * dn + y[:, None] * sd); uv.append(np.stack([-y / q, -x / q], 1))
        W[0], uv[0] = W[0][:1], uv[0][:1]; V.append(np.concatenate(W)); U.append(np.concatenate(uv)); F.append(fs + k * (1 + nr * ns))
    return np.concatenate(V), np.concatenate(F), np.concatenate(U)
'''
open(f+'.new','w').write(s); os.replace(f+'.new',f)
