"""일곱 사람. 문의 보랏빛 속에서 한 줄로 걸어 나와(처음 1.2초) 부채처럼 벌어지고, 4.0초(여덟 박) 군무를 되풀이한다. 여섯은 같은 순간 같은 쪽으로 같은 동작을 하고 가운데 한 사람만 의자에서 따로 움직인다.
빛은 뒤에서만 세게 온다: 검은 몸에 금빛 테두리(실루엣). 4장과 같은 카메라, 투명 배경
  python seven.py --try 0 .3 .6 1.2 ...   -> look/c04-seven-try.jpg (film/p04.png 위에 얹은 모습)
  python seven.py                         -> film/c04-seven/0000.png ... 0155.png (RGBA, 화면의 2배), look/c04-seven.mp4"""
import sys, os, math, time, subprocess; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes', Y + '/scenes/p04']
import numpy as np, cv2, bpy, k26 as K, actors as A, dancer as DN, p04
from actors import ease, REST, _fill
FPS, INTRO, LOOP, BEAT = 30, 1.2, 4.0, .5; N = round((INTRO + LOOP) * FPS); BOX = (672, 452, 1016, 608); W, H = 2560, 1440; SUB, SPP = 2, 6; GOLD = (1., .74, .44); DOOR, DGAIN = (.46, .30, 1.), .46
def place(x, y, d): return np.array([p04.CX + (x - 640) / p04.F * d, p04.CY + d, p04.HC - (y - p04.HOR) / p04.F * d])

# ---------------------------------------------------------------- 자세의 낱말. 모두 오른손잡이로 적고 mir 로 뒤집는다
def swap(v, f=lambda x: x): return dict(r=f(v['l']), l=f(v['r'])) if isinstance(v, dict) else dict(r=f(v), l=f(v))
def mir(p):
    q = {}
    for n, v in p.items(): q[n] = swap(v) if n in ('arms', 'hands') else swap(v, lambda x: (-x[0],) + tuple(x[1:])) if n == 'feet' else (-v[0],) + tuple(v[1:]) if n == 'hip' else (v[0], -v[1]) if n == 'lean' else (v[0], -v[1], -v[2]) if n == 'head' else -v if n in ('twist', 'yaw') else v
    return q
def ft(rx, lx, ry=0., ly=0., rp=0., lp=0., rz=0., lz=0.): return dict(r=(rx, ry, rz, rp), l=(lx, ly, lz, lp))
ready = dict(arms=(6, 17, 26, 10), hip=(0, 0, -.030), lean=(3, 0), twist=0., yaw=0., head=(0, 0, 0), feet=ft(.085, -.085), hands='open')
P = dict(
    sky=dict(arms=dict(r=(172, 12, 6, 0), l='hips'), hip=(.050, 0, -.038), lean=(-2, -9), twist=8., yaw=6., head=(-16, 8, 10), feet=ft(.095, -.135, lp=-34), hands=dict(r='point', l='fist')),
    vee=dict(arms=(160, 38, 8, 0), hip=(0, .01, -.030), lean=(-9, 0), twist=0., yaw=0., head=(-22, 0, 0), feet=ft(.135, -.135), hands='open'),
    wide=dict(arms=(6, 94, 10, 0), hip=(.030, 0, -.055), lean=(2, -5), twist=14., yaw=0., head=(-4, 0, -22), feet=ft(.150, -.130), hands='open'),
    bow=dict(arms=dict(r=(10, 93, 4, 0), l=(72, 66, 128, 0)), hip=(-.050, 0, -.070), lean=(2, 10), twist=-12., yaw=0., head=(0, 0, -46), feet=ft(.200, -.090), hands='fist'),
    slash=dict(arms=dict(r=(150, 58, 6, 0), l=(-16, 50, 10, 0)), hip=(-.050, 0, -.050), lean=(2, 12), twist=10., yaw=0., head=(-10, -8, -20), feet=ft(.200, -.085, rp=-26), hands='open'),
    cross=dict(arms='cross', hip=(.036, 0, -.020), lean=(-7, -3), twist=-8., yaw=0., head=(10, 10, 0), feet=ft(.105, -.125), hands='fist'),
    hat=dict(arms=dict(r='head', l=(-14, 46, 14, 0)), hip=(-.052, 0, -.044), lean=(8, 9), twist=-14., yaw=-8., head=(20, 12, 10), feet=ft(.075, -.110, rp=-36), hands='open'),
    low=dict(arms=dict(r=(46, 34, 84, 30), l=(20, 52, 60, 20)), hip=(0, -.050, -.180), lean=(32, 0), twist=0., yaw=0., head=(4, 0, 0), feet=ft(.160, -.160), hands='fist'),
    kneel=dict(arms=dict(r=(122, 64, 4, 0), l=(22, 18, 70, 30)), hip=(0, -.020, -.232), lean=(2, 6), twist=-10., yaw=0., head=(-8, 0, -30), feet=ft(.110, -.070, ry=.15, ly=-.24, lp=-60), hands=dict(r='open', l='fist')),
    lunge=dict(arms=dict(r=(26, 58, 112, 0), l=(8, 100, 4, 0)), hip=(.120, 0, -.100), lean=(4, -7), twist=-12., yaw=0., head=(0, 0, 34), feet=ft(.255, -.110), hands=dict(r='fist', l='open')),
    back=dict(arms=dict(r=(-34, 34, 18, 0), l=(112, 20, 118, 0)), hip=(.020, .060, -.060), lean=(-22, -4), twist=12., yaw=10., head=(-20, 0, 14), feet=ft(.080, -.140, ry=.07, ly=-.05), hands='open'),
    heart=dict(arms=dict(r=(40, -6, 122, 30), l=(4, 26, 20, 0)), hip=(.040, 0, -.030), lean=(6, -4), twist=10., yaw=0., head=(18, 10, 10), feet=ft(.090, -.110), hands=dict(r='fist', l='open')),
    down=dict(arms=dict(r=(20, 72, 8, 0), l=(58, 16, 116, 20)), hip=(-.040, 0, -.085), lean=(14, 14), twist=-10., yaw=0., head=(12, 0, -28), feet=ft(.190, -.110), hands='open'),
    ready=ready)
