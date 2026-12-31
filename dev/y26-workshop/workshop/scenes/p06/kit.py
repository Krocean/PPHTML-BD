"""6, 7장이 같이 쓰는 도구: '나'를 한 번 만들어 blend 로 저장해 두고 읽기, 일하는 사람들, 상자·관 묶음"""
import os, sys, math, numpy as np, bpy
import k26 as K, people
HERE = os.path.dirname(os.path.abspath(__file__))
def me(pose='lookup', folder=HERE, **k):
    """people.me 와 같다. people.py 가 바뀌면 다시 만들고, 아니면 저장해 둔 것을 읽는다(0.2초)"""
    f = os.path.join(folder, f'me-{pose}.blend'); s = os.path.join(folder, f'me-{pose}.txt'); key = f'{os.path.getmtime(people.__file__):.0f} {sorted(k.items())}'
    if os.path.exists(f) and os.path.exists(s) and open(s).read() == key:
        with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = a.objects
        for o in b.objects: K.link(o)
        bpy.context.view_layer.update(); return next(o for o in b.objects if o.parent is None)
    o = people.me(pose, **k); bpy.context.view_layer.update()
    try: bpy.data.libraries.write(f, {o, *o.children_recursive}, compress=True); open(s, 'w').write(key)
    except Exception as e: print('cache', e)
    return o
def cached(name, make, folder=HERE):
    """무거운 배열을 npz 로 한 번만 계산한다. make() -> dict"""
    f = os.path.join(folder, name + '.npz')
    if os.path.exists(f):
        try: return dict(np.load(f))
        except Exception: pass
    d = make(); np.savez(f, **d); return d
def boxes(B):
    """B (n,6) = 가운데 xyz, 크기 xyz [, 9번째까지: z축 돌림(rad)] -> V, F"""
    B = np.atleast_2d(np.asarray(B, float)); n = len(B); c = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); P = c[None] * B[:, None, 3:6]
    if B.shape[1] > 6: a = B[:, 6]; ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; P = np.stack([P[..., 0] * ca - P[..., 1] * sa, P[..., 0] * sa + P[..., 1] * ca, P[..., 2]], -1)
    f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); return (P + B[:, None, :3]).reshape(-1, 3), (f[None] + np.arange(n)[:, None, None] * 8).reshape(-1, 4)
POSES = dict(
 look=dict(el=(-.30, -.06, 1.14), wl=(-.20, .10, .98), er=(.27, -.05, 1.12), wr=(.29, .03, .87), ll=(-.11, .0), lr=(.13, .05), head=.30),
 point=dict(el=(-.28, -.04, 1.13), wl=(-.27, .05, .88), er=(.36, .14, 1.50), wr=(.46, .30, 1.74), ll=(-.12, -.02), lr=(.14, .06), head=.32),
 walk=dict(el=(-.27, .06, 1.13), wl=(-.25, .24, .98), er=(.27, -.13, 1.14), wr=(.27, -.16, .89), ll=(-.10, -.27), lr=(.10, .25), head=.02),
 carry=dict(el=(-.27, .05, 1.16), wl=(-.17, .27, 1.13), er=(.27, .05, 1.16), wr=(.17, .27, 1.13), ll=(-.11, .02), lr=(.12, .0), head=-.05),
 hips=dict(el=(-.40, -.09, 1.17), wl=(-.19, .03, 1.02), er=(.40, -.09, 1.17), wr=(.19, .03, 1.02), ll=(-.15, .0), lr=(.15, .02), head=.12),
 kneel=dict(el=(-.24, .22, .72), wl=(-.08, .42, .66), er=(.24, .24, .74), wr=(.07, .46, .70), ll=(-.12, -.02), lr=(.13, .0), head=-.28, down=.46))
