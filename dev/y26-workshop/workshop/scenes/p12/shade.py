"""서 있는 '나'의 그림자가 화면 어디에 떨어지는지: python shade.py x,y [x,y ...] (발 자리 px)"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12')]
import p12 as P, numpy as np
def px(p): c = P.Q; f = c['look'] - c['loc']; f = f / np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); q = np.asarray(p, float) - c['loc']; z = q @ f; F = 18 / 36 * 1280; return 640 + q @ r / z * F, 360 - q @ u / z * F
a, el = math.radians(P.SUN[0]), math.radians(P.SUN[1]); s = np.array([math.sin(a), math.cos(a)])
for w in sys.argv[1:]:
    b = P.at(tuple(map(float, w.split(',')))); print(w, 'world', b.round(2), end='  ')
    for n, h in (('무릎', .5), ('손', 1.2), ('손끝', 1.4), ('머리', 1.62)): q = b.copy(); q[:2] -= s * h / math.tan(el); q[2] = 0; print(n, '(%d,%d)' % px(q), end='  ')
    print('머리 꼭대기 px (%d,%d)' % px(b + [0, 0, 1.65]))
