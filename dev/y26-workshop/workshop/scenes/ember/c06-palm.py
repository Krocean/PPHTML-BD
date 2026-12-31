"""5월 24일: 심사위원장이 금빛 종려 잎을 내민다. 받는 사람이 잡자 안 놓는다. 밀고 당기기 두 번. 마침내 놓고 어깨를 으쓱"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from kit67 import *
DUR = 3.2; CUES = [(.50, 'grab'), (.84, 'pull'), (1.30, 'pull'), (1.92, 'release'), (2.36, 'shrug')]; TR = 1.92
P.stage(wide=3.15, at=(0, 0, .96), pitch=4, lens=50, size='wide', key=1.6, fill=2.2)
J = A.actor('man', h=1.74, wear='suit pants', hair='short', skin=(1., .60, .40), top=(.14, .30, 1.), bottom=(.10, .20, .72), hair_col=(.85, .85, .90), shoes=(.55, .30, .18), glow=.10, name='J'); W_ = A.actor('man', h=1.70, wear='suit pants', hair='short', skin=(1., .60, .40), top=(1., .92, .78), bottom=(.92, .84, .70), hair_col=(.30, .15, .09), shoes=(.55, .30, .18), glow=.10, name='W')
class Bow:
    """나비넥타이"""
    def __init__(s, a, col):
        V, F = A.ball((0, 0, 0), (.050, .020, .036), 14, 9); V[:, 2] *= .35 + 1.0 * np.abs(V[:, 0]) / .050; k, f = A.ball((0, 0, 0), (.014, .020, .016), 10, 7); s.a = a; s.V = np.concatenate([V, k]); s.o = K.mesh('bow' + a.o.name, s.V, np.concatenate([F, f + len(V)]), P.clay('bow' + a.o.name, col, .4, .3))
    def set(s): a = s.a; R = a.R[2]; K.move(s.o, (a.p[3] + ((s.V + (0, .078, -.020)) @ R.T) * a.h / 1.70).astype(np.float32))
# ---- 종려 잎: 굽은 줄기 하나에 길고 휜 잎이 양쪽으로
def palm():
    V, F, n = [], [], 0; m = P.clay('gold', (1., .64, .12), .28, 1.0)
    def tube(C, r):
        nonlocal n; C = np.asarray(C, float); T = np.gradient(C, axis=0); X = np.array([A._frame(-x, (0, 1, 0.01))[:, 0] for x in T]); Z = -T / np.linalg.norm(T, axis=1, keepdims=True); v = A._rings(C, np.asarray(r), np.asarray(r) * .55, 8, X, np.cross(Z, X)); f = A._faces(len(C), 8); V.append(v); F.append(f + n); n += len(v)
    u = np.linspace(0, 1, 18); st = np.stack([u * 1.06 - .40, 0 * u, .17 * u ** 2.0], 1); tube(st, .023 * (1 - .55 * u))
    for i in range(11):
        k = .40 + .60 * i / 10; p = np.array([np.interp(k, u, st[:, j]) for j in range(3)]); L = .42 * math.sin(math.pi * (.16 + .80 * (i / 10)) ** .85) + .10
        for s in (1, -1): a = math.radians(58 - 34 * i / 10); w = np.linspace(0, 1, 9); C = p + np.stack([np.cos(a) * w * L + .05 * w ** 2 * L, 0 * w + .02 * math.sin(i * 2.2) * w, s * (np.sin(a) * w * L - .30 * L * w ** 2.2)], 1); tube(C, .027 * np.sin(np.pi * np.clip(w * .90 + .08, 0, 1)) ** .8 + .003)
    return K.mesh('palm', np.concatenate(V), np.concatenate(F), m)
leaf, b1, b2 = palm(), Bow(J, (1., .95, .85)), Bow(W_, (.9, .06, .10)); slab('carpet', (0, .1, -.022), (3.9, 1.7, .05), (.86, .035, .05), .10, .01, .8)                                         # 붉은 융단
def tug(t):
    """잎이 끌려간 거리: + 는 받는 사람(오른쪽) 쪽"""
    return float(P.keys(t, (.50, 0), (.64, 0), (.84, .27), (.94, .27), (1.12, -.24), (1.20, -.24), (1.36, .29), (1.44, .29), (1.62, -.20), (1.86, -.20), (TR, -.17)))
def pose(t):
    x = tug(t); s = max(t - TR, 0); rel = E(t, TR, TR + .10); give = E(t, .02, .32); shake = .012 * math.sin(t * 62) * E(t, 1.58, 1.68) * (1 - rel); fly = back(s / .30, 1.5) if s > 0 else 0.
    c = np.array([lerp(-.26, 0., give) + x + shake + .66 * fly, -.07, 1.10 + .012 * math.sin(t * 5) + .16 * E(s, 0, .34)]); ang = -6 + x * 34 - 30 * E(s, 0, .34) + 7 * math.sin(s * 13) * math.exp(-s * 4.5); leaf.location = tuple(c); leaf.rotation_euler = (0, math.radians(ang), 0); R = A.ry(math.radians(ang)); hl, hr = c + R @ np.array([-.335, 0, .003]), c + R @ np.array([-.115, 0, .010])
    # 심사위원장(왼쪽): 끌려가면 앞으로 쏠리고, 되당길 때는 뒤로 버틴다
    fw, bk = max(x, 0) / .27 * (1 - rel), max(-x, 0) / .24 * (1 - rel); d = dict(lean=(5 + 25 * fw - 23 * bk, 0), head=(-3 - 12 * fw + 10 * bk, 0, 0), hip=(0, .05 * fw - .07 * bk, -.047 - .004 * fw - .024 * bk), foot_r=(.060, -.17 + .02 * fw, .045 * fw, 0), foot_l=(-.060, .17 + .03 * fw, 0, 0), arm_l=(16, 14 + 34 * fw, 34, 0), arm_r=(60, 4, 20, 0)); jx = -.86 + .10 * x * (1 - rel)
    if t > TR + .06: z = A.ACT['shrug'](max(t - 2.14, 0), 1.3, J); z = {**z, 'foot_r': (.060, .03, 0, 0), 'foot_l': (-.060, -.03, 0, 0)}; d = mixq({**d, 'arm_r': (50, 10, 20, 0)}, z, E(t, TR + .06, TR + .26))
    J.pose(at=(jx, 0, 0), face=float(lerp(86, 22, E(t, TR + .08, TR + .30))), **d)
    if t < TR + .03: J.hand('r', hl, grip='fist')
    b1.set()
    # 받는 사람(오른쪽)
    k = E(t, .28, .50); st = E(s, .04, .16) * (1 - E(s, .40, .62)); joy = E(t, TR + .42, TR + .66); wx = .74 + .10 * x * (1 - rel) + .16 * fly; e = dict(lean=(4 - 25 * fw + 27 * bk - 22 * st, 0), head=(-3 + 11 * fw - 12 * bk - 8 * joy, 0, 0), hip=(0, -.07 * fw + .05 * bk - .03 * st, -.047 - .024 * fw - .006 * bk), foot_r=(.060, -.17 - .10 * st, .08 * math.sin(math.pi * np.clip(s / .17, 0, 1)), 0), foot_l=(-.060, .17 - .20 * E(s, .17, .38), .08 * math.sin(math.pi * np.clip((s - .17) / .21, 0, 1)), 0), arm_r=(34 + 30 * k, 6, 30, 0), arm_l=(34 + 30 * k, 6, 30, 0)); W_.pose(at=(wx, 0, 0), face=float(lerp(-86, -52, joy)), **e)
    if t > .28: g0 = lerp(W_.get('hand.r'), hr, k); g1 = lerp(W_.get('hand.l'), hr + R @ np.array([.12, 0, 0]), k); W_.hand('r', g0, grip='fist'); W_.hand('l', g1, grip='fist')
    b2.set()
if __name__ == '__main__': P.write('c06-palm', DUR, pose, deep=1.6, only=[0, .84, 1.16, 1.40, 2.06, 3.1] if '--try' in sys.argv else None)
