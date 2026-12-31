"""look.py : 귀 대신 눈. 스펙트로그램(20Hz~16kHz, 로그)과 파형을 그림으로.   look.py 이름 [이름 ...] [--hp] [--from 초 --to 초]
위에서부터: 왼+오른의 스펙트로그램, 왼쪽(위)·오른쪽(아래) 크기, 아래 숫자 = 초"""
import sys; from lib import *
from PIL import Image, ImageDraw
def spec(x, w=1500, h=420, fmin=30., fmax=16000., win=4096, top=None):
    m = x.mean(0) if x.ndim == 2 else x; hop = max(1, len(m) // w); n = 1 + max(0, (len(m) - 1) // hop); y = np.concatenate([np.zeros(win // 2), m, np.zeros(win)]); W = np.hanning(win); W2 = np.hanning(1024); f = np.geomspace(fmin, fmax, h); out = np.empty((h, n), np.float32)
    for i in range(n):
        a = y[i * hop:i * hop + win]; A = np.abs(sf.rfft(a * W)) / W.sum() * 2; b = a[win // 2 - 512:win // 2 + 512]; B = np.abs(sf.rfft(b * W2)) / W2.sum() * 2; lo = np.interp(f, np.arange(len(A)) * SR / win, A); hi = np.interp(f, np.arange(len(B)) * SR / 1024, B); k = smooth(math.log(700), math.log(2200), np.log(f)); out[:, i] = lo * (1 - k) + hi * k
    D = 20 * np.log10(out + 1e-7); return D[::-1], f
def colour(u):
    c = np.array([(4, 5, 14), (40, 18, 74), (120, 28, 90), (205, 62, 58), (246, 140, 40), (252, 216, 96), (255, 255, 235)], float); u = np.clip(u, 0, 1) * (len(c) - 1); i = np.minimum(u.astype(int), len(c) - 2); return (c[i] + (c[i + 1] - c[i]) * (u - i)[..., None]).astype(np.uint8)
def draw(x, title, h=420, wh=60, lo=-96., hi=-18., marks=()):
    D, f = spec(x, h=h); im = colour((D - lo) / (hi - lo)); w = im.shape[1]; hop = x.shape[1] / w; env = np.zeros((wh * 2 + 2, w, 3), np.uint8) + 12; a = (np.arange(w) * hop).astype(int)
    for c in (0, 1):
        q = np.maximum.reduceat(np.abs(x[c]), a); d = np.clip(1 + 20 * np.log10(q + 1e-6) / 60, 0, 1) * (wh - 4)
        yy = np.arange(wh)[:, None]; m = yy >= wh - d[None]; m = m if c == 0 else m[::-1]; env[(wh + 2) * c:(wh + 2) * c + wh][m] = (110, 190, 220) if c == 0 else (220, 160, 110)
    P = Image.fromarray(np.concatenate([im, env])); g = ImageDraw.Draw(P); n = x.shape[1] / SR
    for q in (50, 100, 200, 500, 1000, 2000, 5000, 10000): yv = h - 1 - np.searchsorted(f, q); g.line([(0, yv), (6, yv)], fill=(255, 255, 255)); g.text((9, yv - 6), str(q), fill=(210, 210, 210))
    st = 1 if n < 20 else 2 if n < 40 else 5
    for s in np.arange(0, n, st): X = int(s / n * w); g.line([(X, h - 5), (X, h + 3)], fill=(255, 255, 255)); g.text((X + 2, h - 14), f'{s:g}', fill=(255, 255, 255))
    for t, s in marks: X = int(t / n * w); g.line([(X, 0), (X, h)], fill=(90, 255, 160)); g.text((X + 2, 14), s, fill=(150, 255, 190))
    I, M = lufs(x); g.text((60, 2), f'{title}   {n:.2f}s   {I:.1f} LUFS   max {M:.1f}   peak {tp(x):.1f} dB', fill=(255, 255, 255)); return P
def stack(ps): w = max(p.width for p in ps); o = Image.new('RGB', (w, sum(p.height + 4 for p in ps))); y = 0; [o.paste(p, (0, sum(q.height + 4 for q in ps[:i]))) for i, p in enumerate(ps)]; return o
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d=None: float(a[a.index(k) + 1]) if k in a else d; t0, t1 = opt('--from', 0.), opt('--to'); hp = '--hp' in a; N = [v for i, v in enumerate(a) if not v.startswith('--') and not (i and a[i - 1] in ('--from', '--to'))]; ps = []
    for n in N: x = load(n); x = x[:, S(t0):S(t1) if t1 else None]; x = fx(x, ('hp', 200, .7), ('hp', 200, .7)) if hp else x; ps.append(draw(x, n + (' >200Hz' if hp else ''), h=420 if len(N) < 3 else 250, wh=60 if len(N) < 3 else 34))
    LOOK.mkdir(exist_ok=True); f = LOOK / ('_'.join(N)[:60] + ('-hp' if hp else '') + '.png'); stack(ps).save(f); print(f)
