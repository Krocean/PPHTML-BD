"""독도의 그림자만 빠르게 본다: 높이 그물을 화면에 채워 그린다"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import numpy as np, cv2, sea as S
Z = 8; im = np.full((90 * Z, 230 * Z), 255, np.uint8); X0, Y1 = 912, 80
def poly(p): cv2.fillPoly(im, [np.round((np.asarray(p) - [X0, 0]) * [Z, -Z] + [0, Y1 * Z]).astype(np.int32)], 0)
for i, q in enumerate((S.SEO, S.DONG)):
    P = S.crag(*q, i * 7 + 3); sx = P[..., 0] / P[..., 1] * S.F + 640; h = P[..., 2] / P[..., 1] * S.F
    for r in range(P.shape[0] - 1):
        for c in range(P.shape[1] - 1):
            if h[r:r + 2, c:c + 2].max() > 0: poly([(sx[r, c], h[r, c]), (sx[r, c + 1], h[r, c + 1]), (sx[r + 1, c + 1], h[r + 1, c + 1]), (sx[r + 1, c], h[r + 1, c])])
    print(i, 'x', round(float(sx[h > .3].min()), 1), round(float(sx[h > .3].max()), 1), 'top', round(float(h.max()), 1), 'at', round(float(sx.ravel()[h.argmax()]), 1))
im[Y1 * Z:] = 200; small = cv2.resize(im, (230, 90), interpolation=cv2.INTER_AREA); big = cv2.resize(small, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST); out = np.full((max(im.shape[0] // 2, 360), im.shape[1] // 2 + 920 + 240), 255, np.uint8); out[:im.shape[0] // 2, :im.shape[1] // 2] = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); out[:360, im.shape[1] // 2:im.shape[1] // 2 + 920] = big; out[:90, -230:] = small; cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/p13-t-doksil.png', out)
