"""check.py : 재기.   seam -> mp3 를 풀어 엔진처럼 .6 ~ 12.6 초를 이어 붙이고 이음매를 잰다.   loud -> ffmpeg ebur128 로 모든 파일의 크기.   ear -> 작은 스피커(200Hz 아래가 없는)에서 남는 크기"""
from lib import *
import subprocess, json
MEDIA = Y / 'deck/media'
def dec(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).T.astype(float)
def rms(x): return 10 * math.log10(float((x * x).mean()) + 1e-12)
def kw(x): return fx(x, ('hs', 1681.97, .7072, 4.), ('hp', 38.135, .5003))
def seam():
    w = S(.2); print('     이음매 앞뒤 .2초의 차이(dB) | 같은 자리, 끝없이 흐르는 원본에서 | 둘의 차이 | 다른 마디 머리 다섯 곳의 차이 | 이음매의 튐(이웃한 표본 사이 최대 변화의 몇 배) | 10ms 크기의 최저(앞뒤 .2초) 이음매/원본')
    for n in range(1, 13):
        x = dec(MEDIA / f'b{n:02d}.mp3'); a, L = S(PRE), LOOP; y = x[:, a:a + L]; yy = np.concatenate([y, y, y], 1); z = np.concatenate([load(f'b{n:02d}')] * 3, 1); k1, k2 = kw(yy), kw(z); d = lambda q, c: rms(q[:, c:c + w]) - rms(q[:, c - w:c]); s = d(k1, L); o = d(k2, L)
        bars = [d(k1, L + i * BAR) for i in range(1, 6)]; st = np.abs(np.diff(yy[:, L - 2:L + 2], axis=1)).max(); loc = np.abs(np.diff(yy[:, L - 2000:L + 2000], axis=1)).max(); m = S(.01); lo = lambda q: min(rms(q[:, c:c + m]) for c in range(L - w, L + w - m, m // 2)); 
        # 이음매 앞뒤 창의 크기 자체가 원본과 얼마나 다른가
        e1 = rms(k1[:, L - w:L]) - rms(k2[:, L - w:L]); e2 = rms(k1[:, L:L + w]) - rms(k2[:, L:L + w]); whole = rms(k1) - rms(k2)
        print(f'b{n:02d}  {s:+6.2f} | {o:+6.2f} | {s - o:+5.2f} | {" ".join(f"{q:+5.1f}" for q in bars)} | {st / loc:4.2f} | {lo(yy):6.1f} / {lo(z):6.1f} | 앞 {e1 - whole:+.2f} 뒤 {e2 - whole:+.2f}')
def loud():
    import re
    for f in sorted(MEDIA.glob('*.mp3')):
        q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'ebur128=peak=true:metadata=1,ametadata=print:key=lavfi.r128.M:file=-', '-f', 'null', '-'], capture_output=True, text=True); M = [float(v) for v in re.findall(r'r128\.M=(-?[\d.]+)', q.stdout)]; I = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', q.stderr); P_ = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', q.stderr); d = re.search(r'Duration: 00:(\d+):([\d.]+)', q.stderr); print(f'{f.name:14s} {f.stat().st_size:7d}  {int(d[1]) * 60 + float(d[2]):6.2f}s  I {I[-1]:>6}  Mmax {max(M) if M else float("nan"):6.1f}  TP {P_[-1]:>6}')
def ear():
    for f in sorted(MEDIA.glob('*.mp3')):
        x = dec(f); h = fx(x, ('hp', 200, .7), ('hp', 200, .7), ('hp', 160, .7)); a, b = lufs(x), lufs(h); print(f'{f.name:14s} I {a[0]:6.1f} -> {b[0]:6.1f} ({b[0] - a[0]:+.1f})   M {a[1]:6.1f} -> {b[1]:6.1f} ({b[1] - a[1]:+.1f})')
if __name__ == '__main__':
    for k in sys.argv[1:]: {'seam': seam, 'loud': loud, 'ear': ear}[k]()
