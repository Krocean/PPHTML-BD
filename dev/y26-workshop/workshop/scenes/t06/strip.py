"""strip.py <초 a> <초 b> [칸] [fps] [폴더] : 이어 놓은 장(fr)을 t06.mix 로 겹쳐 시간 순서로 늘어놓는다 → look/t06-strip.jpg"""
import sys, os, glob; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/scenes/t06']
import numpy as np, cv2, k26 as K, t06 as X, film as FL, tween as T_
a, b = float(sys.argv[1]), float(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 5; fps = float(sys.argv[4]) if len(sys.argv) > 4 else 15; D = f'{Y}/film/' + (sys.argv[5] if len(sys.argv) > 5 else f't06-480-6-{int(fps)}') + '/fr'; LK = FL._looks(vars(X)); C = []
for k in range(int(np.ceil(a * fps - 1e-6)), int(b * fps + 1e-6) + 1):
    t = k / fps; G = {}
    for s in X.SHOTS:
        f = f'{D}/{s}-{k:05d}.npz'
        if os.path.exists(f): d = np.load(f); G[s] = dict(rgb=d['rgb'].astype(np.float32), a=d['a'].astype(np.float32) / 255)
    try: im = T_.fxaa(K.finish(X.mix(t, G), **X.look(t, LK)))
    except Exception as e: print(k, round(t, 3), list(G), type(e).__name__, e); continue
    q = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1].copy(); cv2.putText(q, f'{t:.3f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(q)
C += [np.zeros_like(C[0])] * (-len(C) % n); cv2.imwrite(Y + '/look/t06-strip.jpg', np.vstack([np.hstack(C[i:i + n]) for i in range(0, len(C), n)]), [1, 90]); print(len(C), '장')
