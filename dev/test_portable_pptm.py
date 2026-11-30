"""Check the recipient package, including the PowerPoint-only navigation path."""
import base64
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import font_pack
import native_slides
import portable_pptm as build
BROWSER_TESTS = os.environ.get('PPHTML_TEST_BROWSER') == '1'


class PortableDeckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.page = self.root / '한글 재무.html'
        self.preview = self.root / 'poster.png'
        self.preview.write_bytes(build.TRANSPARENT)
        (self.root / 'style.css').write_text(
            '/* url(removed.png) */ article {background-image:url("poster.png")} '
            'article::after {content:"url(example)"}', encoding='utf-8')
        (self.root / 'page.js').write_text(
            'const x="</script>"; document.title += " 실험";', encoding='utf-8')
        self.page.write_text(
            '<!DOCTYPE html><title>비교 &amp; 결정</title><link rel="stylesheet" href="style.css">'
            '<article>확인</article><script src="page.js">ignored()</script>', encoding='utf-8')
        self.links = self.root / 'links.json'
        self.links.write_text(json.dumps([{'slide': 1, 'to': 2, 'label': '결과 보기'},
                                          {'slide': 2, 'to': 1, 'label': '다시 선택'}]), encoding='utf-8')
        self.out = self.root / '이동.pptm'

    def run_cli(self, *extra):
        return subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '-o', str(self.out),
             str(self.page), str(self.page), '--preview', str(self.preview), '--preview', str(self.preview),
             '--links', str(self.links), '--no-check', *extra],
            capture_output=True, check=False)

    def test_native_buttons_and_embedded_interactive_slide(self):
        run = self.run_cli('--static-slide', '1')
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as package:
            self.assertIsNone(package.testzip())
            self.assertIn(b'<Types xmlns=', package.read('[Content_Types].xml'))
            self.assertIn(b'<Relationships xmlns=', package.read('_rels/.rels'))
            package_rels = ET.fromstring(package.read('_rels/.rels'))
            self.assertFalse(any(r.get('Type').endswith('/thumbnail') for r in package_rels))
            self.assertFalse(any(part.startswith('docProps/thumbnail.') for part in package.namelist()))
            self.assertEqual(ET.fromstring(package.read('docProps/app.xml')).find('{*}Slides').text, '2')
            first = ET.fromstring(package.read('ppt/slides/slide1.xml'))
            second = ET.fromstring(package.read('ppt/slides/slide2.xml'))
            self.assertIsNone(first.find('.//{*}AlternateContent'))
            self.assertIsNotNone(second.find('.//{*}AlternateContent'))
            self.assertEqual(first.find('.//{*}hlinkClick').get('action'), 'ppaction://hlinksldjump')
            self.assertIn('결과 보기', [t.text for t in first.findall('.//{*}t')])
            rels = ET.fromstring(package.read('ppt/slides/_rels/slide1.xml.rels'))
            self.assertEqual(rels.find('*[@Id="rIdLink1"]').get('Target'), 'slide2.xml')
            web = ET.fromstring(package.read('ppt/webextensions/webextension1.xml'))
            doc = json.loads(web.find('.//*[@name="contentBlockHtml"]').get('value'))
            self.assertIn(native_slides.FIT_MARK, doc)
            self.assertIn('width:1280px!important;height:720px!important', doc)
            self.assertNotIn('<iframe', doc)
            self.assertIn('const x="<\\/script>"', doc)
            self.assertIn(' 실험', doc)
            self.assertNotIn('ignored()', doc)
            self.assertIn('/* url(removed.png) */', doc)
            self.assertIn('data:image/png;base64,' + base64.b64encode(build.TRANSPARENT).decode(), doc)
            self.assertNotIn('href="style.css"', doc)
            self.assertNotIn('src="page.js"', doc)
            self.assertEqual(doc.count(native_slides.SHIM_MARK), 1)
            self.assertLess(doc.index(native_slides.SHIM_MARK), doc.index(' 실험'))
            self.assertEqual(package.read('ppt/media/portable-preview-2.png'), self.preview.read_bytes())
            for name in package.namelist():
                if name.endswith('.rels'):
                    self.assertNotIn(b'TargetMode="External"', package.read(name))

    def test_korean_names_on_a_console_that_cannot_show_them(self):
        # Windows with a Western code page: printing the finished path used to crash after the file was written.
        env = dict(os.environ, PYTHONIOENCODING='cp1252')
        run = subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '-o', str(self.out), str(self.page),
             '--preview', str(self.preview), '--no-check'], capture_output=True, check=False, env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.decode('utf-8').strip(), str(self.out.resolve()))

    def test_all_native_and_rebuild_failure(self):
        run = self.run_cli('--static-slide', '1', '--static-slide', '2')
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as pkg:
            self.assertFalse(any('/webextensions/' in n or n.endswith('vbaProject.bin') for n in pkg.namelist()))
            self.assertIn(b'presentation.macroEnabled.main+xml', pkg.read('[Content_Types].xml'))
        original = self.out.read_bytes()
        (self.root / 'style.css').unlink()
        run = self.run_cli()
        self.assertNotEqual(run.returncode, 0)
        self.assertIn(b'missing resource', run.stderr)
        self.assertEqual(self.out.read_bytes(), original)

    def test_readable_static_fallback(self):
        page = build.PageReader(self.page)
        self.assertEqual(''.join(page.title), '비교 & 결정')
        slide = ET.fromstring(build.slide_content(12192000, 6858000, '비교', '두 시나리오', False, []))
        self.assertEqual([t.text for t in slide.findall('.//{*}t')], ['비교', '두 시나리오'])
        self.assertEqual(slide.find('.//{*}pic/{*}nvPicPr/{*}cNvPr').get('name'), 'htmlArea')

    def test_repeated_captures_isolate_browser_files(self):
        with patch.object(build.subprocess, 'Popen') as launch:
            for page in ('first', 'second'):
                self.assertIsNone(build.capture('browser', page, self.root))
        profiles = []
        snapshots = []
        for call in launch.call_args_list:
            args = call.args[0]
            profiles.append(next(a for a in args if a.startswith('--user-data-dir=')))
            snapshots.append(next(a for a in args if a.startswith('--screenshot=')))
            self.assertEqual(call.kwargs['stderr'], subprocess.DEVNULL)
        self.assertEqual(len(set(profiles)), 2)
        self.assertEqual(len(set(snapshots)), 2)

    def test_shim_goes_before_the_first_script_without_moving_the_doctype(self):
        shim = native_slides.add_shim
        page = shim('<!DOCTYPE html><html><head><meta charset="utf-8"><script>a()</script>')
        self.assertTrue(page.startswith('<!DOCTYPE html><html><head><meta charset="utf-8"><script>/* ' +
                                        native_slides.SHIM_MARK))
        self.assertLess(page.index(native_slides.SHIM_MARK), page.index('a()'))
        # A script before <meta charset> keeps the shim ahead of it.
        page = shim('<!doctype html><head><script>b()</script><meta charset="utf-8">')
        self.assertLess(page.index(native_slides.SHIM_MARK), page.index('b()'))
        self.assertTrue(shim('<!doctype html><p>x').startswith('<!doctype html><script>'))
        self.assertTrue(shim('<p>x</p>').endswith('</script>'))
        self.assertEqual(shim(page), page)

    def test_fit_stage_holds_the_canvas_without_an_iframe(self):
        # PowerPoint replaces a content block that adds an iframe ("Simulated crash due to iframe addition.").
        page = ('<!doctype html><html><head><meta charset="utf-8"><style>.d{width:min(24vw,43vh)} /* 5vw */'
                '.f{src:url(data:font/ttf;base64,AB+12vw/9vh==)} .s::after{content:"10vw"} #x12vw{top:3dvh}</style>'
                '</head><body style="height:100vh"><p style=\'width:50vw\'>x</p><script>go()</script>')
        stage = native_slides.fit_stage(page, 1280, 468)
        self.assertNotIn('<iframe', stage)
        self.assertIn('.d{width:min(307.2px,201.24px)} /* 5vw */', stage)
        self.assertIn('base64,AB+12vw/9vh==', stage)
        self.assertIn('content:"10vw"', stage)
        self.assertIn('#x12vw{top:14.04px}', stage)
        self.assertIn('<body style="height:468px">', stage)
        self.assertIn("<p style='width:640px'>", stage)
        self.assertIn('var W=1280,H=468', stage)
        self.assertLess(stage.index(native_slides.FIT_MARK), stage.index('go()'))
        self.assertTrue(stage.startswith('<!doctype html><html><head><meta charset="utf-8"><style>/* '
                                         + native_slides.FIT_MARK))
        self.assertEqual(native_slides.fit_stage(stage), stage)
        # A page that merely mentions the marks still gets both (the lab probe filtered on them).
        talker = '<!doctype html><script>var x=/ppt-html fit stage|ppt-html portable shim/;</script>'
        both = native_slides.fit_stage(native_slides.add_shim(talker))
        self.assertIn('var W=1280,H=720', both)
        self.assertIn('pptHtml={host:"native"', both)
        self.assertIn('.parent-iframe-html-style', both)

    def test_font_stacks_choose_pack_faces_up_to_hangul(self):
        def names(css):
            faces, installed = font_pack.plan(css)
            return sorted({face['family'] for face in faces}), installed
        self.assertEqual(names('h1{font: 600 clamp(40px, 6vw, 84px)/1.1 "Inter", "Pretendard", "Noto Sans KR", sans-serif}'),
                         (['Inter', 'Pretendard'], []))
        self.assertEqual(names(':root{--ph-body: "Segoe UI", "Noto Sans KR", sans-serif}'),
                         (['Noto Sans KR'], ['Segoe UI']))
        self.assertEqual(names('body{font-family:-apple-system, "Segoe UI", sans-serif}'), ([], []))
        self.assertEqual(names('@font-face{font-family:Mine;src:url(a.woff2)} p{font-family:Mine,"Inter"}'), ([], []))
        self.assertEqual(names(':root{--gutter: clamp(14px,4vw,24px); --label: "6"}'), ([], []))
        faces, _ = font_pack.plan('p{font-family:"Pretendard",sans-serif}')
        page = font_pack.embed('<!doctype html><head><style>p{}</style>', faces, native_slides.insert_early)
        self.assertIn('@font-face{font-family:"Pretendard";src:url(data:font/ttf;base64,', page)
        self.assertLess(page.index('@font-face'), page.index('p{}'))

    def test_check_reads_the_problems_from_the_loaded_page(self):
        dom = (b'<html data-pphtml-check="[&quot;error: Uncaught ReferenceError: x (line 2)&quot;,'
               b'&quot;fetch: data.json&quot;]" data-pphtml-ready="1"><head></head></html>')
        with patch.object(build, 'run_browser', return_value=dom) as run:
            problems = build.check_page('browser', '<p>x', self.root)
        self.assertIn('--dump-dom', run.call_args.args[0])
        self.assertEqual(problems[0], 'script error: Uncaught ReferenceError: x (line 2)')
        self.assertTrue(problems[1].startswith('requests a file or network address'))
        with patch.object(build, 'run_browser', return_value=b'<html><body></body></html>'):
            self.assertEqual(build.check_page('browser', '<p>x', self.root),
                             ['the page did not finish loading within 1.8 seconds'])
        with patch.object(build, 'run_browser', return_value=None):
            self.assertIsNone(build.check_page('browser', '<p>x', self.root))

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_checked_build_stops_on_page_errors_and_keeps_windows_pages_working(self):
        broken = self.root / 'broken.html'
        broken.write_text('<!doctype html><title>t</title><script>pptHtml.next();'
                          'fetch("data.json").catch(function(){});setTimeout(function(){nope()},100)</script>',
                          encoding='utf-8')
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '-o', str(self.out),
                              str(broken)], capture_output=True, check=False)
        self.assertEqual(run.returncode, 2, run.stderr)
        self.assertIn(b'nope is not defined', run.stderr)
        self.assertIn(b'data.json', run.stderr)
        self.assertNotIn(b'pptHtml is not defined', run.stderr)
        self.assertFalse(self.out.exists())
        page = native_slides.add_shim('<!doctype html><body><script>addEventListener("pptshow",function(){'
                                      'document.body.dataset.shown=pptHtml.host})</script>')
        source = self.root / 'shown.html'
        source.write_text(page, encoding='utf-8')
        dom = build.run_browser(build.browser_args(build.chrome_path(), self.root, '--dump-dom', source.as_uri()),
                                output=True)
        self.assertIn(b'data-shown="native"', dom)

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser rendering test')
    def test_capture_preserves_css_viewport_at_4k(self):
        from PIL import Image
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser rendering test')
        page = """<!doctype html><style>
            html { background: black }
            @media (width:1280px) and (height:720px) and (resolution:3dppx) {
              html { background: #11cc44 }
            }
            i { position:fixed; top:50px; left:20px; width:15px; height:10px; background:#0022ee }
            b { position:fixed; bottom:0; right:0; width:2px; height:2px; background:#aabbcc }
            </style><i></i><b></b>"""
        poster = build.capture(browser, page, self.root)
        self.assertIsNotNone(poster)
        with Image.open(io.BytesIO(poster)) as image:
            self.assertEqual(image.size, (3840, 2160))
            for xy in ((0, 0), (59, 150), (105, 179), (3833, 2159)):
                self.assertEqual(image.getpixel(xy)[:3], (17, 204, 68))
            for xy in ((60, 150), (104, 179)):
                self.assertEqual(image.getpixel(xy)[:3], (0, 34, 238))
            self.assertEqual(image.getpixel((3839, 2159))[:3], (170, 187, 204))


if __name__ == '__main__':
    unittest.main()
