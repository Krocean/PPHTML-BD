#!/usr/bin/env python3
"""아직 마지막 판이 없는 장에 look/ 의 가장 새 그림을 임시 판으로 넣는다(깊이는 평평하게). 마지막 판이 있는 장(film/pNN.png)은 건드리지 않는다.
  $Y/bl/bin/python drafts.py [장 번호 ...]      바뀐 장의 번호를 적어 준다"""
import sys, json, numpy as np, cv2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import media as M
Y = Path(__file__).resolve().parent.parent; OUT = Y / 'deck/media'; KNOWN = Path(__file__).parent / 'cache/drafts.json'
LOOK = {1: 'p01f p01-key-e', 2: 'p02-t', 3: 'p03-t', 4: 'p04-t', 5: 'p05-t', 6: 'p06', 7: 'p07', 8: 'p08-dev', 9: 'p09-dev', 10: 'p10-b', 11: 'p11-a', 12: 'p12-b p12-a', 13: 'p13-sea-a', 14: 'p13-lantern-b'}
def newest(names): f = [Y / f'look/{n}.jpg' for n in names.split() if (Y / f'look/{n}.jpg').exists()]; return max(f, key=lambda p: p.stat().st_mtime) if f else None
was = json.loads(KNOWN.read_text()) if KNOWN.exists() else {}; new = []
for n, names in LOOK.items():
    if len(sys.argv) > 1 and str(min(n, 13)) not in sys.argv[1:]: continue
    f = newest(names); done = (Y / f'film/p{n:02d}.png').exists() if n < 14 else (OUT / 'l13.mp4').exists() and (Y / 'film/p13-dark.png').exists()
    out = OUT / ('l13.mp4' if n == 14 else f'p{n:02d}.webp')
    if not f or done or not M.free(out) or was.get(str(n)) == [f.name, f.stat().st_mtime]: continue
    i = cv2.imread(str(f)); i = None if i is None or abs(i.shape[1] / i.shape[0] - 16 / 9) > .01 else i.astype(np.float32) / 255
    if i is None: print('딴 꼴이라 뺀다', f); continue
    if n < 14: M.plate(i, out, np.full((360, 640), .35, np.float32)); M.fake(out)
    else:  # 등: 한 장짜리 되풀이와 꺼진 등
        M.film(iter([cv2.resize(i, (1280, 720), interpolation=cv2.INTER_CUBIC)]), out, 60, 18); M.fake(out); g = i @ np.float32([.11, .59, .30]); M.plate(np.clip((i * .25 + g[..., None] * np.float32([.95, .8, .7]) * .75) * .2, 0, 1), OUT / 'p13-dark.webp'); M.fake(OUT / 'p13-dark.webp')
    was[str(n)] = [f.name, f.stat().st_mtime]; new.append(min(n, 13)); print(n, f.name)
KNOWN.write_text(json.dumps(was)); print('새로', sorted(set(new)))
