"""종이를 지나는 올(veil)만 평평한 등불빛 위에 얹어 본다"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import importlib, numpy as np, cv2, k26 as K; T = importlib.import_module('x13-turn'); C = []; W, H = 960, 540
for t in (2.35, 2.367, 2.383, 2.4, 2.433, 2.467):
    L = dict(z=np.full((H, W), .1, np.float32)); rgb = np.broadcast_to(np.array([.95, .56, .24], np.float32), (H, W, 3)).copy(); rgb = T.veil(None, L, rgb, t); im = (np.clip(K.finish(rgb.astype(np.float32), **{**T.M.LOOK, 'ev': -1.2}), 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, f'{t:.3f}', (10, 30), 0, .9, (255, 255, 255), 2, cv2.LINE_AA); C.append(im)
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/p13-t-veil.jpg', cv2.resize(np.concatenate([np.concatenate(C[i:i + 3], 1) for i in (0, 3)]), None, fx=.66, fy=.66, interpolation=cv2.INTER_AREA))
