"""구운 양을 판 위에 얹어 본다(페이지가 하는 그대로: 알파로 덮기). python lambview.py out.jpg 장,장,... [확대] [폴더]"""
import sys, cv2, numpy as np; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'
bg = cv2.imread(Y + 'film/p13.png').astype(np.float32); k = bg.shape[1] / 1280; z = float(sys.argv[3]) if len(sys.argv) > 3 else 3.; d = sys.argv[4] if len(sys.argv) > 4 else 'lamb'; cx, cy = (318, 636) if d == 'lamb' else (304, 660); X = (cx - 100, cy - 68, 220, 720 - cy + 68 if d != 'lamb' else 144); R = []
P = cv2.warpAffine(bg, np.float32([[z / k, 0, -X[0] * z], [0, z / k, -X[1] * z]]), (int(X[2] * z), int(X[3] * z)), flags=cv2.INTER_AREA if z < k else cv2.INTER_CUBIC)
for i in map(int, sys.argv[2].split(',')):
    a = cv2.imread(f'{Y}film/{d}/{i:04d}.png', -1).astype(np.float32); p = a[..., :3] * a[..., 3:] / 255; M = np.float32([[z / 3, 0, (cx - 90 - X[0]) * z], [0, z / 3, (cy - 60 - X[1]) * z]]); f = lambda q: cv2.warpAffine(q, M, (P.shape[1], P.shape[0]), flags=cv2.INTER_AREA); q, m = f(p), f(a[..., 3] / 255)[..., None]; o = np.ascontiguousarray((P * (1 - m) + q).round().clip(0, 255).astype(np.uint8)); cv2.putText(o, f'{i} {i/30:.2f}s', (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); R.append(o)
c = 3; R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(R[i:i + c], 1) for i in range(0, len(R), c)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
