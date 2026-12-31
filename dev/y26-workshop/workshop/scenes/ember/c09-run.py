"""c09-run: 8월 15일, 815런. 한 사람이 큰 태극기를 들고 왼쪽에서 혼자 달린다. 뒤에서 하나, 둘, 아이, 휠체어를 미는 사람, 할머니… 차례로 따라붙어 물결이 된다.
발은 바닥 선 위에(미끄러지지 않게: 걸음의 자리 = 지나온 거리), 태극기는 보는 사람에게 바른 쪽(건이 왼쪽 위). 마지막 그림이 9장의 멈춘 모습이다."""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from inhyeong import *
DUR = 3.6; SI = [.42, .72, 1.02, 1.36, 1.78, 2.06, 2.34]; CUES = [(0., 'run'), (.30, 'flag'), *[(s, 'join') for s in SI], (3.0, 'flag')]
G0, XE, V, PAPER = 11., 684., 152., (1., .70, .33)                                             # 바닥, 앞사람이 멈추는 자리, 빠르기, 종이의 빛깔
g_ = 1.5; M = lambda H, **k: Man(H, gap=g_, **k)
L = M(76, hair='short', top='shirt', arm='tee', leg='bare', shorts=.62)
#      인형, 앞사람에게서 떨어진 거리, 처음에 더 뒤처진 거리, 따라붙는 때, 마지막 걸음의 자리, 걸음 크기, 기울기
C = [(M(67, hair='ponytail', top='girl', arm='bare', leg='bare', shorts=.46), -124, 74, (.1, 1.5), .77, 1.0, 13), (M(72, hair='back', top='shirt', arm='tee', leg='bare', shorts=.66), -164, 64, (.2, 1.7), .22, .95, 11), (M(47, hair='cap', kid=True, top='kid', arm='kid', leg='kid'), -212, 70, (.3, 1.9), .74, 1.0, 9),
     (M(67, hair='bun', top='girl', arm='tee', leg='slim'), -305, 60, (.4, 2.2), .27, .92, 17), (M(60, hair='perm', top='shirt', arm='jacket', leg='wide'), -355, 60, (.6, 2.5), .76, .74, 8), (M(74, hair='short', top='shirt', arm='tee', leg='bare', shorts=.6), -396, 60, (.8, 2.8), .25, 1.0, 13), (M(43, hair='twin', kid=True, top='kid', arm='kid', leg='kid'), -444, 60, (.9, 3.0), .79, 1.05, 10)]
# ---------------------------------------------------------------- 태극기: 가로 3, 세로 2
def taegeuk():
    c, s = math.cos(math.atan2(2, 3)), math.sin(math.atan2(2, 3)); e = lambda u, v: np.stack([1.5 + u * c + v * s, 1. - u * s + v * c], -1); a = np.linspace(0, pi, 40); half = lambda cx, r, b: (cx + r * np.cos(b), r * np.sin(b))
    red = np.vstack([np.stack(half(0, .5, a), 1), np.stack(half(-.25, .25, a + pi), 1), np.stack(half(.25, .25, a[::-1]), 1)]); blue = -red; O = [(rect(0, 0, 3, 2), (.96, .95, .93)), (e(*red.T), (.86, .030, .045)), (e(*blue.T), (.010, .110, .60))]
    for d, bars in (((-c, s), (1, 1, 1)), ((c, -s), (0, 0, 0)), ((c, s), (0, 1, 0)), ((-c, -s), (1, 0, 1))):
        d, n = A(*d), A(-d[1], d[0])
        for o, full in zip((-.125, 0, .125), bars):
            for w0, w1 in (((-.25, .25),) if full else ((-.25, -.03), (.03, .25))): O.append((np.array([1.5, 1.]) + np.array([d * (.9167 + o + p) + n * w for p, w in ((-.043, w0), (.043, w0), (.043, w1), (-.043, w1))]), (.012, .010, .010)))
    return O
def dense(P, m=.12):
    """긴 변을 잘게: 천이 휘는 대로 휜다"""
    q = []
    for a, b in zip(P, np.roll(P, -1, 0)): k = max(1, int(np.hypot(*(b - a)) / m)); q.append(a + (b - a) * np.linspace(0, 1, k, endpoint=False)[:, None])
    return np.vstack(q)
TG = [(dense(p), c) for p, c in taegeuk()]
def flag(S, top, ang, W, t, wave=1., k=1.9):
    """깃대 꼭대기 top, 깃대가 뒤로 누운 각(도). 천은 왼쪽(뒤)으로 흐른다. 그림의 왼쪽 = 천의 끝"""
    H = W / 1.5; ax = -uw(-ang)
    def f(P): u, v = 1 - P[:, 0] / 3, 1 - P[:, 1] / 2; ph = 2 * pi * (1.05 * u - k * t + .10 * v); w = wave * W * (.052 * u ** .8 * np.sin(ph) + .012 * u * np.sin(2 * pi * (2.6 * u - 2.7 * t - .2 * v))); return top + v[:, None] * H * ax + np.stack([-W * (u * .965 + .012 * u * np.cos(ph)), w - .045 * W * u ** 1.6], 1)
    e = f(TG[0][0]); e = np.vstack([e, e[:2]]); r = .95 if W > 40 else .6; S.cut(strip(e, r, r) + [disc(q, r, 14) for q in e[::2]], gap=S.gap if W > 40 else 0)
    for P, c in TG: S.cut(f(P), tone=c)
