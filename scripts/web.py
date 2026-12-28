"""A deck as one HTML file for browsers: no PowerPoint, no macros, no internet. The pages run in place, every other slide is a picture."""

import re
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

from deck import ASSETS, PT
from page_prep import b64, js


def natural(path):
    return [int(t) if t.isdigit() else t.casefold() for t in re.split(r'(\d+)', Path(path).name)]


def pictures(deck, folder=None):
    """The slides as PowerPoint draws them: {number: data URI}. folder: where a person has exported them to (File > Export);
    without one PowerPoint for Windows does it, and where that is not at hand there are none."""
    if folder:
        found = sorted((p for p in Path(folder).iterdir() if p.suffix.lower() in ('.png', '.jpg', '.jpeg')), key=natural)
        return {n: f'data:image/{"png" if p.suffix.lower() == ".png" else "jpeg"};base64,{b64(p.read_bytes())}' for n, p in enumerate(found, 1)}
    if sys.platform != 'win32':
        return {}
    with tempfile.TemporaryDirectory(prefix='ppt-html-') as folder:
        run = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(Path(__file__).with_name('slides.ps1')), '-Deck', str(deck), '-OutDir', folder],
                             capture_output=True, text=True, encoding='utf-8', errors='replace')
        if run.returncode or not any(Path(folder).iterdir()):
            raise ValueError('PowerPoint did not hand over the slides: ' + (run.stdout + run.stderr).strip()[-600:])
        return pictures(deck, folder)


def write(out, deck, about, pages, shots):
    """pages: [Page]; shots: what pictures() gives. Returns the numbers of the slides that had to be left out."""
    k, slides, left, full, pages = 96 / 72, [], [], (0, 0, deck.width / PT, deck.height / PT), {page.slide: page for page in pages}
    for n in range(1, len(deck.slides) + 1):
        page, shot = pages.get(n), shots.get(n)
        if not page and not shot:
            left.append(n)
            continue
        slide = {'n': n, 'title': about['slides'][n - 1]['title'], 'hidden': deck.hidden(n), 'text': deck.text(n), 'notes': deck.notes(n),
                 'links': [{'at': [round(v * k / PT, 1) for v in place], 'href': href, 'slide': to} for place, href, to in deck.links(n)]}
        if shot and not (page and tuple(page.box) == full):
            slide['image'] = shot
        if page:
            slide.update(page=page.live(about, state=True), area=[round(v * k) for v in page.box], bg='#%02X%02X%02X' % (page.bg & 255, page.bg >> 8 & 255, page.bg >> 16),
                         still='data:image/jpeg;base64,' + b64(page.still), thumb=page.thumb, text=slide['text'] or page.text)
        slides.append(slide)
    text = (ASSETS / 'viewer.html').read_text(encoding='utf-8').replace('__TITLE__', escape(out.stem))
    out.write_bytes(text.replace('/*__DECK__*/null', js({'size': [round(v * k) for v in full[2:]], 'slides': slides})).encode('utf-8'))
    return left
