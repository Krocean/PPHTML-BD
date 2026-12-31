"""춤추는 사람: assets/actors.py 의 뼈대와 자세 풀기를 그대로 쓰고, 몸은 거리 함수로 빚은 이어진 옷(재킷, 바지, 머리카락)으로 갈아입힌다
  d = D.dancer(h=1.78, cut='blazer', legs='slim', hair='part', top=(색), inner=(색), bottom=(색));  d.pose(...) 는 actors 와 같다
  cut: blazer bomber coat(무릎 위까지, 앞이 열림) hood shirt vest biker    legs: slim straight wide    hair: part swept bowl mid curl beanie cap"""
import sys, math; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets') if Y + d not in sys.path]
import numpy as np, actors as A
from actors import ZH, ZK, ZA, ZW, ZC, ZS, ZN, ZD, LU, LF, LT, LS, ANK, BI, BONES, SG, ease, rx, ry, rz, limb, ball
from scipy.interpolate import PchipInterpolator as PC
from skimage import measure
A.BODY['idol'] = dict(sw=.103, hw=.047, arm=.86, leg=.92, tor=(1., 1., 1.), head=.86)
GA, GL = math.radians(50), math.radians(7)                                                        # 빚는 자세: 팔을 벌린 각, 다리를 벌린 각

# ---------------------------------------------------------------- 거리 함수
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def cone(P, a, b, ra, rb): a, b = np.asarray(a, 'f4'), np.asarray(b, 'f4'); d = b - a; u = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - u[..., None] * d, axis=-1) - (ra + (rb - ra) * u)
def ell(P, c, r): r = np.asarray(r, 'f4'); q = (P - np.asarray(c, 'f4')) / r; n = np.linalg.norm(q, axis=-1); return n * (n - 1) / np.maximum(np.linalg.norm(q / r, axis=-1), 1e-6)
def grid(lo, hi, s): ax = [np.arange(a, b + s, s, 'f4') for a, b in zip(lo, hi)]; return np.stack(np.meshgrid(*ax, indexing='ij'), -1)
def carve(d, lo, s): V, F, _, _ = measure.marching_cubes(d, 0, spacing=(s,) * 3, gradient_direction='ascent'); V = V + np.asarray(lo, 'f4'); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; return V, (F if np.einsum('ij,ij->', a, np.cross(b, c)) > 0 else F[:, ::-1]).astype(np.int32)
def col(P, prof, box=2.3):
    """세로 기둥: prof = (높이, 반너비, 반두께, 앞뒤)"""
    z, a, b, y = np.array(prof, float).T; o = np.argsort(z); z, a, b, y = z[o], a[o], b[o], y[o]; Z = np.clip(P[..., 2], z[0], z[-1]); a, b, y = [PC(z, q)(Z).astype('f4') for q in (a, b, y)]; q = (np.abs(P[..., 0] / a) ** box + np.abs((P[..., 1] - y) / b) ** box) ** (1 / box); return (q - 1) * np.minimum(a, b) * .92
