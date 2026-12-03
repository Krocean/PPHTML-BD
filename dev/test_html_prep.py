"""What the Windows build does to a page before a presentation gets it (scripts/cs/HtmlPrep.cs).

A page in a browser has its folder next to it; a page in a presentation has nothing but itself. Each test
writes a small page the way people write pages (deferred scripts, a style sheet that is loaded late, addresses
from the root of a site, files that a script asks for while the page runs, module scripts, an old encoding)
and looks at the one document the build makes of it.

HtmlPrep.cs is compiled by Windows PowerShell, so these tests run on Windows only. All pages are prepared in
one PowerShell run (starting it and compiling takes a few seconds).
"""

import base64
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which('powershell') if sys.platform == 'win32' else None
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')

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
  $res = @{}
  foreach ($mode in 'modern', 'classic') {
    $src = [PptHtml.HtmlPrep]::ReadPage($page)
    $st = [PptHtml.HtmlPrep]::Begin($src, $d.FullName, ($mode -eq 'modern'))
    $doc = [PptHtml.HtmlPrep]::FinishModern($st, '<script>/*head*/</script>', '<script>/*tail*/</script>')
    [IO.File]::WriteAllText((Join-Path $d.FullName "out.$mode.html"), $doc, $utf8)
    $res[$mode] = @{ notes = @($st.R.Notes); missing = @($st.R.Missing); external = @($st.R.External) }
  }
  [IO.File]::WriteAllText((Join-Path $d.FullName 'out.json'), (ConvertTo-Json $res -Depth 5), $utf8)
}
'''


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
}


@unittest.skipUnless(POWERSHELL, 'HtmlPrep.cs is compiled by Windows PowerShell')
class HtmlPrep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='ppt-html-prep-')
        cls.root = Path(cls.tmp.name) / 'pages'
        for name, files in PAGES.items():
            for rel, content in files.items():
                path = cls.root / name / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
        driver = Path(cls.tmp.name) / 'driver.ps1'
        driver.write_text(DRIVER, encoding='ascii')
        run = subprocess.run([POWERSHELL, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(driver), '-Repo', str(ROOT), '-Root', str(cls.root)],
                             capture_output=True)
        if run.returncode != 0:
            raise AssertionError('preparing the pages failed:\n' + run.stdout.decode('utf-8', 'replace') + run.stderr.decode('utf-8', 'replace'))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def doc(self, name, mode='modern'):
        return (self.root / name / ('out.%s.html' % mode)).read_text(encoding='utf-8')

    def report(self, name, mode='modern'):
        return json.loads((self.root / name / 'out.json').read_text(encoding='utf-8-sig'))[mode]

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
        table = doc.split('window.__ihFiles=', 1)[1].split(';</script>', 1)[0]
        files = json.loads(table)
        self.assertEqual(sorted(files), ['data/items.json', 'data/table.csv', 'icons/one.png', 'icons/two.png', 'img/dyn.png', 'img/lazy.png',
                                         'tiles/t-one.png', 'worker.js'])
        self.assertEqual(base64.b64decode(files['data/items.json'].split(',', 1)[1]), b'{"items":[1,2,3]}')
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
        imports = json.loads(doc.split('<script type="importmap">', 1)[1].split('</script>', 1)[0])['imports']
        names = {n.split('/', 2)[2]: n for n in imports}
        self.assertEqual(sorted(names), ['deep.js', 'dyn.js', 'side.js', 'util.js'])
        for line in ('from "%s"' % names['util.js'], 'from "%s"' % names['deep.js'], 'import "%s"' % names['side.js'], 'import("%s")' % names['dyn.js']):
            self.assertIn(line, doc)
        # a file imports by the names of the map too: its own folder is gone (and two files may import each other)
        util = base64.b64decode(imports[names['util.js']].split(',', 1)[1]).decode('utf-8')
        deep = base64.b64decode(imports[names['deep.js']].split(',', 1)[1]).decode('utf-8')
        self.assertIn('from "%s"' % names['deep.js'], util)
        self.assertIn('from "%s"' % names['util.js'], deep)
        self.assertLess(doc.index('<script type="importmap">'), doc.index('<script type="module"'))
        self.assertClean('module')

    def test_the_import_map_of_the_page_is_kept_and_filled(self):
        doc = self.doc('importmap')
        self.assertEqual(doc.count('type="importmap"'), 1)
        imports = json.loads(doc.split('<script type="importmap">', 1)[1].split('</script>', 1)[0])['imports']
        self.assertTrue(imports['lib'].startswith('data:text/javascript'))
        self.assertEqual(imports['cdn'], 'https://cdn.example/x.js')
        more = [n for n in imports if n.endswith('/more.js')]
        self.assertEqual(len(more), 1)
        self.assertIn('import "%s"' % more[0], doc)

    def test_linked_files_in_the_encoding_of_the_page(self):
        self.assertIn('window.word = "한글";', self.doc('euckr'))

    def test_content_security_policy_of_a_server_is_taken_out(self):
        doc = self.doc('csp')
        self.assertNotIn('Content-Security-Policy', doc)
        self.assertTrue(any('Content-Security-Policy' in n for n in self.report('csp')['notes']))

    def test_picture_with_srcset_only(self):
        self.assertRegex(self.doc('srcset'), r'<img[^>]*\ssrc="data:image/png;base64,')
        self.assertClean('srcset')

    def test_file_type_the_build_does_not_embed_is_reported(self):
        self.assertTrue(any('pic.heic' in n and 'not put inside the page' in n for n in self.report('unknown')['notes']))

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


class FilesHarness(unittest.TestCase):
    """assets/harness-files.txt is folded into one line by the build: block comments only, ASCII only."""

    def test_source_can_be_folded(self):
        import re
        text = (ROOT / 'assets' / 'harness-files.txt').read_text(encoding='ascii')
        code = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
        self.assertNotIn('//', re.sub(r'"[^"\n]*"|\'[^\'\n]*\'|/(?:[^/\n\\]|\\.)+/[gimsuy]*', '', code), 'a line comment would swallow the rest of the folded line')
        self.assertNotIn('</script', code)


if __name__ == '__main__':
    unittest.main()
