"""칠흑 한가운데의 별 하나. t13 의 끝, x13-turn 의 처음이 같은 별이다"""
import numpy as np
def star(L, k=1., x=640., y=360., r=2., glow=1.):
    """선형 빛 L 위에 별을 더한다. k 밝기 0..1, (x, y, r) 은 1280 기준 px"""
    if k <= 0: return L
    h, w = L.shape[:2]; s = w / 1280; n = int(min(max(r * 40, 60), 520) * s); cx, cy = x * s, y * s; x0, x1, y0, y1 = max(int(cx) - n, 0), min(int(cx) + n + 1, w), max(int(cy) - n, 0), min(int(cy) + n + 1, h)
    if x1 <= x0 or y1 <= y0: return L
    v, u = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.hypot(u + .5 - cx, v + .5 - cy) / s; core = 7. * np.exp(-(d / (r * .80)) ** 2.4); halo = (.16 * np.exp(-d / (r * 2.1)) + .020 * np.exp(-d / (r * 7.))) * glow; L = L.copy(); L[y0:y1, x0:x1] += (k * (core[..., None] * np.array([1., .95, .86]) + halo[..., None] * np.array([1., .80, .56]))).astype(np.float32); return L
