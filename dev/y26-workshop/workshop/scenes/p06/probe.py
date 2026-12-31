"""잘라서 가까이 보기: probe.py p06 x0 y0 x1 y1 배율 표본 out.jpg [t] (화면 px 1280x720 기준)"""
import sys, os, importlib, time; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; n = sys.argv[1]; sys.path[:0] = [Y + '/scenes/' + n, Y + '/k', Y + '/assets']
import k26 as K, bpy, numpy as np
x0, y0, x1, y1 = map(int, sys.argv[2:6]); s = float(sys.argv[6]); spp = int(sys.argv[7]); out = sys.argv[8]; t = float(sys.argv[9]) if len(sys.argv) > 9 else 0.
P = importlib.import_module(n); t0 = time.time(); K.start(round(1280 * s), round(720 * s), spp, threads=int(os.environ.get('TH', 2)), **P.START); S = P.build(); P.pose(S, t); r = K.SC().render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720; t1 = time.time(); L = K.shoot(); k = dict(P.LOOK); k['vignette'] = 0; (lambda q: K.save(K.finish(q, **k), out))(L['rgb']); print(n, 'build %.1f render %.1f' % (t1 - t0, L['sec']), L['rgb'].shape)
