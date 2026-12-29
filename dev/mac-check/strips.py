"""strips.py PHOTO OUT NAME RATIO LEFT TOP : what is needed of a photograph of ruler.html: the rows and columns with its marks, untouched, and the numbers it says.
RATIO: width by height of the slide; LEFT, TOP: where the page begins on a slide of 1280 px."""
import sys
from pathlib import Path
from PIL import Image
photo, out, name = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
ratio, left, top = map(float, sys.argv[4:7])
im = Image.open(photo).convert('RGB'); W, H = im.size; sw = min(W, H * ratio); k = sw / 1280; x0, y0 = (W - sw) / 2, (H - sw / ratio) / 2
row = [im.crop((0, r, W, r + 3)) for r in (round(y0 + (top + at) * k) - 1 for at in (45, 80))]
col = [im.crop((c, 0, c + 3, H)).transpose(Image.Transpose.TRANSPOSE) for c in (round(x0 + (left + at) * k) - 1 for at in (45, 80))]
sheet = Image.new('RGB', (max(W, H), 12))
for i, strip in enumerate(row + col):
    sheet.paste(strip, (0, 3 * i))
sheet.save(out / f'{name}.png', optimize=True)
im.crop((round(x0 + left * k), round(y0 + (top + 100) * k), round(x0 + (left + 860) * k), round(y0 + (top + 520) * k))).resize((860, 420)).save(out / f'{name}.jpg', quality=40)
print(name, W, H)
