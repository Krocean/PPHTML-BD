"""A page as ordinary PowerPoint shapes: boxes, text that can be edited, lines, pictures and tables (pptm.py --shapes), or as one
picture with its text on top (--text). The reader in the page (assets/kit/kit-shapes.js) describes what the browser has laid out
as a list of elements; here the list becomes DrawingML. It can also be written by hand, as a .json file: references/shapes.md."""

import base64
import itertools
import json
import math
import re
import urllib.parse
from html import escape

from deck import A, ASSETS, NOT_XML, PT, R
from fonts import BOTH, ONE, css, packed
from page_prep import FACE, js

SHOTS = {'full': 0, 'page': 1, 'ground': 2, 'peel': 3}         # pictures of the page that pieces are cut out of: PHShapes.bare(n)
SVG = 'http://schemas.microsoft.com/office/drawing/2016/SVG/main'
# numbers of PowerPoint's object model for shapes; the names of DrawingML work too ("type": "star5")
AUTO = dict(zip((1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 21, 22, 33, 34, 35, 36, 37, 38, 51, 52, 91, 92, 93, 105, 106),
                ('rect parallelogram trapezoid diamond roundRect octagon triangle rtTriangle ellipse hexagon plus pentagon can cube bevel foldedCorner donut heart lightningBolt '
                 'rightArrow leftArrow upArrow downArrow leftRightArrow upDownArrow homePlate chevron star4 star5 star8 wedgeRectCallout wedgeRoundRectCallout').split()))


def read(page, browser, deck, names):
    """page.screens: a description for each screen of the page, as it looks when its entrance is over."""
    page.screens = []
    if page.file and page.file.suffix.lower() == '.json':
        spec = json.loads(page.file.read_text(encoding='utf-8-sig'))
        page.screens.append(spec if isinstance(spec, dict) else {'items': spec})
        for item in page.screens[0]['items']:
            if item.get('file'):
                item['file'] = page.file.parent / item['file']
        return
    with page.tab(browser, deck) as tab:
        tab.run(f'__look.settle({page.settle or 1500},{js(bool(page.settle))})')
        tab.run((ASSETS / 'kit/kit-shapes.js').read_text(encoding='utf-8') + f'\nPHShapes.installed={js(names)};PHShapes.bars(false)')
        page.errors = tab.run('window.__ihErr')
        want = {'backdrop': page.way == 'text', 'strict': page.part, 'max': 6000}
        for n in range(1 if 'key' in (page.step or ()) else tab.run('PHShapes.screens()')):       # a slide of a deck is one screen
            new = n and tab.run(f'new Promise(r=>setTimeout(r,300,PHShapes.scroll({n})))')
            spec = tab.run(f'(()=>{{const p=PHShapes.plan({{}});return PHShapes.walk({{...{js(want)},pictures:{{page:1,full:1,ground:p.ground,peel:p.peel}}}})}})()')
            if n and not any(i['t'] in ('text', 'table') or i['t'] == 'img' and i['h'] < spec['h'] for i in spec['items'] if i.get('y', 0) + i.get('h', 0) > new + 4):
                continue            # what sticks out below is empty
            spec.update(items=tidy(spec['items'], spec), shots={})
            for name in {i.get('src') for i in spec['items']} & set(SHOTS):
                tab.run(f'PHShapes.plan({{}});PHShapes.bare({SHOTS[name]})')
                shot = tab.picture(kind='png')
                spec['shots'][name] = ('png', shot) if len(shot) < 3 << 20 else ('jpg', tab.picture(92))
                tab.run('PHShapes.bare(0)')
            page.screens.append(spec)


def tidy(items, spec):
    """Without what only the browser needs: a colour over the whole page is its ground; boxes side by side that look the same
    are one (the cells of a row would leave hairlines between them)."""
    out, rows, plain = [], {}, {'t', 'root', 'x', 'y', 'w', 'h', 'fill', 'grad', 'op'}
    for item in items:
        box = item['t'] == 'rect' and item.keys() <= plain and 'grad' not in item and (item['y'], item['h'], item.get('fill'), item.get('op'))
        at, left = rows.get(box, (0, None)) if box else (0, None)
        if left and abs(left['x'] + left['w'] - item['x']) < .3 and not any(
                o.get('x', 0) < item['x'] + item['w'] and o.get('x', 0) + o.get('w', 1e9) > item['x'] + .5 and o.get('y', 0) < item['y'] + item['h'] and o.get('y', 0) + o.get('h', 1e9) > item['y'] for o in out[at:]):
            left['w'] = item['x'] + item['w'] - left['x']
            continue
        if item['t'] == 'rect' and item.keys() <= plain - {'op'} and item['x'] <= 0 and item['y'] <= 0 and item['w'] >= spec['w'] and item['h'] >= spec['h'] and all(o.get('root') for o in out):
            item['root'] = 1
        out.append(item)
        if box:
            rows[box] = len(out), item
    return out


