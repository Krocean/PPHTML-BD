"""What the two builders do to a page before a presentation gets it.

A page in a browser has its folder next to it; a page in a presentation has nothing but itself. Each test
writes a small page the way people write pages (deferred scripts, a style sheet that is loaded late, addresses
from the root of a site, files that a script asks for while the page runs, module scripts, an old encoding)
and looks at the one document a builder makes of it.

- HtmlPrep: the Windows builder (scripts/cs/HtmlPrep.cs). It is compiled by Windows PowerShell, so these tests
  run on Windows only. All pages are prepared in one PowerShell run (starting it and compiling takes a few seconds).
- PagePrep: the Mac builder (scripts/page_prep.py), the same pages and the same checks, on every system.
- Parity (Windows only): each page prepared by both, and what the two documents hold compared.

Neither PowerPoint nor a browser is used.
"""

import ast
import base64
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import page_prep  # noqa: E402

POWERSHELL = shutil.which('powershell') if sys.platform == 'win32' else None
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
HEAD, TAIL = '<script>/*head*/</script>', '<script>/*tail*/</script>'


def photo(side):
    """A PNG file as a camera or a design tool leaves one: every point its own colour, no transparency, more
    than a byte per point (stored without compression: about side * side * 3 bytes)."""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    rows = b''.join(bytes([0]) + bytes(v for x in range(side) for v in (x * 255 // side, y * 255 // side, 128)) for y in range(side))
    return (bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]) + chunk(b'IHDR', struct.pack('>IIBBBBB', side, side, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows, 0)) + chunk(b'IEND', b''))


PHOTO = photo(360)      # 380 KB: from 300 KB on, the Windows builder looks at a picture
# The page 'limit' is prepared with this many files allowed through the start of an address (300 otherwise).
LIMIT = 2

# One run for every page: <name>/index.html -> <name>/out.modern.html, out.classic.html, out.json
DRIVER = r'''
param([string]$Repo, [string]$Root)
$ErrorActionPreference = 'Stop'
. (Join-Path $Repo 'scripts\lib\common.ps1')
Initialize-HtmlPrep
$utf8 = New-Object Text.UTF8Encoding $false
foreach ($d in Get-ChildItem -LiteralPath $Root -Directory) {
  $page = Join-Path $d.FullName 'index.html'
  if (-not (Test-Path -LiteralPath $page)) { continue }
  [PptHtml.HtmlPrep]::FolderMaxFiles = $(if ($d.Name -eq 'limit') { %d } else { 300 })
  $res = @{}
  foreach ($mode in 'modern', 'classic') {
    $src = [PptHtml.HtmlPrep]::ReadPage($page)
    $st = [PptHtml.HtmlPrep]::Begin($src, $d.FullName, ($mode -eq 'modern'))
    $doc = [PptHtml.HtmlPrep]::FinishModern($st, '%s', '%s')
    [IO.File]::WriteAllText((Join-Path $d.FullName "out.$mode.html"), $doc, $utf8)
    $res[$mode] = @{ notes = @($st.R.Notes); missing = @($st.R.Missing); external = @($st.R.External) }
  }
  [IO.File]::WriteAllText((Join-Path $d.FullName 'out.json'), (ConvertTo-Json $res -Depth 5), $utf8)
}
''' % (LIMIT, HEAD, TAIL)


def page(body, head=''):
    return '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><title>t</title>%s</head><body>%s</body></html>' % (head, body)


PAGES = {
    'plain': {'index.html': page('<p>nothing but markup</p><script>var a = "text";</script>')},
    'defer': {
        'index.html': page('<p id="late">late</p>', '<script defer src="app.js"></script>'),
        'app.js': 'window.sawLate = !!document.getElementById("late");',
    },
    'preload': {
        'index.html': page('<p>x</p>', '<link rel="preload" href="late.css" as="style" onload="this.onload=null;this.rel=\'stylesheet\'">'
                           '<link rel="stylesheet" href="print.css" media="print" onload="this.media=\'all\'">'),
        'late.css': 'body{color:rgb(1,2,3)}',
        'print.css': 'p{margin:7px}',
    },
    'rooted': {
        'index.html': page('<img src="/assets/dot.png" alt=""><script src="/assets/app.js"></script>', '<link rel="stylesheet" href="/assets/app.css">'),
        'assets/app.js': 'window.rooted = 1;',
        'assets/app.css': 'body{margin:3px}',
        'assets/dot.png': PNG,
    },
    'runtime': {
        'index.html': page('<img class="lazy" data-src="img/lazy.png" alt=""><script src="app.js"></script>'),
        'app.js': ('fetch("data/items.json?v=2"); var x = new XMLHttpRequest(); x.open("GET", "./data/table.csv");\n'
                   'var im = new Image(); im.src = "img/dyn.png"; var names = ["one", "two"];\n'
                   'var t = new Image(); t.src = "icons/" + names[1] + ".png"; var u = `tiles/t-${names[0]}.png`;\n'
                   'var mime = "image/png", sel = ".box > a", w = new Worker("worker.js");'),
        'data/items.json': '{"items":[1,2,3]}',
        'data/table.csv': 'a,b\n1,2\n',
        'img/dyn.png': PNG, 'img/lazy.png': PNG, 'img/not-asked-for.png': PNG,
        'icons/one.png': PNG, 'icons/two.png': PNG, 'icons/readme.xyz': 'no',
        'tiles/t-one.png': PNG, 'tiles/other.png': PNG,
        'worker.js': 'onmessage = function (e) { postMessage(e.data * 2); };',
    },
    'module': {
        'index.html': page('<script type="module" src="js/main.js"></script><script>import("./dyn.js");</script>'),
        'js/main.js': 'import { greet } from "./util.js";\nimport def from \'../lib/deep.js\';\nimport "./side.js";\nexport * from "./util.js";\nwindow.out = greet() + def;',
        'js/util.js': 'import { two } from "../lib/deep.js";\nexport function greet() { return "hi" + two; }',
        'js/side.js': 'window.side = 1;',
        'lib/deep.js': 'import { greet } from "../js/util.js";\nexport const two = 2;\nexport default "deep";',
        'dyn.js': 'export const v = "dyn";',
    },
    'importmap': {
        'index.html': page('<script type="module">import { name } from "lib"; import "./more.js";</script>',
                           '<script type="importmap">{ "imports": { "lib": "./vendor/lib.js", "cdn": "https://cdn.example/x.js" } }</script>'),
        'vendor/lib.js': 'export const name = "vendor";',
        'more.js': 'export const more = 1;',
    },
    'euckr': {
        'index.html': '<!DOCTYPE html><html><head><meta charset="euc-kr"><title>t</title></head><body><script src="app.js"></script></body></html>'.encode('euc-kr'),
        'app.js': 'window.word = "한글";'.encode('euc-kr'),
    },
    'csp': {'index.html': page('<p>x</p><script>window.ran = 1;</script>', '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'">')},
    'srcset': {'index.html': page('<img srcset="small.png 1x, big.png 2x" alt="">'), 'small.png': PNG, 'big.png': PNG},
    'unknown': {'index.html': page('<img src="pic.heic" alt="">'), 'pic.heic': b'not a picture the build knows'},
    'sprite': {
        'index.html': page('<svg width="10" height="10"><use href="icons.svg#dot"></use></svg>'),
        'icons.svg': '<svg xmlns="http://www.w3.org/2000/svg"><symbol id="dot" viewBox="0 0 2 2"><circle cx="1" cy="1" r="1"/></symbol></svg>',
    },
    'frame': {
        'index.html': page('<iframe src="inner.html" width="100" height="50"></iframe>'),
        'inner.html': page('<p id="inner">inside</p><script src="inner.js"></script>'),
        'inner.js': 'window.inner = 1;',
    },
    'base': {
        'index.html': page('<img src="dot.png" alt=""><script src="app.js"></script>', '<base href="sub/">'),
        'sub/dot.png': PNG, 'sub/app.js': 'window.based = 1;',
    },
    # ---- what the pages above do not reach
    'cssimport': {
        'index.html': page('<p style="background:url(pic/dot.png)">x</p><div style=\'background-image:url("pic/dot.png")\'>y</div>',
                           '<link rel="stylesheet" href="css/main.css"><style>@import "css/extra.css";\n.a{background:url(pic/dot.png)}</style>'),
        'css/main.css': '@import url(sub/deep.css);\nbody{background:url("../pic/dot.png")}',
        'css/sub/deep.css': '.deep{background:url(../../pic/dot.png);color:rgb(9,8,7)}',
        'css/extra.css': '.extra{margin:11px}',
        'pic/dot.png': PNG,
    },
    'alternate': {
        'index.html': page('<p>x</p>', '<link rel="alternate stylesheet" href="dark.css" title="dark"><link rel="stylesheet" href="off.css" disabled>'
                           '<link rel="icon" href="favicon.ico"><link rel="preconnect" href="https://fonts.example">'),
        'dark.css': 'body{background:rgb(0,0,1)}', 'off.css': 'body{color:rgb(0,0,2)}', 'favicon.ico': PNG,
    },
    'gone': {
        'index.html': page('<img src="no.png" alt=""><svg width="4" height="4"><use href="no.svg#a"></use></svg><iframe src="no.html"></iframe>'
                           '<script src="no.js"></script><script src="https://cdn.example/lib.js"></script><img src="https://cdn.example/p.png" alt="">',
                           '<link rel="stylesheet" href="no.css"><link rel="stylesheet" href="//cdn.example/a.css">'
                           '<style>@import "no-import.css";\na{background:url(no-bg.png)}</style>'),
    },
    'webbase': {
        'index.html': page('<img src="img/a.png" alt=""><script src="js/app.js"></script><script>fetch("data.json");</script>',
                           '<base href="https://site.example/app/">'),
        'data.json': '{}',
    },
    'media': {
        'index.html': page('<video poster="p.jpg" controls><source src="clip.webm" type="video/webm"><track src="subs.vtt" kind="captions"></video>'
                           '<audio src="beep.ogg"></audio><audio><source src="a.m4a"><source src="a.flac"></audio>'
                           '<object data="pic.avif" type="image/avif"></object><embed src="pic.gif"><input type="image" src="btn.png" alt="go">'
                           '<svg width="4" height="4"><image href="in.png" width="4" height="4"/><image xlink:href="in2.jfif" width="4" height="4"/></svg>',
                           '<style>@font-face{font-family:F;src:url(f.woff2) format("woff2"),url("f.ttf")}\nbody{cursor:url(c.cur),auto}</style>'),
        'p.jpg': b'not a real jpeg', 'clip.webm': b'webm', 'subs.vtt': 'WEBVTT\n', 'beep.ogg': b'ogg', 'a.m4a': b'm4a', 'a.flac': b'flac',
        'pic.avif': b'avif', 'pic.gif': b'GIF89a', 'btn.png': PNG, 'in.png': PNG, 'in2.jfif': b'jfif', 'f.woff2': b'woff2', 'f.ttf': b'ttf',
        'c.cur': b'cur',
    },
    'charset': {
        'index.html': page('<script charset="euc-kr" src="old.js"></script><script src="wide.js"></script>', '<link rel="stylesheet" href="old.css">'),
        'old.js': 'window.old = "가나다";'.encode('euc-kr'),
        'wide.js': '﻿window.wide = "넓다";'.encode('utf-16-le'),
        'old.css': '@charset "euc-kr";\np::after{content:"한글"}'.encode('euc-kr'),
    },
    'utf16': {'index.html': ('﻿' + page('<p>두 바이트 페이지</p><script>window.wide = "넓다";</script>')).encode('utf-16-le')},
    'fragment': {
        'index.html': '<p id="piece">only a piece of a page</p>\n<script src="app.js"></script>',
        'app.js': 'fetch("d.json"); import("./m.js");',
        'd.json': '[1]', 'm.js': 'export const m = 1;',
    },
    'deferorder': {
        'index.html': '<!DOCTYPE html><html><head><title>t</title><script defer src="a.js"></script><script src="b.js"></script>'
                      '<script defer src="c.js"></script><script async src="d.js"></script><script type="module" defer src="m.js"></script>'
                      '</head><body><p id="x">x</p>',
        'a.js': 'order.push("a");', 'b.js': 'var order = ["b"];', 'c.js': 'order.push("c");', 'd.js': 'window.d = 1;', 'm.js': 'window.m = 1;',
    },
    'rootup': {
        'index.html': page('<img src="/_up/dot.png" alt=""><script src="/_up/lib.js"></script>'),
        '../_up/lib.js': 'window.up = 1;', '../_up/dot.png': PNG,
    },
    'shorttext': {
        'index.html': page('<script>var s = ""; var c = "x", d = \'\', e = ``; fetch("data.json").then(function (r) { return r.json(); });'
                           ' var im = new Image(); im.alt = "" + s; im.src = "img/dot.png";</script>'),
        'data.json': '{"short":1}',
        'img/dot.png': PNG,
    },
    'dataattr': {
        'index.html': page('<div data-bg="img/bg.png" data-list=\'["a.json","b.json"]\' data-json="{&quot;src&quot;:&quot;c.json&quot;}"></div>'
                           '<script>var here = "./", up = "../", all = "sub/"; fetch("/api/data.json?x=1#top"); var t = "text/plain", n = "one.json";</script>'),
        'img/bg.png': PNG, 'a.json': '1', 'b.json': '2', 'c.json': '3', 'one.json': '4',
        'sub/one.json': '{"n":1}', 'sub/two.xyz': 'no', 'api/data.json': '{"api":true}',
    },
    'saved': {
        'index.html': '<!DOCTYPE html>\n<!-- saved from url=(0014)about:internet -->\n<html><head>'
                      '<meta http-equiv="Content-Type" content="text/html; charset=utf-8"><title>t</title></head><body><!-- a note that stays -->'
                      '<script type="application/json" id="d">{"a":"img/x.png"}</script><script type="text/template"><img src="img/x.png"></script>'
                      '<p>x</p></body></html>',
        'img/x.png': PNG,
    },
    'mapscopes': {
        'index.html': page('<script type="module">import data from "./data.json" with { type: "json" };\nimport { x } from "./x.js";</script>',
                           '<script type="importmap">{ "scopes": { "/a/": { "lib": "https://cdn.example/lib.js" } } }</script>'),
        'data.json': '{"k":1}', 'x.js': 'export const x = 1;',
    },
    'limit': {
        'index.html': page('<script>var names = ["one", "two"], p = "tiles/" + names[0] + ".png";</script>'),
        'tiles/a.png': PNG, 'tiles/ab.png': PNG, 'tiles/a_b.png': PNG, 'tiles/B.png': PNG, 'tiles/c.png': PNG,
    },
}

# Pages on which the two builders differ, on purpose (scripts/page_prep.py says why at its top). Parity holds
# both sides to what is written here, so a change in either builder shows.
DIFFERENT = {
    'csscomment': {
        'index.html': page('<p class="a">x</p>', '<style>/* url(gone.png) */ p::after{content:"url(example)"} .a{background:url(dot.png)}</style>'),
        'dot.png': PNG,
    },
    'datalink': {'index.html': page('<p>x</p>', '<link rel="stylesheet" href="data:text/css,p%7Bcolor%3Ared%7D">')},
    'importmedia': {'index.html': page('<p>x</p>', '<style>@import "print.css" print;</style>'), 'print.css': 'p{display:none}'},
    'entity': {
        'index.html': page('<img src="a&amp;b.png" alt=""><p style="background:url(&quot;dot.png&quot;)">x</p>'),
        'a&b.png': PNG, 'dot.png': PNG,
    },
    'photo': {'index.html': page('<img src="photo.png" alt="">'), 'photo.png': PHOTO},
}

_STATE = {}


def setUpModule():
    _STATE['tmp'] = tempfile.TemporaryDirectory(prefix='ppt-html-prep-')
    root = Path(_STATE['tmp'].name) / 'pages'
    for pages in (PAGES, DIFFERENT):
        for name, files in pages.items():
            for rel, content in files.items():
                path = Path(os.path.normpath(root / name / rel))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
    _STATE['root'] = root


def tearDownModule():
    _STATE['tmp'].cleanup()


def windows_build():
    """Every page folder prepared by HtmlPrep.cs (one PowerShell run for all tests). Returns the folder of the pages."""
    if 'windows' not in _STATE:
        driver = Path(_STATE['tmp'].name) / 'driver.ps1'
        driver.write_text(DRIVER, encoding='ascii')
        run = subprocess.run([POWERSHELL, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(driver), '-Repo', str(ROOT),
                              '-Root', str(_STATE['root'])], capture_output=True)
        _STATE['windows'] = '' if run.returncode == 0 else run.stdout.decode('utf-8', 'replace') + run.stderr.decode('utf-8', 'replace')
    if _STATE['windows']:
        raise AssertionError('preparing the pages failed:\n' + _STATE['windows'])
    return _STATE['root']


def python_build():
    """Every page folder prepared by page_prep.py: {name: (document, report)}."""
    if 'python' not in _STATE:
        made = {}
        for name in list(PAGES) + list(DIFFERENT):
            page_prep.FOLDER_MAX_FILES = LIMIT if name == 'limit' else 300
            try:
                prep = page_prep.prepare(_STATE['root'] / name / 'index.html')
            finally:
                page_prep.FOLDER_MAX_FILES = 300
            made[name] = (page_prep.finish_modern(prep.doc, HEAD, TAIL),
                          {'notes': prep.notes, 'missing': prep.missing, 'external': prep.external})
        _STATE['python'] = made
    return _STATE['python']


def decoded(uri):
    return base64.b64decode(uri.split(',', 1)[1])


def table(doc):
    """window.__ihFiles of a prepared document: {address: data URI}."""
    return json.loads(doc.split('window.__ihFiles=', 1)[1].split(';</script>', 1)[0])


def import_map(doc):
    return json.loads(re.search(r'<script type="importmap">(.*?)</script>', doc, re.S)[1])


# the entry that assets/harness-modules.txt asks for, to see whether the browser uses the import map
MODULE_CHECK = 'ih-file/ok'


def module_names(imports):
    """{file name: name in the import map} of the module files of the page."""
    return {n.split('/', 2)[2]: n for n in imports if n.startswith('ih-file/') and n != MODULE_CHECK}


class Checks:
    """What the one document of a page must show, whichever builder made it."""

    CLASSIC = True      # the builder also makes a document for the old engine (IE11)

    def doc(self, name, mode='modern'):
        raise NotImplementedError

    def report(self, name, mode='modern'):
        raise NotImplementedError

    def assertClean(self, name, mode='modern'):
        rep = self.report(name, mode)
        self.assertEqual(rep['missing'], [], name)
        self.assertEqual(rep['external'], [], name)

    def test_a_page_without_such_files_gets_nothing_extra(self):
        doc = self.doc('plain')
        self.assertNotIn('__ihFiles', doc)
        self.assertNotIn('importmap', doc)
        self.assertClean('plain')

    def test_deferred_script_runs_after_the_body(self):
        doc = self.doc('defer')
        self.assertLess(doc.index('id="late"'), doc.index('window.sawLate'))
        self.assertLess(doc.index('window.sawLate'), doc.index('<!--ih:tail-->'))
        self.assertNotIn('defer', doc.split('<body', 1)[1].split('window.sawLate', 1)[0].rsplit('<script', 1)[1])
        self.assertClean('defer')
        if self.CLASSIC:
            # the document for the old engine (IE11) orders them the same way; the Mac builder makes none
            self.assertLess(self.doc('defer', 'classic').index('id="late"'), self.doc('defer', 'classic').index('window.sawLate'))

    def test_style_sheets_that_a_page_loads_late_are_in_the_page(self):
        doc = self.doc('preload')
        self.assertIn('color:rgb(1,2,3)', doc)
        self.assertIn('margin:7px', doc)
        self.assertNotIn('media="print"', doc)
        self.assertNotIn('rel="preload"', doc)
        self.assertClean('preload')

    def test_addresses_from_the_root_of_a_site(self):
        doc = self.doc('rooted')
        self.assertIn('window.rooted = 1;', doc)
        self.assertIn('margin:3px', doc)
        self.assertIn('src="data:image/png;base64,', doc)
        self.assertClean('rooted')

    def test_files_a_script_asks_for_while_the_page_runs(self):
        doc = self.doc('runtime')
        files = table(doc)
        self.assertEqual(sorted(files), ['data/items.json', 'data/table.csv', 'icons/one.png', 'icons/two.png', 'img/dyn.png', 'img/lazy.png',
                                         'tiles/t-one.png', 'worker.js'])
        self.assertEqual(decoded(files['data/items.json']), b'{"items":[1,2,3]}')
        self.assertTrue(files['data/items.json'].startswith('data:application/json;charset=utf-8;base64,'))
        self.assertTrue(files['worker.js'].startswith('data:text/javascript;charset=utf-8;base64,'))
        # the table and the code that hands the files out stand before everything of the page
        self.assertLess(doc.index('window.__ihFiles='), doc.index('window.__ihFilesOn'))
        self.assertLess(doc.index('window.__ihFilesOn'), doc.index('class="lazy"'))
        self.assertTrue(any('8 file(s) that the page loads while it runs' in n for n in self.report('runtime')['notes']))
        self.assertClean('runtime')

    def test_the_old_engine_gets_no_file_table(self):
        self.assertNotIn('__ihFiles', self.doc('runtime', 'classic'))
        self.assertNotIn('ih-file/', self.doc('module', 'classic'))

    def test_module_files_go_into_an_import_map(self):
        doc = self.doc('module')
        imports = import_map(doc)['imports']
        names = module_names(imports)
        self.assertEqual(sorted(names), ['deep.js', 'dyn.js', 'side.js', 'util.js'])
        # import("./dyn.js") goes through the loader of assets/harness-modules.txt, which is the browser's own
        # import() wherever the import map is used
        for line in ('from "%s"' % names['util.js'], 'from "%s"' % names['deep.js'], 'import "%s"' % names['side.js'], '__ihImport("%s")' % names['dyn.js']):
            self.assertIn(line, doc)
        self.assertNotIn('import("%s")' % names['dyn.js'], doc)
        # what loads the modules where the import map is not used (PowerPoint for Mac) stands right after the map
        self.assertEqual(imports[MODULE_CHECK], 'data:text/javascript,export default 1')
        places = [doc.index(mark) for mark in ('<script type="importmap">', 'window.__ihDyn=function(u){return import(u)}',
                                               'window.__ihImport = function', '<script type="module"')]
        self.assertEqual(places, sorted(places))
        # a file imports by the names of the map too: its own folder is gone (and two files may import each other)
        util = decoded(imports[names['util.js']]).decode('utf-8')
        deep = decoded(imports[names['deep.js']]).decode('utf-8')
        self.assertIn('from "%s"' % names['deep.js'], util)
        self.assertIn('from "%s"' % names['util.js'], deep)
        self.assertLess(doc.index('<script type="importmap">'), doc.index('<script type="module"'))
        self.assertClean('module')

    def test_the_import_map_of_the_page_is_kept_and_filled(self):
        doc = self.doc('importmap')
        self.assertEqual(doc.count('type="importmap"'), 1)
        imports = import_map(doc)['imports']
        self.assertTrue(imports['lib'].startswith('data:text/javascript'))
        self.assertEqual(imports['cdn'], 'https://cdn.example/x.js')
        more = [n for n in imports if n.endswith('/more.js')]
        self.assertEqual(len(more), 1)
        self.assertIn('import "%s"' % more[0], doc)

    def test_an_import_map_without_imports_gets_them(self):
        doc = self.doc('mapscopes')
        self.assertEqual(doc.count('type="importmap"'), 1)
        whole = import_map(doc)
        self.assertEqual(whole['scopes'], {'/a/': {'lib': 'https://cdn.example/lib.js'}})
        names = module_names(whole['imports'])
        self.assertEqual(sorted(names), ['data.json', 'x.js'])
        self.assertIn(MODULE_CHECK, whole['imports'])
        self.assertIn('window.__ihImport = function', doc)
        # a file that is imported as data (import ... with { type: "json" }) goes in under its own type
        self.assertTrue(whole['imports'][names['data.json']].startswith('data:application/json;charset=utf-8;base64,'))
        self.assertEqual(decoded(whole['imports'][names['data.json']]), b'{"k":1}')
        self.assertClean('mapscopes')

    def test_linked_files_in_the_encoding_of_the_page(self):
        self.assertIn('window.word = "한글";', self.doc('euckr'))

    def test_linked_files_that_name_their_own_encoding(self):
        # <script charset>, @charset in the first line of a style sheet, a byte order mark
        doc = self.doc('charset')
        self.assertIn('window.old = "가나다";', doc)
        self.assertIn('p::after{content:"한글"}', doc)
        self.assertIn('window.wide = "넓다";', doc)
        self.assertNotIn('charset="euc-kr"', doc)
        self.assertClean('charset')

    def test_page_in_utf16(self):
        doc = self.doc('utf16')
        self.assertIn('<p>두 바이트 페이지</p>', doc)
        self.assertIn('window.wide = "넓다";', doc)

    def test_content_security_policy_of_a_server_is_taken_out(self):
        doc = self.doc('csp')
        self.assertNotIn('Content-Security-Policy', doc)
        self.assertTrue(any('Content-Security-Policy' in n for n in self.report('csp')['notes']))

    def test_picture_with_srcset_only(self):
        self.assertRegex(self.doc('srcset'), r'<img[^>]*\ssrc="data:image/png;base64,')
        self.assertNotIn('srcset', self.doc('srcset'))
        self.assertClean('srcset')

    def test_file_type_the_build_does_not_embed_is_reported(self):
        self.assertTrue(any('pic.heic' in n and 'not put inside the page' in n for n in self.report('unknown')['notes']))
        self.assertIn('src="pic.heic"', self.doc('unknown'))

    def test_svg_sprite_file(self):
        doc = self.doc('sprite')
        self.assertIn('<symbol id="dot"', doc)
        self.assertRegex(doc, r'<use href="#dot"')
        self.assertClean('sprite')

    def test_page_in_a_frame(self):
        doc = self.doc('frame')
        self.assertRegex(doc, r'<iframe[^>]*\ssrcdoc="')
        self.assertIn('window.inner = 1;', doc)
        self.assertNotIn('src="inner.html"', doc)
        self.assertClean('frame')

    def test_base_href_of_a_folder(self):
        doc = self.doc('base')
        self.assertIn('window.based = 1;', doc)
        self.assertIn('src="data:image/png;base64,', doc)
        self.assertNotIn('<base', doc)
        self.assertClean('base')

    def test_base_href_of_a_web_site(self):
        # every relative address is an address of that site: nothing of the page's folder goes in
        rep = self.report('webbase')
        self.assertEqual(rep['external'], ['https://site.example/app/img/a.png', 'https://site.example/app/js/app.js'])
        self.assertEqual(rep['missing'], [])
        self.assertTrue(any('<base href="https://site.example/app/">' in n for n in rep['notes']))
        self.assertNotIn('__ihFiles', self.doc('webbase'))

    def test_style_sheets_that_import_others(self):
        # each sheet's addresses are read from the folder of that sheet
        doc = self.doc('cssimport')
        self.assertIn('color:rgb(9,8,7)', doc)
        self.assertIn('margin:11px', doc)
        self.assertNotIn('@import', doc)
        self.assertNotIn('dot.png', doc)
        self.assertEqual(doc.count('data:image/png;base64,'), 5)
        for name in ('deep.css', 'main.css', 'extra.css'):
            self.assertIn('inlined style sheet ' + name, self.report('cssimport')['notes'])
        self.assertClean('cssimport')

    def test_style_sheet_that_is_off_stays_a_link(self):
        doc = self.doc('alternate')
        dark = re.search(r'<link rel="alternate stylesheet" href="(data:text/css;charset=utf-8;base64,[^"]+)" title="dark">', doc)
        self.assertEqual(decoded(dark[1]), b'body{background:rgb(0,0,1)}')
        off = re.search(r'<link rel="stylesheet" href="(data:text/css;charset=utf-8;base64,[^"]+)" disabled>', doc)
        self.assertEqual(decoded(off[1]), b'body{color:rgb(0,0,2)}')
        # the icon of a browser tab and a hint to connect early mean nothing inside a presentation
        self.assertNotIn('favicon', doc)
        self.assertNotIn('fonts.example', doc)
        self.assertEqual(sum('inside its <link>' in n for n in self.report('alternate')['notes']), 2)
        self.assertClean('alternate')

    def test_what_is_not_there_and_what_is_on_the_internet_is_listed(self):
        rep = self.report('gone')
        self.assertEqual(sorted(rep['missing']), ['no-bg.png (css url)', 'no-import.css (@import)', 'no.css (style sheet)', 'no.html (<iframe src>)',
                                                  'no.js (script)', 'no.png (<img src>)', 'no.svg#a (<use href>)'])
        self.assertEqual(sorted(rep['external']), ['//cdn.example/a.css', 'https://cdn.example/lib.js', 'https://cdn.example/p.png'])
        doc = self.doc('gone')
        for kept in ('src="no.png"', 'href="no.css"', 'src="https://cdn.example/lib.js"', 'src="no.html"'):
            self.assertIn(kept, doc)

    def test_sound_video_fonts_and_the_other_places_of_a_picture(self):
        doc = self.doc('media')
        for kind in ('image/jpeg', 'video/webm', 'text/vtt', 'audio/ogg', 'audio/mp4', 'audio/flac', 'image/avif', 'image/gif', 'image/png',
                     'font/woff2', 'application/x-font-ttf', 'image/x-icon'):
            self.assertIn('data:%s;base64,' % kind, doc)
        self.assertRegex(doc, r'<object data="data:image/avif;base64,')
        self.assertRegex(doc, r'<video poster="data:image/jpeg;base64,')
        self.assertRegex(doc, r'<image xlink:href="data:image/jpeg;base64,')
        self.assertEqual(self.report('media')['notes'], [])
        self.assertClean('media')

    def test_page_without_html_head_and_body(self):
        doc = self.doc('fragment')
        self.assertTrue(doc.startswith('<!DOCTYPE html>\n<html>\n<head>'))
        self.assertLess(doc.index('<body>'), doc.index('window.__ihFiles='))
        self.assertLess(doc.index('window.__ihFilesOn'), doc.index('<script type="importmap">'))
        self.assertLess(doc.index('<script type="importmap">'), doc.index('id="piece"'))
        self.assertEqual(list(table(doc)), ['d.json'])
        self.assertTrue(doc.rstrip().endswith('<!--/ih:tail--></body>\n</html>'))
        self.assertClean('fragment')

    def test_deferred_scripts_keep_their_order_among_the_others(self):
        # b (where it stands), then the page, then a and c; async and module scripts stay where they are
        doc = self.doc('deferorder')
        marks = ['var order = ["b"];', 'window.d = 1;', 'window.m = 1;', 'id="x"', 'order.push("a");', 'order.push("c");', '<!--ih:tail-->']
        places = [doc.index(m) for m in marks]
        self.assertEqual(places, sorted(places))
        self.assertIn('2 deferred script(s) (<script defer src>) run at the end of the page, in their order', self.report('deferorder')['notes'])
        self.assertClean('deferorder')

    def test_address_from_the_root_is_looked_for_in_the_folders_above(self):
        doc = self.doc('rootup')
        self.assertIn('window.up = 1;', doc)
        self.assertIn('src="data:image/png;base64,', doc)
        self.assertClean('rootup')

    def test_empty_and_one_letter_texts_do_not_hide_the_files_after_them(self):
        # "" and "x" on a line: the files named later on that line are still found
        files = table(self.doc('shorttext'))
        self.assertEqual(sorted(files), ['data.json', 'img/dot.png'])
        self.assertEqual(decoded(files['data.json']), b'{"short":1}')
        self.assertClean('shorttext')

    def test_which_quoted_texts_bring_a_file_in(self):
        # an address in a data- attribute, a folder, an address from the root with ?query, a bare file name.
        # "./" and "../" bring nothing (that would be everything around the page), nor does a list in an attribute.
        files = table(self.doc('dataattr'))
        self.assertEqual(sorted(files), ['api/data.json', 'img/bg.png', 'one.json', 'sub/one.json'])
        self.assertEqual(decoded(files['api/data.json']), b'{"api":true}')

    def test_what_is_not_a_script_is_not_read_for_addresses(self):
        doc = self.doc('saved')
        self.assertNotIn('__ihFiles', doc)
        self.assertNotIn('saved from url', doc)
        self.assertNotIn('Content-Type', doc)
        self.assertIn('<!-- a note that stays -->', doc)
        self.assertIn('<script type="text/template"><img src="img/x.png"></script>', doc)

    def test_files_of_a_folder_up_to_the_limit(self):
        # in the order of the names without regard to case (a.png, ab.png, a_b.png, B.png, c.png), LIMIT of them
        files = table(self.doc('limit'))
        self.assertEqual(list(files), ['tiles/a.png', 'tiles/ab.png'])
        note = [n for n in self.report('limit')['notes'] if 'NOT put inside the page' in n]
        self.assertEqual(len(note), 1)
        self.assertIn('addresses that start with "tiles/": 3 file(s) of that folder were NOT put inside the page (at most %d files and 24.0 MB'
                      % LIMIT, note[0])


@unittest.skipUnless(POWERSHELL, 'HtmlPrep.cs is compiled by Windows PowerShell')
class HtmlPrep(Checks, unittest.TestCase):
    """The Windows builder: scripts/cs/HtmlPrep.cs."""

    @classmethod
    def setUpClass(cls):
        cls.root = windows_build()

    def doc(self, name, mode='modern'):
        return (self.root / name / ('out.%s.html' % mode)).read_text(encoding='utf-8')

    def report(self, name, mode='modern'):
        return json.loads((self.root / name / 'out.json').read_text(encoding='utf-8-sig'))[mode]


class PagePrep(Checks, unittest.TestCase):
    """The Mac builder: scripts/page_prep.py. The same pages and the same checks, on every system."""

    CLASSIC = False     # it makes modern-engine documents only

    @classmethod
    def setUpClass(cls):
        cls.made = python_build()

    def doc(self, name, mode='modern'):
        self.assertEqual(mode, 'modern', 'the Mac builder makes no document for the old engine')
        return self.made[name][0]

    def report(self, name, mode='modern'):
        self.assertEqual(mode, 'modern', 'the Mac builder makes no document for the old engine')
        return self.made[name][1]

    def test_the_old_engine_gets_no_file_table(self):
        self.skipTest('does not apply to the Mac builder: the document for the old engine (IE11) is made by the Windows builder '
                      'only (HtmlPrep.Begin without "modern"); a deck of the Mac builder has no such document')

    def test_pieces_of_a_page_are_cut_as_the_windows_build_cuts_them(self):
        # page_prep cuts with a pattern that takes long texts a run at a time; HtmlPrep.SegRx is the plain one
        plain = re.compile(r'<!--[\s\S]*?-->|<script\b[^>]*>[\s\S]*?</script\s*>|<style\b[^>]*>[\s\S]*?</style\s*>', re.I)
        texts = [made[0] for made in self.made.values()] + [
            '<!-- a --><!---><p>--></p><!-- - -- -->x<!-- open',
            '<SCRIPT>if (a<b) { s = "</scr" + "ipt>"; }</Script ><style>a::after{content:"</sty"}</STYLE\n><script>never closed',
            '<script src=a.js/></script><script>x = "<!-- not a comment -->";</script><style></style><scripts>x</scripts>',
            '<style>a{}</style ><!--<script>-->y</script><script type="module">import("./a.js")</script   >',
        ]
        for text in texts:
            self.assertEqual([m.span() for m in page_prep._SEG.finditer(text)], [m.span() for m in plain.finditer(text)], text[:80])
            self.assertEqual(page_prep.join(page_prep.split(text)), text)

    def test_linked_file_that_is_not_utf8_in_a_page_that_names_no_encoding(self):
        # The Windows builder reads such a file in the code page of the PC. A Mac has none: the file is named.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'index.html').write_text(page('<script src="old.js"></script><script>fetch("old.csv");</script>'), encoding='utf-8')
            (root / 'old.js').write_bytes('window.word = "한글";'.encode('euc-kr'))
            (root / 'old.csv').write_bytes('이름,값\n'.encode('euc-kr'))
            with self.assertRaisesRegex(ValueError, r'^old\.js: the file is not UTF-8 text'):
                page_prep.prepare(root / 'index.html')
            # a file the page asks for while it runs goes in as it is: the page may read its bytes itself
            (root / 'old.js').write_text('window.word = 1;', encoding='utf-8')
            files = table(page_prep.prepare(root / 'index.html').doc)
            self.assertTrue(files['old.csv'].startswith('data:text/csv;base64,'))
            self.assertEqual(decoded(files['old.csv']), '이름,값\n'.encode('euc-kr'))
            # a page that is neither UTF-8 nor says what it is
            (root / 'index.html').write_bytes('<p>한글</p>'.encode('euc-kr'))
            with self.assertRaisesRegex(ValueError, r'^index\.html: the file is not UTF-8 text'):
                page_prep.prepare(root / 'index.html')

    def test_document_without_a_harness_for_the_content_block(self):
        # what html2ppt.ps1 hands to native_slides.py: StripHarness of the modern-engine document
        doc = self.made['runtime'][0]
        bare = page_prep.strip_harness(doc)
        self.assertNotIn('ih:head', bare)
        self.assertNotIn('ih:tail', bare)
        self.assertNotIn('X-UA-Compatible', bare)
        self.assertIn('window.__ihFiles=', bare)
        prep = page_prep.prepare(_STATE['root'] / 'runtime' / 'index.html')
        self.assertEqual(page_prep.plain_document(page_prep.skeleton(prep.doc)), bare)
        self.assertTrue(bare.startswith('<!DOCTYPE html>\n<html lang="ko"><head><script>window.__ihFiles='))

    def test_known_differences_on_this_side(self):
        made = self.made
        self.assertEqual(made['csscomment'][1]['missing'], [])
        self.assertIn('/* url(gone.png) */ p::after{content:"url(example)"} .a{background:url("data:image/png;base64,', made['csscomment'][0])
        self.assertEqual(made['datalink'][1]['missing'], [])
        self.assertIn('<link rel="stylesheet" href="data:text/css,p%7Bcolor%3Ared%7D">', made['datalink'][0])
        rule = re.search(r'<style>@import url\("(data:text/css;charset=utf-8;base64,[^"]+)"\) print;</style>', made['importmedia'][0])
        self.assertEqual(decoded(rule[1]), b'p{display:none}')
        self.assertEqual(made['entity'][1]['missing'], [])
        self.assertRegex(made['entity'][0], r'<img src="data:image/png;base64,[^"]+" alt=""><p style="background:url\(data:image/png;base64,[^"]+\)">')
        # a picture goes in as the file is, whatever its size
        self.assertIn('<img src="data:image/png;base64,%s" alt="">' % base64.b64encode(PHOTO).decode('ascii'), made['photo'][0])
        self.assertEqual(made['photo'][1]['notes'], [])


def facts(doc):
    """What a prepared document holds, apart from how its text is written: the files of its table and of its
    import map, every file that is inside it as a data: address, and its scripts in the order they run."""
    return {
        'table': table(doc) if 'window.__ihFiles=' in doc else {},
        'import map': import_map(doc) if '<script type="importmap">' in doc else {},
        'embedded': sorted(re.findall(r'data:[\w/+.-]+(?:;charset=[\w-]+)?;base64,[A-Za-z0-9+/=]*', doc)),
        'scripts': re.findall(r'<script\b[^>]*>[\s\S]*?</script\s*>', doc, re.I),
    }


@unittest.skipUnless(POWERSHELL, 'HtmlPrep.cs is compiled by Windows PowerShell')
class Parity(unittest.TestCase):
    """The same page folder through both builders."""

    @classmethod
    def setUpClass(cls):
        cls.root = windows_build()
        cls.made = python_build()

    def windows(self, name):
        return ((self.root / name / 'out.modern.html').read_text(encoding='utf-8'),
                json.loads((self.root / name / 'out.json').read_text(encoding='utf-8-sig'))['modern'])

    def test_same_files_same_order_of_scripts_same_report(self):
        for name in PAGES:
            with self.subTest(page=name):
                win, mac = self.windows(name), self.made[name]
                theirs, ours = facts(win[0]), facts(mac[0])
                for what in theirs:
                    self.assertEqual(ours[what], theirs[what], '%s: %s' % (name, what))
                for what in ('notes', 'missing', 'external'):
                    self.assertEqual(mac[1][what], win[1][what], '%s: %s' % (name, what))

    def test_same_text(self):
        # More than is asked of the builders (the same files, reachable the same way, in the same order): today the
        # documents are the same text. If a builder comes to write the same thing differently, drop this page here.
        for name in PAGES:
            with self.subTest(page=name):
                self.assertEqual(self.made[name][0], self.windows(name)[0])

    def test_known_differences(self):
        # scripts/page_prep.py, "Where this module differs from HtmlPrep.cs on purpose"
        win = {name: self.windows(name) for name in DIFFERENT}
        mac = self.made
        # a comment and a string of a style sheet are read as addresses by the Windows builder
        self.assertEqual(win['csscomment'][1]['missing'], ['gone.png (css url)', 'example (css url)'])
        self.assertEqual(mac['csscomment'][1]['missing'], [])
        # a style sheet that is a data: address already
        self.assertEqual(win['datalink'][1]['missing'], ['data:text/css,p%7Bcolor%3Ared%7D (style sheet)'])
        self.assertEqual(mac['datalink'][1]['missing'], [])
        # @import with a condition: the Windows builder puts the sheet in the place of the rule, for every medium
        self.assertIn('<style>p{display:none}</style>', win['importmedia'][0])
        self.assertIn(') print;</style>', mac['importmedia'][0])
        # character references in an address
        self.assertEqual(win['entity'][1]['missing'], ['a&amp;b.png (<img src>)', '&quot;dot.png&quot; (style attribute)'])
        self.assertEqual(mac['entity'][1]['missing'], [])
        # a large picture: the Windows builder makes a photograph a JPEG file (and scales down what is larger than
        # a 4K screen can show); Python has no picture codec without a package, so the file goes in as it is
        self.assertGreater(len(PHOTO), 300 * 1024)
        self.assertRegex(win['photo'][1]['notes'][0], r'^picture photo\.png: 360 x 360 px, \d+ KB -> 360 x 360 px JPEG, \d+ KB \(was PNG\)$')
        self.assertIn('<img src="data:image/jpeg;base64,', win['photo'][0])
        self.assertIn('<img src="data:image/png;base64,', mac['photo'][0])
        self.assertEqual(mac['photo'][1]['notes'], [])
        for name in DIFFERENT:
            self.assertEqual(mac[name][1]['external'], win[name][1]['external'], name)


class FilesHarness(unittest.TestCase):
    """assets/harness-files.txt and assets/harness-modules.txt are folded into one line by the build: block
    comments only, ASCII only."""

    def test_source_can_be_folded(self):
        for name in ('harness-files.txt', 'harness-modules.txt'):
            text = (ROOT / 'assets' / name).read_text(encoding='ascii')
            code = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
            bare = re.sub(r'"(?:[^"\n\\]|\\.)*"|\'[^\'\n]*\'|/(?:[^/\n\\]|\\.)+/[gimsuy]*', '', code)
            self.assertNotIn('//', bare, name + ': a line comment would swallow the rest of the folded line')
            self.assertNotIn('</script', code, name)

    def test_both_builders_fold_it_the_same_way(self):
        shim = page_prep.files_shim()
        self.assertNotIn('\n', shim)
        self.assertNotIn('/*', shim)
        self.assertTrue(shim.startswith('(function () { var F = window.__ihFiles'))
        modules = page_prep.modules_shim()
        self.assertNotIn('\n', modules)
        self.assertNotIn('/*', modules)
        self.assertTrue(modules.startswith('(function () { if (window.__ihImport) { return; }'))
        if POWERSHELL:
            doc = (windows_build() / 'runtime' / 'out.modern.html').read_text(encoding='utf-8')
            self.assertIn('</script><script>' + shim + '</script>', doc)
            doc = (windows_build() / 'module' / 'out.modern.html').read_text(encoding='utf-8')
            self.assertIn('<script>window.__ihDyn=function(u){return import(u)}</script>'
                          '<script>window.__ihDyn2=function(u,o){return import(u,o)}</script><script>' + modules + '</script>', doc)

    def test_a_module_as_a_function_exports_what_the_module_exports(self):
        # Where the import map is not used (the content block of PowerPoint for Mac) assets/harness-modules.txt
        # turns every module file into a function. dev/test_module_transform.js runs modules of many shapes
        # through that and looks at what they export; it needs Node.js and nothing else.
        node = shutil.which('node')
        if node is None:
            self.skipTest('Node.js is not installed')
        run = subprocess.run([node, str(ROOT / 'dev' / 'test_module_transform.js')], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stdout.decode('utf-8', 'replace') + run.stderr.decode('utf-8', 'replace'))


class PythonSources(unittest.TestCase):
    """The Python scripts run with what a Mac has out of the box: /usr/bin/python3 (3.9), no packages."""

    def test_syntax_of_python_3_9_and_the_standard_library_only(self):
        own = {p.stem for p in (ROOT / 'scripts').glob('*.py')}
        known = getattr(sys, 'stdlib_module_names', None)     # Python 3.10 and later
        for path in sorted((ROOT / 'scripts').glob('*.py')):
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=path.name, feature_version=(3, 9))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and not node.level:
                    names = [node.module]
                for name in names:
                    top = name.split('.')[0]
                    if known is not None and top not in own and top != 'PIL':
                        self.assertIn(top, known, '%s imports %s' % (path.name, name))


if __name__ == '__main__':
    unittest.main()
