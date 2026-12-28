"""sheet.py FROM TO : the photographs as sheets of 4 x 4 (in the order they were taken); full-*.jpg are kept whole."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
src, out = map(Path, sys.argv[1:])
names = [p for p in sorted(src.glob('*.jpg'), key=lambda p: p.stat().st_mtime) if p.name != 'look.jpg']
for p in [p for p in names if p.name.startswith('full-')]:
    im = Image.open(p).convert('RGB'); im.crop((0, 90, im.width, 680)).save(out / p.name, quality=42)
rest = [p for p in names if not p.name.startswith('full-')]
for k in range(0, len(rest), 16):
    part = rest[k:k + 16]; W, H = 480, 360; sheet = Image.new('RGB', (4 * W, (len(part) + 3) // 4 * (H + 14)), 'white'); draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(part):
        x, y = i % 4 * W, i // 4 * (H + 14); sheet.paste(Image.open(p).convert('RGB').resize((W - 4, H)), (x, y + 13)); draw.text((x + 3, y), p.stem, fill='black')
    sheet.save(out / f'sheet-{k // 16 + 1}.jpg', quality=48)
edge = src / 'edge.png'
if edge.exists():       # the four corners and the middle of the four sides of slide 1, enlarged; the slide fills (0, 96, 1024, 672)
    im = Image.open(edge).convert('RGB'); S = 14; out_ = Image.new('RGB', (8 * (S * 16 + 6), S * 16), 'gray')
    for i, (x, y) in enumerate([(0, 95), (1024 - S, 95), (0, 673 - S), (1024 - S, 673 - S), (0, 380), (1024 - S, 380), (500, 95), (500, 673 - S)]):
        out_.paste(im.crop((x, y, x + S, y + S)).resize((S * 16, S * 16), Image.NEAREST), (i * (S * 16 + 6), 0))
    out_.save(out / 'edge.png')
