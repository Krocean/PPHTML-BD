"""굴러오는 공의 윤곽 고치기(t03 만 쓴다). 열쇠 사이의 장은 이웃 열쇠의 점들을 옮겨 만드는데, 도는 공의 가장자리에서는 점마다 움직임이 달라 한두 칸씩 흩어진다: 안쪽에 하늘빛 겹줄, 바깥에 갈색 보풀.
그 순간의 껍질 그물을 화면에 비춰 윤곽을 정확히 구하고, 안쪽 몇 칸은 공의 빛으로, 바깥에 흩어진 점은 뒤쪽 빛으로 다시 채운 뒤 덮는 몫(0..1)대로 겹친다. 자른 면과 실, 땅에 닿은 자리는 건드리지 않는다."""
import numpy as np, numba as nb, cv2, math
@nb.njit(cache=True)
def _cover(X, Y, ok, T, o):
    """세모들이 덮는 점을 255 로(윤곽만 쓰므로 앞뒤는 가리지 않는다)"""
    h, w = o.shape; ex = np.empty(3); ey = np.empty(3)
    for k in range(len(T)):
        a, b, c = T[k, 0], T[k, 1], T[k, 2]
        if not (ok[a] and ok[b] and ok[c]): continue
        ex[0], ex[1], ex[2], ey[0], ey[1], ey[2] = X[a], X[b], X[c], Y[a], Y[b], Y[c]
        for y in range(max(0, int(math.ceil(min(ey[0], ey[1], ey[2])))), min(h - 1, int(math.floor(max(ey[0], ey[1], ey[2])))) + 1):
            l, r = 1e9, -1e9
            for e in range(3):
                f = (e + 1) % 3; y0, y1 = ey[e], ey[f]
                if (y0 <= y <= y1) or (y1 <= y <= y0):
                    q = ex[e] if y0 == y1 else ex[e] + (y - y0) * (ex[f] - ex[e]) / (y1 - y0); l = min(l, q); r = max(r, q)
                    if y0 == y1: l = min(l, ex[f]); r = max(r, ex[f])
            for x in range(max(0, int(math.ceil(l))), min(w - 1, int(math.floor(r))) + 1): o[y, x] = 255
def fill(v, src, want, sig):
    """want 자리를 가까운 src 자리의 값으로 매끈하게 채운다"""
    o = v.copy(); left = want.copy(); s = src.astype(np.float32)
    for q in sig:
        w = cv2.GaussianBlur(s, (0, 0), q); hit = left & (w > .02); g = cv2.GaussianBlur(v * (s if v.ndim == 2 else s[..., None]), (0, 0), q); o[hit] = g[hit] / (w[hit] if v.ndim == 2 else w[hit][:, None]); left &= ~hit
        if not left.any(): break
    return o, want & ~left
