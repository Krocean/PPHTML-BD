f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t12/t12.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
i = s.index("def m_ink():"); j = s.index("def out_build(S):")
s = s[:i] + '''def m_ink():
    """사인펜 먹: 한 겹은 뒤의 하늘빛이 결을 따라 아주 조금 비치고, 겹치면 새까맣다. 그래서 획의 가장자리가 보인다. 가장자리는 펠트처럼 조금 거칠다"""
    n = K.N('marker ink'); a = n('Attribute', attribute_name='uvw').outputs['Vector']; x = n('SeparateXYZ', [a]); g = n('TexNoise', Vector=n('Mapping', [a, None, None, (.10, 2.6, 1.)]), Scale=1., Detail=5, Roughness=.65).outputs[0]; r = n('TexNoise', Vector=n('Mapping', [a, None, None, (.9, 1.6, 1.)]), Scale=1., Detail=4, Roughness=.6).outputs[0]
    e = n.math('SUBTRACT', 1., n.math('DIVIDE', n.math('ABSOLUTE', x.outputs[1]), WD / 2)); rag = n.map(n.math('SUBTRACT', e, n.map(r, .35, .75, 0., .085)), -.004, .012); T = n.mix(rag, (1., 1., 1.), n.mix(n.map(g, .30, .72), (.006, .006, .011), (.075, .066, .115))); one = n.out
    body = n.bsdf(Base_Color=(.0030, .0028, .0046), Roughness=n.map(g, .3, .7, .26, .46), Specular_IOR_Level=.13, Normal=n.bump(g, .35, .10)); ad = n('AddShader', [body, n('BsdfTransparent', Color=T)]); return n.out(n('MixShader', [rag, n('BsdfTransparent', Color=(1., 1., 1.)), ad]))
''' + s[j:]
s = s.replace("; one = n.out\n", "\n")
sub("WD, STEP, RIM, TURNS, DOME = 5.9, 4.25, 12.45, 3.70, .25", "WD, STEP, RIM, TURNS, DOME = 5.9, 4.25, 12.5, 3.70, .11")
sub("1 + .05 * np.sin(7.3 * q) + .035 * np.sin(17. * q + 1.) - .22 * np.exp(-q / .12)", "1 + .05 * np.sin(7.3 * q) + .035 * np.sin(17. * q + 1.) + .018 * np.sin(61. * q) - .22 * np.exp(-q / .12)")
sub("def sheet(now): return np.concatenate([ribbon(now).reshape(-1, 3), blot(now)])", "def sheet(now): V = np.concatenate([ribbon(max(now, 0.)).reshape(-1, 3), blot(now)]); return V if now >= 0 else np.repeat(V[-1:] * [1., 0., 1.] + [0, 2., 0], len(V), 0)")
sub("K.move(S['ink'], sheet(turns(t)))", "K.move(S['ink'], sheet(turns(t) if t >= T0 - 1e-6 else -1.))")
sub("post=in_post, key=30)", "post=in_post, key=20)")
sub("S['pen'].rotation_mode = 'QUATERNION'\n", "S['pen'].rotation_mode = 'QUATERNION'; S['spp'] = K.SC().cycles.samples\n")
sub("    z = S['tail']; S['launch'].location", "    K.SC().cycles.samples = max(4, round(S['spp'] * (1. if t < .02 else .65)))                                # 한 장씩 다 그리는 빠른 순간이라 표본을 아낀다\n    z = S['tail']; S['launch'].location")
open(f, 'w').write(s)