def write(page, deck, tool):
    """Draws the screens of a page: the first on its slide, the others on the slides behind it. A line on what became of it."""
    box, style, done, notes = tuple(round(v * PT) for v in page.box), css(page.faces) + ''.join(FACE.findall(page.doc) and [m[0] for m in FACE.finditer(page.doc)]), {}, {}
    for n, spec in enumerate(page.screens):
        number = page.slide + n
        drawing = Drawing(deck, deck.slides[number - 1], page.box, spec, tool.png, style, deck.free_id(number))
        shapes, ground = drawing.draw(not page.part)
        deck.draw(number, shapes, box, ground or (solid(spec['bg']) if spec.get('bg') and not page.part else None))
        for kind, count in drawing.count.items():
            done[kind] = done.get(kind, 0) + count
        for what, count in spec.get('notes', {}).get('skipped', {}).items():
            notes[what] = notes.get(what, 0) + count
    boxes = sum(v for k, v in done.items() if k not in ('text', 'img', 'table'))
    return (', '.join(f'{v} {name if v > 1 else name[:-1] if name != "boxes" else "box"}' for name, v in (('texts', done.get('text')), ('boxes', boxes), ('pictures', done.get('img')), ('tables', done.get('table'))) if v)
            + (f' on {len(page.screens)} slides' if len(page.screens) > 1 else '') + (', without: ' + ', '.join(notes) if notes else ''))


def fonts_of(pages):
    """The fonts that a computer needs to show the text of these pages as it is, beyond those of Windows and Office for Mac."""
    used = {f for page in pages for spec in page.screens for f in spec.get('notes', {}).get('fonts', ())}
    return sorted(f for f in used if f.lower() not in BOTH and f.lower() != 'malgun gothic' and ONE.get(f.lower()) != 'Windows'), \
        sorted(f for f in used if ONE.get(f.lower()) == 'Windows' and f.lower() != 'malgun gothic')


def rgb(colour, op=None):
    m = re.fullmatch(r'#?(?:([0-9a-f]{3})|([0-9a-f]{6}))', str(colour).strip(), re.I)
    if not m:
        raise ValueError(f'{colour}: a colour is written as #rrggbb')
    value = (m[2] or ''.join(c * 2 for c in m[1])).upper()
    return f'<a:srgbClr val="{value}"' + ('/>' if op is None or op >= .995 else f'><a:alpha val="{round(max(0, op) * 1e5)}"/></a:srgbClr>')


def solid(colour, op=None):
    return f'<a:solidFill>{rgb(colour, op)}</a:solidFill>'


