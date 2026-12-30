#!/usr/bin/env python3
"""HTML pages -> one .pptm that runs live in PowerPoint for Windows and for Mac, or slides of ordinary shapes.

  python3 pptm.py slides/                      every page of a folder, in the order of the names
  python3 pptm.py a.html b.html -o talk.pptm   these pages, in this order
  python3 pptm.py talk.pptx chart.html         onto a presentation: where a shape says {{html:chart.html}}, else at its end
  python3 pptm.py talk.pptm                    a deck of an earlier version: made anew, as one file
  python3 pptm.py job.json                     pages with slide numbers and places (references/job-file.md)
  python3 pptm.py new talk "Why now" Ask       starts a deck: a folder with these pages and the design kit
  python3 pptm.py style https://example.com    measures the design of a reference for it

--shapes makes ordinary slides that can be edited: each page as text boxes, boxes, tables and pictures; --text: each page
as one picture with its text on top (references/shapes.md). --web writes a version for browsers next to the deck (of a
presentation without pages: only that). --check only looks at the pages, --smooth also measures how smoothly they move,
--pictures DIR keeps a picture of each. --doctor tells what this computer can do. Needs Python 3.9 or newer and Chrome or Edge.
"""

import argparse
import glob
import importlib
import json
import os
import re
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unicodedata import normalize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as test                                # noqa: E402
from browser import Browser, BrowserError, Tool     # noqa: E402
from deck import ASSETS, PT, Deck, kept             # noqa: E402
from fonts import Fonts                             # noqa: E402
from pages import Page                              # noqa: E402
import shapes                                       # noqa: E402
import web as viewer                                # noqa: E402

DECKS, HTML = ('.pptx', '.pptm', '.potx', '.potm', '.ppsx', '.ppsm'), ('.html', '.htm')
SIZES = {'16:9': (960, 540), '4:3': (720, 540), '16:10': (960, 600), 'a4': (780, 540)}


def has(*types):
    return lambda v: isinstance(v, types) and not (isinstance(v, bool) and bool not in types)


# what a job file, and a page in it, may say: {key: (is it right?, what it should be)}
PLACE = re.compile(r'-?[\d.]+%?')
JOB = {**{k: (has(str), 'a name') for k in ('deck', 'out', 'htmlDir', 'fonts')}, 'pages': (has(list, type(None)), 'a list'), 'web': (has(bool, int), 'true or false'), 'settleMs': (has(int, float), 'a number'),
       'slideSize': (lambda v: str(v).lower() in SIZES or re.fullmatch(r'[\d.]+[x×][\d.]+', str(v)), '"16:9", "4:3", "16:10", "A4", or points like "1080x1080"'),
       'testClicks': (lambda v: isinstance(v, list) and all(isinstance(s, dict) and ('x' in s) == ('y' in s) for s in v), 'a list like [{"click": "#more"}, {"x": 400, "y": 300}]')}
PAGE = {'html': (has(str), 'the name of a page'), 'split': (has(bool), 'true or false'), 'slide': (lambda v: v == 'new' or str(v).isdigit(), 'a number or "new"'), 'as': (lambda v: v in ('live', 'shapes', 'text'), '"live", "shapes" or "text"'),
        'area': (lambda v: v in ('full', 'marker') or isinstance(v, dict) and all(k in ('left', 'top', 'width', 'height') and PLACE.fullmatch(str(x)) for k, x in v.items()),
                 '"full", "marker" or {"left", "top", "width", "height"} in points or like "35%"')}


def checked(given, rules, where):
    """What is not as it should be is said with its place. Returns the keys that nobody knows."""
    for key in sorted(given.keys() & rules.keys()):
        if not rules[key][0](given[key]):
            raise ValueError(f'{where}"{key}" is {rules[key][1]}, not {json.dumps(given[key], ensure_ascii=False)}')
    return sorted(given.keys() - rules.keys())


