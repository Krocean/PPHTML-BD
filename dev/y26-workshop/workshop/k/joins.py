"""joins: 넘김 영화의 첫 그림 = 앞 장의 판, 끝 그림 = 새 장의 판인지 견준다.  P k/joins.py [02 03 ...]  -> look/joins.jpg (줄마다: 앞 판 | 첫 그림 | 끝 그림 | 새 판)"""
import cv2, numpy as np, sys, os
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; W, H = 480, 270; R = []
def last(f):
    c = cv2.VideoCapture(f); a = b = None; n = 0
    while True:
        ok, i = c.read()
        if not ok: break
        a = i if a is None else a; b = i; n += 1
    return a, b, n
for n in ([int(x) for x in sys.argv[1:]] or range(2, 14)):
    f = next((x for x in (f'{Y}/film/t{n:02d}.mp4', f'{Y}/look/t{n:02d}.mp4', f'{Y}/deck/media/t{n:02d}.mp4') if os.path.exists(x)), None)
    if not f: print(n, 'no film'); continue
    a, b, k = last(f); z = lambda i: cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA)
    p = z(cv2.imread(f'{Y}/deck/media/p{n - 1:02d}.webp')); q = z(cv2.imread(f'{Y}/deck/media/p{n:02d}.webp')); a, b = z(a), z(b)
    d = lambda u, v: float(np.abs(cv2.GaussianBlur(u, (0, 0), 2).astype(float) - cv2.GaussianBlur(v, (0, 0), 2)).mean()); print(f't{n:02d} {os.path.relpath(f, Y):18s} first {d(p, a):5.1f}  last {d(q, b):5.1f}')
    r = np.hstack([p, a, b, q]); cv2.putText(r, f't{n:02d}', (6, 20), 0, .6, (0, 255, 255), 1, cv2.LINE_AA); R.append(r)
cv2.imwrite(f'{Y}/look/joins.jpg', np.vstack(R), [1, 88])