KN = dict(to_r=(.074, .205, .030, 1.), to_l=(-.074, .205, .030, 1.), in_r='p', in_l='p', el_r=(.85, -.4, -.2), el_l=(-.85, -.4, -.2))
SEAT = .455                                                                                   # 의자 앉는 곳의 높이(m)
def seat(arms=None, lean=(6, 0), head=(0, 0, 0), twist=0., feet=None, hunch=6., hands='open', knee='rl'):
    """앉은 자세. knee 에 적은 손은 무릎에 놓인다"""
    d = dict(hip=(0, -.215, SEAT / 1.78 + .062 - .490), lean=lean, head=head, twist=twist, yaw=0., hunch=hunch, feet=feet or ft(.115, -.115, ry=.02, ly=.02), hands=hands, arms=arms or ready['arms'])
    for c in knee: d.update({f'to_{c}': KN['to_' + c], f'in_{c}': 'p', f'el_{c}': KN['el_' + c]})
    return d
Z = dict(ready=seat(lean=(20, 0), head=(-8, 0, 0)), sky=seat(dict(r=(168, 16, 6, 0), l=(6, 17, 26, 10)), (-2, -8), (-18, 8, 8), 8., hands=dict(r='point', l='open'), knee='l'), open=seat((26, 84, 14, 0), (-12, 0), (-14, 0, 0), 0., ft(.150, -.115, ry=.20, ly=.0, rp=16), 0., knee=''),
         drop=seat((52, 2, 22, 0), (44, 0), (18, 0, 0), 0., ft(.155, -.155, ry=.03, ly=.03), 16., knee=''), side=seat(dict(r=(6, 17, 26, 10), l=(12, 92, 6, 0)), (6, 12), (0, 0, 34), -16., ft(.120, -.150, ry=.03, ly=.10), knee='r'),
         hit=seat(dict(r=(126, 46, 74, 0), l=(6, 17, 26, 10)), (4, -13), (-6, 12, 12), 14., ft(.165, -.100, ry=.12, ly=-.02), 0., hands=dict(r='open', l='open'), knee='l'))

