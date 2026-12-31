"""개기일식의 코로나: 태양 둘레의 자기장을 풀고(원천면 모형), 그 힘줄을 따라 결을 흘려(LIC) 만든 넓은 밝기의 그림.
  corona(n, half=4.2)          -> (n,n,3) 선형. 가운데가 해, 한 변이 해 반지름의 2*half 배. 달 자리는 비어 있다(0). 코로나 + 홍염
  at(X, Y, ppr)                -> 아무 자리에서나 잰다. X, Y: 해 반지름 단위(y 위쪽), ppr: 해 반지름이 몇 px 인가(결을 그만큼 고른다)
  diamond(X, Y), moon(X, Y)    -> 다이아몬드 한 알의 빛, 지구 빛을 받은 달의 희미한 얼굴"""
import os, math, numpy as np, cv2, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); NTH, UMAX = 4096, math.log(6.2); NU = int(NTH / (2 * math.pi) * UMAX); TILT = math.radians(12.)     # 해의 적도가 화면에서 기운 각
RSS = 1.85                                                      # 원천면: 이 위로는 힘줄이 곧게 뻗는다
WANT = (30, -13, 166, 212)                                       # 큰 스트리머가 뻗을 화면 각(도, 오른쪽 0, 반시계 +). 212 는 '나' 쪽
AMP = {30: .72, -13: .95, 166: .80, 212: 1.15}; REACH = {30: 4.0, -13: 4.8, 166: 4.3, 212: 6.0}
DIAMOND = 60.                                                   # 다이아몬드 반지 자리(도)
PROM = [(-13, .050, 1., .92), (171, .038, -1., .85)]             # 부드러운 불꽃 둘: (각, 높이(해 반지름 단위), 기우는 쪽, 세기)
STRAND = [((-.10, -.1), (.0, .55), (.20, .85), (.70, 1.25), .34, .12, .95), ((-.55, -.1), (-.50, .36), (-.22, .70), (.10, 1.05), .30, .12, .80), ((.42, -.1), (.50, .24), (.72, .44), (1.20, .66), .26, .10, .70), ((-1.7, -.12), (-.5, .05), (.5, .05), (1.8, -.12), .20, .20, .80)]          # 실 한 가닥: 네 점(가장자리를 따라 간 자리, 높이), 뿌리와 끝의 굵기, 세기
MM = np.arange(1, 25)
def _coef(seed):
    q = np.random.default_rng(seed); g = np.where(MM <= 5, q.uniform(.4, 1.5, 24), 0) * np.array([1.5, 2.6, 3.4, 2.4, 1.5] + [0] * 19); g = g + np.where(MM > 5, .34 * q.uniform(.5, 1.5, 24) * (MM / 6.) ** -.35, 0); return g * np.exp(1j * q.uniform(0, 2 * np.pi, 24))
def _zeros(g, n=1440):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); k = 2 / (RSS ** MM + RSS ** -MM); B = (g[None] * k[None] * np.exp(1j * t[:, None] * MM[None])).real.sum(1); i = np.where(np.sign(B) != np.sign(np.roll(B, -1)))[0]; return np.degrees(t[i])
def _pick():
    """바라는 자리에 스트리머가 서는 자기장을 고른다"""
    best = (1e9, None)
    for s in range(6000):
        g = _coef(s); z = _zeros(g, 360)
        if len(z) != 4: continue
        c = sum(w * min(abs((z - a + 180) % 360 - 180)) ** 1.5 for a, w in zip(WANT, (1, 1, 1, 1.4)))
        if c < best[0]: best = (c, s)
    return best[1]
def _field(u, th, g):
    """원천면 모형의 자기장 방향 (B_r, B_th): u = ln r, th = 각"""
    rho = np.minimum(np.exp(u) / RSS, 1.); Br, Bt = np.zeros(np.broadcast(u, th).shape, np.float32), np.zeros(np.broadcast(u, th).shape, np.float32)
    for m, c in zip(MM, g): e = np.exp(1j * m * th) * c / (RSS ** m + RSS ** -float(m)); a, b = rho ** -float(m), rho ** float(m); Br += (e.real * (a + b)).astype(np.float32); Bt += ((-1j * e).real * (a - b)).astype(np.float32)
    n = np.hypot(Br, Bt) + 1e-9; return Br / n, Bt / n
