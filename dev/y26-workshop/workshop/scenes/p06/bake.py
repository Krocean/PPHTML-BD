"""재질 그림을 미리 그려 둔다(numpy): 청동 날, 선체, 도크 바닥. 색 jpg + 거칠기 jpg + 높이 jpg. 셰이더가 가벼워지고 결을 마음대로 그린다"""
import os, sys, math, numpy as np, cv2; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import prop
def fbm(h, w, beta=2.2, seed=0, lo=1, stretch=(1, 1)):
    """주파수로 만든 구름 잡음, 0..1 로 고른다(순위). lo: 가장 큰 덩어리의 수"""
    g = np.random.default_rng(seed); f = np.fft.rfft2(g.standard_normal((h, w)).astype(np.float32)); ky = np.fft.fftfreq(h)[:, None] * h / stretch[0]; kx = np.fft.rfftfreq(w)[None] * w / stretch[1]; k = np.hypot(ky, kx * h / w); a = np.where(k < lo, 0, np.maximum(k, 1e-6) ** (-beta / 2)); r = np.fft.irfft2(f * a, s=(h, w)); r -= r.mean(); return np.clip(r / r.std() / 5. + .5, 0, 1).astype(np.float32)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def brushed(h, w, ang, long_=46, seed=0):
    """한 방향으로 문지른 결 (0 가운데, 표준편차 1)"""
    g = np.random.default_rng(seed); n = g.standard_normal((h, w)).astype(np.float32); L = long_ * 4 + 1; k = np.zeros((L, L), np.float32); c = L // 2; t = np.linspace(-1, 1, L * 3); ww = np.exp(-(t * 2) ** 2); a = math.radians(ang)
    for q, v in zip(t, ww): x, y = c + math.sin(a) * q * c, c + math.cos(a) * q * c; xi, yi = int(x), int(y); fx, fy = x - xi, y - yi; [k.__setitem__((min(yi + j, L - 1), min(xi + i, L - 1)), k[min(yi + j, L - 1), min(xi + i, L - 1)] + v * (fx if i else 1 - fx) * (fy if j else 1 - fy)) for i in (0, 1) for j in (0, 1)]
    r = cv2.filter2D(n, -1, k / k.sum(), borderType=cv2.BORDER_REFLECT); return r / r.std()
def cells(h, w, n, seed=0, jag=0.):
    g = np.random.default_rng(seed); P = np.c_[g.uniform(0, h, n), g.uniform(0, w, n)]; from scipy.spatial import cKDTree; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    if jag: y = y + (fbm(h, w, 2.4, seed + 1, 3) - .5) * jag; x = x + (fbm(h, w, 2.4, seed + 2, 3) - .5) * jag
    d, i = cKDTree(P).query(np.c_[y.ravel(), x.ravel()], k=2); return i[:, 0].reshape(h, w), (d[:, 1] - d[:, 0]).reshape(h, w).astype(np.float32)
