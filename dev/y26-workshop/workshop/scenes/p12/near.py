"""t13 의 카메라가 탐사선에 얼마나 가까이 가나: 0.002초마다 접시, 몸통, 긴 팔, 안테나까지의 거리"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + d for d in ('/k', '/assets', '/scenes/p12', '/scenes/p13', '/scenes/t13')]
import numpy as np, bpy, k26 as K, p12 as M, t13 as G, voyager
K.start(320, 180, 1, **M.START); Q = M.Q; v = M.on(Q, *M.PROBE['px'], -10.) - Q['loc']; v /= np.linalg.norm(v); c = Q['loc'] + v * M.PROBE['dist']; o = voyager.make(M.PROBE['scale']); o.location = c; M.orient(o, M.PROBE['dish'], M.PROBE['boom']); bpy.context.view_layer.update()
P = {q.name: np.array([list(q.matrix_world @ x.co) for x in q.data.vertices]) for q in o.children}; T = np.arange(1.0, G.DUR, .002); W = np.array([G.where(t) for t in T])
for n, p in P.items():
    d = np.array([np.sqrt(((p - w) ** 2).sum(1)).min() for w in W]); i = d.argmin(); print(n, '가장 가까울 때 %.3f초 %.1f m (빠르기 %.0f m/s)' % (T[i], d[i], np.linalg.norm(W[min(i + 1, len(W) - 1)] - W[i]) / .002))
S = dict(page=M); f = 640
for t in (1.2, 1.3, 1.36, 1.40, 1.44, 1.48, 1.52, 1.56, 1.6):
    k = G.cam(S, t); l = np.array(k['loc']); F = np.array(k['look']) - l; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); r = k['roll']; D = c - l; z = D @ F; x, y = D @ R, D @ U; g = k['lens'] / 36 * 1280; print('%.2f' % t, 'far %.0f' % G.far(t), 'dist %.0f' % np.linalg.norm(D), 'z %.0f' % z, 'px (%.0f, %.0f)' % (640 + x / z * g, 360 - y / z * g), 'dish px %.0f' % (1.85 * 2 * M.PROBE['scale'] / max(z, .1) * g))
