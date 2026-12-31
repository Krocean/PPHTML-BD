"""광화문. 가운데가 원점, 앞이 -y, 1 단위 = 1 m.  build() -> {'gate': 빈 물체, 'mats':..., 'eaves': 처마 밑 등 자리}
육축(화강암, 홍예 셋) · 여장 · 중층 문루(정면 3칸 측면 2칸, 다포) · 우진각지붕 두 겹(앙곡, 안허리, 겹처마, 선자연, 기왓골, 양성한 용마루와 추녀마루, 취두, 용두, 잡상 일곱) · 현판 · 궁장"""
import sys, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k']
import k26 as K, numpy as np, bpy, cv2
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
Y_ = '/tmp/claude-0/s/062179889096/scratchpad/y26'
# ---------------------------------------------------------------- 그물 모으기
_Q = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
class Acc:
    def __init__(s): s.d = {}
    def add(s, m, v, f): s.d.setdefault(m, []).append((np.asarray(v, float), np.asarray(f, int)))
    def box(s, m, c, size, R=None, taper=1.):
        x, y, z = np.asarray(size) / 2; v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x * taper, -y * taper, z], [x * taper, -y * taper, z], [x * taper, y * taper, z], [-x * taper, y * taper, z]]); s.add(m, (v @ np.asarray(R).T if R is not None else v) + c, _Q)
    def beam(s, m, a, b, w, h, up=(0, 0, 1.)):
        """a -> b 를 잇는 각재. w 폭, h 높이"""
        a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; L = np.linalg.norm(t); t /= L; x = np.cross(t, up); x /= np.linalg.norm(x); u = np.cross(x, t); s.box(m, (a + b) / 2, (w, L, h), np.stack([x, t, u], 1))
    def tube(s, m, p, r, nu=8, cap=None):
        p = np.asarray(p, float); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; x = np.array([1., 0, 0]) if abs(T[0][0]) < .8 else np.array([0, 0, 1.]); X = []
        for t in T: x = x - (x @ t) * t; x /= np.linalg.norm(x); X.append(x)
        X = np.array(X); Y_ = np.cross(T, X); a = np.linspace(0, 2 * np.pi, nu, endpoint=False) + np.pi / nu; r = np.broadcast_to(r, (len(p),)); V = p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y_[:, None]); n = len(p); u, v = np.meshgrid(np.arange(nu), np.arange(n - 1)); q = v * nu + u; b = v * nu + (u + 1) % nu; s.add(m, V.reshape(-1, 3), np.stack([q, b, b + nu, q + nu], -1).reshape(-1, 4))
        for e, k in ((0, 1), (n - 1, -1)):
            o = e * nu; F = [[o + 0, o + i, o + i + 1, o + min(i + 2, nu - 1)] for i in range(1, nu - 2, 2)]; s.add(cap or m, V.reshape(-1, 3), np.array(F)[:, ::k])
    def grid(s, m, P, flip=False):
        n, k = P.shape[:2]; i = np.arange(n * k).reshape(n, k); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); s.add(m, P.reshape(-1, 3), f[:, ::-1] if flip else f)
    def poly(s, m, pts, y0, y1, R=None, o=(0, 0, 0)):
        """xz 평면의 다각형을 y0..y1 로 두껍게 (삼각으로 채움)"""
        from shapely.ops import triangulate
        g = Polygon(pts).buffer(0); g = [g] if g.geom_type == 'Polygon' else list(g.geoms); R = np.eye(3) if R is None else np.asarray(R)
        for p in g:
            c = np.array(p.exterior.coords)[:-1]; n = len(c)
            for y, k in ((y0, 1), (y1, -1)):
                for t in triangulate(p):
                    if t.representative_point().within(p): q = np.array(t.exterior.coords)[:3]; q = q if Polygon(q).exterior.is_ccw else q[::-1]; q = np.r_[q, q[-1:]]; q[3] = (q[2] + q[0]) / 2; v = np.c_[q[:, 0], np.full(4, y), q[:, 1]]; s.add(m, v @ R.T + o, [[0, 1, 2, 3][::k]])
            v = np.r_[np.c_[c[:, 0], np.full(n, y0), c[:, 1]], np.c_[c[:, 0], np.full(n, y1), c[:, 1]]]; i = np.arange(n); j = (i + 1) % n; s.add(m, v @ R.T + o, np.stack([i, i + n, j + n, j], 1))
    def ball(s, m, c, r, nu=8, nv=6):
        t = np.linspace(0, 2 * np.pi, nu, endpoint=False); u = np.linspace(-np.pi / 2, np.pi / 2, nv); V = np.array([[math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)] for b in u for a in t]) * np.asarray(r) + c; a, b = np.meshgrid(np.arange(nu), np.arange(nv - 1)); q = b * nu + a; w = b * nu + (a + 1) % nu; s.add(m, V, np.stack([q, w, w + nu, q + nu], -1).reshape(-1, 4))
    def out(s, mats, par, smooth=()):
        o = {}
        for m, L in s.d.items():
            V, F, n = [], [], 0
            for v, f in L: V.append(v); F.append(f + n); n += len(v)
            q = K.mesh('gate.' + m, np.concatenate(V), np.concatenate(F), mats[m], smooth=m in smooth); q.parent = par; o[m] = q
        return o
