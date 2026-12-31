"""10장(9월) 불꽃 축제: 강 위로 둥근 불꽃 셋이 차례로 터지고(마지막은 가장 큰 금빛 버들), 아래에는 휴대폰을 치켜든 팔들. 화면마다 같은 불꽃이 작게 핀다."""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
import play as P, actors as A, k26 as K, numpy as np, props1011 as Q
from props1011 import rad, rx, ry, rz, nrm, put, show, rbox, lathe, empty
DUR = 3.2; ease, keys = P.ease, P.keys
P.stage(wide=3.0, at=(0, 0, 2.25), size='tall', pitch=0, key=.62, fill=1.5, rim=.8)
# 불꽃: (가운데, 반지름, 터지는 때, 바깥색, 안색, 올의 수)
B = [((-.62, 1., 3.18), .80, .12, (1., .34, .30), (1., .97, .84), 74), ((.72, 1., 2.92), .74, .82, (.56, 1., .50), (1., 1., .88), 74), ((.06, 1.2, 3.42), 1.22, 1.55, (1., .86, .46), (1., 1., .90), 118)]
CUES = [(b[2] - .24, 'whistle') for b in B] + [(b[2], 'boom') for b in B] + [(2.0, 'crackle')]
class Burst:
    """공 모양으로 퍼지는 빛줄기. n 올, 마디 m. 줄기는 카메라를 보는 납작한 띠"""
    def __init__(s, c, R, T, out, inn, n, seed, m=9):
        rg = np.random.default_rng(seed); i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * 2.39996 + rg.uniform(0, 6); r = np.sqrt(1 - z * z); s.d = np.stack([r * np.cos(a), r * np.sin(a), z], 1) * rg.uniform(.93, 1.07, (n, 1)); s.c, s.R, s.T, s.n, s.m = np.array(c, float), R, T, n, m; f = np.arange(m - 1); F = np.stack([2 * f, 2 * f + 1, 2 * f + 3, 2 * f + 2], 1); F = (F[None] + np.arange(n)[:, None, None] * 2 * m).reshape(-1, 4)
        ramp = lambda x: tuple(np.array([np.interp(x, (0, .45, 1.), (p, q, min(1, q * .55 + .45))) for p, q in zip(inn, out)]))
        def mats(k, gain): return [K.glow(f'{k}{j}', ramp((j + .5) / (m - 1)), gain * (.35 + .65 * (j + .5) / (m - 1))) for j in range(m - 1)]
        idx = np.tile(np.arange(m - 1), n); big, small = mats(f'fire{seed}', 3.4), mats(f'mini{seed}', 3.0); s.o = Q.paints(K.mesh(f'burst{seed}', s._v(s.c, 1., 0., .01), F, big[0]), big, idx); s.minis = [Q.paints(K.mesh(f'mini{seed}{j}', s._v(s.c, 1., 0., .01), F, small[0]), small, idx) for j in range(len(PHONES))]
    def _v(s, c, k, t, w):
        """k = 크기 배율(휴대폰 속은 작게), t = 터진 뒤 초"""
        h = lambda q: 1 - np.exp(-4.6 * np.maximum(q, 0)); t1 = np.maximum(t - np.linspace(.34 + .10 * (s.R > 1), 0, s.m) * (1 - .35 * ease(t, .5, 1.5)), 0)[None, :, None]; drop = (.20 if s.R < 1 else .34) * t1 ** 2; P_ = s.d[:, None] * s.R * h(t1); P_[..., 2] -= drop[..., 0]; p = P_ * k; T = np.gradient(p, axis=1); q = np.stack([T[..., 2], 0 * T[..., 0], -T[..., 0]], -1); q /= np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-7); W = (w * np.linspace(.35, 1, s.m) ** .8)[None, :, None]; return np.stack([c + p - q * W, c + p + q * W], 2).reshape(-1, 3)
    def pose(s, t):
        a = t - s.T; life = 1.25 if s.R < 1 else 9.; on = 0 < a < life; f = 1 - ease(a, life * .45, life); tw = (.85 + .15 * math.sin(a * 60)); show([s.o] + s.minis, on)
        if on:
            K.move(s.o, s._v(s.c, 1., a, .0260 * max(f, .02) * tw))
            for (e, sc, off), o in zip(PHONES, s.minis): c = np.array(e.location) + off + [0, -.022, .0]; K.move(o, s._v(c + [0, 0, -.0], .118 * sc / max(s.R, .8), a, .0100 * max(f, .02)))
class Rise:
    """강에서 솟는 꼬리"""
    def __init__(s, b, seed): s.b = b; s.o = Q.tube(f'rise{seed}', np.zeros((14, 3)) + np.arange(14)[:, None] * [0, 0, .01], .01, P.clay('rise', (1., .86, .56), 1., 3.)); K.live(s.o)
    def pose(s, t):
        c, R, T = np.array(s.b[0]), s.b[1], s.b[2]; u = (t - T + .30) / .30; on = 0 < u < 1.12; show(s.o, on)
        if on: h = np.clip(np.linspace(u - .38, u, 14), 0, 1); h = 1 - (1 - h) ** 1.8; z = 1.62 + (c[2] - 1.62) * h; K.move(s.o, Q.tube_v(np.stack([c[0] + .035 * np.sin(9 * h) * (1 - h), np.full(14, c[1]), z + np.arange(14) * 1e-4], 1), .024 * np.linspace(.15, 1, 14) * (1 if u < 1 else max(.05, (1.12 - u) / .12)), 10))
