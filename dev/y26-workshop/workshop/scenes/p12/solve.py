"""화면의 동그라미(px)를 종이 위 타원으로 되돌린다: 높이 h, 내려보는 각, 렌즈 -> 타원의 가운데가 원점, 긴 축이 +y 인 세상으로 카메라를 옮긴다"""
import numpy as np, math
W, H = 1280, 720
def solve(circle, pitch, lens, wide):
    cx, cy, r = circle; f = lens / 36 * W; p = math.radians(pitch); h = 1.
    F = np.array([0, math.cos(p), -math.sin(p)]); R = np.array([1., 0, 0]); U = np.cross(R, F); t = np.linspace(0, 2 * np.pi, 361)[:-1]
    d = F[None] + ((cx + r * np.cos(t) - W / 2) / f)[:, None] * R + (-(cy + r * np.sin(t) - H / 2) / f)[:, None] * U; g = (d / -d[:, 2:] * h)[:, :2]
    A = np.c_[g[:, 0] ** 2, g[:, 0] * g[:, 1], g[:, 1] ** 2, g[:, 0], g[:, 1]]; q = np.linalg.lstsq(A, np.ones(len(g)), rcond=None)[0]; M = np.array([[q[0], q[1] / 2], [q[1] / 2, q[2]]]); c = np.linalg.solve(2 * M, -q[3:]); k = 1 + c @ M @ c; w, V = np.linalg.eigh(M / k)
    b, a = 1 / np.sqrt(w); v = V[:, 0]; v = v if v[1] > 0 else -v; s = wide / 2 / a; yaw = math.atan2(-v[0], v[1])          # 긴 축 v 를 +y 로 돌린다
    c_, s_ = math.cos(-yaw), math.sin(-yaw); Q = np.array([[c_, -s_], [s_, c_]]); loc = np.array([*(Q @ (-c) * s), h * s]); fwd = np.array([*(Q @ F[:2]), F[2]])
    return dict(loc=loc, look=loc + fwd * 10, lens=lens, a=a * s, b=b * s, yaw=math.degrees(yaw))
def on(Q, x, y, z=0.):
    """화면 px -> 높이 z 의 평면 위 월드 점"""
    f = Q['lens'] / 36 * W; F = Q['look'] - Q['loc']; F = F / np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); d = F + (x - W / 2) / f * R - (y - H / 2) / f * U; k = (z - Q['loc'][2]) / d[2]; return Q['loc'] + d * k
if __name__ == '__main__':
    for lens in (16, 18, 20, 22, 24):
        for pitch in (30, 34, 38, 42, 46):
            q = solve((842, 372, 228), pitch, lens, 8.6); f = lens / 36 * W; print(lens, pitch, 'horizon y %.0f' % (360 - f * math.tan(math.radians(pitch))), 'aspect %.2f' % (q['b'] / q['a']), 'cam', np.round(q['loc'], 1), 'yaw %.1f' % q['yaw'])
