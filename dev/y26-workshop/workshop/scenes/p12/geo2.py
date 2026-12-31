import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12')]
import numpy as np, p12 as M
from solve import on
Q = M.Q
print('nib world', M.at(M.PEN), 'px', [round(float(v), 1) for v in M.topx(np.array([M.at(M.PEN)[0]]), np.array([M.at(M.PEN)[1]]))[0:2] for v in v] )
for y in (28, 30, 34, 38, 42, 46, 52, 60, 70):
    r = []
    for px in (100, 300, 500, 700, 900, 1000, 1105, 1175, 1245, 1280):
        lo, hi = -400., 400.
        # 종이 위 y 가 같은 줄이 화면 x=px 를 지나는 자리
        for _ in range(60):
            m = (lo + hi) / 2; u, v, z = M.topx(np.array([m]), np.array([float(y)])); u = u[0] if z[0] > .31 else (-1e9 if m < 0 else 1e9)
            if u < px: lo = m
            else: hi = m
        u, v, z = M.topx(np.array([m]), np.array([float(y)])); r.append(f'{v[0]:6.1f}({m:6.1f})')
    print('y1', y, ' '.join(r))
