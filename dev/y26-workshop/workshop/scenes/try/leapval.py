"""t02 의 부딪히는 순간: 사이 그림의 밝기가 어떻게 퍼져 있는지"""
import numpy as np, os; D = '/tmp/claude-0/s/062179889096/scratchpad/y26/film/t02leap/fr/'
for n, F in (('out', (58, 60)), ('leap', range(61, 68)), ('hit', (66, 67, 68, 70, 72, 76))):
    for f in F:
        p = f'{D}{n}-{f:05d}.npz'
        if not os.path.exists(p): print(p, 'none'); continue
        L = np.load(p)['rgb'].astype(np.float32); l = L @ np.array([.30, .60, .10], np.float32); q = np.percentile(l, (2, 10, 25, 50, 75, 90, 98)); m = np.median(L.reshape(-1, 3), 0); print(n, f, ' '.join(f'{v:.2f}' for v in q), '  가운데 색', m.round(2))
