"""2월의 새긴 글자: 불씨가 지나간 골이 식으면서 어둡게 남으면 얼마나 잘 읽히나 (p03-ink.webp 의 가림으로 흉내)"""
import cv2, numpy as np
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; P = cv2.imread(Y + 'film/p03.png').astype(np.float32) / 255; h, w = P.shape[:2]; k = w / 1280
A = cv2.imread(Y + 'deck/media/p03-ink.webp', 0).astype(np.float32) / 255; A = A[:, :A.shape[1] // 2]; x0, y0, bw, bh = 926, 238, 354, 284; A = cv2.resize(A, (int(bw * k), int(bh * k)), interpolation=cv2.INTER_LINEAR); M = np.zeros((h, w), np.float32); M[int(y0 * k):int(y0 * k) + A.shape[0], int(x0 * k):int(x0 * k) + A.shape[1]] = A[:, :w - int(x0 * k)]
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); I = ss(.46, .78, M)[..., None]; R = []
for s, c in ((0, (0, 0, 0)), (.35, (.030, .050, .105)), (.5, (.030, .050, .105)), (.62, (.030, .050, .105))):
    q = P * (1 - I * s) + np.array(c[::-1], np.float32) * I * s; R.append(q[int(215 * k):int(535 * k), int(880 * k):])
small = [cv2.resize(r, (400, 320), interpolation=cv2.INTER_AREA) for r in R]; big = [cv2.resize(r, (800, 640), interpolation=cv2.INTER_AREA) for r in R]
cv2.imwrite(Y + 'look/ink3dark.jpg', (np.vstack([np.hstack(big[:2]), np.hstack(big[2:]), np.hstack(small)]) * 255).clip(0, 255).astype(np.uint8), [1, 93])