def read_job(names):
    """What the command line names, as one job: {deck, pages: [{html, slide, area}], folder, ...}."""
    job = {'pages': [], 'unknown': []}
    for name in names:
        found = [Path(p) for p in sorted(glob.glob(name), key=viewer.natural)] if any(c in name for c in '*?') and not Path(name).exists() else [Path(name)]
        for path in found:
            if path.is_dir():
                inside = [path / 'job.json'] if (path / 'job.json').is_file() else sorted((p for p in path.iterdir() if p.suffix.lower() in HTML and p.name[0] != '.' and not viewer.ours(p)), key=viewer.natural)
                if not inside:
                    raise ValueError(f'{path}: no HTML page in this folder')
                found.extend(inside)
            elif not path.is_file():
                raise ValueError(f'{path}: not found')
            elif path.suffix.lower() in HTML:
                job['pages'].append({'html': str(path.resolve())})
            elif path.suffix.lower() in DECKS:
                if job.setdefault('deck', path.resolve()) != path.resolve():
                    raise ValueError(f'{path.name}: one presentation at a time, {job["deck"].name} is named already')
            elif path.suffix.lower() == '.json':
                try:
                    more = json.loads(path.read_text(encoding='utf-8-sig'))
                except ValueError as error:
                    raise ValueError(f'{path.name}: ' + ('save it as UTF-8' if isinstance(error, UnicodeDecodeError) else str(error))) from None
                home = path.resolve().parent
                if isinstance(more, list) and more and all(isinstance(p, str) or isinstance(p, dict) and 'html' in p for p in more):
                    more = {'pages': more}
                if isinstance(more, list) or isinstance(more, dict) and 'items' in more:       # a page written as a list of shapes
                    job['pages'].append({'html': str(path.resolve())})
                    continue
                if not isinstance(more, dict):
                    raise ValueError(f'{path.name}: is no job file: it should be like {{"pages": ["a.html", "b.html"]}}')
                unknown = checked(more, JOB, f'{path.name}: ')
                listed = [p if isinstance(p, dict) else {'html': p} for p in more.get('pages') or []]
                for n, page in enumerate(listed, 1):
                    unknown += checked({'html': None, **page}, PAGE, f'{path.name}: page {n}: ')
                job.update(more, pages=job['pages'] + listed, folder=home / more.get('htmlDir', ''), unknown=unknown)
                job.update({k: home / more[k] for k in ('deck', 'out') if more.get(k)})
            else:
                raise ValueError(f'{path.name}: ' + ('open it in PowerPoint and save it as .pptx first' if path.suffix.lower() == '.ppt' else 'neither a page, a presentation nor a job file'))
    job.setdefault('folder', job['deck'].parent if 'deck' in job else Path.cwd())       # {{html:a.html}} is a file beside the presentation
    return job


def place(area, width, height):
    """A place from a job file, in points: numbers, or "35%" of the slide."""
    def points(value, whole):
        return float(value[:-1]) * whole / 100 if isinstance(value, str) and value.endswith('%') else float(value)
    left, top = points(area.get('left', 0), width), points(area.get('top', 0), height)
    left, top = max(0, min(left, width - 40)), max(0, min(top, height - 40))
    return left, top, max(40, min(points(area.get('width', '100%'), width), width - left)), max(40, min(points(area.get('height', '100%'), height), height - top))


