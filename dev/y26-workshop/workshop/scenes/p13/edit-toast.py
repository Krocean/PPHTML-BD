f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember/c13-toast.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:100],s.count(a)); s=s.replace(a,b)
rep('''뒤에서는 접시가 탑처럼 쌓여 휘청. 끝에 엄지 척.
''','''뒤에서는 접시가 탑처럼 쌓여 휘청. 끝에 엄지 척.
철판 너머에는 줄무늬 천막 끝과 줄 선 손님 셋. 위에서는 주문 쪽지가 하나씩 톡톡 꽂힌다. 맨 앞 손님이 토스트를 받아 한 입 베어 문다. 철판에는 벌써 다음 식빵이 떨어진다.
''')
rep("+ [(round(.30 + .155 * i, 2), 'plate') for i in range(12)] + [(2.24, 'thumb')]","+ [(round(.30 + .155 * i, 2), 'plate') for i in range(10)] + [(round(.12 + .29 * i, 2), 'paper') for i in range(7)] + [(2.14, 'bite')] + [(round(2.20 + .07 * i, 2), 'drop') for i in range(4)] + [(2.30, 'thumb')]")
# 엄지: 짧고 곧게
rep("up=((80, 100, 66), ((-.06, .14, -.04), (-.19, .31, -.06), (-.36, .36, -.05), (-.53, .30, .00)))","up=((80, 100, 66), ((-.07, .15, -.04), (-.185, .295, -.05), (-.30, .325, -.045), (-.405, .335, -.035)))")
rep("fat = 1 + .30 * w.get('up', 0); parts.append(tube(th, np.array([.085, .082, .076, .068]) * fat, X=(0, 0, 1)))","fat = 1 + np.array([.05, .04, .06, .16]) * w.get('up', 0); parts.append(tube(th, np.array([.085, .082, .076, .068]) * fat, X=(0, 0, 1)))")
rep("K.move(s.c, tube(J(.34, 1.), np.array([.053, .058, .064]) * k, n=16, N=10)[0]); return s","K.move(s.c, tube(J(cuff, 1.), np.array([.053, .058, .064]) * k, n=16, N=10)[0]); return s")
rep("def __call__(s, at, f, up, w, size=.30, elbow=None):","def __call__(s, at, f, up, w, size=.30, elbow=None, cuff=.34):")
# 뒤: 천막, 쪽지, 손님
rep("STEAM = [K.ribbons(f'steam{i}'","""# ---------------------------------------------------------------- 철판 너머: 천막 끝, 주문 쪽지, 손님 셋. 화면의 자리(가로 u, 세로 v)와 깊이로 놓는다
C0, D0 = np.array(P.CAM['loc']), P.CAM['D']; PIT = rad(38); FW, UP = np.array([0, math.cos(PIT), -math.sin(PIT)]), np.array([0, math.sin(PIT), math.cos(PIT)])
def scr(u, v, d): return C0 + FW * d + (np.array([u, 0, 0]) + UP * v) * d / D0
def facing(o, p, tilt=0., spin=0., s=1.): o.location = tuple(p); o.rotation_euler = (Matrix.Rotation(math.pi / 2 - PIT + rad(tilt), 3, 'X') @ Matrix.Rotation(rad(spin), 3, 'Z')).to_euler(); o.scale = (s,) * 3
red2, white2 = P.clay('awning red', (.90, .07, .05), .8, .04), P.clay('awning white', (.95, .92, .86), .8, .04)
for i in range(11):                                                                                        # 줄무늬 천막 끝: 물결 모양 자락
    w = .128; x = (i - 5) * w; g = rnd(unary_union([Box(x - w / 2, 0, x + w / 2, .14), Point(x, .004).buffer(w / 2 - .0005)]), .006); o = K.shape(f'awning{i}', g, .018, .004, 3, (red2, white2)[i % 2]); facing(o, scr(0, .395, 2.36))
rail = rbox('rail', (.40, .006, .006), .004, steel); facing(rail, scr(.25, .312, 2.30))
SLIP = []; SW = [.12 + .29 * i for i in range(7)]; note = [P.clay('note', c, .8, .05) for c in ((1., .93, .55), (.97, .96, .92))]; ink = P.clay('note ink', (.36, .33, .32), .8)
for i in range(7):                                                                                         # 쪽지: 글자 없이 줄 셋
    e = empty('slip'); o = K.shape('slip', rnd(Box(-.040, -.100, .040, 0), .004), .004, .001, 2, note[i % 2]); o.rotation_euler = (0, 0, 0); o.parent = e
    for y, l in ((-.034, .026), (-.052, .018), (-.070, .024)): q = K.shape('line', Box(-.028, y - .004, -.028 + 2 * l, y + .004), .002, .0005, 2, ink); q.rotation_euler = (0, 0, 0); q.location = (0, 0, .003); q.parent = e
    SLIP.append(e)
G1 = A.actor('woman', h=.74, wear='jumper pants', hair='bun', top=(.22, .72, .52), bottom=(.2, .25, .4), hair_col=(.30, .15, .08), glow=.05); G2 = A.actor('man', h=.68, wear='jumper pants', hair='short+beanie', top=(.56, .50, .98), bottom=(.2, .25, .4), bag=(.95, .30, .22), glow=.05); G3 = A.actor('woman', h=.62, wear='jumper pants', hair='long', top=(.98, .50, .56), bottom=(.2, .25, .4), hair_col=(.12, .08, .07), glow=.05)
TIP = 23.; AX = np.array([0, math.sin(rad(TIP)), math.cos(rad(TIP))]); GP = [(G1, .035, .185, 2.40), (G2, .235, .180, 2.50), (G3, .400, .172, 2.60)]
def stand(a, u, v, d, dz=0.): return tuple(scr(u, v, d) - AX * .925 * a.h + AX * dz)
def toast(bite):
    \"\"\"종이에 싼 토스트(똑바로 선 채). bite: 한 입 베어 문 것\"\"\"
    e = empty('toast'); cut = unary_union([Point(-.030, .118).buffer(.040), Point(.018, .124).buffer(.044), Point(.060, .112).buffer(.036)]); g = slice_.difference(cut) if bite else slice_
    for z in (.012, .052): flat('crust', g, z, .026, .007, crust, e)
    flat('crumb', g.buffer(-.011), .076, .005, .002, crumb, e); flat('jam', rnd(g.buffer(-.004), .01), .036, .018, .004, red, e); q = rnd(Polygon([(-.122, -.150), (.122, -.150), (.122, -.045), (-.122, .012)]), .014); flat('paper', q, -.006, .100, .016, paper, e); [flat('band', q.buffer(-.004).intersection(Box(-1, a, 1, a + .016)), .0935, .003, .001, check, e) for a in (-.128, -.098)]; return e
TO = [toast(0), toast(1)]; BITE = 2.14
STEAM = [K.ribbons(f'steam{i}'""")
rep("eye=(0, -1.6, 1.4)) for i in range(5)]","eye=(0, -1.6, 1.4)) for i in range(2)]")
rep("x = X[0] + .19 * i; f = np.stack(","x = -.50 + .36 * i; f = np.stack(")
# 사람들
rep("def pose(t):\n","""def guests(t):
    \"\"\"줄 선 손님 셋: 기다리며 들썩. 맨 앞은 두 손을 내밀어 받아 한 입, 고개를 끄덕이며 냠냠\"\"\"
    s1 = abs(math.sin(math.pi * 2.1 * t)); w = math.sin(2 * math.pi * 1.6 * t); r = ease(t, 1.62, 1.86); m = ease(t, 2.02, BITE - .01); dn = ease(t, BITE + .05, BITE + .20); ch = math.sin((t - BITE) * 26) * (t > BITE + .1) * math.exp(-max(t - 2.5, 0) * 3); legs = (92, 5, 90, 0)
    a, u, v, d = GP[0]; a.pose(at=stand(a, u, v, d, .012 * s1 * (1 - r) + .010 * max(ch, 0)), face=0, tip=(-TIP, 0), lean=(4 + 9 * m * (1 - dn), 3 * w * (1 - r)), head=(4 + 12 * m * (1 - dn) - 10 * dn + 5 * ch * dn, 3 * w * (1 - r) + 7 * dn, 0), arms=dict(r=(30, 8, 100, 30), l=(30, 8, 100, 30)), legs=legs, ground=0)
    hd = np.array(a.get('head')); lo = hd - AX * .168 - FW * .130; hi = hd - AX * .062 - FW * .070; c = lo * (1 - m) + hi * m; c = c - (AX * .040 - np.array([.012, 0, 0])) * dn; S = .44; wait = hd - AX * .150 - FW * .075; side = np.array([.022, 0, 0])
    cheer = ease(t, BITE + .16, BITE + .34); a.hand('r', (wait - side) * (1 - r) + (c - np.array([.050, 0, .018])) * r); a.hand('l', ((wait + side) * (1 - r) + (c + np.array([.050, 0, -.018])) * r) * (1 - cheer) + (hd + np.array([.105, 0, 0]) + AX * (.055 + .012 * ch)) * cheer, grip='fist' if cheer > .5 else 'open')
    a, u, v, d = GP[1]; p = float(keys(t, (0, 0), (.35, 1), (.8, 1), (1.05, 0), (1.5, -.6), (1.9, -1), (2.5, -1.))); a.pose(at=stand(a, u + .012 * p, v, d, .008 * abs(w)), face=0, tip=(-TIP, 0), lean=(4, 11 * p), head=(0, 8 * p, 0), arms=dict(r=(35, 12, 95, 30), l=(20, 14, 60, 20)), legs=legs, ground=0)
    a, u, v, d = GP[2]; q = math.sin(2 * math.pi * 2.0 * t + 1.); a.pose(at=stand(a, u, v, d, .012 * abs(math.sin(math.pi * 2.0 * t + .5))), face=0, tip=(-TIP, 0), lean=(2, 4 * q), head=(-4, -5 * q, 0), arms=dict(r=(20, 10, 60, 20), l=(168, 20 + 15 * q, 14, 0)), legs=legs, ground=0)
    # 토스트: 철판에서 손님 손으로(멀어지며 작아진다) -> 한 입
    k = ease(t, 1.76, 1.93); p0 = np.array([(X[2] + X[3]) / 2, Y0, .005]); p = p0 * (1 - k) + c * k + UP * .07 * math.sin(math.pi * k); sc = 1 + (S - 1) * k
    for e, on in zip(TO, (1.76 <= t < BITE, t >= BITE)): facing(e, p if on else (0, 9, 0), tilt=-(90 - 38) * (1 - k), spin=(8 * math.sin(math.pi * k) - 7 * dn), s=sc)
def slips(t):
    for i, (e, w) in enumerate(zip(SLIP, SW)):
        u = np.clip((t - w) / .075, 0, 1); a = max(t - w - .075, 0); facing(e, scr(-.075 + .109 * i, .312 + .16 * (1 - u * u) - .010 * math.sin(min(a / .09, 1) * math.pi), 2.29) if t >= w else (0, 9, 0), tilt=-26 * math.exp(-a * 7) * math.sin(a * 26 + .3) * (u >= 1), spin=(-1) ** i * 2.5 + 5 * math.exp(-a * 6) * math.sin(a * 21))
def pose(t):
    guests(t); slips(t)
""")
# 식빵: 1번 묶음은 옆으로 쓱, 2번 묶음은 손님에게. 그리고 다음 식빵이 떨어진다
rep("p[0] += go[i // 2] ; m =","p[0] += go[0] if i < 2 else 0.; m =")
rep("m.translation = p; e.matrix_world = m\n","""m.translation = p; e.matrix_world = m
        if i > 1 and t >= 1.76: e.matrix_world = Matrix.Translation((0, 9, 0)); p = np.array([0, 9., 0])
        if t >= 2.06: w = 2.12 + .07 * i; k = np.clip((t - w) / .10, 0, 1); a = max(t - w - .10, 0); e.matrix_world = Matrix.Translation((X[i], Y0 + (0 if t >= w else 9), T_ / 2 + .36 * (1 - k * k) + .020 * math.exp(-a * 16) * abs(math.sin(a * 24)))) @ Matrix.Rotation(rad(14 * (1 - k)), 4, 'X'); p = np.array([0, 9., 0])
""")
rep("if d <= 0 or u < 1: K.move(SAUCE[i],","if d <= 0 or u < 1 or p[1] > 5: K.move(SAUCE[i],")
rep("e.location = (X[2 * j] + go[j], Y0 - .42 * (1 - pk) + .005, .0 + .05 * math.sin(math.pi * pk)); e.scale = (1, 1, 1) if pk > 0 else (.001,) * 3","e.location = (X[2 * j] + (go[0] if j == 0 else 0), Y0 - .42 * (1 - pk) + .005, .0 + .05 * math.sin(math.pi * pk)); e.scale = (1, 1, 1) if pk > 0 and not (j == 1 and t >= 1.76) else (.001,) * 3")
# 오른손: 소스 -> 토스트를 손님에게 밀어 주고 -> 엄지 척
rep("    else:                                                                                                   # 엄지 척: 아래에서 솟아 앞으로 쑥\n        BOT.location = (9, 0, 0); SR.location = (9, 0, 0); u = float(keys(t, (1.92, 0), (2.18, 1.07), (2.27, .97), (2.36, 1.)));","""    elif t < 2.02:                                                                                          # 손끝으로 토스트를 손님 쪽으로 쓱
        BOT.location = (9, 0, 0); SR.location = (9, 0, 0); q = keys(t, (1.62, (.44, -.70, -.02)), (1.75, (.30, -.385, .075)), (1.86, (.24, -.13, .085)), (2.02, (.46, -.74, -.04))); RH(q, (-.12, 1., -.16), (.10, .10, 1.), dict(open=1.), .30, cuff=.24)
    else:                                                                                                   # 엄지 척: 아래에서 솟아 앞으로 쑥
        BOT.location = (9, 0, 0); SR.location = (9, 0, 0); u = float(keys(t, (2.03, 0), (2.26, 1.07), (2.34, .97), (2.42, 1.)));""")
rep("b = .010 * math.sin((t - 2.3) * 16) * math.exp(-(t - 2.3) * 6) if t > 2.3 else 0","b = .008 * math.sin((t - 2.38) * 16) * math.exp(-(t - 2.38) * 6) if t > 2.38 else 0")
rep("RH((.36 + .10 * (1 - u), -.50 + .02 * u, -.30 + .66 * u + b), f, z, dict(up=1.), s, elbow=(.95, -1.02, -.45 + .40 * u))","RH((.40 + .10 * (1 - u), -.50 + .02 * u, -.30 + .63 * u + b), f, z, dict(up=1.), s, elbow=(.95, -1.02, -.45 + .40 * u), cuff=.13)")
rep("only=[0, .33, .5, .63, .77, .93, 1.27, 1.45, 1.6, 1.8, 2.0, 2.75]","only=[0, .33, .5, .77, 1.27, 1.6, 1.8, 1.9, 2.1, 2.2, 2.33, 2.75]")
open(f,'w').write(s)
