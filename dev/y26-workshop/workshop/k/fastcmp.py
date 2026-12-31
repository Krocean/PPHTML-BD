"""fastcmp: 불씨 그림 한 순간을 느린 그리개와 빠른 그리개로 그려 나란히 둔다.  P k/fastcmp.py scenes/ember/c09-sun.py 1.2 2.4   -> look/fast-c09-sun.jpg (왼쪽 느림, 오른쪽 빠름)
못 그리는 것이 있으면 까닭을 적고 끝난다."""
import sys, os, time, runpy; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/ember']
import numpy as np, cv2, bpy, play as P, k26 as K, fast as F
f = os.path.abspath(sys.argv[1]); name = os.path.basename(f)[:-3]; ts = [float(x) for x in sys.argv[2:] if x.replace('.', '').isdigit()]; extra = [x for x in sys.argv[2:] if not x.replace('.', '').isdigit()]; sys.argv = [f, *extra]; sys.path.insert(0, os.path.dirname(f)); rows = []
def write(nm, sec, pose, fps=30, deep=None, ev=0., only=None, after=None, **k):
    q = (deep or P.CAM['wide'] * .6) / 1.; near, far = P.CAM['D'] - q, P.CAM['D'] + q
    for t in ts:
        r = []
        for w, go in (('slow', K.shoot), ('fast', F.shoot)):
            pose(t); bpy.context.view_layer.update(); c = time.process_time(); L = go(); c = time.process_time() - c; L['rgb'] = after(L['rgb'], t) if after else L['rgb']; im = np.uint8(np.clip(P.picture(L, near, far, ev), 0, 1)[..., ::-1] * 255 + .5); im = im[:, :im.shape[1] // 2]; r.append(im); print(f'{nm} {t:.2f} {w}: 계산 {c:.1f}초, 밝기 평균 {im.mean():.2f}', flush=True)
        rows.append(np.concatenate(r, 1))
    cv2.imwrite(f'{Y}/look/fast-{nm}.jpg', np.concatenate(rows, 0), [1, 90]); print(f'look/fast-{nm}.jpg', flush=True); os._exit(0)
P.write = write
runpy.run_path(f, run_name='__main__')
