"""넘김 1→2 의 들어오는 쪽을 1600 크기로, 큰 0 의 자른 면만 잘라 표본 수를 바꿔 가며 그린다: P spp2.py 2.0 5,8"""
import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p02', Y + '/scenes/t02']
import bpy, numpy as np, cv2, k26 as K, p02, t02
T = float(sys.argv[1]); N = [int(q) for q in sys.argv[2].split(',')]; bx = [float(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '.56,.86,.34,.76').split(',')]
W = 1600; K.start(W, 900, N[0], threads=4, **p02.START); S = p02.build(); S['page'] = p02; s = t02.SHOTS['in']; s['build'](S); s['pose'](S, T); bpy.context.view_layer.update(); r = K.SC().render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = bx[0], bx[1], 1 - bx[3], 1 - bx[2]; out = []
for n in N:
    K.SC().cycles.samples = n; a = time.process_time(); L = K.shoot(); b = time.process_time() - a; img = np.clip(K.finish(L['rgb'].astype(np.float32), **p02.LOOK), 0, 1); q = (img * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(q, f'{n} spp  {b:.0f} CPU s', (8, 24), 0, .7, (0, 255, 255), 2, cv2.LINE_AA); out.append(q); print(n, round(b, 1), 'CPU s', q.shape, flush=True)
cv2.imwrite(Y + '/look/spp2.png', np.hstack(out))
