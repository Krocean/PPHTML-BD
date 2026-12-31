"""진짜 맥 사진(g-a-N.jpg: 6x5칸, 초당 10장)을 장마다 한 줄로 모은다.  P k/macrows.py <폴더> <a|b|c> out.jpg [칸 폭]"""
import sys, numpy as np; from PIL import Image, ImageDraw
d, s, out = sys.argv[1:4]; w = int(sys.argv[4]) if len(sys.argv) > 4 else 150; R = []; h = w * 9 // 16
for n in range(2, 14):
    g = Image.open(f'{d}/g-{s}-{n}.jpg').convert('RGB'); W, H = g.size; cw, ch = W / 6, H / 5; row = Image.new('RGB', (15 * w, h)); prev = None; same = 0; run = 0; best = 0
    for i in range(30):
        x, y = (i % 6) * cw, (i // 6) * ch; c = g.crop((int(x), int(y + ch * .125), int(x + cw), int(y + ch * .875))); a = np.asarray(c.resize((64, 36))).astype(int)
        if prev is not None: e = np.abs(a - prev).mean(); run = run + 1 if e < .6 else 0; best = max(best, run)
        prev = a
        if i % 2 == 0: row.paste(c.resize((w, h)), (i // 2 * w, 0))
    ImageDraw.Draw(row).text((3, 2), f'{s} {n}  longest same: {best}', fill=(255, 255, 0)); R.append(row)
im = Image.new('RGB', (15 * w, len(R) * h)); [im.paste(r, (0, i * h)) for i, r in enumerate(R)]; im.save(out, quality=88); print(im.size)
