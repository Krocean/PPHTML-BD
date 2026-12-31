"""넘김 9→10: 해가 등불이 된다. 코로나가 시계 방향으로 말려 들며 검은 해가 빛 한 알로 오므라들고, 그 한 알이 떨어져 '나'의 등불에 담긴다.
카메라는 등불로 내려앉았다가 곧장 하늘로 솟아 내려다본다. 그림자가 바퀴살처럼 뻗으며 손을 잡은 사람들의 원이 드러난다."""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p09', Y + '/scenes/p10']
import math, numpy as np, cv2, bpy, film as FL, k26 as K
from mathutils import Euler, Quaternion
sys.path.append(Y + '/scenes/t11'); import shiftfix; shiftfix.install(); sys.path.insert(0, Y + '/scenes/t10'); import alpha
DUR = 2.5; TF, TH = .46, .95                                  # 빛 한 알이 떨어지기 시작하는 때, 등불에 담기는 때
SW = 1.02                                                   # 들판이 바뀌는 때(등불이 화면 가운데 가장 클 때)
CUES = [(.02, 'rush', .5), (.05, 'shimmer', .6), (TF, 'dive', .8), (TH, 'bell', 1.), (TH + .02, 'ignite', .7), (1.12, 'rush', 1.), (1.65, 'crowd', .35)]
ss = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); PXR = 172.                             # 가장 클 때의 등불 반지름(px)
def place(P, x, y):
    """렌즈 틀을 밀어 월드의 점 P 가 화면 (x,y) 에 오게 한다"""
    c = K.SC().camera; c.data.shift_x = c.data.shift_y = 0.; bpy.context.view_layer.update(); q, _ = K.px(P, c); c.data.shift_x, c.data.shift_y = (q[0, 0] - x) / 1280, (y - q[0, 1]) / 1280; bpy.context.view_layer.update()
def lamp(S): import people; return np.array(people.lantern_pos(S['me']))
def halo(h, w, B, r, a):
    """빛이 담기는 순간 등불(가운데 B px, 반지름 r px)에서 번지는 빛. a: 담긴 뒤의 시간. 두 들판이 같은 빛을 쓰므로 바뀌는 때가 이어진다"""
    k = w / 1280; y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((x + .5) / k - B[0], (y + .5) / k - B[1]); q = np.maximum(d - r * .5, 0); return ((1.7 * math.exp(-(a / (.07 if a > 0 else .035)) ** 2) + .20 * float(ss((a + .08) / .08))) * (np.exp(-q / (.30 * r + 12)) + .22 * np.exp(-q / (1.1 * r + 60))))[..., None] * np.array([1., .52, .18], np.float32)
def bead(t):
    """빛 한 알의 화면 자리: 해의 가운데 → (활을 그리며) → 등불. 떨어질수록 빠르다"""
    return min(max((t - TF) / (TH - TF), 0), 1) ** 1.9

