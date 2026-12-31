import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, numpy as np
m = sys.argv[1]
if m == 'tall':
    P.stage(wide=1.6, at=(0, 0, 1.0), size='tall'); a = A.actor('man', wear='shirt pants', hair='short', top=(.95, .9, .8), bottom=(.25, .4, .8))
    P.write('c00-tall', .3, lambda t: a.act('cheer', t, at=(0, 0, 0), face=0), only=[0, .3, .6, .9])
else:
    P.stage(wide=17.8, at=(0, 0, 1.0), size='band'); C = [A.actor(['man', 'woman'][i % 2], wear='tee shorts', hair=['short', 'ponytail'][i % 2], top=[(.95, .2, .12), (.95, .8, .2), (.3, .6, .95)][i % 3], bottom=(.9, .9, .86)) for i in range(8)]
    P.write('c00-band', .3, lambda t: [a.act('run', t + i * .13, at=(-7 + i * 2., 0, 0), face=90, v=0.) for i, a in enumerate(C)], only=[0, .3], cols=1)
