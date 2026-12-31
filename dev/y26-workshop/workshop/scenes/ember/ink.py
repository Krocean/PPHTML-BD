"""ink: 검은 종이 그림자 인형을 옆모습 윤곽으로 바로 오리는 도구 (c05-wolf, c06-yaho, c06-vest, c07-pray, c08-five, c08-bath, c05-toilet, c10-rest 가 같이 쓴다)
  from ink import *
  def draw(t): c = Cv(); ...; return c            한 순간의 그림. 단위: 창 높이 = 100, 왼쪽 아래 = (0, 0). 가로 창은 150 x 100, 세로 창은 66.7 x 100
  if __name__ == '__main__': write('c06-yaho', DUR, draw)            k/cut.py 가 그대로 부른다(--try, 차례 그림, done 까지)
조각(piece) = [도형 ...]: P(점들) 다각형, T(점들, 굵기들) 굵기가 변하는 관, O(가운데, r) 동그라미, X(점들) 도려낸 구멍. 한 조각 안의 도형은 틈 없이 한 덩어리가 되고,
c.put(조각, gap=.55) 는 먼저 놓인 검은 종이 위에 가는 빛 틈을 내고 얹는다(팔과 몸, 다리와 다리). free=[(점, r)] 안에는 틈을 내지 않는다(어깨처럼 이어진 곳)."""
import sys, math; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes/ember') if Y + d not in sys.path]
import numpy as np, cv2
INK, LIGHT = np.array([.030, .014, .008], np.float32), np.array([1., .97, .90], np.float32)
RED, DEEP, AMBER, CREAM, HAZE = (.88, .055, .03), (.42, .02, .015), (1., .66, .26), (1., .86, .60), (.86, .60, .34)
A_ = lambda *v: np.array(v, float); rad = math.radians
def far(a): return tuple(INK * (1 - a) + np.array(HAZE, np.float32) * a)                              # 먼 종이: a 만큼 빛에 묻힌다
def ease(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def out(x, a=0., b=1., k=3.): x = np.clip((x - a) / (b - a), 0, 1); return 1 - (1 - x) ** k             # 확 나가서 스르르
def into(x, a=0., b=1., k=2.4): x = np.clip((x - a) / (b - a), 0, 1); return x ** k                      # 스르르 나가서 확
def back(x, a=0., b=1., k=1.7): x = np.clip((x - a) / (b - a), 0, 1) - 1; return 1 + (k + 1) * x ** 3 + k * x ** 2   # 살짝 넘쳤다 돌아온다
def lerp(a, b, u): return np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def ring_(t, s, f, tau): return math.exp(-(t - s) / tau) * math.sin(2 * math.pi * f * (t - s)) if t > s else 0.   # 튕긴 뒤의 떨림
EASE = dict(s=ease, o=out, i=into, b=back, l=lambda x, a, b: np.clip((x - a) / (b - a), 0, 1))
def keys(t, *K):
    """keys(t, (0, 값), (.5, 값[, 'b']) ...): 셋째는 그 자리로 가는 결(s 부드럽게, o 확, i 천천히 시작, b 살짝 넘침, l 고르게)"""
    if t <= K[0][0]: return np.asarray(K[0][1], float) * 1.
    for a, b in zip(K, K[1:]):
        if t <= b[0]: return lerp(a[1], b[1], EASE[b[2] if len(b) > 2 else 's'](t, a[0], b[0]))
    return np.asarray(K[-1][1], float) * 1.
def poses(t, *K):
    """poses(t, (0, dict(...)), (.4, dict(...)[, 결]) ...): 자세 묶음을 잇는다. 뒤 자세에 없는 값은 앞 것을 물려받는다"""
    F = []; q = {}
    for k in K: q = {**q, **k[1]}; F.append((k[0], q, *k[2:]))
    names = F[-1][1]; return {n: (lambda v: float(v) if np.ndim(v) == 0 else tuple(v))(keys(t, *[(k[0], k[1][n], *k[2:]) for k in F if n in k[1]])) if not isinstance(names[n], str) else next((k[1][n] for k in reversed(F) if k[0] <= t and n in k[1]), names[n]) for n in names}
# ------------------------------------------------------------------ 도형
P = lambda pts: ('p', np.asarray(pts, float)); O = lambda c, r: ('t', np.asarray([c], float), np.array([r], float)); X = lambda pts: ('x', np.asarray(pts, float))
def T(pts, r): pts = np.asarray(pts, float); return ('t', pts, np.broadcast_to(np.asarray(r, float), (len(pts),)).copy())
def curve(pts, n=7, closed=True):
    """점들을 지나는 부드러운 선(카디널). 점이 (x, y, 1) 이면 그 점에서 꺾인다"""
    p = np.array([q[:2] for q in pts], float); sh = np.array([len(q) > 2 and q[2] > 0 for q in pts]); m = len(p); out_ = []; u = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(m if closed else m - 1):
        a, b = p[i], p[(i + 1) % m]; L = np.linalg.norm(b - a) + 1e-9
        def tan(j, nxt):
            if sh[j % m] or (not closed and (j == 0 or j == m - 1)): return (b - a) * .9
            x, y, z = p[(j - 1) % m], p[j % m], p[(j + 1) % m]; d0, d1 = np.linalg.norm(y - x) + 1e-9, np.linalg.norm(z - y) + 1e-9; v = ((y - x) / d0 * d1 + (z - y) / d1 * d0) / (d0 + d1); return v * L                      # 고르지 않은 간격에도 넘치지 않는 기울기
        ta, tb = tan(i, 1), tan(i + 1, 0); out_.append((2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * ta + (-2 * u ** 3 + 3 * u ** 2) * b + (u ** 3 - u ** 2) * tb)
    if not closed: out_.append(p[-1:])
    return np.concatenate(out_)
def path(pts, n=6): return curve(pts, n, False)
def along(pts, r, n=24):
    """꺾인 선을 고르게 다시 나눈 관. r: [(0..1, 굵기) ...] 또는 수"""
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; u = np.linspace(0, 1, n); q = np.stack([np.interp(u * d[-1], d, pts[:, i]) for i in (0, 1)], 1); return T(q, np.interp(u, *zip(*r)) if np.ndim(r) else r)
def rot(p, a, c=(0, 0)): a = rad(a); c = np.asarray(c, float); p = np.asarray(p, float) - c; k, s = math.cos(a), math.sin(a); return np.stack([p[..., 0] * k - p[..., 1] * s, p[..., 0] * s + p[..., 1] * k], -1) + c
def place(piece, at=(0, 0), a=0., s=1., flip=False):
    """조각을 옮긴다: 뒤집고, 키우고, a 도 돌려 at 에 놓는다"""
    o = []
    for q in piece:
        p = q[1] * ((-1, 1) if flip else (1, 1)) * s; p = rot(p, a) + np.asarray(at, float); o.append((q[0], p, *([q[2] * abs(np.mean(s))] if len(q) > 2 else [])))
    return o
def mirror(piece, x): return [(q[0], q[1] * (-1, 1) + (2 * x, 0), *q[2:]) for q in piece]
def box(x0, y0, x1, y1, r=0.):
    if r <= 0: return P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    a = np.linspace(0, math.pi / 2, 7); q = [np.stack([cx + r * np.cos(a + k * math.pi / 2), cy + r * np.sin(a + k * math.pi / 2)], 1) for k, (cx, cy) in enumerate(((x1 - r, y1 - r), (x0 + r, y1 - r), (x0 + r, y0 + r), (x1 - r, y0 + r)))]; return P(np.concatenate(q))
_FT = {}
def text(s, h, font=Y + '/tools/cache/npm_pretendard/dist__public__static__Pretendard-ExtraBold.otf'):
    """글자 윤곽들: 가운데가 (0, 0), 높이 h -> [바깥선 ...], [구멍 ...]"""
    if s not in _FT:
        from PIL import Image, ImageDraw, ImageFont; f = ImageFont.truetype(font, 400); b = f.getbbox(s); im = Image.new('L', (b[2] + 40, b[3] + 40), 0); ImageDraw.Draw(im).text((20, 20), s, 255, font=f); m = np.array(im); C, H = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); ys, xs = np.nonzero(m > 127); c = A_((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2); k = 1 / (ys.max() - ys.min()); g = lambda q: (cv2.approxPolyDP(q, .4, True)[:, 0] - c) * (k, -k); _FT[s] = [g(q) for q, h_ in zip(C, H[0]) if h_[3] < 0], [g(q) for q, h_ in zip(C, H[0]) if h_[3] >= 0]
    a, b = _FT[s]; return [q * h for q in a], [q * h for q in b]
# ------------------------------------------------------------------ 종이
SIZE = dict(wide=(960, 640), tall=(640, 960)); NOW = dict(size='wide')
class Cv:
    """불빛 앞의 창. bg = 빛의 색(1 = 환하다). put 으로 종이를 얹고, glow 로 빛을 보탠다"""
    def __init__(s, bg=(1., 1., 1.), ss=2):
        s.W, s.H = SIZE[NOW['size']]; s.ss = ss; s.w, s.h = int(s.W * ss), int(s.H * ss); s.k = s.h / 100.; s.im = np.empty((s.h, s.w, 3), np.float32); s.im[:] = np.asarray(bg, np.float32); s.pm = np.zeros((s.h, s.w), np.uint8); s.cam = (s.w / s.k / 2, 50., 1.); s.lit = np.clip(np.asarray(bg, np.float32) * 1.7 + .03, 0, 1) if np.ndim(bg) == 1 else LIGHT * .5
        if np.ndim(bg) == 1 and min(bg) > .97: s.lit = LIGHT
    def px(s, p): p = np.asarray(p, float); x, y, z = s.cam; return np.stack([(p[..., 0] - x) * z * s.k + s.w / 2, s.h / 2 - (p[..., 1] - y) * z * s.k], -1)
    def mask(s, piece, pad=0):
        """조각 -> (덮은 만큼 0..255, 네모 자리)"""
        q = [(k[0], s.px(k[1]), k[2] * s.k * s.cam[2] if len(k) > 2 else None) for k in piece if len(k[1])]; b = [(p.min(0) - (r.max() if r is not None else 0), p.max(0) + (r.max() if r is not None else 0)) for t, p, r in q if t != 'x']
        if not b: return None, None
        x0, y0 = np.floor(np.min([v[0] for v in b], 0)).astype(int) - 3 - pad; x1, y1 = np.ceil(np.max([v[1] for v in b], 0)).astype(int) + 4 + pad; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, s.w), min(y1, s.h)
        if x1 <= x0 or y1 <= y0: return None, None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); fx = lambda p: np.round((p - (x0, y0)) * 16).astype(np.int32)
        for t, p, r in q:
            if t == 'p': cv2.fillPoly(m, [fx(p)], 255, cv2.LINE_AA, 4)
            elif t == 'x': cv2.fillPoly(m, [fx(p)], 0, cv2.LINE_AA, 4)
            else:
                f = fx(p)
                for (cx, cy), rr in zip(f, r): cv2.circle(m, (int(cx), int(cy)), max(int(rr * 16), 1), 255, -1, cv2.LINE_AA, 4)
                if len(p) > 1:
                    d = np.diff(p, axis=0); L = np.linalg.norm(d, axis=1) + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1) / L[:, None]
                    for i in np.nonzero(L > .3)[0]: cv2.fillConvexPoly(m, fx(np.array([p[i] + n[i] * r[i], p[i + 1] + n[i] * r[i + 1], p[i + 1] - n[i] * r[i + 1], p[i] - n[i] * r[i]])), 255, cv2.LINE_AA, 4)
        return m, (x0, y0, x1, y1)
    def put(s, piece, col=None, gap=0., free=(), a=1., rim=0., paper=None, over=None):
        """col 없으면 검은 종이. gap: 아래 종이와의 빛 틈(단위 = 창 높이의 1/100). over: 이 조각과 겹치는 곳에만 틈을 낸다. rim: 색종이의 검은 테. a: 비침"""
        n = int(round(gap * s.k * s.cam[2])); nr = int(round(rim * s.k * s.cam[2])); m, b = s.mask(piece, max(n, nr) + 2)
        if m is None: return s
        x0, y0, x1, y1 = b; R = s.im[y0:y1, x0:x1]; Q = s.pm[y0:y1, x0:x1]; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)
        if n > 0:
            d = cv2.GaussianBlur(cv2.dilate(m, el(n)), (3, 3), 0)
            for c_, r_ in free: c_ = s.px(c_); r_ = r_ * s.k * s.cam[2]; f = np.zeros_like(d); cv2.circle(f, (int(c_[0] - x0), int(c_[1] - y0)), int(r_), 255, -1, cv2.LINE_AA); d = np.minimum(d, 255 - cv2.GaussianBlur(f, (0, 0), max(r_ * .16, 1)))
            if over is not None: mo, bo = s.mask(over); V = np.zeros_like(Q); ax, ay, bx, by = max(x0, bo[0]), max(y0, bo[1]), min(x1, bo[2]), min(y1, bo[3]); (bx > ax and by > ay) and V.__setitem__((slice(ay - y0, by - y0), slice(ax - x0, bx - x0)), mo[ay - bo[1]:by - bo[1], ax - bo[0]:bx - bo[0]]); d = np.minimum(d, V)
            g = (np.minimum(d, Q).astype(np.float32) / 255)[..., None]; L = s.lit if np.ndim(s.lit) == 1 else s.lit[y0:y1, x0:x1]; R[:] = R * (1 - g) + L * g
        if nr > 0: g = (cv2.GaussianBlur(cv2.dilate(m, el(nr)), (3, 3), 0).astype(np.float32) / 255)[..., None]; R[:] = R * (1 - g) + INK * g
        g = (m.astype(np.float32) / 255 * a)[..., None]; R[:] = R * (1 - g) + (INK if col is None else np.asarray(col, np.float32)) * g
        if paper if paper is not None else (col is None or max(col) < .5): Q[:] = np.maximum(Q, m)
        elif paper is None: Q[:] = np.minimum(Q, 255 - m)
        return s
    def light(s, piece, col=(1., .97, .90), a=1., blur=0., under=True, fall=None):
        """빛을 보탠다(밝은 쪽을 고른다). under: 검은 종이는 물들이지 않는다. fall=(가운데, r[, 세기]): 멀어질수록 스러진다"""
        nb = blur * s.k * s.cam[2]; m, b = s.mask(piece, int(nb * 3) + 2)
        if m is None: return s
        x0, y0, x1, y1 = b; g = m.astype(np.float32) / 255 * a; g = cv2.GaussianBlur(g, (0, 0), nb) if nb > .5 else g
        if under: g = g * (1 - s.pm[y0:y1, x0:x1].astype(np.float32) / 255)
        if fall: fc = s.px(fall[0]); yy, xx = np.arange(y0, y1, dtype=np.float32)[:, None] - fc[1], np.arange(x0, x1, dtype=np.float32)[None] - fc[0]; g = g * np.exp(-((xx * xx + yy * yy) / (fall[1] * s.k * s.cam[2]) ** 2) ** ((fall[2] if len(fall) > 2 else 2.) / 2))
        R = s.im[y0:y1, x0:x1]; R[:] = R + np.maximum(np.asarray(col, np.float32) - R, 0) * g[..., None]; return s
    def halo(s, c, r, col=(1., .97, .90), a=1., k=2., under=True):
        """둥글게 번지는 빛"""
        q = 8; x, y = np.meshgrid(np.arange(s.w // q, dtype=np.float32) * q + q / 2, np.arange(s.h // q, dtype=np.float32) * q + q / 2); c = s.px(c); d = np.hypot(x - c[0], y - c[1]) / (r * s.k * s.cam[2]); g = cv2.resize(np.float32(a * np.exp(-d ** k)), (s.w, s.h), interpolation=cv2.INTER_LINEAR)
        if under and s.pm.any(): g = g * (1 - s.pm.astype(np.float32) / 255)
        for i in range(3): R = s.im[..., i]; R += np.maximum(float(col[i]) - R, 0) * g
        return s
    def picture(s): return cv2.resize(s.im, (s.W, s.H), interpolation=cv2.INTER_AREA)
def write(name, sec, draw, size='wide', fps=30):
    """k/cut.py 의 틀(--try, 차례 그림, 0000.png .., done)을 그대로 쓰되, 오리는 일만 draw 로 바꾼다"""
    import bpy, play; NOW['size'] = size; r = bpy.context.scene.render; r.resolution_x, r.resolution_y = dict(wide=(384, 256), tall=(256, 384))[size]; now = {}; g = play.write.__globals__
    if 'shot' not in g: raise SystemExit('k/cut.py ' + name + ' 로 부르세요')
    g['shot'] = lambda rules, m, W, H, opt, bg=None: now['c'].picture(); play.write(name, sec, lambda t: now.update(c=draw(t)), fps=fps)
# ------------------------------------------------------------------ 머리카락, 천: 매달린 사슬
class Chain:
    """매달린 가닥들. root(t) -> (가닥 수, 2) 뿌리 자리, 첫 마디가 향할 쪽 dirs(t) -> (가닥 수, 2). at(t) -> (가닥 수, 마디 수, 2)"""
    def __init__(s, root, dirs, L, dur, g=95., drag=3.2, stiff=.35, m=9, fps=120, hold=2, wind=None, fence=None):
        s.fps = fps; L = np.asarray(L, float); n = len(L); seg = (L / (m - 1))[:, None]; r0 = np.asarray(root(0.), float); d0 = np.asarray(dirs(0.), float); d0 /= np.linalg.norm(d0, axis=1, keepdims=True); p = r0[:, None] + d0[:, None] * seg[..., None] * np.arange(m)[None, :, None]; q = p.copy(); s.F = []; dt = 1 / fps; warm = int(fps * 1.2)
        for i in range(-warm, int(dur * fps) + 3):
            t = max(i, 0) * dt; v = (p - q) * math.exp(-drag * dt); q = p.copy(); w = wind(t) if wind else 0.; p = p + v + np.array([w, -g]) * dt * dt; r = np.asarray(root(t), float); d = np.asarray(dirs(t), float); d = d / np.linalg.norm(d, axis=1, keepdims=True); p[:, 0] = r
            for j in range(1, hold): p[:, j] = r + d * seg * j
            for _ in range(5):
                for j in range(hold, m):
                    e = p[:, j] - p[:, j - 1]; l = np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; p[:, j] -= e * (1 - seg / l) * (1. if j == hold else .5); p[:, j - 1] += e * (1 - seg / l) * (0. if j == hold else .5)
                for j in range(1, hold): p[:, j] = r + d * seg * j
            if stiff > 0:
                for j in range(max(hold, 2), m): e = p[:, j - 1] - p[:, j - 2]; p[:, j] += (p[:, j - 1] + e - p[:, j]) * stiff * (1 - j / m) * .25
            if fence: p = fence(t, p)
            if i >= 0: s.F.append(p.copy())
    def at(s, t): x = np.clip(t * s.fps, 0, len(s.F) - 1.001); i = int(x); return s.F[i] * (1 - (x - i)) + s.F[i + 1] * (x - i)
class Spring:
    """f(t) 를 용수철로 뒤쫓는 값(치마, 외투 자락, 리본). at(t) = 뒤처진 만큼까지 든 값"""
    def __init__(s, f, dur, hz=2.4, damp=.28, fps=240):
        w = 2 * math.pi * hz; x = np.asarray(f(0.), float); v = x * 0; s.F, s.fps = [], fps
        for i in range(int(dur * fps) + 3): y = np.asarray(f(i / fps), float); v = v + ((y - x) * w * w - 2 * damp * w * v) / fps; x = x + v / fps; s.F.append(np.array(x))
        s.F = np.array(s.F)
    def __call__(s, t): x = np.clip(t * s.fps, 0, len(s.F) - 1.001); i = int(x); return s.F[i] * (1 - (x - i)) + s.F[i + 1] * (x - i)
def wavy(line, r, amp, waves, ph=0.):
    """사슬 하나 -> 굽이치는 가닥(관)"""
    q = path(line, 5); u = np.linspace(0, 1, len(q)); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); return T(q + n * (amp * np.sin(u * waves * 2 * math.pi + ph) * np.clip(u * 3, 0, 1))[:, None], np.interp(u, *zip(*r)))
# ------------------------------------------------------------------ 손: 손목 (0, 0), 손끝 +x, 엄지 +y. 길이 1
def hand(kind='open', thumb=None):
    """open 편 손, flat 모로 선 손, soft 힘 뺀 손, fist 주먹, point 가리키는 손, cup 오므린 손(나팔), grip 쥔 손"""
    S = dict(open=((13, 4, -5, -15), 0, 1., 52), flat=((3, 1, -1, -3), 0, .52, 30), soft=((-4, -12, -20, -28), -16, .8, 20), fist=None, point=None, cup=((6, 2, -2, -6), 13, .62, 46), grip=None, pray=((1, 0, 0, -1), 0, .42, 20), wide=((24, 8, -8, -24), 0, 1.05, 72))[kind]
    if S is None:
        o = [P(curve([(0, .15), (.2, .24), (.5, .27), (.66, .16), (.68, -.08), (.58, -.24), (.3, -.25), (0, -.14)]))]
        if kind == 'point': o += [T([(.5, .16), (.8, .17), (1.06, .16)], (.075, .068, .055)), T([(.2, .2), (.4, .3), (.55, .28)], (.08, .075, .06))]
        elif kind == 'grip': o += [T([(.2, .2), (.42, .34), (.62, .30)], (.08, .075, .06))]
        return o
    A0, cu, w, th = S; th = th if thumb is None else thumb; o = [P(curve([(-.04, .13 * w ** .5), (.12, .19 * w), (.34, .25 * w), (.52, .23 * w), (.56, 0), (.52, -.22 * w), (.30, -.23 * w), (.08, -.16 * w ** .5), (-.04, -.12 * w ** .5)]))]
    for i, (a, l) in enumerate(zip(A0, (.44, .50, .47, .37))):
        b = A_(.47, (.165, .058, -.052, -.155)[i] * w); L = [b]; g = a
        for k_ in (.44, .30, .26): L.append(L[-1] + rot((l * k_, 0), g)); g += cu
        o.append(T(L, (.064, .062, .056, .046)))
    b = A_(.14, .13 * w); c = b + rot((.24, 0), th); o.append(T([b, c, c + rot((.19, 0), th - 18)], (.085, .072, .052))); return o
# ------------------------------------------------------------------ 옆얼굴: 턱 끝 y = 0, 정수리 y = 1, 앞이 +x. 돌리는 곳 = (-.06, .20)
FACE = dict(
    f=[(.02, .03), (.20, .002), (.325, .035), (.355, .095), (.335, .160), (.383, .205), (.350, .246, 1), (.396, .290), (.366, .338, 1), (.468, .392), (.462, .428), (.398, .512), (.362, .588), (.384, .660), (.374, .780), (.300, .905), (.06, 1.), (-.21, .955), (-.395, .77), (-.425, .56), (-.35, .34), (-.24, .17), (-.12, .06)],
    m=[(.02, .02), (.22, -.012), (.362, .020), (.400, .085), (.372, .160), (.402, .212), (.366, .246, 1), (.408, .286), (.386, .334, 1), (.512, .376), (.500, .420), (.424, .515), (.374, .590), (.418, .652), (.392, .790), (.300, .910), (.05, 1.), (-.22, .955), (-.405, .77), (-.435, .56), (-.36, .33), (-.25, .16), (-.12, .04)],
    baby=[(-.02, .055), (.17, .030), (.285, .070), (.300, .125), (.285, .165), (.345, .205), (.315, .232, 1), (.350, .268), (.345, .300, 1), (.418, .336), (.408, .378), (.372, .420), (.395, .540), (.415, .660), (.350, .830), (.20, .950), (-.04, 1.0), (-.30, .930), (-.480, .740), (-.510, .530), (-.42, .320), (-.27, .175), (-.13, .09)])
PIV = A_(-.06, .20)
def face(kind='f', mouth=0.):
    """옆얼굴 윤곽. mouth 0 다문 입 .. 1 크게 벌린 입"""
    p = [list(q) for q in FACE[kind]]
    if mouth > .01:
        J = A_(-.06, .36); k = min(range(len(p)), key=lambda i: abs(p[i][1] - .240) + (9 if p[i][0] < .2 else 0))
        for i in range(k): w = np.clip((p[i][0] + .02) / .22, 0, 1); p[i][:2] = rot(p[i][:2], -21 * mouth * w, J)
        up = A_(p[k][0] + .012, p[k][1] + .018); lo = rot(A_(p[k][0] - .002, p[k][1] - .020), -21 * mouth, J); p[k:k + 1] = [[*lo, 1], [*lerp((.33, .23), (.155, .175), mouth), 0], [*up, 1]]
    return curve(p, 6) - PIV
# ------------------------------------------------------------------ 옆모습 인형
LEN = dict(ua=.158, fa=.142, hand=.108, th=.232, sh=.228, ankle=.042, foot=.150, waist=.10, shoulder=(-.004, .278), neck=(-.004, .318), nl=.040, head=.158)
TORSO = dict(
    f=[(.046, -.045), (.060, .008), (.052, .060), (.044, .105), (.056, .155), (.088, .200), (.080, .240), (.044, .285), (.026, .330, 1), (-.026, .334, 1), (-.052, .292), (-.060, .235), (-.046, .160), (-.036, .110), (-.052, .060), (-.084, .010), (-.080, -.035), (-.050, -.070)],
    m=[(.050, -.045), (.062, .010), (.062, .080), (.070, .150), (.084, .215), (.066, .270), (.032, .330, 1), (-.034, .334, 1), (-.070, .285), (-.078, .215), (-.060, .120), (-.058, .060), (-.076, .010), (-.070, -.035), (-.046, -.070)])
SHOE = dict(
    sneaker=[(-.27, -.27, 1), (-.29, -.10), (-.17, .10), (-.15, .26, 1), (.17, .26, 1), (.20, .10), (.42, .02), (.70, -.06), (.80, -.17), (.78, -.27, 1)],
    dress=[(-.24, -.27, 1), (-.25, -.06), (-.14, .10), (-.13, .22, 1), (.14, .22, 1), (.17, .08), (.40, -.04), (.72, -.13), (.88, -.22), (.86, -.27, 1), (.10, -.27, 1), (.08, -.22, 1), (-.02, -.22, 1), (-.02, -.27, 1)],
    platform=[(-.32, -.50, 1), (-.33, -.10), (-.20, .10), (-.18, .26, 1), (.20, .26, 1), (.24, .12), (.44, .06), (.68, -.02), (.80, -.16), (.82, -.50, 1)],
    bare=[(-.24, -.20), (-.20, -.02), (-.12, .20, 1), (.14, .20, 1), (.20, .06), (.45, -.05), (.72, -.13), (.80, -.20), (.74, -.27), (.30, -.255), (-.14, -.27)])
class Fig:
    """옆모습 종이 인형. h 키(단위), face 1 오른쪽 -1 왼쪽. 각도는 세상 기준(도): 0 앞, 90 위, -90 아래. 모든 자세는 pose(...) 로 한 번에"""
    def __init__(s, h, kind='m', face=1, torso=None, arm=None, leg=None, shoe='sneaker', head=1., hs=1., ln=None, neck=None, foot=1.):
        s.h, s.kind, s.face, s.shoe, s.hk, s.hs, s.fs = h, kind, face, shoe, head, hs, foot; s.L = {**LEN, **(ln or {})}; s.torso = torso if torso is not None else TORSO['f' if kind == 'f' else 'm']; s.ar = arm or ((.028, .024, .019, .021, .0135) if kind == 'f' else (.034, .031, .024, .027, .017)); s.lr = leg or ((.052, .046, .030, .033, .018) if kind == 'f' else (.054, .050, .036, .038, .023)); s.nr = neck or (.024 if kind == 'f' else .031)
    W = staticmethod(lambda p: np.stack([p[..., 0], p[..., 1]], -1))
    def flip(s, p): p = np.asarray(p, float); return np.stack([s.x0 + (p[..., 0] - s.x0) * s.face, p[..., 1]], -1)
    def frame(s, a): a = rad(a); return A_(math.cos(a), -math.sin(a)), A_(math.sin(a), math.cos(a))
    def skin(s, pts, lo=.03, hi=.17):
        """똑바로 선 몸(엉덩이 = (0, 0), 키 1)의 점들을 지금 자세로 구부린다"""
        p = np.asarray([q[:2] for q in pts], float); w = ease(p[:, 1], lo, hi)[:, None]; k = s.L['waist']; f0, u0 = s.frame(s.lean); f1, u1 = s.frame(s.lean + s.bend); a = s.hip + s.h * (p[:, :1] * f0 + p[:, 1:] * u0); b = s.waist + s.h * (p[:, :1] * f1 + (p[:, 1:] - k) * u1); return a * (1 - w) + b * w
    def hd(s, pts): """머리 틀의 점들(머리 높이 1, 돌리는 곳이 (0, 0)) -> 세상"""; return s.hpv + rot(np.asarray(pts, float) * s.h * s.L['head'] * s.hk, -s.head)
    def ik(s, a, b, la, lb, side):
        d = b - a; D = np.linalg.norm(d); D_ = np.clip(D, abs(la - lb) * 1.02, (la + lb) * .9995); d = d / max(D, 1e-6); x = (la * la - lb * lb + D_ * D_) / (2 * D_); y = math.sqrt(max(la * la - x * x, 0)) * side; m = a + d * x + A_(-d[1], d[0]) * y; return m, a + d * D_
    def pose(s, at=(0, 0), hip=None, lean=0., bend=0., head=0., neck=None, na=(-80, -70, -70), fa=(-95, -80, -80), nl=None, fl=None, nf=None, ff=None, nh=None, fh=None, nb=-1, fb=-1, nw=0., fw=0., nho=0., fho=0., nk=1, fk=1, chest=(0, 0), **more):
        """at 발밑(x, 바닥 y). hip: 엉덩이의 (앞뒤, 바닥에서의 높이 / 키). lean 몸 기울기, bend 허리 위의 더 굽음(앞이 +), head 고개(앞으로 숙임이 +)
        na/fa 가까운/먼 팔의 (윗팔, 아랫팔, 손) 각도. nh/fh=(x, y[, 손 각도]) 는 손목을 보낼 곳(세상 자리, face 를 뒤집기 전), nw/fw 0..1 로 섞는다. nb/fb 팔꿈치가 꺾이는 쪽. nl/fl=(허벅지, 정강이, 발) 각도 또는 nf/ff=(x, y[, 발 각도]) 발목 자리. nk/fk 무릎이 꺾이는 쪽"""
        s.q = more; s.x0 = float(at[0]); L, h = s.L, s.h; hy = L['th'] + L['sh'] + L['ankle']; hp = (0., hy) if hip is None else hip; s.hip = A_(at[0] + hp[0] * h, at[1] + hp[1] * h); s.lean, s.bend, s.head = lean, bend, head; f0, u0 = s.frame(lean); s.waist = s.hip + h * L['waist'] * u0; f1, u1 = s.frame(lean + bend); s.f1, s.u1 = f1, u1
        c = lambda p: s.waist + h * ((p[0] + chest[0]) * f1 + (p[1] + chest[1] - L['waist']) * u1); s.sh = c(L['shoulder']); s.nk0 = c(L['neck']); s.nk1 = c((L['neck'][0], L['neck'][1] - .05)); na_ = (lean + bend) * .55 + head * .30 if neck is None else neck; s.hpv = s.nk0 + h * L['nl'] * s.frame(na_)[1]
        d = lambda a, l: A_(math.cos(rad(a)), math.sin(rad(a))) * l * h
        for w, ang, tgt, k, b, o in (('n', na, nh, nw, nb, nho), ('f', fa, fh, fw, fb, fho)):
            e = s.sh + d(ang[0], L['ua']); r = e + d(ang[1], L['fa']); ha = ang[2]
            if tgt is not None and k > 0:
                e2, r2 = s.ik(s.sh, A_(*tgt[:2]), L['ua'] * h, L['fa'] * h, b); g = [math.degrees(math.atan2(*(v[::-1]))) for v in (e2 - s.sh, r2 - e2)]; x = [a + ((c_ - a + 180) % 360 - 180) * k for a, c_ in zip(ang[:2], g)]; e = s.sh + d(x[0], L['ua']); r = e + d(x[1], L['fa']); hh = tgt[2] if len(tgt) > 2 else x[1]; ha = ha + ((hh - ha + 180) % 360 - 180) * k
            setattr(s, w + 'arm', (s.sh, e, r, ha))
        for w, ang, tgt, k in (('n', nl, nf, nk), ('f', fl, ff, fk)):
            if ang is not None: kn = s.hip + d(ang[0], L['th']); an = kn + d(ang[1], L['sh']); fo = ang[2]
            else: tgt = tgt if tgt is not None else (at[0] + (.03 if w == 'n' else -.03) * h, at[1] + L['ankle'] * h); kn, an = s.ik(s.hip, A_(*tgt[:2]), L['th'] * h, L['sh'] * h, k); fo = tgt[2] if len(tgt) > 2 else 0.
            setattr(s, w + 'leg', (s.hip, kn, an, fo))
        return s
    # ---- 조각들
    def armp(s, w='n', kind='open', flip=1, r=None, cuff=0., thumb=None, hs=1.):
        """팔 하나의 조각. flip -1 이면 엄지가 아래(또는 뒤)로. cuff: 넓은 소매 끝"""
        a, e, b, ha = getattr(s, w + 'arm'); r = np.array(r or s.ar) * s.h; o = [along([a, lerp(a, e, .4), e], ((0, r[0]), (.4, r[1]), (1, r[2])), 10), along([e, lerp(e, b, .3), b], ((0, r[2]), (.3, r[3]), (1, r[4] if not cuff else max(cuff * s.h, r[4]))), 10)]; H = [(q[0], q[1] * (1, flip), *q[2:]) for q in hand(kind, thumb)]; return o + place(H, b, ha, s.L['hand'] * s.h * s.hs * hs)
    def legp(s, w='n', r=None, shoe=None, calf=.010, cuff=0.):
        a, k, b, fo = getattr(s, w + 'leg'); r = np.array(r or s.lr) * s.h; p = lambda u, v: A_((v - u)[1], -(v - u)[0]) / (np.linalg.norm(v - u) + 1e-9); q = p(k, b) * calf * s.h; t = p(a, k) * -.004 * s.h; o = [along([a, lerp(a, k, .35) + t, k], ((0, r[0]), (.35, r[1]), (1, r[2])), 12), along([k, lerp(k, b, .18) + q * .6, lerp(k, b, .36) + q, lerp(k, b, .62) + q * .55, b], ((0, r[2]), (.30, r[3]), (.62, r[3] * .80), (1, r[4] if not cuff else cuff * s.h)), 16)]; sh = shoe or s.shoe
        return o + ([P(b + rot(curve(SHOE[sh], 5) * s.L['foot'] * s.h * s.fs, fo))] if sh else [])
    def body(s, pts=None): return [P(s.skin(curve(pts or s.torso, 6)))]
    def neckp(s): return [T([s.nk1, s.nk0, s.hpv], np.array([1.35, 1.05, .95]) * s.nr * s.h)]
    def headp(s, mouth=0.): return s.neckp() + [P(s.hd(face(s.kind, mouth)))]
    def F(s, piece): return mirror(piece, s.x0) if s.face < 0 else piece                               # 왼쪽을 보는 인형은 다 만든 뒤에 뒤집는다
    def pt(s, p): return s.flip(p)
    def draw(s, c, near='soft', farh='soft', top=None, extra=(), back=(), legs=True, gap=.55, mouth=0., nflip=1, fflip=1, nr=None, fr=None, cuff=0., legkw=None, hsn=1., hsf=1., arms='nf', shcol=None, headp=None):
        """먼 팔 -> 먼 다리 -> 가까운 다리 -> 몸과 머리(+ extra) -> 가까운 팔. back: 맨 뒤에 깔 도형(긴 머리)"""
        lk = legkw or {}; F = s.F; sh = s.flip(s.sh)
        if 'f' in arms: c.put(F(s.armp('f', farh, fflip, fr, cuff, hs=hsf)))
        if back: c.put(F(list(back)))
        if legs: c.put(F(s.legp('f', **lk))); c.put(F(s.legp('n', **lk)), gap=gap, over=F(s.legp('f', **lk)), free=[(s.flip(s.hip), .075 * s.h)])
        c.put(F((top if top is not None else s.body()) + (s.headp(mouth) if headp is None else headp) + list(extra)))
        if 'n' in arms: c.put(F(s.armp('n', near, nflip, nr, cuff, hs=hsn)), gap=gap, free=[(sh, .052 * s.h)])
        return s
def digits(s_, h, k=1.): a, b = text(s_, h); return [P(q * (k, 1)) for q in a] + [X(q * (k, 1)) for q in b]
def rays(c, r0, r1, n, w=.5, a0=0., span=360.):
    """가운데 c 에서 뻗는 빛살(쐐기). w: 빛살이 차지하는 몫"""
    o = []; c = np.asarray(c, float); st = span / n
    for i in range(n): a = a0 + st * i; o.append(P([c + rot((r0, 0), a - st * w / 2), c + rot((r1, 0), a - st * w / 2), c + rot((r1, 0), a + st * w / 2), c + rot((r0, 0), a + st * w / 2)]))
    return o
