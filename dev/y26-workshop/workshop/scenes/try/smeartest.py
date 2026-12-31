"""옛 흐림과 새 흐림: 남겨 둔 열쇠 그림으로 (빛 덧그림 없이) 사이 장 몇을 만들어 견준다.  P smeartest.py f1,f2,…  (60fps 장 번호)"""
import sys, time, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y+'/k', Y+'/assets', Y+'/scenes']
import tween as T, k26 as K, importlib.util as U
q = U.spec_from_file_location('told', Y + '/k/tween.prev.py'); told = U.module_from_spec(q); q.loader.exec_module(told)
D = Y + '/film/keep/i01-1600-8-60/keys'; kr, t0, fps = 20., 1., 60.; R = []
def load(i): d = {k: v.astype(np.float32) for k, v in np.load(f'{D}/b-{i:04d}.npz').items()}; d['m'] = T._edge(d['z'], d['m'], .03); return d
for f in map(int, sys.argv[1].split(',')):
    x = (f / fps - t0) * kr; i = int(x + 1e-6); u = x - i; r = load(i) if u < 1e-4 else T.between(load(i), load(i + 1), u); m = (r['m'][..., :2] + r['m'][..., 2:]) * .5 * kr / fps; al = np.ones(r['z'].shape, np.float32)
    a, _ = told.smear(r['rgb'], m, .5, a=al); T.smear(r['rgb'], m, .5, a=al, z=r['z']); s = time.time(); b, _ = T.smear(r['rgb'], m, .5, a=al, z=r['z']); print(f, f'u={u:.2f}', 'px/장 98%', round(float(np.percentile(np.hypot(m[..., 0], m[..., 1]), 98)), 1), f'{time.time() - s:.2f}s', flush=True)
    R.append(np.hstack([(np.clip(K.finish(c.astype(np.float32)), 0, 1)[..., ::-1] * 255).astype(np.uint8)[0:600, 700:1600] for c in (a, b)]))
cv2.imwrite(Y + '/look/smear.jpg', np.vstack(R), [1, 92])
