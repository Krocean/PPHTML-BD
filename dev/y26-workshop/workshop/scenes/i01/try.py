"""P scenes/i01/try.py out.jpg 54,72,83 [cols] [cell w] [x,y,w,h at 1600]: 색을 다시 입힌 그림(왼쪽이 전, 오른쪽이 뒤; --new 는 뒤만)"""
import sys, os; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/scenes/i01']
import numpy as np, cv2, k26 as K, regrade as G
new = '--new' in sys.argv; v = [a for a in sys.argv[1:] if a != '--new']; out, F = v[0], [int(q) for q in v[1].split(',')]; cols = int(v[2]) if len(v) > 2 else 2; cw = int(v[3]) if len(v) > 3 else 800; box = [int(q) for q in v[4].split(',')] if len(v) > 4 else None
LK = dict(ev=0., bloom=.15, thresh=1., bsize=1., vignette=.32, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.); C = []
def one(i):
    f = next(q for q in (f'{Y}/film/i01-1600-8-60/fr/{n}-{i:05d}.npz' for n in 'abc') if os.path.exists(q)); L = np.load(f)['rgb'].astype(np.float32); r = []
    for M in ([G.grade(i, L.copy())] if new else [L, G.grade(i, L.copy())]):
        b = (np.clip(K.finish(M, **LK), 0, 1) * 255).astype(np.uint8)[..., ::-1]
        if box: x, y, w, h = box; b = b[y:y + h, x:x + w]
        c = cv2.resize(b, (cw, round(b.shape[0] * cw / b.shape[1])), interpolation=cv2.INTER_AREA if cw < b.shape[1] else cv2.INTER_CUBIC); cv2.putText(c, f'{i} {i / 60:.2f}s', (6, 20), 0, .55, (0, 255, 255), 1, cv2.LINE_AA); r.append(c)
    return r
import multiprocessing as mp
with mp.get_context('fork').Pool(3) as p:
    for r in p.map(one, F): C += r
C += [np.zeros_like(C[0])] * (-len(C) % cols); cv2.imwrite(out, np.concatenate([np.concatenate(C[q:q + cols], 1) for q in range(0, len(C), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
