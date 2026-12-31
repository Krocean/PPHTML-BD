f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t12/t12.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("WD, STEP, RIM, TURNS, DOME = 6.5, 4.6, 12.55, 3.70, .15", "WD, STEP, RIM, TURNS, DOME = 7.6, 4.6, 12.55, 3.70, .02")
i = s.index("def road(q):"); j = s.index("def ribbon(now")
s = s[:i] + '''def smooth(u): u = np.clip(u, 0., 1.); return u * u * (3 - 2 * u)
def road(q):
    """돈 바퀴 수 -> 획의 가운데 (x, z), 굵기의 비율. 자로 그은 나선이 아니라 손으로 마구 칠하는 동그라미들: 바퀴마다 가운데가 비켜나고 조금씩 찌그러져 틈이 생기고, 다음 바퀴가 그 틈을 덮는다"""
    q = np.asarray(q, float); r = -.7 * np.log(np.exp(-(.55 + STEP * q) / .7) + math.exp(-RIM / .7)); A = smooth(q / .7) * (1 - smooth((q - 2.15) / .55)); f = PHI0 + 2 * np.pi * (q + A * .045 * np.sin(2 * np.pi * q + .8)); d = f - .7; e = .10 * A * np.sin(2 * np.pi * .41 * q + .3)
    x, y = r * np.cos(d) * (1 + e), r * np.sin(d) * (1 - e); return np.stack([x * math.cos(.7) - y * math.sin(.7) + A * 1.05 * np.sin(2 * np.pi * .63 * q + .4), x * math.sin(.7) + y * math.cos(.7) + A * .85 * np.sin(2 * np.pi * .47 * q + 2.1)], -1), 1 + .07 * np.sin(7.3 * q) + .05 * np.sin(17. * q + 1.) + .02 * np.sin(61. * q) - .22 * np.exp(-q / .12)
''' + s[j:]
sub("f0 = .50 + .36 * np.clip((q - 2.1) / .5, 0, 1); b = np.clip((now - q) / 1.25, 0, 1);", "f0 = .50 + .42 * np.clip((q - 1.9) / .8, 0, 1); b = np.clip((now - q - .30) / 1.35, 0, 1);")
i = s.index("def m_ink():"); j = s.index("def out_build(S):")
s = s[:i] + '''def m_ink():
    """사인펜 먹: 뒤가 조금도 비치지 않는 새까만 먹. 빠르게 지나간 획의 가장자리는 펠트 올마다 갈라져 하늘이 줄줄이 남고(번지며 메워진다), 촉 바로 뒤의 갓 그은 데만 젖어 번들거린다"""
    n = K.N('marker ink'); a = n('Attribute', attribute_name='uvw').outputs['Vector']; x = n('SeparateXYZ', [a]); N = n('Value', name='now'); _f['now'] = N; age = n.math('SUBTRACT', N.outputs[0], x.outputs[2])
    g = n('TexNoise', Vector=n('Mapping', [a, None, None, (.055, 3.4, 1.)]), Scale=1., Detail=4, Roughness=.62).outputs[0]; r = n('TexNoise', Vector=n('Mapping', [a, None, None, (1.1, 2.2, 1.)]), Scale=1., Detail=4, Roughness=.6).outputs[0]; e = n.math('SUBTRACT', 1., n.math('DIVIDE', n.math('ABSOLUTE', x.outputs[1]), WD / 2))
    hair = n.math('MULTIPLY', n.map(g, .40, .64, 0., 1.), n.map(age, .15, 1.5, .52, .06)); ink = n.map(n.math('SUBTRACT', n.math('SUBTRACT', e, hair), n.map(r, .35, .75, 0., .045)), -.004, .010); wet = n.math('EXPONENT', n.math('MULTIPLY', n.math('MAXIMUM', age, 0.), -9.))
    return n.out(n('MixShader', [ink, n('BsdfTransparent', Color=(1., 1., 1.)), n.bsdf(Base_Color=n.mix(n.map(g, .34, .68), (.0026, .0024, .0040), (.0125, .0115, .0150)), Roughness=n.map(wet, 0., 1., .46, .17), Specular_IOR_Level=n.map(wet, 0., 1., .05, .40), Specular_Tint=(.52, .70, 1., 1.), Normal=n.bump(g, .30, .10))]))
''' + s[j:]
sub("S['pen'].rotation_mode = 'QUATERNION';", "S['pen'].rotation_mode = 'QUATERNION'; next(n for n in bpy.data.materials['nib'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .06;")
sub("K.move(S['ink'], sheet(turns(t) if t >= T0 - 1e-6 else -1.));", "K.move(S['ink'], sheet(turns(t) if t >= T0 - 1e-6 else -1.)); _f['now'].outputs[0].default_value = turns(t);")
open(f, 'w').write(s)
