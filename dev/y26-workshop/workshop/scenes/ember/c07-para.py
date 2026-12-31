"""6월 '난 파라파라나 춰야겠다': 낚시하는 친구 옆에서 갸루가 난데없이 파라파라. 1.2 친구도 낚싯대를 놓고 같이 춘다"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from kit67 import *; from gyaru import Gyaru
DUR = 2.4; CUES = [(.34, 'beat'), (.60, 'beat'), (.86, 'beat'), (1.12, 'beat'), (1.20, 'drop'), (1.38, 'beat'), (1.64, 'beat'), (1.90, 'beat'), (2.12, 'hit')]
P.stage(wide=3.5, at=(.06, 0, .97), pitch=5, lens=44, size='wide', key=1.6, fill=2.); g = Gyaru(); b = A.actor('woman', h=1.60, wear='jumper pants', hair='bun', skin=(1., .62, .42), top=(.30, .95, .42), bottom=(.62, .50, .36), hair_col=(.36, .20, .12), shoes=(1., .5, .1), glow=.10, name='pal')
W1, W2 = waves('sea1', 1.6, .10, .17, 3.4, (.05, .26, .62)), waves('sea2', 2.4, .34, .16, 3.0, (.04, .18, .46)); ROD = Lines('rod', 1, 24, P.clay('rod', (1., .72, .18), .4, .35), r=.02, k=8); LN = Lines('line', 1, 24, P.clay('ln', (.9, .95, 1.), .5, .55), r=.008, k=4)
S = lambda r, l, **k: dict(arm_r=r, arm_l=l, **k); RT = S((4, 92, 4, 0), (90, -58, 6, 0), hip=(.045, 0, -.03), lean=(0, -9), head=(-4, 8, -26), twist=-8); LT = S((90, -58, 6, 0), (4, 92, 4, 0), hip=(-.045, 0, -.03), lean=(0, 9), head=(-4, -8, 26), twist=8); CR = S((62, 4, 128, 46), (62, 4, 128, 46), hip=(0, 0, -.055), lean=(3, 0), head=(6, 0, 0), twist=0); UP = S((166, 26, 10, 0), (166, 26, 10, 0), hip=(.03, 0, 0), lean=(-5, -6), head=(-12, 8, 0), twist=0); DR = S((150, 62, 4, 0), (20, 74, 6, 0), hip=(.05, 0, -.02), lean=(-2, -10), head=(-6, 10, -14), twist=-6)
SEQ = [(.34, RT), (.60, LT), (.86, CR), (1.12, UP), (1.38, RT), (1.64, LT), (1.90, CR), (2.12, DR)]
def beat(t, first, idle):
    """박자마다 착, 착: .09초 만에 다음 꼴로 가서 멈춘다"""
    q = [(a, d) for a, d in SEQ if a >= first - 1e-6]; prev = idle
    for a, d in q:
        if t < a: break
        prev = mixq(prev, d, back((t - a) / .12, 1.3)); r = t - a
    s = [a for a, _ in q if a <= t]; r = t - s[-1] if s else 9.; prev = dict(prev); h = prev.get('hip', (0, 0, 0)); prev['hip'] = (h[0], h[1], h[2] - .022 * math.exp(-r / .07) * math.sin(r * 30)); return prev
def rodpts(p, d, bend): u = np.linspace(0, 1, 24)[:, None]; return p + d * u * 1.45 + np.array([0, 0, -1.]) * bend * u ** 2.4
def pose(t):
    idle = dict(arm_r=(3, 12, 20, 12), hip=(-.03, 0, 0), lean=(0, 5), head=(0, -6, 0), in_l='p', to_l=(-.112, .012, .055, 1.), el_l=(-.95, -.35, -.1), grip_l='fist'); d = beat(t, 0, idle)
    if t > .34: k = E(t, .34, .42); d['to_l'] = (*d.get('to_l', (0, 0, 0, 0))[:3], 1 - k)
    ft = lambda t, m: dict(foot_r=(.085, 0, .035 * m * max(0, math.sin(2 * math.pi * t / .52)), 0), foot_l=(-.085, 0, .035 * m * max(0, -math.sin(2 * math.pi * t / .52)), 0)); w = 1. if t > .34 else 0.; g.flare = .25 * abs(math.sin(math.pi * t / .26)) * w; g.pose(at=(-.52, 0, 0), face=4, **{**d, **ft(t, w), 'grip_r': 'open' if t > .34 else 'open', 'grip_l': 'open' if t > .34 else 'fist'})
    fish = dict(lean=(5, 0), head=(6, 0, 62 * E(t, .52, .74) * 1.), hip=(0, 0, -.01 + .004 * math.sin(t * 5)), arm_r=(48, 6, 40, 10), arm_l=(56, 2, 34, 10), grip_r='fist', grip_l='fist'); go = E(t, 1.18, 1.36); face = lerp(64, -4, go)
    if t < 1.38: q = mixq(fish, dict(arm_r=(20, 40, 30, 0), arm_l=(20, 40, 30, 0), head=(-6, 0, 0), hip=(0, 0, .0)), E(t, 1.18, 1.32)); b.pose(at=(.62, 0, 0), face=float(face), **q)
    else: q = beat(t, 1.38, dict(arm_r=(20, 40, 30, 0), arm_l=(20, 40, 30, 0))); b.pose(at=(.62, 0, 0), face=-4., **{**q, **ft(t, 1.)})
    if t <= 1.20:
        p = (b.get('hand.r') + b.get('hand.l')) / 2; f = math.radians(face); dr = A._n(np.array([math.sin(f) * .80, -math.cos(f) * .42, .62])); pose.k = (p - dr * .22, dr); L = rodpts(p - dr * .22, dr, .14 + .02 * math.sin(t * 6))
    else: s = t - 1.20; p, dr = pose.k; a = 1.9 * s; c = p + dr * .7 + np.array([1.2 * s, .25 * s, 1.5 * s - 4.6 * s * s]); R = A.ry(a * 2.2); L = rodpts(np.zeros(3), dr, .05); L = (L - L.mean(0)) @ R.T + c
    ROD.set(L[None]); e = L[-1]; u = np.linspace(0, 1, 24)[:, None]; tip = np.array([1.66, .2, .26]); sag = e * (1 - u) + (tip if t <= 1.2 else e + np.array([.1, 0, -.35])) * u; LN.set((sag + np.array([.0, 0, -.05]) * np.sin(np.pi * u))[None]); W1.location.x = .16 * math.sin(2 * math.pi * t / 1.2); W2.location.x = -.18 * math.sin(2 * math.pi * t / 1.2 + .6)
if __name__ == '__main__': P.write('c07-para', DUR, pose, deep=2.2, only=[0, .46, .72, .98, 1.18, 1.3, 1.5, 1.76, 2.0, 2.35] if '--try' in sys.argv else None, cols=5)
