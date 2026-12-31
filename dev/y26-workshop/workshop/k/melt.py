"""melt: 말이 해가 되는 0.4초(x13-dawn 의 6.1~6.5초)를 다시 겹친다. 열쇠 그림이 1초에 열이라 말이 한 장 만에 사라졌다: 말 없는 바다의 열쇠 셋을 더 그리고,
해가 커지며 말을 안에서부터 삼키고 꼬리와 다리는 해 쪽으로 빨려 들게 한다(물에 비친 것도 거울처럼).
    P k/melt.py [--try]      먼저 film/keep/x13-dawn-1600-8-60/keys 가 있어야 한다. 원본은 film/raw/x13-dawn.mp4 에 남는다. --try: look/melt.jpg 만"""
import glob, os, subprocess, sys
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p13', Y + '/scenes/p01', Y + '/scenes/x13']
import numpy as np, cv2
KEYS, D, F, N = Y + '/film/keep/x13-dawn-1600-8-60/keys', Y + '/film/melt', 60, 504; A, B = 364, 408                     # 다시 겹치는 장들
C, H, R0 = (800., 362.5), 505., 107.5                                                                                 # 해의 가운데, 수평선, 해의 마지막 반지름(px, 1600 폭)
def run(*a, **e): subprocess.run([sys.executable, Y + '/scenes/x13/x13-dawn.py', '--final', '--spp', '8', '--shot', 'a', *a], check=True, env={**os.environ, **e, 'NUMBA_NUM_THREADS': '3', 'OMP_NUM_THREADS': '1'}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def make():
    for w in ('with', 'bare'):
        d = f'{D}/{w}'; [os.makedirs(d + q, exist_ok=True) for q in ('/keys', '/fr')]
        for f in glob.glob(KEYS + '/*.npz'):
            q = f"{d}/keys/{os.path.basename(f)}"
            if not os.path.exists(q) and not (w == 'bare' and int(f[-8:-4]) in (60, 61, 62, 63)): os.link(f, q)
        for i in range(N):
            f = f'{d}/fr/a-{i:05d}.npz'
            if not A - 1 <= i <= (378 if w == 'with' else B + 1) and not os.path.exists(f): open(f, 'w').close()                       # 빈 것: 잇지 않는다
        if len(glob.glob(d + '/keys/*.npz')) < 85: run('--stage', 'keys', '--dir', d, BARE='1')
        run('--stage', 'fr', '--dir', d, **({'BARE': '1'} if w == 'bare' else {}))
ease = lambda t, a, b, p=2.: (lambda u: u ** p / (u ** p + (1 - u) ** p))(min(max((t - a) / (b - a), 0.), 1.))
load = lambda w, i: np.load(f'{D}/{w}/fr/a-{i:05d}.npz')['rgb'].astype(np.float32)
def horse(j, S):
    """j 번째 장의 말: (말이 그려진 바다, 말 없는 바다, 말이 있는 자리 0..1). 말의 둘레 밖(튄 부스러기, 불티의 고리)은 뺀다"""
    if j not in S:
        S.clear() if len(S) > 3 else None; w, b = load('with', j), load('bare', j); h, W = w.shape[:2]; y, x = np.mgrid[0:h, 0:W].astype(np.float32); soft = lambda v, a, z, e: np.clip((v - a) / e + .5, 0, 1) * np.clip((z - v) / e + .5, 0, 1)
        S[j] = w, b, soft(x, 622, 934, 14) * np.maximum(soft(y, 292, np.where(x < 770, 430, 400), 12), soft(y, 574, 772, 10))
    return S[j]
def frame(i, S={}, G={}):
    """i 번째 장(선형 rgb). 말은 가장 높은 데서 멎어 있으므로 6.3초(377번째 장)의 말을 그 뒤에도 쓴다"""
    t = i / F; bg = load('bare', i); w, b, box = horse(min(i, 377), S); h, W = bg.shape[:2]; y, x = np.mgrid[0:h, 0:W].astype(np.float32); d = (w - b) * box[..., None]; al = np.clip(np.abs(d).max(2) / .10, 0, 1); hard = w * al[..., None]
    s = 1 - .46 * ease(t, 6.20, 6.68, 1.7); up = y < H; cy = np.where(up, C[1], 2 * H - C[1] + 14).astype(np.float32); X, Q = (C[0] + (x - C[0]) / s).astype(np.float32), (cy + (y - cy) / s).astype(np.float32); ok = (np.where(up, Q < H, Q > H)).astype(np.float32)      # 해 쪽으로 줄어든다(물속의 것은 거울처럼)
    pull = lambda a: cv2.remap(a, X, Q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); d, al, hard = pull(d) * ok[..., None], pull(al) * ok, pull(hard) * ok[..., None]
    if 'n' not in G: r = np.random.default_rng(3); G['n'] = sum(cv2.resize(r.random((h // q, W // q), np.float32), (W, h), interpolation=cv2.INTER_CUBIC) * k for q, k in ((26, .5), (11, .3), (5, .2)))
    r = np.hypot(x - C[0], (y - cy) * np.where(up, 1., .92)); front = 205. * ease(t, 6.10, 6.70, 1.45); keep = np.clip((r - front + (G['n'] - .5) * 64) / 36. + .5, 0, 1) * (1 - ease(t, 6.40, 6.70, 1.6)); v = min(max((i - 369) / 8., 0.), 1.); k3 = keep[..., None]
    m = (bg + d * k3) * (1 - v) + (bg * (1 - al[..., None] * k3) + hard * k3) * v; edge = np.clip(1 - np.abs(r - front) / 26, 0, 1) * al * np.clip(hard.max(2), 0, 3) * (1 - ease(t, 6.46, 6.68)); return np.maximum(m, 0) + (edge * np.where(up, .5, .2))[..., None] * np.array([1., .42, .12], np.float32)
def main():
    import film as FL, k26 as K, tween as T, importlib
    g = {}; m = importlib.import_module('sea'); lk = {**dict(ev=0., bloom=.1, thresh=1., bsize=1., vignette=.25, power=1.18, sat=1.22, slope=(1., 1., 1.), sharpen=0.), **getattr(m, 'LOOK', {})}
    make(); W, h = 1600, 900; P = {}
    for i in range(A, B + 1):
        img = T.fxaa(K.finish(frame(i).astype(np.float32), **lk)); P[i] = (np.clip(img, 0, 1) * 255 + np.random.default_rng(i % 7).random((h, W, 1)) - .5).round().clip(0, 255).astype(np.uint8)[..., ::-1]
    raw, new = Y + '/film/raw/x13-dawn.mp4', Y + '/film/x13-dawn.mp4'; os.makedirs(Y + '/film/raw', exist_ok=True)
    if not os.path.exists(raw): os.link(new, raw)
    v = cv2.VideoCapture(raw); O = [v.read()[1] for _ in range(N)]; print('이어지는 곳의 차이', *(f'{i}:{np.abs(O[i].astype(int) - P[i]).mean():.2f}' for i in (A, A + 1, A + 2, B - 2, B - 1, B)))
    crop = lambda p, i: cv2.putText(p[220:800, 560:1040].copy(), str(i), (6, 22), 0, .7, (255, 255, 255), 2, cv2.LINE_AA); I = [366, 370, 373, 375, 377, 378, 379, 380, 382, 384, 386, 388, 390, 393, 396, 400]; cv2.imwrite(Y + '/look/melt.jpg', np.vstack([np.hstack([crop(P[i], i) for i in I[k:k + 8]]) for k in range(0, 16, 8)]), [1, 92])
    if '--try' in sys.argv: return
    q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{h}', '-r', '60', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '15', '-bf', '0', '-refs', '2', '-g', '9999', '-keyint_min', '9999', '-sc_threshold', '0', '-x264-params', 'aq-mode=3:aq-strength=0.9:deblock=-1,-1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', new + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(N): q.stdin.write(np.ascontiguousarray(P.get(i, O[i])).tobytes())
    q.stdin.close(); q.wait(); os.replace(new + '.tmp.mp4', new); print('다시 겹쳤다', os.path.getsize(new))
if __name__ == '__main__': main()
