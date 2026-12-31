"""film.py 가 남긴 낱장(fr/)으로 모음 그림만 만든다: sheet.py <영화 파일> <낱장 폴더> <폭> <fps> [고를 초,...]"""
import sys, os, runpy; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets']
import film as FL, k26 as K, tween as T, numpy as np, cv2
f, D, W, fps = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); at = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
sys.argv = [f]; g = runpy.run_path(f, run_name='film'); N = round(g['DUR'] * fps); h = W * 9 // 16; LK = FL._looks(g); names = list(g['SHOTS']); first, last = min(names, key=lambda n: g['SHOTS'][n]['t'][0]), max(names, key=lambda n: g['SHOTS'][n]['t'][1]); ta, tb = g.get('LOOKT', (g['SHOTS'][last]['t'][0], g['SHOTS'][first]['t'][1])); C = []
for i in ([int(round(v * fps)) for v in at] if at else np.unique(np.linspace(0, N - 1, 20).round().astype(int))):
    t = i / fps; G = {}
    for n in names:
        q = f'{D}/fr/{n}-{i:05d}.npz'
        if os.path.exists(q): d = np.load(q); G[n] = dict(rgb=d['rgb'].astype(np.float32), a=d['a'].astype(np.float32) / 255)
    if 'mix' in g: L = g['mix'](t, G)
    else:
        L = np.zeros((h, W, 3), np.float32); left = np.ones((h, W, 1), np.float32)
        for n in names:
            if n in G: q = G[n]['a'][..., None]; L += G[n]['rgb'] * q * left; left = left * (1 - q)
    u = FL.ease(t, ta, tb, 2.) if tb > ta else float(t >= ta); lk = g['look'](t, LK) if 'look' in g else FL.blend(LK[first], LK[last], u); img = T.fxaa(K.finish(L.astype(np.float32), **lk)); b = (np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1]; c = cv2.resize(b, (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(c, f'{t:.2f}', (6, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); C.append(c)
n = 4 if not at else (2 if len(C) <= 4 else 3); C += [np.zeros_like(C[0])] * (-len(C) % n); o = f"{Y}/look/{os.path.splitext(os.path.basename(f))[0]}-sheet.jpg"; cv2.imwrite(o, np.concatenate([np.concatenate(C[q:q + n], 1) for q in range(0, len(C), n)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(o)
