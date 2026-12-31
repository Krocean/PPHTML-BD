import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/t12')]
import numpy as np, t12 as T
for t in (.60, .66, .67, .68, .70, .75, .8, .9, 1.0, 1.1, 1.15, 1.2, 1.24, 1.26):
    f = T.front((270, 480), t); x, y = T.grid((270, 480)); cx, cy, r = T.ring(t); q = np.hypot(x - cx, y - cy) < r - 4; print(f't {t:.2f} ring {cx:.0f},{cy:.0f},{r:.0f} 종이 덮인 비율 {f[~q].mean():.3f} 가장 덜 덮인 곳 {f.min():.3f} 원 안 {f[q].mean():.3f}')