def assign(job, deck, new, way='live'):
    """The pages of the job on slides of the deck: [Page]. New slides are added for pages without one. way: what the pages become."""
    width, height = deck.width / PT, deck.height / PT
    full, taken, rows = (0, 0, width, height), {}, []
    spots = {n: [(f, tuple(v / PT for v in box)) for f, box, _ in deck.spots(n)] for n in range(1, len(deck.slides) + 1)}
    marks = {n: next(((f, box) for f, box in s if f), None) for n, s in spots.items()}

    def plain(name):        # a Mac writes the Hangul of a name in pieces
        return normalize('NFC', Path(name).name).casefold()

    def file_of(name):
        for path in (Path(job['folder']) / name, Path(job.get('deck') or '.').parent / name, Path(name)):
            path = path if path.is_file() or not path.parent.is_dir() else next((p for p in path.parent.iterdir() if plain(p) == plain(name)), path)
            if path.is_file():
                return path.resolve()
        raise ValueError(f'{name}: not found in {job["folder"]}')
    for entry in job['pages']:
        file, slide, area = file_of(entry['html']), entry.get('slide', 'new'), entry.get('area')
        if slide == 'new':      # a shape of the presentation may ask for exactly this file
            slide = next((n for n, m in marks.items() if m and n not in taken and plain(m[0]) == plain(file)), None)
        if slide is None:
            slide = 1 if new and not taken else deck.add_slide()
        slide = int(slide)
        if not 1 <= slide <= len(deck.slides):
            raise ValueError(f'{file.name}: there is no slide {slide}, the presentation has {len(deck.slides)}')
        if slide in taken:
            raise ValueError(f'slide {slide} gets two pages, {taken[slide]} and {file.name}: one slide shows one page')
        there = spots.get(slide) or []
        box = place(area, width, height) if isinstance(area, dict) else full if area == 'full' or not there else there[0][1]
        if area == 'marker' and not there:
            raise ValueError(f'{file.name}: slide {slide} has no shape with {{{{html:...}}}}')
        taken[slide] = file.name
        rows.append((slide, box, file, '', '', 'shapes' if file.suffix.lower() == '.json' else entry.get('as', way), entry.get('split', None if len(job['pages']) == 1 else False)))
    for n, mark in marks.items():
        if mark and n not in taken:
            taken[n] = mark[0]
            rows.append((n, mark[1], file_of(mark[0]), '', '', way))
    there = deck.pages()
    for n, old in there.items():
        if n not in taken and spots[n]:     # a live slide of an earlier build: its page stays, with everything around it made anew
            tags = deck.tags(deck.slides[n - 1])
            state = ''.join(tags.get(f'HTMLSTATE{i}', '') for i in range(1, int(tags.get('HTMLSTATE0') or 0) + 1))
            rows.append((n, spots[n][0][1], None, old['html'], state, way))
    pages = [Page(file.name if file else deck.title(n) or f'slide {n}', n, box, file, doc, state, job.get('settleMs'), *more) for n, box, file, doc, state, *more in sorted(rows, key=lambda r: r[0])]
    homes = [page.file.parent for page in pages if page.file]
    for page in pages:
        if page.file and len({p.drive for p in homes}) == 1:        # what links of the other pages call it: each folder of a site has an index.html
            page.link = normalize('NFC', page.file.relative_to(os.path.commonpath(homes)).as_posix())
        page.part = tuple(page.box) != full
        if page.doc:
            w, h = (there[page.slide][k] for k in 'wh')
            if abs(w / h - page.width / page.height) < .02:         # its canvas, also when somebody has made the shape smaller
                page.width, page.height = w, h
            page.before = deck.picture(page.slide)
    return pages


def target(job, home, name, kind):
    """The file to write: what -o says, which may be a folder, or beside the pages or the presentation."""
    out = Path(job.get('out') or home)
    return out / (name + kind) if out.is_dir() else out.with_suffix(kind) if out.suffix.lower() in ('.pptm', '.pptx', '.html') else out.with_name(out.name + kind)