def at_(c, p, el, grip='open', d=(0, 0, -1, 0, 1, 0), fr='p'): return {f'to_{c}': (*p, 1.), f'in_{c}': fr, f'el_{c}': el, f'grip_{c}': grip, f'dir_{c}': d}
def pocket(c): g = 1 if c == 'r' else -1; return at_(c, (g * .098, .034, .012), (g * .90, -.50, -.1), 'fist', (g * .12, .10, -1, 0, 1, 0))
IDLE = [  # 왼쪽부터. 같은 자세는 하나도 없다
    dict(arms=dict(r='hips', l=(4, 12, 20, 0)), hip=(.052, 0, -.014), lean=(-2, -7), twist=8., head=(-6, 8, 18), feet=ft(.070, -.150, ly=.05), yaw=8.),
    dict(**pocket('r'), **pocket('l'), hip=(-.034, 0, -.010), lean=(4, 5), hunch=7., twist=0., head=(10, -9, -10), feet=ft(.120, -.075)),
    dict(arms='cross', hands='fist', hip=(-.046, 0, -.012), lean=(-5, 5), twist=-6., head=(-8, -6, 12), feet=ft(.150, -.062, ry=.05)),
    dict(**at_('r', (.020, .262, .070), (.85, -.2, -.3), 'fist', (-.6, .5, -.5, 0, .3, 1)), **at_('l', (-.020, .268, .062), (-.85, -.2, -.3), 'open', (.6, .5, -.4, 0, .3, 1)), hip=(0, -.215, SEAT / 1.78 + .062 - .490), lean=(30, 0), hunch=6., head=(-16, 0, 0), feet=ft(.150, -.135, ry=.03, ly=.0)),
    dict(arms=dict(r=(58, 16, 128, 14), l=(4, 9, 16, 0)), **pocket('l'), hip=(.042, 0, -.012), lean=(0, -5), twist=10., yaw=-10., head=(8, 10, -16), feet=ft(.060, -.140, ly=.06)),
    dict(**at_('r', (.092, .118, -.118), (.95, -.3, .2), 'open', (0, .3, -1, -1, 0, 0)), **at_('l', (-.092, .118, -.118), (-.95, -.3, .2), 'open', (0, .3, -1, 1, 0, 0)), hip=(0, -.070, -.070), lean=(38, 0), twist=0., head=(-14, 0, -12), feet=ft(.150, -.150)),
    dict(arms=dict(r=(-6, 14, 26, 0), l=(6, 14, 34, 0)), **pocket('l'), hip=(-.020, 0, -.012), lean=(-4, 3), yaw=36., twist=10., head=(-4, 4, -34), feet=ft(.075, -.075, ry=-.05, ly=.06))]

# ---------------------------------------------------------------- 자세 섞기
def full(p): q = {a: b for a, b in REST.items()}; _fill(q, p); return q
def mix(a, b, w, wf=None):
    """두 자세 사이. 손이 몸의 한곳에 닿는 자세(to_)는 닿는 자리를 지킨 채 무게만 옮긴다"""
    wf = w if wf is None else wf; q = {}
    for n in a:
        x, y = a[n], b[n]
        if isinstance(x, str): q[n] = x if (w < .5) else y; continue
        k = wf if n[:4] == 'foot' or n in ('hip', 'yaw') else w
        if n[:3] == 'to_': xa, ya = np.asarray(x, float), np.asarray(y, float); u = min(max(k, 0), 1); wt = xa[3] * (1 - u) + ya[3] * u; p0 = ya[:3] if xa[3] < .01 else xa[:3] if ya[3] < .01 else xa[:3] * (1 - u) + ya[:3] * u; q[n] = (*p0, wt); continue
        q[n] = float(x + (y - x) * k) if np.ndim(x) == 0 else tuple(np.asarray(x, float) * (1 - k) + np.asarray(y, float) * k)
    for c in 'rl':
        ta, tb = a['to_' + c][3], b['to_' + c][3]
        if ta > .01 or tb > .01:
            s = a if tb < .01 else b if ta < .01 else (a if w < .5 else b); q['in_' + c] = s['in_' + c]; q['el_' + c] = s['el_' + c]; q['dir_' + c] = tuple(np.asarray(s['dir_' + c], float) * min(q['to_' + c][3], 1))
        d = math.dist(a['foot_' + c][:2], b['foot_' + c][:2]); up = math.sin(math.pi * min(max(wf, 0), 1)) * min(d / .10, 1)
        if d > .02 and 0 < wf < 1: f = list(q['foot_' + c]); f[2] += .036 * up; f[3] -= 22 * up; q['foot_' + c] = tuple(f)
    return q
def snap(u): u = min(max(u, 0), 1); s = 1.15; v = u - 1; return 1 + (s + 1) * v ** 3 + s * v ** 2            # 빠르게 꽂히고 살짝 넘쳤다 돌아온다
def track(keys, b):
    """keys = [(박, 자세, 걸리는 박) ...], 첫 자세는 0박"""
    q = keys[0][1]
    for tb, p, du in keys[1:]:
        u = (b - tb + du) / du
        if u > 0: q = mix(q, p, snap(u), ease(u))
    return q

