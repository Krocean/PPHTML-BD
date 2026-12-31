"""손 모양을 가볍게 본다(넘파이 음영). python shade.py -> look/p13-t-mitten.jpg"""
import sys, os, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', os.path.dirname(os.path.abspath(__file__))]
import numpy as np, numba as nb, cv2, lantern as M
@nb.njit(cache=True)
def ras(P, F, C, w, h):
    z = np.full((h, w), 1e9); im = np.zeros((h, w))
    for i in range(len(F)):
        a, b, c = F[i]; ax, ay, az = P[a]; bx, by, bz = P[b]; cx, cy, cz = P[c]; d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(ay, by, cy))), min(h - 1, int(max(ay, by, cy)) + 1) + 1):
            for x in range(max(0, int(min(ax, bx, cx))), min(w - 1, int(max(ax, bx, cx)) + 1) + 1):
                s = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / d; t = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / d
                if s < -1e-3 or t < -1e-3 or s + t > 1.001: continue
                q = az + s * (bz - az) + t * (cz - az)
                if q < z[y, x]: z[y, x] = q; im[y, x] = C[a] + s * (C[b] - C[a]) + t * (C[c] - C[a])
    return im
def view(V, F, eye, at, W=760, Hh=430, f=2600):
    d = at - eye; d /= np.linalg.norm(d); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); q = V - eye; z = q @ d; P = np.stack([W / 2 + q @ r / z * f, Hh / 2 - q @ u / z * f, z], 1); T = np.r_[F[:, :3], F[:, [0, 2, 3]]] if F.shape[1] == 4 else F; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; L = np.array([-.5, -.5, .7]); L /= np.linalg.norm(L); C = .15 + .7 * np.clip(N @ L, 0, 1) + .35 * np.clip(-N[:, 2], 0, 1); return ras(P, T.astype(np.int64), C, W, Hh)
q = M._mittens(); V, F, o = [], [], 0
for v, f, k in q: V.append(v); F.append(f + o); o += len(v)
x = np.linspace(-.158, .158, 60); v, f = M.tube(np.stack([x, 0 * x, 0 * x + M.BAR], 1) + M.AT, np.full(60, .0108), 20); V.append(v); f = np.asarray(f); F.append(np.r_[f[:, :3], f[:, [0, 2, 3]]] + o); V = np.concatenate(V); F = np.concatenate(F); print(len(V), 'verts', V.min(0), V.max(0))
C = M.CAM; e = np.array(C['loc']); a = M.AT + [0, 0, M.BAR]; A = view(V, F, e, a); B = view(V, F, a + np.array([.5, -.75, .45]), a); cv2.imwrite('/tmp/claude-0/s/062179889096/scratchpad/y26/look/p13-t-mitten.jpg', np.clip(np.concatenate([A, B], 1) * 255, 0, 255))
