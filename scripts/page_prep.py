"""One self-contained document from an HTML page and the local files it uses. Python 3.9+, standard library only.

This is the page preparation of the Mac builder (scripts/portable_pptm.py). It does what the Windows builder
does for the modern engine (scripts/cs/HtmlPrep.cs: Begin(html, folder, true) and FinishModern), step by step
and in the same order, so that one page folder gives the same document from either builder:

- style sheets, scripts, pictures, sound, video and fonts the page links are put inside it (also through
  <base href>, an address from the root of a site, <use href="icons.svg#id">, a local <iframe src>, srcset
  without src, a style sheet that is switched on late, <script defer src>),
- files the page asks for while it runs (fetch, img.src, new Worker ...) go into a table (window.__ihFiles) that
  assets/harness-files.txt serves, and module files that scripts import go into an import map,
- what could not be put inside is listed: notes, missing files, addresses of the internet.

dev/test_html_prep.py prepares the same pages with both and compares the documents.

Where this module differs from HtmlPrep.cs on purpose:
- CSS comments and strings are not read as addresses, and an @import with a condition (a media query, layer(),
  supports()) keeps it: the sheet goes inside the rule's address instead of into the place of the rule.
- An address that is a data: URI already is left alone in <link href> and @import.
- An attribute value is read with its character references decoded (src="a&amp;b.png", url(&quot;a.png&quot;)).
- A linked file that is not UTF-8, in a page that names no encoding, stops the build with the name of the file.
  The Windows builder reads it in the code page of the PC, which a Mac does not have. Such a file among those
  the page loads while it runs goes into the table as its bytes (the Windows builder turns it into UTF-8).
- Pictures are not scaled down or turned upright (no picture codec in the standard library), nothing is checked
  against the rules of the old engine (IE11) and the hints about what costs frames in the slide show
  (HtmlPrep.PerfScan) are not made.
"""

import base64
import codecs
import os
import re
from urllib.parse import unquote

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
IC = re.I
HEAD_OPEN, HEAD_CLOSE, TAIL_OPEN, TAIL_CLOSE = '<!--ih:head-->', '<!--/ih:head-->', '<!--ih:tail-->', '<!--/ih:tail-->'
XUA = '<meta http-equiv="X-UA-Compatible" content="IE=edge"><meta charset="utf-8">'
# What comes in through the start of an address ("icons/" + name + ".png"), per page.
FOLDER_MAX_FILES = 300
FOLDER_MAX_BYTES = 24 * 1024 * 1024


class Prep:
    """A prepared page: doc (the page with its files inside, without a doctype and without a harness), and what
    the build says about it (notes, missing, external)."""

    def __init__(self):
        self.doc = ''
        self.notes = []
        self.external = []
        self.missing = []
        self.inlined_bytes = 0
        self.base_url = None        # <base href> of a web site: relative addresses are that site's
        self.sprites = []           # SVG files that <use> elements point into
        self.sprite_markup = []
        self.unknown = []           # files of a type that is not put inside the page (reported once each)
        self.depth = 0              # 1 = a page shown in an <iframe> of the page
        self.files = []             # files the page loads while it runs: [address as the page writes it, data URI]
        self.file_keys = set()
        self.tried = set()
        self.folder_files = 0
        self.folder_bytes = 0
        self.modules = []           # module files that scripts import: [name in the import map, data URI]
        self.module_names = {}
        self.fallback = None        # the encoding of a page that is not UTF-8: its linked files are read with it


class Seg:
    """A piece of a page. kind: 0 markup, 1 comment, 2 script, 3 style."""

    def __init__(self, kind, text, open_tag='', close_tag=''):
        self.kind = kind
        self.text = text        # whole text (markup, comment) or inner text (script, style)
        self.open = open_tag
        self.close = close_tag


# ---------------------------------------------------------------- pieces of a page

# The same pieces as HtmlPrep.SegRx (<!--[\s\S]*?-->|<script\b[^>]*>[\s\S]*?</script\s*>|<style ...), written so
# that the text of a script or style sheet is taken a run without "<" at a time: an embedded font or a table of
# files is megabytes long.
_SEG = re.compile(r'<!--[^-]*(?:-(?!->)[^-]*)*-->'
                  r'|<script\b[^>]*>[^<]*(?:<(?!/script\s*>)[^<]*)*</script\s*>'
                  r'|<style\b[^>]*>[^<]*(?:<(?!/style\s*>)[^<]*)*</style\s*>', IC)


def split(html):
    segs = []
    pos = 0
    for m in _SEG.finditer(html):
        if m.start() > pos:
            segs.append(Seg(0, html[pos:m.start()]))
        t = m.group(0)
        if t.startswith('<!--'):
            segs.append(Seg(1, t))
        else:
            gt = t.index('>')
            lt = t.rindex('</')
            script = len(t) > 2 and t[1] in 'sS' and t[2] in 'cC'
            segs.append(Seg(2 if script else 3, t[gt + 1:lt], t[:gt + 1], t[lt:]))
        pos = m.end()
    if pos < len(html):
        segs.append(Seg(0, html[pos:]))
    return segs


def join(segs):
    return ''.join(s.open + s.text + s.close if s.kind >= 2 else s.text for s in segs)


def attr(tag, name):
    m = re.search(r'\s' + name + r'''\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))''', tag, IC)
    if not m:
        return None
    return next(v for v in m.groups() if v is not None)


def has_flag(tag, name):
    """True when the start tag has the attribute, with or without a value ("defer", "disabled")."""
    bare = re.sub(r'''"[^"]*"|'[^']*\'''', '""', tag)
    return re.search(r'\s' + name + r'(?=[\s=>/])', bare, IC) is not None


def drop_attr(tag, name):
    return re.sub(r'\s' + name + r'''(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?(?=[\s>/])''', '', tag, flags=IC)


def set_attr(tag, name, value):
    return re.sub(r'(\s' + re.escape(name) + r'''\s*=\s*)(?:"[^"]*"|'[^']*'|[^\s>]+)''',
                  lambda a: a.group(1) + '"' + value + '"', tag, flags=IC)


