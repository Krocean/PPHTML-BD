"""What the build does to a page before a presentation gets it (scripts/page_prep.py).

A page in a browser has its folder next to it and the internet around it; a page in a presentation has nothing but itself.
Each test looks at the one document that is made of a small page, written the way people write pages (deferred scripts, a
style sheet that is loaded late, addresses from the root of a site or of the internet, files that a script asks for while
the page runs, modules, an old encoding). Neither PowerPoint nor a browser nor the internet is used.
"""

import ast
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unicodedata import normalize
from unittest.mock import patch
from zlib import crc32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import block  # noqa: E402
import page_prep  # noqa: E402

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
HEAD, TAIL = '<script>/*head*/</script>', '<script>/*tail*/</script>'


# The page 'limit' is prepared with this many files allowed through the start of an address.
LIMIT = 2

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
        'lib/deep.js': 'import { greet } from "../js/util.js";\nexport const two = 2, icon = () => fetch("data:,1");\nexport default "deep";',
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
    'srcset': {
        'index.html': page('<img id="a" srcset="1.png 1x, 2.png 2x" alt=""><img id="b" src="1.png" srcset="1.png 400w, 3.png 1600w" sizes="50vw">'
                           '<picture><source type="image/avif" srcset="4.png"><source type="image/webp" srcset="5.png"><img id="c" src="6.png"></picture>'
                           '<picture><source media="(min-width: 9in)" srcset="7.png, 8.png 2x"><source media="(min-width: 9in)" srcset="5.png"><source srcset="none.png"><source type="image/jxl" srcset="5.png"><img id="d" src="9.png"></picture><img id="e" src="1.png">'),
        **{f'{n}.png': PNG + bytes([n]) for n in range(1, 10)}},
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
        'index.html': page('<base-card href="none/">a tag of its own</base-card><img src="dot.png" alt=""><script src="app.js"></script>', '<base href="sub/">'),
        'sub/dot.png': PNG, 'sub/app.js': 'window.based = 1;',
    },
    # ---- what the pages above do not reach
    'cssimport': {
        # the third as React writes it, the last two in ways of long ago and of today
        'index.html': page('<p style="background:url(pic/dot.png)">x</p><div style=\'background-image:url("pic/dot.png")\'>y</div><i style="background:url(&#x27;pic/dot.png&#x27;)">z</i>'
                           '<table background="pic/dot.png"><tr><td style="background-image:image-set(&quot;pic/dot.png&quot; 1x, \'pic/dot.png\' type(&quot;image/png&quot;) 2x)">t</td></tr></table>',
                           '<link rel="stylesheet" href="css/main.css"><style>@import "css/extra.css";\n.a{background:url(pic/dot.png)}</style>'),
        'css/main.css': '@import url(sub/deep.css);\nbody{background:url("../pic/dot.png")}',
        'css/sub/deep.css': '@import "last.css"',
        'css/sub/last.css': '.deep{background:url(../../pic/dot.png);color:rgb(9,8,7)}',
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
                           '<script src="no.js"></script><script src="https://cdn.example/no-lib.js"></script><img src="https://cdn.example/p.png" alt="">',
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
    'texts': {
        'index.html': page('<button onclick="document.querySelector(\'img\').src = \'img/1.png\'">x</button><script type="application/json">{"first": "img/2.png"}</script>'
                           '<script>const n = 1, d = document.body; d.style.backgroundImage = "url(img/3.png)"; d.innerHTML = \'<img src="img/4.png"><i style="background:url(img/5.png)"></i>\' + `<img src=set/${n}.png>`;\n'
                           'new FontFace("x", "url(f/a.woff2) format(\'woff2\')"); fetch("data/list.json"); add("css/late.css"); add("js/more.js");</script>'),
        'data/list.json': '[{"picture": "img/6.png"}]', 'css/late.css': 'i{background:url(../img/1.png)}', 'js/more.js': 'show("img/7.png")', 'f/a.woff2': b'font',
        **{f'img/{n}.png': PNG for n in range(1, 9)}, 'set/a.png': PNG, 'set/b.png': PNG,
    },
    'oddnames': {
        'index.html': page('<img src="img/\ud55c.png" alt=""><script>const a = ["img/a (1).png", "img/it\'s.png", "img/a, b.png", "img\\/5.png", "img\\/\\ud55c.png"], r = /\\d+"/.test("x\\n"), z = "img/after.png", '
                           'l = "' + 'y' * 400 + '", k = "img/long.png", others = ["other.html"];</script>'),
        **{f'img/{n}.png': PNG for n in ('a (1)', "it's", 'a, b', '5', normalize('NFD', '\ud55c'), 'after', 'long', 'another')}, 'other.html': page('<img src="img/another.png">'),
    },
    'quoted': {
        'index.html': page('<p id="r"></p><button onclick="r.innerHTML=\'<img src=img/1.png>\'">b</button><div data-html="<img src=\'img/1.png\'>"></div><img alt="a > b" src=img/1.png><script src="v.js"></script><img src="photo">',
                           '<style>@import url(https://fonts.example/css2?family=Inter:wght@400;700&display=swap);\nh1{color:red}</style><meta http-equiv="refresh" content="0;url=2.html">'
                           '<style>@font-face{font-family:E;src:url(e.eot);src:url(e.eot?#iefix) format("embedded-opentype"),url(e.woff2)}</style>'),
        'v.js': 'window.V = s => s == "<!--" || s == "<script>"', 'img/1.png': PNG, 'photo': PNG, 'e.eot': b'eot', 'e.woff2': b'woff2',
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
    'csscomment': {
        'index.html': page('<p class="a">x</p>', '<style>/* url(gone.png) */ p::after{content:"url(example)"} .a{background:url(dot.png)}</style>'),
        'dot.png': PNG,
    },
    'datalink': {'index.html': page('<p>x</p>', '<link rel="stylesheet" href="data:text/css,p%7Bcolor%3Ared%7D">')},
    'importmedia': {'index.html': page('<p>x</p>', '<style>@import "print.css" print;@import url(print.css) layer(base) supports(display:grid) (min-width:1px);</style>'), 'print.css': 'p{display:none}'},
    'entity': {
        'index.html': page('<img src="a&amp;b.png" alt=""><p style="background:url(&quot;dot.png&quot;)">x</p>'),
        'a&b.png': PNG, 'dot.png': PNG,
    },
    # ---- a page that takes its things from the internet (INTERNET, below)
    'online': {
        'index.html': page('<h1>x</h1><img src="https://pics.example/logo?size=2" alt=""><script src="//cdn.example/lib.js" integrity="sha384-x" crossorigin></script>'
                           '<script type="module">import * as T from "three"; import { O } from "three/addons/controls/O.js"; import("https://cdn.example/late.js");</script>',
                           '<link rel="stylesheet" href="https://cdn.example/css/a.css"><style>@import url(https://cdn.example/css/b.css);\n'
                           '@font-face{font-family:W;src:url(https://cdn.example/w.woff2)}</style>'
                           '<script type="importmap">{"imports":{"three":"https://cdn.example/three.js","three/addons/":"https://cdn.example/jsm/"}}</script>'),
    },
    'mapfolder': {
        'index.html': page('<script type="module">import "lib/a.js";</script>', '<script type="importmap">{"imports":{"lib/":"./vendor/"}}</script>'),
        'vendor/a.js': 'import "./b.js"; window.a = 1;', 'vendor/b.js': 'window.b = 1;',
    },
}

# What the internet has: address -> (type, text or bytes)
INTERNET = {
    'https://pics.example/logo?size=2': ('image/png', PNG),
    'https://cdn.example/lib.js': ('text/javascript', 'window.lib = 1;'),
    'https://cdn.example/css/a.css': ('text/css', 'body{background:url(../img/bg.png)}'),
    'https://cdn.example/css/b.css': ('text/css', '.b{margin:9px}'),
    'https://cdn.example/img/bg.png': ('image/png', PNG),
    'https://cdn.example/three.js': ('text/javascript', 'export const R = 1;'),
    'https://cdn.example/jsm/controls/O.js': ('application/javascript', 'import { R } from "three"; import { u } from "../util.js"; export const O = R + u;'),
    'https://cdn.example/jsm/util.js': ('text/javascript', 'export const u = 2;'),
    'https://cdn.example/late.js': ('text/javascript', 'export default 3;'),
}
_STATE = {}


def fetch(url):
    kind, data = INTERNET.get(url, (None, None))
    return kind and (kind, None, data.encode() if isinstance(data, str) else data)


def setUpModule():
    page_prep._fetch = fetch
    _STATE['tmp'] = tempfile.TemporaryDirectory(prefix='ppt-html-prep-')
    root = _STATE['root'] = Path(_STATE['tmp'].name) / 'pages'
    for name, files in PAGES.items():
        for rel, content in files.items():
            path = Path(os.path.normpath(root / name / rel))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
    for name in PAGES:
        page_prep.FOLDER_FILES = LIMIT if name == 'limit' else 300
        made = page_prep.prepare(root / name / 'index.html')
        _STATE[name] = page_prep.finish(made.doc, HEAD, TAIL), made
    page_prep.FOLDER_FILES = 300


def tearDownModule():
    _STATE['tmp'].cleanup()


def decoded(uri):
    return base64.b64decode(uri.split(',', 1)[1])


def table(doc):
    """window.__ihFiles of a prepared document: {address: data URI}."""
    return json.loads(doc.split('window.__ihFiles=Object.assign(window.__ihFiles||{},', 1)[1].split(');</script>', 1)[0])


def import_map(doc):
    found = re.search(r'<script>window\.__ihMap=(.*?);\(function.*?scopes:(.*?)\}\);', doc, re.S)
    return {'imports': json.loads(found[1]), 'scopes': json.loads(found[2])}


# the entry that assets/js/modules.js asks for, to see whether the browser uses the import map
MODULE_CHECK = 'ih-file/ok'


def module_names(imports):
    """{file name: name in the import map} of the module files of the page."""
    return {n.split('/', 2)[2]: n for n in imports if n.startswith('ih-file/') and n != MODULE_CHECK}


class Pages(unittest.TestCase):
    def doc(self, name):
        return _STATE[name][0]

    def report(self, name):
        return vars(_STATE[name][1])

    def assertClean(self, name):
        self.assertEqual((self.report(name)['missing'], self.report(name)['external']), ([], []), name)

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
        self.assertClean('runtime')

    def test_module_files_go_into_an_import_map(self):
        doc = self.doc('module')
        imports = import_map(doc)['imports']
        names = module_names(imports)
        self.assertEqual(sorted(names), ['deep.js', 'dyn.js', 'side.js', 'util.js'])
        # import("./dyn.js") goes through the loader of assets/js/modules.js, which is the browser's own
        # import() wherever the import map is used
        for line in ('from "%s"' % names['util.js'], 'from "%s"' % names['deep.js'], 'import "%s"' % names['side.js'], '__ihImport("%s")' % names['dyn.js']):
            self.assertIn(line, doc)
        self.assertNotIn('import("%s")' % names['dyn.js'], doc)
        # what loads the modules where the import map is not used (PowerPoint for Mac) stands right after the map
        self.assertEqual(imports[MODULE_CHECK], 'data:text/javascript,export default 1')
        places = [doc.index(mark) for mark in ('window.__ihMap=', 'window.__ihImport2=(u,o)=>import(u,o)', 'window.__ihImport = async', '<script type="module"')]
        self.assertEqual(places, sorted(places))
        # a file imports by the names of the map too: its own folder is gone (and two files may import each other)
        util = decoded(imports[names['util.js']]).decode('utf-8')
        deep = decoded(imports[names['deep.js']]).decode('utf-8')
        self.assertIn('from "%s"' % names['deep.js'], util)
        self.assertIn('from "%s"' % names['util.js'], deep)
        self.assertEqual(table(doc), {})                # no file, but one of them asks for an address: files.js is there for the Mac
        self.assertClean('module')

    def test_the_import_map_of_the_page_is_kept_and_filled(self):
        doc = self.doc('importmap')
        self.assertEqual((doc.count('<script type="importmap"'), doc.count('window.__ihMap={')), (0, 1))
        imports = import_map(doc)['imports']
        self.assertTrue(imports['lib'].startswith('data:text/javascript'))
        self.assertEqual(imports['cdn'], 'https://cdn.example/x.js')
        more = [n for n in imports if n.endswith('/more.js')]
        self.assertEqual(len(more), 1)
        self.assertIn('import "%s"' % more[0], doc)

    def test_an_import_map_without_imports_gets_them(self):
        doc = self.doc('mapscopes')
        self.assertEqual((doc.count('<script type="importmap"'), doc.count('window.__ihMap={')), (0, 1))
        whole = import_map(doc)
        self.assertEqual(whole['scopes'], {'/a/': {'lib': 'https://cdn.example/lib.js'}})
        names = module_names(whole['imports'])
        self.assertEqual(sorted(names), ['data.json', 'x.js'])
        self.assertIn(MODULE_CHECK, whole['imports'])
        self.assertIn('window.__ihImport = async', doc)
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

    def test_the_pictures_a_browser_chooses_among(self):
        """The largest one goes in, with what says how large it is on the page; of the sources of a <picture> those that a browser looks at."""
        doc, count = self.doc('srcset'), [self.doc('srcset').count(page_prep.b64(PNG + bytes([n]))) for n in range(1, 10)]
        self.assertEqual(count, [2, 1, 1, 1, 0, 0, 0, 1, 1])
        self.assertRegex(doc, r'<img id="a" srcset="data:image/png;base64,[^ "]+ 2x"[\s\S]*<img id="b" src="data:[^"]+" srcset="data:image/png;base64,[^ "]+ 1600w" sizes="50vw">')
        self.assertRegex(doc, r'<picture><source type="image/avif" srcset="data:[^"]+"><img id="c"></picture><picture><source media="[^"]+" srcset="data:[^ "]+ 2x"><img id="d" src="data:')

    def test_file_type_the_build_does_not_embed_is_reported(self):
        self.assertTrue(any('pic.heic' in n and 'cannot be put inside a page' in n for n in self.report('unknown')['notes']))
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
        self.assertIn('<base-card href="none/">a tag of its own</base-card>', doc)
        self.assertIn('window.based = 1;', doc)
        self.assertIn('src="data:image/png;base64,', doc)
        self.assertNotIn('<base ', doc)
        self.assertClean('base')

    def test_base_href_of_a_web_site(self):
        # every relative address is an address of that site: nothing of the page's folder goes in
        rep = self.report('webbase')
        self.assertEqual(rep['external'], ['https://site.example/app/img/a.png', 'https://site.example/app/js/app.js'])
        self.assertEqual(rep['missing'], [])
        self.assertEqual(table(self.doc('webbase')), {})

    def test_style_sheets_that_import_others(self):
        # each sheet's addresses are read from the folder of that sheet
        doc = self.doc('cssimport')
        self.assertIn('color:rgb(9,8,7)', doc)
        self.assertIn('margin:11px', doc)
        self.assertNotIn('@import', doc)
        self.assertNotIn('dot.png', doc)
        self.assertEqual(doc.count('data:image/png;base64,'), 9)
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
        self.assertClean('alternate')

    def test_what_is_not_there_and_what_is_on_the_internet_is_listed(self):
        rep = self.report('gone')
        self.assertEqual(sorted(rep['missing']), ['no-bg.png (css url)', 'no-import.css (@import)', 'no.css (style sheet)', 'no.html (<iframe src>)',
                                                  'no.js (script)', 'no.png (<img src>)', 'no.svg#a (<use href>)'])
        self.assertEqual(sorted(rep['external']), ['https://cdn.example/a.css', 'https://cdn.example/no-lib.js', 'https://cdn.example/p.png'])
        doc = self.doc('gone')
        for kept in ('src="no.png"', 'href="no.css"', 'src="https://cdn.example/no-lib.js"', 'src="no.html"'):
            self.assertIn(kept, doc)

    def test_sound_video_fonts_and_the_other_places_of_a_picture(self):
        doc = self.doc('media')
        for kind in ('image/jpeg', 'video/webm', 'text/vtt', 'audio/ogg', 'audio/mp4', 'audio/flac', 'image/avif', 'image/gif', 'image/png',
                     'font/woff2', 'font/ttf', 'image/x-icon'):
            self.assertIn('data:%s;base64,' % kind, doc)
        self.assertRegex(doc, r'<object data="data:image/avif;base64,')
        self.assertRegex(doc, r'<video poster="data:image/jpeg;base64,')
        self.assertRegex(doc, r'<image xlink:href="data:image/jpeg;base64,')
        self.assertEqual(self.report('media')['notes'], [])
        self.assertClean('media')

    def test_page_without_html_head_and_body(self):
        doc = self.doc('fragment')
        self.assertTrue(doc.startswith('<!DOCTYPE html>\n<html>\n<head>'))
        places = [doc.index(mark) for mark in ('window.__ihFiles=', 'window.__ihFilesOn', 'window.__ihMap=', '</head>', '<body>', 'id="piece"')]
        self.assertEqual(places, sorted(places))
        self.assertEqual(list(table(doc)), ['d.json'])
        self.assertTrue(doc.rstrip().endswith('<!--/ih:tail--></body>\n</html>'))
        self.assertClean('fragment')

    def test_head_and_body_begin_where_a_browser_begins_them(self):
        # so that "p:first-child" and "body > p" mean the same in the deck
        for text, want in (('<title>t</title><style>a{}</style><!-- c --><p>1</p><style>b{}</style>', '<html><head><title>t</title><style>a{}</style><!-- c --></head><body><p>1</p><style>b{}</style></body></html>'),
                           ('<html lang="ko"><meta name="a"><script>1<2</script><h1>1</h1></html>', '<html lang="ko"><head><meta name="a"><script>1<2</script></head><body><h1>1</h1></body></html>'),
                           ('<head><style>a{}</style></head><header>1</header>', '<html><head><style>a{}</style></head><body><header>1</header></body></html>'),
                           ('<body class="b">1', '<html><head></head><body class="b">1</html>'), ('<html><head></head><body>1</body></html>',) * 2):
            self.assertEqual(page_prep.whole(text).replace('\n', ''), want)

    def test_deferred_scripts_keep_their_order_among_the_others(self):
        # b (where it stands), then the page, then a and c; async and module scripts stay where they are
        doc = self.doc('deferorder')
        marks = ['var order = ["b"];', 'window.d = 1;', 'window.m = 1;', 'id="x"', 'order.push("a");', 'order.push("c");', '<!--ih:tail-->']
        places = [doc.index(m) for m in marks]
        self.assertEqual(places, sorted(places))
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
        # an address in a data- attribute, a list of them, a folder, an address from the root with ?query, a bare file name.
        # "./" and "../" bring nothing (that would be everything around the page).
        files = table(self.doc('dataattr'))
        self.assertEqual(sorted(files), ['a.json', 'api/data.json', 'b.json', 'c.json', 'img/bg.png', 'one.json', 'sub/one.json'])
        self.assertEqual(decoded(files['api/data.json']), b'{"api":true}')

    def test_files_named_in_what_a_script_writes_or_reads(self):
        # markup, styles, a font, a handler in an attribute, a file that names others; a style sheet has its pictures inside
        files = table(self.doc('texts'))
        self.assertEqual(sorted(files), ['css/late.css', 'data/list.json', 'f/a.woff2', 'img/1.png', 'img/2.png', 'img/3.png', 'img/4.png', 'img/5.png', 'img/6.png', 'img/7.png', 'js/more.js', 'set/a.png', 'set/b.png'])
        self.assertEqual(decoded(files['css/late.css']), b'i{background:url("data:image/png;base64,' + base64.b64encode(PNG) + b'")}')
        self.assertClean('texts')

    def test_names_of_files_as_people_and_bundlers_write_them(self):
        self.assertEqual(sorted(table(self.doc('oddnames'))), ['img/5.png', 'img/a (1).png', 'img/a, b.png', 'img/after.png', "img/it's.png", 'img/long.png', 'img/\ud55c.png', 'other.html'])
        self.assertNotIn('\ud55c.png" alt', self.doc('oddnames'))         # the file has its name in pieces, as a Mac writes it
        self.assertClean('oddnames')

    def test_markup_in_quotes_and_what_else_is_easily_broken(self):
        doc, about = self.doc('quoted'), self.report('quoted')
        for piece in ('onclick="r.innerHTML=\'<img src=img/1.png>\'"', 'data-html="<img src=\'img/1.png\'>"', '<img alt="a > b" src="data:image/png;base64,', 'display=swap);\nh1{color:red}', '"\\x3C!--"', '<img src="data:image/png;base64,'):
            self.assertIn(piece, doc)
        self.assertNotIn('refresh', doc)
        self.assertEqual((about['external'], [n[:30] for n in about['notes']]), (['https://fonts.example/css2?family=Inter:wght@400;700&display=swap'], ['goes to another page by itself']))

    def test_what_is_not_a_script_stays_as_it_is(self):
        doc = self.doc('saved')
        self.assertEqual(list(table(doc)), ['img/x.png'])       # named in a block of data
        self.assertNotIn('saved from url', doc)
        self.assertNotIn('<meta http-equiv', doc)
        self.assertIn('<!-- a note that stays -->', doc)
        self.assertIn('<script type="text/template"><img src="img/x.png"></script>', doc)

    def test_files_of_a_folder_up_to_the_limit(self):
        # in the order of the names without regard to case, LIMIT of them
        files = table(self.doc('limit'))
        self.assertEqual(list(files), ['tiles/a.png', 'tiles/a_b.png'])
        self.assertEqual(['"tiles/": 3 files of that folder are not in the page' in n for n in self.report('limit')['notes']], [True])


    def test_what_the_page_has_from_the_internet_is_in_the_page(self):
        doc = self.doc('online')
        self.assertClean('online')
        for text in ('window.lib = 1;', 'margin:9px', 'body{background:url("data:image/png;base64,', '<img src="data:image/png;base64,'):
            self.assertIn(text, doc)
        self.assertNotIn('integrity', doc)
        # a font waits until the characters of the page are known (scripts/fonts.py)
        self.assertIn('src:url("https://cdn.example/w.woff2")', doc)
        imports = import_map(doc)['imports']
        names = module_names(imports)
        self.assertEqual(sorted(names), ['O.js', 'late.js', 'three.js', 'util.js'])
        for line in ('from "%s"' % names['three.js'], 'from "%s"' % names['O.js'], '__ihImport("%s")' % names['late.js']):
            self.assertIn(line, doc)
        orbit = decoded(imports[names['O.js']]).decode()
        self.assertIn('from "%s"; import { u } from "%s"' % (names['three.js'], names['util.js']), orbit)

    def test_a_folder_in_the_import_map(self):
        names = module_names(import_map(self.doc('mapfolder'))['imports'])
        self.assertEqual(sorted(names), ['a.js', 'b.js'])
        self.assertIn('import "%s"' % names['a.js'], self.doc('mapfolder'))
        self.assertClean('mapfolder')

    def test_the_import_map_goes_on_leading_to_the_internet_where_nothing_was_fetched(self):
        self.assertEqual(import_map(self.doc('importmap'))['imports']['cdn'], 'https://cdn.example/x.js')

    def test_pieces_of_a_page(self):
        # page_prep cuts with a pattern that takes long texts a run at a time; this is the plain one
        plain = re.compile(r'<!--[\s\S]*?-->|<script\b[^>]*>[\s\S]*?</script\s*>|<style\b[^>]*>[\s\S]*?</style\s*>', re.I)
        texts = [self.doc(name) for name in PAGES] + [
            '<!-- a --><!---><p>--></p><!-- - -- -->x<!-- open',
            '<SCRIPT>if (a<b) { s = "</scr" + "ipt>"; }</Script ><style>a::after{content:"</sty"}</STYLE\n><script>never closed',
            '<script src=a.js/></script><script>x = "<!-- not a comment -->";</script><style></style><scripts>x</scripts>',
            '<style>a{}</style ><!--<script>-->y</script><script type="module">import("./a.js")</script   >',
        ]
        for text in texts:
            self.assertEqual([m.span() for m in page_prep._SEG.finditer(text)], [m.span() for m in plain.finditer(text)], text[:80])
            self.assertEqual(page_prep.join(page_prep.split(text)), text)

    def test_linked_file_that_is_not_utf8_in_a_page_that_names_no_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'index.html').write_text(page('<script src="old.js"></script><script>fetch("old.csv");</script>'), encoding='utf-8')
            (root / 'old.js').write_bytes('window.word = "한글";'.encode('euc-kr'))
            (root / 'old.csv').write_bytes('이름,값\n'.encode('euc-kr'))
            with self.assertRaisesRegex(ValueError, r'^old\.js: is not UTF-8 text'):
                page_prep.prepare(root / 'index.html')
            # a file the page asks for while it runs goes in as it is: the page may read its bytes itself
            (root / 'old.js').write_text('window.word = 1;', encoding='utf-8')
            files = table(page_prep.prepare(root / 'index.html').doc)
            self.assertTrue(files['old.csv'].startswith('data:text/csv;base64,'))
            self.assertEqual(decoded(files['old.csv']), '이름,값\n'.encode('euc-kr'))
            # a page that is neither UTF-8 nor says what it is
            (root / 'index.html').write_bytes('<p>한글</p>'.encode('euc-kr'))
            with self.assertRaisesRegex(ValueError, r'^index\.html: is not UTF-8 text'):
                page_prep.prepare(root / 'index.html')

    def test_a_document_of_an_earlier_build_gets_clean_again(self):
        doc = self.doc('runtime')
        old = doc.replace(page_prep.HEAD_OPEN + '<meta charset="utf-8">', page_prep.OLD_META + page_prep.HEAD_OPEN)
        for made in (doc, old):
            bare = page_prep.strip_harness(made)
            for mark in ('ih:head', 'ih:tail', 'X-UA-Compatible', '/*head*/', '/*tail*/'):
                self.assertNotIn(mark, bare)
            self.assertIn('window.__ihFiles=', bare)
            self.assertEqual(page_prep.strip_harness(page_prep.finish(bare, HEAD, TAIL)), bare)
        deck = '<script>window.__ihDeck={"id":"a","slides":[{"title":"};</b>"}]};%s</script>'
        self.assertEqual(page_prep.strip_harness(f'<p>{deck % ""}{"<b>"}'), '<p><b>')
        self.assertEqual(page_prep.strip_harness(f'<p>{deck % "window.PAGE=2;"}{"<b>"}'), '<p><script>window.PAGE=2;</script><b>')      # somebody's own

    def test_an_older_kit_gives_way_to_the_present_one(self):
        old, new = '/* ppt-html design kit - behaviour. 3.x\n*/\nwindow.PH = {}', page_prep.read_text(os.path.join(page_prep.ASSETS, 'kit', 'kit.js'))
        with patch.dict(page_prep.OLD_KIT, {crc32(old.encode()): 'kit.js'}):
            for given in (old, f'\n{old}\n', old.replace('\n', '\r\n')):
                self.assertEqual(page_prep.new_kit(f'<p>1</p><script>{given}</script><script>PH.nav()</script>'), f'<p>1</p><script>{new}</script><script>PH.nav()</script>')
            own = f'<script>{old} // changed by hand</script>'
            self.assertEqual(page_prep.new_kit(own), own)
        self.assertEqual(page_prep.new_kit(f'<script>{new}</script>'), f'<script>{new}</script>')

    def test_what_names_a_file_and_what_does_not(self):
        doc = self.doc('csscomment')
        self.assertClean('csscomment')
        self.assertIn('/* url(gone.png) */ p::after{content:"url(example)"} .a{background:url("data:image/png;base64,', doc)
        self.assertClean('datalink')
        self.assertIn('<link rel="stylesheet" href="data:text/css,p%7Bcolor%3Ared%7D">', self.doc('datalink'))
        # not as a data: address, which PowerPoint for Mac refuses
        self.assertIn('<style>@media print{p{display:none}}@layer base{@supports (display:grid){@media (min-width:1px){p{display:none}}}}</style>', self.doc('importmedia'))
        self.assertClean('entity')
        self.assertRegex(self.doc('entity'), r'<img src="data:image/png;base64,[^"]+" alt=""><p style="background:url\(data:image/png;base64,[^"]+\)">')


