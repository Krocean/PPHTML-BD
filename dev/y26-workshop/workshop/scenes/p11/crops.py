"""P crops.py 폭 표본 나올곳앞머리 x0,y0,x1,y1 [...] : 한 번 짓고 화면의 여러 조각을 큰 배율로"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p11']
import k26 as K, bpy, numpy as np, time
w = int(sys.argv[1]); spp = int(sys.argv[2]); import p11 as P; t = time.time(); K.start(w, w * 9 // 16, spp, threads=2, **P.START); S = P.build(); P.pose(S, 0.); r = K.SC().render; r.use_border = True; r.use_crop_to_border = False; print('build', round(time.time() - t, 1), flush=True)
for n, b in enumerate(sys.argv[4:]):
    x0, y0, x1, y1 = map(float, b.split(',')); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1280, x1 / 1280, 1 - y1 / 720, 1 - y0 / 720; L = K.shoot(); im = K.finish(P.post(S, L, 0.).astype(np.float32), **P.LOOK); k = w / 1280; f = f'{sys.argv[3]}{n}.png'; K.save(im[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)], f); print(f, round(L['sec'], 1), 's', flush=True)
