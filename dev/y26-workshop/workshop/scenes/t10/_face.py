import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t10', Y + '/scenes/p10', Y + '/scenes/p09', Y + '/k', Y + '/assets']
import t10 as T, k26 as K, bpy, numpy as np, p10 as P, cv2
W = 1600; K.start(W, 900, 6, threads=2, **P.START); S = P.build(); S['page'] = P; T.in_build(S); S['fast'] = True; r = K.SC().render; C = []
for t, box in ((1.12, (900, 330, 1280, 720)), (1.22, (740, 330, 1160, 720))):
    T.in_pose(S, t); r.use_border = True; r.use_crop_to_border = False; x0, y0, x1, y1 = box; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720; L = K.shoot(); LK = dict(P.LOOK); v = K.finish(T.in_post(S, L, t).astype(np.float32), **LK); k = W / 1280; C.append((np.clip(v[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)], 0, 1)[..., ::-1] * 255).astype(np.uint8)); print(t, round(L['sec'], 1), flush=True)
h = min(c.shape[0] for c in C); cv2.imwrite(Y + '/look/t10-face.jpg', np.concatenate([c[:h] for c in C], 1), [1, 92])
