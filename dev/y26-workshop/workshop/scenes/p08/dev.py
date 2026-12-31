"""손질용: 한 번 그린 빛(npz)을 두고 후처리만 여러 번. python dev.py render W SPP / post [out] / crop x0 y0 x1 y1"""
import sys, os, time, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); mod = sys.argv[1]
if mod == 'p09': sys.path.insert(0, os.path.join(HERE, '../p09'))
import importlib, numpy as np, cv2; M = importlib.import_module(mod); K = M.K; import bpy
cmd = sys.argv[2]; W = int(sys.argv[3]); f = f'/dev/shm/{mod}-L{W}.npz'; pk = f'/dev/shm/{mod}-S.pkl'; h = W * 9 // 16
out = f'/tmp/claude-0/s/062179889096/scratchpad/y26/look/{mod}-dev.jpg'
if cmd == 'render':
    t = time.time(); K.start(W, h, int(sys.argv[4]), threads=2, **M.START); S = M.build(); print('build', round(time.time() - t, 1)); M.pose(S, 0.); bpy.context.view_layer.update(); print('lantern px', K.px(np.array(M.people.lantern_pos(S['me'])))[0].round(1), 'rim', [round(float(v), 2) for v in K.circle_fit(K.px(M.rim(S))[0])]); L = K.shoot(); print('render', round(L['sec'], 1)); np.savez(f, rgb=L['rgb'].astype(np.float16), z=L['z'], a=L['a']); pickle.dump({k: v for k, v in S.items() if isinstance(v, (np.ndarray, float, int, dict))}, open(pk, 'wb'))
else:
    K.start(W, h, 1, **M.START); S = {**dict(unfurl=1., twist=0., skyk=1.), **pickle.load(open(pk, 'rb'))}; e = lambda n: M.people._empty(n)
    for k in ('hug', 'me'): S[k] = e(k)
    if hasattr(M, 'FEET'): S['feet'] = M.FEET()
    if hasattr(M, 'confetti'): M.confetti(S); M.grass(S); S['streak'] = M.streaks()
    M.pose(S, 0.); bpy.context.view_layer.update(); z = np.load(f); L = dict(rgb=z['rgb'].astype(np.float32), z=z['z'], a=z['a'])
t = time.time(); rgb = M.post(S, L, 0.); print('post', round(time.time() - t, 1)); img = K.finish(rgb.astype(np.float32), **M.LOOK); lum = img @ np.array([.2126, .7152, .0722]); k = W / 1280
for q in M.QUIET: x0, y0, x1, y1 = [int(v * k) for v in q]; r = lum[y0:y1, x0:x1]; print('quiet', q, 'mean %.3f p95 %.3f texture %.4f' % (r.mean(), np.percentile(r, 95), np.abs(r - K.blur(r, 3 * k * 2)).mean()))
if 'crop' in sys.argv: i = sys.argv.index('crop'); x0, y0, x1, y1 = [int(int(v) * k) for v in sys.argv[i + 1:i + 5]]; c = img[y0:y1, x0:x1]; s = max(1, 1100 // max(c.shape[1], 1)); img = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); out = out.replace('.jpg', '-crop.jpg')
K.save(img, out, 93); print(out)
