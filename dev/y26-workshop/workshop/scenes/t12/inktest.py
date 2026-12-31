"""먹이 번지는 꼴만 본다(그리지 않고 11장 그림 위에 얹는다)"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/t12')]
import numpy as np, cv2, t12 as T
W = int(sys.argv[1]) if len(sys.argv) > 1 else 480; TT = tuple(map(float, sys.argv[2].split(','))) if len(sys.argv) > 2 else (.05, .15, .25, .35, .45, .55, .65, .72, .80, .90, 1.05, 1.25); Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; a = cv2.resize(cv2.imread(Y + '/look/p11.jpg'), (W, W * 9 // 16), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; a = a ** 2.2; C = []; T.ring = lambda t: T.R0
for t in TT:
    s = a.shape[:2]; x, y = T.grid(s); d = np.hypot(x - T.R0[0], y - T.R0[1]); inn = np.clip((T.R0[2] - d) / 1.5 + .5, 0, 1)[..., None]; rgb = T.stain(a, t) * (1 - inn) + T.soak(a, t) * inn
    if t > T.TI: f = T.front(s, t)[..., None]; pap = np.array([.62, .55, .46]) * (1 - inn) + .004 * inn; band = np.clip(1 - np.abs(d / T.R0[2] - 1.0) / .09, 0, 1)[..., None]; pap = pap * (1 - band * .95); rgb = rgb * (1 - f) + pap * f
    im = (np.clip(rgb, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(im, f'{t:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(im)
cv2.imwrite(Y + '/look/t12-t-ink.jpg', np.concatenate([np.concatenate(C[i:i + 4], 1) for i in range(0, len(C), 4)]) if W == 480 else np.concatenate([c[int(.18 * W):int(.44 * W), int(.18 * W):int(.56 * W)] if False else c[int(.05 * W):int(.45 * W), int(.17 * W):int(.57 * W)] for c in C], 1))
