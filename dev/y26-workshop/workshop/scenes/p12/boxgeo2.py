import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12')]
import numpy as np, p12 as M
def show(xa, xm, xb, yb, yt):
    P = np.array([(xa, yt), (xm, yt), (xb, yt), (xb, yb), (xm, yb), (xa, yb)], float); u, v, z = M.topx(P[:, 0], P[:, 1]); q = np.round(np.stack([u, v], 1)).astype(int).tolist(); print(f'x {xa}..{xm}..{xb}  y {yb}..{yt}  왼위 {q[0]} 칸 {q[1]} 오위 {q[2]} 오아래 {q[3]} 칸 {q[4]} 왼아래 {q[5]}')
for yt, H in ((-8.9, 0.), (-9.3, 1.25), (-9.3, 1.5), (-8.6, 1.4), (-8.0, 1.4), (-7.4, 1.4)):
    for xa, xb in ((-9.8, -3.6), (-10.5, -4.0), (-9., -3.2)): show(xa, xa + (xb - xa) * .17, xb, yt - H, yt)
