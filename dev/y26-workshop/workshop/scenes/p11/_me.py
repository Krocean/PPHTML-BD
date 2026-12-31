import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets']
import k26 as K, people, numpy as np, math, bpy, time
t0 = time.time(); K.start(320, 400, 8, threads=2, world=(.35, .38, .5)); a = people.me(page=11, power=6.); print('11 lantern', a['lantern'], people.lantern_pos(a), 'spot', list(a['spot']), a['height'], round(time.time() - t0, 1)); b = people.me(page=10, power=1.2); b.location = (6, 0, 0); print('10 lantern', b['lantern'], 'spot', list(b['spot']), b['height'], round(time.time() - t0, 1))
K.mesh('g', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], K.plain('g', (.25, .2, .16), .9)); K.light('SUN', (-10, -3, 3), e=5., col=(1, .62, .3), size=2.)
import cv2
I = []
for loc, look, lens, sh in (((0, -7, 1.7), (0, 0, 1.1), 60, 0), ((-3.4, -6, 1.7), (0, 0, 1.1), 60, 0), ((6, -.001, 7.5), (6, 0, 0), 60, 0)):
    K.camera(loc, look, lens=lens); L = K.shoot(); I.append(K.finish(L['rgb'], ev=.0)); print(K.px([a['lantern'], people.lantern_pos(b)])[0].round(), round(time.time() - t0, 1), flush=True)
K.save(np.concatenate(I, 1), Y + '/look/p11-me.jpg')