# ---------------------------------------------------------------- 사람들: 자리(px, px, 거리 m), 옷, 안무
INK, IVO, WINE, NAVY, ASH, COAL, SAND = (.030, .027, .034), (.62, .56, .47), (.26, .016, .026), (.026, .042, .110), (.17, .155, .16), (.014, .013, .016), (.46, .40, .33)
CREW = [  # x, y, 거리, 뒤집기, 옷
    dict(at=(746, 583.0, 30.8), m=1, w=dict(h=1.80, cut='coat', legs='slim', hair='part', top=INK, inner=INK, bottom=COAL), one='sky', two='slash', three='lunge', hit='slash', low='down', o=0),
    dict(at=(780, 591.5, 28.4), m=0, w=dict(h=1.74, cut='hood', legs='wide', hair='beanie', top=INK, inner=INK, bottom=INK, bag=COAL), one='heart', two='vee', three='kneel', hit='kneel', low='low', o=1),
    dict(at=(813, 582.5, 31.0), m=0, w=dict(h=1.83, cut='blazer', legs='straight', hair='mid', top=COAL, inner=INK, bottom=INK), one='cross', two='sky', three='wide', hit='vee', low='hat', o=2),
    dict(at=(846, 591.0, 28.6), m=0, seat=1, w=dict(h=1.80, cut='bomber', legs='slim', hair='swept', top=WINE, inner=INK, bottom=INK, wrap='l'), o=3),
    dict(at=(880, 582.0, 31.0), m=1, w=dict(h=1.78, cut='shirt', legs='straight', hair='curl', top=INK, inner=INK, bottom=INK), one='hat', two='sky', three='cross', hit='sky', low='low', o=4),
    dict(at=(914, 592.0, 28.3), m=1, w=dict(h=1.76, cut='biker', legs='slim', hair='cap', top=COAL, inner=INK, bottom=INK, bag=COAL), one='low', two='back', three='down', hit='hat', low='heart', o=5),
    dict(at=(947, 583.5, 30.7), m=0, w=dict(h=1.82, cut='vest', legs='slim', hair='bowl', top=INK, inner=INK, bottom=COAL), one='bow', two='slash', three='lunge', hit='bow', low='down', o=6)]
SKIN = [(.30, .155, .10), (.33, .175, .115), (.27, .14, .09)]
HAIR = [(.012, .010, .010), (.012, .010, .010), (.050, .026, .015), (.010, .009, .011), (.034, .018, .011), (.012, .010, .010), (.115, .085, .060)]
SYNC = dict(                                                                                   # 여섯이 함께 하는 몸짓. 거울처럼 뒤집지 않는다: 모두 같은 쪽
    rdy=dict(arms=(3, 13, 14, 0), hip=(0, 0, -.030), lean=(7, 0), twist=0., yaw=0., head=(24, 0, 0), feet=ft(.125, -.125), hands='fist'),
    line=dict(arms=dict(r=(158, 50, 3, 0), l=(-10, 52, 4, 0)), hip=(-.048, 0, -.055), lean=(0, 11), twist=0., yaw=0., head=(-12, 0, -26), feet=ft(.205, -.105), hands='open'),
    side=dict(arms=dict(r=(6, 95, 3, 0), l=(74, 60, 126, 0)), hip=(-.055, 0, -.080), lean=(1, 8), twist=0., yaw=0., head=(0, 0, -44), feet=ft(.215, -.095), hands=dict(r='open', l='fist')),
    low=dict(arms=dict(r=(34, 14, 46, 10), l=(-16, 62, 4, 0)), hip=(.010, -.020, -.228), lean=(17, 4), twist=0., yaw=0., head=(22, 0, 10), feet=ft(.135, -.085, ry=.15, ly=-.24, lp=-60), hands=dict(r='fist', l='open')),
    up=dict(arms=dict(r=(171, 16, 2, 0), l=(3, 15, 12, 0)), hip=(.030, 0, -.022), lean=(-5, -5), twist=0., yaw=0., head=(-26, 0, 0), feet=ft(.140, -.140), hands=dict(r='point', l='fist')))
def keys_of(c):
    i = CREW.index(c); g = {n: full(p) for n, p in SYNC.items()}
    if c.get('seat'):                                                                        # 가운데 한 사람만 의자에서 다르게. 박은 같다
        rest = full(IDLE[i]); return [(0, rest, 1), (1., full(Z['ready']), .5), (2., full(Z['open']), .5), (3.1, full(Z['side']), .5), (4.2, full(Z['ready']), .5), (5.35, full(Z['drop']), .5), (6.2, full(Z['open']), .34), (8., rest, .70)]
    return [(0, g['rdy'], 1), (1., g['line'], .42), (2., full(mir(SYNC['line'])), .46), (3.1, g['side'], .46), (4.2, full(mir(SYNC['side'])), .46), (5.35, g['low'], .5), (6.2, g['up'], .34), (8., g['rdy'], .70)]
