"""2월의 새긴 글자를 더 또렷하게: 어둠의 너비와 세기 네 가지를 크게, 그리고 화면 1/4 크기로"""
import cv2, numpy as np
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; P = cv2.imread(Y + 'film/p03.png').astype(np.float32) / 255; h, w = P.shape[:2]; k = w / 1280
A0 = cv2.imread(Y + 'deck/media/p03-ink.webp', cv2.IMREAD_UNCHANGED); print(A0.shape); A = A0[..., 0] if A0.ndim == 3 else A0; A = A.astype(np.float32) / 255; A = A[:, :A.shape[1] // 2]; x0, y0, bw, bh = 926, 238, 354, 284; A = cv2.resize(A, (int(bw * k), int(bh * k)), interpolation=cv2.INTER_LINEAR); M = np.zeros((h, w), np.float32); M[int(y0 * k):int(y0 * k) + A.shape[0], int(x0 * k):int(x0 * k) + A.shape[1]] = A[:, :w - int(x0 * k)]
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); R = []; c = np.array((.030, .050, .105)[::-1], np.float32)
for lo, hi, s in ((.46, .78, .6), (.42, .66, .74), (.38, .60, .82), (.36, .54, .9)):
    I = ss(lo, hi, M)[..., None]; q = P * (1 - I * s) + c * I * s; R.append(q[int(215 * k):int(535 * k), int(880 * k):])
big = [cv2.resize(r, (800, 640), interpolation=cv2.INTER_AREA) for r in R]; small = [cv2.copyMakeBorder(cv2.resize(r, (133, 107), interpolation=cv2.INTER_AREA), 40, 40, 133, 134, cv2.BORDER_CONSTANT) for r in R]
cv2.imwrite(Y + 'look/ink3dark2.jpg', (np.vstack([np.hstack(big[:2]), np.hstack(big[2:]), np.hstack(small)]) * 255).clip(0, 255).astype(np.uint8), [1, 93])