def attr_decode(s):
    if '&' not in s:
        return s
    for ref, char in (('&quot;', '"'), ('&#34;', '"'), ('&#39;', "'"), ('&apos;', "'"), ('&lt;', '<'), ('&gt;', '>'),
                      ('&amp;', '&')):
        s = s.replace(ref, char)
    return s


def attr_encode(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')


def js_string(s):
    """Text for a <script> string literal (JSON style), safe inside HTML."""
    out = ['"']
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            pass
        elif c == '\t':
            out.append('\\t')
        elif c == '<':
            out.append('\\u003C')
        elif c == '>':
            out.append('\\u003E')
        elif c == '&':
            out.append('\\u0026')
        elif c == '\u2028':
            out.append('\\u2028')
        elif c == '\u2029':
            out.append('\\u2029')
        elif c < ' ':
            out.append('\\u%04X' % ord(c))
        else:
            out.append(c)
    out.append('"')
    return ''.join(out)


def _b64(data):
    return base64.b64encode(data).decode('ascii')


def _utf8(text):
    return text.encode('utf-8', 'replace')


# ---------------------------------------------------------------- reading files

# Encoding names as browsers read them, where a codec of Python under the same name reads less: EUC-KR without the
# syllables that were added later (U+B42C ...), ISO-8859-1 without curly quotes, dashes and the euro sign.
_LABELS = {'euc-kr': 'cp949', 'euckr': 'cp949', 'ks_c_5601-1987': 'cp949', 'ks_c_5601-1989': 'cp949', 'ksc5601': 'cp949',
           'ksc_5601': 'cp949', 'korean': 'cp949', 'cseuckr': 'cp949', 'windows-949': 'cp949', 'x-windows-949': 'cp949',
           'iso-8859-1': 'cp1252', 'iso8859-1': 'cp1252', 'iso_8859-1': 'cp1252', 'latin1': 'cp1252', 'l1': 'cp1252',
           'ascii': 'cp1252', 'us-ascii': 'cp1252', 'shift_jis': 'cp932', 'shift-jis': 'cp932', 'sjis': 'cp932',
           'x-sjis': 'cp932', 'windows-31j': 'cp932', 'gb2312': 'gbk', 'gb_2312-80': 'gbk', 'x-gbk': 'gbk',
           'utf8': 'utf-8'}


def codec_of(label):
    """The codec for an encoding a page names, 'utf-8' for UTF-8, None for a name nothing here reads."""
    label = (label or '').strip().lower()
    name = _LABELS.get(label, label)
    try:
        name = codecs.lookup(name).name
    except LookupError:
        return None
    return 'utf-8' if name in ('utf-8', 'utf_8') else name


def _decode(data, name, charset, fallback, strict):
    if data[:2] == b'\xff\xfe':
        return data[2:].decode('utf-16-le', 'replace')
    if data[:2] == b'\xfe\xff':
        return data[2:].decode('utf-16-be', 'replace')
    if data[:3] == b'\xef\xbb\xbf':
        return data[3:].decode('utf-8', 'replace')
    if not charset:
        # a style sheet may name its encoding in its first line
        m = re.match(r'''@charset\s+["']([\w-]+)["']''', data[:64].decode('ascii', 'replace'), IC)
        if m:
            charset = m.group(1)
    if charset:
        codec = codec_of(charset)
        if codec and codec != 'utf-8':
            return data.decode(codec, 'replace')
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        pass
    if fallback:
        return data.decode(fallback, 'replace')
    if strict:
        raise ValueError(name + ': the file is not UTF-8 text; save it as UTF-8')
    return None


def _bytes(path):
    with open(path, 'rb') as file:
        return file.read()


def read_text(path, charset=None, fallback=None, strict=True):
    """A file the page links, as text: by its byte order mark, else the charset the page gives for it
    (<script charset>, <link charset>) or its own @charset, else UTF-8, else the encoding of the page.
    A file that fits none of them is named in a ValueError (strict) or gives None."""
    return _decode(_bytes(path), os.path.basename(path), charset, fallback, strict)


def read_page(path):
    """(text, encoding) of a page file: UTF-16 / UTF-8 by byte order mark, else the charset the page declares,
    else UTF-8. encoding is the codec of a page that is not UTF-8 (its linked files are read with it), else None."""
    data = _bytes(path)
    name = os.path.basename(path)
    if data[:2] in (b'\xff\xfe', b'\xfe\xff') or data[:3] == b'\xef\xbb\xbf':
        return _decode(data, name, None, None, True), None
    m = re.search(r'''<meta[^>]+charset\s*=\s*["']?\s*([\w-]+)''', data[:4096].decode('ascii', 'replace'), IC)
    if m:
        codec = codec_of(m.group(1))
        if codec and codec != 'utf-8':
            return data.decode(codec, 'replace'), codec
    try:
        return data.decode('utf-8'), None
    except UnicodeDecodeError:
        raise ValueError(name + ': the file is not UTF-8 text; save it as UTF-8, or name its encoding in '
                                '<meta charset>') from None


# ---------------------------------------------------------------- local resources

def is_external(url):
    return re.match(r'\s*(https?:)?//', url, IC) is not None


def is_inert(url):
    return re.match(r'\s*(data:|#|javascript:|mailto:|tel:|about:|blob:|\{\{)', url, IC) is not None or not url.strip()


def local_path(url, base_dir):
    """The file an address of the page means, or None. "/assets/app.js" is an address from the root of a web site
    (what bundlers write by default): here the root is the folder of the page or one of the folders above it, the
    nearest one that has the file."""
    u = url.strip()
    if u[:5].lower() == 'file:':
        u = re.sub(r'^file:/+', '', u, flags=IC)
        if os.name != 'nt':
            u = '/' + u
    q = re.search(r'[?#]', u)
    if q:
        u = u[:q.start()]
    try:
        u = unquote(u, errors='strict')
    except (UnicodeDecodeError, ValueError):
        pass
    u = u.replace('\\', '/')
    try:
        if len(u) > 1 and u[0] == '/' and u[1] != '/':
            rest, folder, first = u.lstrip('/'), base_dir, None
            for _ in range(6):
                if not folder:
                    break
                cand = os.path.abspath(os.path.join(folder, rest))
                if first is None:
                    first = cand
                if os.path.isfile(cand):
                    return cand
                parent = os.path.dirname(folder)
                folder = parent if parent != folder else ''
            top = os.path.abspath(u)
            return top if os.path.isfile(top) else first
        if os.path.isabs(u):
            return os.path.abspath(u)
        return os.path.abspath(os.path.join(base_dir, u))
    except (ValueError, OSError):
        return None


def _is_file(path):
    try:
        return path is not None and os.path.isfile(path)
    except (ValueError, OSError):
        return False


def remote(url, r):
    """An address that is not a file of this computer: a web address, or a relative one under a <base href> of a web site."""
    if is_external(url):
        return True
    return r.base_url is not None and not is_inert(url) and re.match(r'\s*(file:|[a-z]:[\\/])', url, IC) is None


def note_remote(url, r):
    u = url.strip()
    if r.base_url is not None and not is_external(u):
        u = r.base_url.rstrip('/') + '/' + u.lstrip('/')
    if u not in r.external:
        r.external.append(u)


def _extension(path):
    name = re.split(r'[\\/:]', path)[-1]
    dot = name.rfind('.')
    return name[dot:].lower() if dot >= 0 else ''


_MIME = {'.png': 'image/png', '.apng': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.jfif': 'image/jpeg',
         '.pjpeg': 'image/jpeg', '.pjp': 'image/jpeg', '.avif': 'image/avif', '.cur': 'image/x-icon', '.gif': 'image/gif',
         '.svg': 'image/svg+xml', '.bmp': 'image/bmp', '.ico': 'image/x-icon', '.webp': 'image/webp',
         '.woff': 'application/font-woff', '.woff2': 'font/woff2', '.ttf': 'application/x-font-ttf',
         '.otf': 'application/x-font-opentype', '.eot': 'application/vnd.ms-fontobject', '.mp4': 'video/mp4',
         '.m4v': 'video/mp4', '.webm': 'video/webm', '.ogv': 'video/ogg', '.mov': 'video/quicktime', '.mp3': 'audio/mpeg',
         '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.oga': 'audio/ogg', '.opus': 'audio/ogg', '.m4a': 'audio/mp4',
         '.aac': 'audio/aac', '.flac': 'audio/flac', '.weba': 'audio/webm', '.vtt': 'text/vtt'}
# ... and what a page may ask for while it runs
_FILE_MIME = {'.json': 'application/json', '.geojson': 'application/geo+json', '.webmanifest': 'application/manifest+json',
              '.csv': 'text/csv', '.tsv': 'text/tab-separated-values', '.txt': 'text/plain', '.text': 'text/plain',
              '.glsl': 'text/plain', '.frag': 'text/plain', '.vert': 'text/plain', '.wgsl': 'text/plain',
              '.yaml': 'text/plain', '.yml': 'text/plain', '.srt': 'text/plain', '.md': 'text/markdown',
              '.markdown': 'text/markdown', '.xml': 'application/xml', '.gpx': 'application/xml', '.kml': 'application/xml',
              '.html': 'text/html', '.htm': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript',
              '.css': 'text/css', '.wasm': 'application/wasm', '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary',
              '.bin': 'application/octet-stream', '.dat': 'application/octet-stream', '.pdf': 'application/pdf'}


def mime(path):
    """The type of a picture, sound, video or font file that is put inside a page, or None."""
    return _MIME.get(_extension(path))


def file_mime(path):
    ext = _extension(path)
    return _MIME.get(ext) or _FILE_MIME.get(ext)


def text_mime(kind):
    return kind.startswith('text/') or kind.endswith('json') or kind == 'application/xml'


def data_uri(url, base_dir, r, what):
    if is_inert(url):
        return None
    if remote(url, r):
        note_remote(url, r)
        return None
    p = local_path(url, base_dir)
    if not _is_file(p):
        miss = url.strip() + ' (' + what + ')'
        if miss not in r.missing:
            r.missing.append(miss)
        return None
    kind = mime(p)
    if kind is None:
        # not a picture, sound, video or font this build knows: it stays outside the page, and the report says so
        if p not in r.unknown:
            r.unknown.append(p)
            r.notes.append('not put inside the page (a file type the build does not embed): ' + url.strip() + ' (' + what
                           + '). The slide show will not find it.')
        return None
    data = _bytes(p)
    r.inlined_bytes += len(data)
    return 'data:' + kind + ';base64,' + _b64(data)


# ---------------------------------------------------------------- files a page loads while it runs
# A page in a browser asks its folder for more files while it runs: fetch("data/items.json"),
# img.src = "img/a.png", new Audio(...), new Worker("worker.js"), "icons/" + name + ".png", and module scripts
# import other module files. In a presentation there is no folder, so those files are put inside the page too:
# the addresses are read out of the page's scripts, and assets/harness-files.txt hands the files out when the page
# asks for them. Module files go into an import map.

_shims = {}


def _folded(name):
    """The text of a file of assets, folded into one line."""
    if name not in _shims:
        with open(os.path.join(ASSETS, name), encoding='utf-8') as file:
            text = file.read().strip()
        text = re.sub(r'/\*[\s\S]*?\*/', '', text)
        _shims[name] = re.sub(r'\s*\n\s*', ' ', text.replace('\r', '')).strip().replace('</script', '<\\/script')
    return _shims[name]


def files_shim():
    """The text of assets/harness-files.txt, folded into one line."""
    return _folded('harness-files.txt')


def modules_shim():
    """The text of assets/harness-modules.txt, folded into one line: it loads the module files itself where the
    browser does not use the import map (the content block of PowerPoint for Mac)."""
    return _folded('harness-modules.txt')


# the entry of the import map that assets/harness-modules.txt asks for, to see whether the browser uses the map
MODULE_CHECK = '"ih-file/ok":"data:text/javascript,export default 1"'
# import() as the browser has it, for the loader: with one argument, and (in a script of its own, because a browser
# that does not know the second argument refuses the whole script) with two
MODULE_START = ('<script>window.__ihDyn=function(u){return import(u)}</script>'
                '<script>window.__ihDyn2=function(u,o){return import(u,o)}</script><script>')


def file_uri(path, r):
    kind = file_mime(path)
    if kind is None:
        return None
    data = None
    if text_mime(kind):
        # text goes in as UTF-8; a file that is text in no encoding the page names goes in as it is
        text = read_text(path, None, r.fallback, strict=False)
        if text is not None:
            data = _utf8(text)
            kind += ';charset=utf-8'
    if data is None:
        data = _bytes(path)
    r.inlined_bytes += len(data)
    return 'data:' + kind + ';base64,' + _b64(data)


def file_key(addr):
    """The name of a file in the table: the address without ?query and #part, "./" and "a/../" taken out.
    assets/harness-files.txt brings what the page asks for into the same form (clean)."""
    u = addr.strip()
    q = re.search(r'[?#]', u)
    if q:
        u = u[:q.start()]
    try:
        u = unquote(u, errors='strict')
    except (UnicodeDecodeError, ValueError):
        pass
    parts = []
    for part in u.replace('\\', '/').split('/'):
        if part == '..':
            if parts and parts[-1] != '..':
                parts.pop()
            else:
                parts.append('..')
        elif part not in ('.', ''):
            parts.append(part)
    return '/'.join(parts)


# (from 0 characters on: with "" or "x" left out, the quote that closes one text was taken for the one that
# opens the next, and the files named later on that line were not found)
_STR = re.compile(r'''"([^"\\\n]{0,260})"|'([^'\\\n]{0,260})'|`([^`\\\n]{0,260})`''')
_DATA_ATTR = re.compile(r'''\sdata-[\w-]+\s*=\s*(?:"([^"]{2,260})"|'([^']{2,260})')''', IC)
_NOT_ADDR = '<>"\'|*:;{}\t=,()'


def runtime_files(script, base_dir, r):
    """script: the text of a script of the page. Every text in quotes that names a file of the page's folder (or
    the start of such names: a folder, a folder plus the first letters) brings that file in."""
    if not base_dir:
        return
    for m in _STR.finditer(script):
        v = next(x for x in m.groups() if x is not None)
        if m.group(3) is not None:
            d = v.find('${')        # `img/${name}.png`: what stands before the first value
            if d == 0:
                continue
            if d > 0:
                v = v[:d]
                if '/' in v:
                    runtime_file(v, base_dir, r, True)
                continue
        runtime_file(v, base_dir, r, False)


def runtime_attrs(markup, base_dir, r):
    if not base_dir or 'data-' not in markup.lower():
        return
    for m in _DATA_ATTR.finditer(markup):
        v = attr_decode(m.group(1) if m.group(1) is not None else m.group(2))
        if len(v) <= 260:
            runtime_file(v, base_dir, r, False)


def runtime_file(v, base_dir, r, start_only):
    if r.base_url is not None:
        return
    bare = v.strip()
    q = re.search(r'[?#]', bare)
    if q:
        bare = bare[:q.start()]
    bare = bare.replace('\\', '/')
    if len(bare) < 2 or any(c in _NOT_ADDR for c in bare) or bare.startswith('//'):
        return
    if '.' not in bare and '/' not in bare:
        return
    if bare in r.tried:
        return
    r.tried.add(bare)
    try:
        if not start_only and re.search(r'[^/]\.[A-Za-z0-9]{1,10}$', bare) and file_mime(bare) is not None:
            p = local_path(bare, base_dir)
            if _is_file(p):
                put_file(file_key(bare), p, r)
                return
        # the start of an address: "icons/" + name + ".png", "img/slide-" + n + ".jpg"
        slash = bare.rfind('/')
        if slash < 1:
            return
        folder, first = bare[:slash + 1], bare[slash + 1:]
        key = file_key(folder)
        if not key or key.endswith('..'):
            return
        probe = local_path(folder + 'x', base_dir)
        if probe is None:
            return
        where = os.path.dirname(probe)
        home, below = _folder(os.path.abspath(base_dir)), _folder(where)
        # only a folder below the folder of the page ("./" and "../" would be everything around it)
        if not below.startswith(home) or len(below) <= len(home) or not os.path.isdir(where):
            return
        with os.scandir(where) as found:
            names = [entry.name for entry in found if entry.is_file()]
        left = 0
        for name in sorted(names, key=lambda n: (n.upper(), n)):
            if first and not name.upper().startswith(first.upper()):
                continue
            path = os.path.join(where, name)
            if file_mime(path) is None:
                continue
            key = file_key(folder + name)
            if key in r.file_keys:
                continue
            size = os.path.getsize(path)
            if r.folder_files >= FOLDER_MAX_FILES or r.folder_bytes + size > FOLDER_MAX_BYTES:
                left += 1
                continue
            r.folder_files += 1
            r.folder_bytes += size
            put_file(key, path, r)
        if left > 0:
            r.notes.append('a script of the page builds addresses that start with "' + bare + '": ' + str(left)
                           + ' file(s) of that folder were NOT put inside the page (at most ' + str(FOLDER_MAX_FILES)
                           + ' files and ' + _kb(FOLDER_MAX_BYTES) + ' come in this way). Write the addresses of the '
                           'files the page uses in full (a list of names in the script is enough).')
    except (OSError, ValueError):
        pass


def _folder(path):
    """A folder path that ends in one separator, in the form two paths are compared in."""
    return os.path.normcase(path.rstrip(os.sep + (os.altsep or '')) + os.sep)


def _kb(n):
    return '%.1f MB' % (n / 1048576.0) if n >= 1024 * 1024 else str(n // 1024) + ' KB'


def put_file(key, path, r):
    if not key or key in r.file_keys:
        return
    uri = file_uri(path, r)
    if uri is None:
        return
    r.file_keys.add(key)
    r.files.append([key, uri])


# Module scripts: import ... from "./util.js", export ... from, import("./page.js"). The file is given a name of its
# own ("ih-file/0/util.js") that an import map of the page leads to the file's text, and the files it imports in
# turn are handled the same way (so two files may import each other, and a file that several import exists once).
_IMP_FROM = re.compile(r'''(?<![\w$.])((?:import|export)\s*[\w$*{},\s]*?\bfrom\s*)(["'])([^"'\n]+)\2''')
_IMP_BARE = re.compile(r'''(?<![\w$.])(import\s*)(["'])([^"'\n]+)\2''')
_IMP_DYN = re.compile(r'''(?<![\w$.])(import\s*\(\s*)(["'`])([^"'`\n$]+)\2(?=\s*[,)])''')


def module_links(code, folder, r):
    if not folder or ('import' not in code and 'export' not in code):
        return code

    def link(m):
        name = module_name(m.group(3), folder, r)
        return m.group(0) if name is None else m.group(1) + '"' + name + '"'

    def late(m):
        # import("./page.js") -> __ihImport("ih-file/1/page.js"): the browser's own import() where the import map
        # is used, the loader of assets/harness-modules.txt where it is not
        name = module_name(m.group(3), folder, r)
        return m.group(0) if name is None else '__ihImport("' + name + '"'
    return _IMP_DYN.sub(late, _IMP_BARE.sub(link, _IMP_FROM.sub(link, code)))


def module_name(spec, folder, r):
    s = spec.strip()
    if r.base_url is not None or s.startswith('//'):
        return None
    if not s.startswith(('./', '../', '/')):
        return None
    p = local_path(s, folder)
    if not _is_file(p):
        return None
    known = r.module_names.get(os.path.normcase(p))
    if known is not None:
        return known
    kind = file_mime(p)
    if kind is None:
        return None
    name = 'ih-file/' + str(len(r.module_names)) + '/' + re.sub(r'[^A-Za-z0-9.\-_]', '_', os.path.basename(p))
    r.module_names[os.path.normcase(p)] = name
    if kind == 'text/javascript':
        code = module_links(read_text(p, None, r.fallback), os.path.dirname(p), r)
        r.inlined_bytes += len(code)
        uri = 'data:text/javascript;charset=utf-8;base64,' + _b64(_utf8(code))
    else:
        uri = file_uri(p, r)
    r.modules.append([name, uri])
    return name


def module_uri(name, r):
    return next((m[1] for m in r.modules if m[0] == name), None)


def is_import_map(open_tag):
    return (attr(open_tag, 'type') or '').strip().lower() == 'importmap'


def is_js_type(open_tag):
    kind = (attr(open_tag, 'type') or '').strip().lower()
    return kind == '' or 'javascript' in kind or 'ecmascript' in kind or kind == 'module'


# ---------------------------------------------------------------- style sheets

# CSS tokens: a comment, an @import rule (its address, what follows the address), url(...), a string. A comment
# and a string name no file (a caption "url(example)", a commented-out @import).
_CSS_TOKEN = re.compile(r'/\*[\s\S]*?\*/'
                        r'''|@import\s+(?:url\(\s*)?["']?([^"')\s;]+)["']?\s*\)?([^;]*);'''
                        r'''|url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"']*))\s*\)'''
                        r'''|"(?:\\[\s\S]|[^"\\\n])*"|'(?:\\[\s\S]|[^'\\\n])*\'''', IC)


def css_text(css, base_dir, r, depth=0, what='css url', quote='"', imports=True):
    """The style sheet with the files of its url(...) inside, and the sheets it imports in the place of their
    @import rules."""
    def token(m):
        t = m.group(0)
        if m.group(1) is not None:
            return imported(m) if imports else t
        if t[:4].lower() != 'url(':
            return t
        u = next(x for x in m.groups()[2:] if x is not None)
        d = data_uri(u, base_dir, r, what)
        return t if d is None else 'url(' + quote + d + quote + ')'

    def imported(m):
        u, rest = m.group(1), m.group(2).strip()
        if is_inert(u):
            return m.group(0)
        if remote(u, r):
            note_remote(u, r)
            return m.group(0)
        p = local_path(u, base_dir)
        if not _is_file(p) or depth > 4:
            r.missing.append(u + ' (@import)')
            return m.group(0)
        sub = css_text(read_text(p, None, r.fallback), os.path.dirname(p), r, depth + 1)
        r.notes.append('inlined style sheet ' + os.path.basename(p))
        if rest:
            # @import "print.css" print;  the rule stays, with the sheet inside its address
            return '@import url("data:text/css;charset=utf-8;base64,' + _b64(_utf8(sub)) + '") ' + rest + ';'
        return sub
    return _CSS_TOKEN.sub(token, css)


# ---------------------------------------------------------------- markup

def _value(v):
    """An address as an attribute holds it (&amp; for &)."""
    return attr_decode(v)


def markup_resources(markup, base_dir, r):
    # style sheets
    def link(m):
        tag = m.group(0)
        rel = (attr(tag, 'rel') or '').lower()
        href = attr(tag, 'href')
        onload = attr_decode(attr(tag, 'onload') or '')
        sheet = 'stylesheet' in rel
        # a style sheet that is switched on when it has loaded:
        #   <link rel="preload" as="style" href="a.css" onload="this.rel='stylesheet'">
        if (not sheet and 'preload' in rel and (attr(tag, 'as') or '').strip().lower() == 'style'
                and re.search(r'''\brel\s*=\s*["']stylesheet''', onload, IC)):
            sheet = True
        if not sheet:
            if 'icon' in rel or rel in ('manifest', 'preload', 'modulepreload', 'prefetch', 'preconnect', 'dns-prefetch'):
                return ''
            return tag
        if href is None or is_inert(href):
            return tag
        href = _value(href)
        if remote(href, r):
            note_remote(href, r)
            return tag
        p = local_path(href, base_dir)
        if not _is_file(p):
            r.missing.append(href + ' (style sheet)')
            return tag
        css = css_text(read_text(p, attr(tag, 'charset'), r.fallback), os.path.dirname(p), r)
        r.inlined_bytes += len(css)
        # a sheet that is off until a script of the page switches it on (another theme): it stays a <link>,
        # with the sheet inside its address
        if 'alternate' in rel or has_flag(tag, 'disabled'):
            r.notes.append('put the style sheet ' + os.path.basename(p)
                           + ' inside its <link> (it is off until the page switches it on)')
            return set_attr(tag, 'href', 'data:text/css;charset=utf-8;base64,' + _b64(_utf8(css)))
        r.notes.append('inlined style sheet ' + os.path.basename(p))
        media = attr(tag, 'media')
        # <link rel="stylesheet" media="print" onload="this.media='all'">: the media it gets once it has loaded
        late = re.search(r'''\bmedia\s*=\s*["']([^"']*)["']''', onload, IC)
        if late:
            media = late.group(1)
        if media is not None and media.strip().lower() == 'all':
            media = None
        return '<style' + (' media="' + media + '"' if media else '') + '>\n' + css.replace('</style', '<\\/style') + '\n</style>'
    markup = re.sub(r'<link\b[^>]*>', link, markup, flags=IC)
    # the page says where a browser would look for its files: <base href="assets/">. It is followed here (begin
    # reads it), and taken out: inside the presentation the page has no folder.
    markup = re.sub(r'<base\b[^>]*>', '', markup, flags=IC)

    # an SVG file that <use> elements point into (a sprite sheet): browsers do not follow such an address into a
    # data URI, so the file goes into the page once and the address becomes "#id"
    def use(m):
        tag = m.group(0)
        for name in ('href', 'xlink:href'):
            v = attr(tag, name)
            if v is None or v.lstrip().startswith('#') or is_inert(v):
                continue
            v = _value(v)
            mark = v.find('#')
            if mark < 0:
                continue
            if remote(v, r):
                note_remote(v, r)
                continue
            p = local_path(v, base_dir)
            if not _is_file(p):
                miss = v.strip() + ' (<use ' + name + '>)'
                if miss not in r.missing:
                    r.missing.append(miss)
                continue
            if p not in r.sprites:
                svg = read_text(p, None, r.fallback)
                svg = re.sub(r'<\?xml[\s\S]*?\?>|<!DOCTYPE[^>]*>|<!--[\s\S]*?-->', '', svg, flags=IC).strip()
                r.sprites.append(p)
                r.sprite_markup.append(markup_resources(svg, os.path.dirname(p), r))
                r.inlined_bytes += len(svg)
                r.notes.append('put the SVG file ' + os.path.basename(p) + ' inside the page (its <use> elements point into it)')
            tag = set_attr(tag, name, v[mark:])
        return tag
    markup = re.sub(r'<use\b[^>]*>', use, markup, flags=IC)

    # a page of this computer shown in a frame: the frame gets the whole page, prepared the same way
    def frame(m):
        tag = m.group(0)
        v = attr(tag, 'src')
        if v is None or is_inert(v) or attr(tag, 'srcdoc') is not None or r.depth > 0:
            return tag
        v = _value(v)
        if remote(v, r):
            note_remote(v, r)
            return tag
        p = local_path(v, base_dir)
        if not _is_file(p):
            miss = v.strip() + ' (<iframe src>)'
            if miss not in r.missing:
                r.missing.append(miss)
            return tag
        if _extension(p) not in ('.html', '.htm', '.xhtml'):
            d = data_uri(v, base_dir, r, '<iframe src>')
            return tag if d is None else set_attr(tag, 'src', d)
        text, fallback = read_page(p)
        inner = begin(text, os.path.dirname(p), False, 1, fallback)
        for x in inner.missing:
            if x not in r.missing:
                r.missing.append(x)
        for x in inner.external:
            if x not in r.external:
                r.external.append(x)
        r.inlined_bytes += len(inner.doc)
        r.notes.append('put the page ' + os.path.basename(p)
                       + ' inside its <iframe> (PowerPoint for Mac cannot show a slide whose page has a frame)')
        tag = drop_attr(tag, 'src')
        return tag[:-1].rstrip('/') + ' srcdoc="' + attr_encode('<!DOCTYPE html>\n' + inner.doc).replace('<', '&lt;') + '">'
    markup = re.sub(r'<iframe\b[^>]*>', frame, markup, flags=IC)

    # src / poster / href of media elements
    def media_element(m):
        tag = m.group(0)
        name = m.group(1).lower()
        # <img srcset="a.png 1x, b.png 2x"> without src: the largest of its pictures becomes the src (srcset goes below)
        if name == 'img' and attr(tag, 'src') is None:
            candidates = attr_decode(attr(tag, 'srcset') or '')
            if candidates and 'data:' not in candidates.lower():
                best, best_n = None, -1.0
                for part in candidates.split(','):
                    fields = [f for f in re.split(r'[ \t\n]', part.strip()) if f]
                    if not fields:
                        continue
                    n = 1.0
                    if len(fields) > 1:
                        number = fields[1].rstrip('xwXW').strip()
                        n = float(number) if re.fullmatch(r'[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?', number) else 0.0
                    if n > best_n:
                        best_n, best = n, fields[0]
                if best is not None:
                    tag = tag[:-1].rstrip('/') + ' src="' + attr_encode(best) + '">'
        for an in (('data',) if name == 'object' else ('src', 'poster', 'xlink:href', 'href')):
            v = attr(tag, an)
            if v is None:
                continue
            d = data_uri(_value(v), base_dir, r, '<' + name + ' ' + an + '>')
            if d is not None:
                tag = set_attr(tag, an, d)
        if attr(tag, 'srcset') is not None:
            tag = re.sub(r'''\ssrcset\s*=\s*(?:"[^"]*"|'[^']*')''', '', tag, flags=IC)
        return tag
    markup = re.sub(r'<(img|source|video|audio|input|image|embed|track|object)\b[^>]*>', media_element, markup, flags=IC)

    # style attributes
    def style_attr(m):
        v = m.group(2)
        if 'url(' not in v.lower():
            return m.group(0)
        q, inner = v[0], v[1:-1]
        if '&' not in inner:
            return m.group(1) + q + css_text(inner, base_dir, r, 0, 'style attribute', '', False) + q
        # url(&quot;a.png&quot;): read as the browser reads the attribute, written back the same way
        plain = attr_decode(inner)
        done = css_text(plain, base_dir, r, 0, 'style attribute', '', False)
        if done == plain:
            return m.group(0)
        done = attr_encode(done)
        return m.group(1) + q + (done.replace("'", '&#39;') if q == "'" else done) + q
    return re.sub(r'''(\sstyle\s*=\s*)("[^"]*"|'[^']*')''', style_attr, markup, flags=IC)


# ---------------------------------------------------------------- prepare

def strip_harness(doc):
    """Removes the harness blocks (and the X-UA meta that goes with them) from a prepared document."""
    doc = re.sub(re.escape(XUA) + re.escape(HEAD_OPEN) + r'[\s\S]*?' + re.escape(HEAD_CLOSE), '', doc)
    doc = re.sub(re.escape(HEAD_OPEN) + r'[\s\S]*?' + re.escape(HEAD_CLOSE), '', doc)
    return re.sub(re.escape(TAIL_OPEN) + r'[\s\S]*?' + re.escape(TAIL_CLOSE), '', doc)


def begin(html, base_dir, modern=True, depth=0, fallback=None):
    """Pulls the local files of a page into it. html: the page source. base_dir: the folder of the page.
    modern: also the files the page loads while it runs and the module files its scripts import.
    fallback: the encoding of a page that is not UTF-8 (read_page). Returns a Prep."""
    r = Prep()
    r.depth = depth
    r.fallback = fallback
    html = html.replace('\r\n', '\n').replace('\r', '\n')
    html = re.sub('[\x00-\x08\x0b\x0c\x0e-\x1f]', '', html)
    html = strip_harness(html)
    base_dir = base_dir or ''
    segs = split(html)
    # <base href>: where the page says its files are. A folder of this computer is followed; a web site makes
    # every relative address an address of that site (the slide show needs the internet for those).
    for s in segs:
        if s.kind != 0:
            continue
        found = re.search(r'<base\b[^>]*>', s.text, IC)
        if not found:
            continue
        href = attr(found.group(0), 'href')
        if href and not is_inert(href):
            href = _value(href).strip()
            if is_external(href):
                r.base_url = href
                r.notes.append('the page has <base href="' + href + '">: its relative addresses are addresses of that web site')
            else:
                target = local_path(href + 'x' if href.endswith(('/', '\\')) else href, base_dir)
                if target is not None:
                    base_dir = os.path.dirname(target)
                    r.notes.append('the page has <base href="' + href + '">: its files were taken from there')
        break
    out = []
    deferred = []
    for s in segs:
        if s.kind == 1:
            if re.match(r'<!--\s*saved from url=', s.text, IC):
                continue
            out.append(s)
        elif s.kind == 2:
            src = attr(s.open, 'src')
            if src is not None and is_inert(src):
                src = None
            if src is not None:
                src = _value(src)
            is_module = (attr(s.open, 'type') or '').strip().lower() == 'module'
            # <script defer src>: runs when the page has been read, in the order of the page. A script that is
            # written into the page runs where it stands, so these are moved to the end of the body (below).
            defer = src is not None and not is_module and is_js_type(s.open) and has_flag(s.open, 'defer')
            if src is not None and not remote(src, r):
                p = local_path(src, base_dir)
                if _is_file(p):
                    code = read_text(p, attr(s.open, 'charset'), r.fallback)
                    if modern:
                        code = module_links(code, os.path.dirname(p), r)
                    r.inlined_bytes += len(code)
                    s.text = '\n' + re.sub(r'</script', lambda m: '<\\/script', code, flags=IC) + '\n'
                    for name in ('src', 'charset', 'integrity', 'crossorigin'):
                        s.open = drop_attr(s.open, name)
                    r.notes.append('inlined script ' + os.path.basename(p))
                else:
                    r.missing.append(src + ' (script)')
            elif src is not None:
                note_remote(src, r)
            elif modern and is_js_type(s.open):
                s.text = module_links(s.text, base_dir, r)
            elif modern and is_import_map(s.open):
                # the page's own import map: addresses of files of this computer become the files themselves
                def local(m, folder=base_dir):
                    name = module_name(m.group(2), folder, r)
                    return m.group(0) if name is None else m.group(1) + '"' + (module_uri(name, r) or '') + '"'
                s.text = re.sub(r'(:\s*)"((?:\.{0,2}/)[^"\n]+)"', local, s.text)
            if defer:
                s.open = drop_attr(s.open, 'defer')
                deferred.append(s)
            else:
                out.append(s)
        elif s.kind == 3:
            s.text = css_text(s.text, base_dir, r)
            out.append(s)
        else:
            t = s.text
            t = re.sub(r'<!DOCTYPE[^>]*>', '', t, flags=IC)
            t = re.sub(r'<meta\b[^>]*\bcharset\s*=[^>]*>', '', t, flags=IC)
            t = re.sub(r'''<meta\b[^>]*http-equiv\s*=\s*["']?(content-type|x-ua-compatible)[^>]*>''', '', t, flags=IC)
            # A content security policy is written for the server the page came from ("only files of my own
            # site"). Here the files are inside the page, which such a policy forbids: styles, scripts and
            # pictures would all be refused. The page is a file of this presentation now, so the policy goes.
            free = re.sub(r'''<meta\b[^>]*http-equiv\s*=\s*["']?content-security-policy(-report-only)?\b[^>]*>''', '', t, flags=IC)
            if len(free) != len(t):
                t = free
                r.notes.append("took out the page's Content-Security-Policy <meta> (written for a web server: it would "
                               "refuse the files that are now inside the page)")
            s.text = markup_resources(t, base_dir, r)
            out.append(s)
    if deferred:
        # before the last </body>, in their order; a page without one gets them at its end
        at = cut = -1
        for i in range(len(out) - 1, -1, -1):
            if out[i].kind != 0:
                continue
            ends = list(re.finditer(r'</body\s*>', out[i].text, IC))
            if ends:
                at, cut = i, ends[-1].start()
                break
        if at < 0:
            out.extend(deferred)
        else:
            whole = out[at].text
            out[at].text = whole[:cut]
            out[at + 1:at + 1] = deferred + [Seg(0, whole[cut:])]
        r.notes.append(str(len(deferred)) + ' deferred script(s) (<script defer src>) run at the end of the page, in their order')
    if r.sprite_markup:
        # the SVG files that <use> elements point into: at the start of the body, taking no room
        box = ('<div style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true" data-noshape>'
               + ''.join(r.sprite_markup) + '</div>')
        if not _after_first(out, r'<body\b[^>]*>', box):
            out.insert(0, Seg(0, box))
    if modern and depth == 0:
        _runtime_block(out, base_dir, r)
    r.doc = join(out).strip()
    return r


def _after_first(segs, pattern, block):
    """Puts block after the first match of pattern in the markup. False when the markup has no match."""
    for s in segs:
        if s.kind != 0:
            continue
        m = re.search(pattern, s.text, IC)
        if m:
            s.text = s.text[:m.end()] + block + s.text[m.end():]
            return True
    return False


def _runtime_block(out, base_dir, r):
    """The files the page loads while it runs, and the module files its scripts import."""
    for s in out:
        if s.kind == 2 and is_js_type(s.open):
            runtime_files(s.text, base_dir, r)
        elif s.kind == 0:
            runtime_attrs(s.text, base_dir, r)
    # Every module script of the page starts with a mark: a comment with its number and "import.meta;", which is
    # nothing in a module and an error in a plain script. The content block of PowerPoint puts the scripts of a
    # page in as plain scripts; the mark stops a module script there as a whole and the loader of
    # assets/harness-modules.txt runs it as the module it is.
    marked = 0
    for s in out:
        if (s.kind == 2 and (attr(s.open, 'type') or '').strip().lower() == 'module' and attr(s.open, 'src') is None
                and s.text.strip()):
            s.text = '/*ih-m' + str(marked) + '*/import.meta;' + s.text
            marked += 1
    block = ''
    shim = files_shim()
    if r.files and shim:
        block += ('<script>window.__ihFiles={' + ','.join(js_string(k) + ':' + js_string(u) for k, u in r.files)
                  + '};</script><script>' + shim + '</script>')
        names = [k for k, _ in r.files[:12]]
        r.notes.append(str(len(r.files)) + ' file(s) that the page loads while it runs were put inside the page: '
                       + ', '.join(names) + (', ...' if len(r.files) > len(names) else ''))
    if r.modules:
        entries = ','.join(js_string(n) + ':' + js_string(u) for n, u in r.modules) + ',' + MODULE_CHECK
        # one import map per page: the page's own one takes the entries, otherwise a new one is written
        merged = False
        for s in out:
            if s.kind != 2 or not is_import_map(s.open) or attr(s.open, 'src') is not None:
                continue
            m = re.search(r'"imports"\s*:\s*\{(\s*\})?', s.text)
            if m:
                s.text = s.text[:m.start()] + '"imports":{' + entries + ('}' if m.group(1) is not None else ',') + s.text[m.end():]
            else:
                m = re.match(r'\s*\{(\s*\})?', s.text)
                if not m:
                    continue
                s.text = '{"imports":{' + entries + '}' + ('}' if m.group(1) is not None else ',') + s.text[m.end():]
            merged = True
            break
        if not merged:
            block += '<script type="importmap">{"imports":{' + entries + '}}</script>'
        # the same table once more, for the places that do not keep an import map as an import map
        block += '<script>window.__ihMap={' + entries + '};</script>'
        r.notes.append(str(len(r.modules)) + " module file(s) that the page's scripts import were put inside the page "
                       "(an import map leads to them)")
    if r.modules or marked:
        block += MODULE_START + modules_shim() + '</script>'
    if not block:
        return
    # before everything of the page: at the start of <head>, or of the page when it has none
    if not _after_first(out, r'<head\b[^>]*>', block) and not _after_first(out, r'<html\b[^>]*>', block):
        out.insert(0, Seg(0, block))


def prepare(path, modern=True):
    """The page file as one document: a Prep (doc, notes, missing, external)."""
    path = os.path.abspath(str(path))
    text, fallback = read_page(path)
    return begin(text, os.path.dirname(path), modern, 0, fallback)


# ---------------------------------------------------------------- the finished document

def _replace_first(doc, pattern, rep):
    segs = split(doc)
    for s in segs:
        if s.kind != 0:
            continue
        m = re.search(pattern, s.text, IC)
        if m:
            s.text = s.text[:m.start()] + rep(m.group(0)) + s.text[m.end():]
            break
    return join(segs)


def _replace_last(doc, pattern, rep):
    segs = split(doc)
    for s in reversed(segs):
        if s.kind != 0:
            continue
        found = list(re.finditer(pattern, s.text, IC))
        if found:
            m = found[-1]
            s.text = s.text[:m.start()] + rep(m.group(0)) + s.text[m.end():]
            break
    return join(segs)


def skeleton(doc):
    """The prepared page with <html>, <head> and <body> made explicit."""
    doc = doc.strip()
    markup = [s.text for s in split(doc) if s.kind == 0]
    has_html, has_head, has_body = (any(re.search('<' + tag + r'\b', text, IC) for text in markup)
                                    for tag in ('html', 'head', 'body'))
    if not has_html and not has_body and not has_head:
        return '<html>\n<head>\n</head>\n<body>\n' + doc + '\n</body>\n</html>'
    if not has_html:
        doc = '<html>\n' + doc + '\n</html>'
    if not has_head:
        doc = _replace_first(doc, r'<html\b[^>]*>', lambda m: m + '\n<head>\n</head>')
    if not has_body:
        doc = _replace_first(doc, r'</head\s*>', lambda m: m + '\n<body>')
        doc = _replace_last(doc, r'</html\s*>', lambda m: '</body>\n' + m)
    return doc


def finish_modern(doc, head, tail, extra_css=''):
    """The page for the modern engine (Edge WebView2 in the slide show, any current browser): the prepared page
    with a doctype, its skeleton, and the harness of that engine at both ends. extra_css goes into a style block
    of its own at the start of the head (embedded fonts)."""
    doc = skeleton(doc)
    if extra_css:
        doc = _replace_first(doc, r'<head\b[^>]*>', lambda m: m + '\n<style>\n' + extra_css + '</style>')
    doc = _replace_first(doc, r'<head\b[^>]*>', lambda m: m + XUA + HEAD_OPEN + head + HEAD_CLOSE)
    done = []

    def end(m):
        done.append(1)
        return TAIL_OPEN + tail + TAIL_CLOSE + m
    doc = _replace_last(doc, r'</body\s*>', end)
    if not done:
        doc += TAIL_OPEN + tail + TAIL_CLOSE
    return '<!DOCTYPE html>\n' + doc + '\n'


def plain_document(doc):
    """The prepared page as a document without a harness: what the Windows builder hands to native_slides.py for
    the content block of PowerPoint for Mac (html2ppt.ps1: StripHarness of the modern-engine document)."""
    return strip_harness(finish_modern(doc, '', ''))
