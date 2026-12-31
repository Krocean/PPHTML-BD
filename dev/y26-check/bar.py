#!/usr/bin/env python3
"""bar.py photo-of-the-editing-view : says "bar" when PowerPoint shows its yellow "This feature could not be started" over the slide, else "ok"."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); W, H = im.size; im = im.resize((1024, round(1024 * H / W)))
v = [im.getpixel((x, y)) for x, y in ((500, 240), (700, 260), (900, 300))]
print('bar' if all(r > 240 and g > 228 and 195 < b < 236 and r - b > 14 for r, g, b in v) else 'ok')