# 날: 가로 s -2.1..2.1 m (앞전 +), 세로 r .95..5.0 (위가 끝). 두 면을 나란히
S0, S1, R0, R1 = -2.15, 2.15, .92, 5.02
def blade_side(n=1280, seed=0):
    h, w = n, n; px = w / (S1 - S0); r = np.linspace(R1, R0, h)[:, None]; s = np.linspace(S0, S1, w)[None]; c = prop.chord(np.minimum(r, 4.9999) / prop.R); e = np.minimum(c / 2 - np.abs(s), 5. - r); le = c / 2 - s; te = c / 2 + s; g = np.random.default_rng(seed + 50)
    big, mid, fine = fbm(h, w, 2.7, seed + 1, 1.5), fbm(h, w, 2.1, seed + 2, 5), fbm(h, w, 1.5, seed + 3, 18)
    idx, bd = cells(h, w, 42, seed + 4, 60); A = np.array([-30, -16, -6, 4, 14, 28]); pick = g.integers(0, 6, 42); B = [brushed(h, w, a, 40, seed + 10 + i) for i, a in enumerate(A)]; br = np.zeros((h, w), np.float32); W_ = np.zeros((h, w), np.float32)
    for i in range(6): m = cv2.GaussianBlur((pick[idx] == i).astype(np.float32), (0, 0), 7); br += m * B[i]; W_ += m
    br /= np.maximum(W_, 1e-3); tone = cv2.GaussianBlur(g.random(42).astype(np.float32)[idx], (0, 0), 5); long_ = brushed(h, w, 3, 100, seed + 30)
    warp = (fbm(h, w, 2.8, seed + 5, 1.2) - .5) * .5; sc = np.abs(np.sin(math.pi * (s + warp + .03 * np.maximum(r - 1, 0) ** 1.2) / .135)) ** .7                    # 깎은 띠(가운데가 볼록)
    st = ss(big, .56, .74) * ss(mid, .40, .62); ring = np.exp(-((big - .535) / .008) ** 2) * ss(mid, .40, .62) * .8 + np.exp(-((mid - .63) / .010) ** 2) * .35                                    # 얼룩, 물이 마른 테
    run = np.zeros((h, w), np.float32)                                                                                                                            # 흘러내린 자국: 뿌리에서 끝으로
    for k in range(70):
        x = g.uniform(0, w); y1 = g.uniform(.35, 1.) * h; L = g.uniform(.12, .5) * h; ww = g.uniform(1.2, 6); a = g.uniform(.15, .7); ys = np.arange(int(max(0, y1 - L)), int(y1)); xs = x + np.cumsum(g.normal(0, .35, len(ys))) * .35; f = np.linspace(0, 1, len(ys)) ** .6
        for yy, xx, q in zip(ys[::1], xs, f): x0 = int(xx - ww * 1.5); x1 = int(xx + ww * 1.5) + 1; x0, x1 = max(x0, 0), min(x1, w); (x1 > x0) and run[yy].__setitem__(slice(x0, x1), np.maximum(run[yy, x0:x1], a * q * np.clip(1.3 - np.abs(np.arange(x0, x1) - xx) / ww, 0, 1)))
    run = cv2.GaussianBlur(run, (0, 0), .8); scr = np.zeros((h, w), np.float32)
    for k in range(150): x, y = g.uniform(0, w), g.uniform(0, h); a = g.normal(.0, .9); L = g.uniform(15, 150); cv2.line(scr, (int(x), int(y)), (int(x + L * math.sin(a)), int(y + L * math.cos(a))), float(g.uniform(.25, 1)), 1, cv2.LINE_AA)
    pol = np.maximum(ss(e, .20, .02) * .9, ss(r, 4.25, 4.95) * .92) * (.80 + .20 * ss(fine, .3, .6)); vg = ss(r, 1.75, 1.05) * ss(mid, .42, .60)
    col = np.array([.82, .465, .160]) * (1 - ss(mid, .35, .75))[..., None] + np.array([.62, .320, .102]) * ss(mid, .35, .75)[..., None]; col = col * (.90 + .20 * tone)[..., None]; col = col * (1 + .085 * np.clip(br, -2, 2) + .05 * np.clip(long_, -2, 2))[..., None]
    mixc = lambda a, b, k: a * (1 - k[..., None]) + np.array(b) * k[..., None]
    col = mixc(col, (.36, .185, .072), st * .55); col = mixc(col, (.17, .095, .045), np.clip(ring, 0, 1) * .60); col = mixc(col, (.34, .22, .12), run * .55); col = mixc(col, (.13, .17, .105), vg * .60); col = mixc(col, (.96, .62, .27), pol * .80); col = mixc(col, (1., .80, .48), scr * .45); col = col * (.93 + .14 * (fine - .3))[..., None]
    ro = .205 + .10 * ss(mid, .3, .75) + .042 * np.clip(br, -2, 2) + .16 * st + .14 * np.clip(ring, 0, 1) + .10 * run + .16 * vg + .05 * (tone - .5); ro = ro * (1 - pol * .74) + scr * .06; ro = np.clip(ro, .055, .8)
    hh = .5 + .0035 * np.clip(br, -3, 3) + .0030 * np.clip(long_, -3, 3) - .030 * scr + .006 * (fine - .5) + .030 * (big - .5) + .150 * (sc - .6) * (1 - .55 * pol); return np.clip(col, 0, 1), ro, np.clip(hh, 0, 1)