def groove(q, b, amt, sd):
    """박마다 무릎이 눌리고 골반이 좌우로 흐르고 고개가 까딱인다"""
    q = dict(q); d = .5 + .5 * math.cos(2 * math.pi * b); x = math.sin(math.pi * b) * sd; h = q['hip']; q['hip'] = (h[0] + .022 * x * amt, h[1], h[2] - .034 * d * amt); l = q['lean']; q['lean'] = (l[0] + 3 * d * amt, l[1] - 4 * x * amt); q['twist'] = q['twist'] + 8 * x * amt; n = q['head']; q['head'] = (n[0] + 9 * d * amt, n[1] + 5 * x * amt, n[2])
    for c, g in (('r', 1), ('l', -1)): a = q['arm_' + c]; q['arm_' + c] = (a[0] + g * 9 * x * amt, a[1] + 4 * d * amt, a[2] + 8 * d * amt, a[3])
    q['lag'] = (-.012 * math.cos(math.pi * b) * amt, 0, .016 * math.sin(2 * math.pi * b) * amt); return q
def dance(i, b): c = CREW[i]; b = b % 8.; still = ease(b, 5.95, 6.3) * (1 - ease(b, 7.3, 7.9)); amt = 1 - .92 * still; return groove(track(S['keys'][i], b), b, amt * (.75 if c.get('seat') else .8), 1)
RANK = [5, 3, 1, 0, 2, 4, 6]                                                                       # 한 줄로 설 때의 차례(앞이 0)
def put(i, t):
    """i 번째 사람의 (자세, 자리, 보는 쪽). t 는 처음부터의 초"""
    c = CREW[i]; x1, y1, d1 = c['at']; a = S['who'][i]; r = RANK[i]
    if t >= INTRO: return dance(i, (t - INTRO) / BEAT), place(x1, y1, d1), S['face'][i]
    a0 = .055 * r; e = ease(t, a0 - .06, a0 + .80); ex = ease(e, .12, 1.); x = 845 + (x1 - 845) * ex; y = 576.4 + (y1 - 576.4) * e; d = 41.6 + (d1 - 41.6) * e; sgn = np.sign(x1 - 845)
    run = full({}); run.update({k: v for k, v in (A.run if r > 2 else A.walk)(t * (1.15 if r > 2 else 1.7) + .17 * r, .62 if r > 2 else .85, a).items() if k != 'go'}); w = ease(t, a0 + .50, a0 + .84); q = mix(run, S['zero'][i], w)
    if c.get('seat'): x += 17 * math.sin(math.pi * ease(t, .10, .86))
    return q, place(x, y, d), S['face'][i] * w + 34 * sgn * math.sin(math.pi * ease(t, a0, a0 + .80)) * (0 if c.get('seat') else 1)

# ---------------------------------------------------------------- 무대: 사람, 의자, 빛
S = {}
def chair(at, yaw):
    """등받이가 있는 나무 의자"""
    import bmesh; bm = bmesh.new(); h = SEAT; w = .22; R = []
    def bar(c, s): R.append((np.array(c, float), np.array(s, float) / 2))
    for x in (-1, 1): bar((x * (w - .02), -w + .02, h / 2), (.036, .036, h)); bar((x * (w - .02), w - .02, .47), (.036, .040, .94))
    bar((0, 0, h - .014), (.46, .45, .036)); bar((0, w - .02, .90), (.44, .030, .085)); bar((0, w - .02, .70), (.40, .024, .055))
    for x in (-1, 1): bar((x * (w - .02), 0, .20), (.024, .40, .026))
    V, F = [], []
    for c, s in R:
        n = len(V) * 8; q = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], float) * s + c; V.append(q); F += [[n + a for a in f] for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
    V = np.concatenate(V); a = math.radians(yaw); V = V @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]); o = K.mesh('chair', V.astype('f4'), np.array(F, np.int32), K.plain('chair', (.10, .052, .028), .42), False); o.location = at; m = o.modifiers.new('b', 'BEVEL'); m.width = .008; m.segments = 2; return o
