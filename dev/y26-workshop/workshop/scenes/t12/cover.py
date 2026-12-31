"""고리 속이 언제 얼마나 덮이는지(겹 수의 지도): python cover.py [WD STEP TURNS]"""
import sys, numpy as np, cv2; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'; sys.path[:0]=[Y+d for d in ('k','assets','scenes/p11','scenes/p12','scenes/t12')]
import t12 as T
a = list(map(float, sys.argv[1:])); 
if a: T.WD, T.STEP = a[:2]
s = 18.; n = int(33 * s); y, x = np.mgrid[0:n, 0:n]; R = np.hypot(x - n/2, y - n/2) / s
def cov(now):
    V = T.ribbon(now); C = np.zeros((n, n), np.int32); P = (np.stack([V[..., 0] * s + n/2, n/2 - V[..., 2] * s], -1) * 16).astype(np.int32)
    for i in range(0, len(P) - 1, 1):
        if abs(P[i] - P[i, 0]).max() < 2: continue
        m = np.zeros((n, n), np.uint8); q = np.r_[P[i], P[i + 1][::-1]]; x0, y0 = q.min(0) // 16 - 1; x1, y1 = q.max(0) // 16 + 2; x0, y0 = max(x0, 0), max(y0, 0); sub = m[y0:y1, x0:x1]; cv2.fillPoly(sub, [q - [x0 * 16, y0 * 16]], 1, cv2.LINE_8, 4); C[y0:y1, x0:x1] |= (sub.astype(np.int32) << (i * 30 // len(P)))
    return C
for t in (.40, .50, .5333, .55, .60):
    q = min(T.turns(t), T.TURNS); C = cov(q); un = (C == 0) & (R < 14.8); b = T.blot(q); u = (R < 14.8).sum(); print(f't {t} 돈 바퀴 {q:.2f} 안 덮인 자리 {un.sum() / u * 100:.2f}%', '가운데(r<2.2) 안쪽 말고', f'{(un & (R > 2.2)).sum() / u * 100:.2f}%', '남은 자리의 반지름', (np.percentile(R[un], [2, 50, 98]).round(1).tolist() if un.any() else ''), '각도', (np.degrees(np.arctan2(n/2 - y[un], x[un] - n/2)).round()[[0, -1]].tolist() if un.any() else ''))