# ---------------------------------------------------------------- 지붕
P = .345                                               # 기왓골 사이
def _ribs(a, b):
    """a..b 를 기왓골로 나눈 표본: 자리, 골의 높이"""
    n = max(int(round((b - a) / P)), 1); p = (b - a) / n; s = np.array([-.5, -.36, -.262, -.235, -.17, -.09, 0, .09, .17, .235, .262, .36]); r = .235; h = np.where(np.abs(s) <= r, np.sqrt(np.maximum(r * r - s * s, 0)) * .92, -.05 * np.cos(np.pi * (np.abs(s) - .5) / .5) + .012); x = (a + (np.arange(n)[:, None] + .5 + s[None]) * p).ravel(); return np.r_[x, b], np.r_[np.tile(h * p, n), h[0] * p], a + (np.arange(n) + .5) * p
class Roof:
    """한 층의 지붕. W, D 처마 끝의 반 너비·반 깊이(가운데), z 처마 끝 높이, up 앙곡, out 안허리, wx wy 기둥 줄, top: None=용마루까지 / (x,y)=위층 벽까지"""
    def __init__(s, W, D, z, up, out, wx, wy, top=None, a=.40, b=.105): s.W, s.D, s.z, s.up, s.out, s.wx, s.wy, s.top, s.a, s.b = W, D, z, up, out, wx, wy, top, a, b; s.dm = D if top is None else D - top[1]
    def c(s, q): return np.abs(q) ** 2.7
    def H(s, d): d = np.maximum(d, -1.); return s.a * d + s.b * .5 * d * np.abs(d)
    def pt(s, side, x, d):
        """side 0 앞 1 오른쪽 2 뒤 3 왼쪽. x: 처마를 따라(가운데 0), d: 처마 끝에서 안으로. 윗면(기와 바탕)의 점"""
        L = s.W if side % 2 == 0 else s.D; E = s.D if side % 2 == 0 else s.W; q = np.clip(np.abs(x) / L, 0, 1.06); o = s.out * q ** 2.2; z = s.z + s.H(d) + s.up * s.c(q) * np.clip(1 - d / (s.dm * 1.05), 0, 1.2) ** 1.35; X = x * (1 + s.out / L * np.clip(1 - d / 5., 0, 1)); Yy = -(E + o * np.clip(1 - d / 6., 0, 1) - d); return s.turn(side, X, Yy, z)
    def turn(s, side, x, y, z): return np.stack({0: (x, y, z), 1: (-y, x, z), 2: (-x, -y, z), 3: (y, -x, z)}[side], -1)
    def build(s, A, slim=False):
        for side in range(4):
            L = s.W if side % 2 == 0 else s.D; O = s.D if side % 2 == 0 else s.W
            if s.top is None: rx = s.W - s.D; dmax = lambda x: np.where(np.abs(x) < rx, s.D, L - np.abs(x)) if side % 2 == 0 else L - np.abs(x)
            else: tx = s.top[0] if side % 2 == 0 else s.top[1]; dt = O - (s.top[1] if side % 2 == 0 else s.top[0]); dmax = lambda x: np.minimum(dt + .05, L - np.abs(x))
            x, h, cx = _ribs(-L + .02, L - .02); m = 26; v = np.linspace(0, 1, m)[:, None]; dm = np.maximum(dmax(x), .02)[None]; d = v * dm; G = s.pt(side, np.repeat(x[None], m, 0), d); e = h * np.clip(dm / .5, 0, 1); G[..., 2] += e; A.grid('tile', G)
            # 처마 끝: 막새(동그란 와당)와 흰 와구토, 아래로 드리운 암막새
            for k in cx:
                p = s.pt(side, k, -.01); n = s.turn(side, 0., -1., 0.) * 1.; r = .088; t = np.linspace(0, 2 * np.pi, 8, endpoint=False); ex = s.turn(side, 1., 0., 0.); V = np.array([p + ex * r * math.cos(q) + np.array([0, 0, 1.]) * (r * math.sin(q) + .035) + n * .015 for q in t]); A.add('drip', V, [[0, 1, 2, 3], [0, 3, 4, 7], [4, 5, 6, 7]])
            xs = np.linspace(-L, L, max(24, int(L * 8))); a = s.pt(side, xs, 0.); b = a - [0, 0, .11]; A.grid('drip2', np.stack([b, a]))
            i1 = s.pt(side, xs, .10) - [0, 0, .13]; i2 = i1 - [0, 0, .10]; A.grid('red', np.stack([i2, i1])); i3 = s.pt(side, xs, .22) - [0, 0, .23]; A.grid('red', np.stack([i3, i2]))     # 평고대
            # 겹처마: 부연(네모)과 서까래(둥근). 귀에서는 부챗살(선자연)
            wl = s.wx if side % 2 == 0 else s.wy; wo = s.wy if side % 2 == 0 else s.wx; n = int(round(2 * L / P)); ks = (np.arange(n) + .5) / n * 2 * L - L; I = []; J = []
            for k in ks:
                q = np.clip(np.abs(k) - (wl - .3), 0, None); inx = np.sign(k) * min(abs(k), wl - .3 + q * .10); ov = O - wo; e0 = s.pt(side, k, .16) - [0, 0, .225]; e1 = s.pt(side, k, 1.02) - [0, 0, .30]; w = s.turn(side, inx, -(wo - .2), s.z + s.H(ov) - .50); t = (w - e1); r0 = e1 - t / np.linalg.norm(t) * .30 + [0, 0, -.03]; f1 = e0 + (e1 - e0) * 1.45; A.beam('green', e0, f1, .105, .125); A.beam('cap', e0 - (f1 - e0) / np.linalg.norm(f1 - e0) * .012, e0, .085, .105)
                A.tube('red2', [r0, w + [0, 0, -.02]], .078, 8, 'cap2'); I.append(e0 + [0, 0, .075]); J.append(w + [0, 0, .10])
            I, J = np.array(I), np.array(J); A.grid('soffit', np.stack([I * (1 - u) + J * u + np.array([0, 0, .05 * math.sin(u * 3.1)]) for u in np.linspace(0, 1, 6)]))
        # 추녀마루: 흰 회. 위쪽은 높고(용두로 끝난다), 아래쪽은 낮게 이어지며 잡상이 앉는다
        for sx in (-1, 1):
            for sy in (-1, 1):
                dt = s.dm; n = 40; d = np.linspace(dt - (.0 if s.top is None else .05), .12, n); L = s.W; x = s.W - d; p = s.pt(0, x, d); p[:, 0] = (s.W + s.out - d * (1 + s.out / 6)) * 1.; p[:, 1] = -(s.D + s.out - d * (1 + s.out / 6)); p[:, 0] *= sx; p[:, 1] *= -sy; cut = np.searchsorted(-d, -2.45); s.ridge(A, p[:cut + 1], .50, .30); s.ridge(A, p[cut:], .24, .26); t = p[-1] - p[-6]; t[2] = 0; t /= np.linalg.norm(t); s.yong(A, p[cut] + [0, 0, .30], t)
                for j in range(7): u = .30 + j * .295; i = np.interp(u, d[::-1], np.arange(n)[::-1]); k = int(i); q = p[k] + (p[min(k + 1, n - 1)] - p[k]) * (i - k); s.imp(A, q + [0, 0, .24], t, j)
                e = p[-1] - [0, 0, .22]; A.beam('green', e - t * 2.6 + [0, 0, -.32], e + t * .10, .20, .24); A.ball('lime', e + t * .16, (.13, .13, .15))      # 추녀와 토수
    def ridge(s, A, p, h, w):
        """마루: 흰 회를 바른 담 같은 줄 + 맨 위 기와 한 줄"""
        T = np.gradient(p, axis=0); T[:, 2] = 0; T /= np.linalg.norm(T, axis=1)[:, None]; X = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); sec = np.array([(-w / 2 - .02, -.25), (-w / 2, h * .55), (-w / 2 * .86, h), (w / 2 * .86, h), (w / 2, h * .55), (w / 2 + .02, -.25)]); G = np.stack([p + X * a + np.array([0, 0, 1.]) * b for a, b in sec]); A.grid('lime', G)
        for e in (0, -1): A.add('lime', G[:, e], [[0, 1, 4, 5], [1, 2, 3, 4]])
        A.tube('tile', p + np.array([0, 0, h + .03]), w * .34, 8)
    def yong(s, A, p, t):
        """용두: 마루 끝의 용머리"""
        x = t; y = np.array([-t[1], t[0], 0]); R = np.stack([x, y, [0, 0, 1.]], 1); A.poly('tilek', [(-.30, -.30), (.16, -.30), (.34, -.10), (.36, .10), (.20, .16), (.30, .34), (.16, .42), (.05, .30), (-.02, .52), (-.16, .60), (-.20, .40), (-.32, .30)], -.12, .12, R, p)
    def imp(s, A, p, t, j):
        """잡상: 맨 앞은 말을 탄 대당사부, 뒤로 웅크린 짐승들"""
        k = 1.12 if j == 0 else 1. - .02 * j; f = t; A.ball('tilek', p + [0, 0, .13 * k], (.085 * k, .085 * k, .15 * k), 7, 5); A.ball('tilek', p + f * .055 + [0, 0, .32 * k], (.062 * k, .062 * k, .072 * k), 7, 5); A.ball('tilek', p + f * .09 + [0, 0, .06], (.09, .07, .06), 6, 4)
        if j == 0: A.ball('tilek', p + [0, 0, .43 * k], (.075, .075, .045), 7, 4)
        else: A.ball('tilek', p - f * .05 + [0, 0, .40 * k], (.022, .022, .055), 5, 4)
