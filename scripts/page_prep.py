"""A page and everything it uses, as one document. Python 3.9+, standard library only.

In a browser a page has its folder next to it and the internet around it. In a presentation it has nothing but itself (in
PowerPoint for Mac not even the internet). So everything it uses is put inside it:

- what markup and style sheets name, also through <base href>, an address from the root of a site, <use href="icons.svg#id">,
  a page in an <iframe>, srcset without src, a style sheet that is switched on late, <script defer src>;
- files that scripts ask for while the page runs (fetch, img.src, new Worker, "icons/" + name + ".png"): a table that
  assets/js/files.js serves;
- modules that scripts import, also by a name of an import map: an import map of the page (assets/js/modules.js).

An address of the internet is fetched once, while the deck is made. What cannot be had is listed (missing, external)."""

import base64
import codecs
import json
import os
import re
import ssl
import threading
from html import unescape
from http.client import HTTPException
from unicodedata import normalize
from urllib.error import HTTPError
from urllib.parse import parse_qs, quote, unquote, urljoin, urlsplit
from urllib.request import Request, urlopen
from zlib import crc32

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
IC = re.I
HEAD_OPEN, HEAD_CLOSE, TAIL_OPEN, TAIL_CLOSE = '<!--ih:head-->', '<!--/ih:head-->', '<!--ih:tail-->', '<!--/ih:tail-->'
OLD_META = '<meta http-equiv="X-UA-Compatible" content="IE=edge"><meta charset="utf-8">'      # decks up to 3.7
WEB_LIMIT = 30 << 20
FOLDER_FILES, FOLDER_BYTES = 300, 24 << 20      # what comes in through the start of an address

MIME = {ext: kind for kind, names in {
    'image/png': 'png apng', 'image/jpeg': 'jpg jpeg jfif pjpeg pjp', 'image/avif': 'avif', 'image/x-icon': 'cur ico', 'image/gif': 'gif',
    'image/svg+xml': 'svg', 'image/bmp': 'bmp', 'image/webp': 'webp', 'font/woff': 'woff', 'font/woff2': 'woff2', 'font/ttf': 'ttf', 'font/otf': 'otf',
    'video/mp4': 'mp4 m4v', 'video/webm': 'webm', 'video/ogg': 'ogv', 'video/quicktime': 'mov', 'audio/mpeg': 'mp3', 'audio/wav': 'wav',
    'audio/ogg': 'ogg oga opus', 'audio/mp4': 'm4a', 'audio/aac': 'aac', 'audio/flac': 'flac', 'audio/webm': 'weba', 'text/vtt': 'vtt'}.items() for ext in names.split()}
FILES = {**MIME, **{ext: kind for kind, names in {      # ... and what a page may ask for while it runs
    'application/json': 'json', 'application/geo+json': 'geojson', 'application/manifest+json': 'webmanifest', 'text/csv': 'csv',
    'text/tab-separated-values': 'tsv', 'text/plain': 'txt text glsl frag vert wgsl yaml yml srt', 'text/markdown': 'md markdown',
    'application/xml': 'xml gpx kml', 'text/html': 'html htm', 'text/javascript': 'js mjs', 'text/css': 'css', 'application/wasm': 'wasm',
    'model/gltf+json': 'gltf', 'model/gltf-binary': 'glb', 'application/octet-stream': 'bin dat', 'application/pdf': 'pdf'}.items() for ext in names.split()}}


FACE = re.compile(r'@font-face\s*\{([^}]*)\}', IC)
_DECLARATION = re.compile(r'''([\w-]+)\s*:\s*((?:[^;"'(]+|"[^"]*"|'[^']*'|\((?:[^()"']+|"[^"]*"|'[^']*')*\)?)+)''')


def declarations(rule):
    """{property: value} of a CSS rule; the address of a file inside the page has a semicolon of its own."""
    return {k.lower(): v.strip() for k, v in _DECLARATION.findall(rule)}


# ---------------------------------------------------------------- pieces of a page

class Seg:
    """kind: 0 markup, 1 comment, 2 script, 3 style. text: the whole of it, or what stands between open and close."""
    file = ''

    def __init__(self, kind, text, open_tag='', close_tag=''):
        self.kind, self.text, self.open, self.close = kind, text, open_tag, close_tag


# a run without "<" at a time: an embedded font or a table of files is megabytes long
_SEG = re.compile(r'<!--[^-]*(?:-(?!->)[^-]*)*-->|(<(script|style)(?![\w-])[^>]*>)([^<]*(?:<(?!/\2\s*>)[^<]*)*)(</\2\s*>)', IC)


def split(html):
    segs, at = [], 0
    for m in _SEG.finditer(html):
        if m.start() > at:
            segs.append(Seg(0, html[at:m.start()]))
        segs.append(Seg(2 if m[2].lower() == 'script' else 3, m[3], m[1], m[4]) if m[1] else Seg(1, m[0]))
        at = m.end()
    return segs + [Seg(0, html[at:])] if at < len(html) else segs


def join(segs):
    return ''.join(s.open + s.text + s.close for s in segs)


def attr(tag, name):
    m = re.search(r'\s' + name + r'''\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))''', tag, IC)
    return next(v for v in m.groups() if v is not None) if m else None


def has_flag(tag, name):
    return re.search(r'\s' + name + r'(?=[\s=>/])', re.sub(r'''"[^"]*"|'[^']*\'''', '""', tag), IC) is not None