def build(job, check=False, web=False, pictures=None, smooth=False, way='live', slides=None, say=print):
    """Builds the deck of a job and returns its path (None for a check); exit code in the second place."""
    began, new = time.time(), not job.get('deck')
    if job['unknown']:
        say('not used (any more) in a job file: ' + ', '.join(job['unknown']))
    deck = Deck(job.get('deck') or ASSETS / 'template.pptx')
    if deck.foreign_macros():
        raise ValueError(f'{job["deck"].name}: has macros of its own, which this tool would replace. Save a copy as .pptx and use that')
    if new and job.get('slideSize'):
        size = SIZES.get(str(job['slideSize']).lower()) or tuple(float(v) for v in re.split('[x×]', str(job['slideSize'])))
        deck.resize(*(round(v * PT) for v in size))
    pages = assign(job, deck, new, way)
    if not pages:
        if web and not new:
            out, shots = viewer.beside(target(job, job['deck'].parent, job['deck'].stem, '.html')), viewer.pictures(deck, slides)
            left = ', '.join(str(n) for n in range(1, len(deck.slides) + 1) if n not in shots)
            if left:
                raise ValueError(f'no picture of slide {left}. PowerPoint draws them: where it cannot be asked (it can on Windows), export the slides there as PNG and name that folder with --slides')
            viewer.write(out, deck, {'slides': [{'title': deck.title(n)} for n in range(1, len(deck.slides) + 1)]}, [], shots)
            say(f'{out}\n{len(deck.slides)} slides for browsers, {out.stat().st_size / 1048576:.1f} MB')
            return out, 0
        raise ValueError('no page to put in: give HTML files, or a presentation with shapes that say {{html:file.html}}')
    kind = '.pptm' if any(p.way == 'live' for p in pages) else '.pptx'         # without a live page there is no macro in the file
    home, name = (pages[0].file.parent, len(pages) > 1 and pages[0].file.parent.name or pages[0].file.stem) if new else \
        (job['deck'].parent, job['deck'].stem + ('' if deck.ours() and job['deck'].suffix == '.pptm' == kind else '_HTML'))
    out = target(job, home, name, kind)
    named = job.get('out') and not Path(job['out']).is_dir()
    while out.is_file() and (why := (None if deck.ours() else 'the job starts from it') if not new and out.samefile(job['deck']) else None if named else kept(out)):
        say(f'{out.name} stays: {why}')
        out = out.with_name(out.stem + '_HTML' + kind)
    if not check:
        out.parent.mkdir(parents=True, exist_ok=True)

    def room(page, count):      # its other screens or slides get slides of their own
        for n in range(1, count):
            deck.add_slide(page.slide + n - 1)
        for other in pages:
            other.slide += (count - 1) * (other.slide > page.slide)
    with Browser() as browser, ThreadPoolExecutor(8) as pool:
        list(pool.map(Page.read, pages))
        tool = Tool(browser)
        maker = Fonts(tool) if job.get('fonts', 'auto') != 'off' else None
        about = {'id': uuid.uuid4().hex[:12]}
        list(pool.map(lambda page: page.dress(maker, tool), pages))
        for page, its in zip(list(pages), list(pool.map(lambda page: page.split(browser, about), pages))):
            if len(its) > 1:        # a file that holds a whole deck
                room(page, len(its))
                pages[pages.index(page):pages.index(page) + 1] = its
                for n, one in enumerate(its, page.slide):
                    one.slide = n
                its[0].notes.append(f'holds a whole deck: slides {page.slide} to {n} here. ("split": false in a job file keeps it one page)')
        lost = {s.get('slide', 1) for s in job.get('testClicks', ())} - {page.slide for page in pages}
        if lost:
            raise ValueError(f'testClicks: there is no page on slide {", ".join(map(str, sorted(lost)))}')
        live, fixed = ([p for p in pages if (p.way == 'live') == on] for on in (True, False))
        names = maker.every() if fixed and maker else []

        def work(page):
            if page in fixed and not check:
                shapes.read(page, browser, about, names)
            if page in live or page.doc and (web or pictures or check):
                page.look(browser, about, tool)
            steps = [s for s in job.get('testClicks', ()) if check and s.get('slide', 1) == page.slide]
            if steps:
                test.use(page, browser, about, steps)
        for some in (fixed, live):
            there = {p.slide: {'title': p.title or p.name, **({'file': p.link} if p.link else {})} for p in pages}
            about.update(total=len(deck.slides), slides=[{'n': n, **(there.get(n) or {'title': deck.title(n)})} for n in range(1, len(deck.slides) + 1)])
            list(pool.map(work, some))
            for page in some if some is fixed and not check else ():
                room(page, len(page.screens))
        bad = 0
        for page in pages if smooth else ():        # one after the other: each has the computer to itself
            text, fine = test.smooth(page, browser, about)
            page.notes.append(text)
            bad = bad or not fine
        for page in fixed if not check else ():
            page.notes.append(shapes.write(page, deck, tool))
    said = {}
    for page in pages:
        if page in live and not check:
            page.mac = page.block(about, (deck.width / PT, deck.height / PT))
        bad = bad or int(bool(page.errors))
        for text in dict.fromkeys([f'script error: {e}' for e in page.errors] + page.notes):
            said.setdefault(text, []).append(page)
    for text, where in said.items():
        name = where[0].name
        say(f'  slide {", ".join(str(p.slide) for p in where)}{" " + name if len(where) == 1 and name != f"slide {where[0].slide}" else ""}: {text}')
    if pictures:
        Path(pictures).mkdir(parents=True, exist_ok=True)
        for page in [p for p in pages if p.doc]:
            Path(pictures, f'page-{page.slide:02}.jpg').write_bytes(page.still)
            if page.used:
                Path(pictures, f'page-{page.slide:02}-used.jpg').write_bytes(page.used)
        say(f'pictures: {Path(pictures).resolve()}')
    if check:
        say(f'{len(pages)} pages looked at in {time.time() - began:.1f} s: ' + ('see above' if bad else 'fine'))
        return None, int(bad)
    if len(about['slides']) <= 40:
        for page in live:
            about['slides'][page.slide - 1]['thumb'] = page.thumb
    host = {}
    for page in live:
        words = (page.title or page.name) + ('. ' + page.text if page.text else '')
        box = tuple(round(v * PT) for v in page.box)
        deck.place(page.slide, words, page.still, page.first, page.mac, box)
        above = deck.above(page.slide, box)
        if above:
            say(f'  slide {page.slide}: PowerPoint for Mac does not show in the show what stands above a page: {", ".join(above)}')
        host[page.slide] = {'html': page.live(about), 'w': page.width, 'h': page.height, 'settle': page.settle or 1500, 'bg': page.bg}
    deck.host(host)
    for n in range(1, len(deck.slides) + 1):
        if re.search(r'(\{\{|\[\[)\s*html\s*:', deck.text(n), re.I):
            say(f'  slide {n}: still says {{{{html:...}}}}. One shape of a slide gets a page: a shape of its own, not in a group or a table, with nothing else in it')
    deck.save(out, normalize('NFC', out.stem) if new else None, pages[0].icon if new and pages[0] in live else None)
    say(f'{out}\n{len(deck.slides)} slides, {len(live)} live, {out.stat().st_size / 1048576:.1f} MB, {time.time() - began:.1f} s. One file for PowerPoint on Windows and on Mac.')
    for names, text in zip(shapes.fonts_of(fixed), ('needs these fonts on every computer that shows it', 'names fonts that only Windows has')):
        if names:
            say(f'its text {text}: {", ".join(names)}')
    pages = [p for p in pages if p.doc]
    if web:
        native = len(pages) < len(deck.slides) or any(tuple(page.box) != (0, 0, deck.width / PT, deck.height / PT) for page in pages)
        page, deck = viewer.beside(out), Deck(out)
        left = viewer.write(page, deck, about, pages, viewer.pictures(deck, slides) if native else {})
        say(f'{page}\nfor browsers, {page.stat().st_size / 1048576:.1f} MB' + (f'. Not in it, for want of a page: slide {", ".join(map(str, left))}. Export the slides from PowerPoint as PNG and name that folder with --slides' if left else ''))
    return out, 0