def main_ridge(A, R):
    rx = R.W - R.D + .1; x = np.linspace(-rx, rx, 50); z = R.z + R.H(R.D) + .42 * np.abs(x / rx) ** 2.2; p = np.stack([x, 0 * x, z], 1); R.ridge(A, p, .95, .40)
    for s in (-1, 1): A.poly('tilek', [(s * a, b) for a, b in [(-.62, -.30), (.42, -.30), (.52, .10), (.40, .55), (.56, .95), (.50, 1.42), (.22, 1.72), (-.10, 1.66), (-.22, 1.40), (.02, 1.34), (.12, 1.12), (-.04, .92), (-.38, .98), (-.66, .80), (-.72, .45), (-.56, .30)]], -.20, .20, None, p[0 if s < 0 else -1] + [s * .10, 0, .02])
# ---------------------------------------------------------------- 공포와 벽
def bracket(A, p, side, R):
    """다포 한 짝: 출목 셋, 첨차와 소로, 쇠서"""
    ex = R.turn(side, 1., 0., 0.); ey = R.turn(side, 0., -1., 0.); M = np.stack([ex, ey, [0, 0, 1.]], 1); B = lambda m, x, y, z, a, b, c, t=1.: A.box(m, p + M @ np.array([x, y, z]), (a, b, c), M, t)
    B('green2', 0, 0, .10, .34, .34, .20, 1.2)
    for k in range(4):
        z = .28 + k * .27; o = .30 * k; B('green', 0, o / 2 + .05, z, .115, o + .62, .19); B('cap', 0, o + .42, z + .035, .10, .16, .10)
        A.beam('orange' if k % 2 else 'green2', p + M @ np.array([0, o + .36, z - .02]), p + M @ np.array([0, o + .62, z + .075 + .02 * k]), .085, .10)
        for q in range(k + 1):
            w = (.98 if (k - q) % 2 == 0 else 1.30) * (.92 if k == 3 else 1.); y = .30 * q; B('green' if (k + q) % 2 else 'blue', 0, y, z, w, .10, .175); [B('cap', sg * w / 2, y, z + .01, .022, .104, .15) for sg in (-1, 1)]; [B('red', sg * w * .42, y, z + .135, .15, .15, .095, 1.15) for sg in (-1, 0, 1)]