# ---------------------------------------------------------------- 휴대폰을 든 팔들
SL = [(.16, .42, 1.), (1., .36, .26), (.12, .66, .50), (1., .74, .20), (.86, .34, .74)]; body, scr = P.clay('phone', (.62, .66, .74), .35, .22), P.clay('screen', (.035, .055, .17), .3, .85); PHONES, HANDS = [], []
for i, (x, z, sc, side) in enumerate(((-1.17, 1.14, .92, 'l'), (-.60, .86, 1.10, 'l'), (.02, 1.17, 1., 'r'), (.62, .84, 1.12, 'r'), (1.17, 1.12, .92, 'r'))):
    e = empty('phone'); e.location = (x, -.6 - .12 * (i % 2), z); rbox('body', (.128 * sc, .016, .222 * sc), .015, body, (0, 0, 0), e); rbox('screen', (.110 * sc, .004, .200 * sc), .003, scr, (0, -.0155, 0), e); PHONES.append((e, sc, np.zeros(3))); HANDS.append((A.hand('hold', side=side, size=.36 * sc, sleeve=SL[i], glow=.16, name=f'h{i}', arm=2.6), side))
HEAD = [(A.actor(k, h=2.25, wear=w, hair=hr, top=tc, hair_col=hc, bag=bc, scarf=(1., .30, .24), glow=.13, name=f'back{i}'), x, z) for i, (k, w, hr, tc, hc, bc, x, z) in enumerate((('woman', 'jumper pants', 'bun', (1., .62, .70), (.40, .20, .12), (1, 1, 1), -.93, -1.72), ('man', 'jumper pants', 'short', (.30, .56, 1.), (.24, .15, .12), (1, 1, 1), -.30, -1.86), ('woman', 'tee pants', 'ponytail', (1., .80, .30), (.46, .25, .14), (1, 1, 1), .33, -1.70), ('man', 'jumper pants', 'cap', (.20, .70, .54), (.24, .15, .12), (1., .42, .22), .95, -1.84)))]
FIRE = [Burst(*b, seed=i + 1) for i, b in enumerate(B)]; RISE = [Rise(b, i) for i, b in enumerate(B)]
# 강물에 비친 빛: 수평으로 흔들리는 짧은 획들
nr = 26; rr = np.random.default_rng(4); rq = rr.normal(0, .42, nr), rr.uniform(1.38, 1.70, nr), rr.uniform(.05, .17, nr), rr.uniform(0, 6.3, nr); WAT = [Q.Many(nr, rbox('w', (1., .004, .0085), .003, K.glow(f'water{i}', b[3], 1.9), (0, 0, 0)), name=f'water{i}') for i, b in enumerate(B)]; LIT = [K.light('POINT', (b[0][0], -.2, 2.3), e=1., col=b[3], size=.3, cam=False) for b in B]
def pose(t):
    sway = lambda i: np.array([.012 * math.sin(2.1 * t + i * 1.7), 0, .018 * math.sin(2.7 * t + i * 2.3)])
    for i, ((e, sc, _), (h, side)) in enumerate(zip(PHONES, HANDS)):
        p = np.array([(-1.17, -.60, .02, .62, 1.17)[i], -.6 - .12 * (i % 2), (1.14, .86, 1.17, .84, 1.12)[i]]) + sway(i); e.location = p; g = 1. if side == 'r' else -1.; h.pose(p + [g * .122 * sc, -.004, -.10 * sc], fingers=(-g * .36, .12, .92), palm=(0, -1, .12), kind='hold', gap=.12, anchor='grip')
    for o, x, z in HEAD: o.pose(at=(x, -.35, z), face=180., lean=(-3, 2.5 * math.sin(1.9 * t + x * 5)), head=(-16, 3 * math.sin(1.6 * t + x * 7), 0), hip=(0, 0, .006 * math.sin(3.1 * t + x * 9)))
    import bpy; bpy.context.view_layer.update()
    for i, (f, r, w, l, b) in enumerate(zip(FIRE, RISE, WAT, LIT, B)):
        f.pose(t); r.pose(t); a = t - b[2]; k = 0. if a < 0 else (1 - math.exp(-a * 9)) * (math.exp(-a * 1.7) if i < 2 else .45 + .55 * math.exp(-a * 1.4)); l.data.energy = 120 * k * (1.5 if i == 2 else 1); dx, dz, dl, dp = rq; s = np.clip(k * 1.3 * (.6 + .4 * np.sin(6 * t + dp)), 1e-4, 1); w.go(np.stack([b[0][0] * .92 + dx * b[1] * .9 + .03 * np.sin(4 * t + dp), np.full(nr, 1.3), dz], 1), np.einsum('i,jk->ijk', np.ones(nr), np.eye(3)) * np.stack([dl * s, np.ones(nr), np.minimum(1, s * 2)], 1)[:, None, :])
if __name__ == '__main__': P.write('c10-fire', DUR, pose, only=([float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0, .15, .32, .5, .8, .98, 1.15, 1.5, 1.68, 1.9, 2.3, 3.1]) if '--try' in sys.argv else None, cols=9)
