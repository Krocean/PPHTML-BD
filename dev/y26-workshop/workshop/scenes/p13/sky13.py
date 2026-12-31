"""새해 첫 아침의 하늘: 해 뜨기 전(dawn)과 해 뜬 뒤(day), 선형 빛. 가로 ±75도, 세로 -4..42도"""
import os, math, numpy as np, cv2, people
D = os.path.dirname(os.path.abspath(__file__)); AZ, EL0, EL1 = 75., -4., 42.
def _grad(e, st): p, c = zip(*st); c = np.array(c); return np.stack([np.interp(e, p, c[:, i]) for i in range(3)], -1)
def clouds(az, el):
    """눈높이에서 본 구름 층: 멀수록 납작하다. (짙기 0..1, 아랫면 빛 0..1)"""
    N = people.noise; r = 1 / np.tan(np.radians(np.clip(el, .15, 60) + 1.3)); X, Y = r * np.sin(az), r * np.cos(az)
    def f(sx, sy, o, n=6, g=.55): return sum(g ** i * N(np.stack([X * sx * 2.05 ** i, Y * sy * 2.05 ** i, 0 * X], -1), 1., (o + i, 2 * o + i, i)) for i in range(n))
    wx = f(.10, .10, 3, 3); X0, Y0 = X, Y; X, Y = X + .55 * wx, Y + .4 * wx; a = f(.055, .20, 1, 7, .60); b = f(.22, .60, 7, 6, .58); X, Y = X0, Y0
    high = np.clip((a * .55 + b * .28 - .18) * 1.15, 0, 1) * np.clip((el - 7) / 7, 0, 1) * np.clip((40 - el) / 14, 0, 1)                    # 높고 엷은 비늘구름
    P = np.stack(np.broadcast_arrays(az * 3.4, el * .62, 0 * az), -1); s = N(P, (.40, 1., 1), (2, 5, 1)) + .5 * N(P, (1.3, 2.4, 1), (6, 1, 3)) + .26 * N(P, (4., 5.5, 1), (1, 8, 2)) + .14 * N(P, (11., 12., 1), (3, 3, 2)); low = np.clip(s * .75 - .42, 0, 1) * np.exp(-((el - 4.4) / 2.6) ** 2) * 1.25                                             # 수평선 위에 길게 누운 층구름
    c = np.clip(1 - (1 - np.clip(high, 0, 1)) * (1 - np.clip(low, 0, 1)), 0, 1).astype(np.float32); g = cv2.GaussianBlur(c, (0, 0), 1.6); lit = np.clip((np.roll(g, 5, 0) - np.roll(g, -5, 0)) * -3.2, 0, 1); rim = np.clip(c * (1 - c) * 4, 0, 1); return c, np.clip(np.clip((np.roll(g, -5, 0) - np.roll(g, 5, 0)) * -3.4, 0, 1), 0, 1), rim
def make(w=2400, h=736):
    az = np.radians(np.linspace(-AZ, AZ, w))[None].astype(np.float32); el = np.linspace(EL1, EL0, h)[:, None].astype(np.float32); e = np.clip(el, 0, 90); c, lit, rim = clouds(np.broadcast_to(az, (h, w)), np.broadcast_to(el, (h, w))); side = np.exp(-(az / .50) ** 2)[..., None]; near = np.exp(-(np.abs(az) / .42) ** 1.6 - (np.maximum(el - 4, 0) / 13.) ** 1.4)[..., None]; c, lit, rim = c[..., None], lit[..., None], rim[..., None]
    day = _grad(e, [(0, (.56, .165, .078)), (1.0, (.52, .140, .078)), (2.6, (.38, .100, .080)), (4.8, (.225, .070, .082)), (7.5, (.112, .044, .078)), (11, (.047, .029, .066)), (15, (.0205, .0185, .050)), (21, (.0088, .0118, .036)), (42, (.0030, .0050, .018))]) * (.24 + .76 * side) + _grad(e, [(0, (.030, .016, .030)), (8, (.012, .011, .028)), (42, (.001, .002, .007))]) * (1 - side)
    dawn = _grad(e, [(0, (.215, .034, .014)), (.9, (.150, .030, .021)), (2.4, (.056, .023, .032)), (5.5, (.019, .017, .037)), (12, (.0074, .0105, .030)), (24, (.0030, .0056, .018)), (42, (.0012, .0026, .0095))]) * (.22 + .78 * side) + _grad(e, [(0, (.002, .006, .018)), (42, (.0008, .0018, .006))])
    day = day * (1 - .60 * c) + c * np.array([.052, .026, .046]) * (.35 + .65 * side) + (lit * .85 + rim * .22) * np.array([.62, .150, .062]) * (.10 + .90 * near) * c ** .35
    dawn = dawn * (1 - .62 * c) + c * np.array([.0040, .0044, .0105]) + (lit * .8 + rim * .15) * np.array([.075, .012, .010]) * near * c ** .35; return dawn.astype(np.float32), day.astype(np.float32)
def maps():
    f = [os.path.join(D, n) for n in ('sky-dawn.png', 'sky-day.png')]
    if not all(map(os.path.exists, f)) or os.environ.get('RESKY'): [cv2.imwrite(g, (np.clip(np.sqrt(a / .8), 0, 1) * 65535).astype(np.uint16)[..., ::-1]) for g, a in zip(f, make())]
    return [(cv2.imread(g, -1)[..., ::-1].astype(np.float32) / 65535) ** 2 * .8 for g in f]
if __name__ == '__main__':
    import sys; sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/k'); import k26 as K
    F = 35 / 36 * 1280; y, x = np.mgrid[0:360, 0:640].astype(np.float32) * 2 + 1; out = []
    for u, m in zip((0, 1), maps()):
        yy = np.where(y > 404, 808 - y, y); dz = (404 - yy) / F; ax = np.arctan((x - 640) / F); el = np.degrees(np.arctan(dz * np.cos(ax))); h, w = m.shape[:2]; s = cv2.remap(m, ((np.degrees(ax) + AZ) / (2 * AZ) * w).astype(np.float32), ((EL1 - el) / (EL1 - EL0) * h).astype(np.float32), cv2.INTER_LINEAR); s = np.where((y > 404)[..., None], s * .75, s)
        if u: r = np.hypot(x - 640, yy - 290); s = s + np.exp(-r / 150.)[..., None] * np.array([.42, .09, .025]) + np.exp(-r / 300.)[..., None] * np.array([.055, .014, .008]); d = np.clip((86 - r) / 2 + .5, 0, 1)[..., None]; k = np.clip((yy - 204) / 172, 0, 1)[..., None]; s = s * (1 - d) + d * (np.array([2.1, .22, .026]) * (1 - k) + np.array([1.5, .062, .006]) * k)
        out.append(K.finish(s.astype(np.float32), ev=0, bloom=.10, vignette=.28, thresh=1.4))
    K.save(np.concatenate(out, 0), '/tmp/claude-0/s/062179889096/scratchpad/y26/look/p13-t-sky.jpg')
