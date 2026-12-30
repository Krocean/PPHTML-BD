"""A page as the document of PowerPoint's interactive content block (PowerPoint for Mac).

The block has another window than the slide: 960 CSS pixels wide in the editing view, a little more in the show, and
taller than what is seen. So the page is held at its canvas and scaled (assets/js/block-stage.js), and what the Windows host
does for a page is done by a script inside it (assets/js/block-shim.js)."""

import html as entities
import json
import re
import zlib

from page_prep import FACE, asset, declarations, js

TOKEN = re.compile(r'<!--[\s\S]*?(?:-->|$)|(<(script|style|textarea|title|xmp|noscript)\b(?:"[^"]*"|\'[^\']*\'|[^\'">])*>)([\s\S]*?)(</\2\s*>|$)'
                   r'|<([a-zA-Z][\w:-]*)(?:"[^"]*"|\'[^\']*\'|[^\'">])*>', re.I)
SOUND = re.compile(r'(data:(?:audio|video)/[\w.;=+-]*,)[\w+/=%.-]*')           # PowerPoint for Mac plays neither: a block need not carry them
ATTRIBUTE = re.compile(r'([^\s"\'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'=<>`]+)))?')
# What a script of the page calls by another name there (block-shim.js, which has this pattern too): the clocks (time.js), which PowerPoint
# has nailed down in its document, and the address where it is set. A bare "location =" may be a variable of the page. Comments, regular
# expressions and strings come first: a quote in one of them would turn the rest of a line, which may be a whole library, inside out.
NAMES = re.compile(r'''\/\*[\s\S]*?\*\/|(?<!:)\/\/[^\n]{0,300}'''
                   r'''|(?:(?<=[=(,:;!&|?{}[+>\n])|(?<=[=(,:;!&|?{}[+>] )|(?<=return)|(?<=return ))\/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^\/\\\[\n])+\/'''
                   r'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\b((?:request|cancel)(?=AnimationFrame(?![\w$]))|(?:set|clear)(?=(?:Timeout|Interval)(?![\w$]))|Intersection(?=Observer(?![\w$])))'''
                   r'''|(?<![\w$.])((?:(?:window|self|document|top|parent|globalThis)\.)*)location(?=\.href\s*=(?![=>])|\.(?:assign|reload|replace)\(|(\s*=(?![=>])))''')
# The rules in the layer are weaker than every rule of the page. They say what an element is by itself in Chrome and Edge, where the
# old mode of PowerPoint's document (quirks: tables, forms, the margins at the edge of a cell or of <body>) or WebKit has it otherwise.
STAGE = ('<style>/* ppt-html fit stage */' + re.sub(r'\s*\n\s*', '', '''
html:not([data-pphtml-asked]){width:%Wpx!important;height:%Hpx!important;min-width:0!important;max-width:none!important;min-height:0!important;
max-height:none!important;margin:0!important;overflow:hidden!important;transform-origin:0 0!important}
html[data-pphtml-asked],html[data-pphtml-asked] :is(body,body>*){transition-duration:0s!important;transition-delay:0s!important}
@property --pphtml-b{syntax:"*";inherits:false}
@layer pphtml{table{font:inherit;white-space:inherit;text-align:inherit;color:inherit;border-color:currentcolor}
body{height:fit-content}
html[data-pphtml-long] body{height:auto}
form{margin-block-end:0}
h1{font-size:2em;margin-block:.67em}h2{margin-block:.83em}h3,p,pre,blockquote,ul,ol,dl,menu,dir{margin-block:1em}h4{margin-block:1.33em}h5{margin-block:1.67em}h6{margin-block:2.33em}
:is(ul,ol,dl,menu,dir) :is(ul,ol,dl,menu,dir){margin-block:0}
li{list-style-position:inherit}
dialog,[popover]{border-width:3px}rt{line-height:normal}
details>summary{display:list-item;list-style:inside disclosure-closed}
details[open]>summary{list-style-type:disclosure-open}
[data-pphtml-bare]::-webkit-details-marker{display:none}
button,input,select,textarea{font:calc(40px/3) Arial}
textarea{font-family:monospace}
input{padding:1px 2px}
input:is([type=date],[type=time],[type=datetime-local],[type=month],[type=week]){font-family:monospace;padding:0 0 0 1px}
input:is([type=checkbox],[type=radio],[type=range],[type=file],[type=image]){padding:0}
input[type=checkbox]{margin:3px 3px 3px 4px}
input[type=radio]{margin:3px 3px 0 5px}
button,input:is([type=button],[type=submit],[type=reset]){align-items:normal;padding:1px 6px}
:is(button,input:is([type=button],[type=submit],[type=reset])):enabled{color:light-dark(#000,#fff)}
::placeholder{color:#757575;opacity:1}
textarea,input:not([type=search],[type=color],[type=checkbox],[type=radio],[type=button],[type=submit],[type=reset],[type=image]){box-sizing:content-box}
[data-pphtml-auto]{height:var(--pphtml-tall)}
[data-pphtml-off]{display:none!important}
[data-pphtml-item]{--pphtml-b:list-item;display:list-item;list-style:none;counter-increment:list-item 0}
foreignObject{display:flow-root}
dialog[data-pphtml-modal]{position:fixed;inset-block:0;max-width:calc(100% - 6px - 2em);max-height:calc(100% - 6px - 2em);overflow:auto}
[data-pphtml-backdrop]{background:rgba(0,0,0,.1)}}
html[data-pphtml-handed] body{overflow:visible!important}
html[data-pphtml-scroll] body{height:calc(%Hpx - var(--pphtml-mv,0px))!important;min-height:0!important;max-height:none!important;box-sizing:border-box!important;
overflow:hidden!important;scrollbar-width:none;overscroll-behavior:none!important;scroll-behavior:inherit!important;scroll-snap-type:inherit!important;scroll-padding:inherit!important;
scroll-timeline:--pphtml-y y,--pphtml-x x}
html[data-pphtml-scroll~=x] body{overflow-x:auto!important}
html[data-pphtml-scroll~=y] body{overflow-y:auto!important}
html[data-pphtml-scroll~=rel] body{position:relative!important}
html[data-pphtml-scroll~=col] body>*{flex-shrink:0!important}
html[data-pphtml-scroll] body::-webkit-scrollbar{display:none}
html[data-pphtml-scroll~="::before"] body::before,html[data-pphtml-scroll~="::after"] body::after{top:0!important;bottom:calc(0px - var(--pphtml-more))!important;height:auto!important}
dialog[data-pphtml-modal]{z-index:2147483647!important}
[data-pphtml-under]{z-index:2147483646!important}
[data-pphtml-under~=rel]{position:relative!important}
[data-pphtml-under~=still]{transform:none!important;will-change:auto!important}
:is(dialog:modal,:popover-open){zoom:var(--pphtml-s)!important}
:is(dialog:modal,:popover-open) :is(dialog:modal,:popover-open){zoom:1!important}
svg:not(svg svg)>*{zoom:calc(1/var(--pphtml-v,1))!important}
:is(dialog:modal,:popover-open) svg:not(svg svg)>*{zoom:calc(1/var(--pphtml-v,1)/var(--pphtml-s))!important}
svg[data-marpit-svg]>foreignObject>section{transform:none!important}
[data-pphtml-line~=before]::before,[data-pphtml-line~=after]::after{all:unset!important;content:""!important;padding-left:.02px!important;margin-left:-.02px!important}
[data-pphtml-spot]{position:fixed!important;left:-60px;top:0;width:10px;height:4px;visibility:hidden;pointer-events:none}
[data-pphtml-backdrop]{position:fixed!important;inset:0!important;display:block!important;margin:0!important;padding:0!important;border:0!important;z-index:2147483646!important}
''') + '</style>')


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


def renamed(text, bare=False):
    """The text of a script with NAMES as they are in the block. bare: that of a handler in the markup, which has no variables."""
    def name(m):
        if m[1]:
            return m[1] + 'Ih'
        return m[0] if m[2] is None or m[3] and not m[2] and not bare else f'__ihAt({m[0]})' + '.href' * bool(m[3])
    return NAMES.sub(name, text)


# What lies over a page until it has begun (cover in block-shim.js). It stands in the page itself: no picture of that is without it.
LID = ('<i data-pphtml-lid style="all:unset;position:fixed;left:0;top:0;width:100%%;aspect-ratio:%s;z-index:2147483647;pointer-events:none;background:%s;">'
       '<img decoding="sync" style="all:unset;display:block;width:100%%;height:100%%;visibility:var(--pphtml-seen,%s);" src="%s"></i>')


def packed(doc, height, most=5200000):
    """A document that a block can hold: with more than 5 x 1024 x 1024 letters (UTF-16) of JSON in the file it stays white in PowerPoint
    for Mac. A longer one is compressed, with 15 bits in each letter (assets/js/packed.js opens it), and as high as its canvas from the
    start. None: that is still too much."""
    fits = lambda doc: len(json.dumps(doc, ensure_ascii=False).encode('utf-16-le', 'replace')) // 2 <= most
    if fits(doc):
        return doc
    lid = re.search('<i data-pphtml-lid.*?</i>|$', doc)[0]          # it is seen while the rest is being unpacked
    data = zlib.compress(doc.replace(lid, '', 1).encode('utf-8', 'replace'), 9)
    size, data = len(data), data + bytes(-len(data) % 15)
    letters = [chr(0x3400 + n) for n in range(0x7000)] + [chr(0xAC00 + n) for n in range(0x1000)]
    text = ''.join([letters[n >> k & 0x7FFF] for n in (int.from_bytes(data[i:i + 15], 'big') for i in range(0, len(data), 15)) for k in range(105, -1, -15)])
    doc = f'<!DOCTYPE html><body>{lid}<div style="height:{height}px"></div><script>' + asset('packed.js').replace('__PAGE__', f'"{text}",{size}') + '</script>'
    return doc if fits(doc) else None


def document(doc, width, height, area, slide, deck, faces=(), state='', step=None, look=('', '', False), room=''):
    """The block's document. doc: the page with its files inside; width, height: its canvas; area: its place on the slide (left,
    top, width, height) and slide: the size of that, in points; deck: {id, n, total}; faces: fonts for it; state: what it saved; step: Page.split;
    look: what lies over it until it has begun: the colour of its ground, the address of its finished picture, and whether who turns
    to it too early may see that; room: what is left free around <body> by <html>, which is as wide as the canvas here."""
    own, scripts, fonts = {}, [], [[f['family'], f['data'], {'weight': f['weight']}] for f in faces]
    lid = LID.replace(';', '!important;') % (f'{width}/{height}', look[0], 'visible' if look[2] else 'hidden', look[1]) if look[1] else ''

    def token(m):
        if m[1]:
            kind = m[2].lower()
            if kind == 'noscript':      # its styles would count there
                return ''
            if kind == 'script':        # block-shim.js runs it when the styles are there, with its attributes, where the mark is
                about, text = attributes(m[1]), SOUND.sub(r'\1', m[3])
                if re.search(r'^$|javascript|ecmascript|^module$', dict(about).get('type', ''), re.I):
                    text = renamed(text)
                scripts.append(1)
                return f'<template data-pphtml-at="{len(scripts)}"></template><script>__ihRun({len(scripts)},{js(about)},{js(text)})</script>'
            return m[1] + (own_faces(m[3], fonts) if kind == 'style' else m[3]) + m[4]
        if not m[5]:
            return m[0]
        name = m[5].lower()
        if name in ('video', 'audio', 'source'):
            return SOUND.sub(r'\1', m[0])
        if name in ('html', 'body'):
            own.setdefault(name, attributes(m[0]))
        tag = re.sub(r'(\son[a-z]+\s*=\s*)("[^"]*"|\'[^\']*\')', lambda h: h[1] + h[2][0] + renamed(h[2][1:-1], True) + h[2][0], m[0], flags=re.I)
        to = dict(attributes(tag)).get('href', '').strip() if name in ('a', 'area') else ''
        if re.match(r'(https?|mailto|tel):', to, re.I):        # PowerPoint for Mac does nothing for one outside: block-shim.js says where it goes
            tag = tag[:len(name) + 1] + f' data-pphtml-to="{entities.escape(to)}"' + tag[len(name) + 1:]
        return tag + (lid + '<i data-pphtml-body><a href="#-"></a></i>') * (name == 'body')        # where the body begins, and a link to try (block-shim.js)
    doc = TOKEN.sub(token, doc)

    start = asset('block-shim.js').replace('__NAMES__', NAMES.pattern).replace('__BLOCK__', js({'deck': deck, 'area': area, 'slide': slide, 'fonts': fonts, 'look': look[2]}))
    stage = asset('block-stage.js').replace('__SIZE__', f'{width},{height}').replace('__OWN__', js(own))
    head = STAGE.replace('%W', str(width)).replace('%H', str(height)).replace('</style>', f'html{{padding:{room}!important}}</style>' if room else '</style>') + '<script>/* ppt-html fit stage */' + stage + '</script>'
    saved = (f'window.__ihState={js(state)};' if state else '') + (f'window.__ihStep={js(step)};{asset("step.js")} ' if step else '')
    return insert_early(doc, f'<script>{saved}{asset("time.js")} {asset("keys.js")}{start}</script>{head}')
