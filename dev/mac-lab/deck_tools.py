"""Small helpers for powerpoint.sh (kept out of the shell script: macOS bash 3.2
mis-parses quotes inside a here-document within $( ))."""
import re
import struct
import sys
import zipfile


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    return struct.unpack('>II', head[16:24])


def button_point(deck, screenshot, target, on='1'):
    """Screen point of the native button on slide <on> that jumps to slide <target>,
    for a slide show that fills the screen keeping the slide's aspect ratio."""
    w, h = png_size(screenshot)
    with zipfile.ZipFile(deck) as z:
        pres = z.read('ppt/presentation.xml').decode()
        slide = z.read(f'ppt/slides/slide{on}.xml').decode()
    cx, cy = map(int, re.search(r'sldSz cx="(\d+)" cy="(\d+)"', pres).groups())
    shapes = re.findall(r'name="Go to slide (\d+)".*?<a:off x="(\d+)" y="(\d+)"\s*/>\s*<a:ext cx="(\d+)" cy="(\d+)"',
                        slide, re.S)
    x, y, sw, sh = map(int, next(s for s in shapes if s[0] == target)[1:])
    scale = min(w / cx, h / cy)
    left, top = (w - cx * scale) / 2, (h - cy * scale) / 2
    # GitHub's macOS runners have a 1024 x 768 non-Retina screen: pixels are points. The right part of the
    # button: the slide show's own tool bar (back, pen, zoom, menu, next) covers the bottom-left corner.
    return f'{round(left + (x + sw * 0.85) * scale)},{round(top + (y + sh / 2) * scale)}'


def frame(deck, screenshot, slide):
    """Screen rectangle 'left top width height' of the htmlArea of slide <slide> in a full-screen show."""
    w, h = png_size(screenshot)
    with zipfile.ZipFile(deck) as z:
        pres = z.read('ppt/presentation.xml').decode()
        xml = z.read(f'ppt/slides/slide{slide}.xml').decode()
    cx, cy = map(int, re.search(r'sldSz cx="(\d+)" cy="(\d+)"', pres).groups())
    area = re.search(r'name="htmlArea".*?<a:off x="(\d+)" y="(\d+)"\s*/>\s*<a:ext cx="(\d+)" cy="(\d+)"', xml, re.S)
    x, y, aw, ah = map(int, area.groups())
    scale = min(w / cx, h / cy)
    left, top = (w - cx * scale) / 2, (h - cy * scale) / 2
    return f'{round(left + x * scale)} {round(top + y * scale)} {round(aw * scale)} {round(ah * scale)}'


def as_slideshow(deck, out):
    """Copy a .pptm as a .ppsm, which PowerPoint opens straight into the slide show."""
    with zipfile.ZipFile(deck) as src, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item)
            if item.filename == '[Content_Types].xml':
                data = data.replace(b'presentation.macroEnabled.main+xml', b'slideshow.macroEnabled.main+xml')
            dst.writestr(item, data)


if __name__ == '__main__':
    command, *args = sys.argv[1:]
    if command == 'size':
        print(*png_size(args[0]))
    elif command == 'button':
        print(button_point(*args))
    elif command == 'frame':
        print(frame(*args))
    elif command == 'ppsm':
        as_slideshow(*args)
    elif command == 'slides':
        with zipfile.ZipFile(args[0]) as z:
            print(len(re.findall(r'<p:sldId\b', z.read('ppt/presentation.xml').decode())))
