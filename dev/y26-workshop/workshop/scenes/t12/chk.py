import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12', 'scenes/t12')]
import numpy as np, p12 as M, t12 as T, k26 as K
p = T.path(M); th = np.linspace(0, 2*np.pi, 41)[:-1]; C = M.Q; d = C['look'] - C['loc']; d /= np.linalg.norm(d)
print('rest yaw pitch dist', math.atan2(d[0], d[1]), math.asin(d[2]), np.linalg.norm(C['loc']), 'lens', C['lens'])
for t in np.linspace(T.TI, T.DUR, 15):
    y, q, l = p(t); e = T.elev(t); P = np.stack([M.A0*np.cos(th), M.B0*T.rel(e)*np.sin(th), 0*th], 1); c = K.circle_fit(T.view(T.eye(e, math.exp(l)), y, q, T.roll(t), P)); g = T.ring(t)
    print(f't {t:.2f} e {e:5.1f} rel {T.rel(e):.3f} dist {math.exp(l):6.2f} yaw {y:+.3f} pit {q:+.3f} roll {T.roll(t):+.3f} loc', np.round(T.eye(e, math.exp(l)), 2), 'fit', np.round(c, 1), 'want', np.round(g, 1))
print('나(발, 등불)와 펜촉이 화면에서 지나는 자리')
for t in np.linspace(T.TI, T.DUR, 9):
    y, q, l = p(t); e = T.elev(t); sy = T.rel(e); f = M.at(M.ME); n = M.at(M.PEN); P = np.array([f, f + [0, 0, 1.7], n * [1, sy, 1], n * [1, sy, 1] + [0, 0, 6.]]); print(f't {t:.2f}', np.round(T.view(T.eye(e, math.exp(l)), y, q, T.roll(t), P)).astype(int).tolist())