def build():
    K.start(W, H, SPP, threads=3 if len(sys.argv) < 2 else 2, bounces=3); K.SC().render.film_transparent = True; K.camera(tuple(p04.CAM), tuple(p04.CAM + [0, 1, 0]), lens=p04.LENS, shift=(0, (p04.HOR - 360) / 1280), clip=(.1, 2000))
    S['who'] = []; S['face'] = [4, -2, 2, 0, -2, 2, -4]
    for i, c in enumerate(CREW):
        a = DN.dancer(skin=SKIN[i % 3], shoes=COAL, hair_col=HAIR[i], glow=0., rough=.70, name=f'm{i}', seed=i, **c['w']); S['who'].append(a)
        for m in a.o.data.materials:
            b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Sheen Weight'].default_value = .55; b.inputs['Sheen Roughness'].default_value = .4
    S['keys'] = [keys_of(c) for c in CREW]; S['zero'] = [dance(i, 0.) for i in range(7)]; x, y, d = CREW[3]['at']; p = place(x, y, d); S['chair'] = chair(p + (0, .215 * 1.8 + .02, 0), 0.); C = place(845, 587, 29.8); S['C'] = C
    S['key'] = K.light('AREA', C + (0, 6.5, 3.4), C + (0, 0, 1.0), e=5200, col=(.86, .70, 1.), size=5.4, size_y=2.2, name='key', cam=False)          # 뒤 위에서 쏟아지는 빛: 머리와 어깨와 팔의 테두리
    S['riml'] = K.light('AREA', C + (-5.6, 4.6, 2.2), C + (-.6, 0, 1.0), e=3000, col=GOLD, size=1.3, name='riml', cam=False); S['rimr'] = K.light('AREA', C + (5.6, 4.6, 2.2), C + (.6, 0, 1.0), e=3000, col=GOLD, size=1.3, name='rimr', cam=False)
    S['sea'] = K.light('AREA', C + (0, -7.5, -1.0), C + (0, 0, .5), e=60, col=(.42, .12, 1.), size=9, size_y=1.4, name='sea', cam=False)                      # 앞에서 올라오는 옅은 보랏빛
    r = K.SC().render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = BOX[0] / 1280, BOX[2] / 1280, 1 - BOX[3] / 720, 1 - BOX[1] / 720
def pose(t, only=False):
    for i, a in enumerate(S['who']):
        q, at, face = put(i, t); q = dict(q); q.update(at=tuple(at), face=face); a.Rh, a.pw, a.world = {}, {}, {}; a.q = q; a._solve() if only else a._apply()
def fast(t):
    """그 장에서 가장 빠른 손발이 지나가는 거리(2배 화면의 px)"""
    q = []
    for u in (t, t + 1 / FPS): pose(u, True); q.append(np.concatenate([a.p for a in S['who']]))
    return float(np.abs((q[1] - q[0])[:, [0, 2]]).max() * 2 * p04.F / 29.5)
