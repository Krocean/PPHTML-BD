"""flick: 넘김 영화의 떨림을 잰다.  P k/flick.py film/t08.mp4 [열쇠 사이 장 수 4]   -> 숫자와 look/flick-<이름>.jpg
열쇠 그림과 사이 그림이 번갈아 또렷해졌다 흐려지면 '숨쉬기'로 보인다. 장마다 또렷함(라플라스)과 밝기를 재어 열쇠 주기의 물결 크기를 적는다. 밝기가 한 장에서 튀는 곳도 적는다."""
import sys, os, subprocess, numpy as np, cv2; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'
f = sys.argv[1]; per = float(sys.argv[2]) if len(sys.argv) > 2 else 4.; f = f if os.path.isabs(f) else f'{Y}/{f}'; c = cv2.VideoCapture(f); fps = c.get(5); S, B, G = [], [], []; prev = None; D = []
while True:
    ok, im = c.read()
    if not ok: break
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); S.append(float(np.sqrt(np.mean(cv2.Laplacian(g, cv2.CV_32F) ** 2)))); B.append(float(g.mean())); s = cv2.resize(g, (320, 180), interpolation=cv2.INTER_AREA); D.append(0. if prev is None else float(np.abs(s - prev).mean())); prev = s
S, B, D = map(np.array, (S, B, D)); n = len(S); k = np.arange(n)
def wave(x):
    """느린 흐름을 뺀 나머지에서 열쇠 주기의 물결이 차지하는 크기(평균에 대한 %)"""
    m = int(round(per * 2)) | 1; t = np.convolve(np.pad(x, m // 2, 'edge'), np.ones(m) / m, 'valid'); r = (x - t) / np.maximum(t, 1e-3); return float(2 * np.abs(np.mean(r * np.exp(-2j * np.pi * k / per))) * 100), r
w, r = wave(S); wb, rb = wave(B); jump = np.abs(np.diff(B, 2)); q = np.argsort(-jump)[:4] + 1
print(f'{os.path.basename(f)}: {n}장 {fps:.0f}fps  또렷함의 물결 {w:.1f}%  밝기의 물결 {wb:.2f}%  밝기가 가장 튀는 곳 ' + ', '.join(f'{i / fps:.2f}초({jump[i - 1]:.1f})' for i in q) + f'  장 사이 달라짐: 보통 {np.median(D[1:]):.1f}, 가장 큼 {D.max():.1f}({D.argmax() / fps:.2f}초)')
H = 90; im = np.zeros((H * 3, max(n * 5, 600), 3), np.uint8)
for j, (x, col) in enumerate(((S, (120, 220, 255)), (B, (255, 200, 120)), (D, (160, 255, 160)))):
    v = (x - x.min()) / max(np.ptp(x), 1e-6); p = np.stack([k * 5, (H * (j + 1) - 6 - v * (H - 14))], 1).astype(np.int32); cv2.polylines(im, [p], False, col, 1, cv2.LINE_AA)
cv2.imwrite(f'{Y}/look/flick-{os.path.basename(f)[:-4]}.jpg', im)
