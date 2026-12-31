"""t02 의 부딪히는 순간: 그려 둔 사이 그림(film/t02leap/fr)에 mix 와 색을 입혀 한 장에 모은다(다시 그리지 않는다)"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/t02', Y + '/scenes/p01', Y + '/scenes/p02']
import numpy as np, cv2, os, film as FL, k26 as K, tween as T, t02
g = vars(t02); LK = FL._looks(g); ta, tb = t02.LOOKT; C = []; D = Y + '/film/t02leap/fr/'
for f in range(61, 77):
    t = f / 60; G = {}
    for n in ('out', 'leap', 'hit', 'in'):
        p = f'{D}{n}-{f:05d}.npz'
        if os.path.exists(p): d = np.load(p); G[n] = dict(rgb=d['rgb'].astype(np.float32), a=d['a'].astype(np.float32) / 255)
    if not G: continue
    L = t02.mix(t, G); u = FL.ease(t, ta, tb, 2.); im = T.fxaa(K.finish(L.astype(np.float32), **FL.blend(LK['out'], LK['in'], u))); b = (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(b, f'{t:.3f} {" ".join(G)}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(b)
C += [np.zeros_like(C[0])] * (-len(C) % 4); cv2.imwrite(Y + '/look/t02-leap.jpg', np.vstack([np.hstack(C[i:i + 4]) for i in range(0, len(C), 4)]), [1, 90]); print(len(C))
