import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k']; import film as FL, k26 as K, numpy as np
DUR = 1.0
def a_pose(S, t): S['page'].pose(S, t); K.camera(**FL.fly([(0, dict(loc=(0, -26, 3), look=(0, 0, 6), lens=30)), (DUR, dict(loc=(3, -9, 7), look=(0, 0, 6), lens=30, roll=.5))], t))
SHOTS = {'a': dict(scene='demo2', t=(0, DUR), pose=a_pose)}
if __name__ == '__main__': FL.main(globals())
