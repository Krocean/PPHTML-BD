import sys, cv2, numpy as np
# cmp.py a.mp4 b.mp4 out.jpg t1,t2 x,y,w,h scale : 두 영화의 같은 자리를 나란히
a, b, out, ts, bx, sc = sys.argv[1:7]; ts = [float(t) for t in ts.split(',')]; B = [[int(v) for v in q.split(',')] for q in bx.split(';')]; sc = float(sc)
def grab(f):
    v = cv2.VideoCapture(f); fps = v.get(5); want = [round(t * fps) for t in ts]; R = {}; i = 0
    while len(R) < len(set(want)):
        ok, im = v.read()
        if not ok: break
        if i in want: R[i] = im
        i += 1
    return [R[w] for w in want]
A, C = grab(a), grab(b); rows = []
for k, (p, q) in enumerate(zip(A, C)):
    x, y, w, h = B[k % len(B)]; z = [cv2.resize(m[y:y + h, x:x + w], None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC) for m in (p, q)]
    d = float(np.abs(p.astype(int) - q).mean()); mse = ((p.astype(float) - q) ** 2).mean(); [cv2.putText(m, f'{n} {ts[k]}', (8, 22), 0, .6, (0, 255, 255), 2, cv2.LINE_AA) for m, n in zip(z, ('A', f'B psnr {10 * np.log10(255 ** 2 / mse):.1f}'))]; rows.append(np.hstack(z))
cv2.imwrite(out, np.vstack(rows), [1, 92])
