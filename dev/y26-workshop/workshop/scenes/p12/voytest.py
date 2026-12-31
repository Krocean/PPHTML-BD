"""탐사선만 빠르게: 종이 없이 구멍 안의 우주와 탐사선. python voytest.py out.jpg 폭 표본 'x,y|거리|크기|ax,ay,az|bx,by,bz' ...   a = 접시가 보는 쪽, b = 긴 팔이 뻗는 쪽 (화면: 오른쪽, 위, 우리 쪽)"""
import sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + d for d in ('/k', '/assets', '/scenes/p12')]
import numpy as np, bpy, cv2, k26 as K, p12 as M, voyager
from mathutils import Matrix, Vector
out, w, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); K.start(w, w * 9 // 16, spp, threads=2, **M.START); Q = M.Q; F = Q['look'] - Q['loc']; F = F / np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); K.SC().render.film_transparent = True; S = {}; M.pose(S, 0.); T = []; V = voyager.make(1.); li = None
r = K.SC().render; x0, y0, x1, y1 = 640, 186, 1060, 606; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720
for q in sys.argv[4:]:
    px, dist, sc, a, b = q.split('|'); px = [float(v) for v in px.split(',')]; a, b = [np.array([float(v) for v in s.split(',')]) for s in (a, b)]; dist, sc = float(dist), float(sc); v = M.on(Q, *px, -10.) - Q['loc']; v /= np.linalg.norm(v); c = Q['loc'] + v * dist
    M.orient(V, a, b); V.location = c; V.scale = (sc,) * 3; li = li or M.probe_light(V, c); bpy.context.view_layer.update(); L = K.shoot(); h, ww = L['z'].shape; full = np.zeros((w * 9 // 16, w, 3), np.float32); Z = np.full(full.shape[:2], 1e6, np.float32); A = np.zeros_like(Z); X, Yy = int(round(x0 / 1280 * w)), int(round(y0 / 1280 * w)); full[Yy:Yy + h, X:X + ww] = L['rgb']; Z[Yy:Yy + h, X:X + ww] = L['z']; A[Yy:Yy + h, X:X + ww] = L['a']
    rgb = M.space(full, Z, A * (Z < 5e4)); k = dict(M.LOOK); k['vignette'] = 0; img = K.finish(rgb.astype(np.float32), **k); g = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32) * 1280 / w; m = np.clip((np.hypot(g[1] - 850, g[0] - 396) - 200) * w / 1280 + .5, 0, 1)[..., None]; img = img * (1 - m) + np.array([.55, .50, .46]) * m; T.append(img[Yy:Yy + h, X:X + ww]); print(q, 'sec %.1f' % L['sec'], flush=True)
K.save(np.concatenate(T, 1), out)
