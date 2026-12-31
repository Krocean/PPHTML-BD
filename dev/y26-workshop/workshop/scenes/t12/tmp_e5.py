f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t12/t12.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("WD, STEP, RIM, TURNS, DOME = 5.9, 4.25, 12.5, 3.70, .11", "WD, STEP, RIM, TURNS, DOME = 6.5, 4.6, 12.55, 3.70, .15")
i = s.index("def m_ink():"); j = s.index("def out_build(S):")
s = s[:i] + '''def m_ink():
    """사인펜 먹: 뒤가 조금도 비치지 않는 새까만 먹. 획을 따라 난 결과 가장자리에만 가는 윤이 돌고, 가장자리는 펠트처럼 조금 거칠다"""
    n = K.N('marker ink'); a = n('Attribute', attribute_name='uvw').outputs['Vector']; x = n('SeparateXYZ', [a]); g = n('TexNoise', Vector=n('Mapping', [a, None, None, (.10, 2.6, 1.)]), Scale=1., Detail=5, Roughness=.65).outputs[0]; r = n('TexNoise', Vector=n('Mapping', [a, None, None, (.9, 1.6, 1.)]), Scale=1., Detail=4, Roughness=.6).outputs[0]
    e = n.math('SUBTRACT', 1., n.math('DIVIDE', n.math('ABSOLUTE', x.outputs[1]), WD / 2)); rag = n.map(n.math('SUBTRACT', e, n.map(r, .35, .75, 0., .085)), -.004, .012)
    return n.out(n('MixShader', [rag, n('BsdfTransparent', Color=(1., 1., 1.)), n.bsdf(Base_Color=(.0028, .0026, .0042), Roughness=n.map(g, .3, .7, .24, .44), Specular_IOR_Level=.13, Specular_Tint=(.52, .70, 1., 1.), Normal=n.bump(g, .38, .10))]))
''' + s[j:]
sub("; _f['now'].outputs[0].default_value = turns(t)", "")
sub('''새 획은 늘 먼젓것 위에(카메라 쪽에) 얹힌다"""''', '''새 획은 늘 먼젓것 위에(카메라 쪽에) 얹힌다.
    갓 그은 획은 촉의 굵기 그대로라 바퀴와 바퀴 사이로 하늘이 가늘게 보이고, 먹이 곧 양옆으로 번져 그 틈을 메운다"""''')
sub("W = (w * cap)[:, None] * s;", "f0 = .50 + .36 * np.clip((q - 2.1) / .5, 0, 1); b = np.clip((now - q) / 1.25, 0, 1); W = (w * cap * (f0 + (1 - f0) * b * b * (3 - 2 * b)))[:, None] * s;")
i = s.index("def out_post(S, L, t):"); j = s.index("# ---------------------------------------------------------------- 12장")
s = s[:i] + '''def out_post(S, L, t):
    """뛰어드는 마지막 순간, 먹의 윤만 가라앉혀(돌과 펜은 그대로) 새까만 데로 들어간다"""
    M = S['page']; rgb = M.post(S, L, t); k = clip01((t - .47) / .095); k = k * k * (3 - 2 * k)
    if k > 0: P = K.where(L['z']); q = ((np.abs(P[..., 1] + .7) < 1.15) & (np.hypot(P[..., 0], P[..., 2] - M.ZC) < 15.9)).astype(np.float32); q = cv2.GaussianBlur(q, (0, 0), .7 * q.shape[1] / 1280); u = (q * k)[..., None]; rgb = rgb * (1 - u) + INK * u
    return rgb.astype(np.float32)
''' + s[j:]
sub("SHOTS = {'in': dict(scene='p12', t=(TC, DUR), pose=in_pose, build=in_build, post=in_post, key=20),", "TB = 1.0                                                                                # 여기까지는 화면이 빨리 흐른다: 사이를 잇지 않고 한 장씩 진짜로 그린다(이으면 앞 장의 네모난 테두리가 비친다)\nSHOTS = {'back': dict(scene='p12', t=(TC, TB), pose=in_pose, build=in_build, post=in_post, key=60, steady=False), 'in': dict(scene='p12', t=(TB, DUR), pose=in_pose, build=in_build, post=in_post, key=24),")
open(f, 'w').write(s)
