import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12')]
import numpy as np, p12 as M
print('넓은 칸', np.round(M.cell(), 1).tolist()); b = M.BOX; P = np.array([(b['x0'], b['y1']), (b['x1'], b['y1']), (b['x1'], b['y0']), (b['x0'], b['y0'])]); u, v, z = M.topx(P[:, 0], P[:, 1]); print('바깥', np.round(np.stack([u, v], 1)).tolist()); x = np.linspace(-20, 6, 6); u, v, z = M.topx(x, 0 * x + M.FOOT); print('밑줄', np.round(np.stack([u, v], 1)).tolist()); print('높이', np.round(M.ground(P[:, 0], P[:, 1]), 3))