def fix(rgb, Z, V, T, M, cam, lens, amount=1., cut=-.40, debug=None):
    """V, T: 껍질 그물(제 자리 좌표, 반지름 1 남짓, 자른 면은 y = -.5), M: 그 순간의 자세, cam: 카메라 자세 4x4, lens: (렌즈, 옆 밀기, 위 밀기)"""
    h, w = Z.shape; k = w / 1600; R = np.linalg.inv(cam); P = V @ M[:3, :3].T + M[:3, 3]; q = P @ R[:3, :3].T + R[:3, 3]; z = -q[:, 2]; ok = z > .4; zz = np.where(ok, z, 1.); f = lens[0] / 36 * w; X = w / 2 + q[:, 0] / zz * f - lens[1] * w; Y = h / 2 - q[:, 1] / zz * f + lens[2] * w; s = 3
    if not ok.any(): return rgb, Z
    m = int(40 * k) + 12; x0, x1, y0, y1 = max(int(X[ok].min()) - m, 0), min(int(X[ok].max()) + m, w), max(int(Y[ok].min()) - m, 0), min(int(Y[ok].max()) + m, h)                 # 공 언저리만 셈한다
    if x1 - x0 < 8 or y1 - y0 < 8: return rgb, Z
    full, fullz, W_, H_ = rgb, Z, w, h; rgb, Z = rgb[y0:y1, x0:x1], Z[y0:y1, x0:x1]; h, w = Z.shape; X, Y = X - x0, Y - y0; o = np.zeros((h * s, w * s), np.uint8)
    _cover(X * s - .5, Y * s - .5, ok, T, o); al = cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; ins = al >= .5
    if ins.all() or not ins.any(): return full, fullz
    dI = cv2.distanceTransform(ins.astype(np.uint8), cv2.DIST_L2, 5); dO = cv2.distanceTransform((~ins).astype(np.uint8), cv2.DIST_L2, 5); B, C = 5. * k + .6, 6. * k + 1.
    # 화면의 점이 공의 둥근 등에 있는가
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); zf = np.minimum(Z, 1e5); W = np.stack([((x + .5 - W_ / 2) / f + lens[1] * 36 / lens[0]) * zf, (-(y + .5 - H_ / 2) / f + lens[2] * 36 / lens[0]) * zf, -zf], -1) @ cam[:3, :3].T.astype(np.float32) + cam[:3, 3].astype(np.float32); loc = (W - M[:3, 3].astype(np.float32)) @ np.linalg.inv(M[:3, :3]).T.astype(np.float32); r = np.linalg.norm(loc, axis=2); up = W[..., 2] > .5
    # 크림(흰빛)이나 속(초록, 실)이 가까이 없으면 자른 면의 테두리 끝까지 껍질로 본다
    own = (Z < 9e4) & (r < 1.45); pale = own & (loc[..., 1] <= cut + .04) & ((rgb[..., 2] > .5 * rgb[..., 0]) | (rgb[..., 1] > .9 * rgb[..., 0])); real = cv2.morphologyEx(pale.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) | (own & (loc[..., 1] <= -.54)).astype(np.uint8); n = int(3 * C); cut = np.where(cv2.dilate(real, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))) > 0, cut, -.54).astype(np.float32)
    dome = (loc[..., 1] > cut) & (r > .7) & (r < 1.2) & up & (Z < 9e4); other = (loc[..., 1] <= cut) & (r < 1.45) & (Z < 9e4)                       # other: 자른 면, 크림, 실
    band = (ins & (dI < B)) | (~ins & (dO < C)); n = int(math.ceil(C + B)); zone = cv2.dilate((dome & band).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))) > 0; zone &= cv2.dilate((other & (dO < 3 * C)).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0
    # 공보다 앞에 선 것(사람 따위)은 그대로 둔다
    big = float(np.linalg.norm(M[:3, 0])); lim, _ = fill(Z, dome & ins & (dI >= B), cv2.dilate(zone.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, (3 * k + 1, 9 * k + 2, 30 * k + 4)); fore = (Z < lim - .35 * big) & (lim < 9e4) & ~dome & cv2.dilate(zone.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool); zone &= cv2.dilate(fore.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0
    # 공이 가려야 할 안쪽에 뒤가 비쳐 보이는 구멍(화면 위 끝을 넘어가는 순간에 생긴다)도 껍질빛으로 메운다
    zc = float(-(R[2, :3] @ M[:3, 3] + R[2, 3])); hole = ins & ~dome & ~other & (Z > zc + .3 * big); hole = cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ins & (dome | hole)
    med = cv2.medianBlur(rgb.astype(np.float32), 5); lum, lm = rgb.sum(2), med.sum(2); rim = 10 * k + 3; spk = dome & ins & ~hole & ((dI < 18 * k + 4) | (y < rim) | (x < rim) | (x > W_ - rim)) & (np.abs(lum - lm) > .30 * lm + .01)                    # 윤곽 바로 안쪽과 화면 끝에 점선처럼 남은 하늘빛 알갱이
    src = dome & ins & (dI >= B) & ~hole & ~spk; want = (zone & band & (dI < B)) | hole; near, a = fill(rgb, src, want, (1.2 * k + .5, 3 * k + 1, 9 * k + 2, 30 * k + 4)); zn, _ = fill(Z, src, want, (1.2 * k + .5, 3 * k + 1, 9 * k + 2, 30 * k + 4))
    q = spk & (dI >= B); near[q] = med[q]
    stray = ~ins & zone & (dO < C) & dome; bad = (~ins & zone & (dO < C) & (cv2.dilate(stray.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)) | (~ins & zone & (dO < 1.6)) | (ins & zone & (dI < 2)); good = ~ins & ~dome & ~other & ~bad & ~fore & (dO < 5 * C); far, b = fill(rgb, good, bad, (1.2 * k + .5, 3 * k + 1, 9 * k + 2)); zq = np.where(Z > 9e4, 1e5, Z); zb, _ = fill(zq, good, bad, (.8,  2., 5., 12.))
    g = (zone & ((ins & (dI < B) & a) | (~ins & bad))) | (hole & a) | (spk & (dI >= B)); A = al[..., None]; new = near * A + far * (1 - A); new = np.where((ins & (dI >= 2))[..., None], near, np.where((~ins & (al < 1e-3))[..., None], far, new)); g &= np.where(ins, a | (dI >= B), True); e = (g * amount)[..., None].astype(np.float32); out = rgb * (1 - e) + new * e; zo = np.where(g, np.where(ins, zn, zb), Z) if amount > .5 else Z
    if debug is not None: debug.update({n_: np.pad(v_, ((y0, H_ - y1), (x0, W_ - x1))) for n_, v_ in dict(al=al, zone=zone, stray=stray, bad=bad, dome=dome, other=other, g=g, dO=dO, dI=dI, fore=fore, hole=hole).items()})
    full, fullz = full.copy(), fullz.copy(); full[y0:y1, x0:x1] = out; fullz[y0:y1, x0:x1] = zo; return full, fullz
