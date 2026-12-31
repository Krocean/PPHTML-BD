"""빛 묶음의 비율만 바꿔 견준다. /dev/shm/p01-keys.npz → look/p01-keys.jpg"""
import sys, numpy as np, cv2; [sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/' + q) for q in ('assets', 'scenes/p01', 'k')]
import k26 as K, p01 as P
d = dict(np.load('/dev/shm/p01-keys.npz')); print({k: v.shape for k, v in d.items()}); V = [dict(a) for a in (dict(key=1, soft=1, rim=1), dict(key=.6, soft=.45, rim=1), dict(key=.9, soft=.25, rim=.8), dict(key=.45, soft=.7, rim=1.3))]; S = []
for v in V:
    L = d['base'] + sum(d[k] * a for k, a in v.items() if k in d); im = K.finish(L.astype(np.float32), **P.LOOK); b = (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(b, ' '.join(f'{k}{a}' for k, a in v.items()), (10, 395), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); S.append(b)
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/p01-keys.jpg', np.concatenate([np.concatenate(S[:2], 1), np.concatenate(S[2:], 1)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
