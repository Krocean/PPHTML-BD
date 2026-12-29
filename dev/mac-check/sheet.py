"""sheet.py FROM TO : the photographs as sheets of 4 x 4 (in the order they were taken); full-*.jpg are kept whole."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
src, out = map(Path, sys.argv[1:])
names = [p for p in sorted(src.glob('*.jpg'), key=lambda p: p.stat().st_mtime) if p.name != 'look.jpg']
for p in [p for p in names if p.name.startswith(('full-', 'mid-'))]:
    im = Image.open(p).convert('RGB')
    if p.name.startswith('mid-'):
        im.resize((1280, im.height * 1280 // im.width), Image.LANCZOS).save(out / p.name, quality=58)
    else:
        (im.crop((0, 90, 1024, 680)) if im.width == 1024 else im).save(out / p.name, quality=30)
rest = [p for p in names if not p.name.startswith(('full-', 'mid-'))]
for k in range(0, len(rest), 16):
    part = rest[k:k + 16]; W, H = 480, 360; sheet = Image.new('RGB', (4 * W, (len(part) + 3) // 4 * (H + 14)), 'white'); draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(part):
        x, y = i % 4 * W, i // 4 * (H + 14); sheet.paste(Image.open(p).convert('RGB').resize((W - 4, H)), (x, y + 13)); draw.text((x + 3, y), p.stem, fill='black')
    sheet.save(out / f'sheet-{k // 16 + 1}.jpg', quality=48)
