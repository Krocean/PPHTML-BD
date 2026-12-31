"""3장 2월: 잘못 들어온 동전. 바닥에 앉아 휴대폰을 본다. 화면에서 금화가 분수처럼 솟아 목까지 파묻힌다. 만세! 2.3 에 동전이 모두 휴대폰으로 빨려 들어가고, 만세한 채 혼자 남는다"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets']
import play as P, actors as A, k26 as K, people, numpy as np, bpy
from mathutils import Matrix
from shapely.geometry import box as rect, Point
from shapely.ops import unary_union
e_ = P.ease; rad = math.radians
DUR = 3.2; CUES = [(.42, 'coin'), (.60, 'fountain'), (1.45, 'cheer'), (2.30, 'suck'), (2.86, 'plink')]
P.stage(wide=3.15, at=(0, 0, .90), pitch=9, size='wide', key=1.1, rim=1.1, fill=1.6)
H = 1.68
a = A.actor('man', h=H, wear='jumper pants', hair='short', top=(1., .36, .30), bottom=(.22, .36, .92), shoes=(.95, .93, .88), hair_col=(.20, .11, .07), glow=.05)
# ---------------------------------------------------------------- 휴대폰(실제의 1.7배): 원점 = 가운데, 화면은 -y
PH = A.box((.135, .026, .265), (.88, .90, .96), round=.18, name='phone'); SCM = P.clay('screen', (.55, .86, 1.), .4, 4.); SC = K.mesh('screen', np.array([(-.056, -.0145, -.115), (.056, -.0145, -.115), (.056, -.0145, .115), (-.056, -.0145, .115)]), [[0, 1, 2, 3]], SCM, smooth=False); SC.parent = PH; SE = next(n for n in SCM.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); LAMP = K.light('POINT', (0, 0, 0), e=6., col=(.6, .85, 1.), size=.08, name='screenlight', cam=False)
# ---------------------------------------------------------------- 금화: 테두리와 가운데 B 돋을새김
def coin(n=22):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); prof = [(0, .10), (.78, .10), (.82, .16), (.97, .16), (1., .11), (1., -.11), (.97, -.16), (.82, -.16), (.78, -.10), (0, -.10)]; V = [np.stack([r * np.cos(t), 0 * t + y, r * np.sin(t)], 1) for r, y in prof]; m = len(prof); i = np.arange(m - 1)[:, None] * n; j = np.arange(n)[None]; k = (j + 1) % n; F = [np.stack(np.broadcast_arrays(i + j, i + k, i + n + k, i + n + j), -1).reshape(-1, 4)]; F = [np.concatenate([F[0][:, [0, 1, 2]], F[0][:, [0, 2, 3]]])]; off = m * n
    B = lambda x0, x1, z0, z1, rr: rect(x0, z0, x1 - rr, z1).union(Point(x1 - rr, (z0 + z1) / 2).buffer(rr, resolution=5)); g = unary_union([B(-.36, .36, -.52, .04, .28), B(-.36, .30, -.04, .52, .28)]).difference(unary_union([B(-.12, .16, -.33, -.10, .115), B(-.12, .12, .10, .33, .115)]))
    from shapely import constrained_delaunay_triangles
    try: T = [np.array(q.exterior.coords)[:3] for q in constrained_delaunay_triangles(g).geoms]
    except Exception:
        from shapely.ops import triangulate; T = [np.array(q.exterior.coords)[:3] for q in triangulate(g) if g.contains(q.representative_point())]
    for s in (1, -1):
        for q in T: u_, w_ = q[1] - q[0], q[2] - q[0]; q = q if (u_[0] * w_[1] - u_[1] * w_[0]) * s < 0 else q[::-1]; V.append(np.stack([q[:, 0] * -s, np.full(3, s * .185), q[:, 1]], 1)); F.append(np.array([[off, off + 1, off + 2]])); off += 3
        for ring in (g.exterior, *g.interiors):
            c = np.array(ring.coords); n_ = len(c); lo, hi = [np.stack([c[:, 0] * -s, np.full(n_, s * y), c[:, 1]], 1) for y in (.09, .185)]; V += [lo, hi]; q = np.arange(n_ - 1); F += [np.stack([off + q, off + q + 1, off + n_ + q + 1], 1), np.stack([off + q, off + n_ + q + 1, off + n_ + q], 1)]; off += 2 * n_
    V = np.concatenate(V); F = np.concatenate(F); c = np.where((np.abs(V[:, 1]) > .18)[:, None], (1., .86, .40), np.where((np.hypot(V[:, 0], V[:, 2]) > .8)[:, None], (1., .74, .20), (.88, .50, .06))); return V, F, c
cv, cf, cc = coin(); GOLDS = [P.clay(q, c, .34, .16) for q, c in (('field', (.88, .47, .045)), ('rim', (1., .72, .17)), ('relief', (1., .87, .42)))]; cfv = cv[cf]; CMI = np.where((np.abs(cfv[..., 1]) > .18).all(1), 2, np.where((np.hypot(cfv[..., 0], cfv[..., 2]) > .8).all(1), 1, 0)).astype(np.int32)      # 바탕은 짙고 테두리와 돋을새김은 밝다(면마다 물감)
def gild(o, k=1): [o.data.materials.append(m) for m in GOLDS[1:]]; o.data.polygons.foreach_set('material_index', np.tile(CMI, k)); o.data.update(); return o
N = 330; rg = np.random.default_rng(4); COINS = K.mesh('coins', (cv[None] + rg.random((N, 1, 3))).reshape(-1, 3), (cf[None] + np.arange(N)[:, None, None] * len(cv)).reshape(-1, 3), GOLDS[0], smooth=False); gild(COINS, N); HERO = gild(K.mesh('hero', cv, cf, GOLDS[0], smooth=False))
# 쌓이는 언덕: 앉은 사람의 목까지
RP, ZM = 1.18, .60; TOPR = .30
def hill(r): return ZM * (1 - np.clip((r - TOPR) / (RP - TOPR), 0, 1) ** 1.5)
q = np.sqrt(rg.uniform(.02, 1.06, N)) * RP; th = rg.uniform(-np.pi, np.pi, N); th = np.where(rg.random(N) < .72, -np.pi / 2 + (th / np.pi) * 1.75, th); RX, RY = q * np.cos(th), q * np.sin(th) * .72; RR = q; near = np.hypot(RX, RY) < .22; RX = np.where(near, RX * 1.9, RX); T0 = .56 + 1.0 * np.sort(rg.random(N)) ** .85; TF = rg.uniform(.42, .62, N); AP = .975 * (1 - .46 * rg.random(N) ** 1.4) - .5 * np.maximum(.40 - RR * .3, 0) * .55; CR = rg.uniform(.072, .098, N); LAY = rg.uniform(-.018, .040, N); AP = np.where(T0 > 1.35, np.minimum(AP, .835), AP)                    # 손을 든 뒤에 솟는 동전은 화면 위 끝을 넘지 않게
def rots(ax, an):
    """축과 각(n) -> 회전 (n,3,3)"""
    ax = ax / np.linalg.norm(ax, axis=1)[:, None]; c, s = np.cos(an), np.sin(an); x, y, z = ax.T; C = 1 - c; return np.stack([np.stack([c + x * x * C, x * y * C - z * s, x * z * C + y * s], 1), np.stack([y * x * C + z * s, c + y * y * C, y * z * C - x * s], 1), np.stack([z * x * C - y * s, z * y * C + x * s, c + z * z * C], 1)], 1)
SPIN = rg.normal(0, 1, (N, 3)); W0 = rg.uniform(9, 17, N); slope = np.stack([np.cos(th) * .55, np.sin(th) * .55, 0 * th + 1.], 1); nrm = slope + rg.normal(0, .42, (N, 3)); nrm /= np.linalg.norm(nrm, axis=1)[:, None]; up = np.array([0, 1., 0]); RESTR = rots(np.cross(np.broadcast_to(up, nrm.shape), nrm) + 1e-6, np.arccos(np.clip(nrm @ up, -1, 1))); DS = 2.30 + .34 * (rg.random(N) * .45 + .55 * (1 - np.clip(q / RP, 0, 1))[::1]); TS = rg.uniform(.20, .30, N)
gx = np.linspace(0, 1.04, 26); gt = np.linspace(0, 2 * np.pi, 72, endpoint=False); GR, GT = np.meshgrid(gx * RP, gt, indexing='ij'); i = np.arange(25)[:, None] * 72; j = np.arange(72)[None]; k = (j + 1) % 72; MOUND = K.mesh('mound', np.stack([GR * np.cos(GT), GR * np.sin(GT) * .72, 0 * GR + rg.random(GR.shape)], -1).reshape(-1, 3), np.stack(np.broadcast_arrays(i + j, i + 72 + j, i + 72 + k, i + k), -1).reshape(-1, 4), P.clay('mound', (.62, .34, .035), .5, .03)); MB = .02 * np.sin(GR * 31 + 3 * np.sin(GT * 5)) + .02 * np.sin(GT * 17 + GR * 9)
def pose(t):
    cheer = e_(t, 1.28, 1.52); hop = abs(math.sin(math.pi * (t - 1.52) / .30)) * (1.52 < t < 2.26); fz = e_(t, 2.24, 2.30); look = e_(t, 2.92, 3.08); start = e_(t, .40, .50) * (1 - e_(t, 1.1, 1.3)); br = .4 * math.sin(t * 5)
    b = A.keyed(t, (0, dict(lean=(15, 0), head=(26, 0, 0), hunch=12.)), (.40, dict(lean=(17, 0), head=(30, 0, 0), hunch=13.)), (.52, dict(lean=(-9, 0), head=(-14, 0, 0), hunch=0.)), (.80, dict(lean=(-6, 0), head=(-22, 0, 0))), (1.25, dict(lean=(-3, 0), head=(-10, 0, 0))), (1.52, dict(lean=(-9, 0), head=(-24, 0, 0))), (2.26, dict(lean=(-8, 0), head=(-22, 0, 0))), (2.40, dict(lean=(-2, 0), head=(-6, 0, 0))), (2.92, dict(lean=(-1, 0), head=(-4, 0, 0))), (3.10, dict(lean=(1, 0), head=(6, -8, -28))))
    shake = math.sin(t * 60) * .9 * e_(t, 2.3, 2.4) * (1 - e_(t, 2.80, 2.9)); up_ = lambda g: (166 + 5 * hop, 27 + 4 * hop + g * shake, 20 - 14 * hop, 0); a.pose(at=(0, .06, .035 * hop), face=22 * (1 - cheer), legs='floor', arms=dict(r=up_(1), l=up_(-1)), hands=dict(r='fist', l='fist' if cheer > .5 else 'open'), **b)
    # 휴대폰: 두 손으로 보다가, 오른손에 쥔 채 만세
    f = rad(22 * (1 - cheer)); fw = np.array([math.sin(f), -math.cos(f), 0]); sd = np.array([-math.cos(f), -math.sin(f), 0]); jolt = .02 * math.sin(t * 55) * e_(t, .46, .56) * (1 - e_(t, 1.2, 1.35)); low = np.array([0, .06, .405 + .045 * e_(t, .40, .52)]) + fw * .335 + (0, 0, jolt); high = a.get('hand.r') + np.array([-.01, -.03, .085]); p = low * (1 - cheer) + high * cheer + np.array([-.12, -.10, .10]) * math.sin(math.pi * cheer)
    pit = P.keys(t, (0, 40.), (.38, 40.), (.52, 78.), (1.28, 74.), (1.52, 0.)); R1 = np.stack([-sd, -(-fw), np.array([0, 0, 1.])], 1); Rp = np.stack([np.cross(-(-fw), (0, 0, 1.)), fw, (0, 0, 1.)], 1) @ A.rx(rad(-pit)); Rc = A.rz(rad(-12)); w = cheer; Rm = Matrix(Rp.tolist()).to_quaternion().slerp(Matrix(Rc.tolist()).to_quaternion(), w).to_matrix(); m = np.eye(4); m[:3, :3] = np.array(Rm); m[:3, 3] = p; PH.matrix_world = Matrix(m.tolist())
    if cheer < 1: rr, ll = a.get('hand.r'), a.get('hand.l'); a.hand('r', (p + sd * .085 + (0, 0, -.015)) * (1 - cheer) + rr * cheer, 'open' if cheer < .3 else 'fist'); a.hand('l', (p - sd * .085 + (0, 0, -.015)) * (1 - cheer) + ll * cheer)
    face_ = m[:3, :3] @ np.array([0, -.03, .02]) + p; on = 1 + 2.2 * math.exp(-((t - .46) / .05) ** 2) + .8 * e_(t, .5, .6) * (1 - e_(t, 1.5, 1.7)) + 1.6 * e_(t, 2.28, 2.36) * (1 - e_(t, 2.84, 2.9)); on *= 1 - .97 * e_(t, 2.90, 2.96); SE.inputs['Emission Strength'].default_value = 4 * on; LAMP.location = tuple(p + m[:3, :3] @ np.array([0, -.12, 0])); LAMP.data.energy = 5. * on
    # 언덕
    L = e_(t, .90, 1.56) * (1 - e_(t, 2.27, 2.52)); Lm = e_(t, .90, 1.56) * (1 - e_(t, 2.33, 2.60)); Z = np.maximum(hill(GR) * Lm + MB * Lm - .055, -.05) - .02 * (Lm < .02); ms = .08 + .92 * min(max((Lm - .26) / .74, 0.), 1.) ** .75;                  # 속 언덕은 앉은 몸 안에서 작게 돋아 자라고, 동전이 떠나는 만큼 줄어든다
    V = np.stack([GR * np.cos(GT) * ms, GR * np.sin(GT) * .72 * ms, Z], -1); MOUND.data.vertices.foreach_set('co', V.astype('f4').ravel()); MOUND.data.update(); MOUND.hide_render = bool(Lm < .28)
    # 동전
    sp = .40 + .60 * L ** .75 if t < 2.3 else 1.; rest = np.stack([RX * sp, RY * sp, hill(RR) * (L if t < 2.3 else 1.) + LAY + .012 + .030 * hop * rg_hop], 1); x = np.clip((t - T0) / TF, 0, 1); s0 = face_ + np.stack([.03 * np.cos(th), .03 * np.sin(th), 0 * th], 1); fly = s0 * (1 - x)[:, None] + rest * x[:, None]; fly[:, 2] += AP * 4 * x * (1 - x); R_ = rots(SPIN, W0 * (1 - x) ** 1.3) @ RESTR; pos = fly
    y = np.clip((t - DS) / TS, 0, 1); yy = y ** 2.1; an = 2.6 * yy + 0 * y; d = pos - p; c, s = np.cos(an), np.sin(an); sw = np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1); pos = p + sw * (1 - yy)[:, None] + np.array([0, 0, .22]) * np.sin(np.pi * yy)[:, None]; R_ = rots(SPIN, 11 * yy) @ R_; r = CR * np.clip(x / .10, .0, 1) * (t >= T0) * (1 - e_(y, .72, 1.)); COINS.data.vertices.foreach_set('co', (np.einsum('nij,vj->nvi', R_, cv) * r[:, None, None] + pos[:, None]).astype('f4').ravel()); COINS.data.update()
    # 첫 동전: 크게 튀어 올라 돌며 얼굴을 보여 주고 떨어진다
    x = np.clip((t - .42) / 1.02, 0, 1); q = face_ * (1 - e_(x, 0, .45)) + np.array([.60, -.55, 0]) * e_(x, 0, .45); z = face_[2] + (1.52 - face_[2]) * math.sin(math.pi / 2 * min(x / .42, 1)) if x < .55 else 1.52 - 1.15 * ((x - .55) / .45) ** 2; s = .265 * e_(x, 0, .28) * (1 - e_(t, 1.40, 1.50)); M = np.eye(4); M[:3, :3] = A.rz(rad(12 + 300 * (1 - e_(x, 0, .42)) + 220 * e_(x, .62, 1.))) @ A.rx(rad(8)) * max(s, 1e-3); M[:3, 3] = (q[0], q[1], z); HERO.matrix_world = Matrix(M.tolist()); HERO.hide_render = bool(s < .01)
rg_hop = rg.uniform(.3, 1., N)
if __name__ == '__main__' and '--fast' in sys.argv: pose(2.0); bpy.context.view_layer.update(); P.draw()                       # 빠른 그리개는 처음 본 크기로 되비침 조각을 고른다. 첫 장에는 동전이 아직 없으므로, 가득 쌓인 순간을 먼저 한 번 보여 준다(금빛이 팔과 얼굴에 비친다)
if __name__ == '__main__': P.write('c03-coins', DUR, pose, only=[0, .43, .55, .75, .95, 1.2, 1.4, 1.65, 2.2, 2.4, 2.5, 2.62, 2.75, 2.9, 3.17] if '--try' in sys.argv else None, cols=5)
