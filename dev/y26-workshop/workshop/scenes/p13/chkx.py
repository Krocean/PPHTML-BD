import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import importlib, numpy as np; X = importlib.import_module('x13-turn'); M = X.M
for t in np.r_[np.arange(0, 4.21, .2), X.TX]:
    c = X.cam(t); l = np.array(c['loc']) - M.AT; k = np.array(c['look']) - np.array(c['loc']); k /= np.linalg.norm(k); e = X.cam(t + .02); v = np.linalg.norm(np.array(e['loc']) - np.array(c['loc'])) / .02
    print(f"t {t:.2f} loc", np.round(l, 3), 'dir', np.round(k, 2), f"lens {c['lens']:.1f} shift {c['shift'][0]:+.3f} {c['shift'][1]:+.3f} speed {v:.3f} ang {math.degrees(X.angle(t)):.1f} grow {X.grow(t):.3f}")
