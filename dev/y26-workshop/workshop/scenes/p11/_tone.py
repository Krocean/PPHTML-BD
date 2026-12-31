"""화면값(sRGB 0..255) -> 그 빛깔이 나오는 선형 빛. K.tone 을 거꾸로 푼다"""
import sys; sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/k')
import numpy as np, k26 as K
from scipy.optimize import least_squares
def inv(rgb, ev=-.15, sat=1.20):
    t = np.array(rgb, float) / 255; f = lambda q: K.tone(np.exp(q)[None, None].astype(np.float32), ev, 1.18, sat)[0, 0] - t; best = None
    for s in (-3., -1.5, 0., 1.):
        r = least_squares(f, np.full(3, s), bounds=(-12, 5), diff_step=.01); best = r if best is None or r.cost < best.cost else best
    return np.exp(best.x), K.tone(np.exp(best.x)[None, None].astype(np.float32), ev, 1.18, sat)[0, 0] * 255
if __name__ == '__main__':
    for name, c in (('top', (24, 52, 112)), ('100', (38, 76, 142)), ('200', (84, 116, 164)), ('300', (150, 156, 174)), ('L400', (228, 196, 158)), ('L450', (246, 208, 152)), ('L500', (250, 196, 132)), ('R400', (178, 146, 142)), ('R450', (200, 144, 118)), ('R500', (206, 134, 100)), ('mount', (120, 92, 104))):
        l, g = inv(c); print(name, c, 'lin', np.round(l, 3), 'got', np.round(g).astype(int))
