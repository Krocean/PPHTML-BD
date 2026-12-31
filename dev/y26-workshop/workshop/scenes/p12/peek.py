"""잘라서 크게 보기: python peek.py 모듈폴더 모듈이름 out.jpg 배율폭 표본 x0,y0,x1,y1 [x0,y0,x1,y1 ...]  (px, 1280 기준). 한 번 지어서 여러 자리를 본다"""
import sys, os, importlib, numpy as np, cv2, time
sys.path.insert(0, sys.argv[1]); M = importlib.import_module(sys.argv[2]); import k26 as K, bpy
out, w, spp = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); K.start(w, w * 9 // 16, spp, threads=2, **M.START); t = time.time(); S = M.build(); print('build %.1f' % (time.time() - t)); M.pose(S, 0.); s = K.SC(); r = s.render; T = []
for q in sys.argv[6:]:
    x0, y0, x1, y1 = [float(v) for v in q.split(',')]; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720
    L = K.shoot(); h, ww = L['z'].shape; full = np.zeros((r.resolution_y, r.resolution_x, 3), np.float32); Z = np.full(full.shape[:2], 10., np.float32); A = np.ones_like(Z); X, Yy = int(round(x0 / 1280 * r.resolution_x)), int(round(y0 / 720 * r.resolution_y)); full[Yy:Yy + h, X:X + ww] = L['rgb'][:full.shape[0] - Yy, :full.shape[1] - X]; Z[Yy:Yy + h, X:X + ww] = L['z'][:full.shape[0] - Yy, :full.shape[1] - X]
    A[Yy:Yy + h, X:X + ww] = L['a'][:full.shape[0] - Yy, :full.shape[1] - X]
    p = M.post(S, dict(rgb=full, z=Z, a=A), 0.); k = dict(M.LOOK); k['vignette'] = 0; img = K.finish(p.astype(np.float32), **k)[Yy:Yy + h, X:X + ww]; T.append(img); print('crop', q, 'sec %.1f' % L['sec'], img.shape, flush=True)
H = max(i.shape[0] for i in T); W = [np.concatenate([i, np.zeros((H - i.shape[0], i.shape[1], 3))], 0) for i in T]; K.save(np.concatenate(W, 1), out)
