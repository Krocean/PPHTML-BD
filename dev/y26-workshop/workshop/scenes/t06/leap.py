"""t06 의 늑대: 바위 위에서 몸을 웅크렸다가, 튕겨 열리는 철망 구멍을 뚫고 우리 쪽으로 뛰어들어 코앞을 오른쪽으로 스쳐 지나간다. 화면이 그의 어두운 옆구리로 꽉 찬 사이에 5장이 조선소의 하늘로 바뀐다.
5장(p05)의 장면을 그대로 지어 늑대와 빛만 남긴다(투명 배경). 늑대의 자리는 카메라에서 본 자리(px, py, 거리)로 적는다. 혼자 돌리면 look/t06-leap.jpg"""
import sys, os, math; Y26 = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y26 + '/k', Y26 + '/assets', Y26 + '/scenes', Y26 + '/scenes/p05', Y26 + '/scenes/t06']
import k26 as K, numpy as np, bpy, p05, wolf as WF, animals as A, way
from scipy.interpolate import PchipInterpolator as PCH
from mathutils import Matrix
START = p05.START; LOOK = p05.LOOK; T0, T1 = 0., .44; sm = way.sm
A._G['wolf']['leap'] = A.Gait(**A.G_LEAP)                                                   # 말의 도약을 늑대의 뼈로 푼다
# 초, 화면 x, 화면 y, 거리(m), 바라보는 방향(도: 0 = 화면 오른쪽, -90 = 우리), 도약의 진행
KEY = np.array([(.075, 322, 447, 17.6, -30, .02), (.11, 336, 420, 13.0, -56, .17), (.15, 362, 398, 8.2, -60, .34), (.19, 404, 394, 4.5, -55, .48), (.225, 470, 402, 2.55, -47, .56), (.257, 566, 404, 1.50, -36, .62), (.285, 690, 396, .95, -26, .67), (.31, 820, 388, .67, -18, .71), (.335, 1080, 382, .60, -12, .75), (.365, 1640, 384, .66, -8, .80), (.40, 2500, 396, .80, -4, .87), (.44, 3700, 420, 1.0, 0, .94)], float)
def still(): return WF.still()
def shut(p, u):
    """달을 보고 울던 입을 다문다(A.mix 는 뼈만 섞어서 벌린 입이 한 번에 닫힌다). u=0 이면 5장 그대로"""
    return WF.gape(p, getattr(WF, 'OPEN', 12.) * (1 - float(sm(u, 0., .55)))) if u > 0 and hasattr(WF, 'gape') else p
def body(p): V = np.asarray(p['v'], float); return V[np.asarray(p['part']) == 0].mean(0)
_P = {}
def gait(u):
    """도약의 한 순간. 왼발과 오른발을 조금 어긋나게"""
    a = A.wolf(u, 'leap', neck=math.radians(-7.)); b = A.wolf(max(u - .055, 0.), 'leap')['q']; q = dict(a['q']); L = np.array(q['leg']); B = np.asarray(b['leg']); L[1] = B[1]; L[3] = .5 * L[3] + .5 * B[3]; q['leg'] = L; q['jaw'] = math.radians(5. * float(sm(u, .1, .4))); return A._out('wolf', q, u, 'leap')
def state(S, t):
    """(자세, 몸 가운데의 월드 자리, 방향)"""
    k = KEY; c0, a0, p0 = S['c0'], S['a0'], S['p0']; e = float(sm(t, .0, .075))
    if t <= .075: u = float(sm(t, .018, .075)); p = shut(WF.mix(p0, gait(KEY[0, 5]), u), u)
    else: p = gait(float(PCH(k[:, 0], k[:, 5])(t)))
    c = way.cam(t); F = c['F']; B = way.basis(c['h'] - way.H0, c['pit'], c['roll'])
    if t < k[0, 0]:
        q = k[0]; c1 = way.cam(q[0]); B1 = way.basis(c1['h'] - way.H0, c1['pit'], c1['roll']); C1 = _un(q[1:4], c1, B1); w = float(sm(t, .02, .075)); C = c0 * (1 - w) + C1 * w; yaw = a0 * (1 - w) + q[4] * w
    else: q = [float(PCH(k[:, 0], k[:, i])(t)) for i in (1, 2)]; d = math.exp(float(PCH(k[:, 0], np.log(k[:, 3]))(t))); C = _un((*q, d), c, B); yaw = float(PCH(k[:, 0], k[:, 4])(t))
    return p, C, yaw