def save(name, col, ro, hh):
    enc = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055); d = np.random.default_rng(1).random(ro.shape + (1,)) - .5; q8 = lambda a: np.clip(np.rint(a * 255 + (d if a.ndim == 3 else d[..., 0])), 0, 255).astype(np.uint8); p = os.path.join(HERE, name)
    cv2.imwrite(p + '-c.jpg', q8(enc(col))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94]); cv2.imwrite(p + '-r.jpg', q8(ro), [cv2.IMWRITE_JPEG_QUALITY, 94]); cv2.imwrite(p + '-h.png', np.rint(np.clip(hh, 0, 1) * 65535).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 2])
def blade(): a = [blade_side(seed=0), blade_side(seed=100)]; save('bronze', *[np.concatenate([a[0][i], a[1][i]], 1) for i in range(3)])
# 선체: 가로 = 앞뒤 y -12..41 m, 세로 = 단면을 따라 잰 자리 -30..60 m (위가 +)
HY, HA = (-12., 41.), (-30., 62.)
def hull(px=30):
    w, h = int((HY[1] - HY[0]) * px), int((HA[1] - HA[0]) * px); y = np.linspace(*HY, w)[None]; a = np.linspace(HA[1], HA[0], h)[:, None]; g = np.random.default_rng(3); big, mid, fine = fbm(h, w, 2.6, 1, 2), fbm(h, w, 2., 2, 10), fbm(h, w, 1.4, 3, 40)
    row = np.floor(a / 2.6); fa = a / 2.6 - row; off = np.modf(np.abs(np.sin(row * 12.9898) * 43758.5))[0] * 10; cy = np.floor((y + off) / 10.5); fy = (y + off) / 10.5 - cy; hs = np.modf(np.abs(np.sin(row * 78.2 + cy * 37.7) * 9631.1))[0]; da = np.minimum(fa, 1 - fa) * 2.6; dy = np.minimum(fy, 1 - fy) * 10.5; wv = (mid - .5) * .03; d = np.minimum(da + wv, dy + wv); bead = np.exp(-(d / .030) ** 2); haz = np.exp(-(d / .16) ** 2)
    fr = np.abs(np.sin(math.pi * (y + .3) / .82)); lon = np.abs(np.sin(math.pi * a / .87)); dent = (fr * lon) ** .6                                                                      # 늑골 사이가 살짝 꺼진 '여윈 말' 자국
    run = fbm(h, w, 1.9, 5, 6, (1, 9)); rust = ss(run, .60, .74) * ss(big, .42, .6); patch = np.zeros((h, w), np.float32)
    for k in range(26): x0, y0 = int(g.uniform(0, w)), int(g.uniform(0, h)); cv2.rectangle(patch, (x0, y0), (x0 + int(g.uniform(20, 110)), y0 + int(g.uniform(15, 60))), float(g.uniform(.3, 1)), -1)
    red = np.array([.125, .0185, .0105]) * (.75 + .5 * big[..., None]) ; red = red * (.86 + .28 * hs)[..., None]; m = lambda c, b, k: c * (1 - k[..., None]) + np.array(b) * k[..., None]; red = m(red, (.16, .030, .016), patch * .55); red = m(red, (.050, .016, .012), haz * .50); red = m(red, (.17, .080, .040), rust * .42); red = m(red, (.055, .040, .034), ss(mid, .60, .80) * .45); red *= (.88 + .24 * fine)[..., None]
    ro = np.clip(.36 + .16 * mid + .10 * rust + .06 * haz - .06 * patch, .2, .8); hh = np.clip(.45 + .30 * bead + .10 * (dent - .5) + .06 * (fine - .5) + .10 * (big - .5), 0, 1); save('hull', red, ro, hh)