def _worker(name):
    p = POSES[name]; dn = p.get('down', 0.); C = people.Chain; fs = []
    for s, k in ((-1, 'll'), (1, 'lr')):
        fx, fy = p[k]; hip = np.array([s * .095, 0, .93 - dn])
        if dn: kn = np.array([s * .13, .30 if s > 0 else .12, .50 if s > 0 else .10]); an = np.array([s * .13, .26 if s > 0 else -.28, .10])
        else: an = np.array([fx, fy - .02, .10 + (.05 if fy < -.2 else 0)]); kn = (hip + an) / 2 + [0, .045, .01]
        fs.append((C([(*hip, .098, .102), (*(hip * .5 + kn * .5), .088, .092), (*kn, .074, .078), (*(kn * .5 + an * .5), .072, .074), (*an, .066, .068)]), .03)); fs.append((C([(an[0], an[1] - .055, .052, .042, .046), (an[0], an[1] + .05, .056, .048, .052), (an[0] + .012 * s, an[1] + .175, .040, .044, .036)], lat=(1, 0, 0)), .02))
    z = lambda q: q - dn * (1 if q > .8 else 1); ln = .16 if dn else .0; B = lambda x, y, q: (x, y + ln * (q - .9) / .5 * 1.6, q - dn)
    fs.append((C([(*B(0, -.005, .88), .165, .125), (*B(0, 0, 1.02), .165, .122), (*B(0, 0, 1.16), .172, .124), (*B(0, 0, 1.31), .188, .130), (*B(0, -.01, 1.42), .165, .098), (*B(0, 0, 1.50), .062, .062)]), .035))
    for s, e, w in ((-1, 'el', 'wl'), (1, 'er', 'wr')):
        sh = np.array(B(s * .185, -.01, 1.395)); el, wr = np.array(p[e]), np.array(p[w]); fs.append((C([(*sh, .068, .070), (*(sh * .5 + el * .5), .060, .062), (*el, .052, .054), (*wr, .042, .043)]), .025)); d = wr - el; d /= np.linalg.norm(d); fs.append((C([(*(wr + d * .01), .040, .034), (*(wr + d * .10), .034, .026)]), .012))
    hd = np.array(B(0, .01, 1.60)); fs.append((C([(*(hd - [0, 0, .06]), .062, .072), (*(hd + [0, 0, .03]), .072, .088)]), .015)); lo, hi = people.bounds([c for c, _ in fs], .02); v, f = people.iso(people.union(fs), lo, hi, .0155); v = people.relax(v, f, 1); q = v.copy(); q[:, 1] -= ln * (q[:, 2] + dn - .9) / .5 * 1.6; q[:, 2] += dn
    arm = (np.abs(v[:, 0]) > .20); tor = (q[:, 2] > .98) & (q[:, 2] < 1.47) & ~arm & (np.abs(q[:, 1]) < .2); st = tor & (((q[:, 2] > 1.07) & (q[:, 2] < 1.125)) | ((q[:, 2] > 1.27) & (q[:, 2] < 1.325)) | ((np.abs(np.abs(q[:, 0]) - .095) < .024) & (q[:, 2] > 1.12))); part = np.zeros(len(v), np.float32); part[tor] = 1; part[st] = 2; part[v[:, 2] < .105] = 3; part[np.linalg.norm(v - hd, axis=1) < .125] = 4
    a = p['head']; ca, sa = math.cos(a), math.sin(a); H = []; th = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    for t in np.linspace(0, math.pi / 2, 9): H.append(np.stack([.118 * math.cos(t) * np.cos(th), .142 * math.cos(t) * np.sin(th), np.full(28, .112 * math.sin(t))], 1))
    brim = np.stack([(.132) * np.cos(th), .156 * np.sin(th) + .038 * np.clip(np.sin(th), 0, 1) ** 2, -.012 - .012 * np.clip(np.sin(th), 0, 1)], 1); H = [brim * [.93, .93, 1.] - [0, 0, .006], brim] + H; h = np.concatenate(H); hf = people.grid_faces(28, len(H)); h = np.stack([h[:, 0], h[:, 1] * ca - h[:, 2] * sa, h[:, 1] * sa + h[:, 2] * ca], 1) + hd + [0, .005, .048]; n = len(v)
    return dict(v=np.concatenate([v, h]).astype(np.float32), f3=f.astype(np.int32), f4=(hf + n).astype(np.int32), part=np.concatenate([part, np.full(len(h), 5)]).astype(np.float32))
def workers():
    """자세마다 그물 하나. 돌려주는 것: {자세: 물체(보이지 않는 곳에 둔 원본의 data)}"""
    out = {}; n = K.N('worker'); at = n('Attribute', attribute_name='part').outputs['Fac']; rnd = n('ObjectInfo').outputs['Random']; c = n.coord('Object'); f = n('TexNoise', Vector=c, Scale=9., Detail=5).outputs[0]; suit = n.ramp(rnd, (0., (.030, .042, .075)), (.35, (.055, .058, .062)), (.7, (.040, .055, .060)), mode='CONSTANT'); vest = n.ramp(rnd, (0., (.75, .16, .015)), (.55, (.52, .62, .03)), mode='CONSTANT'); hat = n.ramp(rnd, (0., (.85, .50, .02)), (.80, (.75, .74, .70)), mode='CONSTANT')
    eq = lambda k: n.math('COMPARE', at, k, .5); col = n.mix(eq(1.), suit.outputs[0], vest.outputs[0]); col = n.mix(eq(2.), col, (.72, .72, .70)); col = n.mix(eq(3.), col, (.02, .017, .015)); col = n.mix(eq(4.), col, (.38, .22, .15)); col = n.mix(n.map(f, .35, .7, 0., .5), col, n.mix(.65, col, (.02, .018, .016))); col = n.mix(eq(5.), col, hat.outputs[0]); r = n.mix(eq(5.), (.8, .8, .8), (.22, .22, .22)); m = n.out(n.bsdf(Base_Color=col, Roughness=r, Normal=n.bump(f, .5, .02)))
    for k in POSES: d = cached('worker-' + k, lambda: _worker(k)); fc = np.concatenate([np.c_[d['f3'], d['f3'][:, 2]], d['f4']]) if False else None; o = _mixed('worker-' + k, d, m); out[k] = o.data; bpy.data.objects.remove(o)
    return out
def _mixed(name, d, m):
    v, a, b = d['v'], d['f3'], d['f4']; me_ = bpy.data.meshes.new(name); me_.vertices.add(len(v)); me_.vertices.foreach_set('co', v.ravel()); L = np.r_[a.ravel(), b.ravel()].astype(np.int32); me_.loops.add(len(L)); me_.loops.foreach_set('vertex_index', L); me_.polygons.add(len(a) + len(b)); me_.polygons.foreach_set('loop_start', np.r_[np.arange(len(a)) * 3, len(a) * 3 + np.arange(len(b)) * 4].astype(np.int32)); me_.polygons.foreach_set('use_smooth', np.ones(len(a) + len(b), bool)); t = me_.attributes.new('part', 'FLOAT', 'POINT'); t.data.foreach_set('value', d['part']); me_.update(calc_edges=True); me_.validate(); me_.materials.append(m); o = bpy.data.objects.new(name, me_); K.link(o); return o
def place(data, name, loc, yaw=0., s=1.):
    o = bpy.data.objects.new(name, data); K.link(o); o.location = loc; o.rotation_euler = (0, 0, yaw); o.scale = (s,) * 3; return o