# ---------------------------------------------------------------- 9장: 해가 오므라들고, 등불로 다가간다
def out_build(S):
    P = S['page']; sk = P.silk; p0 = {}
    def silk(S, X, Y_, R, ppr):                                    # 해가 작아져도 결 그림은 세 벌만 쓴다(크기마다 새로 고르면 느리다)
        q = p0.setdefault('p', ppr); return sk(S, X, Y_, R, q if ppr > .7 * q else q / 2)
    P.silk = silk; rg = np.random.default_rng(2); n = 420; S['dustP'] = dict(u=rg.random(n) ** .7, v=rg.normal(0, 26, (n, 2)), life=rg.uniform(.12, .5, n), a=rg.uniform(.2, 1, n) ** 2, ph=rg.uniform(0, 6.28, n)); S['r0'] = S['sun_r']; S['p0'] = [(o, o.data.energy) for o in S['me'].children_recursive if o.type == 'LIGHT']; S['key0'] = S['key'].data.energy; S['near'] = []
    dim = dict(coat=.74, glove=.84, jersey=.66, skin=.70, knit=.74, cloth=.50, towel=.55, scarf=.45)
    for m in {q.material for o in S['me'].children_recursive for q in o.material_slots if q.material}:                       # 등불 코앞의 소매와 손: 가까이 갈수록 덜 번들거리게 한다(금박처럼 타오르지 않게)
        d = next((v for k, v in dim.items() if m.name.startswith(k)), None)
        if d is None or not m.use_nodes: continue
        for n in [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']:
            b = n.inputs['Base Color']; v = m.node_tree.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; r = n.inputs['Roughness']; x = m.node_tree.nodes.new('ShaderNodeMix'); x.data_type = 'FLOAT'; x.inputs[3].default_value = .86; x.inputs[0].default_value = 0.; v.inputs['Scale'].default_value = 1.
            if b.links: m.node_tree.links.new(b.links[0].from_socket, v.inputs[0])
            else: v.inputs[0].default_value = tuple(b.default_value)[:3]
            if r.links: m.node_tree.links.new(r.links[0].from_socket, x.inputs[2])
            else: x.inputs[2].default_value = r.default_value
            m.node_tree.links.new(v.outputs[0], b); m.node_tree.links.new(x.outputs[0], r); S['near'].append((n, v.inputs['Scale'], x.inputs[0], d, n.inputs['Specular IOR Level'].default_value, n.inputs['Sheen Weight'].default_value))
def out_pose(S, t):
    shiftfix.BOX['S'] = S; P = S['page']; P.pose(S, 0.); bpy.context.view_layer.update(); L = lamp(S); c = K.SC().camera; lens = c.data.lens; F = lens / 36 * 1280; S['F'] = F; u = FL.ease(t, .06, 1.10, 2.0); a = math.atan2(L[0], L[1]) * .75                                             # 등불 앞으로: 옆으로 비껴 보던 눈길이 정면으로
    d1 = .13 * F / PXR; end = L + np.array([-math.sin(a) * d1, -math.cos(a) * d1, .02]); v0 = np.array(c.location) - L; v1 = end - L; r = math.exp((1 - u) * math.log(np.linalg.norm(v0)) + u * math.log(np.linalg.norm(v1))); w = v0 / np.linalg.norm(v0) * (1 - u) + v1 / np.linalg.norm(v1) * u; loc = L + w / np.linalg.norm(w) * r
    q0 = c.rotation_quaternion.copy(); K.camera(tuple(loc), tuple(L), lens=lens); q1 = c.rotation_quaternion.copy(); c.rotation_quaternion = q0.slerp(q1, FL.ease(t, .06, .98, 1.8)); bpy.context.view_layer.update(); q, _ = K.px(L, c); k = FL.ease(t, .06, 1.02, 1.8)
    if k > 0: x, y = q[0]; c.data.shift_x = 0.; tx, ty = x + (640 - x) * k ** 2, y + (372 - y) * k ** 2; c.data.shift_x, c.data.shift_y = (x - tx) / 1280, (ty - y) / 1280; bpy.context.view_layer.update()
    s = float(ss(t / .62)); S['sun_r'] = S['r0'] * max(1 - s, .012) ** 1.15
    if t <= 0: S['unfurl'], S['twist'] = 1., 0.
    else: f = 1.6 - 1.45 * FL.ease(t, 0, .66, 1.6); S['unfurl'] = f if abs(f - 1) > .004 else 1.004; S['twist'] = 2.6 * float(ss(t / .60)) / (1 - S['unfurl'])
    S['corona'] = 1 + 1.3 * float(ss(t / .45)) - 2.3 * float(ss((t - .40) / .26)); S['diamond'] = 1 - float(ss(t / .22)); S['skyk'] = 1 - .62 * float(ss((t - .15) / .6)); S['key'].data.energy = S['key0'] * (1 - .85 * float(ss((t - .2) / .5)))
    g = 1 - .55 * float(ss((t - .15) / .5)) + 3.2 * float(ss((t - TH) / .08)) * (1 - .5 * float(ss((t - TH - .08) / .2)))
    for o, e in S['p0']: o.data.energy = e * g
    k = float(ss((t - .22) / .5))
    for n, v, x, q, sp, sh in S['near']: v.default_value = 1 - q * k; x.default_value = k; n.inputs['Specular IOR Level'].default_value = sp * (1 - .84 * k); n.inputs['Sheen Weight'].default_value = sh * (1 - k)
def out_post(S, L, t):
    P = S['page']; rgb = P.post(S, L, t).astype(np.float32); h, w = L['z'].shape; k = w / 1280; q, z = K.px(np.array([S['sunpos'], lamp(S)])); y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y_ = (x + .5) / k, (y + .5) / k; A, B = q[0], q[1]; glow = float(ss((t - .455) / .12))
    if t > .455:                                                                                      # 모인 빛 한 알과 그 꼬리
        path = lambda tt: (lambda u: A * (1 - u) + B * u + np.array([-150. * math.sin(math.pi * u) * (1 - u) ** .6, 0]))(bead(tt)); n = 40; warm = np.array([1., .90, .72], np.float32)
        for j in range(n):
            tt = t - j * .0045; f = 1 - j / n
            if tt > TH or (j and bead(tt) <= 0): continue
            p = path(tt); d = np.hypot(X - p[0], Y_ - p[1]); s = (1.1 + 2.6 * f ** 2.5) * (1 + .5 * glow); rgb = rgb + (glow * (1.6 * f ** 2.6 * np.exp(-(d / s) ** 2) + ((16. * np.exp(-(d / 4.2) ** 2) + .9 * np.exp(-d / 13.) + .22 * np.exp(-d / 48.) + .035 * np.exp(-d / 170.)) if j == 0 else 0)))[..., None] * warm
        if TF < t < TH + .3:                                                                          # 떨어지며 흩어지는 빛 가루
            q = S['dustP']; u0 = q['u'] * (TH - TF) + TF; a = t - u0; m = (a > 0) & (a < q['life'])
            if m.any():
                p0_ = np.array([path(v) for v in u0[m]]); p = p0_ + q['v'][m] * a[m][:, None] + np.stack([0 * a[m], 60 * a[m] ** 2], 1); fade = (1 - a[m] / q['life'][m]) ** 1.5 * q['a'][m] * (.6 + .4 * np.sin(q['ph'][m] + 60 * t)); C = np.zeros((h, w, 3), np.float32); K._splat(C, np.full((h, w), 1e5, np.float32), (p[:, 0] * k).astype(np.float32), (p[:, 1] * k).astype(np.float32), np.full(len(p), 1., np.float32), np.full(len(p), max(.62 * max(k, .75), .5), np.float32), (np.array([[1., .84, .58]]) * (10. * fade * k * k)[:, None]).astype(np.float32), .15); rgb = rgb + C
    if t > TH - .08:                                                                                  # 담기는 순간: 등불에서 번지는 빛
        rgb = rgb + halo(h, w, B, .13 * S['F'] / z[1], t - TH)
    return rgb

# ---------------------------------------------------------------- 10장: 등불에서 하늘로 솟는다
def asleep(S):
    """가까이서 보이는 얼굴: 감은 눈, 눈썹, 옅은 웃음. 머리 겉면에 가는 선으로 얹는다(쉬는 그림에서는 점보다 작아 보이지 않는다)"""
    import people; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    H = [o for o in S['me'].children_recursive if o.name.startswith('me.head')]; V, F_ = [], []
    for o in H: n = len(V); M = o.matrix_world; V += [M @ v.co for v in o.data.vertices]; F_ += [[i + n for i in q.vertices] for q in o.data.polygons]
    T_ = BVHTree.FromPolygons(V, F_); N = np.array(max(V, key=lambda v: v.z)); R = np.array(S['me'].matrix_world)[:3, :3]; ex, ey = R[:, 0], R[:, 1]                  # 코끝에서 재는 자리(m). 배율은 R 에 들어 있다
    def line(x, y, r, col, name):
        P = []
        for a, b in zip(x, y):
            q = N + ex * a + ey * b; h = T_.ray_cast(Vector((q[0], q[1], N[2] + .3)), Vector((0, 0, -1)))[0]
            if h: P.append(np.array(h) + [0, 0, r * .25])
        v, f = people.tube(np.array(P), r * np.sin(np.linspace(.35, math.pi - .35, len(P))), 8); K.mesh(name, v, f, K.plain(name, col, .8)).parent = None
    u = np.linspace(-1, 1, 15); lash, lip = (.030, .014, .010), (.23, .050, .036)
    for s_ in (-1, 1): line(s_ * .0335 + .0165 * u, .0300 - .0060 * (1 - u ** 2), .0021, lash, f'lash{s_}'); line(s_ * .0345 + .0180 * u, .0520 + .0040 * (1 - u ** 2) - s_ * u * .0012, .0026, lash, f'brow{s_}')
    line(.026 * u, -.0400 + .0120 * u ** 2, .0021, lip, 'lip')
def in_build(S):
    asleep(S)
    S['e'] = (S['fire'].data.energy, S['fire2'].data.energy, S['moon'].data.energy); rg = np.random.default_rng(5); n = 900; S['sp'] = dict(t0=rg.uniform(-.02, .5, n) ** 1.0, th=rg.uniform(0, 2 * math.pi, n), v=rg.gamma(2.2, 1.5, n), up=rg.gamma(2.5, 1.6, n), w=rg.uniform(1., 4., n), life=rg.uniform(.5, 1.5, n), a=rg.uniform(.3, 1., n) ** 2)
PHI0 = 30.                                                  # 등불 곁에서 떠나는 각(도): 大 자로 누운 사람 위로 비스듬히 내려다보며 솟는다
def in_pose(S, t):
    import p10 as P; shiftfix.BOX['S'] = S; ph = t - DUR; S['tau'] = ph; L = np.array(S['lamp'])
    if not S.get('fast'): P.dance(S, ph)
    u = min(max((t - .98) / (DUR - .98), 0), 1); r0 = .13 * 1.22 * P.F / PXR; r1 = P.ZR + P.D - L[2]; g = 1 - (1 - u) ** 2.6; g = g * float(ss(u / .30 + .0)) ** .6 if u < .30 else g; rho = math.exp((1 - g) * math.log(r0) + g * math.log(r1)); phi = math.radians(PHI0 + (90 - PHI0) * float(FL.ease(t, .98, 1.98, 1.7))); e = float(ss((u - .1) / .9))
    loc = L * [1 - e, 1 - e, 1] + rho * np.array([0, -math.cos(phi), math.sin(phi)]) + e * np.array([P.CAMX, P.CAMY, 0]); c = K.camera(tuple(loc), (loc[0], loc[1], 0), lens=P.LENS); c.rotation_quaternion = Euler((math.pi / 2 - phi, 0, 0)).to_quaternion(); m = FL.ease(t, 1.05, 2.4, 1.8); place(L * (1 - m) + np.array([0, 0, P.ZR]) * m, 640 + (P.CIRCLE[0] - 640) * m, 372 + (P.CIRCLE[1] - 372) * m)
    q = float(ss((t - 1.0) / .75)); S['fire'].location.z = P.HF + 3.2 * (1 - q) ** 2; S['fire'].data.energy = S['e'][0] * (.20 + .80 * q); S['fire2'].data.energy = S['e'][1] * (.25 + .75 * q); S['dust'] = float(ss((t - 1.35) / .6)); S['calm'] = FL.ease(t, 1.7, 2.45, 1.8); bpy.context.view_layer.update()
def lens(rgb, B, r):
    """가까이 다가간 렌즈: 등불(가운데 B px, 반지름 r px)만 또렷하고 둘레는 부드럽다. 물러날수록 온 화면이 또렷해진다"""
    h, w = rgb.shape[:2]; k = w / 1280; f = min(r / PXR, 1.) ** 1.35
    if f < .03: return rgb
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((x + .5) / k - B[0], (y + .5) / k - B[1]) / r; s = 7.5 * f * ss((d - 1.2) / 1.5); lv = (0., 1.2, 3., 7.5); pic = [rgb] + [K.blur(rgb, max(q * k, .31)) for q in lv[1:]]; out = np.zeros_like(rgb)
    for i, q in enumerate(lv): a = np.interp(s, lv, np.eye(4)[i]).astype(np.float32); out += pic[i] * a[..., None]
    return out
def in_post(S, L, t):
    import p10 as P; rgb = P.post(S, L, t).astype(np.float32); f = 1 - float(ss((t - 1.05) / .24)); B, zb = K.px(np.array([S['lamp']])); rgb = lens(rgb, B[0], .13 * 1.22 * P.F / zb[0])
    if f > 0: rgb = rgb + f * halo(*L['z'].shape, B[0], .13 * 1.22 * P.F / zb[0], t - TH)
    q = S['sp']; a = t - (SW + q['t0']); m = (a > 0) & (a < q['life'])                                                                 # 등불에서 흩어져 오르는 불티
    if m.any() and t < DUR - .02:
        a = a[m]; u = a / q['life'][m]; rad = .12 + q['v'][m] * (1 - np.exp(-1.6 * a)) / 1.6; th = q['th'][m] - q['w'][m] * a; z = S['lantern_z'] + q['up'][m] * (1 - np.exp(-1.2 * a)) / 1.2; P_ = np.stack([rad * np.cos(th) + S['lamp'][0], rad * np.sin(th) + S['lamp'][1], z], 1); dv = q['v'][m] * np.exp(-1.6 * a); V = np.stack([dv * np.cos(th) + rad * q['w'][m] * np.sin(th), dv * np.sin(th) - rad * q['w'][m] * np.cos(th), q['up'][m] * np.exp(-1.2 * a)], 1); rgb = K.sparks(rgb.astype(np.float32), L['z'], P_, .005, K.fire(.15 + .7 * u) * (22. * q['a'][m] * (1 - u) ** 1.2 * (1 - float(ss((t - 1.9) / .55))))[:, None], V, 1 / 40)
    return rgb
# 빨리 다가가고 솟는 대목(dive, rise)만 열쇠 그림을 촘촘히 둔다. out·dive 는 같은 9장, rise·in 은 같은 10장이고 J1, J2 에서 이어받는다
J1, J2 = .47, 1.80; _9 = dict(row=1, scene='p09', pose=out_pose, post=out_post, build=out_build); _10 = dict(scene='p10', pose=in_pose, post=in_post, build=in_build)
SHOTS = alpha.use({'out': dict(_9, t=(0, J1 + .02), key=12), 'dive': dict(_9, t=(J1 - .02, SW + .16), key=24), 'rise': dict(_10, t=(SW - .04, J2 + .02), key=24), 'in': dict(_10, t=(J2 - .02, DUR), key=15)})
def look(t, LK): return FL.blend(LK['out'], LK['in'], float(ss((t - SW + .02) / .2)))
def mix(t, G):
    g = next(iter(G.values()))['rgb']; h, w = g.shape[:2]; k = w / 1280; u = float(ss((t - SW + .02) / .2)); e = 0. * (1 - u) + .35 * u
    a, b = G.get('out' if t < J1 or 'dive' not in G else 'dive'), G.get('rise' if t < J2 and 'rise' in G else 'in'); A = a['rgb'] * 2 ** (0. - e) if a else None; B = b['rgb'] * 2 ** (.35 - e) if b else None
    if A is None or t >= SW + .15: return B
    if B is None or t <= SW - .03: return A
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); q = np.hypot((x + .5) / k - 640, (y + .5) / k - 372); R = -60 + 1150 * ((t - SW + .03) / .18) ** 1.4; m = ss((R - q) / 220 + .5)[..., None]; rim = np.exp(-((q - R) / 120) ** 2) * .22 * (1 - u); return A * (1 - m) + B * m + rim[..., None] * np.array([1., .5, .18], np.float32)
if __name__ == '__main__': FL.main(globals())
