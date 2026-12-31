import sys, cv2, numpy as np
# grab.py film.mp4 out.jpg t1,t2,... [cols] [w] [x,y,w,h]
f, out, ts = sys.argv[1:4]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 2; w = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
box = [int(v) for v in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
v = cv2.VideoCapture(f); fps = v.get(5); want = {round(float(t) * fps): t for t in ts.split(',')}; L = []; i = 0
while True:
    ok, im = v.read()
    if not ok: break
    if i in want:
        q = im if box is None else im[box[1]:box[1] + box[3], box[0]:box[0] + box[2]]
        q = cv2.resize(q, (w, round(q.shape[0] * w / q.shape[1])), interpolation=cv2.INTER_AREA if q.shape[1] > w else cv2.INTER_CUBIC); cv2.putText(q, f'{want[i]} ({i})', (10, 26), 0, .7, (0, 255, 255), 2, cv2.LINE_AA); L.append(q)
    i += 1
while len(L) % cols: L.append(np.zeros_like(L[0]))
cv2.imwrite(out, np.vstack([np.hstack(L[k:k + cols]) for k in range(0, len(L), cols)]), [1, 90]); print(i, fps)