# 바닥: x -34..34, y -18..50 (위가 +y)
FX, FY = (-34., 34.), (-18., 50.)
def floor(n=2048):
    px = n / (FX[1] - FX[0]); x = np.linspace(*FX, n)[None]; y = np.linspace(FY[1], FY[0], n)[:, None]; big, mid, fine = fbm(n, n, 3.3, 21, 4), fbm(n, n, 2., 22, 22), fbm(n, n, 1.2, 23, 120); g = np.random.default_rng(9); jx = np.minimum(np.mod(x + 2.6, 6.5), 6.5 - np.mod(x + 2.6, 6.5)); jy = np.minimum(np.mod(y + 1.2, 6.), 6. - np.mod(y + 1.2, 6.)); j = np.minimum(jx + 0 * y, jy + 0 * x); jo = np.exp(-(j / .035) ** 2); slab = np.modf(np.abs(np.sin(np.floor((x + 2.6) / 6.5) * 12.9 + np.floor((y + 1.2) / 6.) * 78.2) * 43758.5))[0]
    lev = big + .05 * (mid - .5) + .05 * (slab - .5) + .030 * np.exp(-(j / .5) ** 2); keep = np.exp(-((x + 2.5) / 7.) ** 2 - ((y + 4) / 9.) ** 2) * .045; lev = lev + keep; pud = ss(lev, .545, .562); damp = ss(lev, .43, .545); wall = np.exp(-((lev - .543) / .006) ** 2)
    dry = np.array([.115, .107, .097]) * (.72 + .56 * mid[..., None]) * (.9 + .2 * slab[..., None]); m = lambda c, b, k: c * (1 - k[..., None]) + np.array(b) * k[..., None]; col = m(dry, (.034, .031, .029), damp * .85); col = m(col, (.012, .011, .0105), pud * .9); col = m(col, (.010, .009, .008), jo * .8); rust = ss(fbm(n, n, 2.2, 25, 9), .60, .74); col = m(col, (.085, .040, .018), rust * .28); col *= (.70 + .60 * fine)[..., None]
    cr = np.zeros((n, n), np.float32); sp = np.zeros((n, n), np.float32)
    for k in range(34):
        p = g.uniform(0, n, 2); a = g.uniform(0, 6.28); pts = [p.copy()]
        for i in range(40): a += g.normal(0, .35); p = p + 6 * np.array([math.cos(a), math.sin(a)]); pts.append(p.copy())
        cv2.polylines(cr, [np.array(pts).round().astype(np.int32)], False, 1., 1, cv2.LINE_AA)
    for k in range(260): cv2.circle(sp, tuple(int(v) for v in g.uniform(0, n, 2)), int(g.exponential(2.2) + 1), float(g.uniform(.3, 1)), -1, cv2.LINE_AA)
    col = m(col, (.010, .009, .008), cr * .7); col = m(col, (.30, .29, .27), sp * .35 * (1 - pud)); ro = .66 - .36 * damp + .10 * (fine - .5); ro = ro * (1 - pud) + .022 * pud + .05 * sp * (1 - pud); hh = np.clip(.5 + (.42 * (fine - .5) + .22 * (mid - .5)) * (1 - pud) * (1 - .55 * damp) - .30 * jo * (1 - pud) - .25 * cr * (1 - pud), 0, 1); save('floor', np.clip(col, 0, 1), np.clip(ro, .02, .9), hh)
if __name__ == '__main__':
    import time
    for k in (sys.argv[1:] or ['blade', 'hull', 'floor']): t = time.time(); globals()[k](); print(k, round(time.time() - t, 1), flush=True)
