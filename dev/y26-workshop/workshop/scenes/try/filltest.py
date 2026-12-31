"""빈 곳 메우기 견주기: 남겨 둔 열쇠로 사이 장을 만들고 안개까지 입혀 옛것과 새것을 나란히.  P filltest.py f1,f2 [x,y]"""
import sys, time, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y+'/k', Y+'/assets', Y+'/scenes']
import tween as T, k26 as K, importlib.util as U
sys.path.insert(0, Y + '/scenes/try'); import told
D = Y + '/film/keep/i01-1600-8-60/keys'; kr, t0, fps = 20., 1., 60.; R = []; X, Yy = map(int, (sys.argv[2] if len(sys.argv) > 2 else '800,100').split(','))
def load(i, M): d = {k: v.astype(np.float32) for k, v in np.load(f'{D}/b-{i:04d}.npz').items()}; s = time.time(); d['m'] = M._edge(d['z'], d['m'], .03); print('edge', f'{time.time() - s:.2f}s'); return d
haze = lambda r: r['rgb'] * np.exp(-np.minimum(r['z'], 1e5) / 420.)[..., None] + np.array((.020, .0085, .0030), np.float32) * (1 - np.exp(-np.minimum(r['z'], 1e5) / 420.))[..., None]
for f in map(int, sys.argv[1].split(',')):
    x = (f / fps - t0) * kr; i = int(x + 1e-6); u = x - i; P = []
    for M in (told, T):
        A, B = load(i, M), load(i + 1, M); s = time.time(); r = M.between(A, B, u); e = time.time() - s; m = (r['m'][..., :2] + r['m'][..., 2:]) * .5 * kr / fps; c = T.smear(haze(r), m, .5, z=r['z']); P.append((np.clip(K.finish(c.astype(np.float32)), 0, 1)[..., ::-1] * 255).astype(np.uint8)[Yy:Yy + 560, X:X + 800]); print(f, M.__name__, f'{e:.2f}s', 'z>9e4:', int((r['z'] > 9e4).sum()), flush=True)
    R.append(np.hstack(P))
cv2.imwrite(Y + '/look/fill.jpg', np.vstack(R), [1, 92])