def arm(c, sw): g = SG[c]; S = np.array([g * sw, 0, ZS]); d = np.array([g * math.sin(GA), 0, -math.cos(GA)]); return S, d, S + d * LU, S + d * (LU + LF)
def leg(c, hw): g = SG[c]; H = np.array([g * hw, 0, ZH]); d = np.array([g * math.sin(GL), 0, -math.cos(GL)]); return H, d, H + d * LT, H + d * (LT + LS)
def swing(a, b):
    """방향 a 를 b 로 보내는 가장 작은 돌림(비틀림 없음)"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / max(1 + c, 1e-3)

class Dancer(A.Actor):
    def __init__(s, cut='blazer', legs='slim', hair='part', inner=(.70, .66, .60), seed=0, wrap='', **k): s.cut, s.lcut, s.hcut, s.seed, s.icol, s.wrap = cut, legs, hair, seed, inner, wrap; k.setdefault('kind', 'idol'); k.setdefault('trim', inner); k.setdefault('h', 1.78); super().__init__(hair='none', wear='suit pants', **k)
    # ---- 살갗에 붙여 따라오게 하기
    def skin(s, V, F, W, mat):
        """W (n, 뼈) 의 큰 것 넷만. 쉬는 자리는 빚은 자세"""
        i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w /= w.sum(1, keepdims=True); s.soft.append((s._skin, dict(n=1, m=len(V) - 2, V=np.asarray(V, 'f8'), i=i, w=w), F, mat))
    def _skin(s, g):
        h, R, p = s.h, s.R, s.p; Q = R.copy(); P = s.rest.copy()
        for c in 'rl':
            S, d, E, _ = arm(c, s.sw); u, f = BI['ua.' + c], BI['fa.' + c]; P[u], P[f] = S, E; a = -R[u][:, 2]; b = -R[f][:, 2]; Q[u] = swing(R[2] @ d, a) @ R[2]; Q[f] = swing(a, b) @ Q[u]
            H, d, K_, _ = leg(c, s.hw); t, k = BI['th.' + c], BI['sh.' + c]; P[t], P[k] = H, K_; a = -R[t][:, 2]; b = -R[k][:, 2]; Q[t] = swing(R[0] @ d, a) @ R[0]; Q[k] = swing(a, b) @ Q[t]
        T = p - np.einsum('bij,bj->bi', Q, P) * h; i, w = g['i'], g['w']; M = np.einsum('nk,nkij->nij', w, Q[i]) * h; V = np.einsum('nij,nj->ni', M, g['V']) + np.einsum('nk,nki->ni', w, T[i])
        if 'lag' in g: V = V + g['lag'][:, None] * (np.asarray(s.q['lag'], float) @ s.Rf.T) * h
        lo = s.floor + .004 * h; V[:, 2] = np.maximum(V[:, 2], lo); return V
    def wt_top(s, V, dt, da):
        """몸통은 골반, 허리, 가슴. 소매는 어깨와 팔꿈치에서 부드럽게 갈아탄다"""
        W = s._wt(V[:, 2])
        for c in 'rl': S, d, E, _ = arm(c, s.sw); a = (V - S) @ d; m = ease(a, -.040, .050) * ease(dt - da[c], -.016, .014); e = ease(a, LU - .034, LU + .034); W *= (1 - m)[:, None]; W[:, BI['ua.' + c]] += m * (1 - e); W[:, BI['fa.' + c]] += m * e
        return W
    def wt_leg(s, V):
        W = np.zeros((len(V), len(BONES))); W[:, 0] = 1; z = V[:, 2]
        for c in 'rl': g = SG[c]; H, d, K_, _ = leg(c, s.hw); a = (V - H) @ d; m = ease(a, -.050, .060) * ease(V[:, 0] * g, -.014, .014); e = ease(a, LT - .036, LT + .036); W[:, 0] *= 1 - m; W[:, BI['th.' + c]] += m * (1 - e); W[:, BI['sh.' + c]] += m * e
        return W
    # ---- 옷
    def _body(s):
        r = np.random.default_rng(s.seed + 3); ph = r.uniform(0, 6.28, 12); cut, sw = s.cut, s.sw; st = .0104; e = s.k['head']; s.e = e
        # 바지: 골반과 두 다리
        w = dict(slim=(.060, .043, .035, .034), straight=(.063, .049, .044, .044), wide=(.066, .058, .058, .062))[s.lcut]; lo, hi = (-.21, -.105, .030), (.21, .105, .60); P = grid(lo, hi, st); d = smax(col(P, [(.60, .076, .055, 0), (.56, .080, .058, 0), (.51, .090, .064, -.004), (.46, .093, .066, -.006), (.42, .088, .062, -.004)]), smax(P[..., 2] - .575, .425 - P[..., 2], .02), .012)
        for c in 'rl':
            H, q, K_, N = leg(c, s.hw); a = (P - H) @ q; u = np.linalg.norm(P - H - a[..., None] * q, axis=-1); th = np.arctan2(P[..., 1], (P[..., 0] - H[0]) * SG[c]); R = np.interp(a, [0, LT * .5, LT, LT + LS * .45, LT + LS], [w[0], (w[0] + w[1]) / 2 + .001, w[1], w[2] + .002, w[3]]); fold = .0034 * np.sin(a * 118 + 2.6 * np.sin(th + ph[0]) + ph[1]) * np.exp(-((a - LT) / .046) ** 2) * (.55 + .45 * np.cos(th - 2.6 - ph[4] * .2)) + .0040 * np.sin(a * 128 + 2.4 * np.sin(th + ph[2])) * np.exp(-((a - LT - LS * .93) / .026) ** 2) * (.5 + .5 * np.cos(th - 1.2)) + .0030 * np.sin(2 * th + a * 17 + ph[3]) * ease(a, .02, .10); L = smax(u - R - fold, smax(-a - .02, a - (LT + LS * (.70 if c in s.wrap else 1.) + .008), .004), .006); d = smin(d, L, .018)
        V, F = carve(d, lo, st); s.skin(V, F, s.wt_leg(V), 'bottom')
        # 윗옷: 몸통과 두 소매를 하나로
        long = dict(blazer=.445, bomber=.478, coat=.46, hood=.475, shirt=.535, vest=.500, biker=.520)[cut]; ez = dict(blazer=0., bomber=.010, coat=.002, hood=.012, shirt=.004, vest=0., biker=.003)[cut]; lo, hi = (-.42, -.125, long - .03), (.42, .125, .87); P = grid(lo, hi, st); x, y, z = np.moveaxis(P, -1, 0); hem = dict(blazer=.012, bomber=-.004, coat=.010, hood=0., shirt=-.006, vest=.004, biker=0.)[cut]
        torso = lambda P, o: col(P, [(.850, .034 + o * .3, .036 + o * .3, -.008), (.828, .044 + o * .5, .042 + o * .5, -.007), (.808, .080 + o * .6, .050 + o * .6, -.005), (.785, .102 + o * .5, .058 + o * .8, -.002), (.735, .103 + o, .066 + o, .003), (.67, .093 + o, .062 + o, .002), (.60, .080 + o, .054 + o, 0), (.55, .083 + o, .057 + o, -.002), (.50, .092 + o, .065 + o, -.004), (.44, .096 + o + hem, .069 + o + hem, -.005)])
        dt = torso(P, ez); fold = .0034 * np.sin(z * 120 + 2.4 * np.sin(x * 26 + ph[4]) + ph[5]) * np.exp(-((z - .575) / .040) ** 2) * (1 + .4 * np.sign(y)) + .0026 * np.sin(x * 60 + z * 40 + ph[6]) * ease(z, .60, .70) * (1 - ease(z, .74, .79)); dt = smax(dt - fold, long - z, .006); rs = dict(blazer=(.041, .037, .031, .030), bomber=(.047, .046, .042, .034), coat=(.043, .039, .034, .035), hood=(.047, .044, .038, .035), shirt=(.042, .039, .035, .036), vest=(.040, .037, .032, .030), biker=(.043, .040, .034, .031))[cut]; end = LU + LF * (.98 if cut != 'shirt' else .30); da = {}; D = dt
        for c in 'rl':
            S, q, E, _ = arm(c, sw); a = (P - S) @ q; u = np.linalg.norm(P - S - a[..., None] * q, axis=-1); th = np.arctan2(y, z - S[2]); R = np.interp(a, [0, LU * .5, LU, LU + LF * .5, LU + LF], [rs[0], (rs[0] + rs[1]) / 2, rs[1], rs[2] + .002, rs[3]]); f = .0030 * np.sin(a * 150 + 2.6 * np.sin(th + ph[7]) + ph[8]) * np.exp(-((a - LU) / .034) ** 2) * (.55 + .45 * np.cos(th - ph[5])) + .0020 * np.sin(a * 130 + 2.4 * np.sin(th + ph[9])) * np.exp(-((a - LU - LF * .84) / .022) ** 2) + .0018 * np.sin(2 * th + a * 20 + ph[1]); da[c] = smax(u - R - f, smax(-a - .015, a - end, .004), .006); D = smin(D, da[c], .020)
        if cut in ('bomber', 'hood'): D = smin(D, np.maximum(torso(P, ez - .004), np.abs(z - long - .014) - .012), .006)
        # 깃과 앞섶
        tilt = z - (.846 + .30 * np.maximum(-y, 0) - .55 * np.maximum(y, 0)); ring = np.hypot(np.hypot(x / 1.04, (y + .006)) - dict(blazer=.041, bomber=.043, coat=.045, hood=.050, shirt=.040, vest=.038, biker=.043)[cut], tilt * dict(coat=.52, biker=.55, blazer=.75).get(cut, .85)) - dict(blazer=.0100, bomber=.0110, coat=.0125, hood=.0175, shirt=.0090, vest=.0085, biker=.0125)[cut]; D = smin(D, ring, .010)
        if cut == 'hood': D = smin(D, ell(P, (0, -.060, .815), (.060, .034, .046)), .022); D = smin(D, smax(col(P, [(.60, .056, .070, .006), (.52, .064, .076, .006)]), np.abs(z - .56) - .034, .01), .008)
        op = dict(blazer=(.600, .050), bomber=(.700, .022), coat=(.40, .046), hood=(.78, .010), shirt=(.725, .020), vest=(.640, .040), biker=(.655, .034))[cut]; v = np.clip((z - op[0]) / (.835 - op[0]), 0, 1); half = op[1] * (v ** .85 if cut not in ('coat',) else .55 + .45 * v)
        cutv = smax(np.abs(x) - half, smax(.018 - y, op[0] - z, .004), .004); D = smax(D, -cutv, .005)
        if cut in ('blazer', 'coat', 'biker'):                                                                              # 젖힌 깃: 앞섶 둘레의 도톰한 띠
            lap = np.abs(np.abs(x) - half - .013 * np.clip(v * 2.2, 0, 1) - .003) - .013 * np.clip(v * 2.2, .25, 1); lap = smax(smax(lap, np.abs(torso(P, ez + .005)) - .0045, .003), smax(.020 - y, smax(op[0] + .01 - z, z - .825, .004), .004), .003); D = smin(D, lap, .003)
        V, F = carve(D, lo, st); ix = [np.clip(((V[:, k] - lo[k]) / st).round().astype(int), 0, D.shape[k] - 1) for k in range(3)]; pick = lambda q: q[ix[0], ix[1], ix[2]]; s.skin(V, F, s.wt_top(V, pick(dt), {c: pick(da[c]) for c in 'rl'}), 'top')
        # 속옷(앞섶 사이로 보이는 셔츠)
        lo, hi = (-.13, -.09, .50), (.13, .10, .862); P = grid(lo, hi, st); d = smax(torso(P, ez - .007), .52 - P[..., 2], .005); d = smin(d, np.hypot(np.hypot(P[..., 0], P[..., 1] + .004) - .036, (P[..., 2] - .842 - .3 * np.maximum(-P[..., 1], 0) + .30 * np.maximum(P[..., 1], 0)) * .75) - .0075, .006); V, F = carve(d, lo, st); s.skin(V, F, s._wt(V[:, 2]), 'inner')
        if cut == 'coat':                                                                                                    # 무릎 위까지 오는 자락: 뒤와 옆만
            lo, hi = (-.20, -.17, .285), (.20, .13, .52); P = grid(lo, hi, st); x, y, z = np.moveaxis(P, -1, 0); C = col(P, [(.52, .094, .066, -.004), (.46, .104, .076, -.006), (.38, .120, .092, -.012), (.28, .138, .108, -.018)], 2.1); th = np.arctan2(y, x); f = .0065 * np.sin(6 * th + ph[10]) * (1 - ease(z, .33, .47)); d = smax(smax(C - f, f - .0125 - C, .003), .300 + .010 * np.cos(2 * th) - z, .004); d = smax(d, y - .012 - .10 * (z - .30), .004); d = smax(d, z - .505, .004); V, F = carve(d, lo, st); W = np.zeros((len(V), len(BONES))); k = (1 - ease(V[:, 2], .30, .50)) * .62; W[:, 0] = 1 - k
            for c in 'rl': W[:, BI['th.' + c]] = k * ease(V[:, 0] * SG[c], -.06, .06)
            s.skin(V, F, W, 'top'); s.soft[-1][1]['lag'] = 1.4 * (1 - ease(V[:, 2], .30, .50)) ** 1.4
        # 머리와 목: 알 하나가 아니라 두개골, 턱, 코, 귀
        lo, hi = (-.09, -.10, -.045), (.09, .11, .19); q = .0078; P = grid(lo, hi, q); d = smin(ell(P, (0, -.006, .094), (.060, .072, .068)), ell(P, (0, .018, .044), (.043, .050, .046)), .030); d = smin(d, ell(P, (0, .066, .066), (.0085, .013, .018)), .016)
        for g in (1, -1): d = smin(d, ell(P, (g * .060, -.004, .070), (.008, .015, .021)), .006)
        V, F = carve(d, lo, q); s.add((V * e, F), 'hea', 'skin'); s.add(limb(.040, ((0, .0270), (1, .0290))), 'nec', 'skin', (0, .000, .030)); s._hairs(e, ph)
        # 손: 손바닥, 네 손가락, 엄지 / 주먹 / 가리키는 손
        for c, g in SG.items():
            M = lambda a, k=0.: ry(math.radians(a * -g)) @ rx(math.radians(k)); lo, hi = (-.05, -.05, -.115), (.05, .06, .02); q = .0058; P = grid(lo, hi, q); d = smin(ell(P, (0, 0, -.036), (.0135, .0265, .034)), cone(P, (0, 0, .005), (0, 0, -.02), .0165, .0165), .012)
            for k, (y0, L, a) in enumerate(((.0185, .038, 9), (.0065, .043, 3), (-.0060, .040, -4), (-.0175, .031, -11))): t = math.radians(a); d = smin(d, cone(P, (0, y0, -.056), (-g * .006, y0 + math.sin(t) * L * 1.1, -.056 - math.cos(t) * L), .0072, .0056), .004)
            d = smin(d, cone(P, (-g * .004, .020, -.028), (-g * .012, .046, -.052), .0085, .0062), .006); V, F = carve(d, lo, q); s.add((V, F), f'open.{c}', 'skin')
            s.add(ball((-g * .002, 0, -.028), (.0215, .0275, .0285), 14, 9), f'fist.{c}', 'skin'); s.add(limb(.026, ((0, .0165), (1, .0165))), f'fist.{c}', 'skin', (0, 0, .012)); s.add(limb(.050, ((0, .0088), (1, .0070))), f'idx.{c}', 'skin', (0, .013, -.040)); s.add(limb(.050, ((0, .0088), (1, .0070))), f'mid.{c}', 'skin', (0, -.004, -.040)); s.add(limb(.034, ((0, .0095), (1, .0075))), f'thm.{c}', 'skin', (0, .016, -.026))
            if cut == 'shirt': S, d_, E, _ = arm(c, sw); s.add(limb(LF, ((0, .0300), (.4, .0290), (1, .0195))), f'fa.{c}', 'skin')
            # 신: 밑창이 도톰한 구두
            lo, hi = (-.05, -.065, -ANK - .004), (.05, .125, .05); q = .0072; P = grid(lo, hi, q); up = smin(cone(P, (0, -.024, -.014), (0, .040, -.016), .0285, .0275), cone(P, (0, .040, -.018), (0, .078, -.024), .0270, .0225), .012); up = smin(up, cone(P, (0, -.014, .030), (0, -.014, -.010), .0265, .0290), .012); sole = np.maximum(np.maximum(np.hypot(P[..., 0] / .036, (P[..., 1] - .026) / .078) - 1, 0) * .036, np.abs(P[..., 2] + ANK - .008) - .008); d = smin(np.maximum(up, -(P[..., 2] + ANK - .010)), sole, .004); V, F = carve(d, lo, q); s.add((V, F), f'ft.{c}', 'shoes')
            if c in s.wrap: s.add(limb(LS * .8, ((0, .038), (.4, .036), (1, .0215))), f'sh.{c}', 'skin')
            if c in s.wrap:                                                                                              # 발목에 감은 흰 붕대: 정강이 아래에서 발등까지, 비스듬히 겹친 띠
                lo, hi = (-.06, -.06, -ANK), (.06, .10, .115); q = .0050; P = grid(lo, hi, q); x, y, z = np.moveaxis(P, -1, 0); d = smin(cone(P, (0, -.006, .110), (0, -.010, -.004), .0335, .0320), cone(P, (0, -.006, -.010), (0, .030, -.014), .0345, .0325), .014); d = d - .0022 * np.abs(np.sin((z * .85 + y * .5 + x * .25) * 105)); d = np.maximum(d, z - .088 + .06 * x); d = np.maximum(d, y - .046); V, F = carve(d, lo, q); s.add((V, F), f'ft.{c}', 'white')
        s.cols['inner'] = s.icol; s.cols['white'] = (.93, .92, .90)
    def _hairs(s, e, ph):
        """머리 모양. 좌표는 머리뼈(키의 비율, e 배)"""
        k = s.hcut; lo, hi = (-.115, -.125, -.075), (.115, .125, .235); q = .0078; P = grid(lo, hi, q); x, y, z = np.moveaxis(P, -1, 0); c, r = np.array((0, -.006, .094)), np.array((.060, .072, .068)); shell = lambda t, up=0.: ell(P, c + (0, 0, up), r + t); an = np.arctan2(x, y + .02); st = .0032 * np.sin(17 * an + 60 * z + ph[0]) + .0022 * np.sin(31 * an + ph[1])
        face = lambda h, b=.55: np.maximum(np.maximum(.012 - y + .25 * np.abs(x), z - h - b * np.abs(x)), -.2 - z)                  # 이마 아래의 얼굴: 여기는 비운다
        back = lambda b: b - z - .35 * np.minimum(y, 0)
        if k == 'part': d = smax(shell(.0165, .003) + st, -face(.128, -.55), .006); d = smax(d, back(.022), .008); d = smin(d, smin(cone(P, (.012, .052, .166), (.050, .068, .112), .0145, .0065), cone(P, (-.004, .054, .166), (-.052, .062, .104), .0150, .0065), .006), .010)
        elif k == 'swept': d = smax(shell(.0145, .003) + st, -face(.135, .05), .006); d = smax(d, back(.028), .008); d = smin(d, ell(P, (-.006, .010, .172), (.052, .056, .026)), .018); d = smin(d, cone(P, (.030, .050, .160), (-.050, .050, .150), .0120, .0080), .012)
        elif k == 'bowl': d = smax(shell(.0190, .001) + st, -face(.092, .0), .005); d = smax(d, back(.030), .008)
        elif k == 'mid': d = smax(shell(.0170, .002) + st, -face(.124, -.40), .006); d = smin(d, smax(cone(P, (0, -.052, .080), (0, -.052, -.020), .0500, .0340) + st, -face(.124, -.40), .006), .016); d = smax(d, back(-.040), .010)
        elif k == 'curl':
            d = smax(shell(.0140, .004), -face(.118, .0), .006); d = smax(d, back(.022), .008); rg = np.random.default_rng(s.seed + 9)
            for _ in range(64):
                v = rg.normal(size=3); v /= np.linalg.norm(v); n = c + v * (r + .016)
                if (n[1] > .035 and n[2] < .108) or n[2] < .050: continue
                d = smin(d, np.linalg.norm(P - n, axis=-1) - rg.uniform(.0105, .0165), .005)
        else: d = smax(smax(shell(.0110) + st, -face(.110, .0), .006), back(.026), .008)
        V, F = carve(d, lo, q); s.add((V * e, F), 'hea', 'hair')
        if k == 'beanie':
            d = smax(smax(shell(.0190, .003), z - .176, .030) + .0016 * np.sin(40 * an), .098 - z + .10 * np.minimum(y, 0) - .10 * np.maximum(y, 0), .004); d = smin(d, smax(np.abs(shell(.0225, .004)) - .0060, np.abs(z - .108 - .06 * y) - .0150, .004), .003); V, F = carve(d, lo, q); s.add((V * e, F), 'hea', 'bag')
        if k == 'cap':
            d = smax(shell(.0190, .004), .112 - z - .10 * y, .004); br = ell(np.stack([x, y, z + 6. * x * x], -1), (0, .092, .120), (.054, .060, .0092)); d = smin(d, br, .004); V, F = carve(d, lo, q); s.add((V * e, F), 'hea', 'bag')
    def _cloth(s): pass
def dancer(**k): return Dancer(**k)
