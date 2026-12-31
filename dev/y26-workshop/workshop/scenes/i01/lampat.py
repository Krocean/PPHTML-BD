import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p01']
import k26 as K, p01 as P, people, numpy as np
try: K.start(320, 180, 1)
except Exception as e: print('start', e)
o = people.me('lookup', lantern=True); o.location = P.ME; K.camera(**P.CAM); L = np.array(people.lantern_pos(o)); print('LANTERN', L.round(4).tolist(), 'px', K.px(L[None]), 'CX0', P.CX0)
