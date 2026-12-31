import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import numpy as np, lantern as M
C = M.CAM; o = np.array(C['loc']); f = np.array(C['look']) - o; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); F = C['lens'] / 36 * 1280; sx, sy = C['shift']
def gnd(x, y, z=M.GROUND): d = f + r * ((x - 640) / F + sx * 36 / C['lens']) + u * (-(y - 360) / F + sy * 36 / C['lens']); return o + d * (z - o[2]) / d[2]
for q in ((5, 300), (5, 420), (100, 420), (160, 500), (5, 560), (100, 600), (180, 640), (5, 715), (100, 715), (190, 715), (190, 440)): p = gnd(*q); print(q, np.round(p, 2), 'shore', round(float(M.shore(p[1]) - p[0]), 2), 'dist', round(float(np.linalg.norm(p - o)), 2))
