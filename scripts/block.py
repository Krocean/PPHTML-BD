"""A page as the document of PowerPoint's interactive content block (PowerPoint for Mac).

The block has another window than the slide: 960 CSS pixels wide in the editing view, a little more in the show, and
taller than what is seen. So the page is held at its canvas and scaled (assets/js/block-stage.js), its style sheets are
answered for the canvas here (vw, vh ... and size tests in media queries), and what the Windows host does for a page is
done by a script inside it (assets/js/block-shim.js)."""

import base64
import html as entities
import re

from page_prep import FACE, asset, declarations, js

URL = r'url\(\s*(?:"[^"\\]*(?:\\[\s\S][^"\\]*)*"|' r"'[^'\\]*(?:\\[\s\S][^'\\]*)*')" r'\s*\)|url\([^)]*\)'
SKIP = r'/\*[\s\S]*?\*/|' + URL + r'|"(?:\\.|[^"\\])*"|' r"'(?:\\.|[^'\\])*'"      # CSS that is no length and no rule
LENGTH = re.compile(SKIP + r'|(?<![\w.#-])(-?(?:\d+\.\d*|\.\d+|\d+))[sld]?(vw|vh|vmin|vmax|vi|vb)\b', re.I)
RULE = re.compile(SKIP + r'|(@media\b)([^{;]*)', re.I)
FEATURE = re.compile(r'\(\s*(?:(min|max)-)?(width|height|aspect-ratio|orientation)\s*(?::\s*([^()]*?)\s*)?\)'
                     r'|\(\s*(?:([^()<>=:]+?)\s*(<=?|>=?|=)\s*)?(width|height|aspect-ratio)\s*(?:(<=?|>=?|=)\s*([^()<>=:]+?)\s*)?\)', re.I)
PX = {'': 1, 'px': 1, 'em': 16, 'rem': 16, 'pt': 4 / 3, 'pc': 16, 'in': 96, 'cm': 96 / 2.54, 'mm': 96 / 25.4, 'q': 96 / 101.6}
TOKEN = re.compile(r'<!--[\s\S]*?(?:-->|$)|(<(script|style|textarea|title|xmp|noscript)\b(?:"[^"]*"|\'[^\']*\'|[^\'">])*>)([\s\S]*?)(</\2\s*>|$)'
                   r'|<([a-zA-Z][\w:-]*)(?:"[^"]*"|\'[^\']*\'|[^\'">])*>', re.I)
