"""한 순간을 새 빠른 그리개(k)와 고친 판(fastfix)으로 그려 걸린 계산과 느린 그림과의 차이를 잰다. python fixcmp.py <장면.py> t <느린 그림이 든 jpg> 줄"""
import sys, os, runpy, time, importlib.util as U; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/ember']
import numpy as np, cv2, bpy, play as P, k26 as K
def mod(n, p): s = U.spec_from_file_location(n, p); m = U.module_from_spec(s); s.loader.exec_module(m); return m
F = dict(k=mod('fast_k', Y + '/k/fast.py'), fix=mod('fast_fix', Y + '/scenes/p12/fastfix/fast.py')); f = os.path.abspath(sys.argv[1]); t = float(sys.argv[2]); slow = None if sys.argv[3] == 'slow' else cv2.imread(sys.argv[3])[int(sys.argv[4]) * 384:(int(sys.argv[4]) + 1) * 384, :576].astype(float); name = os.path.basename(f)[:-3]; sys.argv = [f]
def write(nm, sec, pose, fps=30, deep=None, ev=0., only=None, after=None, **k):
    q = (deep or P.CAM['wide'] * .6) / 1.; near, far = P.CAM['D'] - q, P.CAM['D'] + q; pose(t); bpy.context.view_layer.update(); global slow; pic = lambda L: np.uint8(np.clip(P.picture(dict(L, rgb=after(L['rgb'], t) if after else L['rgb']), near, far, ev), 0, 1)[..., ::-1] * 255 + .5); w2 = lambda a: a[:, :a.shape[1] // 2]
    if slow is None: slow = w2(pic(K.shoot())).astype(float)
    R = [slow.astype(np.uint8)]
    for n, m in F.items():
        m.shoot(); c = time.process_time(); L = m.shoot(); c = time.process_time() - c; im = w2(pic(L)); d = np.abs(im.astype(float) - slow); hp = lambda x: np.abs(x - cv2.GaussianBlur(x, (0, 0), 2)).mean(); print(f'{nm} {t} {n}: 계산 {c:.2f}초, 느린 그림과의 차이 평균 {d.mean():.2f}, 잔무늬 {hp(im.astype(float)):.3f} (느림 {hp(slow):.3f}), 밝기 {im.mean():.2f} (느림 {slow.mean():.2f})', flush=True); R.append(im)
    cv2.imwrite(f'{Y}/look/{name}-fix.jpg', np.concatenate(R, 1), [1, 93]); os._exit(0)
P.write = write; runpy.run_path(f, run_name='__main__')
