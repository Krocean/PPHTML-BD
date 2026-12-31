"""불씨 장면 몇 순간을 크게: python zoom.py c11-ham 0,1.93 2.5 [x0,y0,x1,y1 (0..1)]  -> look/zoom-c11-ham.jpg (빠른 그리개)"""
import sys, importlib.util, numpy as np, cv2
sys.path[:0] = ['.', '/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']; n = sys.argv[1]; ts = [float(x) for x in sys.argv[2].split(',')]; k = float(sys.argv[3]); box = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else (0, 0, 1, 1); sys.argv = [n]
sp = importlib.util.spec_from_file_location('scn', n + '.py'); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g); import play as P, k26 as K, bpy, fast
r = K.SC().render; w, h = [round(v / 1.5 * k) for v in (r.resolution_x, r.resolution_y)]; r.resolution_x, r.resolution_y = w, h; q = P.CAM['wide'] * .6; out = []
for t in ts: g.pose(t); bpy.context.view_layer.update(); L = fast.shoot(); im = np.uint8(np.clip(P.picture(L, P.CAM['D'] - q, P.CAM['D'] + q), 0, 1)[..., ::-1] * 255 + .5)[:, :w]; im = np.ascontiguousarray(im[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)]); cv2.putText(im, f'{t:.2f}', (8, 24), 0, .7, (200, 200, 200), 2); out.append(im)
cv2.imwrite(f'/tmp/claude-0/s/062179889096/scratchpad/y26/look/zoom-{n}.jpg', np.hstack(out), [1, 92])