def _un(q, c, B): x, y, d = q; return ((x - 640 + c['sx'] * 1280) / c['F'] * B[0] - (y - 360 - c['sy'] * 1280) / c['F'] * B[1] + B[2]) * d
def iris():
    """늑대의 눈: 공의 z 쪽이 눈길. 검은 동공, 호박빛 홍채, 어두운 테"""
    n = K.N('iris'); v = n('VectorMath', [n.coord('Object')]); v.operation = 'NORMALIZE'; z = n('SeparateXYZ', [v.outputs[0]]).outputs[2]; r = n('TexNoise', Vector=n('Mapping', [n.coord('Object'), None, None, (9., 9., .4)]), Scale=1.6, Detail=4).outputs[0]
    c = n.ramp(n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', r, .5), .05)), (.0, (.004, .003, .002)), (.64, (.010, .006, .003)), (.72, (.26, .10, .018)), (.84, (.80, .40, .08)), (.885, (.50, .22, .04)), (.905, (.002, .002, .002))); return n.out(n.bsdf(Base_Color=c.outputs[0], Emission_Color=c.outputs[0], Emission_Strength=.30, Roughness=.06, Specular_IOR_Level=.8, Coat_Weight=1., Coat_Roughness=.03))
def build():
    S = p05.build(); W = S['W']; keep = {W.skin, W.hair}; S['root'] = r = W.root
    for o in bpy.data.objects:
        if o.type not in ('LIGHT', 'CAMERA', 'EMPTY') and o not in keep: o.hide_render = True
    th, ph = np.meshgrid(np.linspace(0, 2 * np.pi, 15)[:-1], np.linspace(.05, np.pi - .05, 9)); V = np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)], -1).reshape(-1, 3); i = np.arange(8 * 14).reshape(8, 14); j = np.roll(i, -1, 1); F = np.stack([i, i + 14, j + 14, j], -1).reshape(-1, 4)
    S['eyes'] = [K.mesh(f'eye{k}', V.astype('f4'), F.astype(np.int32), iris(), True) for k in range(2)]; S['nose'] = K.mesh('wnose', V.astype('f4'), F.astype(np.int32), K.plain('wnose', (.012, .011, .012), .25), True)
    for o in (*S['eyes'], S['nose']): o.parent = r
    S['p0'] = still(); S['a0'] = math.degrees(r.rotation_euler[2]); S['P0'] = np.array(r.location); a = math.radians(S['a0']); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); S['c0'] = S['P0'] + R @ body(S['p0']) * W.k; S['lit'] = [(S[n], np.array(S[n].location) - S['c0']) for n in ('rim', 'wfill')]; S['e0'] = [o.data.energy for o, _ in S['lit']]; K.SC().render.film_transparent = True; return S
def pose(S, t):
    t = min(max(t, 0.), T1); p, C, yaw = state(S, t); a = math.radians(yaw); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); W = S['W']; r = S['root']; r.rotation_euler[2] = a; r.location = tuple(C - R @ body(p) * W.k); W.eye = np.linalg.solve(R, -np.array(r.location)); S['t'] = t
    if not S.get('fast'): W.set(p)
    H = p['bones'][0][A._sp('wolf').ix['head']]
    for o, e, sd in zip(S['eyes'], np.asarray(p['eye'], float), (1, -1)):                   # 눈길: 앞으로, 조금 바깥으로
        g = H @ np.array([.80, .59 * sd, .06]); x = np.cross([0, 0, 1.], g); x /= np.linalg.norm(x); M = np.eye(4); M[:3, :3] = np.stack([x, np.cross(g, x) * .74, g], 1) * .0218 * W.k; M[:3, 3] = e * W.k; o.matrix_basis = Matrix(M.tolist())
    S['nose'].location = tuple(np.asarray(p['nose'], float).reshape(-1)[:3] * W.k); S['nose'].scale = (.021 * W.k,) * 3
    for o, d in S['lit']: o.location = tuple(C + d)
    S['lit'][0][0].data.energy = S['e0'][0] * (1 - .62 * float(sm(t, .10, .24))); S['lit'][1][0].data.energy = S['e0'][1] * (1 + .8 * float(sm(t, .08, .19)))                       # 멀리서는 밝은 뒷빛이 실루엣을 살리지만, 가까이서는 털이 하얗게 타므로 줄인다
    c = dict(way.cam(t)); K.camera(**way.place(c, -way.H0, (0, 0, 0)))
def dim(t): return 1 - .60 * float(sm(t, .17, .295)) * (1 - float(sm(t, .33, .41)))                  # 코앞에서는 그늘이 된다
def post(S, L, t): S['al'] = np.clip(L['a'], 0, 1).astype(np.float32); return (L['rgb'] * dim(t)).astype(np.float32)
def cut(S, L, t): return S['al']
if __name__ == '__main__':
    import cv2, time; T = [float(q) for q in sys.argv[1].split(',')]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 480; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 8; t0 = time.time(); K.start(w, w * 9 // 16, spp, threads=2, **START); S = build(); print('짓기', round(time.time() - t0, 1)); C = []
    for t in T:
        pose(S, t); bpy.context.view_layer.update(); L = K.shoot(); post(S, L, t); a = S['al'][..., None]; bg = np.linspace(.05, .16, w)[None, :, None] * np.array([.9, .95, 1.1]); im = K.finish((L['rgb'] * dim(t) + bg * (1 - a)).astype('f4'), **LOOK); b = (np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(b, f'{t:.3f} a{float(S["al"].min()):.2f} {L["sec"]:.1f}s', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); C.append(b)
    n = 4; C += [np.zeros_like(C[0])] * (-len(C) % n); cv2.imwrite(Y26 + '/look/t06-leap.jpg', np.concatenate([np.concatenate(C[i:i + n], 1) for i in range(0, len(C), n)]), [1, 90]); print('모두', round(time.time() - t0, 1))
