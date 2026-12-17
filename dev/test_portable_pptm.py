"""Check the recipient package, including the PowerPoint-only navigation path."""
import base64
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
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


# The content block of PowerPoint as a page meets it (measured in PowerPoint for Mac 16.115.2, 2026-12-08): the
# document is finished before the page arrives; the block makes every script of the page again as a plain script,
# in its place (a module script is no module any more and the import map is no import map); the policy that can be
# read in the document lets data: and blob: through for scripts and workers, and another one that cannot be read
# refuses them all the same.
BLOCK_HOST = ('<html lang="en"><head><meta http-equiv="Content-Security-Policy" content="default-src \'self\' '
              '\'unsafe-inline\'; script-src \'unsafe-inline\' \'unsafe-eval\'; worker-src \'none\'; img-src data: blob:; '
              'font-src data:; media-src data: blob:; style-src \'unsafe-inline\' data: blob:"></head><body><script>'
              '(function(){var hidden=document.querySelector("meta[http-equiv]"),seen=document.createElement("meta");'
              'hidden.parentNode.removeChild(hidden);seen.setAttribute("http-equiv","Content-Security-Policy");'
              'seen.setAttribute("content","default-src \'self\' \'unsafe-inline\'; script-src \'self\' '
              '\'wasm-unsafe-eval\' \'unsafe-inline\' \'unsafe-eval\' blob: data:; worker-src \'self\' blob:; style-src '
              '\'self\' \'unsafe-inline\' blob: data:; img-src \'self\' data: blob:; font-src \'self\' data:; media-src '
              '\'self\' data: blob:");document.head.appendChild(seen);})();'
              'addEventListener("load",function(){setTimeout(function(){'
              'var doc=new DOMParser().parseFromString(/*PAGE*/,"text/html");'
              'function add(to,node){var c,k,l;if(node.nodeName==="SCRIPT"){c=document.createElement("script");'
              'c.type="text/javascript";c.textContent=node.textContent;to.appendChild(c);return;}'
              'c=document.importNode(node,false);to.appendChild(c);'
              'l=[].slice.call(node.childNodes);for(k=0;k<l.length;k++){add(c,l[k]);}}'
              '[[doc.head,document.head],[doc.body,document.body]].forEach(function(p){var l=[].slice.call(p[0].childNodes),k;'
              'for(k=0;k<l.length;k++){add(p[1],l[k]);}});},0);});</script></body></html>')
# what the loader of the module files did: 1 the browser loaded them itself, 2 the loader did; then the number of
# module scripts the loader ran
STATE_TAIL = ('<script>setTimeout(function(){document.documentElement.setAttribute("data-ih-state",window.__ihModule?'
              'window.__ihModule.state()+":"+window.__ihModule.ran():"none");},2500);</script>')
POLICY_META = ("<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'unsafe-inline'; "
               "img-src data:; font-src data:\">")