def _exit(g, nu, nth):
    """자리마다 힘줄을 바깥으로 따라가 원천면에서 만나는 각. 닫힌 힘줄이면 nan"""
    uu = np.arange(nu) / nu * UMAX; tt = np.arange(nth) / nth * 2 * np.pi; U, T = [x.ravel().astype(np.float32) for x in np.meshgrid(uu, tt, indexing='ij')]; us = math.log(RSS); T0 = T.copy(); live = U < us; Br, _ = _field(U, T, g); sg = np.where(Br >= 0, 1., -1.).astype(np.float32); out = np.where(live, np.nan, T); idx = np.where(live)[0]; u, t, s = U[idx], T[idx], sg[idx]
    for k in range(420):
        a, b = _field(u, t, g); h = .012; um, tm = u + s * a * h / 2, t + s * b * h / 2; a, b = _field(um, tm, g); u, t = u + s * a * h, t + s * b * h; done = u >= us; out[idx[done]] = t[done]; keep = ~done & (u > -.01)
        idx, u, t, s = idx[keep], u[keep], t[keep], s[keep]
        if len(idx) == 0: break
    return out.reshape(nu, nth)
@nb.njit(parallel=True, cache=True, fastmath=True)
def _flow(N, U, V, step, L):
    """힘줄을 따라 앞뒤로 L 걸음(한 걸음 step px)씩 섞는다"""
    h, w = N.shape; out = np.zeros((h, w), np.float32)
    for i in nb.prange(h):
        for j in range(w):
            s = N[i, j]; k = 1.
            for d in (step, -step):
                y, x = float(i) + .5, float(j) + .5; pu, pv = 0., 0.
                for t in range(1, L + 1):
                    a, b = int(y), int(x)
                    if a < 0 or a >= h: break
                    if b < 0: b += w; x += w
                    elif b >= w: b -= w; x -= w
                    u, v = U[a, b], V[a, b]
                    if t > 1 and u * pu + v * pv < 0: u, v = -u, -v
                    pu, pv = u, v; y += d * u; x += d * v; a, b = int(y), int(x)
                    if a < 0 or a >= h: break
                    if b < 0: b += w
                    elif b >= w: b -= w
                    g = 1. - t / (L + 1.); s += N[a, b] * g; k += g
            out[i, j] = s / k
    return out
def _lic(N, U, V, reach):
    """세 번에 나눠 흘린다: 잔걸음 -> 큰걸음 (모두 reach px 쯤 번진다)"""
    for st in (1., 4., max(reach / 10., 4.)): N = _flow(N, U, V, st, 10)
    return N
