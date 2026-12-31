"""장마다 그리는 촛불(candle)만 빈 화면에 그려 본다: 자라는 꼴과 흔들림"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import importlib, numpy as np, cv2, k26 as K; T = importlib.import_module('x13-turn'); K.start(480, 270, 1); C = []
for t in (.05, .2, .3, .4, .47, .55, .67, .8, 1.0, 1.33, 1.7, 2.2):
    c = T.cam(t); K.camera(**{**c, 'clip': (.012, 20000)}); import bpy; bpy.context.view_layer.update(); z = np.full((270, 480), 5., np.float32); L = dict(z=z); rgb = T.candle(None, L, np.full((270, 480, 3), .02, np.float32), t); rgb = T.star(rgb * float(T.FL.ease(t, .0, .46, 1.7)), 1 - T.FL.ease(t, .30, .80, 1.6), r=2. + 3.5 * T.FL.ease(t, .0, .5, 1.6), glow=1. + 2. * T.FL.ease(t, 0, .5, 1.6)); im = (np.clip(K.finish(rgb.astype(np.float32), **{**T.M.LOOK, 'ev': -.8}), 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, f'{t:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(im)
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/p13-t-flame.jpg', np.concatenate([np.concatenate(C[i:i + 4], 1) for i in range(0, 12, 4)]))
