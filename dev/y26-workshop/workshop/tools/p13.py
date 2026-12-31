#!/usr/bin/env python3
"""13장의 재료.  $Y/bl/bin/python p13.py months | panels [파일] | fake
  months   달마다의 동그라미를 판에서 잘라 등 칸의 그림 media/m01..m12.webp (220x750, 흰 종이 위의 원)을 만든다. 1월 = 2장 … 11월 = 12장. 12월은 산타의 붉은 옷자락과 눈(그린다).
           판이 바뀌면 다시 돌린다. 동그라미의 자리는 deck/src/pages.js 에서 읽는다.
  panels   film/l13-panels.json (장마다 {i, face, q: 귀퉁이 넷 [x, y] px}) 을 읽어 deck/src/pages/panels.js 로 옮긴다
  fake     진짜가 올 때까지 쓸 x13-turn, l13, x13-dawn, p13, p13-dark, t13 과 칸 자리"""
import sys, re, json, math, numpy as np, cv2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import media as M, fake as F
Y = Path(__file__).resolve().parent.parent; OUT = Y / 'deck/media'; JS = Y / 'deck/src/pages/panels.js'; LC = (392, 352, 186)
def circles(): s = (Y / 'deck/src/pages.js').read_text(); return {int(n): tuple(map(float, c.split(','))) for n, c in re.findall(r'page\((\d+), \{ circle: \[([^\]]+)\]', s)}
def december(w, h):
    """붉은 융단의 주름, 흰 털, 눈"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) / w; n = F.noise(h, w, 3, 5); f = F.noise(h, w, 40, 8); s = np.sin((x * 1.5 + y * .9 + n * .5) * 17) * .5 + .5; red = np.float32([.05, .03, .62]) * (.28 + .95 * s ** 1.6)[..., None] * (.82 + .36 * f)[..., None]
    e = y - (.96 - .42 * x + .06 * np.sin(x * 9) + .035 * (f - .5)); fur = np.clip((.17 - np.abs(e)) * 22, 0, 1) * np.clip(.72 + .55 * (f - .5) + 1.1 * (.12 - np.abs(e - .02)), 0, 1.1); im = red * (1 - np.clip(fur, 0, 1))[..., None] + np.float32([.96, .97, 1.])[None, None] * fur[..., None]
    r = np.random.default_rng(3)
    for _ in range(70): a, b, q = r.random() * w, r.random() * h, 1 + 3.6 * r.random() ** 3; cv2.circle(im, (int(a), int(b)), max(1, int(q)), (1, 1, 1), -1, cv2.LINE_AA)
    return np.clip(im, 0, 1)
WIDE = {8: 1.62}   # 8월(개기일식)은 빛무리까지 보이게 넓게 자른다: 해만 자르면 검은 접시다
def disc(m, n, k_=1.05):
    """the circle of a month out of its plate (January is page 2 ... November page 12), n x n px; December is the zero of page 1 that is a clock"""
    p = cv2.imread(str(OUT / f'p{m % 12 + 1:02d}.webp')).astype(np.float32) / 255; k = p.shape[1] / 1280; cx, cy, R = [v * k for v in circles()[m % 12 + 1]]; R *= WIDE.get(m, k_); s = n / 2 / R
    while s < .5: p = cv2.resize(p, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); cx, cy, R, s = cx / 2, cy / 2, R / 2, s * 2
    return cv2.warpAffine(p, np.float32([[s, 0, n / 2 - cx * s], [0, s, n / 2 - cy * s]]), (n, n), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def year(n=256):
    """p13-year.webp: the twelve circles of the year, 6 x 2, for the zeros of midnight"""
    D = [disc(m, n) for m in range(1, 13)]; im = np.concatenate([np.concatenate(D[:6], 1), np.concatenate(D[6:], 1)], 0); a = np.clip(im, 0, 1); a = a + (a - cv2.GaussianBlur(a, (0, 0), 1.0)) * .35; M.still(np.clip(a, 0, 1), OUT / 'p13-year.webp', 86) if hasattr(M, 'still') else cv2.imwrite(str(OUT / 'p13-year.webp'), (np.clip(a, 0, 1) * 255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86])
def months(w=220, h=750, r=101):
    """h/w = the shape of a leaf (105 x 360 px): the disc is round on the leaf that looks at us. Round it the paper takes on a little of its colour"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot(x - w / 2 + .5, y - h / 2 + .5); C = circles()
    for m in range(1, 13):
        if m == 12: q = disc(12, 4 * r)
        else:
            p = cv2.imread(str(OUT / f'p{m + 1:02d}.webp')).astype(np.float32) / 255; k = p.shape[1] / 1280; cx, cy, R = [v * k for v in C[m + 1]]; R *= WIDE.get(m, 1.05); q = cv2.warpAffine(p, np.float32([[2 * r / R, 0, 2 * r - cx * 2 * r / R], [0, 2 * r / R, 2 * r - cy * 2 * r / R]]), (4 * r, 4 * r), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        q = cv2.resize(q, (2 * r, 2 * r), interpolation=cv2.INTER_AREA); L = np.percentile(q.max(-1), 97); q = np.clip(q / max(.35, L) * .97, 0, 1) ** .86  # 종이 뒤의 빛으로 보는 그림이라 밝게
        t = q[d[h // 2 - r:h // 2 + r, w // 2 - r:w // 2 + r] < r].mean(0); t = t / t.max(); im = 1 - (1 - t[None, None]) * (.30 * np.exp(-np.maximum(d - r, 0) / 60))[..., None]; im = np.float32(im)
        big = np.ones((h, w, 3), np.float32); big[h // 2 - r:h // 2 + r, w // 2 - r:w // 2 + r] = q; a = np.clip(r - d, 0, 1.6)[..., None] / 1.6; im = big * a + im * (1 - a); im *= (1 - .55 * np.exp(-((d - r) / 1.7) ** 2))[..., None]; M.webp(np.clip(im, 0, 1), OUT / f'm{m:02d}.webp', 84)
    print('months', sum((OUT / f'm{m:02d}.webp').stat().st_size for m in range(1, 13)) // 1024, 'KB')
def panels(src):
    """칸 번호 i 는 66장 내내 같은 칸이다(0 = 첫 장의 정면, 1 = 그 오른쪽, 다음에 정면으로 온다). 안 보이는 칸은 null"""
    J = json.loads(Path(src).read_text()); F = J['px']; px = [[next((np.round(p['q'], 1).tolist() for p in f if p['i'] == i), None) for i in range(-2, 4)] for f in F]; assert all(f[2] and f[3] for f in px), len(F)
    x = [np.mean(f[2], 0)[0] for f in px]; assert x[-1] < x[0] and max(abs(np.diff(x))) < 8, '칸이 왼쪽으로 고르게 가지 않는다'
    JS.write_text('/* the corners of the leaves of the lantern that look at us, for every picture of l13 (tools/p13.py panels). px[picture][leaf][corner] = [x, y], null: not seen; leaf 2 is in front at picture 0, leaf 3 comes next */\nexport const PANELS = { flame: [392, 407], px: ' + json.dumps(px, separators=(',', ':')) + ' };\n'); print('panels', len(px), 'x', len(px[0]), JS.stat().st_size // 1024, 'KB')
def corners(a, N=12, H=1.62, R=1.):
    """가짜 등: 열두 모 기둥을 조금 위에서 본 그림의 귀퉁이 px. a = 돌아간 칸 수"""
    out = []
    for i in range(N):
        q = []
        for u, v in ((-.5, 1), (.5, 1), (.5, 0), (-.5, 0)): t = (i + u * .9 - a) * 2 * math.pi / N; X, Z, h = R * math.sin(t), R * math.cos(t), (v - .5) * H * .9; d = 5 - Z - .12 * h; q.append((LC[0] + LC[2] * 5 * X / d, LC[1] - LC[2] * 4.6 * (h - .16 * Z) / d))
        out.append((math.cos((i - a) * 2 * math.pi / N), q))
    return out
def lantern(a, lit=1., w=960, h=540):
    k = w / 1280; im = np.zeros((h, w, 3), np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32) / k; im[:] = np.float32([.055, .034, .022]) * (1.2 - .6 * y / 720)[..., None]; im += (np.exp(-np.hypot(x - LC[0], y - LC[1]) / 170) * .30 * lit)[..., None] * np.float32([.22, .55, 1.])
    for c, q in sorted(corners(a)):
        P = np.int32(np.float32(q) * k * 16); g = .35 + .65 * max(0, c) ** .6; col = np.float32([.60, .84, 1.]) * g * lit + np.float32([.10, .07, .05]) * (1 - lit) * g
        if c > -.05: cv2.fillConvexPoly(im, P, col.tolist(), cv2.LINE_AA, 4); cv2.polylines(im, [P], True, (.03, .05, .09), 3, cv2.LINE_AA, 4)
    return np.clip(im, 0, 1)
def star(w=960, h=540): im = np.zeros((h, w, 3), np.float32); cv2.circle(im, (w // 2, h // 2), 2, (.85, .95, 1), -1, cv2.LINE_AA); return im
def sea(u, w=960, h=540):
    k = w / 1280; y, x = np.mgrid[0:h, 0:w].astype(np.float32) / k; v = np.clip(y / 404, 0, 1)[..., None]; top, low = np.float32([.16, .07, .05]), np.float32([.30, .52, .96]); im = (top * (1 - v ** 1.5) + low * v ** 1.5) * (.12 + .88 * u); s = np.clip((y - 404) / 316, 0, 1)[..., None]; w2 = .5 + .5 * np.sin(y * .5 + 3 * np.sin(x * .02 + y * .1)); wa = (np.float32([.34, .40, .66]) * (1 - s) + np.float32([.13, .07, .06]) * s) * (.8 + .3 * w2)[..., None] * (.12 + .88 * u); im = np.where((y > 404)[..., None], wa, im)
    for cy, a in ((290 + 150 * (1 - u), 1.), (520, .75 * u)): m = np.clip(87 - np.hypot(x - 640 - (0 if cy < 404 else 1) * 4 * np.sin(y * .35), y - cy), 0, 1) * a * (y < 404 if cy < 404 or a == 1. else 1); im = im * (1 - m[..., None]) + np.float32([.16, .42, 1.]) * m[..., None]
    im *= (1 - .75 * np.exp(-((y - 404) / 1.6) ** 2) * (np.abs(x - 640) < 205))[..., None]; return np.clip(im, 0, 1)
def fake():
    big = lambda i: cv2.resize(i, (2560, 1440), interpolation=cv2.INTER_CUBIC); e = lambda u: u * u * (3 - 2 * u)
    M.safe.film((lantern(i / 66) for i in range(66)), OUT / 'l13.mp4', 30, 22); M.safe.plate(big(lantern(0, 0.)), OUT / 'p13-dark.webp'); M.safe.plate(big(sea(1.)), OUT / 'p13.webp', np.zeros((360, 640), np.float32) + .3)
    L = lantern(0); S = star(); y, x = np.mgrid[0:540, 0:960].astype(np.float32) / .75
    def turn(n=126):
        for i in range(n): u = i / (n - 1); z = 1 + 12 * (1 - e(min(1, u * 1.1))) ** 3; A = np.float32([[z, 0, (LC[0] + (640 - LC[0]) * (1 - e(u)) - LC[0] * z) * .75], [0, z, (LC[1] - LC[1] * z) * .75]]); yield np.clip(S * max(0, 1 - 6 * u) + cv2.warpAffine(L, A, (960, 540), borderMode=cv2.BORDER_REPLICATE) * min(1, u * 5), 0, 1)
    def dawn(n=252):
        for i in range(n):
            u = i / (n - 1); im = sea(e(max(0, u - .35) / .65)) * min(1, u * 6)
            if u < .7: X = -80 + 1040 * u; Yh = 392 - (max(0, u - .5) / .2) ** 1.5 * 100; im = im + (np.exp(-(((x - X) / 60) ** 2 + ((y - Yh) / 22) ** 2)))[..., None] * np.float32([.25, .6, 1.]) * (1 - max(0, u - .6) * 10)
            yield np.clip(im, 0, 1)
    M.safe.film(turn(), OUT / 'x13-turn.mp4', 30, 24); M.safe.film(dawn(), OUT / 'x13-dawn.mp4', 30, 24); a = cv2.resize(cv2.imread(str(OUT / 'p12.webp')).astype(np.float32) / 255, (1600, 900), interpolation=cv2.INTER_AREA); M.safe.film(F.film(a, cv2.resize(S, (1600, 900)), (850, 396, 200), (640, 360, 100), 72), OUT / 't13.mp4', 30, 23)
    t = Y / 'deck/.build/l13-panels.json'; t.write_text(json.dumps(dict(px=[[dict(i=j if j < 7 else j - 12, q=q) for j, (c, q) in enumerate(corners(i / 66)) if c > .05] for i in range(66)]))); panels(t)
if __name__ == '__main__':
    a = sys.argv[1:] or ['']
    if a[0] == 'months': months(); year()
    elif a[0] == 'year': year()
    elif a[0] == 'panels': panels(a[1] if len(a) > 1 else Y / 'film/l13-panels.json')
    elif a[0] == 'fake': fake(); months()
    else: raise SystemExit(__doc__)
