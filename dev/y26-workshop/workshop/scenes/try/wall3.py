"""3장을 떠날 때의 카메라: 살아 있는 글자가 눈 벽을 따라가도록 p03.js 에 적을 표를 만든다. 초마다 f, 카메라 y, z, 축의 화면 자리 px, py, 돈 각"""
import sys, math; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p03', Y + '/scenes/p04', Y + '/scenes/t04']
import numpy as np, t04, p03, film as FL
MM = 1280 / 36.
def cam(t):
    f = t04.lens3(t) * MM; D = f * p03.R / t04.circle(t)[2]; z = p03.EYE * (1 - FL.ease(t, 0, .78, 1.7)); c = t04.circle(t); a = t04.turn(t); p = c[:2] - t04.rot((0, z * f / D), a); return f, p03.YT - D, z, p[0], p[1], a
print('F', p03.F, 'HOR', p03.HOR, 'EYE', p03.EYE, 'R', p03.R, 'YT', p03.YT)
print('[' + ', '.join('[' + ', '.join(f'{v:.4f}'.rstrip('0').rstrip('.') for v in cam(i / 30)) + ']' for i in range(14)) + ']')
def wall(px, py): d = np.stack([(px - 640) / p03.F, np.ones_like(px), (p03.HOR - py) / p03.F], -1); A = d[..., 0] ** 2 + d[..., 2] ** 2; B = p03.EYE * d[..., 2]; s = (-B + np.sqrt(B * B - A * (p03.EYE ** 2 - p03.R ** 2))) / A; return np.stack([s * d[..., 0], s, p03.EYE + s * d[..., 2]], -1)
def to(P, t): f, y, z, px, py, a = cam(t); q = P[..., 1] - y; dx, dy = f * P[..., 0] / q, -f * (P[..., 2] - z) / q; c, s = math.cos(a), math.sin(a); return np.stack([dx * c - dy * s + px, dx * s + dy * c + py], -1)
X = np.array([[926, 238], [1280, 238], [926, 522], [1280, 522], [1100, 380]], float); W = wall(X[:, 0], X[:, 1])
for t in (0, .1, .2, .3, .4): print(t, np.round(to(W, t)).astype(int).tolist())
