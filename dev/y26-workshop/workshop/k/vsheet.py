"""vsheet: 영화에서 고르게 n장을 뽑아 늘어놓는다.  P k/vsheet.py out.jpg a.mp4 [b.mp4 ...] [--n 10] [--w 384] [--cols 5] [--t 0.5,1.2,...]"""
import sys, os, numpy as np, cv2
a = sys.argv[1:]; opt = {'--n': 10, '--w': 384, '--cols': 5, '--t': None}
for k in list(opt):
    if k in a: i = a.index(k); opt[k] = a[i + 1] if k == '--t' else int(a[i + 1]); del a[i:i + 2]
out, rows = a[0], []
for f in a[1:]:
    c = cv2.VideoCapture(f); F = []; fps = c.get(5) or 30
    while True:
        ok, im = c.read()
        if not ok: break
        F.append(im)
    idx = [min(len(F) - 1, int(round(float(t) * fps))) for t in opt['--t'].split(',')] if opt['--t'] else np.linspace(0, len(F) - 1, opt['--n']).round().astype(int); I = []
    for i in idx:
        im = F[i]; h = int(im.shape[0] * opt['--w'] / im.shape[1]); im = cv2.resize(im, (opt['--w'], h), interpolation=cv2.INTER_AREA); s = f'{i / fps:.2f}'
        cv2.putText(im, s, (5, 16), 0, .5, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, s, (5, 16), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); I.append(im)
    while len(I) % opt['--cols']: I.append(np.zeros_like(I[0]))
    rows += [np.concatenate(I[k:k + opt['--cols']], 1) for k in range(0, len(I), opt['--cols'])]; print(os.path.basename(f), len(F), '장', round(fps), 'fps', F[0].shape)
W = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 0), (0, W - r.shape[1]), (0, 0))) for r in rows]; cv2.imwrite(out, np.concatenate(rows, 0), [1, 88])
