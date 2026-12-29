"""strips.py PHOTO OUT NAME WIDE LEFT TOP : what is needed of a photograph of ruler.html: the rows and columns with its marks, untouched, and the numbers it says.
WIDE: the width of the slide in px, its height is 720; LEFT, TOP: where the page begins on it."""
import sys
from pathlib import Path
from PIL import Image
photo, out, name = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
wide, left, top = map(float, sys.argv[4:7])
im = Image.open(photo).convert('RGB'); W, H = im.size; k = min(W / wide, H / 720); x0, y0 = (W - wide * k) / 2, (H - 720 * k) / 2
row = [im.crop((0, r, W, r + 3)) for r in (round(y0 + (top + at) * k) - 1 for at in (45, 80))]
col = [im.crop((c, 0, c + 3, H)).transpose(Image.Transpose.TRANSPOSE) for c in (round(x0 + (left + at) * k) - 1 for at in (45, 80))]
sheet = Image.new('RGB', (max(W, H), 12))
for i, strip in enumerate(row + col):
    sheet.paste(strip, (0, 3 * i))
sheet.save(out / f'{name}.png', optimize=True)
im.crop((round(x0 + left * k), round(y0 + (top + 100) * k), round(x0 + (left + 860) * k), round(y0 + (top + 520) * k))).resize((860, 420)).save(out / f'{name}.jpg', quality=40)
print(name, W, H)
