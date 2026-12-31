import sys, glob, os; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/scenes/t11', Y + '/scenes/p11']
import numpy as np, cv2, k26 as K
LOOK = dict(ev=-.15, bloom=.06, thresh=1.6, vignette=.18, sat=1.20); d, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); C = []
for f in sorted(glob.glob(d + '/fr/*.npz')):
    i = int(os.path.basename(f)[-9:-4])
    if a <= i <= b: v = K.finish(np.load(f)['rgb'].astype(np.float32), **LOOK); v = (np.clip(v, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(v, f'{i / 30:.3f}', (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); C.append(v)
C += [np.zeros_like(C[0])] * (-len(C) % 4); cv2.imwrite(out, np.concatenate([np.concatenate(C[i:i + 4], 1) for i in range(0, len(C), 4)]), [1, 90]); print(len(C), out)