def storey(A, R, z0, zc, wx, wy, xs, ys, sill, br=1.50, door=True):
    """기둥, 창방·평방, 판벽, 공포. zc: 기둥 위 높이"""
    pts = [(x, sy * wy) for x in xs for sy in (-1, 1)] + [(sx * wx, y) for y in ys for sx in (-1, 1)]
    for x, y in dict.fromkeys(pts): A.tube('red', [(x, y, z0), (x, y, zc)], [.33, .29], 14); A.box('green', (x, y, zc - .16), (.66, .66, .30)); A.box('orange', (x, y, zc - .36), (.62, .62, .06)); A.box('blue', (x, y, zc - .44), (.61, .61, .07))
    for side in range(4):
        L, O, g = (wx, wy, xs) if side % 2 == 0 else (wy, wx, ys); T = lambda x, y, z: R.turn(side, x, -y, z); ex = np.abs(T(1., 0., 0.)); n = np.abs(T(0., 1., 0.)); sz = lambda a, b, c: ex * a + n * b + np.array([0, 0, c]); A.box('green', T(0., O, zc - .17), sz(2 * L, .24, .30)); A.box('red', T(0., O, zc + .09), sz(2 * L + .7, .52, .19)); A.box('cap', T(0., O + .262, zc + .10), sz(2 * L + .7, .01, .05)); gs = sorted(g)
        for a, b in zip(gs[:-1], gs[1:]):
            w = b - a; c = (a + b) / 2
            for u, m in ((.055, 'orange'), (.085, 'white'), (.115, 'blue'), (.150, 'orange'), (.185, 'white')): [A.box(m, T(c + sg * (w / 2 - .33 - u * w * .75), O + .124, zc - .17), sz(.10, .012, .285)) for sg in (-1, 1)]
            A.box('wall', T(c, O - .02, (z0 + zc - .3) / 2), sz(w - .5, .10, zc - .3 - z0)); k = max(2, int(round(w / 1.25))); [A.box('red', T(a + .3 + (w - .6) * i / k, O + .06, (z0 + zc - .3) / 2), sz(.12, .10, zc - .3 - z0)) for i in range(k + 1)]; A.box('red', T(c, O + .06, z0 + sill), sz(w - .5, .11, .14)); A.box('red', T(c, O + .06, zc - .42), sz(w - .5, .11, .12))
        nb = max(2, int(round(2 * L / br)));
        for i in range(nb + 1): bracket(A, T(-L + 2 * L * i / nb, O, zc + .185), side, R)
        A.box('wall2', T(0., O, zc + .75), sz(2 * L, .06, 1.3)); A.box('green', T(0., O + .93, zc + 1.42), sz(2 * L + 1.9, .16, .20)); A.box('red', T(0., O, zc + 1.42), sz(2 * L, .2, .22))
