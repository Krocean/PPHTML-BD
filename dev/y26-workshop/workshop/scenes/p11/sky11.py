"""11장의 하늘: 시월 말 늦은 오후. 위쪽만 짙은 파랑, 아래로 옅은 금빛, 지평선은 복숭아빛. 해는 왼쪽 화면 밖에 낮게 있고, 높고 엷은 구름이 아래에서 빛을 받는다.
빛깔은 화면값으로 정하고(보이는 대로), K.tone 을 거꾸로 풀어 선형 빛으로 바꾼다. 하늘(월드 셰이더), 안개, 후처리가 모두 grad(az, el) 하나를 쓴다."""
import os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32
EL = np.array([0, 2, 4.7, 8, 14.5, 20.6, 26, 31, 45, 90.])
D = dict(L=[(238, 168, 112), (246, 186, 124), (246, 204, 142), (236, 206, 158), (186, 178, 166), (112, 134, 164), (62, 98, 152), (40, 72, 130), (20, 44, 98), (14, 32, 80)],
         C=[(205, 132, 102), (217, 148, 111), (218, 167, 128), (199, 173, 152), (128, 140, 165), (71, 105, 156), (41, 76, 141), (27, 56, 117), (16, 38, 92), (12, 30, 78)],
         R=[(176, 110, 92), (183, 121, 102), (171, 127, 119), (140, 121, 138), (83, 99, 141), (47, 77, 135), (28, 58, 121), (20, 45, 103), (14, 34, 86), (12, 28, 74)])
CLD = [(244, 188, 136), (250, 204, 150), (252, 216, 166), (252, 214, 166), (252, 208, 160), (248, 196, 150), (236, 180, 148), (216, 162, 146), (150, 120, 140), (110, 100, 130)]      # 구름의 밝은 쪽
def _inv(rgb, ev=-.15, sat=1.20):
    import k26 as K; from scipy.optimize import least_squares
    t = np.array(rgb, float) / 255; f = lambda q: K.tone(np.exp(q)[None, None].astype(F32), ev, 1.18, sat)[0, 0] - t; best = None
    for s in (-3., -1.5, 0., 1.):
        r = least_squares(f, np.full(3, s), bounds=(-12, 5), diff_step=.01); best = r if best is None or r.cost < best.cost else best
    return best.x                                                   # 선형 빛의 로그
_T = {}
def table():
    """선형 빛의 로그 표 (cached): L C R 과 구름, 높이마다"""
    if _T: return _T
    f = os.path.join(HERE, 'sky.npz'); key = np.array([*D['L'], *D['C'], *D['R'], *CLD], float).ravel()
    if os.path.exists(f):
        z = np.load(f)
        if z['key'].shape == key.shape and np.allclose(z['key'], key): _T.update({k: z[k] for k in 'LCRK'}); return _T
    _T.update({k: np.array([_inv(c) for c in v]) for k, v in (*D.items(), ('K', CLD))}); np.savez(f, key=key, **_T); return _T
def _col(name, el):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(EL, table()[name], axis=0)(np.clip(el, 0, 90))
SUN_AZ = -108.
def grad(az, el):
    """하늘빛(선형). az: 도, 화면 앞(+y)이 0, 오른쪽이 +. el: 도"""
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float)); a = (az + 180) % 360 - 180; q = np.array([-180, -70, -37, 0, 37, 90, 180.]); L, C, R = (_col(k, el) for k in 'LCR'); s = lambda x: x * x * (3 - 2 * x)
    u = np.clip((a + 37) / 37, 0, 1); v = np.clip(a / 37, 0, 1); u, v = s(u)[..., None], s(v)[..., None]; c = L * (1 - u) + C * u; c = c * (1 - v) + R * v; g = np.exp(c)
    d = np.abs((a - SUN_AZ + 180) % 360 - 180); near = np.clip(1 - d / 71., 0, 1)[..., None]; g = g * (1 + 1.6 * near ** 1.5 * np.exp(-np.maximum(el, 0) / 16.)[..., None] * np.array([1., .92, .8])); back = np.clip((np.abs(a) - 100) / 60, 0, 1)[..., None] * (d > 60)[..., None]; return (g * (1 - .25 * back)).astype(F32)
def lit(az, el): return np.exp(_col('K', el)).astype(F32)
AZ0, AZ1, EL1 = -80., 80., 64.
def _noise(seed, n=1024, beta=1.6, ax=1., ay=1.):
    """이어 붙일 수 있는 노이즈(주파수에서 만든다). ax, ay: 늘이는 정도"""
    rg = np.random.default_rng(seed); k = np.fft.fftfreq(n) * n; kx, ky = np.meshgrid(k * ax, k * ay); q = np.hypot(kx, ky); q[0, 0] = 1; a = q ** -beta; a[0, 0] = 0; f = np.fft.ifft2(np.fft.fft2(rg.standard_normal((n, n))) * a).real; return (f / f.std()).astype(F32)
