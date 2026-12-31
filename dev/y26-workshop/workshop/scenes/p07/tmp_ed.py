Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/p07/crowd.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep("k = hush(px, py) * (py > -200); g = .9 * k * rg.uniform(.6, 1.3, 64)","k = hush(px, py) * (py > -200) * ((px < -60) | (px > 172)); g = .9 * k * rg.uniform(.6, 1.3, 64)                                  # 왼쪽 위(x 44~132)는 '6월' 자리라 비운다")
rep("TOWERS = ((64, 58, 6, 4, 25, 5.5, 2.), (598, 34, 5, 3, 22, 7., -2.))","TOWERS = ((-150, -30, 6, 4, 25, 5.5, 2.), (598, 34, 5, 3, 22, 7., -2.))                    # 왼쪽 탑은 화면 밖(왼쪽 위)에 있다: 그 자리에 '6월'이 놓인다")
open(f,'w').write(s)
f=Y+'scenes/p07/p07.py'; s=open(f).read()
rep("CIRCLE = (396, 392, 272); FLAME = (742, 626); QUIET","CIRCLE = (396, 392, 272); FLAME = (712, 674); QUIET")
rep("MS, MR, ZF = 1.7, math.radians(3), .56 ","_F0, _R0 = (742, 626), math.radians(3); MS, MR, ZF = 1.7, math.radians(28), .56 ")
rep("MEAT = on(FLAME[0], FLAME[1], ZF + _l[2]) - np.array([_l[0] * math.cos(MR) - _l[1] * math.sin(MR), _l[0] * math.sin(MR) + _l[1] * math.cos(MR), _l[2]])      # '나'의 발: 등불이 FLAME 에 오게","MEAT = on(_F0[0], _F0[1], ZF + _l[2]) - np.array([_l[0] * math.cos(_R0) - _l[1] * math.sin(_R0), _l[0] * math.sin(_R0) + _l[1] * math.cos(_R0), _l[2]])      # 밟힌 자리의 한가운데\nMP = MEAT + np.array([-.95, 0., 0.]); UPM = .50                                                                                                      # '나'가 뛰어오르는 자리(발밑의 땅), 몸짓에 더해 더 떠오른 높이(m). 등불은 바닥에 그대로 있다")
rep("f = os.path.join(HERE, 'crowd.npz'); im = kit.cached('crowd', lambda","im = kit.cached('crowd2', lambda")
rep("g = np.exp(-((px - FLAME[0] + 14) / 158.) ** 2) * (d < dm - .25); return np.where(g > .35, np.minimum(h, np.maximum(lim, .5)), h)","g = np.exp(-((px - _F0[0] + 14) / 158.) ** 2) * (d < dm - .25); h = np.where(g > .35, np.minimum(h, np.maximum(lim, .5)), h)\n    k = (px + j * .5 > 1050) & (px + j * .5 < 1264); return np.where(k & (h > .56), np.minimum(h, np.maximum(CAMP[2] - (600 - HOR) * d / F, .56)), h)              # '오현규 6.12' 가 놓이는 줄(x 1070~1245, y 562~596)에는 풀잎 끝이 오르지 않는다")
rep("(10.6, .8, 5.4, .30, -.2, 1.0)","(10.6, .8, 2.3, .30, -.2, 1.0)"); rep("(12.6, 4.6, 6.4, .18, .5, .7)","(12.6, 4.6, 2.3, .18, .5, .7)")
rep("S['me'] = kit.me('stand', HERE, power=1000.); lights(S); return S","S['me'] = jumper(); lights(S); return S\ndef jumper():\n    \"\"\"펄쩍 뛰는 '나'. 등불은 땅에 두고 몸만 UPM 만큼 더 띄운다\"\"\"\n    o = people.me(page=7, power=1000.); bpy.context.view_layer.update()\n    for c in o.children:\n        if c.name.startswith('lantern'): c.location.z -= UPM / MS\n    return o")
rep("M = MEAT + np.array([0, 0, 1.4]); S['me_rim']","M = MP + np.array([0, 0, UPM + 2.4]); S['me_rim']")
rep("S['me'].location = tuple(MEAT)","S['me'].location = tuple(MP + [0, 0, UPM])")
i=s.index("    for (x, y), g in zip(K.px(np.stack([CAMP + ray(64, 58) * 330, CAMP + ray(598, 34) * 330]))[0], (.085, .050)):"); j=s.index("\n",i); s=s[:i]+"    x, y = K.px((CAMP + ray(*crowd.TOWERS[1][:2]) * 330)[None])[0][0]; rgb = rgb + K.rays(M, (x, y), amount=.050, length=.55, n=48, tint=(.9, .95, 1.)) * lo"+s[j:]
open(f,'w').write(s)
