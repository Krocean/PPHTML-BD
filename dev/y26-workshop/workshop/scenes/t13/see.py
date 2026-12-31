"""이어 붙인 장(fr/*.npz)을 그대로 늘어놓는다. python see.py <영화 폴더> <장면> <장면 모듈> 첫장,끝장 칸 out.jpg [x0,y0,x1,y1 (0..1)] [fps]"""
import sys, os, importlib; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes/p12', '/scenes/p13', '/scenes/t13')]
import numpy as np, cv2, k26 as K, tween as T
d, shot, mod, (a, b), C, out = sys.argv[1], sys.argv[2], importlib.import_module(sys.argv[3]), [int(x) for x in sys.argv[4].split(',')], int(sys.argv[5]), sys.argv[6]; box = [float(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else [0, 0, 1, 1]; fps = float(sys.argv[8]) if len(sys.argv) > 8 else 60.; R = []
for f in range(a, b + 1):
    p = f'{d}/fr/{shot}-{f:05d}.npz'
    if not os.path.exists(p): continue
    q = np.load(p); im = T.fxaa(K.finish(q['rgb'].astype(np.float32), **getattr(mod, 'LOOK', {}))); im = (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8); h, w = im.shape[:2]; im = im[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)].copy(); cv2.putText(im, f'{f} {f / fps:.3f}', (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); R.append(im)
R += [np.zeros_like(R[0])] * (-len(R) % C); cv2.imwrite(out, np.concatenate([np.concatenate(R[i:i + C], 1) for i in range(0, len(R), C)]), [1, 90]); print(out, len(R))
