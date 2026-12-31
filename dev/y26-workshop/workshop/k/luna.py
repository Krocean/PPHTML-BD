"""강강술래 고리 안의 땅에 보름달의 무늬를 비춘다: 다 그린 빛(film/p10-light.npz) 위의 시험.  P k/luna.py out.jpg"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0] = [Y + 'scenes/p10', Y + 'scenes/p05', Y + 'scenes', Y + 'k', Y + 'assets', Y + 'tools']
import numpy as np, cv2, bpy, time, k26 as K, p10 as M
t0 = time.time(); im = cv2.imread(Y + 'scenes/p05/moon-color.jpg'); print('map', im.shape); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
n = 768; y, x = np.mgrid[0:n, 0:n].astype(np.float32); u = (x + .5) / n * 2 - 1; v = 1 - (y + .5) / n * 2; r2 = u * u + v * v; w = np.sqrt(np.maximum(1 - r2, 0)); lon = np.arctan2(u, np.maximum(w, 1e-4)); lat = np.arcsin(np.clip(v, -1, 1)); H, W = g.shape
a = cv2.remap(cv2.GaussianBlur(g, (0, 0), W / 1400), ((lon / (2 * np.pi) + .5) * W).astype(np.float32), ((.5 - lat / np.pi) * H).astype(np.float32), cv2.INTER_AREA if False else cv2.INTER_LINEAR); a[r2 > 1] = np.median(a[r2 < .9]); a = a / a[r2 < .95].mean(); print('albedo', np.percentile(a[r2 < .95], [2, 25, 50, 75, 98]).round(2)); np.save(Y + 'scenes/p10/luna.npy', a.astype(np.float32)); cv2.imwrite('/dev/shm/luna.png', (a / 1.8 * 255).clip(0, 255).astype(np.uint8))
K.start(1280, 720, 1, threads=2, **M.START); S = M.build(); S['page'] = M; M.pose(S, 0.); bpy.context.view_layer.update(); print('build', round(time.time() - t0, 1))
z = np.load(Y + 'film/p10-light.npz'); L = {'rgb': cv2.resize(np.minimum(z['rgb'], 6e4).astype(np.float32), (1280, 720), interpolation=cv2.INTER_AREA), 'z': z['z'][::2, ::2], 'a': z['a'][::2, ::2], 'sec': 0.}
V = [('final', {}), ('bigger 7.3', dict(size=7.3)), ('gain 1.4', dict(gain=1.4)), ('deep 1.3', dict(deep=1.3))]; O = []; base = dict(M.LUNA)
for n_, k in V:
    M.LUNA.clear(); M.LUNA.update(base); M.LUNA.update(k); im = K.finish(M.post(S, dict(L), 0.).astype(np.float32), **M.LOOK); im = (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(im, n_, (12, 30), 0, .9, (255, 255, 255), 2); O.append(im); print(n_, round(time.time() - t0, 1), flush=True)
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate(O[i:i + 2], 1) for i in range(0, len(O), 2)]), [1, 90])
