"""12→13 뛰어든다: '나'의 어깨를 스쳐 까만 동그라미로 떨어진다. 두꺼운 종이 벽이 지나가고 우주. 보이저 곁을 지나고, 별이 선으로 늘어나다 스르르 멎으면, 별 하나만 남는다"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p12', 'scenes/p13')]
import film as FL, k26 as K, numpy as np
from star13 import star
DUR = 2.4
CUES = [(.04, 'rush', .45), (.48, 'rush', .8), (.92, 'dive', 1.), (1.0, 'hit', .35), (1.50, 'shimmer', .6), (1.66, 'rush', .5)]
T1 = 1.06                                                                # 종이 벽을 다 지난 순간
U = np.array([-.0376, .7397, -.6719]); U /= np.linalg.norm(U)                       # 은하수의 한가운데 (p12 의 T.CORE)
WAY = [(0., (-.0410, -12.3399, 7.2154)), (.24, (-1.05, -10.75, 5.15)), (.50, (-2.72, -7.72, 2.06)), (.74, (-1.66, -4.75, 1.30)), (.92, (-.52, -2.05, -.05)), (T1, (-.06, .70, -2.55))]
HOLE = np.array([0., .3, -1.2])
_c = {}
def _spline():
    if 's' not in _c:
        from scipy.interpolate import CubicHermiteSpline
        X = np.array([k[0] for k in WAY]); V = np.array([k[1] for k in WAY]); D = np.zeros_like(V)
        for i in range(1, len(X) - 1): a, b = (V[i] - V[i - 1]) / (X[i] - X[i - 1]), (V[i + 1] - V[i]) / (X[i + 1] - X[i]); D[i] = (a * (X[i + 1] - X[i]) + b * (X[i] - X[i - 1])) / (X[i + 1] - X[i - 1])
        D[-1] = U * V0; _c['s'] = CubicHermiteSpline(X, V, D)
    return _c['s']
V0 = 27.; KS = 8.6; S0 = V0 / KS                                               # 벽을 지날 때의 빠르기(m/s), 그 뒤 1초에 e^KS 배씩 멀어진다
def rate(t): return KS * (1 - FL.ease(t, 1.38, 2.02, 1.6))
def far(t):
    """구멍을 지난 뒤 간 거리(m)"""
    q = np.linspace(T1, max(t, T1), 60); r = np.array([rate(x) for x in q]); return S0 * (math.exp(np.trapezoid(r, q)) - 1)
def where(t): s = _spline(); return s(max(t, 0.)) if t < T1 else s(T1) + U * far(min(t, DUR))
TA, NEXT = 1.34, [(1.43, 88.), (1.51, 58.), (1.59, 40.), (1.66, 25.), (1.71, 10.), (1.76, -14.)]    # 우리보다 몇 m 앞에 있나
def _ahead():
    if 'a' not in _c:
        from scipy.interpolate import CubicHermiteSpline
        h = .002; X = np.array([TA] + [k[0] for k in NEXT]); V = np.array([_c['a0'] - far(TA)] + [k[1] for k in NEXT]); q = np.diff(V) / np.diff(X); D = np.r_[-(far(TA + h) - far(TA - h)) / (2 * h), 2 / (1 / q[:-1] + 1 / q[1:]), q[-1] * 1.2]; _c['a'] = CubicHermiteSpline(X, V, D)
    return _c['a']
def craft(c0, t):
    """탐사선의 자리. 12장의 제자리에 떠 있다가, 우리가 따라잡을 즈음 0.3초쯤 나란히 날고, 오른쪽 어깨 위로 지나간다. 지나간 뒤에는 그 자리에 선다"""
    e = c0 - where(T1); _c['a0'] = a0 = float(e @ U); side = e - U * a0
    if t <= TA: return c0
    q = min(t, NEXT[-1][0]); return where(T1) + U * (float(_ahead()(q)) + far(q)) + side * (1 - .48 * FL.ease(t, TA, 1.60, 1.5))
def slerp(a, b, u): a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); w = math.acos(np.clip(a @ b, -1, 1)); return a if w < 1e-6 else (math.sin((1 - u) * w) * a + math.sin(u * w) * b) / math.sin(w)
def cam(S, t):
    p = where(t); C = S['page'].Q; d0 = C['look'] - C['loc']; d = slerp(d0, HOLE - where(min(t, .80)), FL.ease(t, -.06, .56, 1.8)); d = slerp(d, U, FL.ease(t, .52, 1.10, 1.9)); lens = 18. - 3.2 * math.exp(-((t - 1.12) / .42) ** 2) * FL.ease(t, 0, .5); return dict(loc=tuple(p), look=tuple(p + d * 10.), lens=lens, roll=-.42 * FL.ease(t, .25, 1.9, 1.7))
def pose(S, t): S['page'].pose(S, t); S.setdefault('c0', np.array(S['voyager'].location)); S['voyager'].location = craft(S['c0'], t); K.camera(**(cam(S, t) if t > 1e-6 else dict(loc=tuple(S['page'].Q['loc']), look=tuple(S['page'].Q['look']), lens=S['page'].Q['lens'])), clip=(.04, 20000))
def post(S, L, t):
    v = (where(t + .004) - where(t - .004)) / .008 if t > .3 else np.zeros(3); sh = .052 * FL.ease(t, .9, 1.35, 2.) * (1 - FL.ease(t, 1.45, 1.98, 1.4)) + .010 * FL.ease(t, .3, .6); fade = 1 - FL.ease(t, 1.50, 2.0, 1.5)
    rgb = S['page'].post(S, L, t, clock=float(1 - FL.ease(t, 0, .45)), way=(1 - FL.ease(t, 1.18, 1.85, 1.5)), star=fade * (1 + 1.6 * math.exp(-((t - 1.3) / .22) ** 2)), fly=v * sh); return star(rgb, FL.ease(t, 1.15, 1.75, 1.6))
SHOTS = {'dive': dict(scene='p12', t=(0, 85 / 60), pose=pose, post=post, key=24),
         'pass': dict(scene='p12', t=(85 / 60, 106 / 60), pose=pose, post=post, key=60, steady=False, blur=.42),              # 탐사선 곁을 지나는 동안은 잇지 않고 한 장씩 진짜로 그린다(시작이 60fps 장에 딱 맞아야 한다)
         'still': dict(scene='p12', t=(106 / 60, DUR), pose=pose, post=post, key=24)}
if __name__ == '__main__': FL.main(globals())
