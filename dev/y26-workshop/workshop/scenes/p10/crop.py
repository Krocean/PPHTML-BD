"""시험용: 큰 그림의 한 조각만 그린다.  python crop.py 장면(p10|p11) 폭 표본 x0 y0 x1 y1 out.jpg [t]   (자리는 1280x720 px)"""
import sys, os, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; nm = sys.argv[1]; sys.path[:0] = [Y + '/scenes/' + nm, Y + '/k', Y + '/assets']
import importlib, numpy as np; P = importlib.import_module(nm); import k26 as K, bpy
w, spp = int(sys.argv[2]), int(sys.argv[3]); boxes = [tuple(map(float, q.split(','))) for q in sys.argv[4].split(':')]; out = sys.argv[5]; t = float(sys.argv[6]) if len(sys.argv) > 6 else 0.
K.start(w, w * 9 // 16, spp, threads=3, **P.START); t0 = time.time(); S = P.build(); print('build', round(time.time() - t0, 1)); P.pose(S, t); bpy.context.view_layer.update(); r = K.SC().render; r.use_border = True; r.use_crop_to_border = False; ims = []
for i, (x0, y0, x1, y1) in enumerate(boxes):
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720; L = K.shoot(); rgb = P.post(S, L, t) if hasattr(P, 'post') else L['rgb']; v = K.finish(rgb.astype(np.float32), **P.LOOK); k = w / 1280; v = v[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]; K.save(v, out if len(boxes) == 1 else out.replace('.jpg', f'-{i}.jpg')); print(i, v.shape, round(L['sec'], 1), 's', flush=True)
