"""값싼 미리보기: 9장 쪽 하늘(코로나·검은 해·빛 한 알)만, 땅은 검은 실루엣 없이"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t10', Y + '/scenes/p09', Y + '/k', Y + '/assets']
import numpy as np, math, bpy, cv2, k26 as K, t10 as T, p09 as P
W, H = 640, 360; K.start(W, H, 1, threads=1, **P.START); S = P.build(); S['page'] = P; T.out_build(S); out = []
for t in [float(x) for x in sys.argv[1].split(',')]:
    T.out_pose(S, t); bpy.context.view_layer.update(); W_ = K.where(np.ones((H, W), np.float32)) - np.array(K.SC().camera.location, np.float32); gnd = W_[..., 2] < 0; L = dict(rgb=np.where(gnd[..., None], np.float32([.012, .008, .004]), 0).astype(np.float32), z=np.where(gnd, np.minimum(K.SC().camera.location[2] / np.maximum(-W_[..., 2], 1e-4), 900), 1e10).astype(np.float32), a=gnd.astype(np.float32)); rgb = T.out_post(S, L, t); im = K.finish(rgb.astype(np.float32), **P.LOOK); im = (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, f'{t:.2f}', (6, 18), 0, .5, (255, 255, 255), 1); out.append(im)
n = 4; out += [out[0] * 0] * (-len(out) % n); cv2.imwrite(sys.argv[2], np.concatenate([np.concatenate(out[i:i + n], 1) for i in range(0, len(out), n)]), [1, 88])