class Scripts(unittest.TestCase):
    def test_the_scripts_of_a_page_fit_on_one_line(self):
        for path in sorted((ROOT / 'assets' / 'js').glob('*.js')):
            line = page_prep.asset(path.name)
            self.assertNotIn('\n', line)
            self.assertNotRegex(line, r'(?:^|\s)/[/*](?! ppt-html fit stage)|</script', path.name)

    def test_a_module_as_a_function_exports_what_the_module_exports(self):
        # where the import map is not used, as in PowerPoint for Mac: assets/js/modules.js loads modules of many shapes in Node.js
        node = shutil.which('node')
        if node is None:
            self.skipTest('Node.js is not installed')
        run = subprocess.run([node, str(ROOT / 'dev' / 'test_module_transform.js')], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stdout.decode('utf-8', 'replace') + run.stderr.decode('utf-8', 'replace'))

    def test_fonts_inside_a_page_go_into_the_block_as_bytes(self):
        fonts = []
        css = block.own_faces('@font-face{font-family:"A";src:url(data:font/woff2;base64,AAAA) format("woff2");font-weight:100 900}p{x:y}@font-face{font-family:B;src:url("data:font/ttf;base64,BBBB")}', fonts)
        self.assertEqual((css, fonts), ('p{x:y}', [['A', 'AAAA', {'weight': '100 900'}], ['B', 'BBBB', {}]]))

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
