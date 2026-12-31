"""펜이 화면 어디를 지나는지 그림 없이 잰다: 몸통의 양쪽 가장자리와 그림자"""
import sys; sys.path.insert(0, '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p12')
import numpy as np, math, p12 as M
from solve import on
Q = M.Q; f = Q['lens'] / 36 * 1280; F = Q['look'] - Q['loc']; F = F / np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F)
def px(P): D = np.atleast_2d(P) - Q['loc']; z = D @ F; return np.stack([640 + D @ R / z * f, 360 - D @ U / z * f, z], 1)
print('A0', M.A0, 'B0', M.B0, 'loc', Q['loc'], 'lens', Q['lens'], 'px per m at hole', f / np.linalg.norm(Q['loc']))
a, el = math.radians(M.SUN[0]), math.radians(M.SUN[1]); sun = np.array([math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)])
prof = [(.0, .02), (.215, .10), (.345, .50), (.42, .75), (.675, 1.66), (.80, 2.62), (.985, 2.675), (1., 4.), (1., 8.), (1., 14.)]
def show(tip, lean, d):
    at = on(Q, *tip); l0, l1 = map(math.radians, lean); ax = np.array([math.sin(l0) * math.cos(l1), math.sin(l1), math.cos(l0) * math.cos(l1)]); print('tip', tip, 'at', at.round(2), 'r/A', np.hypot(at[0] / M.A0, at[1] / M.B0).round(3), 'lean', lean, 'd', d, 'tilt', round(math.degrees(math.acos(ax[2])), 1))
    for r, z in prof:
        c = at + ax * z * d; s = c - Q['loc']; n = np.cross(s, ax); n /= np.linalg.norm(n); e = px(np.stack([c - n * r * d / 2, c + n * r * d / 2, c])); sh = c - sun * c[2] / sun[2]; q = px(sh)[0]
        print('  z%5.2f  edges (%5.0f,%5.0f) (%5.0f,%5.0f)  shadow (%5.0f,%5.0f)' % (z, e[0, 0], e[0, 1], e[1, 0], e[1, 1], q[0], q[1]))
for a in sys.argv[1:]: v = list(map(float, a.split(','))); show((v[0], v[1]), (v[2], v[3]), v[4])
