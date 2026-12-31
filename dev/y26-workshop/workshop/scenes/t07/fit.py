"""그린 공(paint_ball)의 빛을 쉬는 그림의 진짜 공과 맞춘다: 등불마다의 몫을 최소제곱으로"""
import sys, os; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t07']
import t07 as T, k26 as K, numpy as np, cv2, math, bpy, p07
from scipy.optimize import nnls
f = os.path.join(T.HERE, 'rest3.npz')
K.start(480, 270, 10, threads=2, **{**p07.START, 'bounces': 4})
if not os.path.exists(f): S = p07.build(); p07.pose(S, 0.); L = K.shoot(); np.savez(f, rgb=L['rgb'], z=L['z']); print('render', L['sec'])
else: K.camera(**p07.CAM)
d = np.load(f); rgb, z = d['rgb'], d['z']; bpy.context.view_layer.update()
W = {}; sh = T.shade
def grab(N, X, t): W['N'], W['X'] = N, X; return sh(N, X, t)
T.shade = grab; S = dict(plate=T.plate()); out = T.paint_ball(S, rgb, z, T.DUR, 1.)[0]; T.shade = sh; h, w = z.shape
K.save(np.concatenate([K.finish(rgb, **p07.LOOK), K.finish(out, **p07.LOOK)], 0), T.Y26 + '/look/t07-fit.jpg')
# 같은 자리에서 등불마다 따로
c = T.c7(T.DUR) * w / 1280; yy, xx = np.mgrid[0:h, 0:w]; m = np.hypot(xx + .5 - c[0], yy + .5 - c[1]) < c[2] * .93; base = dict(T.LIT); keys = [('key', dict(key=1.)), ('front', dict(front=1.)), ('rim', dict(rim=1.)), ('amb', dict(amb=(.10, .10, .10))), ('red', dict(red=(.42, .030, .024))), ('wet', dict(wet=1., key=1e-6, front=1e-6, rim=1e-6))]; A = []
zero = dict(key=0., front=0., rim=0., amb=(0, 0, 0), red=(0, 0, 0), wet=0.); fr0 = None
for n, k in [('none', {})] + keys:
    T.LIT.clear(); T.LIT.update({**zero, **k}); o = T.paint_ball(S, np.zeros_like(rgb), np.full_like(z, 1e5), T.DUR, 1.)[0]; A.append(o)
none = A[0]; g = m & (z > 38) & (yy < h * .80); b = cv2.GaussianBlur(rgb, (0, 0), 3) ; cols = [(cv2.GaussianBlur(a - none, (0, 0), 3))[g].ravel() for a in A[1:]]; y = (b - cv2.GaussianBlur(none, (0, 0), 3))[g].ravel(); wt = 1 / (np.abs(y) + .12); x, r = nnls(np.stack([q * wt for q in cols], 1), y * wt); print({k[0]: round(float(v), 3) for k, v in zip(keys, x)}, 'resid', r / math.sqrt(len(y)))
print('mean real', b[g].mean(0), 'first', cv2.GaussianBlur(out, (0, 0), 3)[g].mean(0))
