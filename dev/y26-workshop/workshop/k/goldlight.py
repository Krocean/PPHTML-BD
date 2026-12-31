"""goldlight: 불씨 장면 c11-coin 의 '바닥에 든 빛' 이 밝은 장에서 까만 쐐기로 보이는 것을 고친다. 어두워지는 대신 비치며 사라지게(색은 금빛 그대로, 덮는 정도는 깊이 칸의 .03~.10 에 적는다: swarm.js 의 solid 가 그 사이를 반쯤 덮는 것으로 읽는다).
P k/goldlight.py look 0,120,140   -> look/v-gold.jpg (10월 판 위에 올려 본 전·후)   |   P k/goldlight.py write  -> 원본은 film/old/c11-coin 에 두고 바꾼다"""
import sys, os, glob, shutil, numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; D, OLD = Y + '/film/ember/c11-coin', Y + '/film/old/c11-coin'; W = 576
GOLD = np.array([255, 206, 128], np.float32)                       # r g b
inv = lambda a: .5 - np.sin(np.arcsin(1 - 2 * np.clip(a, 0, 1)) / 3)     # smoothstep 의 거꾸로
def code(a): return (.03 + .07 * inv(.30 + .45 * inv(a))) * 255
ZY = ([314, 320, 326, 332, 338, 344, 350, 356, 362, 368, 374, 380, 384], [107.5, 113.5, 119.5, 126, 131.5, 137.5, 143.5, 148, 153, 158, 163, 167.5, 171]); BOX = (985, 255, 510, 340)
def sky(shape):
    """그 자리의 하늘 빛(10월 판): 빛이 사라지는 끝은 하늘 빛이 된다. 그러면 비침의 층이 지지 않는다"""
    global _SKY
    try: return _SKY
    except NameError: pass
    p = cv2.imread(Y + '/film/p11.png'); p = p if p is not None else cv2.imread(Y + '/deck/media/p11.webp'); k = p.shape[1] / 1280; x, y, w, h = BOX; q = p[int((y - h / 2) * k):int((y + h / 2) * k), int((x - w / 2) * k):int((x + w / 2) * k)]
    _SKY = cv2.GaussianBlur(cv2.resize(q, (W, shape[0]), interpolation=cv2.INTER_AREA), (0, 0), 6)[..., ::-1].astype(np.float32); return _SKY
def fix(im):
    c, z = im[:, :W, ::-1].astype(np.float32), im[:, W:, 0].astype(np.float32); H = im.shape[0]; y = np.arange(H, dtype=np.float32)[:, None]; r, g, b = c[..., 0].copy(), c[..., 1].copy(), c[..., 2].copy()
    floor = np.abs(z - np.interp(y, *ZY)) < 3.6; hue = (np.abs(g - .797 * r) < 6) & (np.abs(b - .48 * r) < 8); m = (floor & hue & (y > 314)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) & (np.abs(z - np.interp(y, *ZY)) < 9).astype(np.uint8)
    if m.any():
        q = m > 0; I = cv2.GaussianBlur(r * m, (0, 0), 2.) / np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.), 1e-3) / 255; al = np.clip((I - .02) / .70, 0, 1) ** .9; al = al * al * (3 - 2 * al) * .5 + al * .5
        e = np.clip((H - 2 - y) / 40, 0, 1); al = al * np.where(m.sum(0)[None] > 0, e * e * (3 - 2 * e), 1); c[q] = (GOLD * al[..., None] + sky(im.shape) * (1 - al[..., None]))[q]; cov = np.clip(al / .22, 0, 1); z = np.where(q & (cov < .995), np.minimum(code(cov), z), z)
        near = cv2.blur(m.astype(np.float32), (5, 5)); rim = (cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0) & ~q & ((z < 8) | (np.abs(z - np.interp(y, *ZY)) < 16) & (np.abs(g - .797 * r) < 14) & (np.abs(b - .48 * r) < 16)); c[rim] = cv2.blur(np.where(q[..., None], c, 0), (5, 5))[rim] / np.maximum(near[rim], .04)[:, None]       # 가장자리 한두 줄이 검게 남지 않게
        z = np.where(rim & (z >= 8), code(np.clip(cv2.blur(np.where(q, cov, 0).astype(np.float32), (5, 5)) / np.maximum(near, .04), 0, 1) * .5), z)
    room = (z > 20) & (z < 112) & (r > g) & (g > b) & (np.abs(g - .77 * r) < 14); c[room] = 255 * (c[room] / 255) ** .72
    return np.hstack([np.clip(c, 0, 255).astype(np.uint8)[..., ::-1], np.repeat(np.clip(np.round(z), 0, 255).astype(np.uint8)[..., None], 3, 2)])
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def over(bg, im, box):
    """swarm.js 의 solid 를 흉내 낸다(cover 1)"""
    x, y, w, h = box; c, z = im[:, :W].astype(np.float32), im[:, W:, 0].astype(np.float32) / 255; m = cv2.blur(ss(z, .03, .10).astype(np.float32), (3, 3)); t = ss(m, .75, 1.)[..., None]; c = np.maximum(c, cv2.dilate(c * ss(z, .03, .10)[..., None].astype(np.float32), np.ones((3, 3), np.uint8))) * (1 - t) + c * t
    u = np.arange(z.shape[0])[:, None] / z.shape[0]; v = np.arange(W)[None] / W; a = (ss(m, .30, .75) * ss(np.minimum(v, 1 - v), 0, .05) * ss(np.minimum(u, 1 - u), 0, .035))[..., None]; s = bg.shape[1] / 1280; W2, H2 = int(w * s), int(h * s); X, T = int((x - w / 2) * s), int((y - h / 2) * s)
    c, a = cv2.resize(c * a, (W2, H2), interpolation=cv2.INTER_AREA), cv2.resize(a, (W2, H2), interpolation=cv2.INTER_AREA)[..., None]; o = bg.astype(np.float32).copy(); q = o[T:T + H2, X:X + W2]; o[T:T + H2, X:X + W2] = q * (1 - a) + c; return np.clip(o, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    src = OLD if os.path.isdir(OLD) else D
    if sys.argv[1] == 'look':
        bg = cv2.resize(cv2.imread(Y + '/deck/media/p11.webp'), (1920, 1080), interpolation=cv2.INTER_AREA); rows = []
        for k in sys.argv[2].split(','):
            im = cv2.imread(f'{src}/{int(k):04d}.png'); rows.append(np.hstack([over(bg, q, BOX)[60:720, 1060:1900] for q in (im, fix(im))]))
        cv2.imwrite(Y + '/look/v-gold.jpg', np.vstack(rows), [1, 90])
    else:
        if not os.path.isdir(OLD): shutil.copytree(D, OLD)
        for f in sorted(glob.glob(OLD + '/[0-9]*.png')): cv2.imwrite(D + '/' + os.path.basename(f), fix(cv2.imread(f)))
        print('바꿈', len(glob.glob(D + '/[0-9]*.png')))
