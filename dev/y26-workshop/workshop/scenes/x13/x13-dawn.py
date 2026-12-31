"""x13-dawn (13장의 마지막): 어두운 동해. 불의 말이 수평선을 달려와 뛰어오르고, 가장 높은 데서 2027년의 첫 해가 된다. 끝 = 바다의 쉬는 그림('응')"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p13', Y + '/scenes/p01', Y + '/scenes/x13']
import film as FL, k26 as K, numpy as np, animals as A, bpy, bye                        # bye: '나'가 떠나는 말에게 손을 흔든다(2.1~6.9초). 끄려면 bye.ON = False, 또는 x13-dawn.before-wave.py
DUR = 8.4; PXH = 78.; GO, JUMP, TOP, SUN = .5, 4.75, 5.95, 6.1     # 말의 키(px), 나타나는 때, 뛰는 때, 가장 높은 때, 해가 피는 때
import os; HOT, SLEEK = [float(x) for x in os.environ.get('DAWN', '.40 1').split()]                                   # 말의 뜨거움과 몸통의 올을 걷은 정도: 1과 0이면 하얗게 타서 납작한 종이로 보인다
CUES = [(.6, 'roll', .3), (JUMP, 'launch', .5), (TOP, 'ignite', 1.), (6.3, 'bell', 1.), (7.2, 'shimmer', .4)]
def geo():
    import sea as Q; D = 900.; return Q, D, PXH / Q.F * D
def spot(t):
    """말의 가운데(가슴 높이)의 화면 자리와 몸의 각도, 걸음"""
    Q, D, hs = geo(); foot = Q.HORIZON + Q.F * Q.EYE / D; v = 152.; x1 = Q.CIRCLE[0] - 112.; x = x1 - v * (JUMP - t); ph = (.62 + (t - JUMP) * v / (A.STRIDE['gallop'] * PXH)) % 1; y0 = foot - .95 * PXH
    if t < JUMP: return x, y0, 0., ('gallop', ph), 0.
    q = min((t - JUMP) / (TOP - JUMP), 1.); s = 1 - (1 - q) ** 1.7; return x1 + (Q.CIRCLE[0] - x1) * (q * .72 + .28 * s), y0 + (Q.CIRCLE[1] + 20 - y0) * s, .30 * np.cos(q * np.pi * .5) * np.clip(q / .12, 0, 1) + .05, ('leap', .5 * q ** .9), np.clip(q / .10, 0, 1)
def at(t):
    Q, D, hs = geo(); x, y, tilt, g, k = spot(t); d = Q.dirpx(x, y); c = d * (D / d[1]) + [0, 0, Q.EYE]; ct, st = np.cos(tilt), np.sin(tilt); M = np.array([[ct, 0, -st], [0, 1, 0], [st, 0, ct]]); return c, (lambda v: ((np.asarray(v, float) - [0, 0, .95]) * hs) @ M.T + c), g, k
def build(S):
    import fire; Q, D, hs = geo(); fire.GHOST = True; S['F'] = fire.Horse(hs); S['hl'] = K.light('POINT', (0, D, 40), e=3.4e7, col=(1., .34, .08), size=hs * .3, name='horse'); S['hl'].visible_camera = S['hl'].visible_glossy = False; S['e'] = S['hl'].data.energy; K.SC().cycles.transparent_max_bounces = 48; bye.build(S)
def pose(S, t):
    Q, D, hs = geo(); Q.pose(S, t - DUR, u=1.); c, put, g, k = at(min(t, 7.2)); on = FL.ease(t, GO, GO + .6, 2.); melt = FL.ease(t, SUN - .02, SUN + .46, 1.8); S['F'].burn(front=9., heat=on * (HOT + (1.9 - HOT) * FL.ease(t, TOP - .35, SUN + .02, 2.2)), eye=on, gone=1.35 * melt)
    p = A.horse(g[1], g[0]) if k >= 1 or g[0] == 'gallop' else A.mix(A.horse(.62, 'gallop'), A.horse(g[1], 'leap'), k); S['F'].sleek = SLEEK; S['F'].pose(0., put, t, DUR, wind=(-1.1, 0, .12), p=p, fast=S.get('fast', False)); show = bool(GO - .05 < t < SUN + .27) and not os.environ.get('BARE')        # 여기서부터는 모두 투명하다. 그려 두면 겹친 올이 투명한 겹의 한도(12)를 넘어 검게 남는다. BARE=1: 말 없는 바다만(k/melt.py 가 말을 해 속으로 녹일 때 쓴다)
    for o in (S['F'].o, S['F'].h, S['F'].hm, S['F'].ht): o.hide_render = not show
    S['hl'].location = c - [0, 6, 0]; S['hl'].data.energy = S['e'] * on * (1 - melt); up = FL.settle(t, SUN - .1, SUN + .95, 5.); d = Q.dirpx(*Q.CIRCLE[:2]); S['disc'].scale = (24000. * Q.CIRCLE[2] / Q.F * max(up, 1e-4),) * 3; S['sunp'].outputs[0].default_value = 1. + 2.6 * np.exp(-max(t - SUN, 0) / .35)
    day = FL.ease(t, SUN - .05, DUR - .1, 1.8); hd = Q.dirpx(*spot(min(t, TOP))[:2]); w = FL.ease(t, JUMP, SUN); hd = hd * (1 - w) + d * w; hd = hd / np.linalg.norm(hd); S['sky']['u'].outputs[0].default_value = day ** 1.1; S['sky']['glow'].outputs[0].default_value = max(.10 * on * (1 - w) + .10 * w, 0) + (1 - .10) * FL.ease(t, SUN - .1, SUN + 1.2, 2.) + .7 * np.exp(-((t - SUN - .25) / .30) ** 2)
    for i in range(3): S['sky']['sun'].inputs[i].default_value = float(hd[i])
    S['key'].data.energy = 2.6 * FL.ease(t, SUN, SUN + 1.2, 2.); S['fill'].data.energy = 60 + 60 * day; S['u'] = .25 + .75 * day; S['t'] = t; bye.pose(S, t)
def post(S, L, t):
    """바다의 후처리 + 달려온 길에 남는 불티, 해가 필 때 흩어지는 불티"""
    Q, D, hs = geo(); L = dict(L, rgb=L['rgb'].copy()); z = L['z']; r = np.random.default_rng(6); n = 1500; b = GO + r.random(n) * (TOP - GO); q = r.random((n, 6)); a = t - b; life = .5 + 1.3 * q[:, 0]; ok = (a > 0) & (a < life); b, q, a, life = b[ok], q[ok], a[ok], life[ok]
    if len(b):
        X = np.array([at(x)[0] for x in b]); X = X + np.stack([(q[:, 1] - .7) * 1.5, 0 * a, (q[:, 2] - .5) * 1.1], 1) * hs + np.stack([(q[:, 3] - .2) * .8, 0 * a, .25 + .6 * q[:, 4]], 1) * hs * a[:, None]; br = (1 - a / life) ** 1.4 * (.4 + 2 * q[:, 5] ** 3) * 11; L['rgb'] = K.sparks(L['rgb'], np.full_like(z, 1e9), X, hs * (.006 + .012 * q[:, 5]), K.fire(a / life) * br[:, None])
    if t > SUN - .1:
        m = 420; r = np.random.default_rng(8); q = r.random((m, 6)); a = t - SUN + .05 - .12 * q[:, 0]; life = .7 + 1.4 * q[:, 1]; ok = (a > 0) & (a < life); q, a, life = q[ok], a[ok], life[ok]
        if len(a): c = at(TOP)[0]; th = q[:, 2] * 6.283; v = hs * (.6 + 2.6 * q[:, 3] ** 2); d = v * (1 - np.exp(-1.6 * a)) / 1.6 + hs * .9; X = c + np.stack([np.cos(th) * d, 0 * d, np.sin(th) * d - 1.5 * a * a], 1); br = (1 - a / life) ** 1.3 * (.4 + 2 * q[:, 4] ** 3) * 12; L['rgb'] = K.sparks(L['rgb'], np.full_like(z, 1e9), X, hs * (.006 + .013 * q[:, 5]), K.fire(a / life) * br[:, None])
    return Q.post(S, L, t - DUR)
SHOTS = {'a': dict(row=1, scene='p13', module='sea', t=(0, DUR), pose=pose, build=build, post=post, key=10, blur=.5)}
if __name__ == '__main__': FL.main(globals())
