"""t06 의 카메라 길 하나: 5장의 쉬는 카메라 → 철망 구멍 → 새벽 도크의 배 전체 → 뱃머리에서 배 옆구리·밑을 훑어 → 프로펠러를 화면에 붙들고 돌아 들어가 6장의 쉬는 카메라.
월드 = 6장의 월드(배는 +y 가 뱃머리, 프로펠러는 원점). 5장의 앞(+y)은 이 월드의 방향각 H0 이다. 방향각은 +y 에서 시계 방향(도)"""
import math, numpy as np
from scipy.interpolate import CubicHermiteSpline
DUR = 2.6; H0 = 127.; F5, F6 = 50 / 36 * 1280, 810.; PIT5 = math.degrees(math.atan(240 / F5)); C6 = (860., 330.); PC = np.array([0., -1.03, 5.85]); CAM6 = np.array([1.5, -16.03, 1.25]); VP6 = (941., 578.4); S6 = ((640 - VP6[0]) / 1280, (VP6[1] - 360) / 1280)
sm = lambda t, a, b: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(np.clip((t - a) / (b - a), 0, 1))
# 초, x, y, z, 방향각, 숙임, log F, shift x, shift y
KEYS = np.array([(0., -372, 446, 72, H0, PIT5, math.log(F5), 0, 0), (.46, -262, 366, 64, 126, -1.5, math.log(985), 0, 0), (.72, -240, 346, 60, 127, -3.6, math.log(905), 0, 0), (.96, -217, 324, 55, 129, -4.6, math.log(880), 0, 0), (1.13, -96, 208, 33, 136, -5.8, math.log(850), 0, 0), (1.26, -53, 92, 12.6, 141, -3.4, math.log(825), -.02, .03), (1.38, -41, 36, 4.6, 122, -.6, math.log(F6), -.06, .07), (1.54, -27, .5, 2.6, 92, 0, math.log(F6), -.12, .11), (1.80, -12.6, -14.2, 1.7, 42, 0, math.log(F6), -.19, .15), (2.16, -2.4, -16.4, 1.33, 13, 0, math.log(F6), S6[0], S6[1]), (DUR, *CAM6, 0, 0, math.log(F6), *S6)], float)
def _spline(K):
    X, V = K[:, 0], K[:, 1:]; D = np.zeros_like(V); h = np.diff(X); s = np.diff(V, axis=0) / h[:, None]
    for i in range(1, len(X) - 1):                                                             # 단조롭게: 넘치지 않는다
        a, b = s[i - 1], s[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; ok = a * b > 0; D[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
    return CubicHermiteSpline(X, V, D)
_S = _spline(KEYS)
LOCK = (1.18, 1.50)                                                                            # 이 사이에 프로펠러를 화면 자리에 붙들기 시작한다
def _raw(t): v = _S(min(max(t, 0.), DUR)); return v[:3].copy(), float(v[3]), float(v[4]), math.exp(v[5]), float(v[6]), float(v[7])
def _proj(p, loc, h, pit, F, sx, sy, roll=0.):
    B = basis(h, pit, roll); q = (np.asarray(p, float) - loc) @ B.T; return 640 + q[..., 0] / q[..., 2] * F - sx * 1280, 360 - q[..., 1] / q[..., 2] * F + sy * 1280, q[..., 2]
def basis(h, pit, roll=0.):
    """줄마다: 화면 오른쪽, 위, 앞"""
    h, p, r = math.radians(h), math.radians(pit), math.radians(roll); f = np.array([math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p)]); x = np.array([math.cos(h), -math.sin(h), 0.]); u = np.cross(x, f); return np.stack([x * math.cos(r) - u * math.sin(r), x * math.sin(r) + u * math.cos(r), f])
def target(t):
    """프로펠러 가운데가 있어야 할 화면 자리"""
    k = float(sm(t, 1.24, 2.0)); return (1010 * (1 - k) + C6[0] * k, 372 * (1 - k) + C6[1] * k)
def cam(t):
    loc, h, pit, F, sx, sy = _raw(t); w = float(sm(t, *LOCK))
    if w > 0:
        X, Y = target(t)
        for _ in range(8):                                                                     # 방향각과 세로 밀기를 풀어 프로펠러를 그 자리에
            x, y, z = _proj(PC, loc, h2 if _ else h, pit, F, sx, sy2 if _ else sy)
            if z < .5: break
            h2 = (h2 if _ else h) + math.degrees(math.atan((x - X) / F)) * .9; sy2 = (sy2 if _ else sy) + (Y - y) / 1280
        else: h, sy = h * (1 - w) + h2 * w, sy * (1 - w) + sy2 * w
    return dict(loc=loc, h=h, pit=pit, F=F, sx=sx, sy=sy, roll=0.)
def place(c, dh=0., loc=None):
    """k26.camera 에 넘길 것. dh = 방향각에 더할 도(5장 틀로 볼 때 -H0)"""
    B = basis(c['h'] + dh, c['pit'], c['roll']); l = np.asarray(c['loc'] if loc is None else loc, float); return dict(loc=tuple(l), look=tuple(l + basis(c['h'] + dh, c['pit'])[2] * 10), lens=c['F'] / 1280 * 36, shift=(c['sx'], c['sy']), clip=(.05, 9000), roll=-math.radians(c['roll']))
MOON = basis(H0, PIT5) .T @ np.array([(430 - 640) / F5, -(350 - 360) / F5, 1.]); MOON /= np.linalg.norm(MOON); MRAD = math.atan(316 / F5)     # 달의 방향(월드)과 겉보기 반지름
def moon(c):
    x, y, z = _proj(c['loc'] + MOON * 1e6, c['loc'], c['h'], c['pit'], c['F'], c['sx'], c['sy'], c['roll']); return x, y, math.tan(MRAD) * c['F'], z
if __name__ == '__main__':
    import cv2, sys
    def wires():
        L = []; col = {}
        def add(p, c): L.append((np.asarray(p, float), c))
        y = np.linspace(-12, 306, 60); a = 306 - y; bd = 26 * np.sqrt(np.clip(1 - (1 - np.clip(a / 62, 0, 1)) ** 2.4, 0, 1)); bw = 26 * (1 - (1 - np.clip((a - 14) / 110, 0, 1)) ** 2.2); zb = np.interp(y, [-12, 2, 12, 24, 40, 110, 306], [14.6, 13.7, 12.5, 10.9, 9.35, 1.8, 1.8])
        for s in (-1, 1): add(np.c_[s * bd, y, 0 * y + 30 + 5 * np.clip((40 - a) / 40, 0, 1)], (90, 90, 90)); add(np.c_[s * bw, y, 0 * y + 11.6], (60, 60, 220)); add(np.c_[s * bw * .9, y, zb], (60, 60, 160))
        for q in range(0, 60, 5):
            for s in (-1, 1): add([(s * bd[q], y[q], 30), (s * bw[q], y[q], 11.6), (s * bw[q] * .9, y[q], zb[q])], (70, 70, 110))
        add([(0, 306, 35), (0, 292, 11.6), (0, 300, 6), (0, 292, 1.8)], (90, 90, 255))
        bx = lambda c, s, k: [add([np.array(c) + np.array(s) * (np.array(e) - .5) for e in E], k) for E in (((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)), ((1, 0, 0), (1, 0, 1)), ((1, 1, 0), (1, 1, 1)), ((0, 1, 0), (0, 1, 1)))]
        bx((0, 62, 47), (44, 14, 34), (230, 230, 230)); bx((0, 20, 40), (12, 14, 22), (200, 200, 120)); bx((0, 200, 104), (180, 9, 12), (40, 120, 250)); [add([(s * 86, 200 + d * 4, 103), (s * 86, 200 + d * 19, 15)], (40, 120, 250)) for s in (-1, 1) for d in (-1, 1)]; [add([(s * 86, 173, z), (s * 86, 227, z)], (40, 120, 250)) for s in (-1, 1) for z in (15, 48)]; [add([(x, y, 12.4), (x, y, 21.)], (90, 220, 250)) for x in (-61.5,) for y in np.arange(-70, 330, 20)]
        for x in (-60, 62): add([(x, -200, 12.4), (x, 420, 12.4)], (120, 160, 120)); add([(x, -200, 0), (x, 420, 0)], (90, 120, 90))
        add([(-60, 420, 12.4), (62, 420, 12.4)], (120, 160, 120)); t = np.linspace(0, 2 * np.pi, 49); add(np.c_[5 * np.sin(t), 0 * t - 1.03, 5.85 + 5 * np.cos(t)], (60, 200, 255))
        for x in (-28, -20, -12.5):
            for yy in (31., 38.): add([(x, yy, 0), (x, yy, 9.5)], (200, 120, 60))
        add([(0, 1.7, 1.5), (0, 40, 1.5)], (200, 120, 60)); return L
    W = wires(); T = [float(q) for q in sys.argv[1:]] or list(np.linspace(0, DUR, 28)); C = []
    for t in T:
        c = cam(t); im = np.zeros((360, 640, 3), np.uint8); mx, my, mr, mz = moon(c); mz > 0 and cv2.circle(im, (int(mx / 2), int(my / 2)), int(mr / 2), (110, 90, 80), 2, cv2.LINE_AA)
        for p, k in W:
            q = np.concatenate([p[i] + (p[i + 1] - p[i]) * np.linspace(0, 1, 40)[:, None] for i in range(len(p) - 1)]); x, y, z = _proj(q, c['loc'], c['h'], c['pit'], c['F'], c['sx'], c['sy'], c['roll']); ok = z > .3
            for i in np.nonzero(ok[:-1] & ok[1:])[0]:
                if max(abs(x[i]), abs(y[i]), abs(x[i + 1]), abs(y[i + 1])) < 2e4: cv2.line(im, (int(x[i] / 2), int(y[i] / 2)), (int(x[i + 1] / 2), int(y[i + 1] / 2)), k, 1, cv2.LINE_AA)
        x, y, z = _proj(PC, c['loc'], c['h'], c['pit'], c['F'], c['sx'], c['sy']); cv2.putText(im, f"{t:.2f} h{c['h']:.0f} p{c['pit']:.1f} z{c['loc'][2]:.0f} prop({x:.0f},{y:.0f})", (6, 16), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); C.append(im)
    n = 4 if len(C) <= 16 else 5; C += [np.zeros_like(C[0])] * (-len(C) % n); cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/t06-way.jpg', np.concatenate([np.concatenate(C[i:i + n], 1) for i in range(0, len(C), n)]), [1, 85])