def pole(S, foot, top, w=1.7): S.cut(ribbon([foot, top], w, 4)); S.cut(disc(top, w * 1.25))
# ---------------------------------------------------------------- 휠체어
def chair(S, x, d, t):
    """바퀴 달린 의자: x = 큰 바퀴의 가운데, d = 굴러온 거리"""
    R = 14.; c = A(x, G0 + R); a0 = -d / R; q = [ribbon([c + R * .98 * A(cos(a), sin(a)) for a in np.linspace(0, 2 * pi, 40)], 2.5, 2), disc(c, 2.6)] ; spk = [ribbon([c, c + (R - 1) * A(cos(a0 + i * pi / 4), sin(a0 + i * pi / 4))], .9, 2) for i in range(8)]
    S.cut([p for g in (q if isinstance(q[0], list) else [q[0]]) for p in g] + [q[1]] + [p for g in spk for p in g], gap=0)
    fr = [ribbon([(x - 10, G0 + 41), (x - 6.5, G0 + 39), (x - 5.5, G0 + 22), (x + 13, G0 + 21), (x + 16.4, G0 + 8.4)], 2.0, 6), ribbon([(x - 5.5, G0 + 30), (x + 9, G0 + 30), (x + 10, G0 + 21)], 1.8, 5)]; S.cut([p for g in fr for p in g]); S.cut(disc((x + 13.5, G0 + 3.8), 3.9), holes=[disc((x + 13.5, G0 + 3.8), 1.5)])
RIDER = M(60, hair='bob', top='girl', arm='bare', leg='slim')
def place(k, t):
    m, off, ex, (a, b), pe, amp, lean = C[k]; return XE - V * (DUR - t) + off - ex * (1 - ease(t, a, b))
def draw(S, t):
    S.pic[:] = PAPER; S.lit = np.array(PAPER, np.float32); S.gap = 1.6; T_ = DUR - 1 / 30; S.cut(rect(-5, G0 - 1.6, 805, G0 - .2), tone=haze(.10))
    for k in (6, 5, 4, 3, 2, 1, 0):
        m, off, ex, _, pe, amp, lean = C[k]; x = place(k, t); d = x - place(k, T_); ph = pe + d / ((1.72 if not m.kid else 1.60) * m.H * (.3 + .7 * amp))
        if x < -60: continue
        q = run(ph, amp, lean, air=.045 if not m.kid else .06, x=x, y=G0, sway=20 + 14 * sin(4 * pi * ph))
        if k == 3:                                                                             # 휠체어를 미는 사람: 두 손은 손잡이에
            cx = x + 38; chair(S, cx, d, t); b = .8 * sin(4 * pi * ph); RIDER.solve(dict(x=cx + 2, y=0, hipy=(G0 + 24.5 + b * .3) / 60, lean=2 + b, hunch=4, head=-6, nl=(84, 74, 6), fl=(80, 70, 6), na=(74, 48), fa=(58, 30), sway=8 + 4 * b)); RIDER.draw(S)
            h = RIDER.at('narm', 2); pole(S, h + (-1.0, -4), h + (6.2, 33), 1.4); flag(S, h + (6.0, 32.2), -11, 24, t + .3, 1.1); hx = (cx - 9.5, G0 + 40.5); m.solve({**q, 'nt': hx, 'ft': (hx[0] + 1.2, hx[1] + .6), 'ne': -1, 'fe': -1}); S.group(m.parts()); continue
        m.solve(q)
        if k == 2: h = m.at('farm', 2)
        S.group(m.parts())
    x = XE - V * (DUR - t); d = x - (XE - V * (DUR - T_)); ph = .245 + d / (1.72 * 76); q = run(ph, 1., 12, air=.045, x=x, y=G0); hd = A(x - 13.5 + 1.0 * sin(4 * pi * ph), G0 + 39.5 + 1.2 * sin(4 * pi * ph + 1)); q.update(nt=tuple(hd), ne=-1)
    top = A(hd[0] - 6.0, 92.4 + .8 * sin(4 * pi * ph + .6)); ang = math.degrees(math.atan2(hd[0] - top[0], top[1] - hd[1])); flag(S, top - uw(-ang) * 2.0, ang, 72, t); pole(S, hd - uw(-ang) * 8, top, 2.1); L.solve(q); S.group(L.parts())
if __name__ == '__main__': play('c09-run', DUR, draw, 'band')