def main(args=None):
    args = sys.argv[1:] if args is None else args
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    if args and args[0] in ('new', 'style', 'star'):         # a folder of that name: ./new
        return importlib.import_module(args[0]).main(args[1:])
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('files', nargs='*', metavar='FILE', help='pages, folders, a presentation, a job file')
    parser.add_argument('-o', '--out', help='the .pptm to write, or a folder for it')
    parser.add_argument('--check', action='store_true', help='only look at the pages and tell what is wrong')
    parser.add_argument('--smooth', action='store_true', help='like --check, and measure how smoothly the pages move on a 4K screen (about 7 s a page)')
    parser.add_argument('--doctor', action='store_true', help='tell what this computer can do')
    parser.add_argument('--shapes', dest='way', action='store_const', const='shapes', default='live', help='pages as ordinary shapes that can be edited, instead of live ones')
    parser.add_argument('--text', dest='way', action='store_const', const='text', help='pages as a picture with their text on top')
    parser.add_argument('--web', action='store_true', help='also write a version for browsers')
    parser.add_argument('--slides', metavar='DIR', help='for --web: the slides as pictures, exported from PowerPoint (not needed on Windows)')
    parser.add_argument('--pictures', metavar='DIR', help='keep a picture of each page, as it looks when its entrance is over')
    args = parser.parse_args(args)
    if args.doctor:
        rows = test.computer()
        print('\n'.join(('ok    ' if fine else 'note  ' if fine is None else 'NO    ') + text for fine, text in rows))
        return int(any(fine is False for fine, _ in rows))
    if not args.files:
        parser.print_help()
        return 2
    try:
        job = read_job(args.files)
        if args.out:
            job['out'] = Path(args.out).resolve()
            if args.out.endswith(('/', '\\')) and not args.check:
                job['out'].mkdir(parents=True, exist_ok=True)
        return build(job, args.check or args.smooth, args.web or job.get('web'), args.pictures, args.smooth, args.way, args.slides)[1]
    except (ValueError, OSError, BrowserError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
