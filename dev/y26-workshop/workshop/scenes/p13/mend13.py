"""13장 등불 판을 고쳐 끼우는 일(셋째 수리). 앞면의 살과 한지는 표본 96으로 그려 둔 먼젓것을 그대로 쓰고, 새 초 때문에 달라진 밝기만 옮긴다.
    python mend13.py strip  <조각.npz> <빛.npz>      맨 위 1/4 조각을 끼운다(아래 가장자리 10px 에 걸쳐 섞는다)
    python mend13.py gain   <작은 새 그림.npz> <먼젓 빛.npz> <빛.npz>     앞면(FRONT)에 새 그림과 먼젓것의 밝기 비율을 넓게 흐려 곱한다"""
import sys, numpy as np, cv2
FRONT = (198, 196, 592, 598)
def soft(h, w, box, e, k):
    x0, y0, x1, y1 = (v * k for v in box); y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)) / (e * k); d = np.clip(d + .5, 0, 1); return d * d * (3 - 2 * d)
if sys.argv[1] == 'strip':
    S, D = np.load(sys.argv[2]), dict(np.load(sys.argv[3]).items()); n = S['rgb'].shape[0]; X = D['rgb'].astype(np.float32); m = np.clip((n - np.arange(n) - .5) / 20, 0, 1).astype(np.float32); m = (m * m * (3 - 2 * m))[:, None]; X[:n] += (S['rgb'].astype(np.float32) - X[:n]) * m[..., None]; g = m[:, 0] > .5; D['z'][:n][g] = S['z'][g]; D['a'][:n][g] = S['a'][g]; np.savez(sys.argv[3], rgb=np.minimum(X, 6e4).astype(np.float16), z=D['z'], a=D['a']); print('끼움', n)
else:
    N = np.load(sys.argv[2])['rgb'].astype(np.float32); O = np.load(sys.argv[3])['rgb'].astype(np.float32); D = dict(np.load(sys.argv[4]).items()); h, w = N.shape[:2]; k = w / 1280; Os = cv2.resize(O, (w, h), interpolation=cv2.INTER_AREA); q = soft(h, w, FRONT, 6, k)[..., None]; b = lambda i: cv2.GaussianBlur(i * q, (0, 0), 16 * k); G = np.clip((b(N) + 1e-5) / (b(Os) + 1e-5), .8, 1.3)
    H, W = O.shape[:2]; G = cv2.resize(G, (W, H), interpolation=cv2.INTER_LINEAR); m = soft(H, W, FRONT, 6, W / 1280)[..., None]; X = D['rgb'].astype(np.float32); X = X * (1 - m) + O * G * m; np.savez(sys.argv[4], rgb=np.minimum(X, 6e4).astype(np.float16), z=D['z'], a=D['a']); print('비율', [np.round(G[int(y * W / 1280), int(x * W / 1280)], 3).tolist() for x, y in ((392, 260), (392, 540), (285, 400), (500, 400), (218, 400), (568, 400))])