def draw():
    """--fast: 빠른 그리개(k/fast.py)로. 잘라 그리기를 모르니 렌즈를 당기고 밀어 네모 자리만 온 화면으로 그린다"""
    if '--fast' not in sys.argv: return K.shoot()
    import fast as Q; s = K.SC(); r, d = s.render, s.camera.data; w, h = (BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2; o = r.resolution_x, r.resolution_y, d.lens, d.shift_x, d.shift_y; W2, H2 = o[0], o[1]
    r.resolution_x, r.resolution_y, d.lens = w, h, o[2] * W2 / w; d.shift_x = (BOX[0] * 2 + w / 2 - W2 / 2 + o[3] * W2) / w; d.shift_y = (H2 / 2 + o[4] * W2 - BOX[1] * 2 - h / 2) / w
    try: bpy.context.view_layer.update(); return Q.shoot()
    finally: r.resolution_x, r.resolution_y, d.lens, d.shift_x, d.shift_y = o
def shot(t, sub=SUB):
    """셔터를 연 동안을 몇 번 나눠 그려 더한다 -> 화면값 RGB, 알파"""
    F = A_ = Z_ = 0; K.SC().cycles.samples = 5 if sub > 1 else 7
    for k in range(sub): pose(max(t + (k - (sub - 1) / 2) / sub * .5 / FPS, 0) if sub > 1 else t); L = draw(); F = F + L['rgb'] / sub; A_ = A_ + np.clip(L['a'], 0, 1) / sub; z = np.minimum(L['z'], 99).astype('f4'); Z_ = Z_ + np.where(z > 90, cv2.erode(z, np.ones((5, 5), np.uint8)), z) / sub
    return grade(F, A_, t, Z_)
def grade(F, a, t, z):
    """문 가까이(멀리) 있을수록 문빛에 잠겨 보이고, 다가오면서 또렷해진다"""
    a = np.clip(a, 0, 1); C = F / np.maximum(a, 1e-3)[..., None]; sm = lambda q: K.blur((q * a).astype('f4'), .9) / np.maximum(K.blur(a.astype('f4'), .9), 1e-3); v = np.clip(sm(ease(z, 32.4, 38.8) * (1 - ease(t, 1.0, 1.2))), 0, 1); a = a * np.clip(sm(1 - ease(z, 38.6, 40.4)), 0, 1) * ease(t, 0., .12); C = C * (1 - .88 * v)[..., None] + np.array(DOOR) * (DGAIN * v)[..., None]; hot = np.minimum(np.maximum(C - .55, 0), 6) * (a * (1 + 2.2 * v))[..., None]; G = K.blur(hot, 5.) * .16 + K.blur(hot, 16.) * .10
    c = K.tone(C.astype('f4') + G.astype('f4') * .5, 0., sat=p04.LOOK.get('sat', 1.18)); g = np.clip(K.tone(G.astype('f4'), 0., sat=1.18) - K.tone(np.zeros((1, 1, 3), 'f4'))[0, 0], 0, 1); ga = g.max(2) * (1 - a); A2 = a + ga; c = (c * a[..., None] + g * (1 - a)[..., None]) / np.maximum(A2, 1e-4)[..., None]; return np.clip(c, 0, 1), np.clip(A2, 0, 1)
def over(c, a, bg): return bg * (1 - a[..., None]) + c * a[..., None]
def back(): im = cv2.imread(Y + '/film/p04.png')[..., ::-1].astype('f4') / 255; k = im.shape[1] / 1280; return cv2.resize(im[int(BOX[1] * k):int(BOX[3] * k), int(BOX[0] * k):int(BOX[2] * k)], ((BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2), interpolation=cv2.INTER_AREA)
def floor():
    """발밑의 낮은 무대와 문에서 쏟아지는 빛무리 한 장(사람 뒤에 깐다). 안 써도 되는 덤. 화면값으로 바로 칠한다"""
    w, h = (BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2; Yy, Xx = np.mgrid[0:h, 0:w].astype('f4'); x, y = Xx / 2 + BOX[0], Yy / 2 + BOX[1]; sm = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1)); C = np.zeros((h, w, 3), 'f4'); A = np.zeros((h, w), 'f4')
    def lay(col, a):                                                                             # 아래에서 위로 겹쳐 칠한다
        nonlocal C, A; a = np.clip(a, 0, 1); A2 = a + A * (1 - a); C = (np.asarray(col, 'f4') * a[..., None] + C * (A * (1 - a))[..., None]) / np.maximum(A2, 1e-5)[..., None]; A = A2
    r = np.hypot((x - 845) / 1.30, (y - 545)); th = np.arctan2(y - 560, x - 845); ray = np.clip(.60 + .40 * np.sin(17 * th + 1.) * np.sin(7 * th + .4), 0, 1); below = 1 - sm(y, 570, 584); lay((1., .80, .52), (.50 * np.exp(-(r / 46) ** 1.5) * (.45 + .55 * ray)) * below); lay((1., .93, .78), .62 * np.exp(-(np.hypot((x - 845) / 1.0, (y - 552) / 2.0) / 13) ** 1.7) * below)
    u = np.clip((y - 577.5) / 20., 0, 1); half = 122 + 15 * u; top = sm(y, 577.0, 578.4) * (1 - sm(y, 597.2, 597.9)) * (1 - sm(np.abs(x - 846), half - .6, half + .6)); g = people_noise(x, y); pool = np.clip(np.exp(-((x - 846) / (30 + 66 * u)) ** 2) * (.92 - .50 * u) * (1 + .14 * g), 0, 1)[..., None]; vio = np.exp(-((597 - y) / 9.) ** 2)[..., None]; col = np.array([.055, .034, .072]) * (1 - pool) + np.array([.98, .70, .40]) * pool; lay(np.clip(col + vio * np.array([.10, .035, .17]), 0, 1), top * .97)
    fr = sm(y, 597.4, 597.9) * (1 - sm(y, 602.2, 603.0)) * (1 - sm(np.abs(x - 846), 136.6, 137.6)); lay((.040, .022, .058), fr * .97); lay((1., .86, .62), np.exp(-((y - 597.6) / .62) ** 2) * (1 - sm(np.abs(x - 846), 133, 137.2)) * .95); lay((1., .66, .34), .34 * np.exp(-((y - 597.6) / 3.2) ** 2) * (1 - sm(np.abs(x - 846), 126, 142)))
    f = sm(x, BOX[0], BOX[0] + 18) * (1 - sm(x, BOX[2] - 18, BOX[2])) * sm(y, BOX[1], BOX[1] + 14); return np.clip(C, 0, 1), A * f
def people_noise(x, y): import people; return people.noise(np.stack([x * .02, y * .08, 0 * x], -1), 1., (3, 1, 2))
if __name__ == '__main__':
    P_ = [l for l in open('/proc/meminfo') if l.startswith('MemAvailable')]; K._room.done = 1; t0 = time.time(); build(); print('만들기', round(time.time() - t0, 1), 's', P_[0].split()[1], flush=True)
    if '--time' in sys.argv:                                                                    # 한 장에 드는 셈(초)을 갈라 본다
        import cProfile, pstats; pose(1.7); shot(1.7, 1); q = cProfile.Profile(); a = time.process_time(); q.enable(); shot(1.75, 1); q.disable(); print('한 장', round(time.process_time() - a, 2), [len(x.verts) for x in S['who']]); pstats.Stats(q).sort_stats('tottime').print_stats(9); sys.exit()
    if '--check' in sys.argv:                                                                   # 그리지 않고 자세만: 저마다 화면에서 차지하는 자리
        lo, hi = np.full((7, 2), 9e9), np.full((7, 2), -9e9)
        for f in range(0, N, 3):
            pose(f / FPS)
            for i, a in enumerate(S['who']): q = K.px(a.verts)[0]; lo[i] = np.minimum(lo[i], q.min(0)); hi[i] = np.maximum(hi[i], q.max(0))
            if f in (36, 48, 78, 111, 120): print(round(f / FPS, 2), [tuple(int(v) for v in (*K.px(a.verts)[0].min(0), *K.px(a.verts)[0].max(0))) for a in S['who']])
        print('저마다', lo.round(0).tolist(), hi.round(0).tolist(), '모두', lo.min(0).round(1), hi.max(0).round(1), '네모', BOX); sys.exit()
    B = back()
    if '--try' in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index('--try') + 1:] if x[0] != '-']; R = []
        if '--bare' not in sys.argv: fc, fa = floor(); B = over(fc, fa, B)
        for t in T: s = time.time(); q = time.process_time(); c, a = shot(t, SUB if '--sub' in sys.argv else 1); im = over(c, a, B); R.append(cv2.putText((im * 255).astype('u1').copy(), f'{t:.2f}', (8, 26), 0, .8, (255, 255, 255), 2)); print(t, round(time.time() - s, 1), 's, 셈', round(time.process_time() - q, 1), 's 가장자리 알파', [round(float(q.max()), 2) for q in (a[0], a[-1], a[:, 0], a[:, -1])], flush=True)
        n = 2; R += [R[-1] * 0] * (-len(R) % n); cv2.imwrite(Y + '/look/c04-seven-try.jpg', np.vstack([np.hstack(R[k:k + n]) for k in range(0, len(R), n)])[..., ::-1], [1, 92])
    else:
        out = Y + '/film/c04-seven'; os.makedirs(out, exist_ok=True); V = []; fc, fa = floor(); cv2.imwrite(out + '/stage.png', (np.dstack([fc[..., ::-1], fa]) * 255 + .5).astype('u1')); B = over(fc, fa, B)
        for f in range(N):
            v = fast(f / FPS); c, a = shot(f / FPS, (4 if '--fast' in sys.argv else 2) if v > 15 else 2 if v > 7 else 1); cv2.imwrite(f'{out}/{f:04d}.png', (np.dstack([c[..., ::-1], a]) * 255 + .5).astype('u1')); V.append((over(c, a, B) * 255).astype('u1'))
            if f % 12 == 0: print(f, '/', N, round(time.time() - t0), 's', '빠르기', round(v, 1), [round(float(q.max()), 2) for q in (a[0], a[-1], a[:, 0], a[:, -1])], flush=True)
        h, w = V[0].shape[:2]; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '18', Y + '/look/c04-seven.mp4'], stdin=subprocess.PIPE); [p.stdin.write(v.tobytes()) for v in V + V[36:]]; p.stdin.close(); p.wait(); cv2.imwrite(Y + '/look/c04-seven.jpg', np.vstack([np.hstack([V[min(k, N - 1)] for k in range(r, r + 24, 6)]) for r in range(0, N - 11, 24)])[..., ::-1], [1, 90]); print('끝', round(time.time() - t0), 's')