def _polar():
    f = os.path.join(HERE, 'corona.npz')
    if os.path.exists(f): z = np.load(f); return z['m'].astype(np.float32), z['s'].astype(np.float32)
    g = _coef(_pick()); zs = _zeros(g); print('streamers', zs.round()); u = (np.arange(NU) / NU * UMAX)[:, None].astype(np.float32); th = (np.arange(NTH) / NTH * 2 * np.pi)[None].astype(np.float32); Br, Bt = _field(u, th, g); q = np.random.default_rng(2); fil = np.zeros((NU, NTH), np.float32); uo = np.clip(u - math.log(RSS), 0, 9); Bt = np.where(uo > 0, .05 * np.sin(2 * th + 1.) * np.minimum(uo * 3, 1), Bt)        # 바깥에서도 아주 조금 휜다
    for k, s, L, w in ((1, .7, 220, .80), (2, .7, 130, .95), (4, .7, 80, .85), (4, 2.2, 85, .62)):     # k 배 성긴 격자에서 (굵은 결은 성기게)
        nz = cv2.GaussianBlur(q.standard_normal((NU // k, NTH // k)).astype(np.float32), (0, 0), s); l = _lic(nz, Br[::k, ::k][:NU // k].copy(), Bt[::k, ::k][:NU // k].copy(), L); l /= l.std(1, keepdims=True) + 1e-6; l = np.hstack([l[:, -4:], l, l[:, :4]]); fil += w * (cv2.resize(l, (NTH + 8 * k, NU), interpolation=cv2.INTER_CUBIC)[:, 4 * k:-4 * k] if k > 1 else l[:, 4:-4])
    fil /= fil.std(); nu, nt = NU // 4, NTH // 4; E = _exit(g, nu, nt); closed = np.isnan(E); r = np.exp(np.arange(nu) / nu * UMAX)[:, None]; st = np.zeros((nu, nt), np.float32); core = np.zeros((nu, nt), np.float32)
    for z in zs:                                                # 스트리머: 힘줄을 따라 뿌리에서 줄기로 모인다
        k = min(WANT, key=lambda a: abs((z - a + 180) % 360 - 180)); near = abs((z - k + 180) % 360 - 180) < 28; am, rt = (AMP[k], REACH[k]) if near else (.5, 3.); x = np.degrees(np.angle(np.exp(1j * (np.nan_to_num(E) - math.radians(z))))); ln = np.exp(-np.clip((r - rt * .55) / (rt * .36), 0, 9) ** 1.5); st += np.where(closed, 0, am * ln * (np.exp(-np.abs(x / 4.6) ** 1.5) + .50 * np.exp(-np.abs(x / 17.) ** 1.6))); core += np.where(closed, 0, am * np.exp(-np.abs(x / 15.) ** 1.5))
    c = cv2.GaussianBlur(closed.astype(np.float32), (0, 0), 2.2); st = cv2.GaussianBlur(st, (0, 0), 1.6) * (1 - c) + c * .80 * np.minimum(1, (1.25 / r) ** 1.2); q1 = np.random.default_rng(6); ng = sum(w * (lambda a: a / a.std())(cv2.GaussianBlur(np.tile(q1.standard_normal((1, 4096)).astype(np.float32), (1, 3)), (0, 0), sg)[:, 4096:8192]) for sg, w in ((7, .5), (20, .75), (60, .8))); ng /= ng.std(); long = cv2.remap(ng.astype(np.float32), (np.mod(np.nan_to_num(E), 2 * np.pi) / (2 * np.pi) * 4096).astype(np.float32), np.zeros_like(E, np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); long = cv2.GaussianBlur(np.where(closed, 0, long), (0, 0), .8); st = st * np.exp(.42 * long * np.clip((r - 1.1) / .5, 0, 1)); pol = np.clip(1 - st * 1.3 - c, 0, 1) * np.repeat(np.abs(np.sin(np.arange(nt) / nt * 2 * np.pi - TILT))[None] ** 2, nu, 0)
    np.savez_compressed(f, m=np.clip(fil, -8, 8).astype(np.float16), s=np.stack([st, pol, c], 0).astype(np.float16)); z = np.load(f); return z['m'].astype(np.float32), z['s'].astype(np.float32)
_C = {}
def _maps(ppr):
    if 'm' not in _C: _C['m'], _C['s'] = _polar()
    k = round(ppr)
    if k not in _C:                                             # 화면 크기에 맞게 결을 고른다
        s = .42 * NTH / (2 * math.pi * ppr); m = _C['m']; m = np.hstack([m[:, -32:], m, m[:, :32]])
        if s > 24: d = int(s // 8); q = cv2.resize(m, (m.shape[1] // d, max(m.shape[0] // d, 2)), interpolation=cv2.INTER_AREA); _C[k] = cv2.resize(cv2.GaussianBlur(q, (0, 0), s / d), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR)          # 해가 점만 해지면 아주 넓게 고른다: 줄여서 고르고 늘린다(그대로 하면 몇 분이 걸린다)
        else: _C[k] = cv2.GaussianBlur(m, (0, 0), s) if s > .4 else m
    return _C[k], _C['s']
def _samp(M, u, th, pad=0, k=1): return cv2.remap(M, ((th / (2 * np.pi)) * NTH / k + pad).astype(np.float32), (u / UMAX * NU / k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def at(X, Y, ppr=150., prom=1., swell=0.):
    """코로나 + 홍염의 선형 빛 (..., 3). swell: 숨(결이 조금 부푼다, -1..1)"""
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32); r = np.hypot(X, Y); rr = np.maximum(r, 1.); th = np.mod(np.arctan2(Y, X), 2 * np.pi); u = np.log(rr) * (1 - .02 * swell); fil, S = _maps(ppr); f = _samp(fil, u, th, 32); st = _samp(S[0], u, th, 0, 4); pol = _samp(S[1], u, th, 0, 4)
    amp = .30 + .26 * np.clip((rr - 1.05) / .7, 0, 1) + .22 * pol; mod = np.exp(np.clip(amp * f - .5 * amp * amp, -2.2, 1.9)); core = 2.1 * rr ** -17 + .55 * rr ** -6. * (.30 + .85 * st); lop = 1 + .30 * np.cos(th - math.radians(205.)) + .12 * np.cos(2 * th + 1.); big = .330 * st ** 1.45 * lop * rr ** -2.30; plume = pol * .20 * rr ** -5.2; base = core * mod ** .85 + big * mod + plume * mod ** 1.5 + .0030 * rr ** -2.
    fade = np.clip((math.exp(UMAX) - .15 - r) / 1.6, 0, 1); base = base * fade * 2.3; t = np.clip((rr - 1.) / 1.6, 0, 1)[..., None]; col = np.array([1., .985, .95]) * (1 - t) + np.array([.80, .90, 1.]) * t; edge = np.clip((r - 1.) * ppr + .5, 0, 1); L = base[..., None] * col
    if prom:                                                    # 가는 분홍 테(채층)와, 바깥으로 갈수록 투명해지는 부드러운 불꽃 둘
        d = np.degrees(th); h = r - 1.; keep = np.ones(L.shape[:-1], np.float32)
        for a, H, lean, g0 in PROM:
            x = (d - a + 180) % 360 - 180; m = (np.abs(x) < 9) & (h < .12) & (h > -.03)
            if not m.any(): continue
            q = np.stack([np.radians(x[m]) * r[m] / H * lean, h[m] / H], 1); t_ = np.linspace(0, 1, 30)[:, None]; ke = np.ones(len(q))
            for p0, p1, p2, p3, w0, w1, g in STRAND: C = (1 - t_) ** 3 * np.array(p0) + 3 * (1 - t_) ** 2 * t_ * np.array(p1) + 3 * (1 - t_) * t_ ** 2 * np.array(p2) + t_ ** 3 * np.array(p3); w = np.maximum(w0 + (w1 - w0) * t_[:, 0], 1.5 / (H * ppr)); e = np.linalg.norm(q[:, None] - C[None], axis=2) / w[None]; ke *= 1 - g * (np.exp(-e ** 2) * (1 - .80 * t_[:, 0] ** 1.3)).max(1)
            keep[m] *= 1 - g0 * (1 - ke)
        cw = max(.0088, 1.15 / ppr); near = np.exp(-(((d - DIAMOND + 180) % 360 - 180) / 40.) ** 2); chrom = np.exp(-(np.maximum(h, 0) / cw) ** 2) * np.clip(.62 + .30 * near + .14 * np.sin(np.radians(d * 3. + 70)) + .08 * np.sin(np.radians(d * 11.)), 0, .97); k_ = ((1 - keep * (1 - chrom)) * prom)[..., None].astype(np.float32)
        L = np.exp(np.log(np.maximum(L, 1e-5)) * (1 - k_) + np.log(np.array([1.30, .030, .20])) * k_) - k_ * np.array([0., .10, .09])          # 밝기를 로그로 섞어 가장자리가 매끈하다. 번짐의 흰빛은 미리 뺀다
    return L * edge[..., None]
def diamond(X, Y, amount=1.):
    """다이아몬드: 달 골짜기로 새어 나온 마지막 햇빛 한 알과 그 번짐. 달의 얼굴 위로는 거의 번지지 않는다"""
    a = math.radians(DIAMOND); o = np.zeros(np.broadcast(X, Y).shape + (3,), np.float32); R = np.hypot(X, Y); out = np.clip((R - .996) / .012, 0, 1); veil = .006 + .994 * np.clip((R - .965) / .05, 0, 1) ** 2
    x, y = X - 1.012 * math.cos(a), Y - 1.012 * math.sin(a); d = np.hypot(x, y); t = np.arctan2(y, x) - a; o += ((420. * np.exp(-(d / .036) ** 2) * out) + (46. * (1 + (d / .066) ** 2) ** -1.36 + .80 * np.exp(-d / .46)) * veil)[..., None] * np.array([1., .965, .90])
    for da, k, s in ((5.6, .10, .013), (-6.4, .07, .011)): b = a + math.radians(da); e = np.hypot(X - 1.006 * math.cos(b), Y - 1.006 * math.sin(b)); o += (k * 700. * np.exp(-(e / s) ** 2) * out)[..., None] * np.array([1., .93, .86])
    sp = sum(w * np.abs(np.cos(t * n / 2 + p)) ** e for n, p, e, w in ((4, .0, 900, 1.), (4, math.pi / 2, 1500, .45), (12, .2, 1500, .18))); o += (sp * 17. * np.exp(-d / .40) / (1 + (d / .07) ** 1.1) * veil ** 2)[..., None] * np.array([1., .97, .94]); return o * amount          # 조리개가 그은 빛살
MARIA = [(-.28, .50, .36, .30, 1.), (.22, .42, .22, .20, 1.), (.40, .14, .28, .22, 1.), (.76, .28, .13, .17, .9), (.66, -.10, .16, .24, .8), (.44, -.24, .12, .12, .7), (-.22, -.32, .26, .22, .8), (-.52, -.40, .14, .14, .8), (-.62, .20, .30, .50, .9), (-.05, .80, .55, .07, .6), (-.10, .08, .20, .12, .6)]
def moon(X, Y):
    """지구 빛(지구조)을 받은 달의 밤 얼굴: 바다와 흰 줄기. 0..1"""
    b = math.radians(-18); x, y = X * math.cos(b) - Y * math.sin(b), X * math.sin(b) + Y * math.cos(b); r = np.hypot(X, Y); z = np.sqrt(np.clip(1 - r * r, 0, 1)); q = np.random.default_rng(9); n = [cv2.GaussianBlur(q.standard_normal((512, 512)).astype(np.float32), (0, 0), s) for s in (28, 10, 3.5)]; n = sum(w * a / a.std() for a, w in zip(n, (.6, .4, .3))); nz = cv2.remap(n, ((x + 1.1) / 2.2 * 512).astype(np.float32), ((y + 1.1) / 2.2 * 512).astype(np.float32), cv2.INTER_LINEAR); m = np.zeros_like(r)
    for a, c, w, h, k in MARIA: d = ((x - a) / w) ** 2 + ((y - c) / h) ** 2; m = np.maximum(m, k * np.clip(1.5 - d - .35 * nz, 0, 1))
    A = .80 + .07 * nz - .42 * m
    for a, c, k, s in ((-.10, -.68, .5, .035), (-.32, .16, .32, .03), (-.60, .13, .25, .02), (-.75, .38, .3, .02), (.05, -.45, .1, .05)): d = np.hypot(x - a, y - c); t = np.arctan2(y - c, x - a); A += k * np.exp(-(d / s) ** 2) + k * .30 * np.exp(-d / (s * 9)) * (.55 + .45 * np.cos(t * 9 + 3 * np.sin(t * 2.))) 
    return np.clip(A, 0, 1.4) * (.72 + .28 * z ** .4)
def corona(n, half=4.2, swell=0.): v = (np.arange(n) + .5) / n * 2 * half - half; X, Y = np.meshgrid(v, -v); return at(X, Y, n / (2 * half), swell=swell).astype(np.float32)
if __name__ == '__main__':
    import sys, time; sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/k'); f = os.path.join(HERE, 'corona.npz')
    if os.path.exists(f) and '--fresh' in sys.argv: os.replace(f, f + '.old')
    t = time.time(); _polar(); print('polar', round(time.time() - t, 1), 's', os.path.getsize(f) / 1e6, 'MB'); import k26 as K
    n = 900; v = (np.arange(n) + .5) / n * 6. - 3.; X, Y = np.meshgrid(v, -v); t = time.time(); C = at(X, Y, n / 6.) + np.array([.0045, .0075, .018]); r = np.hypot(X, Y); d = np.clip((1 - r) * n / 6. + .5, 0, 1)[..., None]; C = C * (1 - d) + d * moon(X, Y)[..., None] * np.array([.0030, .0042, .0078]) + diamond(X, Y); print('at', round(time.time() - t, 1)); K.save(K.finish(C.astype(np.float32), ev=0., bloom=.06, vignette=0, sat=1.1), os.path.join(HERE, 'corona-test.jpg'))
