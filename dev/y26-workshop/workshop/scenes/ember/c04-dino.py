"""4장: 두 손을 가슴에 모은 소녀. 가슴의 작은 빨간 하트가 두근, 두근 커지다 창을 채우는 빨간 티라노가 된다. 쿵. 큰 머리를 숙여 소녀의 이마에 살짝 비빈다"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from papercut import *
DUR = 3.8; CUES = [(.45, 'heartbeat'), (.88, 'heartbeat'), (1.30, 'heartbeat'), (1.62, 'grow'), (2.10, 'stomp'), (3.02, 'cuddle')]
G0 = 6.5                                                                                     # 바닥
# ---------------------------------------------------------------- 하트
def heart(c, s, a=0.):
    u = np.linspace(0, 2 * pi, 120, endpoint=False); x = 16 * np.sin(u) ** 3; y = 13 * np.cos(u) - 5 * np.cos(2 * u) - 2 * np.cos(3 * u) - np.cos(4 * u); return rot(np.stack([x / 34, (y + 2.5) / 34], 1) * s, a) + c
# ---------------------------------------------------------------- 티라노(왼쪽을 본다). 엉덩이가 (0, 0), 바닥은 -LEGH
Z = .93; LEGH = 45.5 * Z
def rex(hip, bow=0., head=0., jaw=0., tail=0., breath=0., arm=0., shut=0., lift=0., sh=0.):
    """bow: 허리를 숙이는 각, head: 머리의 각(+ 아래로) (라디안), jaw: 입"""
    B = [(38, 33, .4), (38.5, 25, 1.9), (35.5, 15.5, 3.6), (27, 7, 6.2), (15, 1.5, 9.8), (1, 1.0, 13.0), (-11, 5.0, 13.4 + breath), (-21.5, 13.5, 11.0 + breath * .5), (-28.0, 24.0, 8.0), (-32.5, 34.5, 6.8)]; P = []
    for i, (x, y, w) in enumerate(B): k = [0, 0, 0, 0, 0, .15, .55, .82, 1., 1.14][i]; q = rot([(x, y)], bow * k, (0, 0))[0]; q = q if i > 4 else rot([(x, y)], tail * (5 - i) / 5, (8, 1))[0]; P.append((*q, w))
    P = np.array(P); c = curve(P[:, :2], 14, False); w = curve(np.stack([np.arange(len(P)), P[:, 2]], 1), 14, False)[:, 1]; body = strip(c, w * .98, w * 1.02); J = P[-1, :2]; ha = bow * .42 + head; H = lambda q: put(q, J, ha); W_ = lambda q: [np.asarray(p) * Z + hip for p in q]
    teeth = [(-29.6, -2.5, 1)] + [v for i in range(6) for v in ((-28.6 + 3.1 * i, -4.5 + .1 * i, 1), (-27.3 + 3.1 * i, -2.5 - .12 * i, 1))]
    up = H(curve([(7, -5), (8.5, 3), (4, 9), (-3, 11.4), (-9.5, 12.4), (-13.4, 10.8), (-16.4, 8.2), (-21, 8.2), (-26.5, 8.0), (-30.6, 5.2), (-32.4, 1.2), (-31.6, -2.4, 1)] + teeth + [(-8, -3.6), (-5, -3.4), (0, -8)]))
    lo = H(put(curve([(3, 3), (-2, 1.6), (-12, .6 - 1.4 * min(jaw * 8, 1)), (-20, 1.0 - .8 * min(jaw * 8, 1)), (-25.0, 1.0, 1), (-26.6, -2.0), (-23, -5.0), (-14, -7.4), (-5, -8.4), (2, -8), (6, -3)]), (-3.5, -3.6), jaw))
    eye = [H(disc((-10.6, 6.7), 1.6, ry=1.75))] if shut < .5 else [H(np.vstack([curve([(-14.4, 5.2), (-11, 7.9), (-7.2, 5.3)], 8, False), curve([(-7.2, 5.3), (-11, 6.1), (-14.4, 5.2)], 8, False)]))]; eye += [H(disc((-28.4, 5.0), .6))]
    if jaw < .02: eye += [H(np.vstack([curve([(-31.5, -2.0), (-24, -3.4), (-15, -4.2), (-9, -2.8), (-6.2, .2)], 8, False), curve([(-6.2, .2), (-8.4, -3.9), (-15, -5.4), (-24, -4.4), (-31.5, -2.9)], 8, False)]))]
    def leg(dx, kx):
        g = -45.5 - lift; dx -= sh; h = A(1.5, -1); an = A(dx + 8.6, g + 14.2); kn, _ = ik(h, an, 21.5, 19.5, 1); ft = A(dx - .5, g + 2.7); th = limb([h + (2.5, 4), h + (0, -2), kn], [(0, 11.0), (.5, 12.2), (1, 11.4), (1.5, 9.4, 8.6), (2, 5.0)], .4); sn = limb([kn, an], [(0, 5.4), (.35, 5.4, 6.6), (.75, 3.9, 4.4), (1, 3.1)]); mt = limb([an, ft], [(0, 3.2), (.5, 2.8), (1, 3.0)])
        toe = [put(curve([(3.2, 2.2), (-1, 3.6), (-6.5, 2.7), (-10.8, 1.1), (-14.6, -2.6, 1), (-11.0, -1.4), (-8.6, -2.7, 1), (-6.6, -1.6), (-3.0, -2.7, 1), (0, -2.0), (3.4, -2.7, 1), (4.6, -.6)]), ft)]; return th + sn + mt + toe
    C = rot([(-20.5, 6.0)], bow * .72)[0]
    def hand(o, a): e_ = o + rot([(-1.6, -7.6)], a)[0]; w_ = e_ + rot([(-7.4, .8)], a)[0]; f = lambda b: put(curve([(0, 1.0), (-3.0, .9), (-5.4, -.7, 1), (-2.8, -.7), (0, -1.0)]), w_, a + b); return limb([o, e_, w_], [(0, 3.5), (.6, 2.5), (1, 2.1), (2, 1.45)], .25) + [f(-.42), f(.42)]
    r = dict(far=leg(-13, 1), farm=hand(C + (-4.2, 2.4), .34 + arm), body=body + [up, lo], near=leg(7, 0), narm=hand(C, arm), eye=eye); r = {k: W_(v) for k, v in r.items()}; r['J'] = J * Z + hip; r['tip'] = H(A((-32.4, 2.0)))[0] * Z + hip; r['h'] = A(1.5, -1) * Z + hip; return r
def rex_cut(S, r): S.cut(r['far'], DEEP, on='all'); S.cut(r['farm'], DEEP, on='all'); S.cut(r['body'], RED, on='all', fillet=1.2, holes=r['eye']); S.cut(r['near'], RED, on='all', join=[(r['h'][0] + 6.5, r['h'][1] + 5, 13.5)], fillet=1.2); S.cut(r['narm'], RED, on='all')
RX, GX = 105., 27.5
def rexpose(t):
    n = ease(t, 2.32, 2.92); st = damp(t, 2.10, 2.6, .13); up_ = 7. * ease(t, 1.78, 1.94) * (1 - lin(t, 1.98, 2.10) ** 2) if t < 2.10 else 0.; nz = sin(2 * pi * (t - 2.98) / .44) * ease(t, 2.96, 3.04) * (1 - ease(t, 3.46, 3.66)); sh = -7.5 * n
    return dict(hip=(RX + sh * Z, G0 + LEGH + up_ - 2.2 * st - 1.2 * n + .25 * nz), bow=.080 * n + .010 * nz, head=.12 * ease(t, 2.2, 2.4) + .30 * n - .040 * nz, jaw=.30 * ease(t, 1.86, 1.98) * (1 - ease(t, 2.26, 2.5)), tail=-.10 * sin(2 * pi * (t - 2.1) / 1.5) * ease(t, 2.1, 2.4), breath=.3 * sin(t * 5), arm=.12 * sin((t - 2.1) * 6) * ease(t, 2.1, 2.3), shut=t > 2.86, lift=(up_ * 0 - 2.2 * st - 1.2 * n) / Z, sh=sh)
# ---------------------------------------------------------------- 소녀
H = 60
def girl(S, t, heart_):
    back = ease(t, 1.30, 1.62) * (1 - ease(t, 2.5, 2.9)); near = ease(t, 2.55, 2.95); hop = 4 * 3.0 * lin(t, 2.12, 2.42) * (1 - lin(t, 2.12, 2.42)); br = .5 + .5 * sin(2 * pi * t / 1.1); bt = max(damp(t, .45, 0, .10), damp(t, .88, 0, .10), damp(t, 1.30, 0, .10)); op = ease(t, 1.34, 1.62)
    m = Man((GX - 1.2 * back + 1.0 * near, G0 + .498 * H + hop - .5 * bt), H, build='girl', hh=1.16, lean=2 - 9 * back + 5 * near, bend=6 + 2 * br - 6 * back, head=13 * (1 - op) - 20 * back + 1 * near); sw = .25 * sin(t * 4) + 1.2 * bt + 1.4 * ease(t, 1.62, 1.8) * (1 - ease(t, 2.0, 2.4)) - .9 * damp(t, 2.12, 1.6, .25)
    mix = lambda a, b, c: m.w((A(*a) * (1 - op) + A(*b) * op) * (1 - near) + A(*c) * near); q = mix((.080, .185), (.165, .235), (.225, .255)); f = mix((.092, .200), (.185, .285), (.245, .285)); hd = 'open' if op > .5 and near < .5 else 'flat'; wr = 48 * (1 - op) * (1 - near) + 22 * near
    S.cut(m.arm(to=f, hand=hd, wrist=wr, dx=.012)); S.cut(m.leg((GX + 3., G0 + 1.2 + hop), dx=.012, K=LEG['bare'])); fl = .02 * sin(t * 3) + .05 * back - .03 * damp(t, 2.12, 1.8, .2)
    skirt = m.on_hip(curve([(.046, .115), (.075, .02), (.122 + fl * .4, -.12), (.158 + fl, -.225, 1), (.08 + fl, -.247), (.0 + fl, -.238), (-.08 + fl, -.250), (-.150 + fl, -.222, 1), (-.120 + fl * .4, -.10), (-.080, .02), (-.046, .115)])); S.cut(m.torso() + m.leg((GX - 2.5, G0 + 1.2 + hop), dx=-.008, K=LEG['bare']) + m.headp('kid', 'girl', (sw,)) + [skirt], fillet=.9)
    S.cut(m.arm(to=q, hand=hd, wrist=wr, dx=-.004), join=[(*m.shoulder(), 2.6)])
    if heart_: heart_(m)
def draw(S, t):
    v = 1 - ease(t, 1.28, 1.80); z = 1 + .32 * v; S.view(GX + (75 - GX - 29 * v) / z, G0 + (50 - G0) / z, z); S.floor(G0); beat = 6.6 + 3.4 * pop(t, .45, .16, 3.) + 5.5 * pop(t, .88, .16, 3.) + 8. * pop(t, 1.30, .18, 3.) + .5 * sin(t * 7); g = ease(t, 1.60, 1.86); k = ease(t, 1.80, 2.04); c = None
    if t < 1.80 + 1e-6: c = A(0, 0)
    if t < 2.04:
        def inside(m):
            c = m.w((.092, .250)) * (1 - ease(t, .88, 1.40)) + m.w((.24, .280)) * ease(t, .88, 1.40); c = c * (1 - g) + A(98, 50) * g; s = beat * 1.32 / z * (1 - g) + 80 * g
            if k <= 0: S.cut(heart(c, s, .10 * sin(t * 6) * (1 - g)), RED, gap=GAP * .8, soft=1.5 * g)
            else: r = rex(**rexpose(t)); a, b = sdf(heart(c, s)), sdf(r['far'] + r['farm'] + r['body'] + r['near'] + r['narm']); d = a * (1 - k) + b * k; S.field(cv2.GaussianBlur(d, (0, 0), .3 + 11 * sin(pi * k) ** 1.5), RED, soft=1.5 * (1 - k))
        girl(S, t, inside if t < 1.45 else None)
        if t >= 1.45: inside(Man((GX, G0 + .498 * H), H, build='girl', hh=1.16))
    else: rex_cut(S, rex(**rexpose(t))); girl(S, t, None)
if __name__ == '__main__': play('c04-dino', DUR, draw)
