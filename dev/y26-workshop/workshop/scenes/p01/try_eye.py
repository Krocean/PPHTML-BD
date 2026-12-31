"""눈만 빨리 본다: P try_eye.py → look/eye.jpg"""
import sys, time, numpy as np, cv2; [sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/' + q) for q in ('assets', 'scenes/p01', 'k')]
import k26 as K, fire, bpy; t = time.time(); w = 640; K.start(w, w * 9 // 16, 14, threads=3, world=(.0006, .0009, .0016), bounces=4); F = fire.Horse(4.3, fur=300, mane=60, tail=30); place = lambda v: np.asarray(v, float) * 4.3
K.camera((0, -5, 5), (0, 0, 5)); out = []
for lid, dist, lens, front in ((.25, .66, 62, 0.), (1., .66, 62, 0.), (1., .66, 62, .30), (1., 1.5, 50, .6)):
    F.lid = lid; F.burn(front=front, heat=1., eye=1.3); F.pose(0., place, .3, 6.); e = place(F.p['eye'][0:1] if F.p['eye'][0][1] > 0 else F.p['eye'][1:2])[0]; n = np.array([.12, 1., .05]); K.camera(loc=tuple(e + n * dist), look=tuple(e - [.02, 0, 0]), lens=lens); bpy.context.view_layer.update(); L = K.shoot(); im = K.finish(L['rgb'], bloom=.15, vignette=.32); out.append((np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1]); print(lid, round(L['sec'], 1), flush=True)
cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/eye.jpg', np.concatenate([np.concatenate(out[:2], 1), np.concatenate(out[2:], 1)]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(round(time.time() - t, 1))
