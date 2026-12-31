"""보이저와 나란히 나는 자리가 화면에 얼마나 걸치나: 부품마다 화면 안에 든 점의 몫"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + d for d in ('/k', '/assets', '/scenes/p12', '/scenes/p13', '/scenes/t13')]
import numpy as np, bpy, k26 as K, p12 as M, voyager, t13 as G
K.start(320, 180, 1, **M.START); Q = M.Q; v = M.on(Q, *M.PROBE['px'], -10.) - Q['loc']; v /= np.linalg.norm(v); c0 = Q['loc'] + v * M.PROBE['dist']; o = voyager.make(M.PROBE['scale']); o.location = c0; M.orient(o, M.PROBE['dish'], M.PROBE['boom']); bpy.context.view_layer.update()
P = {q.name: np.array([list(q.matrix_world @ x.co) for x in q.data.vertices]) - c0 for q in o.children}; S = dict(page=M, c0=c0)
for t in np.arange(1.60, 1.90, 1 / 60):
    c = G.craft(c0, t); k = G.cam(S, t); l = np.array(k['loc']); F = np.array(k['look']) - l; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); a = k['roll']; R, U = R * np.cos(a) + U * np.sin(a), U * np.cos(a) - R * np.sin(a); g = k['lens'] / 36 * 1280; r = []
    for n, p in P.items():
        D = p + c - l; z = D @ F; ok = z > .05; x, y = 640 + D @ R / np.maximum(z, .05) * g, 360 - D @ U / np.maximum(z, .05) * g; i = ok & (x > 0) & (x < 1280) & (y > 0) & (y < 720)
        if i.any(): r.append('%s %.0f%%' % (n, 100 * i.mean()))
    print('%.3f' % t, ' '.join(r) or '화면 밖')
