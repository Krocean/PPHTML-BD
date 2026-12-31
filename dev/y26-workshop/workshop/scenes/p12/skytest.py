import sys, numpy as np, cv2, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p12 as P, k26 as K
K.start(1280, 720, 1); P.pose(None); y, x = np.mgrid[0:720, 0:1280].astype(np.float32); r = np.hypot(x - 850, y - 396); Z = np.where(r < 182, 1e5, 10.).astype(np.float32); L = np.full((720, 1280, 3), .5, np.float32); L[r < 200] = .002
L = P.space(L, Z, (Z < 1e4).astype(np.float32)); img = K.finish(L, **{**P.LOOK, 'vignette': 0}); K.save(img[186:606, 640:1060], sys.argv[1])
