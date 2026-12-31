"""불씨 장면의 몇 순간을 빠른 그리개로만 그려 크게 본다. python fastone.py <장면.py> t1,t2 [x0,y0,x1,y1 배율] [--set a=b] -> look/<이름>-fast.jpg"""
import sys, os, runpy; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/ember']
os.environ.get('FASTDIR') and sys.path.insert(0, os.environ['FASTDIR'])
import numpy as np, cv2, bpy, play as P, k26 as K, fast as F
f = os.path.abspath(sys.argv[1]); name = os.path.basename(f)[:-3]; ts = [float(x) for x in sys.argv[2].split(',')]; box = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; Z = int(sys.argv[4]) if len(sys.argv) > 4 else 1; sys.argv = [f]; R = []
def write(nm, sec, pose, fps=30, deep=None, ev=0., only=None, after=None, **k):
    q = (deep or P.CAM['wide'] * .6) / 1.; near, far = P.CAM['D'] - q, P.CAM['D'] + q
    for t in ts:
        pose(t); bpy.context.view_layer.update(); L = F.shoot(); L['rgb'] = after(L['rgb'], t) if after else L['rgb']; im = np.uint8(np.clip(P.picture(L, near, far, ev), 0, 1)[..., ::-1] * 255 + .5); im = im[:, :im.shape[1] // 2]
        if box: im = cv2.resize(im[box[1]:box[3], box[0]:box[2]], None, fx=Z, fy=Z, interpolation=cv2.INTER_NEAREST)
        R.append(im.copy())
    cv2.imwrite(f'{Y}/look/{name}-fast.jpg', np.concatenate(R, 1), [1, 93]); print(f'look/{name}-fast.jpg', flush=True); os._exit(0)
P.write = write
runpy.run_path(f, run_name='__main__')
