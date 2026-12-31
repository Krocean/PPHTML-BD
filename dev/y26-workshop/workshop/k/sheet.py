"""sheet: 두 열쇠가 모두 못 본 점을 메우는 새 방법. film 이 불러 tween 에 끼운다.
    tween._fill 은 그런 점을 둘레의 '먼 쪽' 빛으로 메운다. 풀밭과 누운 땅과 바다는 점마다 깊이가 끊겨 그런 점이 가득하고, 그 자리가 하늘빛으로 비어 들판이 열쇠 그림마다 깜빡인다(t09, t10 의 들판, t05 의 언덕 줄).
    1) 먼저 끊지 않고 늘인 그물(깊이 차이 LOOSE 배까지는 이어진 겉면)에서 가져온다. 한쪽 열쇠라도 본 점은 건드리지 않는다
    2) ROW(장면 표의 row=1: 똑바로 선 카메라, 지평선이 가로로 누운 장면)이면 남은 점은 같은 줄의 왼쪽·오른쪽에서 먼 쪽을 가져온다: 비켜난 사람 옆은 하늘이 아니라 같은 높이의 땅이다
    3) 그래도 없는 점만 옛 방법으로 메운다"""
import numpy as np, cv2
LOOSE = .6; ROW = [False]
FAR = (2, 6, 12, 20, 32)                                      # 빈 자리의 끝에서 이만큼 바깥까지 살펴본다(1600 폭의 px)
def _row(no, c, z, m, al):
    """빈 점마다 같은 줄의 왼쪽과 오른쪽 몇 자리 가운데 먼 쪽(가장 먼 것의 8할 넘게 먼 것)을 고르고, 그런 것이 여럿이면 가장 가까운 자리의 것을 쓴다. 곧바로 옆이 또 다른 사람이어도 그 너머의 언덕이 온다"""
    h, w = no.shape; ok = ~no; x = np.arange(w); L = np.maximum.accumulate(np.where(ok, x, -1), 1); R = np.minimum.accumulate(np.where(ok, x, 10 ** 6)[:, ::-1], 1)[:, ::-1]; ys, xs = np.nonzero(no); l, r = L[ys, xs], R[ys, xs]; k = w / 1600.; P = []
    for q, s in ((l, -1), (r, 1)):
        for d in FAR:
            for e in ((max(1, round(d * k)),) if d > 2 else (max(1, round(d * k)), 0)):             # 바로 옆 점은 가장자리의 섞인 빛이라 두 점 안쪽을 먼저 본다
                a = q + s * e; g = (q >= 0) & (q < w) & (a >= 0) & (a < w); b = np.clip(a, 0, w - 1); P.append((np.where(g & ok[ys, b], b, -1), np.abs(a - xs) + (0 if e else 3 * k)))
    A = np.stack([p[0] for p in P]); D = np.stack([p[1] for p in P]).astype('f4'); Z = np.where(A >= 0, np.minimum(z[ys, np.maximum(A, 0)], 1e5), 0.); top = Z.max(0); D = np.where((A >= 0) & (Z >= .8 * top), D, 1e9); i = D.argmin(0); n = np.arange(len(ys)); g = top > 0; f = A[i, n]
    left, right = D[:len(P) // 2], D[len(P) // 2:]; il, ir = left.argmin(0), right.argmin(0); dl, dr = left[il, n], right[ir, n]; both = (dl < 1e8) & (dr < 1e8); p = np.where(both, dr / np.maximum(dl + dr, 1e-3), dl < dr).astype('f4'); fl_, fr_ = np.where(dl < 1e8, A[il, n], f), np.where(dr < 1e8, A[len(P) // 2 + ir, n], f)
    ys, xs, fl_, fr_, p = ys[g], xs[g], fl_[g], fr_[g], p[g]; c, z, m, no = c.copy(), z.copy(), m.copy(), no.copy(); c[ys, xs] = c[ys, fl_] * p[:, None] + c[ys, fr_] * (1 - p)[:, None]; z[ys, xs] = np.where(p >= .5, z[ys, fl_], z[ys, fr_]); m[ys, xs] = np.where((p >= .5)[:, None], m[ys, fl_], m[ys, fr_])
    if al is not None: al = al.copy(); al[ys, xs] = al[ys, fl_] * p + al[ys, fr_] * (1 - p)
    c[ys, xs] = cv2.GaussianBlur(c, (1, 9), sigmaX=.1, sigmaY=1.6)[ys, xs]; no[ys, xs] = False; return no, c, z, m, al
def install(T):
    if getattr(T, 'sheet_on', 0): return
    now = []; bt, fl = T.between, T._fill; T.sheet_on = 1
    def between(A, B, u, *a, **k): now[:] = A, B, u; return bt(A, B, u, *a, **k)
    def fill(no, c, z, m, al=None):
        A, B, u = now; a, b = T.warp(A, u, LOOSE), T.warp(B, u - 1, LOOSE); wa, wb = no * (a['z'] < 9e8) * (1. - u), no * (b['z'] < 9e8) * float(u); wb = np.where((wa > 0) & (b['z'] > a['z'] * 1.3 + .1), 0, wb); wa = np.where((wb > 0) & (a['z'] > b['z'] * 1.3 + .1), 0, wa); t = wa + wb; ok = t > 0
        if ok.any():
            p, q = (wa[ok] / t[ok]).astype('f4'), (wb[ok] / t[ok]).astype('f4'); c, z, m = c.copy(), z.copy(), m.copy(); c[ok] = a['rgb'][ok] * p[:, None] + b['rgb'][ok] * q[:, None]; z[ok] = np.where(p >= q, a['z'][ok], b['z'][ok]); m[ok] = np.where((p >= q)[:, None], a['m'][ok], b['m'][ok])
            if al is not None and a.get('a') is not None: al = al.copy(); al[ok] = a['a'][ok] * p + b['a'][ok] * q
            no = no & ~ok
        if ROW[0] and no.any(): no, c, z, m, al = _row(no, c, z, m, al)
        return fl(no, c, z, m, al) if no.any() else (c, z, m, al)
    T.between, T._fill = between, fill
