#!/usr/bin/env python3
"""가짜 재료. 진짜 그림이 올 때까지 쓴다:  $Y/bl/bin/python fake.py [2 3 ...]
$Y/look/pNN.jpg 가 있으면 그것을 키워 쓰고, 없으면 동그라미 하나가 있는 어두운 그림을 그린다.
넘김 영화는 앞 장의 동그라미가 커지며 다음 그림이 나오는 1600x900 60fps. 만든 파일 이름은 진짜와 같다(media.py 참고)."""
import sys, os, math, numpy as np, cv2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import media as M
Y = Path(__file__).resolve().parent.parent; OUT = Y / 'deck/media'
C = {1: (640, 340, 250), 2: (905, 372, 268), 3: (640, 352, 292), 4: (850, 296, 262), 5: (430, 350, 316), 6: (860, 352, 284), 7: (396, 392, 272), 8: (640, 318, 218), 9: (806, 262, 150), 10: (812, 366, 258), 11: (468, 322, 232), 12: (842, 372, 228), 13: (640, 330, 175)}
COL = {1: ((8, 6, 5), (230, 140, 60)), 2: ((14, 9, 7), (120, 72, 40)), 3: ((5, 9, 20), (150, 190, 235)), 4: ((10, 5, 8), (190, 60, 38)), 5: ((3, 4, 8), (190, 190, 185)), 6: ((22, 13, 10), (215, 160, 70)), 7: ((5, 14, 8), (225, 225, 220)), 8: ((20, 14, 8), (250, 205, 120)), 9: ((8, 11, 26), (225, 230, 245)), 10: ((7, 9, 20), (240, 170, 80)), 11: ((58, 118, 190), (235, 232, 225)), 12: ((222, 214, 196), (30, 28, 30)), 13: ((4, 4, 8), (245, 170, 90))}
def noise(h, w, s, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for k in range(5): n = max(2, int(s * 2 ** k)); o += cv2.resize(r.random((max(2, n * h // w), n), np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / 2 ** k
    return (o - o.min()) / (o.max() - o.min())
def draw(n, w, h, t=0.):
    """뼈대만 있는 그림 한 장과 깊이. t 0..1: 되풀이의 자리"""
    k = w / 1280; cx, cy, r = [v * k for v in C[n]]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); bg, fg = [np.array(c, np.float32)[::-1] / 255 for c in COL[n]]
    d = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); g = noise(h, w, 5, n); f = noise(h, w, 26, n + 50); th = r * .16; q = (d - (r - th / 2)) / (th / 2)
    im = bg * (.75 + .5 * g[..., None]) * (1.25 - .7 * (y / h))[..., None]; floor = np.clip((y / h - .84) * 9, 0, 1); im = im * (1 - floor[..., None]) + (bg * .6 + fg * .10 * (.4 + f[..., None])) * floor[..., None]
    im += (fg * .5)[None, None] * (np.exp(-np.maximum(d - r, 0) / (r * .55)) * .5)[..., None]
    up = np.sqrt(np.clip(1 - q * q, 0, 1)); L = np.clip(.22 + .9 * np.clip(np.cos(a - (-.9 + 2 * math.pi * t)) * .55 + q * .28 * np.cos(a + .9) + up * .35, 0, 1), 0, 1.3) * (.72 + .5 * f); m = np.clip((1 - np.abs(q)) * th / 2 / k, 0, 1)[..., None]
    im = im * (1 - m) + fg * L[..., None] * m; z = .25 + .3 * floor * (y / h) + m[..., 0] * (.45 + .1 * up); return np.clip(im, 0, 1), np.clip(z, 0, 1)
def plate(n, w=2560, h=1440):
    f = Y / f'look/p{n:02d}.jpg'
    if n == 1 and not f.exists(): f = Y / 'look/p01-0.25.jpg'
    if f.exists(): i = cv2.imread(str(f)).astype(np.float32) / 255; i = cv2.resize(i, (w, h), interpolation=cv2.INTER_CUBIC); return np.clip(i, 0, 1), draw(n, 640, 360)[1]
    i, _ = draw(n, w, h); return i, draw(n, 640, 360)[1]
def film(a, b, ca, cb, n=108, w=1600, h=900):
    """a -> b: 동그라미 하나가 커지며 다음 그림이 나온다"""
    A, B = [cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA) for x in (a, b)]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); k = w / 1280; s = lambda u: u * u * (3 - 2 * u)
    for i in range(n):
        u = i / (n - 1); e = s(u); c = [(ca[j] * (1 - e) + cb[j] * e) * k for j in range(2)]; R = (e ** 1.6) * 1500 * k if i else -99; d = np.hypot(x - c[0], y - c[1]); m = np.clip((R - d) / 6 + .5, 0, 1)[..., None]
        za, zb = 1 + .55 * e, 1.35 - .35 * s(min(1, u * 1.05)); W = lambda I, z, q: cv2.warpAffine(I, np.float32([[z, 0, q[0] * k * (1 - z)], [0, z, q[1] * k * (1 - z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        rim = np.exp(-((d - R) / 5) ** 2)[..., None] * np.float32([.35, .65, 1.]) * math.sin(math.pi * u); yield np.clip(W(A, za, ca) * (1 - m) + W(B, zb, cb) * m + rim, 0, 1)
def extra():
    """산타, 13장의 다른 영화, 그림 한 부분의 되풀이, 소리: 시험이 끝나면 media/ 에서 뺀다"""
    import subprocess; w, h, n = 960, 540, 48; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    def santa():
        for i in range(n):
            u = i / (n - 1); cx = -200 + 1360 * u; cy = 300 - 60 * math.sin(math.pi * u); m = np.clip(1.4 - np.hypot((x - cx) / 130, (y - cy) / 170), 0, 1); m = np.maximum(m, np.clip(1 - np.hypot((x - cx + 90) / 200, (y - cy + 60) / 40), 0, 1)); c = np.zeros((h, w, 3), np.float32); c[:] = (.10, .08, .75); c[y < cy - 110] = (.9, .92, .95); yield np.concatenate([c * np.maximum(m, .02)[..., None] ** .2, np.repeat(m[..., None], 3, 2)], 1)
    M.safe.film(santa(), OUT / 'santa.mp4', 60, 24)
    def sea(n=240):
        for i in range(n): u = i / n; b = np.zeros((900, 1600, 3), np.float32); v = np.linspace(0, 1, 900, dtype=np.float32)[:, None]; b[:] = (.10 + .2 * u, .05 + .25 * u, .06 + .5 * u); b *= (1.1 - .7 * v)[..., None]; cv2.circle(b, (800, int(700 - 330 * u)), 110, (.45, .75, 1.), -1, cv2.LINE_AA); yield np.clip(b, 0, 1)
    M.safe.film(sea(), OUT / 'x13-sea.mp4', 60, 23)
    def fire(n=60):
        for i in range(n): X = cv2.resize(np.roll(noise(256, 128, 6, 3), -int(256 * i / n), 0), (320, 640)); q = np.exp(-((np.mgrid[0:640, 0:320][1] - 160) / 50.) ** 2).astype(np.float32); yield np.clip((X * q * 1.6)[..., None] * np.float32([.25, .6, 1.]), 0, 1)
    M.safe.film(fire(), OUT / 'c11-fire.mp4', 30, 23)
    a = lambda f, out: M.free(OUT / out) and subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f, '-ac', '2', '-b:a', '96k', str(OUT / out)], check=True)
    a('anoisesrc=d=6:c=brown:a=.12', 'b01.mp3'); a('sine=f=110:d=6,volume=.2', 'b02.mp3'); a('sine=f=164:d=6,volume=.2', 'b03.mp3'); a('anoisesrc=d=1.8:c=pink:a=.3,afade=t=in:d=.9,afade=t=out:st=.9:d=.9', 'w02.mp3'); a('sine=f=98:d=5,afade=t=out:d=5', 's13-bell.mp3')
if __name__ == '__main__':
    if sys.argv[1:] == ['extra']: extra(); raise SystemExit
    if sys.argv[1:] == ['t01']:  # 여는 영화의 대역: 칠흑 0.12초, 불씨, 1장이 열린다
        p = cv2.resize(cv2.imread(str(OUT / 'p01.webp')).astype(np.float32) / 255, (960, 540), interpolation=cv2.INTER_AREA); f = film(np.zeros_like(p), p, (400, 330, 20), (524, 392, 132), 316, 960, 540) if film.__code__.co_argcount > 5 else film(np.zeros_like(p), p, (400, 330, 20), (524, 392, 132), 316)
        M.safe.film((x for g in ([np.zeros_like(p)] * 8, f) for x in g), OUT / 't01.mp4', 60, 24); raise SystemExit
    N = [int(a) for a in sys.argv[1:]] or list(range(1, 14)); OUT.mkdir(parents=True, exist_ok=True)
    for n in N:
        p, z = plate(n); M.safe.plate(p, OUT / f'p{n:02d}.webp', z); print('plate', n, flush=True)
        if n > 1: M.safe.film(film(plate(n - 1, 1600, 900)[0], cv2.resize(p, (1600, 900), interpolation=cv2.INTER_AREA), C[n - 1], C[n]), OUT / f't{n:02d}.mp4', 60); print('film', n, flush=True)
        if n in (1, 6, 10):
            T, fps, (w, h) = {1: 5, 6: 6, 10: 4}[n], 30, (1920, 1080); base = cv2.resize(p, (w, h)); y, x = np.mgrid[0:h, 0:w].astype(np.float32); k = w / 1280; a = np.arctan2(y - C[n][1] * k, x - C[n][0] * k); d = np.hypot(y - C[n][1] * k, x - C[n][0] * k); g = np.exp(-((d - C[n][2] * k) / (60 * k)) ** 2)
            M.safe.film((np.clip(base * (1 + .8 * (g * (np.maximum(0, np.cos(a + math.pi / 2 - 2 * math.pi * i / (T * fps))) ** 6 - np.maximum(0, np.cos(a + math.pi / 2)) ** 6))[..., None]), 0, 1) for i in range(T * fps)), OUT / f'l{n:02d}.mp4', fps); print('loop', n, flush=True)
