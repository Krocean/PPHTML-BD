"""macmatch: 진짜 맥이 보낸 넘김 그림표(g-a-N.jpg, 1.3초부터 0.1초마다 한 칸)를 그 장의 영화와 맞춰, 화면의 시간 → 영화의 시간을 낸다.   P k/macmatch.py <폴더> <media 폴더> 2 3 …"""
import sys, cv2, numpy as np
O, M = sys.argv[1:3]
def film(p):
    c = cv2.VideoCapture(p); f = c.get(cv2.CAP_PROP_FPS) or 60; o = []; i = 0
    while True:
        ok, x = c.read()
        if not ok: break
        o.append((i / f, cv2.resize(x, (128, 72), interpolation=cv2.INTER_AREA).astype(np.float32))); i += 1
    return o
for n in map(int, sys.argv[3:]):
    s = cv2.imread(f'{O}/g-a-{n}.jpg'); H, W = s.shape[:2]; w, h = W // 6, H // 5; F = film(f'{M}/t{n:02d}.mp4'); out = []; last = None
    for i in range(30):
        q = s[(i // 6) * h:(i // 6 + 1) * h, (i % 6) * w:(i % 6 + 1) * w]; t = int(round(h * 96 / 768)); q = q[t:h - t]; q = cv2.resize(q, (128, 72), interpolation=cv2.INTER_AREA).astype(np.float32); q = q - 0
        d = [float(np.abs(q[10:, :] - f[10:, :]).mean()) for _, f in F]; k = int(np.argmin(d)); same = '' if last is None else f'{np.abs(q - last).mean():.1f}'; last = q
        out.append(f'{1.3 + i * .1:.1f}→{F[k][0]:.2f}' + ('=' if same and float(same) < .9 else ''))
    print(n, '(', f'{F[-1][0]:.2f}', ')', ' '.join(out))
