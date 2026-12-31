import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12')]
import numpy as np, p12 as M; from solve import on
for p in ((56, 560), (516, 560), (56, 664), (516, 664), (286, 612), (100, 620), (460, 620)):
    q = on(M.Q, *p); a = np.array([q[0], q[0] + 1.]); b = np.array([q[1], q[1]]); u, v, z = M.topx(a, b); sx = np.array([u[1] - u[0], v[1] - v[0]]); a = np.array([q[0], q[0]]); b = np.array([q[1], q[1] + 1.]); u, v, z = M.topx(a, b); sy = np.array([u[1] - u[0], v[1] - v[0]]); print(p, 'world', np.round(q[:2], 2), 'x 1m ->', np.round(sx, 1), 'deg', round(float(np.degrees(np.arctan2(sx[1], sx[0]))), 1), ' y 1m ->', np.round(sy, 1), 'deg', round(float(np.degrees(np.arctan2(-sy[1], sy[0]))), 1))
print('A0 B0', M.A0, M.B0, 'PX PY', M.PX, M.PY)
