"""보이저 곁을 지나는 자리 셈: 접시의 화면 크기와 자리, 긴 팔까지의 거리. python pass.py"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + d for d in ('/k', '/assets', '/scenes/p12', '/scenes/p13', '/scenes/t13')]
import numpy as np, bpy, k26 as K, p12 as M, voyager, importlib
G = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else 't13'); K.start(320, 180, 1, **M.START); Q = M.Q; v = M.on(Q, *M.PROBE['px'], -10.) - Q['loc']; v /= np.linalg.norm(v); c0 = Q['loc'] + v * M.PROBE['dist']; o = voyager.make(M.PROBE['scale']); o.location = c0; M.orient(o, M.PROBE['dish'], M.PROBE['boom']); bpy.context.view_layer.update()
P = {q.name: np.array([list(q.matrix_world @ x.co) for x in q.data.vertices]) - c0 for q in o.children}; S = dict(page=M, c0=c0)
e = c0 - G.where(G.T1); print('앞으로 %.1f m, 옆으로 %.1f m' % (e @ G.U, np.linalg.norm(e - G.U * (e @ G.U)))); prev = None
for t in np.arange(1.30, 1.90, 1 / 60 if len(sys.argv) < 3 else float(sys.argv[2])):
    c = G.craft(c0, t) if hasattr(G, 'craft') else c0; k = G.cam(S, t); l = np.array(k['loc']); F = np.array(k['look']) - l; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); a = k['roll']; R, U = R * np.cos(a) + U * np.sin(a), U * np.cos(a) - R * np.sin(a); D = c - l; z = D @ F; g = k['lens'] / 36 * 1280; x, y = 640 + D @ R / max(z, .1) * g, 360 - D @ U / max(z, .1) * g; near = min(np.sqrt(((p + c - l) ** 2).sum(1)).min() for p in P.values()); b = {}
    print('%.3f 앞 %.0f m  화면 (%.0f, %.0f)  접시 %.0f px  움직임 %s px/장  가장 가까운 곳 %.1f m' % (t, (c - l) @ G.U, x, y, 3.7 * M.PROBE['scale'] / max(z, .1) * g, '%.0f' % np.hypot(x - prev[0], y - prev[1]) if prev else '-', near)); prev = (x, y)
