"""포옹만 진짜 카메라 각도로 확대해서 본다: python hugview.py [--fresh] [돌림각 ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import p08 as M; K = M.K; import numpy as np, bpy, cv2
z = 3.4; spp = 10; cx, cy = 636, 545; T = [float(a) for a in sys.argv[1:] if a.lstrip('-').replace('.', '').isdigit()] or [None]
if '--fresh' in sys.argv:
    f = os.path.join(M.HERE, 'hug.npz')
    if os.path.exists(f): os.replace(f, f + '.old')
N = 640 if len(T) == 1 else 480; K.start(N, N, spp, threads=2, **M.START); S = {}; K.SC().render.film_transparent = True; M.players(S); M.hug_lights(S); K.camera(tuple(M.CAM), tuple(M.CAM + M.FW), lens=M.LENS * z, shift=((cx - 640) / 1280 * z, (360 - cy) / 1280 * z)); K.SC().camera.data.sensor_fit = 'HORIZONTAL'; out = []
for t in T:
    M.stand_hug(S) if t is None else M.stand_hug(S, t); L = K.shoot(); a = np.clip(L['a'], 0, 1)[..., None]; h = N; y = np.mgrid[0:h, 0:h][0] / h; sk = np.where((y < .52)[..., None], np.array([.85, .47, .17]), np.array([.10, .055, .022])); rgb = L['rgb'] + (1 - a) * sk; out.append(K.finish(rgb.astype(np.float32), **{**M.LOOK, 'vignette': 0}))
K.save(np.hstack(out), '/tmp/claude-0/s/062179889096/scratchpad/y26/look/p08-hug.jpg'); print('ok', T)
