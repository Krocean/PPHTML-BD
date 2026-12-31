"""진짜 맥 화면 녹화에서 멈춘 데 찾기: P k/stops.py <폴더> [쪽 …]  그림이 바뀌지 않은 시간이 .12초를 넘는 자리를, 새 쪽이 처음 보인 순간부터의 초로 적는다"""
import sys, cv2, numpy as np, subprocess, os
D = sys.argv[1]; P = [int(x) for x in sys.argv[2:]] or range(2, 14); r = []
for n in P:
    f = f'{D}/rec-{n}.mp4'
    if not os.path.exists(f): print(n, '없음'); continue
    t = np.array([float(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.replace(',', ' ').split()]); c = cv2.VideoCapture(f); prev = None; d = []
    while True:
        ok, i = c.read()
        if not ok: break
        i = i[96:672]; g = cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (512, 288), interpolation=cv2.INTER_AREA).astype(np.float32); d.append(0. if prev is None else float(np.percentile(np.abs(g - prev), 99.7))); prev = g
    m = min(len(t), len(d)); t, d = t[:m], np.array(d[:m]); big = np.array([0.] * m); c = cv2.VideoCapture(f); q = None
    for k in range(m):
        ok, i = c.read(); g = cv2.resize(cv2.cvtColor(i[96:672], cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32); big[k] = 0 if q is None else np.abs(g - q).mean(); q = g
    w = (t > .8) & (t < 4.2); a = int(np.argmax(np.where(w, big, 0))); mv = np.nonzero(d > 1.0)[0]; mv = mv[(mv >= a)]; s = []
    for x, y in zip(mv[:-1], mv[1:]):
        if t[y] - t[x] > .12: s.append(f'{t[y] - t[x]:.2f}초@{t[x] - t[a]:.2f}')
    n2 = int(((t[mv] - t[a]) < 3).sum()); r.append((n, max([t[y] - t[x] for x, y in zip(mv[:-1], mv[1:]) if t[x] - t[a] < 3] or [0]))); print(f'P{n}: 새 쪽 {t[a]:.2f}초에 | 3초 동안 바뀐 그림 {n2} | 멈춤 {" ".join(s) or "없음"}')
print('가장 긴 멈춤:', ' '.join(f'P{n} {x:.2f}' for n, x in r))
