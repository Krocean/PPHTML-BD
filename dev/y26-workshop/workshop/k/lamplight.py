"""lamplight: 여는 영화의 끝(scenes/i01/regrade.py 의 lamp)이 옮겨 오는 1장의 등. film/p01-light.npz 와 film/p01-light.old.npz 가 없을 때, 등과 바닥에 비친 등의 둘레만 판의 크기(2560)로 그려 만든다(나머지는 검다).
    P k/lamplight.py [--spp 96]"""
import os, sys, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + q for q in ('/k', '/assets', '/scenes', '/scenes/p01', '/scenes/i01')]
import numpy as np, bpy, k26 as K, p01 as P, regrade as G
W, H = 2560, 1440; t0 = time.time(); K.start(W, H, int(sys.argv[sys.argv.index('--spp') + 1]) if '--spp' in sys.argv else 96, threads=2, **getattr(P, 'START', {})); S = P.build(); r = K.SC().render; r.use_persistent_data = True; r.use_border = r.use_crop_to_border = True; n = len(G.CAM) - 1; print('지었다', round(time.time() - t0), flush=True)
for name, state in (('', P.REST), ('.old', P.OLD)):
    f = f'{Y}/film/p01-light{name}.npz'
    if os.path.exists(f): print('이미 있다', f); continue
    P.RUN.clear(); P.RUN.update(state); S['F'].burn(heat=P.RUN['heat'], eye=P.RUN['eye'], pupil=P.RUN['pupil']); P.pose(S, 0.); bpy.context.view_layer.update(); X = np.zeros((H, W, 3), np.float16)
    for z, mx, my in ((-1, 84, 112), (1, 60, 60)):
        x, y, s = G.px(G.LAMP * np.array([1, 1, z]), n, W); x0, x1, y0, y1 = int(x) - mx, int(x) + mx, int(y) - my, int(y) + my; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + .1) / W, (x1 + .1) / W, 1 - (y1 - .1) / H, 1 - (y0 - .1) / H; L = K.shoot(); assert L['rgb'].shape[:2] == (y1 - y0, x1 - x0), L['rgb'].shape
        X[y0:y1, x0:x1] = np.minimum(L['rgb'], 6e4); print(name or '.new', z, (round(x), round(y)), round(L['sec'], 1), 's', flush=True)
    np.savez(f, rgb=X)
