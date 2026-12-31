Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/p06/p06.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep("CIRCLE = (860, 330, 270); FLAME = (556, 612); QUIET","CIRCLE = (860, 330, 270); FLAME = (612, 641); QUIET")
rep("def at(px, d, z=0.):","MPX, MD, MS, MR = 650., 14.5, 1.12, math.radians(-52)                                  # '나': 화면 x(px), 거리(m), 크기, 돌아선 각(해와 프로펠러를 보고 외친다)\nLAN = np.array([-.70, -.05])                                                          # 바닥에 내려놓은 등불: 발에서 왼쪽으로(m)\ndef at(px, d, z=0.):")
rep("('look', 655, 27, 0, -.6), ('walk', 622, 29, 0, 1.4), ","")
rep("S['me'] = kit.me('lookup'); lights(S); return S","S['me'] = shouter(); lights(S); return S\ndef shouter():\n    \"\"\"두 손을 입에 모으고 외치는 '나'. 등불은 그의 왼쪽 바닥에 놓여 있다\"\"\"\n    o = people.me(page=6, power=60.); bpy.context.view_layer.update(); l = np.array(people.lantern_pos(o))[:2]; c, s = math.cos(-MR), math.sin(-MR); w = LAN / MS; q = np.array([w[0] * c - w[1] * s, w[0] * s + w[1] * c]) - l\n    for k in o.children:\n        if k.name.startswith('lantern'): k.location.x += q[0]; k.location.y += q[1]\n    return o")
rep("S['me'].location = (CX + (FLAME[0] - VP[0]) / PXM - .585, YT, 0)","S['me'].location = at(MPX, MD); S['me'].rotation_euler[2] = MR; S['me'].scale = (MS,) * 3")
open(f,'w').write(s)