def three_ways(doc):
    """The page as it is, under a policy that can be read, and as the content block puts it in."""
    doc = doc + STATE_TAIL
    return (('as it is', doc, '1'), ('under the policy', POLICY_META + doc, '2'),
            ('as the block puts it in', BLOCK_HOST.replace('/*PAGE*/', json.dumps(doc).replace('<', '\\u003c')), '2'))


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
            [sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
             str(self.page), str(self.page), '--preview', str(self.preview), '--preview', str(self.preview),
             '--links', str(self.links), '--no-check', *extra],
            capture_output=True, check=False)

    def test_one_file_for_windows_and_one_for_the_mac(self):
        # A content block in the file for Windows is an add-in that cannot start on some PCs, and the message about
        # it lies over the page. So the file with the plain name has none; the Mac gets a file of its own.
        command = [sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '-o', str(self.out), str(self.page),
                   '--preview', str(self.preview), '--no-check']
        run = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        mac = self.root / '이동_Mac.pptm'
        self.assertEqual(run.stdout.decode('utf-8').split('\n')[:2], [str(self.out.resolve()), str(mac.resolve())]
                         if os.linesep == '\n' else [str(self.out.resolve()) + '\r', str(mac.resolve()) + '\r'])
        with ZipFile(self.out) as windows, ZipFile(mac) as other:
            self.assertFalse([n for n in windows.namelist() if 'webextension' in n])
            slide = windows.read('ppt/slides/slide1.xml')
            self.assertNotIn(b'AlternateContent', slide)
            self.assertIn(b'name="htmlArea"', slide)
            self.assertNotIn(b'webextension', windows.read('[Content_Types].xml'))
            self.assertIn('ppt/webextensions/webextension1.xml', other.namelist())
            # The host and its pages are the same in both.
            for part in ('ppt/vbaProject.bin', 'customXml/item1.xml'):
                self.assertEqual(windows.read(part), other.read(part))
        # Without the Windows host the blocks are the only live copy: one file. So is a name that says "for the Mac".
        for out, option in ((self.root / 'plain.pptm', ['--no-windows-host']), (self.root / 'x_Mac.pptm', [])):
            command[4] = str(out)
            run = subprocess.run(command + option, capture_output=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout.decode('utf-8').strip(), str(out.resolve()))
            with ZipFile(out) as deck:
                self.assertIn('ppt/webextensions/webextension1.xml', deck.namelist())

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

    def test_the_deck_also_carries_the_windows_host(self):
        # PowerPoint for Windows runs the same pages with the VBA host of the Windows builder (scripts/vba).
        self.assertEqual(build.vba_sources_hash(), (ROOT / 'assets' / 'vbaProject.sources.txt').read_text().split()[-1],
                         'scripts/vba changed: run dev/make-vba-asset.ps1 on Windows')
        run = self.run_cli('--static-slide', '1')
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as package:
            names = package.namelist()
            self.assertEqual(package.read('ppt/vbaProject.bin'), (ROOT / 'assets' / 'vbaProject.bin').read_bytes())
            self.assertIn(b'onLoad="InlineHtml_OnLoad"', package.read('customUI/customUI14.xml'))
            self.assertIn(b'customUI/customUI14.xml', package.read('_rels/.rels'))
            types = package.read('[Content_Types].xml')
            self.assertIn(b'Extension="bin" ContentType="application/vnd.ms-office.vbaProject"', types)
            data = ET.fromstring(package.read('customXml/item1.xml'))
            self.assertEqual(data.tag, '{urn:ppt-html:inline:v1}inlineHtml')
            pages = data.findall('{*}page')
            self.assertEqual(len(pages), 1)
            doc = pages[0].find('{*}htmlm').text
            self.assertTrue(doc.startswith('<!DOCTYPE html>\n<html'))
            self.assertIn('<!--ih:head--><script>window.__ihErr=[]', doc)
            self.assertIn('<!--/ih:head--><script>window.__ihDeck={"id":', doc)
            self.assertIn('"n": 2, "total": 2', doc)
            self.assertIn('<!--ih:tail-->', doc)
            self.assertNotIn(native_slides.SHIM_MARK, doc)
            self.assertNotIn(native_slides.FIT_MARK, doc)
            self.assertIn(b'name="INLINEHTML" val="1"', package.read('ppt/tags/tag1.xml'))
            self.assertIn(b'name="HTMLPAGE" val="1"', package.read('ppt/tags/tag3.xml'))
            self.assertNotIn('ppt/tags/tag2.xml', names)
            pres = package.read('ppt/presentation.xml').decode()
            self.assertLess(pres.index('<p:notesSz'), pres.index('<p:custDataLst>'))
            static, live = (ET.fromstring(package.read(f'ppt/slides/slide{n}.xml')) for n in (1, 2))
            self.assertIsNone(static.find('.//{*}custDataLst'))
            self.assertIsNotNone(live.find('{*}cSld/{*}custDataLst'))
            # The macro starts the host from the picture (Windows); the content block itself has no macro action.
            frame = live.find('.//{*}Choice/{*}graphicFrame')
            self.assertIsNone(frame.find('.//{*}hlinkClick'))
            picture = live.find('.//{*}Fallback/{*}pic')
            self.assertEqual(picture.find('.//{*}hlinkClick').get('action'), 'ppaction://macro?name=InlineHtml_Activate')
        self.assertEqual(self.run_cli('--static-slide', '1', '--no-windows-host').returncode, 0)
        with ZipFile(self.out) as package:
            self.assertFalse(any(n.startswith(('customXml/', 'customUI/', 'ppt/tags/')) or n.endswith('vbaProject.bin')
                                 for n in package.namelist()))
        self.assertEqual(build.corner_color(self.preview.read_bytes()), 0xFFFFFF)

    def test_korean_names_on_a_console_that_cannot_show_them(self):
        # Windows with a Western code page: printing the finished path used to crash after the file was written.
        env = dict(os.environ, PYTHONIOENCODING='cp1252')
        run = subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out), str(self.page),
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

    def test_a_file_that_is_not_utf8_is_named(self):
        # Windows PowerShell 5.1 writes UTF-16 (">", Out-File) or the PC's own code page (Set-Content). The error
        # used to be a byte offset only, without saying which page, style sheet or script it was.
        (self.root / 'style.css').write_bytes('article::after{content:"가"}'.encode('cp949'))
        run = self.run_cli('--no-windows-host')
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'style.css: the file is not UTF-8 text', run.stderr)
        # A page in the code page of a PC that does not say so: a Mac has no code page to read it in.
        self.page.write_bytes('<!doctype html><title>가</title>'.encode('cp949'))
        run = self.run_cli('--no-windows-host')
        self.assertEqual(run.returncode, 1)
        self.assertIn((self.page.name + ': the file is not UTF-8 text').encode('utf-8'), run.stderr)
        self.assertNotIn(b'Traceback', run.stderr)
        self.assertFalse(self.out.exists())
        # A page that names its encoding is read in it, and so are the files it links (as a browser does and
        # as the Windows builder does): the style sheet above is in that encoding.
        self.page.write_bytes('<!doctype html><meta charset="euc-kr"><title>한글 재무</title>'
                              '<link rel="stylesheet" href="style.css"><p>x</p>'.encode('euc-kr'))
        run = self.run_cli('--no-windows-host')
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as deck:
            web = ET.fromstring(deck.read('ppt/webextensions/webextension1.xml'))
            self.assertIn('article::after{content:"가"}', json.loads(web.find('.//*[@name="contentBlockHtml"]').get('value')))
            self.assertIn('descr="한글 재무"', deck.read('ppt/slides/slide1.xml').decode('utf-8'))
        # UTF-16 with its byte order mark (">" of Windows PowerShell 5.1) is read too.
        self.page.write_bytes('\ufeff<!doctype html><title>넓은 글자</title><p>x</p>'.encode('utf-16-le'))
        run = self.run_cli('--no-windows-host')
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as deck:
            self.assertIn('descr="넓은 글자"', deck.read('ppt/slides/slide1.xml').decode('utf-8'))

    def test_a_slide_named_after_its_file_gets_composed_hangul(self):
        # A file named in the Finder of a Mac has decomposed Hangul (NFD), which Windows shows as loose letters:
        # a page without a title is named after its file in composed form (NFC).
        name = unicodedata.normalize('NFC', '분기 보고')
        loose = unicodedata.normalize('NFD', name)
        self.assertNotEqual(name, loose)
        page = self.root / (loose + '.html')
        page.write_text('<!doctype html><p>x</p>', encoding='utf-8')
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
                              str(page), '--preview', str(self.preview), '--no-check', '--no-windows-host'],
                             capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as deck:
            slide = ET.fromstring(deck.read('ppt/slides/slide1.xml'))
        self.assertEqual(slide.find('.//{*}pic/{*}nvPicPr/{*}cNvPr').get('descr'), name)

    def test_the_hint_for_a_deck_that_is_open_in_powerpoint(self):
        # Windows refuses to replace a file that a program holds open and says only "Access is denied".
        held = PermissionError(13, 'Access is denied', 'new.pptm', 5, 'deck.pptm')
        with patch.object(build.os, 'name', 'nt'):
            self.assertIn('open in PowerPoint', build.replace_hint(held))
            self.assertEqual(build.replace_hint(PermissionError(13, 'Permission denied', 'page.html')), '')
            self.assertEqual(build.replace_hint(FileNotFoundError(2, 'No such file', 'a', 2, 'b')), '')
        with patch.object(build.os, 'name', 'posix'):
            self.assertEqual(build.replace_hint(held), '')

    @unittest.skipUnless(os.name == 'nt', 'only Windows keeps an open file from being replaced')
    def test_a_deck_held_open_is_left_whole_and_the_message_says_why(self):
        self.assertEqual(self.run_cli('--no-windows-host').returncode, 0)
        original = self.out.read_bytes()
        with open(self.out, 'rb'):      # no delete sharing, as a program holds its document
            run = self.run_cli('--no-windows-host', '--static-slide', '1')
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'open in PowerPoint', run.stderr)
        self.assertNotIn(b'Traceback', run.stderr)
        self.assertEqual(self.out.read_bytes(), original)
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.startswith('.pphtml-')], [])

    def test_markup_hides_scripts_style_sheets_and_comments_at_the_same_length(self):
        # windows_page looks for <html>, <head> and <body> in this masked text, several times per page.
        doc = ('<!-- <body> --><STYLE>a{}b::after{content:"<body>"}</style ><script>if(a<b){x="<body></body>"}'
               '</SCRIPT\n><body><p>a<b</p><script>var s="</style><body>";')
        masked = build._markup(doc)
        self.assertEqual(len(masked), len(doc))
        self.assertEqual([m.start() for m in re.finditer('<body>', masked)], [doc.index('<body><p>')])
        for kept in ('<STYLE>', '</style >', '<script>', '</SCRIPT\n>', '<p>a<b</p>'):
            self.assertIn(kept, masked)
        self.assertNotIn('var s=', masked)
        # An embedded font is megabytes of text without "<": masked in one step, the tags after it are found.
        font = '<head><style>@font-face{src:url(data:font/ttf;base64,' + 'QUJD' * 300000 + ')}</style></head><body>'
        self.assertEqual(build._markup(font)[-20:], '</style></head><body>'[-20:])
        page = build.windows_page('<title>t</title><script>var s="</body><body>";</script><p>x</p>',
                                  {'id': 'd', 'n': 1, 'total': 1, 'slides': []})
        self.assertLess(page.index('var s='), page.index(build.TAIL_OPEN))
        self.assertTrue(page.endswith(build.TAIL_CLOSE + '</body>\n</html>\n'), page[-60:])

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

    def test_fit_stage_answers_size_media_queries_for_the_canvas(self):
        # A big Mac screen gives the block more than 1450 CSS px: the page must still get its 1280x720 layout.
        yes, no = native_slides.MEDIA_TRUE, native_slides.MEDIA_FALSE
        media = lambda q: native_slides.canvas_media(q, 1280, 720)  # noqa: E731
        self.assertEqual(media('(min-width: 1450px) and (min-height:850px)'), no + ' and ' + no)
        self.assertEqual(media('screen and (max-width: 80rem)'), 'screen and ' + yes)
        self.assertEqual(media('(400px < width <= 900px), (orientation: landscape)'), no + ', ' + yes)
        self.assertEqual(media('not screen and (max-aspect-ratio: 6/5)'), 'not screen and ' + no)
        for kept in ('(prefers-reduced-motion: reduce)', '(min-device-width: 100px)', '(max-width: 600)',
                     '(-webkit-min-device-pixel-ratio: 2)', '(resolution: 2dppx)'):
            self.assertEqual(media(kept), kept)
        page = ('<!doctype html><link rel=stylesheet media="(max-width: 960px)" href=x>'
                "<style media='(orientation:portrait)'>@media (min-width:1450px){a{}} @container (max-width:400px){b{}}"
                ' /* @media (width) */ .c{content:"@media (width)"}</style>')
        stage = native_slides.fit_stage(page)
        self.assertIn(f'<link rel=stylesheet media="{no}" href=x>', stage)
        self.assertIn(f'<style media="{no}">@media {no}{{a{{}}}} @container (max-width:400px){{b{{}}}}', stage)
        self.assertIn('/* @media (width) */ .c{content:"@media (width)"}', stage)

    def test_fit_stage_rewrites_only_style_sheets_and_style_attributes(self):
        css = base64.b64encode(b'b{width:10vw}').decode()
        page = ('<!doctype html><!-- <meta charset="utf-8"> goes first --><html><head><meta charset="utf-8">'
                f'<style>@import "data:text/css;base64,{css}";</style></head><body>'
                '<pre>&lt;div style="width:50vw"&gt;</pre><p>100vw is the width</p>'
                '<script>var s="<style>";var w="10vw";</script><p style="width:50vw">x</p>'
                '<textarea>@media (max-width:1px){}</textarea></body>')
        stage = native_slides.fit_stage(page)
        self.assertIn('<pre>&lt;div style="width:50vw"&gt;</pre><p>100vw is the width</p>', stage)
        self.assertIn('var s="<style>";var w="10vw";', stage)
        self.assertIn('<p style="width:640px">', stage)
        self.assertIn('<textarea>@media (max-width:1px){}</textarea>', stage)
        imported = re.search(r'base64,([A-Za-z0-9+/=]+)', stage[stage.index('@import'):])[1]
        self.assertEqual(base64.b64decode(imported), b'b{width:128px}')
        # Nothing goes into the comment at the top.
        self.assertIn('<!-- <meta charset="utf-8"> goes first --><html><head><meta charset="utf-8"><style>/* '
                      + native_slides.FIT_MARK, stage)
        keyed = native_slides.add_shim('<p>x', 'deck1:3')
        self.assertIn('K="ppthtml:"+"deck1:3"', keyed)
        self.assertEqual(native_slides.add_shim(keyed, 'deck1:4'), keyed)

    def test_fit_stage_keeps_the_page_attributes_of_html_and_body(self):
        # PowerPoint for Mac writes the page into its own document and drops them (lab run 18).
        page = ('<!doctype html><!-- <html class="no"> --><html lang="ko" class="ph-free dark" style="--a:1vw">'
                '<head></head><body class=\'x\' data-k="a&amp;b</script>"><p>x</p><body class="late">')
        stage = native_slides.fit_stage(page)
        data = json.loads(re.search(r'A=(\{.*?\}),bo;', stage)[1])
        self.assertEqual(data, {'html': [['lang', 'ko'], ['class', 'ph-free dark'], ['style', '--a:12.8px']],
                                'body': [['class', 'x'], ['data-k', 'a&b</script>']]})
        self.assertNotIn('a&b</script>', stage[stage.index('A={'):stage.index(',bo;')])
        self.assertEqual(native_slides.tag_attributes('<body hidden data-x=1 data-x=2/>'),
                         [['hidden', ''], ['data-x', '1']])

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_fit_stage_scrolls_the_body_and_shows_modal_dialogs_in_the_canvas(self):
        # As PowerPoint for Mac hands the page over: its own classes on html and body, its style element.
        page = native_slides.fit_stage(
            '<!doctype html><html class="ph-free"><head><style>html{overflow:hidden}html.ph-free{overflow-y:auto}'
            'body{margin:0}body.dark{background:rgb(0,0,0)}#stage{position:fixed;left:0;top:0;width:1280px;height:720px}'
            '#spacer{height:7200px}#g{box-sizing:border-box;padding:0;border:0;width:400px;height:200px}'
            '#g::backdrop{background:rgb(1,2,3)}</style></head><body class="dark"><div id=stage></div>'
            '<div id=spacer></div><dialog id=g><button>ok</button></dialog><script>'
            'var d=document.documentElement,n=0,g=document.getElementById("g");function put(k,v){d.setAttribute("data-t-"+k,v);}'
            'addEventListener("scroll",function(){n++;});'
            'addEventListener("load",function(){put("own",[d.classList.contains("ph-free"),document.body.classList.contains("dark")]);'
            'put("bg",getComputedStyle(document.body).backgroundColor);'
            'scrollTo(0,1440);setTimeout(function(){var r=document.getElementById("stage").getBoundingClientRect();'
            'put("scroll",[scrollY,Math.round(r.top),d.scrollHeight>=7200,n>0,d.getAttribute("data-pphtml-scroll")]);'
            'g.showModal();var b=g.getBoundingClientRect(),k=document.querySelector("[data-pphtml-backdrop]");'
            'put("modal",[Math.round(b.left),Math.round(b.top),getComputedStyle(k).backgroundColor,document.elementFromPoint(10,10)===g]);'
            'document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true}));'
            'setTimeout(function(){put("closed",[g.open,!!document.querySelector("[data-pphtml-backdrop]")]);},50);},100);});'
            '</script></body></html>')
        page = re.sub(r'<html\b[^>]*>', '<html class="html-style">', page, count=1)
        page = re.sub(r'<body\b[^>]*>', '<body class="no-body-styles">', page, count=1)
        page = page.replace('<head>', '<head><style>.parent-iframe-html-style{}.no-body-styles{display:block;'
                                      'width:fit-content;height:fit-content}</style>', 1)
        source = self.root / 'scroll.html'
        source.write_text(page, encoding='utf-8')
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser test')
        args = [a if not a.startswith('--window-size=') else '--window-size=967,742'
                for a in build.browser_args(browser, self.root, '--dump-dom', source.as_uri())]
        dom = build.run_browser(args, output=True).decode('utf-8')
        self.assertIn('data-t-own="true,true"', dom)
        self.assertIn('data-t-bg="rgb(0, 0, 0)"', dom)
        # The fixed stage stays in the canvas while the body scrolls under it.
        self.assertIn('data-t-scroll="1440,0,true,true,on y rel"', dom)
        # The dialog is centred on the 1280 x 720 canvas, with the page's backdrop that answers as the dialog.
        self.assertIn('data-t-modal="440,260,rgb(1, 2, 3),true"', dom)
        self.assertIn('data-t-closed="false,false"', dom)

    def test_pages_that_would_break_a_content_block_are_refused_or_cleaned(self):
        def build_deck(*pages, options=(), pictures=True):
            # pictures: the picture of each slide is given (otherwise a browser is started to take it)
            given = [x for _ in pages if pictures for x in ('--preview', str(self.preview))]
            return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
                                   '--no-check', *map(str, pages), *given, *options], capture_output=True, check=False)
        frame = self.root / 'frame.html'
        frame.write_text('<!doctype html><title>x</title><iframe srcdoc="<p>x"></iframe>', encoding='utf-8')
        # As in a deck of the Windows builder: the Windows host shows the page; the slide gets no content block
        # (PowerPoint for Mac would put an error line in its place), so a Mac shows the picture of the slide.
        run = build_deck(frame)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b'Slide 1: the page has an iframe; on a Mac this slide shows its picture', run.stderr)
        with ZipFile(self.out) as deck:
            self.assertFalse(any('/webextensions/' in n for n in deck.namelist()))
            host = ET.fromstring(deck.read('customXml/item1.xml'))
            self.assertIn('<iframe srcdoc="<p>x"></iframe>', host.find('{*}page/{*}htmlm').text)
            slide = ET.fromstring(deck.read('ppt/slides/slide1.xml'))
            self.assertIsNone(slide.find('.//{*}AlternateContent'))
            self.assertEqual(slide.find('.//{*}pic//{*}hlinkClick').get('action'), 'ppaction://macro?name=InlineHtml_Activate')
            self.assertIn(b'name="HTMLPAGE" val="1"', deck.read('ppt/tags/tag2.xml'))
        # A page file in a frame is put inside the frame (srcdoc): the same holds for it.
        (self.root / 'inner.html').write_text('<!doctype html><p id="inner">inside</p>', encoding='utf-8')
        outer = self.root / 'outer.html'
        outer.write_text('<!doctype html><title>x</title><iframe src="inner.html"></iframe>', encoding='utf-8')
        run = build_deck(frame, outer, self.page)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b'Slide 2: note: put the page inner.html inside its <iframe>', run.stderr)
        self.assertIn(b'Slide 2: the page has an iframe', run.stderr)
        with ZipFile(self.out) as deck:
            pages = ET.fromstring(deck.read('customXml/item1.xml')).findall('{*}page')
            self.assertEqual(len(pages), 3)
            self.assertIn('id=&quot;inner&quot;', pages[1].find('{*}htmlm').text)
            self.assertEqual([n for n in deck.namelist() if '/webextensions/webextension' in n and n.endswith('.xml')],
                             ['ppt/webextensions/webextension1.xml'])
            self.assertIsNotNone(ET.fromstring(deck.read('ppt/slides/slide3.xml')).find('.//{*}AlternateContent'))
        # Without the Windows host nothing would show such a page: refused. As a still slide it is a picture.
        self.out.unlink()
        run = build_deck(frame, options=['--no-windows-host'])
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'frame.html: PowerPoint for Mac replaces a slide whose page has an iframe with "Simulated crash due to iframe '
                      b'addition', run.stderr)
        self.assertFalse(self.out.exists())
        self.assertEqual(build_deck(frame, options=['--no-windows-host', '--static-slide', '1']).returncode, 0)
        (self.root / 'a.js').write_text('window.A=1;', encoding='utf-8')
        page = self.root / 'odd.html'
        page.write_text('<!doctype html><title>Plan\x0bB</title><script src="a.js"/></script>'
                        '<script>document.title=String(window.A)</script><p>Body\x0c text</p>', encoding='utf-8')
        doc = build.PageReader(page).document()
        self.assertRegex(doc, r'<script/>\s*window\.A=1;\s*</script><script>document\.title')
        self.assertEqual(build_deck(page, pictures=False).returncode, 0)
        with ZipFile(self.out) as deck:
            slide = deck.read('ppt/slides/slide1.xml').decode('utf-8')
        self.assertIn('descr="PlanB"', slide)

    def test_address_of_the_internet_is_refused_and_base_href_is_followed(self):
        def build_deck(page):
            return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
                                   '--no-check', '--preview', str(self.preview), str(page)], capture_output=True, check=False)
        # A content block has no network: what the Windows builder reports as "needs internet" stops this one.
        page = self.root / 'net.html'
        page.write_text('<!doctype html><title>x</title><script src="https://cdn.example/lib.js"></script>'
                        '<img src="//cdn.example/p.png" alt="">', encoding='utf-8')
        run = build_deck(page)
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'net.html: use a relative local file or a data URL for https://cdn.example/lib.js, //cdn.example/p.png',
                      run.stderr)
        self.assertFalse(self.out.exists())
        # <base href> of a web site makes every relative address one of that site
        page.write_text('<!doctype html><base href="https://site.example/app/"><title>x</title><script src="js/app.js"></script>',
                        encoding='utf-8')
        run = build_deck(page)
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'use a relative local file or a data URL for https://site.example/app/js/app.js', run.stderr)
        # <base href> of a folder is followed (the builder used to ask for the page to be flattened first)
        (self.root / 'sub').mkdir()
        (self.root / 'sub' / 'app.js').write_text('window.based = 1;', encoding='utf-8')
        page.write_text('<!doctype html><base href="sub/"><title>x</title><script src="app.js"></script>', encoding='utf-8')
        run = build_deck(page)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b'Slide 1: note: inlined script app.js', run.stderr)
        for name, doc in self.page_copies().items():
            self.assertIn('window.based = 1;', doc, name)
            self.assertNotIn('<base', doc, name)

    def live_page(self):
        """A page folder as people write them: its data in a JSON file, its code in modules, a worker, a picture
        that a script sets. Returns the page file."""
        files = {
            'index.html': (
                '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><title>data</title></head><body><p id="out">-</p>\n'
                '<script type="module">\n'
                'import { label } from "./js/label.js";\n'
                'var d = document.documentElement, rounds = 0;\n'
                'function put(k, v) { d.setAttribute("data-t-" + k, String(v)); }\n'
                'put("module", label("ok"));\n'
                'fetch("data/items.json").then(function (r) { return r.json(); })\n'
                '  .then(function (j) { put("fetch", j.name + j.items.join("+")); }, function (e) { put("fetch", "ERR " + e); });\n'
                'var x = new XMLHttpRequest(); x.open("GET", "./data/items.json?v=2");\n'
                'x.onload = function () { put("xhr", JSON.parse(x.responseText).items.length); };\n'
                'x.onerror = function () { put("xhr", "ERR"); }; x.send();\n'
                'var im = new Image(); im.onload = function () { put("img", im.naturalWidth); };\n'
                'im.onerror = function () { put("img", "ERR"); }; im.src = "img/dot.png";\n'
                'try { var w = new Worker("worker.js"); w.onmessage = function (e) { put("worker", e.data); };\n'
                '  w.onerror = function (e) { put("worker", "ERR " + e.message); }; w.postMessage(21); }\n'
                'catch (e) { put("worker", "ERR " + e); }\n'
                'import("./js/late.js").then(function (m) { put("dynamic", m.late); }, function (e) { put("dynamic", "ERR " + e); });\n'
                '/* the answer of a worker comes from another thread: the page stays busy until it is there */\n'
                '(function wait() { for (var i = 0, s = 0; i < 3e6; i++) { s += Math.sqrt(i); }\n'
                '  if (!d.hasAttribute("data-t-worker") && ++rounds < 60) { setTimeout(wait, 20); } })();\n'
                '</script></body></html>'),
            'data/items.json': '{"items":[1,2,3],"name":"한글"}',
            'js/label.js': 'import { twice } from "./twice.js";\nexport function label(s) { return twice(s); }',
            'js/twice.js': 'export function twice(s) { return s + s; }',
            'js/late.js': 'export const late = "late";',
            'worker.js': 'onmessage = function (e) { postMessage(e.data * 2); };',
            'img/dot.png': build.TRANSPARENT,
        }
        for name, content in files.items():
            path = self.root / 'live' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
        return self.root / 'live' / 'index.html'

    def page_copies(self):
        """The two copies of the page of slide 1 in the deck: the one of the Windows host, the one of the content block."""
        with ZipFile(self.out) as deck:
            host = ET.fromstring(deck.read('customXml/item1.xml')).find('{*}page/{*}htmlm').text
            web = ET.fromstring(deck.read('ppt/webextensions/webextension1.xml'))
        return {'windows': host, 'mac': json.loads(web.find('.//*[@name="contentBlockHtml"]').get('value'))}

    def test_files_a_page_loads_while_it_runs_are_in_both_copies_of_the_page(self):
        # The builder used to put in only what the markup names (script src, link href, img src): a page that
        # fetched its data or imported a module was refused by the check, or had nothing to show.
        page = self.live_page()
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
                              str(page), '--preview', str(self.preview), '--no-check'], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b'Slide 1: note: 3 file(s) that the page loads while it runs were put inside the page: '
                      b'data/items.json, img/dot.png, worker.js', run.stderr)
        self.assertIn(b"Slide 1: note: 3 module file(s) that the page's scripts import were put inside the page", run.stderr)
        copies = self.page_copies()
        found = {}
        for name, doc in copies.items():
            self.assertEqual(doc.count('window.__ihFiles='), 1, name)
            self.assertEqual(doc.count('<script type="importmap">'), 1, name)
            files = json.loads(doc.split('window.__ihFiles=', 1)[1].split(';</script>', 1)[0])
            modules = json.loads(doc.split('<script type="importmap">', 1)[1].split('</script>', 1)[0])['imports']
            self.assertEqual(sorted(files), ['data/items.json', 'img/dot.png', 'worker.js'], name)
            for file, uri in files.items():
                self.assertEqual(base64.b64decode(uri.split(',', 1)[1]), (page.parent / file).read_bytes(), name)
            self.assertEqual(sorted(n.split('/', 2)[2] for n in modules if n != 'ih-file/ok'), ['label.js', 'late.js', 'twice.js'], name)
            self.assertEqual(modules['ih-file/ok'], 'data:text/javascript,export default 1', name)
            self.assertEqual(doc.count('window.__ihImport = function'), 1, name)
            # the table, the code that hands the files out and the import map stand before everything of the page
            places = [doc.index(mark) for mark in ('window.__ihFiles=', 'window.__ihFilesOn', '<script type="importmap">',
                                                   'id="out"', '<script type="module">')]
            self.assertEqual(places, sorted(places), name)
            found[name] = (files, modules)
        self.assertEqual(found['windows'], found['mac'])
        # each copy with what its place needs: the harness of the Windows host, the shim and the stage of the block
        self.assertLess(copies['windows'].index(build.HEAD_CLOSE), copies['windows'].index('window.__ihFiles='))
        self.assertNotIn(native_slides.SHIM_MARK, copies['windows'])
        self.assertNotIn('ih:head', copies['mac'])
        self.assertLess(copies['mac'].index(native_slides.FIT_MARK), copies['mac'].index(native_slides.SHIM_MARK))
        self.assertLess(copies['mac'].index(native_slides.SHIM_MARK), copies['mac'].index('window.__ihFiles='))

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_page_gets_its_data_its_modules_and_its_worker_in_both_copies(self):
        # Each copy is taken out of the deck and loaded from a folder that has nothing else in it: no file of the
        # page is there to be read, and nothing answers on a network. What the page shows it got from itself.
        page = self.live_page()
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
                              str(page), '--preview', str(self.preview)], capture_output=True, check=False)
        # the builder's own check loads the page too: a request that the table did not answer would stop the build
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn(b'ERROR', run.stderr)
        self.assertNotIn(b'could not be checked', run.stderr)
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser test')
        for name, doc in self.page_copies().items():
            # The copy as it is; under a policy like the one of the content block of PowerPoint for Mac (measured
            # 2026-12-08, 16.115.2: no request, script or worker may start from a data: or blob: address); and put
            # in the way the block does it (every script made again as a plain script, in a finished document).
            # The page gets everything each time: the answers are made from the bytes, the modules and the worker
            # run as scripts of the page's own text.
            for tag, text, state in three_ways(doc):
                folder = self.root / ('alone-' + name + '-' + tag.replace(' ', '-'))
                folder.mkdir()
                # with a byte order mark: the copy of the content block names no encoding (in the deck it is text)
                (folder / 'page.html').write_text(text, encoding='utf-8-sig')
                args = [a if not a.startswith('--virtual-time-budget=') else '--virtual-time-budget=8000'
                        for a in build.browser_args(browser, folder, '--dump-dom', (folder / 'page.html').as_uri())]
                dom = build.run_browser(args, output=True)
                self.assertIsNotNone(dom, name + ' ' + tag + ': the browser did not finish')
                top = re.search(r'<html\b[^>]*>', dom.decode('utf-8'))[0]
                got = dict(re.findall(r'data-t-(\w+)="([^"]*)"', top))
                self.assertEqual(got, {'module': 'okok', 'fetch': '한글1+2+3', 'xhr': '3', 'img': '1', 'worker': '42',
                                       'dynamic': 'late'}, name + ' ' + tag)
                # the browser loads the modules itself where it can; elsewhere the one module script of the page
                # is run by the loader
                self.assertIn('data-ih-state="' + ('1:0' if state == '1' else '2:1') + '"', top, name + ' ' + tag)

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_page_says_the_same_under_the_policy_of_the_content_block(self):
        # dev/policy-page asks for its files in the ways libraries do: XMLHttpRequest as JSON, as bytes, without
        # waiting, given up half way, with every event counted; a script element made by a script; fetch of a
        # Request; a worker that is ended; modules that import each other, pass exports on, import JSON and
        # import() a file after an await at the top. Both copies of the page are loaded as they are, under a
        # policy like the one of the content block of PowerPoint for Mac, and put in the way the block puts a
        # page in. The page has to say the same six times.
        page = self.root / 'policy-page'
        shutil.copytree(ROOT / 'dev' / 'policy-page', page)
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
                              str(page / 'index.html')], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b"Slide 1: note: 7 module file(s) that the page's scripts import were put inside the page", run.stderr)
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser test')
        said = {}
        for name, doc in self.page_copies().items():
            for tag, text, state in three_ways(doc):
                folder = self.root / ('wide-' + name + '-' + tag.replace(' ', '-'))
                folder.mkdir()
                (folder / 'page.html').write_text(text, encoding='utf-8-sig')
                args = [a if not a.startswith('--virtual-time-budget=') else '--virtual-time-budget=8000'
                        for a in build.browser_args(browser, folder, '--dump-dom', (folder / 'page.html').as_uri())]
                dom = build.run_browser(args, output=True)
                self.assertIsNotNone(dom, name + ' ' + tag + ': the browser did not finish')
                top = re.search(r'<html\b[^>]*>', dom.decode('utf-8'))[0]
                said[name + ' ' + tag] = dict(re.findall(r'data-t-(\w+)="([^"]*)"', top))
                # as it is the browser loads the modules itself; under the policy the loader runs the module
                # script that imports files (the other one is still a module there); in the block it runs both
                want = {'as it is': '1:0', 'under the policy': '2:1', 'as the block puts it in': '2:2'}[tag]
                self.assertIn('data-ih-state="' + want + '"', top, name + ' ' + tag)
        expected = {'json': '200:3:application/json;charset=utf-8', 'buffer': '31', 'sync': '200:3',
                    'events': 'loadstart,2,3,progress,4,load,loadend', 'aborted': 'quiet:0:0', 'script': 'classic',
                    'request': 'true:200:31:true', 'bytes': '31', 'worker': '11,12:true',
                    'modules': '5,2,7,9,Shape,true,conf,late,fn,true', 'plain': 'ran'}
        for where, got in said.items():
            self.assertEqual(got, expected, where)

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_block_rests_in_the_editing_view_of_powerpoint_for_windows(self):
        # PowerPoint for Windows keeps every block it drew running, in its editing view too (Windows lab,
        # 2026-12-01). There a block drawn smaller than most of the screen rests and wakes on input; a block
        # that fills the screen (a slide show) and a block in any other host keep running.
        import functools
        import http.server
        import threading

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(self.root)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser test')

        def run(name, webview, outer):
            mock = ('<script>%sObject.defineProperty(window,"outerWidth",{get:function(){return %d;}});'
                    'Object.defineProperty(window,"outerHeight",{get:function(){return %d;}});'
                    'Object.defineProperty(screen,"width",{get:function(){return 2000;}});'
                    'Object.defineProperty(screen,"height",{get:function(){return 1200;}});</script>'
                    % ('window.chrome={webview:{}};' if webview else '', outer[0], outer[1]))
            # Resting, the page is told "ppthide" (its own loops stop on it, as when its slide goes) and its CSS
            # animations pause; the pointer wakes it with "pptshow".
            probe = ('<script>var d=document.documentElement,hides=0,shows=0;'
                     'addEventListener("ppthide",function(){hides++;});addEventListener("pptshow",function(){shows++;});'
                     'function put(k){var a=document.getElementById("a").getAnimations()[0];'
                     'd.setAttribute("data-t-"+k,[a?a.playState:"none",hides,shows].join());}'
                     'setTimeout(function(){put("rest");dispatchEvent(new PointerEvent("pointermove"));},5000);'
                     'setTimeout(function(){put("woke");},5300);</script>')
            page = native_slides.add_shim('<!doctype html><html><head><style>#a{animation:m 1s linear infinite}'
                                          '@keyframes m{to{margin-left:100px}}</style></head><body><div id=a>x</div>'
                                          '</body></html>')
            page = page.replace('<head>', '<head>' + mock, 1).replace('</body>', probe + '</body>', 1)
            (self.root / f'{name}.html').write_text(page, encoding='utf-8')
            url = f'http://block.resources.office.net:{server.server_address[1]}/{name}.html'
            args = [a if not a.startswith('--virtual-time-budget=') else '--virtual-time-budget=8000'
                    for a in build.browser_args(browser, self.root, '--host-resolver-rules=MAP block.resources.office.net 127.0.0.1',
                                                '--dump-dom', url)]
            return build.run_browser(args, output=True).decode('utf-8')

        dom = run('edit', True, (1300, 730))
        self.assertIn('data-t-rest="paused,1,1"', dom)
        self.assertIn('data-t-woke="running,1,2"', dom)
        dom = run('show', True, (1990, 1120))
        self.assertIn('data-t-rest="running,0,1"', dom)
        dom = run('mac', False, (1300, 730))
        self.assertIn('data-t-rest="running,0,1"', dom)

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_page_with_a_global_named_chrome_still_reaches_the_windows_host(self):
        # At the top level of a script "var chrome = ..." is window.chrome, the object through which WebView2 lets
        # a page talk to PowerPoint. The block at the end of the page looked for it after the page's scripts had
        # run: "ready" never arrived, and the slide stayed a still picture in the show (a product page about metal
        # finishes, example deck 021). Here the engine's object is a stand-in that notes what the page sends.
        engine = ('<script>window.chrome={webview:{sent:[],addEventListener:function(){},postMessage:function(m){'
                  'var c=String(m).split("\\n")[0];if(this.sent.indexOf(c)<0){this.sent.push(c);}'
                  'document.documentElement.setAttribute("data-t-sent",this.sent.join());}}};</script>')
        page = ('<!doctype html><html><head><title>t</title></head><body><script>var chrome={finish:"mirror"};</script>'
                '<script>addEventListener("load",function(){setTimeout(function(){document.documentElement.setAttribute('
                '"data-t-page",[chrome.finish,pptHtml.host,pptHtml.addShapes([],"new")].join());},300);});</script>'
                '</body></html>')
        doc = build.windows_page(page, {'id': 'd', 'n': 1, 'total': 1, 'slides': []})
        self.assertEqual(doc.count(build.HEAD_OPEN), 1)
        doc = doc.replace(build.HEAD_OPEN, engine + build.HEAD_OPEN, 1)
        source = self.root / 'chrome.html'
        source.write_text(doc, encoding='utf-8')
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser test')
        dom = build.run_browser(build.browser_args(browser, self.root, '--dump-dom', source.as_uri()), output=True)
        self.assertIsNotNone(dom, 'The browser did not finish')
        found = dict(re.findall(r'data-t-(page|sent)="([^"]*)"', dom.decode('utf-8')))
        # the page keeps its own global, and the host hears from it all the same
        self.assertEqual(found.get('page'), 'mirror,powerpoint,true')
        for command in ('vp', 'ready', 'shapes'):
            self.assertIn(command, found.get('sent', '').split(','))

    @unittest.skipUnless(BROWSER_TESTS, 'opt-in browser test')
    def test_fit_stage_page_reads_its_canvas_in_a_smaller_block(self):
        # PowerPoint for Mac gave a full-slide block a 967x742 viewport. Boxes, hit tests, the viewport size
        # and size media queries read in canvas px, as in the Windows host (pointer input: dev/mac-lab).
        page = native_slides.fit_stage(
            '<!doctype html><style>#b{position:absolute;left:640px;top:360px;width:100px;height:50px}'
            '@media (max-width:1000px){#b{background:red}}</style><div id=b></div><script>'
            'addEventListener("load",function(){setTimeout(function(){var b=document.getElementById("b"),'
            'r=b.getBoundingClientRect(),d=document.documentElement;d.setAttribute("data-r",[r.left,r.top,r.width].map(Math.round));'
            'd.setAttribute("data-hit",document.elementFromPoint(r.left+5,r.top+5)===b);'
            'd.setAttribute("data-mq",matchMedia("(min-width: 1000px)").matches);'
            'd.setAttribute("data-bg",getComputedStyle(b).backgroundColor);'
            'd.setAttribute("data-size",[innerWidth,d.clientWidth,document.body.clientWidth]);'
            'd.setAttribute("data-scale",window.__pphtmlFit[2].toFixed(3));d.style.cssText="--accent:red";'
            'setTimeout(function(){d.setAttribute("data-refit",d.style.transform.indexOf("scale")>=0);},700);},200)})'
            '</script>')
        source = self.root / 'canvas.html'
        source.write_text(page, encoding='utf-8')
        browser = build.chrome_path()
        self.assertIsNotNone(browser, 'Install Chrome or Edge to run the browser test')
        args = [a if not a.startswith('--window-size=') else '--window-size=967,742'
                for a in build.browser_args(browser, self.root, '--dump-dom', source.as_uri())]
        dom = build.run_browser(args, output=True).decode('utf-8')
        # Headless window sizes are not exact viewports; the page only has to be scaled down.
        self.assertLess(float(re.search(r'data-scale="([\d.]+)"', dom)[1]), 0.8)
        self.assertIn('data-r="640,360,100"', dom)
        self.assertIn('data-hit="true"', dom)
        self.assertIn('data-mq="true"', dom)
        self.assertIn('data-bg="rgba(0, 0, 0, 0)"', dom)
        self.assertIn('data-size="1280,1280,', dom)
        # The page rewrote the root's inline style: the stage is set again.
        self.assertIn('data-refit="true"', dom)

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
        # Family names without quotes, in font-family and in the font: shorthand.
        self.assertEqual(names('p{font-family: Pretendard !important} b{font: italic 600 16px/1.4 Noto Sans KR, serif}'
                               ' i{font: inherit} u{font-family: var(--ph-body)}'),
                         (['Noto Sans KR', 'Pretendard'], []))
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
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.out),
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