STYLE_ATTR = re.compile(r'(\sstyle\s*=\s*)(?:"([^"]*)"|\'([^\']*)\')', re.I)
MEDIA_ATTR = re.compile(r'(<(?:style|link|source)\b[^>]*?\smedia\s*=\s*)(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'>]+))', re.I)
SHEET = re.compile(r'(@import\s+(?:url\(\s*)?["\']?data:text/css(?:;charset=[\w-]+)?;base64,)([A-Za-z0-9+/=]+)', re.I)
ATTRIBUTE = re.compile(r'([^\s"\'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'=<>`]+)))?')
# PowerPoint has nailed requestAnimationFrame down in its document: the page calls the clock of block-shim.js by another name
CLOCK = re.compile(r'''"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\b(request|cancel)AnimationFrame\b''')
# The rules in the layer are weaker than every rule of the page: what PowerPoint's document (quirks mode) has other than a page's own
STAGE = ('<style>/* ppt-html fit stage */' + re.sub(r'\s*\n\s*', '', '''
html{width:%Wpx!important;height:%Hpx!important;min-width:0!important;max-width:none!important;min-height:0!important;
max-height:none!important;margin:0!important;overflow:hidden!important;transform-origin:0 0!important}
@layer{table{font:inherit;white-space:inherit;text-align:inherit;color:inherit}
body{height:fit-content}
form{margin-block-end:0}
li{list-style-position:inherit}
textarea,input:not([type=search],[type=color],[type=checkbox],[type=radio],[type=button],[type=submit],[type=reset],[type=image]){box-sizing:content-box}
[data-pphtml-auto]{height:var(--pphtml-tall)}
dialog[data-pphtml-modal]{position:fixed;inset-block:0;max-width:calc(100% - 6px - 2em);max-height:calc(100% - 6px - 2em);overflow:auto}
[data-pphtml-backdrop]{background:rgba(0,0,0,.1)}}
html[data-pphtml-scroll] body{height:calc(%Hpx - var(--pphtml-mv,0px))!important;min-height:0!important;max-height:none!important;box-sizing:border-box!important;
overflow:hidden!important;scrollbar-width:none;overscroll-behavior:none!important;scroll-behavior:inherit!important;scroll-snap-type:inherit!important;scroll-padding:inherit!important}
html[data-pphtml-scroll~=x] body{overflow-x:auto!important}
html[data-pphtml-scroll~=y] body{overflow-y:auto!important}
html[data-pphtml-scroll~=rel] body{position:relative!important}
html[data-pphtml-scroll] body::-webkit-scrollbar{display:none}
dialog[data-pphtml-modal]{z-index:2147483647!important}
[data-pphtml-line~=before]::before,[data-pphtml-line~=after]::after{all:unset!important;content:""!important;padding-left:.02px!important;margin-left:-.02px!important}
[data-pphtml-spot]{position:fixed!important;left:-60px;top:0;width:10px;height:4px;visibility:hidden;pointer-events:none}
[data-pphtml-backdrop]{position:fixed!important;inset:0!important;display:block!important;margin:0!important;padding:0!important;border:0!important;z-index:2147483646!important}
''') + '</style>')


def size(text, feature):
    """A value of a size test in px (aspect-ratio: as a number), or None."""
    m = re.fullmatch(r'\s*(-?\d*\.?\d+)\s*(?:/\s*(\d*\.?\d+)|([a-z]*))\s*', text.lower())
    if not m or (m[3] or '') not in PX or bool(m[2]) and (feature != 'aspect-ratio' or not float(m[2])):
        return None
    return float(m[1]) / float(m[2]) if m[2] else float(m[1]) * PX[m[3] or '']


class Canvas:
    def __init__(self, width, height):
        self.size = {'width': width, 'height': height, 'aspect-ratio': width / height}
        low, high = sorted((width, height))
        self.unit = {'vw': width, 'vi': width, 'vh': height, 'vb': height, 'vmin': low, 'vmax': high}

    def media(self, query):
        """The size tests of a media query answered for the canvas; the rest of the query stays as it is written."""
        def test(a, op, b):
            return (a < b - 1e-9 if op == '<' else a > b + 1e-9 if op == '>' else a <= b + 1e-9 if op == '<=' else a >= b - 1e-9 if op == '>=' else abs(a - b) < 1e-9)

        def answer(m):
            name = (m[2] or m[6]).lower()
            if name == 'orientation':
                want = (m[3] or '').lower()
                if m[1] or want not in ('portrait', 'landscape'):
                    return m[0]
                ok = want == ('portrait' if self.size['height'] >= self.size['width'] else 'landscape')
            elif m[2] and m[3] is None:
                if m[1]:
                    return m[0]
                ok = True
            else:
                turned = {'<': '>', '>': '<', '<=': '>=', '>=': '<='}
                tests = [({'min': '>=', 'max': '<='}.get((m[1] or '').lower(), '='), m[3])] if m[2] else \
                    [(turned.get(m[5], m[5]), m[4]), (m[7], m[8])]
                values = [(op, size(v, name)) for op, v in tests if op]
                if not values or any(v is None for _, v in values):
                    return m[0]
                ok = all(test(self.size[name], op, v) for op, v in values)
            return '(min-width:0px)' if ok else '(min-width:100000px)'
        return FEATURE.sub(answer, query)

    def css(self, text):
        """A style sheet with lengths of the window in px of the canvas and its @media rules answered."""
        text = LENGTH.sub(lambda m: m[0] if m[1] is None else f'{float(m[1]) * self.unit[m[2].lower()] / 100:g}px', text)
        text = RULE.sub(lambda m: m[0] if m[1] is None else m[1] + self.media(m[2]), text)
        return SHEET.sub(lambda m: m[1] + base64.b64encode(self.css(base64.b64decode(m[2]).decode('utf-8', 'replace')).encode()).decode(), text)

    def tag(self, text):
        text = STYLE_ATTR.sub(lambda m: m[1] + ('"%s"' % self.css(m[2]) if m[2] is not None else "'%s'" % self.css(m[3])), text)
        return MEDIA_ATTR.sub(lambda m: m[1] + '"' + self.media(next(v for v in m.groups()[1:] if v is not None)) + '"', text)


def attributes(tag):
    """[[name, value], ...] of a start tag, the first of each name."""
    found = {}
    for m in ATTRIBUTE.finditer(re.sub(r'^<[\w:-]+|/?>$', '', tag)):
        found.setdefault(m[1].lower(), entities.unescape(next((v for v in m.groups()[1:] if v is not None), '')))
    return [[k, v] for k, v in found.items()]


def insert_early(doc, snippet):
    """Puts markup before the first script of the page: after <meta charset>, <head>, <html> or the doctype."""
    bare = re.sub(r'<!--[\s\S]*?-->', lambda m: ' ' * len(m[0]), doc)
    first = re.search(r'<script\b', bare, re.I)
    end = first.start() if first else len(doc)
    for pattern in (r'<meta\b[^>]*\bcharset\b[^>]*>', r'<head\b[^>]*>', r'<html\b[^>]*>', r'<!doctype\b[^>]*>'):
        at = re.search(pattern, bare[:end], re.I)
        if at:
            return doc[:at.end()] + snippet + doc[at.end():]
    return snippet + doc


def own_faces(css, fonts):
    """Takes the @font-face rules with the font inside out of a style sheet: the block refuses such addresses."""
    def face(m):
        rule = declarations(m[1])
        data = re.search(r'data:[^,"\')]*;base64,([A-Za-z0-9+/=]+)', rule.get('src', ''))
        if not data:
            return m[0]
        fonts.append([rule.get('font-family', '').strip('"\' '), data[1],
                      {k: rule[n] for k, n in (('weight', 'font-weight'), ('style', 'font-style'), ('stretch', 'font-stretch'), ('unicodeRange', 'unicode-range')) if n in rule}])
        return ''
    return FACE.sub(face, css)


def document(doc, width, height, points, slide, deck, faces=(), state=''):
    """The block's document. doc: the page with its files inside; width, height: its canvas; points: the width of its area on
    the slide; slide: its width and height; deck: {id, n, total}; faces: fonts for it; state: what it saved in the presentation."""
    canvas, own, scripts, fonts = Canvas(width, height), {}, [], [[f['family'], f['data'], {'weight': f['weight']}] for f in faces]

    def token(m):
        if m[1]:
            kind = m[2].lower()
            if kind == 'script':        # block-shim.js runs it when the styles are there, with its attributes, where the mark is
                about = attributes(m[1])
                text = CLOCK.sub(lambda c: c[1] + 'IhFrame' if c[1] else c[0], m[3]) if re.search(r'^$|javascript|ecmascript|^module$', dict(about).get('type', ''), re.I) else m[3]
                scripts.append(1)
                return f'<template data-pphtml-at="{len(scripts)}"></template><script>__ihRun({len(scripts)},{js(about)},{js(text)})</script>'
            return canvas.tag(m[1]) + (canvas.css(own_faces(m[3], fonts)) if kind == 'style' else m[3]) + m[4]
        if not m[5]:
            return m[0]
        text, name = canvas.tag(m[0]), m[5].lower()
        if name in ('html', 'body'):
            own.setdefault(name, attributes(text))
        return text + '<i data-pphtml-body></i>' * (name == 'body')        # where the body begins (block-shim.js)
    doc = TOKEN.sub(token, doc)

    start = asset('block-shim.js').replace('__BLOCK__', js({'deck': deck, 'width': points, 'slide': slide, 'fonts': fonts}))
    stage = asset('block-stage.js').replace('__SIZE__', f'{width},{height}').replace('__OWN__', js(own))
    head = STAGE.replace('%W', str(width)).replace('%H', str(height)) + '<script>/* ppt-html fit stage */' + stage + '</script>'
    saved = f'window.__ihState={js(state)};' if state else ''
    return insert_early(doc, f'<script>{saved}{asset("keys.js")}{start}</script>{head}')
