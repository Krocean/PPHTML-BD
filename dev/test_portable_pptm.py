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
import portable_pptm as build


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
             '--links', str(self.links), *extra],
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
            self.assertIn('const x="<\\/script>"', doc)
            self.assertIn(' 실험', doc)
            self.assertNotIn('ignored()', doc)
            self.assertIn('/* url(removed.png) */', doc)
            self.assertIn('data:image/png;base64,' + base64.b64encode(build.TRANSPARENT).decode(), doc)
            self.assertNotIn('href="style.css"', doc)
            self.assertNotIn('src="page.js"', doc)
            self.assertEqual(package.read('ppt/media/portable-preview-2.png'), self.preview.read_bytes())
            for name in package.namelist():
                if name.endswith('.rels'):
                    self.assertNotIn(b'TargetMode="External"', package.read(name))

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

    @unittest.skipUnless(os.environ.get('PPHTML_TEST_BROWSER') == '1', 'opt-in browser rendering test')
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