def drop_attr(tag, *names):
    return re.sub(r'\s(?:' + '|'.join(names) + r''')(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?(?=[\s>/])''', '', tag, flags=IC)


def set_attr(tag, name, value):
    return re.sub(r'(\s' + re.escape(name) + r'''\s*=\s*)(?:"[^"]*"|'[^']*'|[^\s>]+)''', lambda m: m[1] + '"' + value + '"', tag, flags=IC)


def decode_attr(s):
    return re.sub(r'&(?:#\d+|#x[\da-f]+|[a-z]\w*);', lambda m: unescape(m[0]), s, flags=IC)        # "?a=1&copy=2" has none


def encode_attr(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')


def js(value):
    """A value as JavaScript, safe inside a <script>."""
    text = json.dumps(value, ensure_ascii=False).replace('</', '<\\/').replace('<!--', '<\\u0021--').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    return re.sub('<(?=script)', '\\\\u003c', text, flags=IC)


def b64(data):
    return base64.b64encode(data.encode('utf-8', 'replace') if isinstance(data, str) else data).decode('ascii')


# ---------------------------------------------------------------- files and web addresses
# A "path" is a file of this computer or an address that starts with http.

_web, _down, _gate = {}, set(), threading.Lock()


def is_web(path):
    return re.match(r'https?://', path, IC) is not None


def web(url):
    """(type, charset, bytes) of an address of the internet, fetched once per run; None when it cannot be had."""
    with _gate:
        entry = _web.setdefault(url, [threading.Lock()])
    with entry[0]:
        if len(entry) == 1:
            entry.append(_fetch(url))
    return entry[1]


def _fetch(url):
    parts = urlsplit(url)
    if parts.netloc.lower() == 'fonts.googleapis.com':      # what the skill has itself is not fetched (fonts.py)
        from fonts import packed
        wanted = [f.split(':')[0].lower() for f in parse_qs(parts.query.replace('|', '&family=')).get('family', [])]
        if wanted and all(name in packed() for name in wanted):
            return 'text/css', 'utf-8', b''
    if parts.netloc in _down:
        return None
    try:
        tls = ssl.create_default_context()
        if not tls.cert_store_stats()['x509_ca'] and os.path.isfile('/etc/ssl/cert.pem'):       # Python from python.org on a Mac
            tls.load_verify_locations('/etc/ssl/cert.pem')
        with urlopen(Request(quote(url, safe="%/:=&?~#+!$,;'@()*[]|"), headers={'User-Agent': 'ppt-html'}), timeout=15, context=tls) as answer:
            data = answer.read(WEB_LIMIT + 1)
            return (answer.headers.get_content_type(), answer.headers.get_content_charset(), data) if len(data) <= WEB_LIMIT else None
    except HTTPError:
        return None
    except (OSError, ValueError, HTTPException):
        _down.add(parts.netloc)
        return None


def inert(url):
    return re.match(r'\s*(data:|#|javascript:|mailto:|tel:|about:|blob:|\{\{)|\s*$', url, IC) is not None


def bare(url):
    """An address without ?query and #part, its %xx read."""
    u = re.split(r'[?#]', url.strip())[0]
    try:
        return unquote(u, errors='strict').replace('\\', '/')
    except (UnicodeDecodeError, ValueError):
        return u.replace('\\', '/')


def locate(url, base):
    """The path that an address of a page in the folder base means. "/assets/app.js" is an address from the root of a web
    site (what bundlers write): that root is the folder of the page or one of those above it, the nearest that has the file."""
    u = url.strip()
    if u.startswith('//'):
        u = 'https:' + u
    if is_web(u) or is_web(base):
        return urljoin(base, u).split('#')[0]
    if u[:5].lower() == 'file:':
        u = ('' if os.name == 'nt' else '/') + re.sub(r'^file:/+', '', u, flags=IC)
    u = bare(u)
    try:
        if u.startswith('/') and not u.startswith('//'):
            above, tries = base, []
            for _ in range(6):
                tries.append(os.path.abspath(os.path.join(above, u.lstrip('/'))))
                above = os.path.dirname(above)
            tries.append(os.path.abspath(u))
            return next((t for t in tries if os.path.isfile(t)), tries[0])
        path = os.path.abspath(os.path.join(base, u))
        if not os.path.isfile(path):        # a .zip made on a Mac has the Hangul of its names in pieces
            at = base
            for part in os.path.relpath(path, base).split(os.sep):
                at = next((p for p in (os.path.join(at, normalize(form, part)) for form in ('NFC', 'NFD')) if os.path.exists(p)), os.path.join(at, part))
            path = os.path.abspath(at)
        own = os.path.join(ASSETS, 'kit', os.path.basename(path))       # a page taken out of assets/templates finds the kit from everywhere
        return own if '/kit/' in '/' + u and os.path.isfile(own) and not os.path.isfile(path) else path
    except (ValueError, OSError):
        return None


def there(path):
    try:
        return path is not None and (web(path) is not None if is_web(path) else os.path.isfile(path))
    except (ValueError, OSError):
        return False


def folder(path):
    return urljoin(path, '.') if is_web(path) else os.path.dirname(path)


def leaf(path):
    return re.split(r'[\\/]', re.split(r'[?#]', path)[0] if is_web(path) else path)[-1]


def kind_of(path, table=FILES):
    """The type of a file that can be put inside a page, or None."""
    name = leaf(path)
    kind = table.get(name.rsplit('.', 1)[1].lower()) if '.' in name else None
    if not kind and is_web(path) and web(path) and web(path)[0].split('/')[0] in ('image', 'font', 'audio', 'video'):
        kind = web(path)[0]
    return kind


def read(path):
    if is_web(path):
        return web(path)[2]
    with open(path, 'rb') as file:
        return file.read()


# Encoding names as browsers read them, where Python's codec of that name reads less
_LABELS = {**dict.fromkeys('euc-kr euckr ks_c_5601-1987 ks_c_5601-1989 ksc5601 ksc_5601 korean cseuckr windows-949 x-windows-949'.split(), 'cp949'),
           **dict.fromkeys('iso-8859-1 iso8859-1 iso_8859-1 latin1 l1 ascii us-ascii'.split(), 'cp1252'),
           **dict.fromkeys('shift_jis shift-jis sjis x-sjis windows-31j'.split(), 'cp932'), **dict.fromkeys('gb2312 gb_2312-80 x-gbk'.split(), 'gbk')}


def codec_of(label):
    label = (label or '').strip().lower()
    try:
        return codecs.lookup(_LABELS.get(label, label)).name
    except LookupError:
        return None


def text_of(data, charset=None, fallback=None):
    """Text by its byte order mark, else by the charset that is given for it or its own @charset, else UTF-8, else in the
    encoding of the page; None when it is none of them."""
    for mark, codec in ((b'\xff\xfe', 'utf-16-le'), (b'\xfe\xff', 'utf-16-be'), (b'\xef\xbb\xbf', 'utf-8')):
        if data.startswith(mark):
            return data[len(mark):].decode(codec, 'replace')
    own = re.match(rb'''@charset\s+["']([\w-]+)["']''', data[:64], IC)
    codec = codec_of(charset or own and own[1].decode())
    if codec and codec != 'utf-8':
        return data.decode(codec, 'replace')
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode(fallback, 'replace') if fallback else None


def read_text(path, charset=None, fallback=None):
    text = text_of(read(path), charset or (web(path)[1] if is_web(path) else None), fallback)
    if text is None:
        raise ValueError(f'{leaf(path)}: is not UTF-8 text; save it as UTF-8')
    return text


def read_page(path):
    """(text, encoding) of a page; encoding: the codec of a page that is not UTF-8 (its linked files are read with it)."""
    data = read(path)
    m = re.search(rb'''<meta[^>]+charset\s*=\s*["']?\s*([\w-]+)''', data[:4096], IC)
    codec = codec_of(m[1].decode()) if m and data[:2] not in (b'\xff\xfe', b'\xfe\xff') and data[:3] != b'\xef\xbb\xbf' else None
    if codec and codec != 'utf-8':
        return data.decode(codec, 'replace'), codec
    return read_text(path), None


# ---------------------------------------------------------------- a page with its files

_scripts = {}


def asset(name):
    """A script of assets/js in one line, without its comments."""
    if name not in _scripts:
        with open(os.path.join(ASSETS, 'js', name), encoding='utf-8') as file:
            text = re.sub(r'(?:^|(?<=[ \t]))[ \t]*//(?:[ \t].*)?$|^[ \t]*/\*[\s\S]*?\*/[ \t]*$', '', file.read().replace('\r', ''), flags=re.M)
        _scripts[name] = re.sub(r'\s*\n\s*', ' ', text).strip().replace('</script', '<\\/script')
    return _scripts[name]


# a comment, a font, an @import (its address, what follows it), url(...), a string: a comment and a string name no file
_CSS = re.compile(r'/\*[\s\S]*?\*/|(@font-face\s*\{[^}]*\})'
                  r'''|@import\s+(?:url\(\s*)?(?:"([^"]+)"|'([^']+)'|([^"')\s]+))\s*\)?([^;]*)(?:;|\Z)'''
                  r'''|url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"']*))\s*\)'''
                  r'''|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*\'''', IC)
_URL = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"']*))\s*\)''', IC)
# a text in quotes, from every quote on: one in a comment or a pattern before it does not count then
_TEXTS = re.compile(r'''(?="([^"\\\n]*(?:\\.[^"\\\n]*)*)"|'([^'\\\n]*(?:\\.[^'\\\n]*)*)'|`([^`\\\n]*(?:\\.[^`\\\n]*)*)`)''')
_ESCAPED = re.compile(r'\\(?:u([\da-fA-F]{4})|x([\da-fA-F]{2})|(.))')
# a tag, and which of those that name a file; a quote is one only behind "="
_TAG = re.compile(r'''<(?:(link|base|use|iframe|img|/?picture|source|video|audio|input|image|embed|track|object|body|table|t[rdh])(?![\w-])|[a-z/])[^>=]*(?:=(?:\s*"[^"]*"|\s*'[^']*'|(?!\s*["']))[^>=]*)*>''', IC)
_WITHIN = re.compile(r'''(?:=\s*\\?["']|\b(?:src|href|poster|data)\s*=|\burl\(\s*\\?["']?)(?=([^"'`\s<>\\():]{2,260}))''', IC)      # in markup and styles that a script writes
_OPENS = re.compile(r'createObjectURL|XMLHttpRequest|\bfetch\s*\(')       # what the block of PowerPoint for Mac refuses to a page (files.js)
_PICTURE = re.compile(rb'\x89PNG|\xff\xd8\xff|GIF8|RIFF....WEBP|....ftypavif', re.S)
_REFRESH = re.compile(r'''<meta\b[^>]*http-equiv\s*=\s*["']?refresh[^>]*>''', IC)
_IMPORTS = [re.compile(r'''(?<![\w$.])((?:import|export)(?:[\w$*{},\s]|//.*|/\*[\s\S]*?\*/)*?\bfrom\s*|import\s*)(["'])([^"'\n]+)\2'''),
            re.compile(r'''(?<![\w$.])(import\s*\(\s*(?:/\*[\s\S]*?\*/\s*)*)(["'`])([^"'`\n$]+)\2(?=\s*[,)])''')]
# import() with two arguments, for modules.js: in a script of its own, because an older browser refuses the whole script
_START = '<script>window.__ihImport2=(u,o)=>import(u,o)</script><script>'
_MAP = ('<script>window.__ihMap=%s;(function(s){s.type="importmap";s.textContent=JSON.stringify({imports:window.__ihMap,scopes:%s});'
        'document.currentScript.after(s)})(document.createElement("script"))</script>')
_CHECK = {'ih-file/ok': 'data:text/javascript,export default 1'}        # modules.js looks whether the browser uses the map


def first(m, *groups):
    return next((m[g] for g in groups if m[g] is not None), None)


class Prep:
    """doc: the page with its files inside. missing: files that are not there; external: web addresses that stay outside;
    notes: what else has to be said. old: it has no doctype, and a browser lays it out by its old rules."""
    old = False

    def __init__(self, text, base='', fallback=None, inner=False):
        self.missing, self.external, self.notes = [], [], []
        self.fallback, self.inner = fallback, inner
        self.base, self.files, self.modules, self.imports, self.tried, self.sprites = base, {}, {}, {}, set(), {}
        self.count = self.bytes = 0
        self.opens = None
        text = re.sub('[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text.replace('\r\n', '\n').replace('\r', '\n'))
        self.doc = self._page(split(strip_harness(text)), base)

    @staticmethod
    def _once(items, item):
        if item not in items:
            items.append(item)

    def have(self, url, base, what):
        """The path behind an address of the page, when there is something; otherwise it is written down as missing or external."""
        path = locate(url, base)
        if there(path):
            return path
        if path and is_web(path):
            self._once(self.external, path)
        else:
            self._once(self.missing, f'{url.strip()} ({what})')
        return None

    def text(self, path, charset=None):
        return read_text(path, charset, self.fallback)

    def inside(self, url, base, what):
        """The data: address of a picture, sound, video or font; None: the address stays as it is."""
        path = None if inert(url) else self.have(url, base, what)
        if not path:
            return None
        kind = kind_of(path, MIME) or ('image/png' if _PICTURE.match(read(path)) else None)        # without an ending: the browser looks itself
        if not kind:
            if not path.lower().endswith('.eot'):       # only Internet Explorer has asked for that: the next font of the list counts
                self._once(self.notes, f'{url.strip()} ({what}): a type of file that cannot be put inside a page')
            return None
        return f'data:{kind};base64,{b64(read(path))}'

    # -------------------------------------------- style sheets

    def css(self, css, base, what='css url', quote='"', imports=True, depth=0):
        def token(m):
            if m[1]:        # fonts of the internet are looked at when the characters of the page are known (fonts.py)
                return _URL.sub(lambda u: address(u, first(u, 1, 2, 3), lambda a: locate(a, base) if is_web(locate(a, base) or '') else self.inside(a, base, 'font')), m[1])
            if m[5] is not None:
                return imported(m, first(m, 2, 3, 4), m[5].strip()) if imports else m[0]
            return address(m, first(m, 6, 7, 8), lambda a: self.inside(a, base, what))

        def address(m, url, find):
            found = None if url is None or inert(url) else find(url)
            return f'url({quote}{found}{quote})' if found else m[0]

        def imported(m, url, rest):
            path = None if inert(url) or depth > 4 else self.have(url, base, '@import')
            if not path:
                return m[0]
            sheet = self.css(self.text(path), folder(path), depth=depth + 1)
            how = re.match(r'(layer\b(?:\(([^)]*)\))?)?\s*(?:supports\(((?:[^()]|\([^()]*\))*)\))?\s*(.*)', rest, IC | re.S)
            for rule, given, what in (('@media', how[4], how[4]), ('@supports', how[3], f'({how[3]})'), ('@layer', how[1], how[2] or '')):
                sheet = f'{rule} {what}{{{sheet}}}' if given else sheet
            return sheet
        if 'image-set(' in css:         # image-set("a.avif" type("image/avif"), "a.png" 1x): a text there is an address too
            css = re.sub(r'(image-set\()((?:[^()]|\([^()]*\))*)', lambda m: m[1] + re.sub(r'\w+\([^()]*\)|("[^"]+"|\'[^\']+\')', lambda t: f'url({t[1]})' if t[1] else t[0], m[2]), css)
        return _CSS.sub(token, css)

    # -------------------------------------------- markup

    def markup(self, text, base):
        def link(m):
            tag, rel, late = m[0], (attr(m[0], 'rel') or '').lower(), decode_attr(attr(m[0], 'onload') or '')
            # also <link rel="preload" as="style" onload="this.rel='stylesheet'">, a sheet that is switched on when it has come
            if 'stylesheet' not in rel and not re.search(r'''\brel\s*=\s*["']stylesheet''', late, IC):
                return '' if 'icon' in rel or rel in ('manifest', 'preload', 'modulepreload', 'prefetch', 'preconnect', 'dns-prefetch') else tag
            url = decode_attr(attr(tag, 'href') or '')
            path = None if inert(url) else self.have(url, base, 'style sheet')
            if not path:
                return tag
            css = self.css(self.text(path, attr(tag, 'charset')), folder(path))
            if 'alternate' in rel or has_flag(tag, 'disabled'):     # off until the page switches it on: it stays a link
                return set_attr(tag, 'href', 'data:text/css;charset=utf-8;base64,' + b64(css))
            then = re.search(r'''\bmedia\s*=\s*["']([^"']*)["']''', late, IC)       # <link media="print" onload="this.media='all'">
            media = then[1] if then else attr(tag, 'media')
            return '<style' + (f' media="{media}"' if media and media.strip().lower() != 'all' else '') + '>\n' + css.replace('</style', '<\\/style') + '\n</style>'

        def use(m):         # browsers do not follow <use> into a data: address: the file goes into the page once
            tag = m[0]
            for name in ('href', 'xlink:href'):
                url = decode_attr(attr(tag, name) or '')
                path = None if inert(url) or '#' not in url else self.have(url, base, f'<use {name}>')
                if path and path not in self.sprites:
                    self.sprites[path] = ''
                    self.sprites[path] = self.markup(re.sub(r'<\?xml[\s\S]*?\?>|<!DOCTYPE[^>]*>|<!--[\s\S]*?-->', '', self.text(path), flags=IC).strip(), folder(path))
                if path:
                    tag = set_attr(tag, name, url[url.index('#'):])
            return tag

        def frame(m):       # a page in a frame: the frame gets the whole page, prepared the same way
            tag, url = m[0], decode_attr(attr(m[0], 'src') or '')
            if inert(url) or attr(tag, 'srcdoc') is not None or self.inner:
                return tag
            path = locate(url, base)
            if path and is_web(path):
                self._once(self.external, path)
                return tag
            path = self.have(url, base, '<iframe src>')
            if not path:
                return tag
            if not re.search(r'\.x?html?$', path, IC):
                data = self.inside(url, base, '<iframe src>')
                return set_attr(tag, 'src', data) if data else tag
            text, codec = read_page(path)
            page = Prep(text, folder(path), codec, inner=True)
            for mine, its in ((self.missing, page.missing), (self.external, page.external)):
                mine.extend(x for x in its if x not in mine)
            return drop_attr(tag, 'src')[:-1].rstrip('/') + ' srcdoc="' + encode_attr('<!DOCTYPE html>\n' + page.doc).replace('<', '&lt;') + '">'

        asked = set()       # by the sources of a <picture>: after one that asks for nothing no browser looks at the others

        def media(m):
            tag, name, sources, wish = m[0], m[1].lower(), decode_attr(attr(m[0], 'srcset') or ''), attr(m[0], 'media')
            if 'picture' in name:
                asked.clear()
            if None in asked and name in ('source', 'img') or sources and (name == 'source' and wish in asked or not re.search('avif|webp|png|jpe?g|gif|svg|bmp|^$', attr(tag, 'type') or '', IC)):
                return '' if name == 'source' else drop_attr(tag, 'src', 'srcset')
            if sources and 'data:' not in sources:          # the largest of its pictures, and what says how large it is on the page
                def width(part):
                    n = re.fullmatch(r'(\d*\.?\d+)[xw]', part[-1], IC)
                    return float(n[1]) if n else 1.0
                best, src = max((p.split() for p in re.split(r',\s+|,(?=\S+\s)', sources) if p.strip()), key=width), attr(tag, 'src')
                data = best[0] != decode_attr(src or '') and self.inside(best[0], base, f'<{name} srcset>')
                if not data and name == 'source':
                    return ''
                tag = set_attr(tag, 'srcset', ' '.join([data, *best[1:]])) if data else tag if src is None else drop_attr(tag, 'srcset')
            if sources and name == 'source':
                asked.add(wish)
            for a in ('data',) if name == 'object' else ('src', 'poster', 'xlink:href', 'href', 'background'):
                data = self.inside(decode_attr(attr(tag, a) or ''), base, f'<{name} {a}>')
                if data:
                    tag = set_attr(tag, a, data)
            return tag

        def style(m):
            inner, q = m[2][1:-1], m[2][0]
            plain = decode_attr(inner)
            done = self.css(plain, base, 'style attribute', '', False) if re.search(r'url\(|image-set\(', inner, IC) else plain
            if done == plain:
                return m[0]
            return m[1] + q + (encode_attr(done).replace("'", '&#39;') if '&' in inner else done) + q
        do = {'link': link, 'base': lambda m: '', 'use': use, 'iframe': frame}
        text = _TAG.sub(lambda m: do.get(m[1].lower(), media)(m) if m[1] else m[0], text)
        return re.sub(r'''(\sstyle\s*=\s*)("[^"]*"|'[^']*')''', style, text, flags=IC)

    # -------------------------------------------- modules

    def linked(self, code, base):
        """A script whose imports of files lead to names of the import map."""
        if 'import' not in code and 'export' not in code:
            return code

        def named(m, late=False):
            name = self.module(m[3].strip(), base)
            return m[0] if name is None else f'__ihImport("{name}"' if late else f'{m[1]}"{name}"'
        # import("./page.js") -> __ihImport("ih-file/1/page.js"): the browser's own import() where the import map is used,
        # the loader of modules.js where it is not
        return _IMPORTS[1].sub(lambda m: named(m, True), _IMPORTS[0].sub(named, code))

    def module(self, name, base):
        """The name in the import map for what an import asks for; None: it is not a file, or not there."""
        start = max((k for k in self.imports if k == name or k.endswith('/') and name.startswith(k)), key=len, default=None)
        path = self.imports[start] + name[len(start):] if start else locate(name, base) if re.match(r'\.{0,2}/|https?://', name) else None
        if not path or not there(path):
            if path and is_web(path):
                self._once(self.external, path)
            return None
        key = os.path.normcase(path) if not is_web(path) else path
        if key not in self.modules:
            kind = kind_of(path) or ('text/javascript' if is_web(path) and 'javascript' in web(path)[0] else None)
            if not kind:
                return None
            entry = self.modules[key] = [f'ih-file/{len(self.modules)}/' + re.sub(r'[^\w.-]', '_', leaf(path) or 'module.js', flags=re.A), '']
            entry[1] = self.data(path, kind)
        return self.modules[key][0]

    # -------------------------------------------- files that scripts ask for while the page runs

    def data(self, path, kind):
        data = read(path)
        if kind.startswith('text/') or kind.endswith('json') or kind == 'application/xml':
            text = text_of(data, web(path)[1] if is_web(path) else None, self.fallback)
            if text is not None:        # what is text in no encoding goes in as it is
                text = self.css(text, folder(path)) if kind == 'text/css' else self.linked(text, folder(path)) if kind == 'text/javascript' else text
                self.opens = self.opens or _OPENS.search(text)
                if not is_web(path) and not re.match(r'\s*<(?:!doctype\s+)?html\b', text, IC):
                    self.search(text)       # a list of pictures names files too; a whole page is another slide, with files of its own
                data, kind = text.encode('utf-8', 'replace'), kind + ';charset=utf-8'
        return f'data:{kind};base64,{b64(data)}'

    def search(self, text):
        """Finds the files that a script (or what it reads) names: in quotes, `img/${name}.png`, <img src=...>, url(...)."""
        for pattern in (_TEXTS, _WITHIN):
            for m in pattern.finditer(text):
                name = m[m.lastindex]
                if 1 < len(name) < 261 and ('.' in name or '/' in name):
                    start, more, _ = (_ESCAPED.sub(lambda e: e[3] or chr(int(e[1] or e[2], 16)), name) if '\\' in name else name).partition('${')
                    self.asked(start, bool(more))

    def asked(self, name, start_only=False):
        """name: a text in quotes that may be the address of a file, or the start of one ("icons/" + name + ".png")."""
        name, base = re.split(r'[?#]', name.strip())[0].replace('\\', '/'), self.base
        if self.inner or not base or is_web(base) or len(name) < 2 or name in self.tried or name.startswith('//') or not re.search(r'[./]', name) or re.search(r'[<>"|*:{}\t]', name):
            return
        self.tried.add(name)
        try:
            if not start_only and re.search(r'[^/]\.[A-Za-z0-9]{1,10}$', name) and kind_of(name):
                path = locate(name, base)
                if there(path):
                    self.files.setdefault(self.key(name), self.data(path, kind_of(path)))
                    return
            where, begins = name.rpartition('/')[0], name.rpartition('/')[2].lower()
            home, below = os.path.normcase(os.path.abspath(base)), os.path.normcase(folder(locate(where + '/x', base)) if where else '')
            # only a folder below that of the page ("./" and "../" would be everything around it)
            if not below.startswith(home.rstrip(os.sep) + os.sep) or not os.path.isdir(below):
                return
            left = 0
            for file in sorted((f for f in os.scandir(folder(locate(where + '/x', base))) if f.is_file() and self.key(f.name).lower().startswith(self.key(begins)) and kind_of(f.name)), key=lambda f: f.name.lower()):
                key, size = self.key(f'{where}/{file.name}'), file.stat().st_size
                if key in self.files:
                    continue
                if self.count >= FOLDER_FILES or self.bytes + size > FOLDER_BYTES:
                    left += 1
                    continue
                self.count, self.bytes = self.count + 1, self.bytes + size
                self.files[key] = self.data(file.path, kind_of(file.name))
            if left:
                self.notes.append(f'a script makes addresses that start with "{name}": {left} files of that folder are not in the page '
                                  f'(at most {FOLDER_FILES} files and {FOLDER_BYTES >> 20} MB). Write the addresses that the page uses in full')
        except (OSError, ValueError, TypeError, RecursionError):
            pass

    def has(self, url):
        """The path of a file or address that the page asked for while the deck was made; None: there is none."""
        path = locate(url, self.base) if self.base or is_web(url) else None
        return path if there(path) else None

    def late(self, url):
        """Its data: address. A module by an address that a script puts together is not one: nothing in the show leads to it."""
        path = self.has(url)
        kind = path and (kind_of(path) or is_web(path) and web(path)[0])
        if not kind or kind == 'text/javascript' and not is_web(path) and re.search(r'^\s*(?:import|export)\b', self.text(path), re.M):
            return None
        return self.data(path, kind)

    @staticmethod
    def key(name):
        """The name of a file in the table; files.js brings what the page asks for into the same form (key there)."""
        parts = []
        for part in bare(name).split('/'):
            if part == '..' and parts and parts[-1] != '..':
                parts.pop()
            elif part not in ('.', ''):
                parts.append(part)
        return normalize('NFC', '/'.join(parts))

    # -------------------------------------------- the whole page

    def _page(self, segs, base):
        for tag in [m for s in segs if s.kind == 0 for m in re.findall(r'<base(?![\w-])[^>]*>', s.text, IC)][:1]:
            href = decode_attr(attr(tag, 'href') or '').strip()
            if not inert(href):     # where the page says its files are
                base = folder(locate(href + 'x' if href.endswith(('/', '\\')) else href, base) or base)
        self.base = base
        for s in segs:
            if self._type(s) == 'importmap':
                try:
                    found = json.loads(s.text)
                    paths = {k: (locate(v + 'x', base) or ' ')[:-1] if k.endswith('/') else locate(v, base) for k, v in found.get('imports', {}).items()}
                    self.imports.update({k: v for k, v in paths.items() if v})
                    s.kind, s.open, s.close, s.text = 1, '', '', ''
                    self.scopes = found.get('scopes')
                except (ValueError, AttributeError):
                    pass
        out, last = [], []
        for s in segs:
            if s.kind == 1 and re.match(r'<!--\s*saved from url=', s.text, IC):
                continue
            if s.kind == 2:
                src, kind = decode_attr(attr(s.open, 'src') or ''), self._type(s)
                script = kind == 'module' or not kind or 'javascript' in kind or 'ecmascript' in kind
                if not inert(src):
                    # <script defer src> runs when the page has been read; written into the page it would run where it stands
                    late = script and kind != 'module' and has_flag(s.open, 'defer')
                    path = self.have(src, base, 'script')
                    if path:
                        s.file = path
                        s.text = '\n' + within(self.linked(self.text(path, attr(s.open, 'charset')), folder(path))) + '\n'
                        s.open = drop_attr(s.open, 'src', 'charset', 'integrity', 'crossorigin', 'async')
                    if late:
                        s.open = drop_attr(s.open, 'defer')
                        last.append(s)
                        continue
                elif script:
                    s.text = self.linked(s.text, base)
            elif s.kind == 3:
                s.text = self.css(s.text, base)
            elif s.kind == 0:
                if _REFRESH.search(s.text):
                    s.text = _REFRESH.sub('', s.text)
                    self._once(self.notes, 'goes to another page by itself (<meta http-equiv="refresh">): in a deck it stays on its slide')
                # a content security policy is written for the web server the page comes from: it would refuse what is now inside the page
                s.text = self.markup(re.sub(r'''<!DOCTYPE[^>]*>|<meta\b[^>]*(?:\bcharset\s*=|http-equiv\s*=\s*["']?(?:content-type|x-ua-compatible|content-security-policy))[^>]*>''', '', s.text, flags=IC), base)
            out.append(s)
        if last:
            at = next((i for i in range(len(out) - 1, -1, -1) if out[i].kind == 0 and re.search(r'</body\s*>', out[i].text, IC)), None)
            if at is None:
                out += last
            else:
                cut = [m.start() for m in re.finditer(r'</body\s*>', out[at].text, IC)][-1]
                out[at:at + 1] = [Seg(0, out[at].text[:cut])] + last + [Seg(0, out[at].text[cut:])]
        for s in out:
            if s.kind == 2:
                self.search(s.text)
            elif s.kind == 0:       # data-src="img/a.png", data-list='["a.json"]', onclick="big.src = 'img/b.png'", hx-get="part.html"
                for m in re.finditer(r'''\s(?:data-|hx-|on)[\w-]+\s*=\s*(?:"([^"]{2,})"|'([^']{2,})')''', s.text, IC):
                    value = decode_attr(first(m, 1, 2))
                    self.asked(value)
                    self.search(value)
        # A module script starts with a mark: "import.meta;" is nothing in a module and an error in a plain script. The content
        # block of PowerPoint puts the scripts of a page in as plain ones; there the mark stops it and modules.js runs it.
        marked = [s for s in out if self._type(s) == 'module' and not attr(s.open, 'src') and s.text.strip()]
        for i, s in enumerate(marked):
            # what a bundler splits off imports the page's own script: that one runs once, for the page and for them
            again = self.modules.get(s.file if is_web(s.file) else os.path.normcase(s.file))
            s.text = f'/*ih-m{i}*/import.meta;' + (f'import "{again[0]}";' if again else s.text)
        doc = join(out).strip()
        if any(self.sprites.values()):
            doc = insert(doc, r'<body\b[^>]*>', '<div style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true" data-noshape>' + ''.join(self.sprites.values()) + '</div>')
        block = file_table(self.files, self.opens or _OPENS.search(doc))
        named = {k: self.module(k, base) if not k.endswith('/') and not is_web(v) else None for k, v in self.imports.items()}
        if self.modules or marked or self.imports:
            inside = {name: address for name, address in self.modules.values()}
            table = {**{k: inside[named[k]] if named[k] else v for k, v in self.imports.items() if named[k] or is_web(v)}, **inside, **_CHECK}
            block += (_MAP % (js(table), js(self.scopes or {})) if self.modules or self.imports else '') + _START + asset('modules.js') + '</script>'
        return insert(doc, r'<head\b[^>]*>', block) if block else doc

    scopes = None

    @staticmethod
    def _type(seg):
        return (attr(seg.open, 'type') or '').strip().lower() if seg.kind == 2 else None


def within(code):
    """The text of a script file as it can stand in a page, where </script> ends it and <!-- before <script> hides its end."""
    code = re.sub('</script', r'<\\/script', re.sub(r'\A\s*<!--', '//', code), flags=IC)
    return code.replace('<!--', r'\x3C!--') if re.search(r'<!--[\s\S]*<script', code, IC) else code


def file_table(files, blobs=False):
    """The script that hands files out to the page: {address: data: address}, and on the Mac what URL.createObjectURL made and what an
    address holds itself (data:)."""
    return f'<script>window.__ihFiles=Object.assign(window.__ihFiles||{{}},{js(files)});</script><script>{asset("files.js")}</script>' if files or blobs else ''


def prepare(path):
    text, codec = read_page(os.path.abspath(str(path)))
    page = Prep(text, os.path.dirname(os.path.abspath(str(path))), codec)
    page.old = not re.search('<!doctype', text[:9999], IC)
    return page


# ---------------------------------------------------------------- the finished document

def insert(doc, pattern, text, last=False):
    """Puts text after the first match of a tag in the markup of doc (last: before the last one); without one at the start (end)."""
    segs = split(doc)
    for s in reversed(segs) if last else segs:
        found = list(re.finditer(pattern, s.text, IC)) if s.kind == 0 else None
        if found:
            at = found[-1].start() if last else found[0].end()
            s.text = s.text[:at] + text + s.text[at:]
            return join(segs)
    return doc + text if last else text + doc


def strip_harness(doc):
    """Takes out what an earlier build put around a page."""
    doc = re.sub(r'^\s*<!DOCTYPE[^>]*>\s*', '', doc, flags=IC).rstrip()
    doc = re.sub('(?:' + re.escape(OLD_META) + ')?' + HEAD_OPEN + r'[\s\S]*?' + HEAD_CLOSE, '', doc)
    deck = doc.find('<script>window.__ihDeck=')
    if deck >= 0:       # what comes after it in the same script is somebody's own
        rest = doc[json.JSONDecoder().raw_decode(doc, doc.index('=', deck) + 1)[1]:].lstrip(';')
        doc = doc[:deck] + (rest[9:] if rest.startswith('</script>') else '<script>' + rest)
    return re.sub(TAIL_OPEN + r'[\s\S]*?' + TAIL_CLOSE, '', doc)


# the scripts of the design kit as they came with 3.0 to 3.7
OLD_KIT = {3030253400: 'kit.js', 3591382828: 'kit.js', 1944555050: 'kit.js', 632123035: 'kit-deck.js', 3309656111: 'kit-deck.js', 2020224360: 'kit-deck.js'}


def new_kit(doc):
    """An older kit gives way to the present one, which does not flash when the slides change; one that somebody has changed stays."""
    def newer(m):
        name = OLD_KIT.get(crc32(m[0].replace('\r\n', '\n').strip().encode()))
        return read_text(os.path.join(ASSETS, 'kit', name)) if name else m[0]
    return re.sub(r'(?<=>)\s*/\* ppt-html design kit - (?:behaviour|deck tools)[\s\S]*?(?=</script)', newer, doc)


# what a browser puts into the head of a page that does not say where its body begins
_HEADING = re.compile(r'(?:\s+|<!--[\s\S]*?-->|</?(?:html|head)(?![\w-])[^>]*>|<(?:meta|link)(?![\w-])[^>]*>|<(title|style|script)(?![\w-])[^>]*>[^<]*(?:<(?!/\1\s*>)[^<]*)*</\1\s*>)*', IC)


def whole(doc):
    """The page with <html>, <head> and <body> written out."""
    markup = ''.join(s.text for s in split(doc) if s.kind == 0)
    html, head, body = (re.search(rf'<{tag}(?![\w-])', markup, IC) for tag in ('html', 'head', 'body'))
    if not body:
        at = _HEADING.match(doc).end()
        doc = insert(doc[:at] + ('' if head else '</head>') + '\n<body>\n' + doc[at:], r'</html\s*>', '\n</body>', last=True)
    if not html:
        doc = f'<html>\n{doc}\n</html>'
    return doc if head else insert(doc, r'<html\b[^>]*>', '\n<head>' + ('\n</head>' if body else ''))


def finish(doc, head, tail, css=''):
    """The document for a browser: the prepared page between the scripts of the show."""
    doc = insert(whole(doc), r'<head\b[^>]*>', f'{HEAD_OPEN}<meta charset="utf-8">{head}{HEAD_CLOSE}' + (f'\n<style>\n{css}</style>' if css else ''))
    return '<!DOCTYPE html>\n' + insert(doc, r'</body\s*>', TAIL_OPEN + tail + TAIL_CLOSE, last=True) + '\n'
