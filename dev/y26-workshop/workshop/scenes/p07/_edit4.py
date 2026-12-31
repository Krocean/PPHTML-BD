import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/'
f=Y+'p07.py'; s=open(f).read()
def cut(s,a,b,new): i=s.index(a); j=s.index(b,i+5); return s[:i]+new+s[j:]
s=s.replace("kit.cached('crowd2', ","kit.cached('crowd3', ",1)
s=cut(s,'def leather():',"def water(name=",'''def leather():
    """젖은 듯 윤이 나는 매끈한 가죽: 색과 거칠기는 점마다 칠해 두었다(ball.paint). 여기서는 아주 잔 결과 솔기의 그늘, 물막만. s: 솔기까지 거리"""
    n = K.N('leather'); at = lambda k, o='Fac': n('Attribute', attribute_name=k).outputs[o]; c = n.coord('Object'); s = at('s'); far = n.map(s, .10, .34)
    v = n('TexVoronoi', Vector=c, Scale=GRAIN); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = GRAIN; g = n.map(v.outputs[0], 0., .16); hand = n('TexNoise', Vector=c, Scale=.9, Detail=2, Roughness=.5).outputs[0]
    b = n.bump(g, n.math('MULTIPLY', far, .16), .010, n.bump(hand, .10, .12)); return n.out(n.bsdf(Base_Color=at('col', 'Vector'), Roughness=at('ro'), Specular_IOR_Level=.5, Coat_Weight=n.math('MULTIPLY', far, .62), Coat_Roughness=.17, Coat_IOR=1.42, Normal=b))
GRAIN = 10.                                                                            # 가죽 결의 잘기(1 m 에 몇 알)
''')
s=cut(s,'def water(name=','def leaf():','''def water(name='water', attr=True, k=1.):
    """물방울: 굴절 + 또렷한 되비침. attr 이면 공 위의 방울이다: 빛 반대쪽에 모인 빛과 위쪽 빛 하나를 그려 넣고, 그림자는 반쯤만 드리운다"""
    n = K.N(name); lp = n('LightPath'); fr = n('Fresnel', IOR=1.33).outputs[0]; col = (1., 1., 1.); em = None
    if attr:
        A = lambda q, o_='Vector': n('Attribute', attribute_name=q).outputs[o_]; q = n.map(A('sink', 'Fac'), 0., 1.); em = n('Emission', Color=n.mix(A('alb', 'Fac'), (.10, .105, .115), (1., .975, .93)), Strength=n.math('MULTIPLY', n.math('MULTIPLY', q, A('lit', 'Fac')), k)); em = n('AddShader', [em, n('Emission', Color=(1., .97, .92), Strength=n.math('MULTIPLY', A('glint', 'Fac'), 5.5))]); col = n.mix(A('shade', 'Fac'), (1., 1., 1.), (.50, .52, .55)); fr = n.math('MULTIPLY', fr, .55)
    sh = n('MixShader', [fr, n('BsdfRefraction', Roughness=0., IOR=1.33, Color=col), n('BsdfGlossy', Roughness=.20 if attr else .075)])
    if em is not None: sh = n('AddShader', [sh, em])
    s = lp.outputs['Is Shadow Ray']; t = n('BsdfTransparent', Color=n.mix(s, (1., 1., 1.), (.72, .72, .74) if attr else (.8, .8, .8))); m = n.out(n('MixShader', [n.math('MAXIMUM', s, lp.outputs['Is Diffuse Ray']), sh, t])); m.cycles.emission_sampling = 'NONE'; return m
''')
s=s.replace("th = K.tubes('thread', thr, .040, K.plain('thread', (.50, .46, .37), .75), taper=False)","th = K.tubes('thread', thr, .0105, K.plain('thread', (.34, .32, .27), .6), taper=False)")
s=s.replace("w = K.mesh('drops', dv, df, water(k=2.9), attrs=da)","w = K.mesh('drops', dv, df, water('drop', k=1.7), attrs=da)")
s=cut(s,'def skin_data():','def only(l, objs):','''def skin_data():
    def make():
        V, Fc, d0, own_, s_, al_ = ball.skin(360, ORI); d = d0 @ ORI.T; col, ro = ball.paint(d0, own_, s_, al_, d); a = dict(col=col, ro=ro, s=np.minimum(s_, 2.)); B = np.stack([RT, UP, -FW]); dd, r = ball.drops(ORI, B, shun=((.52, .56), (-.60, .30), (.18, -.44))); h, own = ball.relief(dd @ ORI)[:2]; dv, df, uv = ball.cap_mesh(dd, r, h); m = len(dv) // len(dd); nb_ = np.repeat(dd, m, 0); cs = 0.
        for L_, E_ in ((KEY, EK), (FRONT, EF)): l = L_ - (nb_ * R + BALL); d2 = (l * l).sum(1); l /= np.sqrt(d2)[:, None]; cs = cs + E_ / (4 * math.pi * d2) * np.clip((l * nb_).sum(1), 0, 1)
        ss = lambda v, p, q: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (q - p), 0, 1)); x, y = uv.T; rr = np.hypot(x, y); g = np.hypot(x - .16, y - .46); lo = np.hypot(x + .10, y + .22)
        return dict(V=V.astype(np.float32), F=Fc.astype(np.int32), th=ball.threads(ORI).astype(np.float32), dv=dv.astype(np.float32), df=df.astype(np.int32), lit=(cs * .8 / math.pi + .02).astype(np.float32), alb=(np.repeat(own, m) >= 12).astype(np.float32), glint=ss(g, .235, .10).astype(np.float32), sink=(ss(lo, .95, .25) * .30 + ss(rr, .52, .90) * ss(-y, .05, .75) * .9).astype(np.float32), shade=(ss(rr, .60, 1.) * ss(y, -.55, .55)).astype(np.float32), **{'a_' + k: np.asarray(v, np.float32) for k, v in a.items()})
    z = kit.cached('ball3', make, HERE); return z['V'], z['F'], {k[2:]: z[k] for k in z if k.startswith('a_')}, z['th'], z['dv'], z['df'], {k: z[k] for k in ('lit', 'alb', 'glint', 'sink', 'shade')}
''')
open(f+'.new','w').write(s); os.replace(f+'.new',f)