def gradient(g):
    """A CSS gradient. PowerPoint blends two colours brighter in the middle than a browser, so some of the browser's colours stand between them."""
    stops = sorted(([s[1], [int(s[0].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], s[2] if len(s) > 2 else 1] for s in g['s']), key=lambda s: s[0])
    more, all_stops = max(0, min(3, (10 - len(stops)) // (len(stops) - 1))), stops[:1]
    for (p, c, o), (q, d, u) in zip(stops, stops[1:]):
        for t in ([i / (more + 1) for i in range(1, more + 1)] if q > p and (c, o) != (d, u) else []) + [1]:
            op = o + (u - o) * t
            all_stops.append([p + (q - p) * t, [(a * o * (1 - t) + b * u * t) / op if op else b for a, b in zip(c, d)], op])
    way = '<a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>' if g.get('k') == 'r' else f'<a:lin ang="{round((g.get("a", 180) - 90) % 360 * 60000)}" scaled="0"/>'
    return ('<a:gradFill rotWithShape="1"><a:gsLst>' + ''.join(f'<a:gs pos="{round(p * 1e5)}">{rgb("%02X%02X%02X" % tuple(round(v) for v in c), o)}</a:gs>' for p, c, o in all_stops)
            + f'</a:gsLst>{way}</a:gradFill>')


def fill(item):
    return gradient(item['grad']) if item.get('grad') else solid(item['fill'], item.get('op')) if item.get('fill') else '<a:noFill/>'


def language(text):
    return 'ko-KR' if re.search('[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]', text) else 'ja-JP' if re.search('[\u3040-\u30ff]', text) else 'zh-CN' if re.search('[\u2e80-\u9fff\uf900-\ufaff]', text) else 'en-US'


def frame(x, y, w, h, more='', tag='a'):
    return f'<{tag}:xfrm{more}><a:off x="{round(x)}" y="{round(y)}"/><a:ext cx="{round(w)}" cy="{round(h)}"/></{tag}:xfrm>'


class Drawing:
    """The elements of one description on one slide. box: their place, in points; png(data, kind, width, height) turns any picture
    into a PNG; style: the @font-face rules for the text in drawings; first: the first free number for a shape."""

    def __init__(self, deck, part, box, spec, png, style, first):
        self.deck, self.part, self.spec, self.png, self.style, self.id = deck, part, spec, png, style.encode(), first
        self.w = float(spec.get('w') or 1280)
        self.h = float(spec.get('h') or self.w * box[3] / box[2])
        k = min(box[2] / self.w, box[3] / self.h)
        self.k, self.pt = k * PT, k         # drawing units and points per px of the canvas
        self.x, self.y = (box[0] + (box[2] - self.w * k) / 2) * PT, (box[1] + (box[3] - self.h * k) / 2) * PT
        self.media, self.count = {}, {}

    def draw(self, whole):
        """(the shapes as XML, the fill of the slide or None). whole: the page fills the slide, so its ground is that of the slide."""
        shapes, ground, area = [], None, []
        for n, item in enumerate(self.spec['items'], 1):
            kind = {'box': 'rect', 'image': 'img', 'picture': 'img'}.get(item.get('t'), item.get('t'))
            try:
                if item.get('root') and whole:
                    ground = self.picture_fill(item) if kind == 'img' else fill(item)
                    continue
                made = {'line': self.line, 'text': self.text, 'img': self.picture, 'table': self.table}[kind](item) if kind in ('line', 'text', 'img', 'table') else self.box(item, kind)
            except (KeyError, TypeError, ValueError, IndexError) as error:
                raise ValueError(f'element {n} ({item.get("t")}): {error if isinstance(error, ValueError) else "has no or a wrong " + str(error)}') from None
            if made:
                shapes.append(made[0])
                area.append(made[1])
                self.count[kind] = self.count.get(kind, 0) + 1
        if len(shapes) > 1 and self.spec.get('group', True) and 'table' not in self.count:
            l, t = min(a[0] for a in area), min(a[1] for a in area)
            r, b = max(a[0] + a[2] for a in area), max(a[1] + a[3] for a in area)
            place = f'x="{round(l)}" y="{round(t)}"', f'cx="{round(r - l)}" cy="{round(b - t)}"'
            shapes = [f'<p:grpSp><p:nvGrpSpPr><p:cNvPr id="{self.next()}" name="{self.words(self.spec.get("name") or "htmlShapes")}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm>'
                      f'<a:off {place[0]}/><a:ext {place[1]}/><a:chOff {place[0]}/><a:chExt {place[1]}/></a:xfrm></p:grpSpPr>{"".join(shapes)}</p:grpSp>']
        return shapes, ground

    # ------------------------------------------------ small parts

    def next(self):
        self.id += 1
        return self.id - 1

    @staticmethod
    def words(text):
        return escape(NOT_XML.sub('', str(text))[:400], quote=True)

    def about(self, item, kind):
        """id, name and alternative text of a shape."""
        alt = f' descr="{self.words(item["alt"])}"' if item.get('alt') else ''
        n = self.next()
        return f'<p:cNvPr id="{n}" name="{self.words(item.get("name") or f"{kind} {n}")}"{alt}/>'

    def place(self, item):
        """x, y, width, height on the slide in drawing units; None for what is too small to be seen."""
        w, h = item['w'] * self.k, item['h'] * self.k
        return (self.x + item['x'] * self.k, self.y + item['y'] * self.k, w, h) if w >= PT / 20 and h >= PT / 20 else None

    def outline(self, item, width=0):
        if not item.get('line') or not item.get('lw', width):
            return '<a:ln><a:noFill/></a:ln>'
        dash = {'dash': 'dash', 'dot': 'sysDot'}.get(item.get('dash'))
        ends = ''.join(f'<a:{tag} type="triangle"/>' for tag, on in (('headEnd', ('start', 'both')), ('tailEnd', ('end', 'both'))) if item.get('arrow') in on)
        return (f'<a:ln w="{max(PT // 4, round(item.get("lw", width) * self.k))}">{solid(item["line"], item.get("lo"))}'
                + (f'<a:prstDash val="{dash}"/>' if dash else '') + f'<a:miter lim="800000"/>{ends}</a:ln>')

    def shadow(self, item):
        s = item.get('shadow')
        return (f'<a:effectLst><a:outerShdw blurRad="{round(s.get("b", 0) * self.k)}" dist="{round(math.hypot(s.get("x", 0), s.get("y", 0)) * self.k)}" '
                f'dir="{round(math.degrees(math.atan2(s.get("y", 0), s.get("x", 0))) % 360 * 60000)}" algn="ctr" rotWithShape="0">{rgb(s.get("c", "#000000"), s.get("o", .3))}</a:outerShdw></a:effectLst>') if s else ''

    def corners(self, item, w, h, less=0):
        """The outline of a box of w x h drawing units. less: how much smaller its corners are (its line lies inside), px."""
        r = item.get('rr') or [item.get('r') or 0] * 4
        r = [min(max(0, v - less) * self.k, w / 2, h / 2) if v > .4 else 0 for v in r]
        if max(r) - min(r) <= .6 * self.k:
            return (f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {round(r[0] / min(w, h) * 1e5)}"/></a:avLst></a:prstGeom>' if r[0]
                    else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>')
        path, w, h, (tl, tr, br, bl) = '', round(w), round(h), map(round, r)
        for x, y, corner, start in ((w - tr, 0, tr, 270), (w, h - br, br, 0), (bl, h, bl, 90), (0, tl, tl, 180)):
            path += f'<a:lnTo><a:pt x="{x}" y="{y}"/></a:lnTo>' + (f'<a:arcTo wR="{corner}" hR="{corner}" stAng="{start * 60000}" swAng="5400000"/>' if corner else '')
        return (f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{w}" h="{h}">'
                f'<a:moveTo><a:pt x="{tl}" y="0"/></a:moveTo>{path}<a:close/></a:path></a:pathLst></a:custGeom>')

    # ------------------------------------------------ the kinds of elements

    def box(self, item, kind):
        place = self.place(item)
        if not place:
            return None
        x, y, w, h = place
        line = item['lw'] * self.k if item.get('line') and item.get('lw') else 0
        inside = item.get('inside', True) and min(w, h) > line
        if inside:          # a border lies inside its box, a line of PowerPoint on the edge
            x, y, w, h = x + line / 2, y + line / 2, w - line, h - line
        if kind == 'rect':
            shape = self.corners(item, w, h, item['lw'] / 2 if line and inside else 0)
        else:
            name = 'ellipse' if kind == 'ellipse' else AUTO.get(item.get('type'), item.get('type')) if kind == 'auto' else None
            if not re.fullmatch(r'[a-zA-Z]\w+', str(name or '')):
                raise ValueError(f'there is no element "{kind}"' if kind != 'auto' else f'type {item.get("type")} is no shape of PowerPoint')
            shape = f'<a:prstGeom prst="{name}"><a:avLst/></a:prstGeom>'
        label = self.body(dict({'al': 'c', 'va': 'm'}, **item)) if item.get('s') or item.get('runs') else ''
        return (f'<p:sp><p:nvSpPr>{self.about(item, "box")}<p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>{frame(x, y, w, h, self.turn(item))}{shape}{fill(item)}{self.outline(item)}{self.shadow(item)}</p:spPr>'
                f'{label}</p:sp>'), place

    @staticmethod
    def turn(item):
        return f' rot="{round(item["rot"] % 360 * 60000)}"' if item.get('rot') else ''

    def line(self, item):
        a, b = [(self.x + item[f'x{n}'] * self.k, self.y + item[f'y{n}'] * self.k) for n in (1, 2)]
        place = min(a[0], b[0]), min(a[1], b[1]), abs(a[0] - b[0]), abs(a[1] - b[1])
        flip = (' flipH="1"' if b[0] < a[0] else '') + (' flipV="1"' if b[1] < a[1] else '')
        return (f'<p:cxnSp><p:nvCxnSpPr>{self.about(item, "line")}<p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>{frame(*place, flip)}<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
                f'{self.outline(item, 1)}</p:spPr></p:cxnSp>'), place

    def text(self, item):
        w, h = max(PT, item.get('w', 0) * self.k), max(PT, item.get('h', 0) * self.k)
        x, y = self.x + item['x'] * self.k, self.y + item['y'] * self.k
        if 'base' in item:      # the baseline of the first line is known: PowerPoint puts it where its line height and the font say
            size = float(item.get('bz') or item.get('z') or (item.get('runs') or [{}])[0].get('z') or 16)
            font = packed().get(str((item if 'f' in item else (item.get('runs') or [{}])[0]).get('f')).lower())
            rise = font[0]['rise'] if font else item.get('ar', 0)       # browsers read another table of the font
            above, normal = 1.2 * size * (rise if .5 < rise < .95 else .81), 1.2 * size
            if item.get('wrap') is False and not item.get('brk'):       # one line: the height of its box on the page is of no use here
                item = {**item, 'lh': math.floor(normal * self.pt + 1e-6) / self.pt}
            # Measured in both PowerPoints. Up to 1.2 x the size they agree. Of what is more, Windows puts half above the line, the
            # Mac about three quarters of all; and the Mac counts in whole points. The text stands in the middle between the two.
            high = item.get('lh') or normal
            near = round(high * self.pt) / self.pt
            windows, mac = above + (high - normal) / (2 if high > normal else 1), above + near - normal if near <= normal else .755 * near
            y = self.y + (item['base'] - (windows + mac) / 2) * self.k
        place = x, y, w, h
        return (f'<p:sp><p:nvSpPr>{self.about(item, "text")}<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{frame(*place, self.turn(item))}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
                f'{fill(item)}{self.outline(item)}{self.shadow(item)}</p:spPr>{self.body(item)}</p:sp>'), place

    def body(self, item, tag='p'):
        """The text of an element. Its lines stay where the browser broke them (brk) or are free to wrap."""
        pad = item.get('pad') or 0
        pad = [round(v * self.k) for v in (pad if isinstance(pad, list) else [pad] * 4)]
        runs = item.get('runs') or [item]
        letters = [(c, run) for run in runs for c in NOT_XML.sub('', str(run.get('s') or '')).replace('\r\n', '\n').replace('\r', '\n')]
        if len(letters) > 30000:
            raise ValueError('more than 30000 letters')
        at, index = 0, {}
        for i, (c, _) in enumerate(letters):
            index[at] = i
            at += 1 + (c > '\uffff')
        for i in sorted((index[b] for b in item.get('brk') or () if index.get(b)), reverse=True):
            if letters[i - 1][0] == ' ':
                letters[i - 1] = ('\v', letters[i - 1][1])
            elif letters[i - 1][0] != '\n':
                letters.insert(i, ('\v', letters[i][1]))
        high = f'<a:lnSpc><a:spcPts val="{round(item["lh"] * self.pt * 100)}"/></a:lnSpc>' if item.get('lh') else ''
        align = {'c': 'ctr', 'r': 'r', 'j': 'just'}.get(item.get('al'), 'l')
        start = (f'<a:pPr marL="0" indent="0" algn="{align}" latinLnBrk="{int(bool(item.get("cut")))}">{high}<a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft><a:buNone/></a:pPr>')
        lines, line, last = [], '', runs[0]
        for (kind, _), part in itertools.groupby(letters + [('\n', runs[-1])], lambda c: (c[0] if c[0] in '\n\v' else '', id(c[1]))):
            part = list(part)
            last, text = part[0][1], ''.join(c for c, _ in part)
            if kind == '\n':
                for _ in part:
                    lines.append(start + (line or self.letters(last, item, '', 'endParaRPr')))
                    line = ''
            elif kind == '\v':
                line += f'<a:br>{self.letters(last, item, "")}</a:br>' * len(part)
            else:
                line += f'<a:r>{self.letters(last, item, text)}<a:t>{escape(text, quote=False)}</a:t></a:r>'
        text = ''.join(f'<a:p>{line}</a:p>' for line in lines)
        if tag == 'a':          # in a table the cell has the rest
            return f'<a:txBody><a:bodyPr/><a:lstStyle/>{text}</a:txBody>'
        wrap = 'square' if item.get('wrap', True) and not item.get('brk') else 'none'
        anchor = {'m': 'ctr', 'b': 'b'}.get(item.get('va'), 't')
        return f'<p:txBody><a:bodyPr wrap="{wrap}" lIns="{pad[3]}" tIns="{pad[0]}" rIns="{pad[1]}" bIns="{pad[2]}" rtlCol="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr><a:lstStyle/>{text}</p:txBody>'

    def letters(self, run, item, text, tag='rPr'):
        """The look of a run; what it does not say, its element says."""
        get = lambda key, other=None: run.get(key, item.get(key, other))        # noqa: E731
        size, space = get('z', 16) * self.pt, (get('sp') or 0) * self.pt
        more = f' lang="{language(text)}" sz="{round(min(4000, max(1, size)) * 100)}"'
        more += ''.join(f' {name}="{value}"' for name, value, on in (
            ('b', 1, get('b')), ('i', 1, get('i')), ('u', 'sng', get('u')), ('strike', 'sngStrike', get('k')), ('spc', round(space * 100), abs(space) > .05),
            ('baseline', 30000 if run.get('sup') else -25000, run.get('sup') or run.get('sub'))) if on)
        fonts = ''.join(f'<a:{name} typeface="{self.words(font)}"/>' for name, font in (('latin', get('f')), ('ea', get('fe') or get('f')), ('cs', get('f')), ('sym', get('f'))) if font)
        link, href = '', str(run.get('href') or '')
        if re.match(r'(https?:|mailto:)', href, re.I) and len(href) <= 2000:
            link = (f'<a:hlinkClick r:id="{self.deck.link(self.part, R + "/hyperlink", href, outside=True)}"><a:extLst><a:ext uri="{{A12FA001-AC4F-418D-AE19-62706E023703}}">'
                    '<ahyp:hlinkClr xmlns:ahyp="http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor" val="tx"/></a:ext></a:extLst></a:hlinkClick>')
        return f'<a:{tag}{more} dirty="0">{gradient(get("grad")) if get("grad") else solid(get("c", "#000000"), get("o"))}{fonts}{link}</a:{tag}>'

    def table(self, item):
        cells, grid, x, y = item['cells'], {}, self.x + item['x'] * self.k, self.y + item['y'] * self.k
        cols, rows = ([max(1, round(v * self.k)) for v in item[key]] for key in ('cols', 'rows'))
        if len(cols) > 75 or len(rows) > 75:
            raise ValueError('a table of PowerPoint has at most 75 rows and columns')
        for r, row in enumerate(cells):
            for c, cell in enumerate(row):
                if cell and cell.get('span'):
                    for i, j in itertools.product(range(min(cell['span'][0], len(rows) - r)), range(min(cell['span'][1], len(cols) - c))):
                        if i or j:
                            grid[r + i, c + j] = (' vMerge="1"' if i else '') + (' hMerge="1"' if j else '')
        text = ''
        for r, high in enumerate(rows):
            text += f'<a:tr h="{high}">'
            for c in range(len(cols)):
                cell = (cells[r][c] if r < len(cells) and c < len(cells[r]) else None) or {}
                span = ''.join(f' {name}="{n}"' for name, n in zip(('rowSpan', 'gridSpan'), cell.get('span') or ()) if n > 1) or grid.get((r, c), '')
                pad = [round(v * self.k) for v in cell.get('pad') or (0, 0, 0, 0)]
                edges = ''.join(f'<a:{tag} w="{max(PT // 4, round(cell[key][1] * self.k))}">{solid(cell[key][0])}</a:{tag}>' if cell.get(key) else f'<a:{tag} w="0"><a:noFill/></a:{tag}>'
                                for tag, key in (('lnL', 'bl'), ('lnR', 'br'), ('lnT', 'bt'), ('lnB', 'bb')))
                text += (f'<a:tc{span}>{self.body(dict({"z": 1}, **cell), "a")}<a:tcPr marL="{pad[3]}" marR="{pad[1]}" marT="{pad[0]}" marB="{pad[2]}" '
                         f'anchor="{dict(m="ctr", b="b").get(cell.get("va"), "t")}">{edges}{fill(cell)}</a:tcPr></a:tc>')
            text += '</a:tr>'
        place = x, y, sum(cols), sum(rows)
        return (f'<p:graphicFrame><p:nvGraphicFramePr>{self.about(item, "table")}<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
                f'{frame(*place, tag="p")}<a:graphic><a:graphicData uri="{A.replace("/main", "/table")}"><a:tbl><a:tblPr><a:tableStyleId>{{2D5ABB26-0587-4C30-8999-92F81FD0307C}}</a:tableStyleId></a:tblPr>'
                f'<a:tblGrid>{"".join(f"""<a:gridCol w="{w}"/>""" for w in cols)}</a:tblGrid>{text}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>'), place

    # ------------------------------------------------ pictures

    def store(self, data, kind):
        """The relationship to a picture in the file; the same picture is kept once."""
        if data not in self.media:
            self.media[data] = self.deck.link(self.part, R + '/image', self.deck.put(self.deck.free(f'ppt/media/image%d.{kind}'), data))
        return self.media[data]

    def blip(self, item):
        """The picture of an element, and the part of it that shows (l, t, r, b as shares cut off)."""
        source, cut, more = str(item.get('src') or ''), (0, 0, 0, 0), ''
        if source in self.spec.get('shots', ()):        # a piece of the browser's picture of the page
            kind, data = self.spec['shots'][source]
            w, h = self.spec.get('vw', self.w), self.spec.get('vh', self.h)
            cut = item['x'] / w, item['y'] / h, 1 - (item['x'] + item['w']) / w, 1 - (item['y'] + item['h']) / h
        else:
            m = re.match(r'data:image/([\w.+-]+)[^,]*?(;base64)?,', source, re.I)
            if m:
                kind, text = m[1].lower(), source[m.end():]
                data = base64.b64decode(text + '=' * (-len(text) % 4)) if m[2] else urllib.parse.unquote_to_bytes(text)
            elif item.get('file'):
                kind, data = item['file'].suffix.lower().lstrip('.'), item['file'].read_bytes()
            else:
                raise ValueError('a picture needs src (data:image/...) or file')
            kind = {'jpeg': 'jpg', 'pjpeg': 'jpg', 'svg+xml': 'svg'}.get(kind, kind)
            if kind not in ('png', 'jpg', 'gif', 'bmp'):
                styled = re.sub(rb'<svg\b[^>]*[^>/]>', lambda m: m[0] + b'<style>' + self.style + b'</style>', data, count=1) if kind == 'svg' and b'<text' in data else data
                plain = self.png(styled, kind, item['w'], item['h'])
                if kind == 'svg':       # newer versions draw the drawing itself (and turn it into shapes: Graphics Format > Convert to Shape)
                    more = f'<a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}"><asvg:svgBlip xmlns:asvg="{SVG}" r:embed="{self.store(data, "svg")}"/></a:ext></a:extLst>'
                kind, data = 'png', plain
        op = f'<a:alphaModFix amt="{round(item["op"] * 1e5)}"/>' if item.get('op', 1) < .995 else ''
        rect = ''.join(f' {name}="{round(v * 1e5)}"' for name, v in zip('ltrb', cut) if abs(v) > 5e-6)
        return f'<a:blip r:embed="{self.store(data, kind)}">{op}{more}</a:blip>' + (f'<a:srcRect{rect}/>' if rect else '') + '<a:stretch><a:fillRect/></a:stretch>'

    def picture_fill(self, item):
        return f'<a:blipFill dpi="0" rotWithShape="1">{self.blip(item)}</a:blipFill>'

    def picture(self, item):
        place = self.place(item)
        if not place:
            return None
        shape = '<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>' if item.get('oval') else self.corners(item, place[2], place[3])
        return (f'<p:pic><p:nvPicPr>{self.about(item, "picture")}<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill>{self.blip(item)}</p:blipFill>'
                f'<p:spPr>{frame(*place, self.turn(item))}{shape}{self.outline(item)}{self.shadow(item)}</p:spPr></p:pic>'), place
