"""8 → 9. 둥근 하늘 위로 검은 원반이 미끄러져 덮는다. 지붕의 불이 시계 방향으로 하나씩 꺼지고, 마지막 하나가 다이아몬드 반지로 번쩍인다. 거기서 코로나가 비단처럼 풀려 나오고, 고개를 내리면 노을 진 들판이 떠오른다."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', HERE]
import film as FL, k26 as K, numpy as np, math, cv2, alpha
from scipy.interpolate import CubicHermiteSpline
DUR = 2.4; HIT = 1.02                                            # HIT: 달이 다 덮고 마지막 등이 다이아몬드가 되는 순간
CUES = [(0., 'dive', .45), (.08, 'shimmer', .35), (.55, 'stone', .35), (HIT, 'hit', .95), (HIT + .03, 'bell', .8), (1.25, 'rush', .45), (1.75, 'crowd', .5)]
_X = [0., HIT, DUR]; _C = CubicHermiteSpline(_X, [[640, 318, math.log(218)], [652, 338, math.log(316)], [806, 262, math.log(150)]], [[0, 0, 0], [70, -10, .05], [0, 0, 0]])
def ring(t): x, y, r = _C(min(max(t, 0.), DUR)); return float(x), float(y), math.exp(r)                    # 화면 위의 원: 끊기지 않고 옮겨 간다
u01 = lambda t, a, b: min(max((t - a) / (b - a), 0.), 1.); sm = lambda x: x * x * (3 - 2 * x)
# ---------------------------------------------------------------- 8장: 불이 꺼지는 경기장
def slide(t): u = u01(t, 0., HIT); return 2.0 * (1 - (.30 * u + .70 * u ** 2.1))                            # 달의 가운데와 구멍의 가운데 사이(반지름 단위)
def left(t):
    """아직 가려지지 않은 하늘의 몫 0..1"""
    d = slide(t); return 1 - (2 * math.acos(min(d / 2, 1.)) - d / 2 * math.sqrt(max(4 - d * d, 0.))) / math.pi
def lamps(t, n):
    """k = 1 부터 시계 방향으로 꺼지고 0 이 마지막. 꺼지기 직전 한 번 번쩍인다"""
    k = np.arange(n); x = np.where(k == 0, 1., k / n); tk = .04 + (HIT - .12) * (1 - (1 - x) ** 1.35); d = t - tk; v = np.where(d < 0, 1. + .9 * np.exp(-np.abs(d) / .018), np.exp(-np.clip(d, 0, 9) / .040) * 1.6); v[0] = 1. + 7. * u01(t, HIT - .30, HIT) ** 2 if t <= HIT else 8. * math.exp(-(t - HIT) / .10); return v
def out_pose(S, t):
    M = S['page']; M.pose(S, t); cx, cy, r = ring(t); s = 13. * FL.rush(t - .06 * (1 - math.exp(-t / .06)), 0., 1.44, 2.2); d = np.array([0, math.cos(math.radians(80)), math.sin(math.radians(80))]); p = M.CAM + d * s; K.camera(tuple(p), tuple(p + M.FW), lens=M.LENS)
    a, b, q = K.circle_fit(K.px(M.rim(S))[0])[:3]; g = r / q; x, y = 640 + (a - 640) * g, 360 + (b - 360) * g; K.camera(tuple(p), tuple(p + M.FW), lens=M.LENS * g, shift=((x - cx) / 1280, (cy - y) / 1280))
    e = left(t); S['lamp'] = lamps(t, M.NT); S['over'] = moon_over(S, t); S['skyk'] = .55 + .45 * e ** .5; S['shaft'] = e ** 1.2; S['skyair'] = 1 - u01(t, 0., .25); S['phones'] = (1 + 1.6 * u01(t, .35, .9)) * (1 - u01(t, 1.05, 1.35)); g = e ** .85; q = 1 - g; S['gain'] = g * np.array([1., 1., 1.]) + q * (.030 + .10 * math.exp(-max(t - HIT, 0) / .12) * (t >= HIT)) * np.array([.62, .80, 1.25])
def moon_over(S, t):
    d = slide(t)
    def f(sk, xx, yy, k):
        q = K.px(S['page'].rim(S))[0]; cx, cy, r = K.circle_fit(q)[:3]; r *= 1.012; x, y = (xx + .5) / k - (cx - .5 * d * r), (yy + .5) / k - (cy + .8660 * d * r); R = np.hypot(x, y); m = np.clip((r - R) * k + .5, 0, 1)[..., None]; w = u01(t, .45, HIT) ** 2; g = sk @ np.array([.3, .5, .2], np.float32); sk = sk * (1 - .7 * w) + g[..., None] * .7 * w * np.array([1.02, 1., .96], np.float32); edge = np.exp(-np.maximum(R - r, 0) / (7. + 16 * w))[..., None] * (.9 * w); return (sk * (1 + edge * 2.2) * (1 - m) + m * np.array([.0006, .0009, .0018], np.float32)).astype(np.float32)
    return f
# ---------------------------------------------------------------- 9장: 코로나가 풀리고 들판이 떠오른다
def in_pose(S, t):
    M = S['page']; M.pose(S, t - DUR); cx, cy, r = ring(t); u = 1 - FL.settle(t, HIT, DUR, 3.4); loc = np.array([0, -3.2 * u, M.CZ + 2.4 * u]); el = math.atan2(M.SDIR[2], math.hypot(M.SDIR[0], M.SDIR[1])); a = [M.AZ, el]; lens = r / 150 * M.LENS
    if t < DUR - 1e-4:
        def look(q): d = np.array([math.sin(q[0]) * math.cos(q[1]), math.cos(q[0]) * math.cos(q[1]), math.sin(q[1])]); K.camera(tuple(loc), tuple(loc + d), lens=lens); return np.array(M.disc(S))
        for _ in range(7):                                       # 해가 화면의 (cx, cy, r) 에 오도록 고개와 렌즈를 맞춘다
            p = look(a); lens *= r / p[2]; e = 1e-4; p = look(a); J = np.stack([(look([a[0] + e, a[1]]) - p)[:2] / e, (look([a[0], a[1] + e]) - p)[:2] / e], 1); a = list(np.array(a) - np.linalg.solve(J, p[:2] - [cx, cy]))
        look(a)
    v = u01(t, HIT - .02, HIT + .95); S['unfurl'] = 1 - (1 - v) ** 2.2; S['twist'] = .55; fl = math.exp(-max(t - HIT, 0.) / .13); S['diamond'] = 1. + 1.5 * fl; S['corona'] = 1. + .9 * fl; S['skyk'] = .35 + .65 * sm(u01(t, HIT, HIT + .6))
    if t >= DUR - 1e-4: S['unfurl'], S['twist'], S['diamond'], S['corona'], S['skyk'] = 1., 0., 1., 1., 1.
def mix(t, G):
    if 'in' not in G: return G['out']['rgb']
    if 'out' not in G: return G['in']['rgb']
    A, B = G['out']['rgb'], G['in']['rgb']; h, w = A.shape[:2]; k = w / 1280; cx, cy, r = ring(t); y, x = np.mgrid[0:h, 0:w].astype(np.float32); R = np.hypot((x + .5) / k - cx, (y + .5) / k - cy) / r; q = 1 + 6.5 * u01(t, HIT - .01, HIT + .30) ** 1.2; m = np.clip((q - R) / (.12 + .75 * (q - 1)), 0, 1) if t >= HIT - .01 else np.zeros_like(R); m = (m * m * (3 - 2 * m))[..., None]; return A * (1 - m) + B * m
SHOTS = alpha.use({'out': dict(row=1, scene='p08', t=(0, 1.40), pose=out_pose, post=lambda S, L, t: S['page'].post(S, L, t)), 'in': dict(row=1, scene='p09', t=(.98, DUR), pose=in_pose, post=lambda S, L, t: S['page'].post(S, L, t - DUR))})
LOOKT = (HIT - .05, HIT + .25)
if __name__ == '__main__': FL.main(globals())
