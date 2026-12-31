import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, k26 as K, numpy as np, animals as A
P.stage(wide=2.5, at=(0, 0, .80), yaw=-24, pitch=6); p = A.horse(0.); o = K.mesh('horse', p['v'], p['f'], P.clay('h', (1., .42, .16)))
c = p['v'].mean(0); print(p['v'].min(0), p['v'].max(0))
def pose(t): K.move(o, A.horse(t / .5 % 1)['v'] - np.array([c[0], c[1], 0]))
P.write('c00-horse', .5, pose, only=[0, .1, .2] if '--try' in sys.argv else None)
