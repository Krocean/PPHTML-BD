"""3장(2월 올림픽 하프파이프): 도톰한 재킷에 헬멧과 고글을 쓴 보더가 눈밭에 주저앉아 있다가 고개를 들고, 무릎을 짚고 비틀 일어난다. 벽을 타고 크게 날아 한 바퀴 돌고 내려선다. 보드를 세워 짚고 금메달을 얼굴 앞에 들어 보인다. 빨강 = 보드"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from ink import *
SIZE_ = 'wide'; DUR = 4.5; TG, TL, TD, TB, TM = 1.56, 2.08, 2.80, 3.26, 3.52; SO = 2.97                            # 미끄러지기, 벽 끝을 떠남, 내려섬, 보드를 세움, 메달을 듦
CUES = [(.04, 'crash'), (.78, 'rise'), (2.08, 'launch'), (2.80, 'land'), (3.24, 'stamp'), (3.50, 'medal'), (3.66, 'cheer')]
H, FL = 72., 6.4; BT = 2.1; SOLE = 3.65; PV = .30 * H; X0, X1, X2, RW, PH, LF = 64., 74., 97., 46., 74., 6.0; LB = 59.                     # BT 보드 두께, X0 앉은 자리, X1 내려서는 자리, X2 벽이 휘기 시작하는 곳
GOLD, GOLD2, WHITE = (1., .60, .10), (.70, .32, .03), (1., .97, .90)
# ---------------------------------------------------------------- 옷: 똑바로 선 몸(엉덩이 (0,0), 키 1)의 윤곽
JKT = [(.112, -.085, 1), (.120, -.045), (.113, .000), (.121, .045), (.113, .090, 1), (.123, .135), (.115, .180, 1), (.118, .225), (.098, .275), (.066, .312), (.056, .338, 1), (-.050, .350, 1), (-.068, .318), (-.098, .285), (-.120, .235), (-.117, .180, 1), (-.127, .135), (-.117, .090, 1), (-.124, .045), (-.114, .000), (-.121, -.045), (-.114, -.085, 1)]
BAND = [(.122, -.128, 1), (.133, -.100), (.124, -.068, 1), (.0, -.080), (-.126, -.068, 1), (-.136, -.100), (-.124, -.128, 1), (0, -.138)]
F = Fig(H, 'f', torso=JKT, head=1.0, hs=1.22, neck=.030, foot=1.26, ln=dict(th=.236, sh=.232, ua=.166, fa=.142, nl=.056, shoulder=(-.004, .262)))
tr = lambda q: curve(q, 6) - PIV
HELM = [(.400, .690, 1), (.462, .790), (.415, .955), (.27, 1.085), (.05, 1.145), (-.20, 1.115), (-.41, 1.005), (-.545, .825), (-.585, .625), (-.555, .440), (-.475, .305), (-.355, .225), (-.215, .205, 1), (-.150, .300), (-.075, .400), (.035, .460), (.130, .520), (.185, .600), (.195, .690, 1)]
GOG = [(.170, .705, 1), (.330, .735), (.470, .725), (.545, .650), (.548, .525), (.490, .430), (.380, .400), (.290, .435), (.185, .500, 1)]; LENS = [(.262, .655), (.350, .678), (.440, .668), (.492, .615), (.492, .540), (.448, .478), (.378, .458), (.310, .486), (.262, .535)]
BOOT = [(-.30, -.27, 1), (-.335, -.08), (-.29, .10), (-.20, .22), (.0, .28), (.20, .24), (.42, .11), (.66, .04), (.800, -.07), (.80, -.27, 1)]
# ---------------------------------------------------------------- 자리: 보드 가운데가 지나는 길
def wall(s):
    """눈길을 따라 s 만큼 간 자리와 기운 각"""
    if s <= X2: return A_(s, FL), 0.
    p = min((s - X2) / RW, rad(PH)); return A_(X2 + RW * math.sin(p), FL + RW * (1 - math.cos(p))) + rot((0, LF * ease(p, 0, .5)), math.degrees(p)), math.degrees(p)
LIP = A_(X2 + RW * math.sin(rad(PH)), FL + RW * (1 - math.cos(rad(PH)))); C0 = wall(999.)[0] + rot((0, PV), PH); C1 = A_(X1 + 3, FL + PV); TA = TD - TL; VY = (C1[1] - C0[1] + 230 * TA * TA) / TA
def where(t):
    """몸 가운데(보드에서 PV 위)의 자리와 도는 각"""
    if t < TL: p, a = wall(X0 + (X2 - X0 + RW * rad(PH)) * into(t, TG, TL, 1.75)); return p + rot((0, PV), a), a
    if t < TD: u = t - TL; return A_(C0[0] + (C1[0] - C0[0]) * u / TA, C0[1] + VY * u - 230 * u * u), PH + (360 - PH) * min(u / (TA * .97), 1)
    return A_(X1 + 3 * (1 - out(t, TD, TD + .30)), FL + PV), 0.
# ---------------------------------------------------------------- 자세(보드 가운데가 (0, 0). x, y = 엉덩이 자리 / 키, n f = 두 발의 앞뒤 자리 / 키)
K = [(0., dict(x=-.215, y=.118, lean=0, bend=22, head=24, na=(-36, -14, -46), fa=(-30, -2, -40), n=.115, f=-.095, kn=0., kf=0., gr=0.)),
     (.16, dict(x=-.215, y=.108, lean=4, bend=26, head=38), 'o'), (.56, dict(x=-.215, y=.110, lean=2, bend=24, head=36)),
     (.78, dict(x=-.215, y=.115, lean=-3, bend=8, head=-10, na=(-38, -10, -34), fa=(-32, 2, -28))),
     (1.00, dict(x=-.150, y=.195, lean=36, bend=16, head=-14, na=(-42, -76, -62), fa=(-50, -80, -66), kn=0., kf=0.), 'i'),
     (1.22, dict(x=-.055, y=.335, lean=48, bend=14, head=-24, na=(-110, -60, -40), fa=(-96, -70, -80), kn=1., kf=1.)),
     (1.34, dict(x=-.070, y=.350, lean=36, bend=16, head=-4, kn=.9, kf=.9)),
     (1.52, dict(x=.000, y=.440, lean=10, bend=2, head=-8, na=(-22, 8, 12), fa=(-160, -186, -190), kn=0., kf=0.), 'o'),
     (1.74, dict(x=-.01, y=.325, lean=40, bend=14, head=-34, na=(-24, 6, 10), fa=(-160, -196, -200), n=.150, f=-.130)),
     (2.08, dict(x=-.02, y=.300, lean=22, bend=14, head=-10, na=(20, 52, 56), fa=(-186, -226, -230))),
     (2.24, dict(x=-.03, y=.275, lean=52, bend=24, head=-14, na=(-70, -60, -60), fa=(-222, -250, -250), n=.140, f=-.110, gr=1.)),
     (2.58, dict(x=-.03, y=.275, lean=52, bend=24, head=-20, na=(-70, -60, -60), fa=(-226, -254, -254), gr=1.)),
     (2.78, dict(x=-.01, y=.370, lean=16, bend=8, head=-10, na=(-20, 4, 10), fa=(-168, -196, -200), gr=0.)),
     (2.90, dict(x=-.02, y=.305, lean=42, bend=20, head=-26, na=(-22, 0, 6), fa=(-158, -184, -190)), 'o'),
     (3.06, dict(x=-.01, y=.360, lean=16, bend=8, head=-6, na=(-50, -10, 0), fa=(-150, -170, -176), n=.125, f=-.112)),
     (3.26, dict(x=.0, y=.505, lean=-1, bend=-2, head=0, na=(-66, 20, 34), fa=(-146, -178, -184), n=.108, f=-.112), 'o'),
     (3.52, dict(x=.0, y=.505, lean=-4, bend=-4, head=-8, na=(-30, 58, 70), fa=(-148, -181, -184)), 'b'),
     (4.50, dict(x=.0, y=.505, lean=-4, bend=-4, head=-8, na=(-30, 58, 70), fa=(-148, -181, -184)))]
def pose(t):
    """똑바로 선 틀에서 자세를 잡는다. f.M(점들) 이 창의 자리로 보낸다(도는 몸을 통째로 돌린다)"""
    q = poses(t, *K); f = F; on = 1 - ease(t, 3.00, 3.12) + 1.1 * math.sin(math.pi * float(np.clip((t - SO) / .15, 0, 1))); an = SOLE + BT * on; wob = 5 * math.sin((t - 1.02) * 21) * ease(t, 1.05, 1.15) * (1 - ease(t, 1.40, 1.54)); br = .8 * math.sin(t * 6) * (1 if t < .7 or t > 3.6 else 0)
    B = dict(at=(0, 0), hip=(q['x'], q['y']), lean=q['lean'] + wob * .6 + br * .5, bend=q['bend'], head=q['head'] - wob + br, na=q['na'], fa=q['fa'], nf=(q['n'] * H, an, 0), ff=(q['f'] * H, an, 0)); f.pose(**B)
    kn, kf = f.nleg[1], f.fleg[1]; nh = (*(kn + (-1.5, 4.0)), -35); fh = (*(kf + (-.5, 4.0)), -35); w = max(q['kn'], q['gr'])
    if q['gr'] > .01: nh = (f.sh[0] * .55 + 3, BT + 5.0, -88)
    f.pose(**B, nh=nh, nw=w, fh=fh, fw=q['kf']); f.c, f.a = where(t); f.M = lambda p: rot(np.asarray(p, float) - (0, PV), f.a) + f.c; f.on = on; f.t = t; return f
move = lambda f, piece: [(q[0], f.M(q[1]), *q[2:]) for q in piece]
# ---------------------------------------------------------------- 물건
def board(p, a, w):
    """보드. w: 보이는 너비의 절반(1.05 = 옆에서 본 얇은 판, 5 = 판을 다 보인다)"""
    u = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 81)); x = u * LB / 2; tip = 1.2 * w + .5; e = np.clip((np.abs(x) - (LB / 2 - tip)) / tip, 0, 1); r = w * (.86 + .14 * np.clip(np.abs(u) / .78, 0, 1) ** 2) * np.sqrt(1 - e * e); y = 4.0 * np.clip((np.abs(u) - .70) / .30, 0, 1) ** 1.8 * np.clip((3.2 - w) / 2, 0, 1); return place([P(np.concatenate([np.stack([x, y + r], 1), np.stack([x, y - r], 1)[::-1]]))], p, a)
def binding(p, a, w):
    """판 위의 바인딩 둘"""
    o = []
    for s in (-1, 1): y = s * 9.5 - 1.5; o += [box(y - 2.6, -w * .62, y + 2.6, w * .62, 1.3)] + [X(np.array([(y + v - .28, -w), (y + v + .28, -w), (y + v + .28, w), (y + v - .28, w)])) for v in (-.95, .95)]
    return place(o, p, a)
def ribbon(p, w): d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-9); return P(np.concatenate([p + n * w, (p - n * w)[::-1]]))
disc_ = lambda c, r: np.stack([c[0] + r * np.cos(np.linspace(0, 2 * math.pi, 40)), c[1] + r * np.sin(np.linspace(0, 2 * math.pi, 40))], 1)
star = lambda c, r: np.array([c + rot((r if i % 2 == 0 else r * .45, 0), 90 + 36 * i) for i in range(10)])
# ---------------------------------------------------------------- 보더
def leg(f, w):
    """통 넓은 바지 한쪽(부츠 위에서 접힌다)과 부츠"""
    a, k, b, fo = getattr(f, w + 'leg'); h = H; d = (b - k) / (np.linalg.norm(b - k) + 1e-9); n = A_(-d[1], d[0]); m = lerp(k, b, .5); e = lerp(k, b, 1.) + d * .2; o = [along([a, lerp(a, k, .5), k], ((0, .080 * h), (.5, .075 * h), (1, .064 * h)), 12), P(curve([k + n * .063 * h, m + n * .061 * h, e + n * .067 * h, (*(e + n * .069 * h + d * .4), 1), e + d * 1.3, (*(e - n * .069 * h + d * .4), 1), e - n * .067 * h, m - n * .063 * h, k - n * .063 * h]))]
    return o, [P(b + rot(curve(BOOT, 5) * f.L['foot'] * h * f.fs, fo)), along([b, lerp(b, k, .42)], .050 * h, 6)]                          # 부츠 목은 정강이를 따라 기운다
SLV = (.050, .054, .046, .050, .041)
def sleeve(f, w):
    a, e, b, _ = getattr(f, w + 'arm'); h = H; return [along([a, e], ((0, .050 * h), (.30, .055 * h), (.55, .048 * h), (.8, .054 * h), (1, .049 * h)), 14), along([e, b], ((0, .049 * h), (.35, .053 * h), (.62, .046 * h), (.85, .047 * h), (1, .041 * h)), 14)]
def glove(f, w, kind, flip=1): a, e, b, g = getattr(f, w + 'arm'); return place([(q[0], q[1] * (1, flip), *q[2:]) for q in hand(kind)], b, g, f.L['hand'] * H * f.hs)
def rider(c, t):
    f = pose(t); v = (where(t)[0] - where(max(t - .06, 0))[0]) / .06; f = pose(t); m = lambda q: move(f, q); up = ease(t, 3.04, TB)
    # 보드: 발밑 -> 날 때 판이 보이게 비틀고 -> 내려선 뒤 뒤로 빼서 등 뒤에 세운다
    tw = ease(t, 2.10, 2.28) * (1 - ease(t, 2.60, 2.76)); w = 1.08 + 3.5 * tw; sit = 1 - ease(t, .9, 1.2)
    if t <= SO: p = f.M((0, BT / 2 - .3 * tw)); a = f.a + 3 * sit; c.put(board(p, a, w), RED, paper=True, rim=.26)
    else: a = -90 * up; end = A_(X1 + LB / 2 - 42.5 * ease(t, SO, 3.12) - 12.5 * up, FL + BT / 2 * (1 - up) + .3 * up); p = end + rot((-LB / 2, 0), a); w = 1.08 + 4.5 * ease(t, 3.08, TB); c.put(board(p, a, w), RED, paper=True, rim=.26); w > 3 and c.put(binding(p, a, w))
    grab = t > 3.24; fk = 'fist' if t > 1.05 else 'flat'; nk = 'grip' if t > 3.14 else ('fist' if t > .95 else 'soft'); near = m(sleeve(f, 'n') + glove(f, 'n', nk))
    c.put(m(sleeve(f, 'f') + glove(f, 'f', 'grip' if grab else fk, -1 if grab else 1)), gap=.4 if grab else 0.); hip = [(f.M(f.hip), .13 * H)]
    pf, bf = leg(f, 'f'); pn, bn = leg(f, 'n'); c.put(m(bf)); c.put(m(pf), gap=.35, over=m(bf)); c.put(m(bn), gap=.5, over=m(pf + bf)); c.put(m(pn), gap=.5, over=m(pf + bf + bn), free=hip)
    r0 = f.hd(np.array([(-.46, .36)]) - PIV)[0]; r1 = f.M(r0); b0 = rot(A_(-.93, -.12), f.a - f.head); g = A_(-.10, -1.) - np.clip(v * .016, -1.6, 1.6) + (.22 * math.sin(t * 5), 0); g = g / (np.linalg.norm(g) + 1e-9); tail = path([r1 - b0 * 1.5, r1 + b0 * 2.2, r1 + b0 * 3.4 + g * 4.2, r1 + b0 * 3.0 + g * 11.5], 5)
    c.put([T(tail, np.interp(np.linspace(0, 1, len(tail)), (0, .25, .62, 1), (1.3, 1.9, 1.75, .25)))])
    c.put(m(f.neckp() + [P(f.hd(face('f', .0)))])); c.put(m(f.body()), gap=.0); c.put(m([P(f.skin(curve(BAND)))]), gap=.38, over=m(f.body() + pn + pf))
    for y in (.090, .180): c.put(m([T(f.skin([(x, y - .010 * (1 - (x / .1) ** 2)) for x in np.linspace(-.100, .098, 12)]), .13)]), c.lit, paper=False)                                           # 누빈 줄
    c.put(m([P(f.hd(tr(HELM)))]), gap=.34); c.put(m([P(f.hd(tr(GOG)))]), gap=.30); c.put(m([P(f.hd(tr(LENS)))]), CREAM, paper=False); c.put(m([T(f.hd(np.array([(.12, .60), (-.18, .635), (-.56, .66)]) - PIV), .13)]), c.lit, paper=False)
    if t > TB - .12: medal(c, f, t, near)
    else: c.put(near, gap=.42, free=[(f.M(f.sh), .055 * H)])
    return f
def medal(c, f, t, near):
    k = ease(t, TB - .12, TB + .06); hnd = f.M(f.narm[2] + rot((.42 * f.L['hand'] * H * f.hs, 0), f.narm[3])); d = rot((1, 0), f.narm[3]); q = hnd + A_(0, 1) * 6.9 * k + d * .7; r = 6.8 * k; n1, n2 = (f.M(f.skin([v])[0]) for v in ((.046, .326), (.004, .334)))
    U = np.linspace(0, 1, 26)[:, None]; L = lambda a, sag, ex: ribbon(a * (1 - U) + (q + (ex, -r * .3)) * U - np.array([0, 1.]) * 4 * sag * U * (1 - U), .80); c.put(near, gap=.42, free=[(f.M(f.sh), .055 * H)])
    for v in ((n2, 15.5 * (.5 + .5 * k), 1.4), (n1, 12.2 * (.5 + .5 * k), -1.2)): c.put([L(*v)], BAND_, rim=.28, paper=True)
    glove_ = m_(f, glove(f, 'n', 'grip')); c.put(glove_, gap=.30, free=[(f.M(f.narm[2]), .034 * H)])
    c.put([O(q, r)], GOLD, rim=.45, paper=True); c.put([O(q, r * .78), X(disc_(q, r * .68))], GOLD2, paper=True); c.put([P(star(q, r * .46))], GOLD2, paper=True); a = f.narm[3]
    c.put(place([T([(.42, .20), (.62, .42)], (.085, .070)), T([(.50, -.18), (.72, -.02)], (.075, .062))], f.M(f.narm[2]), a, f.L['hand'] * H * f.hs))                                                       # 메달을 쥔 엄지와 손가락
    gl = ease(t, TM, TM + .1) * (.55 + .45 * math.sin((t - TM) * 7)); c.light([O(q + (-r * .36, r * .40), r * .19)], WHITE, a=.95 * gl, blur=.3, under=False)
BAND_ = (.90, .52, .18); m_ = move
def glow(c, q, r, col, a, n=16):
    for i in range(n): c.put([O(q, r * (1 - i / n))], col, a=a * 2 * (i + 1) / n / n, paper=False)
# ---------------------------------------------------------------- 그림
def cam(t):
    z = keys(t, (0, 1.46), (.80, 1.42), (1.52, 1.10), (2.02, .93), (2.62, .93), (3.10, 1.06), (3.60, 1.10), (4.5, 1.12)); x = keys(t, (0, X0 - 6), (.80, X0 - 6), (1.52, X0 + 5), (2.02, 94.), (2.62, 80.), (3.10, 72.), (3.60, 70.5), (4.5, 70.5)); s = t - TD; k = 1.4 * math.exp(-s / .10) * math.cos(2 * math.pi * 9 * s) if s > 0 else (.8 * math.exp(-t / .10) * math.cos(2 * math.pi * 9 * t))
    return x, FL + (50 - FL) / z + k, z
RNG = np.random.default_rng(5); FLK = [(RNG.uniform(-10, 160), RNG.uniform(0, 110), RNG.uniform(.45, 1.0), RNG.uniform(5, 11), RNG.uniform(0, 6)) for _ in range(34)]
XL = 34.; PIPE = np.concatenate([[(-60, LIP[1]), (XL - RW * math.sin(rad(PH)), LIP[1])], [(XL - RW * math.sin(p), FL + RW * (1 - math.cos(p))) for p in np.linspace(rad(PH), 0, 16)], [(X2 + RW * math.sin(p), FL + RW * (1 - math.cos(p))) for p in np.linspace(0, rad(PH), 16)], [(LIP[0], LIP[1]), (260, LIP[1])]])
def puff(c, x, t, s=1., n=9, seed=1, dur=.62, off=5.):
    """튀어 오른 눈: 하얀 종이 뭉치가 양옆으로 낮게 퍼졌다 스러진다"""
    if not 0 < t < dur: return
    g = np.random.default_rng(seed); u = out(t, 0, dur, 2.2); A, B = [], []
    for i in range(n):
        sg = 1 if i % 2 else -1; d, h, z = (4 + 13 * g.random()) * s, (2 + 8 * g.random()) * s, (1.5 + 2.1 * g.random()) * s; r = z * math.sin(math.pi * min(.22 + .78 * u, 1)); q = (x + sg * (off + d * u), FL + r * .3 + h * math.sin(math.pi * min(u * .9 + .1, 1)))
        if r > .12: A.append(O(q, r))
    A and c.put(A, (1., .985, .95), rim=.24, paper=False)
def draw(t):
    c = Cv((.66, .42, .19), ss=1.5); c.lit = np.array([1., .93, .72], np.float32); c.cam = cam(t); mid = c.cam[0]; c.halo((mid, 46), 74, col=(1., .93, .74), a=.97, k=2.3)
    for x, y, r, v, p in FLK: c.put([O(((x + 1.8 * math.sin(t * 1.6 + p)), (y - v * t) % 112), r)], (1., .98, .93), a=.95, paper=False)
    if t > TB: f = pose(t); k = ease(t, TM - .10, TM + .14); q = f.M(f.narm[2] + rot((.42 * f.L['hand'] * H * f.hs, 0), f.narm[3])) + (.8, 6.6); glow(c, q, (19 + .5 * math.sin(t * 5)) * (.6 + .4 * k), AMBER, 1.5 * k)
    pipe = lambda: (c.put([P(np.concatenate([PIPE, [(260, -60), (-60, -60)]]))]), c.put([T(PIPE, .62)], (1., .97, .88), paper=False)); up = TG + .1 < t < TL + .12; up or pipe(); puff(c, X0 - .20 * H, t + .12, 1.35, 16, 3, .75, 11.); puff(c, X1 + 1, t - TD, 1.35, 20, 5, .60, 15.)
    rider(c, t); up and pipe()
    return c
if __name__ == '__main__': write('c03-fall', DUR, draw)
