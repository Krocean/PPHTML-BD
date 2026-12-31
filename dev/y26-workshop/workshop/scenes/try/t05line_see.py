import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/t05')]
import numpy as np, cv2, k26 as K, t05 as M
D = '/tmp/claude-0/s/062179889096/scratchpad/y26/film/t05line-640-5-60/fr/'; C = []
for i in range(52, 61):
    d = np.load(f'{D}out-{i:05d}.npz'); G = {'out': dict(rgb=d['rgb'].astype('f4'), a=d['a'].astype('f4') / 255)}; t = i / 60
    img = (np.clip(K.finish(M.mix(t, G).astype('f4')), 0, 1) * 255).astype('u1')[..., ::-1].copy(); al = np.repeat((G['out']['a'] * 255).astype('u1')[..., None], 3, 2)
    cv2.putText(img, f'{t:.3f}', (6, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); C.append(np.concatenate([img, al], 0))
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/t05line.jpg', np.concatenate([np.concatenate(C[:3], 1), np.concatenate(C[3:6], 1), np.concatenate(C[6:9], 1)], 0), [1, 90])