# ---------------------------------------------------------------- 재질
def paint(name, col, rough=.62, worn=.35, spec=.35):
    n = K.N(name); c = n.coord(); t = n('TexNoise', Vector=c, Scale=3.1, Detail=8, Roughness=.62); f = n('TexNoise', Vector=c, Scale=26, Detail=4); q = n.math('ADD', n.math('MULTIPLY', t.outputs[0], .7), n.math('MULTIPLY', f.outputs[0], .3)); return n.out(n.bsdf(Base_Color=n.mix(n.map(q, .34, .66), tuple(x * (1 - worn) for x in col), col), Roughness=rough, Specular_IOR_Level=spec, Normal=n.bump(q, .25, .02)))
def tilemat(name='tile', col=(.020, .021, .024)):
    n = K.N(name); c = n.coord(); t = n('TexNoise', Vector=c, Scale=.9, Detail=9, Roughness=.68); f = n('TexNoise', Vector=c, Scale=9., Detail=5, Roughness=.6); v = n('TexVoronoi', Vector=c, Scale=2.9); q = n.math('ADD', n.math('MULTIPLY', t.outputs[0], .6), n.math('MULTIPLY', f.outputs[0], .4)); b = n.mix(n.map(q, .36, .64), tuple(x * .45 for x in col), tuple(x * 1.9 for x in col)); b = n.mix(n.math('MULTIPLY', v.outputs['Color'], .5), b, tuple(x * 2.4 for x in col)); return n.out(n.bsdf(Base_Color=b, Roughness=n.map(q, .3, .7, .38, .72), Normal=n.bump(q, .5, .03)))
