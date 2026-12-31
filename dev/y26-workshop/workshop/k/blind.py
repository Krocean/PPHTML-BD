"""blind: 그림자극만 오려 낸 시험지. 장마다 장면마다 8~10때를 찍어 빛 웅덩이만 오려 붙인다(글자는 가린다). look/blind/NN-k.jpg
    P k/blind.py [장 번호들]"""
import json, subprocess, sys, cv2, numpy as np
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; T = Y + '/tease/tools'; N = 9
E = json.loads(subprocess.run(['node', '-e', "import('../deck/src/ember.js').then(m=>console.log(JSON.stringify(m.EMBER)))"], cwd=T, capture_output=True, text=True).stdout)
BOX = {2: (332, 147, 432, 288), 3: (640, 292, 330, 220), 4: (300, 238, 480, 320), 5: (938, 272, 446, 297), 6: (300, 262, 500, 333), 7: (985, 262, 540, 360), 8: (1104, 285, 250, 375), 9: (640, 648, 1180, 148), 10: (215, 345, 340, 510), 11: (985, 255, 510, 340), 12: (262, 275, 470, 313), 13: (300, 330, 480, 320)}
FROM = {12: 2.6, 13: 2.0}
dur = lambda n: float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', f'{Y}/deck/media/t{n:02d}.mp4'], capture_output=True, text=True).stdout.strip().strip(','))
for n in ([int(a) for a in sys.argv[1:]] or range(2, 14)):
    C = [c for c in E[str(n)]['cuts'] if c[0] != 'lamb']; ts = []; D = dur(n)
    for name, at, ln, *_ in C: ts += [FROM.get(n, 1.0) + at + ln * (k + .5) / N for k in range(N)]
    out = f'{Y}/look/blind/full-{n:02d}.jpg'; r = subprocess.run(['timeout', '110', 'node', 'deck.mjs', 'shot', '../deck', f'{n - 1}>{n}@' + ','.join(f'{t + D:.2f}' for t in ts), out, '--cols', '3', '--cell', '960'], cwd=T, capture_output=True, text=True); print(n, r.stdout.splitlines()[-1:] , len(ts), r.stderr[-300:], flush=True)
    a = cv2.imread(out); w, h, g = 960, 540, 6; lab = (a.shape[0] + g) // (-(-len(ts) // 3)) - g - h; x, y, bw, bh = BOX[n]; x0, x1 = max(x - bw / 2 - 8, 0) * .75, min(x + bw / 2 + 8, 1280) * .75; y0, y1 = max(y - bh / 2 - 8, 0) * .75, min(y + bh / 2 + 8, 720) * .75
    cells = [a[(i // 3) * (h + lab + g) + lab + int(y0):(i // 3) * (h + lab + g) + lab + int(y1), (i % 3) * (w + g) + int(x0):(i % 3) * (w + g) + int(x1)] for i in range(len(ts))]
    for k, c in enumerate(C):
        L = cells[k * N:k * N + N]; cols = 1 if n == 9 else 5 if n in (8, 10) else 3; hh, ww = L[0].shape[:2]; s = min(1., 1500 / (cols * ww)); L = [cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for q in L]; hh, ww = L[0].shape[:2]
        S = np.full((-(-N // cols) * (hh + 6), cols * (ww + 6), 3), 40, np.uint8)
        for i, q in enumerate(L): S[(i // cols) * (hh + 6):(i // cols) * (hh + 6) + hh, (i % cols) * (ww + 6):(i % cols) * (ww + 6) + ww] = q
        cv2.imwrite(f'{Y}/look/blind/{n:02d}-{k + 1}.jpg', S, [1, 88])
