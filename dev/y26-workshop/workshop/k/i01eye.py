"""여는 영화의 처음 1.7초: 눈동자에서 사방으로 뻗던 줄무늬 빛살을 매끈한 빛무리로 바꾼다(붉은 원에서 사방으로 뻗는 빛살은 욱일기로 읽힐 수 있다).
다시 그리지 않고 다 이은 그림에서 고친다: 눈동자 밖을 각도 쪽으로만 흐려 줄무늬를 지우고, 불티와 속눈썹처럼 작은 것은 그대로 둔다.
    P k/i01eye.py <그림 폴더 f_%04d.png> <나갈 폴더> [a b]      자리는 scenes/i01/where-0.npz (k/where.sh)"""
import sys, os; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'
import numpy as np, cv2
cv2.setNumThreads(1); EYE = np.load(f'{Y}/scenes/i01/where-0.npz')['eye']; RW = .0664; END = 88
st = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1))
def fix(I, i):
    """I: 0..1 (h, w, 3)"""
    T = i / 60; on = float(st(T, .32, .56) * (1 - st(T, 1.27, 1.43)))
    if on <= 0: return I
    h, w = I.shape[:2]; k = w / 1280; x, y, s, _ = EYE[i]; x, y, R = x * k, y * k, s * RW * k; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = xx + .5 - x, yy + .5 - y; r = np.hypot(dx, dy) / R
    big = np.array([cv2.medianBlur((np.clip(I[..., c], 0, 1) * 255).astype(np.uint8), 15) for c in range(3)]).transpose(1, 2, 0).astype(np.float32) / 255          # 불티를 뺀 바탕
    n = 720; m = int(np.ceil(np.hypot(max(x, w - x), max(y, h - y)))); th = np.arange(n, dtype=np.float32)[:, None] * 2 * np.pi / n; q = np.arange(m, dtype=np.float32)[None]
    P = cv2.remap(big, (x + q * np.cos(th) - .5).astype(np.float32), (y + q * np.sin(th) - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    pad = 240; dark = 1 - st(P.max(2), .34, .52)[..., None] * st(q / R, 1.25, 1.5)[..., None]          # 불길은 빼고 어둠과 빛무리만 고른다
    g = lambda A: cv2.GaussianBlur(np.concatenate([A[-pad:], A, A[:pad]]), (0, 0), sigmaX=2.5, sigmaY=SG * n / 360)[pad:-pad]
    W = g(P * dark) / np.maximum(g(np.repeat(dark, 3, 2)), .02)
    W = np.concatenate([W, W[:1]]); a = (np.arctan2(dy, dx) % (2 * np.pi)) * n / 2 / np.pi; S = cv2.remap(W, (r * R).astype(np.float32), a.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    small = I - big; lum = small.max(2); keep = st(lum, .05, .14)[..., None]; e = st(r, 1.02, 1.34)[..., None] * on
    fire = st(big.max(2), .34, .52) * st(r, 1.25, 1.5); e = e * (1 - fire[..., None])
    out = S + small * keep; return I * (1 - e) + out * e
SG = 34.
if __name__ == '__main__':
    src, dst = sys.argv[1:3]; a, b = (int(q) for q in sys.argv[3:5]) if len(sys.argv) > 4 else (0, END); os.makedirs(dst, exist_ok=True); g = np.random.default_rng(3)
    for i in range(a, b):
        I = cv2.imread(f'{src}/f_{i:04d}.png').astype(np.float32) / 255; O = fix(I, i); cv2.imwrite(f'{dst}/f_{i:04d}.png', np.clip(O * 255 + g.random(O.shape[:2] + (1,)) * 1.6 - .8 + .5, 0, 255).astype(np.uint8))