def clouds(w=4096, force=False):
    """엷고 높은 구름: (짙기, 아래에서 받은 빛) 0..1. 가로 = 방위, 세로 = 높이(위가 위). 결은 왼쪽 지평선 너머 해가 있는 데서 부챗살로 퍼진다"""
    f = os.path.join(HERE, 'cirrus.jpg')
    if os.path.exists(f) and not force: a = cv2.imread(f).astype(F32) / 255; return a[..., 2], a[..., 1]
    h = int(w * EL1 / (AZ1 - AZ0)); az = np.radians(np.linspace(AZ0, AZ1, w, dtype=F32))[None].repeat(h, 0); el = np.radians(np.linspace(EL1, 0, h, dtype=F32))[:, None].repeat(w, 1); z = np.sin(el) + .055; u, v = np.sin(az) * np.cos(el) / z, np.cos(az) * np.cos(el) / z; A, E = np.degrees(az), np.degrees(el)
    n1, n2, n3, n4 = _noise(3), _noise(7), _noise(11, beta=1.35), _noise(19, beta=1.2); S = lambda n, x, y: cv2.remap(n, (x * 64 % 1023).astype(F32), (y * 64 % 1023).astype(F32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    th = math.radians(-62); dx, dy = math.sin(th), math.cos(th); U, V = u + .16 * S(n1, u * .30, v * .30), v + .16 * S(n2, u * .30, v * .30); s, t = U * dx + V * dy, -U * dy + V * dx
    t = t + .030 * S(n2, s * .8 + 5, t * 1.2) + .010 * S(n1, s * 2.6, t * 3.); big = S(n1, s * .22 + 5.3, t * .60 + 2.2); mid = S(n3, s * .30, t * 1.7 + 4); fine = S(n4, s * .55 + 7, t * 5.); hair = S(n4, s * .9, t * 13. + 3)
    rib = 1 - np.abs(mid * .62 + .34 * fine + .10 * hair); veil = ss((big + .75) / 2.0); d = veil * (.24 * ss((big + .1) / 1.6) * (1 + .5 * fine) + .80 * ss((rib - .10) / .90) ** 1.5) * (1 + .18 * fine + .20 * hair); fade = ss((E - .6) / 5.) * (1 - .55 * ss((E - 26) / 15)); d = np.clip(d, 0, 1.2) * fade
    keep = 1 - .945 * ss((A - 4) / 13) * (1 - ss((A - 54) / 14)); d = np.clip(d * keep * .92, 0, 1); d = cv2.GaussianBlur(d, (0, 0), .8 * w / 4096); k = max(1, round(9 * w / 4096))
    dn = np.roll(d, -k, 0); up = np.roll(d, k, 0); g = cv2.GaussianBlur(d - dn, (0, 0), 3.) ; light = np.clip(.62 + 3.2 * g + .0 * up - .30 * ss((cv2.GaussianBlur(d, (0, 0), 14) - .35) / .5), 0, 1); cv2.imwrite(f, np.stack([0 * d, light, d], -1) * 255, [cv2.IMWRITE_JPEG_QUALITY, 95]); return clouds(w)
def sky(az, el):
    """구름까지 얹은 하늘(선형): 미리 보기와 후처리용"""
    d, l = clouds(); h, w = d.shape; x = ((np.asarray(az) - AZ0) / (AZ1 - AZ0) * w - .5).astype(F32); y = ((EL1 - np.asarray(el)) / EL1 * h - .5).astype(F32); D_, L_ = (cv2.remap(q, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT) for q in (d, l)); g = grad(az, el); c = lit(az, el); return over(g, c, D_[..., None], L_[..., None])
def over(g, c, d, l): c = g * (1 - l) * .82 + c * l; return g * (1 - d) + c * d
if __name__ == '__main__':
    import sys, time; sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/k'); import k26 as K; t = time.time(); clouds(force='keep' not in sys.argv); print('clouds', round(time.time() - t, 1)); w = 1280; h = 720; y, x = np.mgrid[0:h, 0:w].astype(F32); F = 24 / 36 * 1280; X = (x + .5 - 640) / F; Z = (520 - y - .5) / F; az = np.degrees(np.arctan2(X, 1)); el = np.degrees(np.arctan2(Z, np.hypot(X, 1))); c = sky(az, np.maximum(el, 0)); img = K.finish(c.astype(F32), ev=-.15, bloom=.06, thresh=1.6, vignette=.18, sat=1.20); K.save(img, sys.argv[1]); q = (img @ np.array([.2126, .7152, .0722]))[60:470, 760:1240]; print('quiet mean %.3f texture %.4f' % (q.mean(), np.abs(q - K.blur(q, 6)).mean()))