def stone_map(w=34.8, h=7.6, k=56, arches=()):
    """육축 앞면의 돌쌓기 그림: 색(rgb)과 높이. 줄눈, 돌마다 다른 빛깔, 홍예석, 물때"""
    g = np.random.default_rng(8); W, H = int(w * k), int(h * k); Yy, Xx = np.mgrid[0:H, 0:W]; X = (Xx + .5) / k - w / 2; Z = h - (Yy + .5) / k; tone = np.zeros((H, W), 'f4'); hh = np.ones((H, W), 'f4'); z = 0.; J = .020
    from scipy import ndimage as ndi
    rows = [.72, .66, .64, .62, .60, .60, .58, .56, .55, .54, .53, .52, .48]; rows = np.array(rows) / sum(rows) * h
    for i, r in enumerate(rows):
        b = (Z >= z) & (Z < z + r); x = -w / 2 - g.uniform(0, 1.2); d = np.minimum(Z - z, z + r - Z)
        while x < w / 2:
            L = g.uniform(.95, 2.1); q = b & (X >= x) & (X < x + L); tone[q] = g.normal(0, 1); e = np.minimum(np.minimum(X - x, x + L - X), d); hh[q] = np.clip(e[q] / (J * 2.2), 0, 1); x += L
        z += r
    for cx, aw, ah in arches:                          # 홍예석
        zc = ah - aw / 2; r = np.hypot(X - cx, Z - zc); th = np.arctan2(Z - zc, X - cx); T = .78 if aw > 5 else .68; n = 15 if aw > 5 else 13; q = (r > aw / 2 - .02) & (r < aw / 2 + T) & (Z > zc); i = np.floor(np.clip(th / np.pi, 0, .9999) * n).astype(int); tn = g.normal(.3, .8, n); tone[q] = tn[np.clip(i, 0, n - 1)][q]; f = np.abs((th / np.pi * n) % 1 - .5); e = np.minimum((.5 - f) * np.pi / n * r, np.minimum(r - aw / 2 + .02, aw / 2 + T - r)); hh[q] = np.clip(e[q] / (J * 2.2), 0, 1); q = (np.abs(np.abs(X - cx) - aw / 2 - T / 2) < T / 2) & (Z <= zc); j = np.floor(Z / .74); tone[q] = (.3 + .8 * np.sin(j * 12.9 + cx * 3 + np.sign(X - cx) * 2))[q]; f = np.abs((Z / .74) % 1 - .5); e = np.minimum((.5 - f) * .74, T / 2 - np.abs(np.abs(X - cx) - aw / 2 - T / 2)); hh[q] = np.clip(e[q] / (J * 2.2), 0, 1)
    ns = lambda s, a: ndi.zoom(g.standard_normal((max(int(h * s) + 3, 4), int(w * a) + 3)).astype('f4'), (H / (max(int(h * s) + 3, 4)), W / (int(w * a) + 3)), order=1)[:H, :W]
    dirt = .5 * ns(.5, .35) + .35 * ns(1.6, 1.4) + .3 * ns(.25, 3.); speck = g.standard_normal((H, W)).astype('f4'); v = .66 * (1 + .075 * tone + .10 * dirt + .10 * ndi.gaussian_filter(speck, .8)); drip = np.clip(ns(.12, 2.4) - .2, 0, 2) * np.clip((Z - 3.) / 5, 0, 1); v *= 1 - .22 * drip; v *= (.50 + .50 * hh ** .6); v *= 1 - .25 * np.clip(1 - Z / 1.2, 0, 1); warm = np.array([1.0, .975, .935]); C = np.clip(v[..., None] * (warm + .02 * tone[..., None] * np.array([1, 0, -1.])), 0, 1); return C.astype('f4'), hh * .6 + .4 * np.clip(.5 + .15 * tone + .10 * ndi.gaussian_filter(speck, 1.2), 0, 1)
def stone(C, H, w, h):
    n = K.N('granite'); g = n('NewGeometry'); s = n('SeparateXYZ', [n.coord()]); x, y = s.outputs[0], s.outputs[1]; ns = n('SeparateXYZ', [g.outputs['Normal']]); side = n.math('GREATER_THAN', n.math('ABSOLUTE', ns.outputs[0]), .7); d = s.outputs[2]; u = n('Mix', data_type='FLOAT'); u.inputs[0].default_value = 0; n.set(u, 0, side); n.set(u, 2, x); n.set(u, 3, d); uv = n('CombineXYZ', [n.math('ADD', n.math('DIVIDE', u.outputs[0], w), .5), n.math('DIVIDE', y, h), 0.]); a = n('TexImage', Vector=uv); a.image = K.image(C, 'stoneC', True); b = n('TexImage', Vector=uv); b.image = K.image(H, 'stoneH', False); c = n.coord(); f = n('TexNoise', Vector=c, Scale=11, Detail=8, Roughness=.7); return n.out(n.bsdf(Base_Color=n.mix(n.map(f.outputs[0], .3, .75), n.mix(1., a.outputs[0], (.72, .70, .68), 'MULTIPLY'), a.outputs[0]), Roughness=n.map(f.outputs[0], .3, .7, .62, .9), Normal=n.bump(b.outputs[0], .8, .05, n.bump(f.outputs[0], .25, .02))))
def brick(name='brick', a=(.105, .100, .098), b=(.062, .060, .062), m=(.34, .32, .30), s=1., bw=.32, bh=.085, mj=.012):
    n = K.N(name); g = n('SeparateXYZ', [n.coord()]); u = n('CombineXYZ', [n.math('ADD', g.outputs[0], g.outputs[1]), g.outputs[2], 0.]); q = n('TexBrick', Vector=u, Color1=a, Color2=b, Mortar=m, Scale=s, Mortar_Size=mj, Brick_Width=bw, Row_Height=bh); t = n('TexNoise', Vector=n.coord(), Scale=1.4, Detail=8); return n.out(n.bsdf(Base_Color=n.mix(n.map(t.outputs[0], .3, .7), n.mix(1., q.outputs[0], (.55, .54, .53), 'MULTIPLY'), q.outputs[0]), Roughness=.85, Normal=n.bump(q.outputs['Fac'], -.4, .02)))
