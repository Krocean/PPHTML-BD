"""seen: 그리고 있는 영화의 열쇠 그림을 그 영화의 색으로 한 장에 모아 본다(그리기는 멈추지 않는다. 물보라·글씨 같은 덧그림은 빠진다).
    P k/seen.py scenes/t08/t08.py look/seen-t08.jpg [--shot in] [--every 2] [--from 0] [--to 999] [--cell 480] [--cols 4] [--dir 폴더]"""
import sys, os, glob, importlib.util, math
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y]
import numpy as np, cv2
av = sys.argv[1:]; opt = {}; pos = []
while av:
    x = av.pop(0)
    if x.startswith('--'): opt[x[2:]] = av.pop(0)
    else: pos.append(x)
src = os.path.join(Y, pos[0]); name = os.path.splitext(os.path.basename(src))[0]; out = os.path.join(Y, pos[1]); sys.argv = [src]; sys.path.insert(0, os.path.dirname(src))
sp = importlib.util.spec_from_file_location(name.replace('-', '_'), src); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); g = vars(M); import film as FL
K = FL.K; D = opt.get('dir') or next(iter(sorted(glob.glob(f'{Y}/film/{name}-1600-*-*'), key=os.path.getmtime, reverse=True)), f'{Y}/film/keep/{name}'); D = D if os.path.isabs(D) else os.path.join(Y, D)
LK = FL._looks(g); names = list(g['SHOTS']); first = min(names, key=lambda n: g['SHOTS'][n]['t'][0]); last = max(names, key=lambda n: g['SHOTS'][n]['t'][1]); ta, tb = g.get('LOOKT', (g['SHOTS'][last]['t'][0], g['SHOTS'][first]['t'][1])); C = []; cw = int(opt.get('cell', 480)); w = min(1600, max(640, cw))
for n in names:
    if 'shot' in opt and n not in opt['shot'].split(','): continue
    s = g['SHOTS'][n]; t0, t1 = s['t']; kr = s.get('key', 15); F = sorted(glob.glob(f'{D}/keys/{n}-????.npz'))
    for f in F:
        i = int(f[-8:-4])
        if i % int(opt.get('every', 1)) or not int(opt.get('from', 0)) <= i <= int(opt.get('to', 9999)): continue
        t = t0 + i / kr; z = np.load(f); a = cv2.resize(z['rgb'].astype(np.float32), (w, w * 9 // 16), interpolation=cv2.INTER_AREA); u = FL.ease(t, ta, tb, 2.) if tb > ta else float(t >= ta); lk = g['look'](t, LK) if 'look' in g else FL.blend(LK[first], LK[last], u)
        img = (np.clip(K.finish(a, **lk), 0, 1) * 255).round().astype(np.uint8)[..., ::-1]; c = cv2.resize(img, (cw, cw * 9 // 16), interpolation=cv2.INTER_AREA).copy(); cv2.putText(c, f'{n} {i}  {t:.2f}s', (6, 20), 0, .55, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(c, f'{n} {i}  {t:.2f}s', (6, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); C.append(c)
cols = int(opt.get('cols', 4)); assert C, f'열쇠가 없다 {D}'; C += [np.zeros_like(C[0])] * (-len(C) % cols); cv2.imwrite(out, np.concatenate([np.concatenate(C[q:q + cols], 1) for q in range(0, len(C), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, len(C), D)
