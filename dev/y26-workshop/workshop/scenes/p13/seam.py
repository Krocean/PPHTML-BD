"""l13 의 이음매: 첫 장(0초)과 한 바퀴 뒤(1.1초)를 같은 잡음으로 그려 빼 본다"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import importlib, numpy as np, cv2, bpy, k26 as K; T = importlib.import_module('l13'); M = T.M; K.start(480, 270, 6, threads=2, **M.START); S = M.build(); S['page'] = M; I = []
for t in (0., T.DUR): T.pose(S, t); bpy.context.view_layer.update(); L = K.shoot(); I.append(np.clip(K.finish(M.post(S, L, 0.).astype(np.float32), **M.LOOK), 0, 1))
d = np.abs(I[0] - I[1]).max(2); print('이음매 차이: 평균', round(float(d.mean()), 4), '99.9%', round(float(np.percentile(d, 99.9)), 3), '가장 큰 곳', round(float(d.max()), 3), np.unravel_index(d.argmax(), d.shape)); cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/l13-t-seam.jpg', (np.concatenate([I[0], I[1], np.repeat(np.clip(d * 6, 0, 1)[..., None], 3, 2)], 1)[..., ::-1] * 255).astype(np.uint8))