HB = 7.6; ARCH = [(0., 5.5, 6.1), (-9.7, 4.6, 5.0), (9.7, 4.6, 5.0)]
def arch(cx, w, h, n=28): t = np.linspace(np.pi, 0, n); return [(cx - w / 2, -.5)] + [(cx + w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in t] + [(cx + w / 2, -.5)]
def mats():
    C, H = stone_map(arches=ARCH); return dict(tile=tilemat(), tilek=tilemat('tilek', (.024, .024, .026)), drip=paint('drip', (.15, .145, .14), .7), drip2=paint('drip2', (.050, .050, .052), .7), lime=paint('lime', (.70, .67, .61), .85, .25, .2), red=paint('red', (.190, .036, .020), .6), red2=paint('red2', (.150, .040, .022), .6), green=paint('green', (.045, .165, .105), .6), green2=paint('green2', (.070, .230, .150), .6), blue=paint('blue', (.030, .085, .200), .6), orange=paint('orange', (.52, .15, .035), .6), white=paint('white', (.66, .60, .50), .7), cap=paint('cap', (.60, .40, .20), .6), cap2=paint('cap2', (.42, .50, .36), .6), soffit=paint('soffit', (.060, .110, .072), .75), wall=paint('wall', (.120, .030, .018), .6), wall2=paint('wall2', (.10, .15, .10), .75), brick=brick(), sign=paint('sign', (.006, .006, .007), .35), gold=paint('gold', (.55, .36, .10), .4), stone=stone(C, H, 34.8, HB), slab=K.plain('slab', (.30, .285, .265), .85), pwall=brick('pwall', (.36, .32, .27), (.27, .24, .21), (.52, .49, .45), 1., .34, .30, .022), dark=K.plain('dark', (.012, .010, .009), .7))
HANJA = '/tools/cache/npm_@expo-google-fonts__noto-serif-kr/600SemiBold__NotoSerifKR_600SemiBold.ttf'
def hanja(ch, size, fat=.024):
    """글자 하나의 테두리(shapely). 가운데가 (0, 0), 높이가 size. 멀리서도 획이 살게 fat(글자 크기에 대한 비) 만큼 고르게 살찌운다"""
    from PIL import Image, ImageDraw, ImageFont
    n = 900; f = ImageFont.truetype(Y_ + HANJA, n); im = Image.new('L', (n + 300, n + 500), 0); ImageDraw.Draw(im).text((150, 40), ch, font=f, fill=255); a = np.array(im); cs, hi = cv2.findContours((a > 127).astype('u1'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); g = None
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or len(c) < 12: continue
        q = Polygon(c[:, 0].astype(float), [cs[j][:, 0].astype(float) for j in range(len(cs)) if hi[0][j][3] == i and len(cs[j]) > 11]).buffer(0); g = q if g is None else g.union(q)
    g = g.buffer(fat * n, join_style='mitre', mitre_limit=2.).simplify(1.2); x0, y0, x1, y1 = g.bounds; k = size / (y1 - y0); return affinity.affine_transform(g, [k, 0, 0, -k, -k * (x0 + x1) / 2, k * (y0 + y1) / 2])
SIGN = dict(c=(0., -4.92, 15.10), w=5.5, h=1.72, tilt=-12., frame=.15, size=1.36, step=1.74, text='門化光')          # 현판. 오른쪽에서 왼쪽으로 읽으므로 화면에는 왼쪽부터 門, 化, 光
def signboard(root, M):
    """검은 바탕에 금박을 입힌 돋을새김 글자, 붉은 테두리. 앞으로 조금 숙여 걸렸다"""
    q = SIGN; e = bpy.data.objects.new('sign', None); K.link(e); e.parent = root; e.location = q['c']; e.rotation_euler = (math.radians(-q['tilt']), 0, 0); A = Acc(); w, h, f = q['w'], q['h'], q['frame']; A.box('sign', (0, .05, 0), (w, .10, h)); out = [e]
    for sz in (-1, 1): A.box('orange', (0, -.02, sz * (h + f) / 2), (w + 2 * f, .22, f)); A.box('green2', (0, -.035, sz * (h / 2 - .025)), (w, .10, .05))
    for sx in (-1, 1): A.box('orange', (sx * (w + f) / 2, -.02, 0), (f, .22, h)); A.box('green2', (sx * (w / 2 - .025), -.035, 0), (.05, .10, h))
    n = K.N('gilt'); c = n.coord(); t = n('TexNoise', Vector=c, Scale=9., Detail=4); M['gilt'] = n.out(n('AddShader', [n.bsdf(Base_Color=(1., .61, .18), Metallic=1., Roughness=n.map(t.outputs[0], .3, .7, .34, .50), Normal=n.bump(t.outputs[0], .10, .010)), n('Emission', Color=(1., .50, .13), Strength=.10)])); M['gilt'].cycles.emission_sampling = 'NONE'
    out += [o for o in A.out(M, e, ()).values()]
    for i, ch in enumerate(q['text']): o = K.shape(f'sign.{i}', hanja(ch, q['size']), .10, .018, 2, M['gilt']); o.parent = e; o.location = ((i - 1) * q['step'], -.04 + .05 * 0, -.0); out.append(o)
    return out
def build(wall=True):
    S = {}; root = bpy.data.objects.new('gate', None); K.link(root); M = mats(); A = Acc()
    # 육축
    g = sbox(-17.4, 0, 17.4, HB)
    for a in ARCH: g = g.difference(Polygon(arch(*a)))
    o = K.shape('gate.base', g, 14.8, .05, 2, M['stone']); o.location = (0, -7.4 + 14.8, 0); o.location = (0, 0, 0); o.parent = root; S['base'] = o
    A.box('slab', (0, 0, HB + .10), (35.0, 15.0, .22))                                       # 미석
    for sy in (-1, 1): A.box('brick', (0, sy * 7.0, HB + .80), (34.4, .55, 1.20)); A.box('tilek', (0, sy * 7.0, HB + 1.45), (34.6, .85, .10)); A.tube('tilek', [(-17.3, sy * 7.0, HB + 1.55), (17.3, sy * 7.0, HB + 1.55)], .16, 8)
    for sx in (-1, 1): A.box('brick', (sx * 16.95, 0, HB + .80), (.55, 14.0, 1.20)); A.tube('tilek', [(sx * 16.95, -7, HB + 1.5), (sx * 16.95, 7, HB + 1.5)], .2, 8)
    for x in (-13.3, -5.4, 5.4, 13.3): A.box('slab', (x, -7.75, HB - .28), (.42, .9, .34), None, .8)      # 석루조(물 빼는 돌 이무기)
    # 문루
    R1 = Roof(15.5, 7.9, 11.75, .72, .30, 12., 4.4, (10.7, 3.25)); R2 = Roof(14.2, 6.75, 15.95, .95, .34, 10.7, 3.2, None, .42, .118); X1 = [-12., -4.3, 4.3, 12.]; X2 = [-10.7, -4.3, 4.3, 10.7]
    storey(A, R1, HB + .2, 10.75, 12., 4.4, X1, [-4.4, 0, 4.4], .95); R1.build(A); storey(A, R2, 13.6, 15.02, 10.7, 3.2, X2, [-3.2, 0, 3.2], .35, 1.42); R2.build(A); main_ridge(A, R2)
    zt = R1.z + R1.H(R1.D - 3.25); [A.beam('lime', (-10.9, sy * 3.42, zt + .05), (10.9, sy * 3.42, zt + .05), .28, .30) for sy in (-1, 1)]; [A.beam('lime', (sx * 10.92, -3.4, zt + .05), (sx * 10.92, 3.4, zt + .05), .28, .30) for sx in (-1, 1)]
    S['sign'] = signboard(root, M)
    if wall:                                           # 궁장
        for s in (-1, 1): A.box('pwall', (s * (17.4 + 60), 3.5, 2.2), (120, 1.1, 4.4)); A.box('slab', (s * 77.4, 3.5, 4.45), (120, 1.35, .12)); w = Roof(60, .95, 4.62, 0, 0, 1, 1, None, .55, 0.); x, h, cx = _ribs(-60, 60); [A.grid('tile', np.stack([np.stack([x + s * 77.4, 0 * x + 3.5 + sy * (.95 - d), 4.62 + .60 * d + h * .9], 1) for d in np.linspace(0, .95, 5)]), sy > 0) for sy in (-1, 1)]; A.beam('lime', (s * 17.4, 3.5, 5.32), (s * 137.4, 3.5, 5.32), .26, .34); A.tube('tilek', [(s * 17.4, 3.5, 5.53), (s * 137.4, 3.5, 5.53)], .10, 8)
    S.update(A.out(M, root, ('tile', 'tilek', 'lime', 'red2', 'red'))); S['gate'] = root; S['mats'] = M; S['roofs'] = (R1, R2); return S
