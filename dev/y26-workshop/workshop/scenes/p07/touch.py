"""7장 판의 손질: 왼쪽 그늘 조각에 새어 든 앞 등불의 작은 얼룩(1280 기준 250,344)을 둘레의 가죽으로 덮는다. touch(rgb, y0): rgb 는 2560 폭의 빛, y0 은 첫 줄의 자리. 2560 자리 (x, y, 반지름 x, 반지름 y, 가져올 곳까지 dx, dy)"""
import numpy as np, cv2
SPOTS = ((497, 688, 13, 25, -62, 26),)
def touch(rgb, y0=0, spots=SPOTS):
    r = rgb.astype(np.float32).copy(); H, W = r.shape[:2]
    for x, y, a, b, dx, dy in spots:
        p = 64; X0, X1, Y0, Y1 = x - a - p, x + a + p, y - y0 - b - p, y - y0 + b + p; X0, Y0, X1, Y1 = max(X0, 0), max(Y0, 0), min(X1, W), min(Y1, H); c = r[Y0:Y1, X0:X1].copy(); yy, xx = np.mgrid[Y0:Y1, X0:X1]; e = np.hypot((xx - x) / a, (yy + y0 - y) / b); m = np.clip((1.30 - e) / .42, 0, 1); m = (m * m * (3 - 2 * m)).astype(np.float32)
        q = r[np.clip(yy + dy, 0, H - 1), np.clip(xx + dx, 0, W - 1)]; lo = lambda i, s: cv2.GaussianBlur(i, (0, 0), s); w = ((e > 1.05) & (e < 1.75) & (xx + 1.0 * (yy + y0 - y) * .22 < x + a * 1.02)).astype(np.float32); base = lo(c * w[..., None], 16) / np.maximum(lo(w, 16), 1e-3)[..., None]; grain = q / np.maximum(lo(q, 7), 1e-5); r[Y0:Y1, X0:X1] = c * (1 - m[..., None]) + base * grain * m[..., None]
    return r
if __name__ == '__main__':
    import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k']; import k26 as K
    L = np.load(Y + '/scenes/p07/strip/4.npz')['rgb'].astype('f4'); y0 = 656 - 12; t = touch(L, y0); f = lambda i: cv2.resize((np.clip(K.finish(i, bloom=0, vignette=0), 0, 1) * 255).astype('u1')[..., ::-1][:120, 400:620], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC); cv2.imwrite(Y + '/look/r3-touch.jpg', np.hstack([f(L), f(t)]), [1, 93])
