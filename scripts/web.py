"""A deck as one HTML file for browsers: no PowerPoint, no macros, no internet. The pages run in place, every other slide is a picture."""

import json
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

from deck import ASSETS, PT
from page_prep import b64, js


def pictures(deck):
    """The slides as PowerPoint for Windows draws them: {slide: {image, title, text, notes, links}}. Empty where it is not at hand."""
    if sys.platform != 'win32':
        return {}
    with tempfile.TemporaryDirectory(prefix='ppt-html-') as folder:
        run = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(Path(__file__).with_name('slides.ps1')), '-Deck', str(deck), '-OutDir', folder],
                             capture_output=True, text=True, encoding='utf-8', errors='replace')
        answer = Path(folder) / 'slides.json'
        if run.returncode or not answer.is_file():
            raise ValueError('PowerPoint did not hand over the slides: ' + (run.stdout + run.stderr).strip()[-600:])
        found = json.loads(answer.read_text(encoding='utf-8-sig'))
        return {s['index']: dict(s, image='data:image/png;base64,' + b64((Path(folder) / s['image']).read_bytes())) for s in found['slides']}


def write(out, deck, about, pages, shots):
    """pages: [Page]; shots: what pictures() gives. Returns how many slides had to be left out."""
    k, slides, full, pages = 96 / 72, [], (0, 0, deck.width / PT, deck.height / PT), {page.slide: page for page in pages}
    for n in range(1, len(deck.slides) + 1):
        page, shot = pages.get(n), shots.get(n, {})
        if not page and not shot:
            continue
        links = [{'at': [round(link[s] * k, 1) for s in ('left', 'top', 'width', 'height')], 'href': link['href'], 'slide': link['slide']} for link in shot.get('links') or [] if link]
        slide = {'n': n, 'title': shot.get('title') or about['slides'][n - 1]['title'], 'hidden': deck.hidden(n), 'text': shot.get('text', ''), 'notes': shot.get('notes') or deck.notes(n), 'links': links}
        if shot and not (page and tuple(page.box) == full):
            slide['image'] = shot['image']
        if page:
            slide.update(page=page.live(about, state=True), area=[round(v * k) for v in page.box], bg='#%02X%02X%02X' % (page.bg & 255, page.bg >> 8 & 255, page.bg >> 16),
                         still='data:image/jpeg;base64,' + b64(page.still), thumb=page.thumb, text=slide['text'] or page.text)
        slides.append(slide)
    text = (ASSETS / 'viewer.html').read_text(encoding='utf-8').replace('__TITLE__', escape(out.stem))
    out.write_bytes(text.replace('/*__DECK__*/null', js({'size': [round(v * k) for v in full[2:]], 'slides': slides})).encode('utf-8'))
    return len(deck.slides) - len(slides)
