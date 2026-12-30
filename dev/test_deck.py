"""Whole decks, from pages and from presentations, made by the one command and read back from the file.

  python3 dev/test_deck.py -v"""

import base64
import contextlib
import io
import json
import os
import posixpath
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unicodedata import normalize
from unittest import mock
from xml.dom import minidom
from xml.etree import ElementTree
from zipfile import ZipFile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'dev')]
sys.dont_write_bytecode = True
import fonts                            # noqa: E402
from browser import BrowserError, Tab   # noqa: E402
import new                              # noqa: E402
import pptm                             # noqa: E402
import style                            # noqa: E402
import vba                              # noqa: E402
from deck import A, P, PT, R, VBA, Deck       # noqa: E402

PAGE = '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{0}</title><style>body{{margin:0;background:#123456;color:#fff}}</style></head><body><h1 id="h">{0}</h1><script>window.n="{0}"</script></body></html>'
MARKER = '<p:sp><p:nvSpPr><p:cNvPr id="{id}" name="here"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="1270000" y="635000"/><a:ext cx="6350000" cy="3810000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr/><a:p><a:r><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>'


def package(file):
    """What is wrong with the parts of a presentation: PowerPoint would offer to repair it."""
    bad = []
    with ZipFile(file) as z:
        names = z.namelist()
        types = ElementTree.fromstring(z.read('[Content_Types].xml'))
        ext = {t.get('Extension').lower() for t in types if t.tag.endswith('Default')}
        over = {t.get('PartName').lstrip('/') for t in types if t.tag.endswith('Override')}
        bad += [f'{n} is there twice' for n in set(names) if names.count(n) > 1] + [f'{n} has a type and is not there' for n in over - set(names)]
        for n in names:
            if n not in over and n.rsplit('.', 1)[-1].lower() not in ext and n != '[Content_Types].xml':
                bad.append(f'{n} has no type')
            if n.endswith('.rels'):
                part = posixpath.join(posixpath.dirname(posixpath.dirname(n)), posixpath.basename(n)[:-5])
                rels, text = ElementTree.fromstring(z.read(n)), z.read(part).decode('utf-8') if part in names and part.endswith('.xml') else ''
                ids = [r.get('Id') for r in rels]
                bad += [f'{n}: {i} is there twice' for i in set(ids) if ids.count(i) > 1] + [f'{part}: {i} leads nowhere' for i in set(re.findall(r'\sr:\w+="(rId\d+)"', text)) - set(ids)]
                for r in rels:
                    to = posixpath.normpath(posixpath.join('/' + posixpath.dirname(part), r.get('Target'))).lstrip('/')
                    if r.get('TargetMode') != 'External' and to not in names:
                        bad.append(f'{n}: {to} is not there')
            elif n.endswith('.xml'):
                ElementTree.fromstring(z.read(n))
            if re.fullmatch(r'ppt/slides/slide\d+\.xml', n):        # numbers of shapes, as each PowerPoint sees them
                for other in ('Fallback', 'Choice'):
                    ids = re.findall(r'<p:cNvPr id="(\d+)"', re.sub(fr'<mc:{other}\b[\s\S]*?</mc:{other}>', '', z.read(n).decode('utf-8')))
                    bad += [f'{n}: shape {i} is there twice' for i in set(ids) if ids.count(i) > 1]
    return bad


class Decks(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def pages(self, *names, body=PAGE):
        for name in names:
            (self.folder / f'{name}.html').write_text(body.format(normalize('NFC', name)), encoding='utf-8')
        return [str(self.folder / f'{name}.html') for name in names]

    def build(self, *files, **more):
        self.said = []
        out, code = pptm.build(pptm.read_job([str(f) for f in files]), say=self.said.append, **more)
        self.said = '\n'.join(self.said)
        if out and out.suffix != '.html':
            self.assertEqual(package(out), [], out.name)
        return out if out else code

    def base(self, *texts, name='base.pptx'):
        """A presentation with a shape with this text on each slide, and something of its own."""
        deck = Deck(ROOT / 'assets/template.pptx')
        for n, text in enumerate(texts, 1):
            n = n if n == 1 else deck.add_slide()
            deck.draw(n, [MARKER.format(id=deck.free_id(n), text=text), MARKER.format(id=deck.free_id(n) + 1, text=f'own {n}').replace('x="1270000"', 'x="8000000"')], None)
        return deck.save(self.folder / name, 'base')

    @staticmethod
    def saved(file, who):
        """The file as it is when PowerPoint has saved it for this person."""
        with ZipFile(file) as z:
            parts = {n: z.read(n) for n in z.namelist()}
        with ZipFile(file, 'w') as z:
            for name, data in parts.items():
                z.writestr(name, re.sub(rb'(<cp:lastModifiedBy>)[^<]*', rb'\g<1>' + who.encode(), data) if name == 'docProps/core.xml' else data)

    @staticmethod
    def slide(deck, n):
        return deck.dom(deck.slides[n - 1]).documentElement.toxml()

    # ------------------------------------------------ live pages

    def blocks(self, deck):
        """The pages as PowerPoint for Mac gets them."""
        return [json.loads(p.get('value')) for n in deck.info if b'contentBlockHtml' in deck.read(n) for p in ElementTree.fromstring(deck.read(n)).iter() if p.get('name') == 'contentBlockHtml']

    def test_one_file_for_windows_and_mac(self):
        out = self.build(*self.pages('\u1112\u1161\u11ab', 'b'))        # the first name as a Mac writes it: in pieces
        self.assertEqual([out.suffix, sorted(p.name for p in self.folder.iterdir() if p.suffix != '.html')], ['.pptm', [out.name]])
        with ZipFile(out) as z:
            names = z.namelist()
            self.assertIn(b'macroEnabled.main', z.read('[Content_Types].xml'))
            blocks = [ElementTree.fromstring(z.read(n)) for n in names if 'webextension' in n and n.endswith('.xml') and b'contentBlockHtml' in z.read(n)]
            host = next(z.read(n).decode('utf-8') for n in names if n.startswith('customXml/item') and b'urn:ppt-html' in z.read(n))
        self.assertIn('ppt/vbaProject.bin', names)
        values = [p.get('value') for b in blocks for p in b.iter() if p.get('name') == 'contentBlockHtml']
        docs = [json.loads(v) for v in values]
        self.assertEqual(len(docs), 2)
        self.assertIn('>한<', ''.join(values))        # as it is: escaped it would count six letters
        self.assertTrue(all(d.startswith('<!DOCTYPE html>') for d in docs))
        deck = Deck(out)
        self.assertEqual(sorted(deck.pages()), [1, 2])
        for n, name in ((1, '한'), (2, 'b')):
            xml = self.slide(deck, n)
            self.assertIn(f'descr="{name}', xml)
            for piece in ('<mc:Choice', 'we:webextension', '<mc:Fallback', 'name="htmlArea"'):      # a Mac takes the first, Windows the second
                self.assertIn(piece, xml)
            self.assertIn(f'<h1 id="h">{name}</h1>', deck.pages()[n]['html'])
        self.assertIn('urn:ppt-html', host)
        self.assertIn('2 slides, 2 live', self.said)

    def test_what_a_mac_does_not_show(self):
        """A page with a frame has no block, which would say an error in its place; of sound and video the build tells."""
        film = f'src="data:video/mp4;base64,{"A" * 4000}"'
        library = f'<script>if (window.x) location.reload(); /*{"x" * 50000}*/</script>'
        for name, more in ('frame', '<iframe srcdoc="x"></iframe>'), ('video', f'<video {film}></video><button onclick="location.reload()">again</button>'), ('library', library):
            (self.folder / f'{name}.html').write_text(PAGE.format(name).replace('<h1', more + '<h1'), encoding='utf-8')
        deck = Deck(self.build(*(self.folder / f'{name}.html' for name in ('frame', 'video', 'library'))))
        self.assertEqual([[piece in self.slide(deck, n) for piece in ('we:webextension', 'htmlArea')] for n in (1, 2)], [[False, True], [True, True]])
        self.assertIn(film, deck.pages()[2]['html'])
        self.assertNotIn('A' * 4000, deck.read(next(n for n in deck.info if b'contentBlockHtml' in deck.read(n))).decode())
        self.assertRegex(self.said, r'slide 1 frame.html: has a frame[\s\S]*slide 2 video.html: has sound or video[\s\S]*slide 2 video.html: loads itself again')
        self.assertNotIn('library.html:', self.said)

    def test_a_page_with_more_letters_than_a_mac_takes(self):
        """A block with more than 5 x 1024 x 1024 letters stays white there: it is packed, or the slide shows its picture."""
        page, data = self.folder / 'a.html', base64.b64encode(os.urandom(4000000)).decode()
        page.write_text(PAGE.format('a').replace('<h1', f'<script type="text/plain">{data}</script><h1'), encoding='utf-8')
        deck = Deck(self.build(page))
        self.assertIn(data, deck.pages()[1]['html'])
        text, = self.blocks(deck)
        self.assertLess(len(text), 2400000)
        self.assertNotIn(data[:99], text)
        with mock.patch('block.packed', return_value=None):
            deck = Deck(self.build(page))
        self.assertEqual([piece in self.slide(deck, 1) for piece in ('we:webextension', 'htmlArea')], [False, True])
        self.assertIn('slide 1 a.html: has more than PowerPoint for Mac can hold', self.said)

    def test_a_large_picture_keeps_its_size_on_the_page(self):
        """It is made smaller, and says how large it was, in numbers that WebKit finds exact; one that lets see through is only packed better."""
        def png(width, height, dots):
            rows = b''.join(b'\0' + os.urandom(width * dots) for _ in range(height))
            parts = (b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2 if dots == 3 else 6, 0, 0, 0)), (b'IDAT', zlib.compress(rows, 1)), (b'IEND', b'')
            return b'\x89PNG\r\n\x1a\n' + b''.join(struct.pack('>I', len(d)) + n + d + struct.pack('>I', zlib.crc32(n + d)) for n, d in parts)
        page, job = self.folder / 'a.html', self.folder / 'job.json'
        for name, dots in ('solid', 3), ('glass', 4):
            (self.folder / f'{name}.png').write_bytes(png(4000, 100, dots))
        page.write_text(PAGE.format('a').replace('<h1', '<img src="solid.png"><img src="glass.png"><h1'), encoding='utf-8')
        size = '[...document.images].map(i => i.naturalWidth + " x " + i.naturalHeight + " " + i.src.slice(5, 15)).join()'
        job.write_text(json.dumps({'pages': ['a.html'], 'testClicks': [{'slide': 1, 'eval': size}]}))
        self.build(job, check=True)
        self.assertIn('4000 x 100 image/jpeg,4000 x 100 image/webp', self.said)
        photo = base64.b64decode(re.search('data:image/jpeg;base64,([^"]+)', Deck(self.build(page)).pages()[1]['html'])[1])
        near, note = lambda x: struct.unpack('<f', struct.pack('<f', x))[0], photo.index(b'Exif') + 6
        for dots, was in struct.iter_unpack('>2I', photo[note + 62:note + 78]):
            self.assertEqual(near(dots / near(dots / was)), was)
        self.assertEqual(photo[note + 62:note + 66], struct.pack('>I', 72 * 2559))

    def test_where_the_file_goes(self):
        page, = self.pages('v1.2 a')
        for to, want in (('new/deck.pptx', 'new/deck.pptm'), ('new', 'new/v1.2 a.pptm'), ('v1.2', 'v1.2.pptm'), ('made/', 'made/v1.2 a.pptm')):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(pptm.main([page, '-o', f'{self.folder}/{to}']), 0)
            self.assertTrue((self.folder / want).is_file(), to)

    def test_what_a_person_made_is_never_written_over(self):
        page, = self.pages('a')
        for _ in range(2):      # the second time the web version of the first is there: no page of the deck
            self.build(page, web=True)
        self.assertEqual([p.name for p in sorted(self.folder.iterdir())], ['a.html', 'a.pptm', 'a_web.html'])
        self.assertIn('window.n="a"', Path(page).read_text(encoding='utf-8'))
        self.assertEqual([Path(p['html']).name for p in pptm.read_job([str(self.folder)])['pages']], ['a.html'])
        own = self.base('mine').rename(self.folder / 'talk.pptm')
        self.assertEqual([self.build(own, page).name, self.build(self.folder / 'talk_HTML.pptm').name], ['talk_HTML.pptm'] * 2)
        self.assertRaisesRegex(ValueError, 'one presentation at a time', self.build, own, self.folder / 'a.pptm')
        for name, way, want in (('a.pptm', 'live', 'a_HTML.pptm'), ('a.pptx', 'text', 'a_HTML.pptx')):
            data = self.base('of a person', name=name).read_bytes()
            self.assertEqual([self.build(page, way=way).name for _ in range(2)], [want] * 2)
            self.assertIn(f'{name} stays: it is not from this tool', self.said)
            self.assertEqual((self.folder / name).read_bytes(), data)
        (self.folder / 'a.pptx').write_bytes(b'')       # no presentation at all
        self.assertEqual(self.build(page, way='text').name, 'a_HTML.pptx')
        # what somebody has saved in PowerPoint since, also when -o names it, and the presentation that a job starts from
        made, job = self.build(page, way='text'), self.folder / 'job.json'
        self.saved(made, 'Kim')
        data = made.read_bytes()
        for to in (self.folder, made):
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(pptm.main([page, '--text', '-o', str(to)]), 0)
            self.assertIn('a_HTML.pptx stays: Kim has saved it in PowerPoint since', said.getvalue())
        self.assertEqual([made.read_bytes() == data, (self.folder / 'a_HTML_HTML.pptx').is_file()], [True, True])
        job.write_text(json.dumps({'deck': 'mine.pptx', 'out': 'mine.pptx', 'pages': [{'html': 'a.html', 'slide': 1, 'as': 'text'}]}))
        data = self.base('of a person', name='mine.pptx').read_bytes()
        self.assertEqual([self.build(job).name, (self.folder / 'mine.pptx').read_bytes() == data], ['mine_HTML.pptx', True])
        self.assertIn('mine.pptx stays: the job starts from it', self.said)
        self.saved(self.folder / 'talk_HTML.pptm', 'Kim')       # made anew from itself: what Kim has done is in it
        self.assertEqual([self.build(self.folder / 'talk_HTML.pptm').name, self.build(own, page).name], ['talk_HTML.pptm'] * 2)

    def test_animations_of_a_presentation(self):
        """What a slide moves besides the place of the page stays; nothing points at what is gone, and no list is empty: PowerPoint would offer to repair the file."""
        names = 'abcd'
        self.pages(*names)
        deck = Deck(self.base(*(f'{{{{html:{n}.html}}}}' for n in names)))
        moved = [(2,), (2, 3), (3,), ()]            # the place of the page has the number 2, the shape of its own 3
        for part, ids in zip(deck.slides, moved):
            steps = ''.join(f'<p:par><p:cTn id="{i}0"><p:childTnLst><p:par><p:cTn id="{i}1"><p:childTnLst><p:set><p:cBhvr><p:cTn id="{i}2"/><p:tgtEl><p:spTgt spid="{i}"/></p:tgtEl></p:cBhvr></p:set></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>' for i in ids)
            steps = steps and f'<p:childTnLst><p:seq><p:cTn id="4" nodeType="mainSeq"><p:childTnLst>{steps}</p:childTnLst></p:cTn></p:seq></p:childTnLst>'
            built = ''.join(f'<p:bldP spid="{i}" grpId="0"/>' for i in ids)
            slide = deck.dom(part)
            slide.documentElement.appendChild(slide.importNode(minidom.parseString(f'<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" nodeType="tmRoot">{steps}</p:cTn></p:par></p:tnLst>{built and f"<p:bldLst>{built}</p:bldLst>"}</p:timing>').documentElement, True))
        base = deck.save(self.folder / 'moved.pptx')
        for way in ('live', 'text'):
            again = Deck(self.build(base, way=way))
            for n, ids in enumerate(moved, 1):
                root = again.dom(again.slides[n - 1]).documentElement
                shapes = {s.getAttribute('id') for s in root.getElementsByTagNameNS(P, 'cNvPr')}
                points = [s.getAttribute('spid') for s in root.getElementsByTagName('*') if s.hasAttribute('spid')]
                self.assertLessEqual(set(points), shapes)
                self.assertEqual(points.count('3'), 2 * (3 in ids) * (2 if way == 'live' else 1), f'{way} {n}')
                self.assertEqual([s.localName for s in root.getElementsByTagNameNS(P, '*') if s.localName.endswith('Lst') and not s.childNodes], [])

    def test_pages_go_where_a_presentation_asks_for_them(self):
        self.pages('a', 'c')
        base = self.base('{{html:a.html}}', 'nothing', '{{html:other.html}}')
        self.assertRaisesRegex(ValueError, 'other.html: not found', self.build, base)
        (self.folder / 'elsewhere').mkdir()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.folder / 'elsewhere')
        Path('other.html').write_text('not this one', encoding='utf-8')
        self.pages('other')
        out = self.build(base, self.folder / 'c.html')
        self.assertEqual(out.name, 'base_HTML.pptm')
        deck, old = Deck(out), Deck(base)
        self.assertEqual([len(deck.slides), sorted(deck.pages())], [4, [1, 3, 4]])
        self.assertEqual(self.slide(deck, 2), self.slide(old, 2))
        self.assertEqual([deck.spots(1)[0][1], deck.spots(4)[0][1]], [(1270000, 635000, 6350000, 3810000), (0, 0, deck.width, deck.height)])
        self.assertNotIn('{{html', self.slide(deck, 1))
        self.assertIn('own 1', self.slide(deck, 1))
        self.assertNotIn('still says', self.said)
        page = deck.pages()[1]
        self.assertEqual([page['w'], page['h']], [667, 400])
        self.assertNotIn('above a page', self.said)
        old.draw(1, [MARKER.format(id=30, text='a logo')], None)            # where the page comes, and above it
        self.build(old.save(self.folder / 'logo.pptx'))
        self.assertRegex(self.said, 'slide 1 a.html: PowerPoint for Mac does not show in the show what stands above a page: [^,\n]+\n')

    def test_a_job_file(self):
        self.pages('a', 'b', 'c')
        self.base('1', '2', '3')
        job = {'deck': 'base.pptx', 'out': 'talk.pptm', 'mac': True, 'pages': [{'html': 'a.html', 'slide': 3, 'area': {'left': '50%', 'top': 100, 'width': '45%', 'height': '50%'}}, 'b.html', {'html': 'c.html', 'slide': 1, 'area': 'full'}]}

        def run(**change):
            (self.folder / 'job.json').write_text(json.dumps(dict(job, **change)), encoding='utf-8')
            return self.build(self.folder / 'job.json')
        deck = Deck(run())
        self.assertEqual([sorted(deck.pages()), [round(v / PT) for v in deck.spots(3)[0][1]]], [[1, 3, 4], [480, 100, 432, 270]])
        self.assertIn('not used (any more) in a job file: mac', self.said)
        self.assertRegex(self.said, 'slide 3[^\n]*: covers what the slide says there: "3", "own 3"\n')
        for pages, message in (([{'html': 'a.html', 'slide': 9}], 'there is no slide 9'), (['none.html'], 'none.html: not found'), ([{'html': 'a.html', 'slide': 1}, {'html': 'b.html', 'slide': 1}], 'one slide shows one page'),
                               ([{'html': 'a.html', 'as': 'pdf'}], 'not "pdf"'), ([{'html': 'a.html', 'slide': 1, 'area': 'marker'}], 'has no shape with')):
            self.assertRaisesRegex(ValueError, message, run, pages=pages)
        for change, message in (({'slideSize': [16, 9]}, 'job.json: "slideSize" is "16:9"'), ({'pages': 'a.html'}, '"pages" is a list, not "a.html"'), ({'pages': ['a.html', {'html': 'b.html', 'slide': 'two'}]}, 'page 2: "slide" is a number'),
                                ({'pages': ['a.html', {'html': 'b.html', 'area': {'x': 1}}]}, 'page 2: "area" is'), ({'testClicks': [{'click': 'h1', 'slide': 2}]}, 'no page on slide 2'), ({'testClicks': [{'x': 5}]}, '"testClicks" is a list like')):
            self.assertRaisesRegex(ValueError, message, run, **change)
        for text, message in (('{"pages": [}', 'job.json: Expecting value: line 1'), ('7', 'job.json: is no job file')):
            (self.folder / 'job.json').write_text(text, encoding='utf-8')
            self.assertRaisesRegex(ValueError, message, self.build, self.folder / 'job.json')
        (self.folder / 'job.json').write_text(json.dumps([normalize('NFD', '\ud55c.html'), 'B.HTML']), encoding='utf-8')     # a list of pages will do, and a name in pieces or in capitals
        self.pages('\ud55c')
        self.assertEqual(len(Deck(self.build(self.folder / 'job.json')).pages()), 2)

    def test_another_slide_size(self):
        self.pages('a')
        (self.folder / 'job.json').write_text(json.dumps({'slideSize': '4:3', 'pages': ['a.html']}), encoding='utf-8')
        deck = Deck(self.build(self.folder / 'job.json'))
        self.assertEqual([deck.width / PT, deck.height / PT, deck.pages()[1]['w'], deck.pages()[1]['h']], [720, 540, 960, 720])
        layout = deck.linked(deck.slides[0], 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout')
        for part in (layout, *deck.linked(deck.main, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster', every=True)):
            for x, w in re.findall(r'<a:off x="(\d+)"[^>]*/><a:ext cx="(\d+)"', deck.dom(part).toxml()):
                self.assertLessEqual(int(x) + int(w), deck.width + 2, part)

    def test_a_page_written_for_another_size_fits_its_slide(self):
        zoom = '@keyframes z{from{transform:scale(1.08)}}body{animation:z 2s both}'         # as it comes: that is not its size
        for name, css, more in (('cut', 'html,body{margin:0;width:1920px;height:1080px;overflow:hidden}' + zoom, ''), ('zoom', 'body{margin:0;width:1280px;height:720px}' + zoom, ''), ('small', 'body{margin:0;width:960px;height:540px}', ''), ('wide', 'body{margin:0;width:2000px;height:900px;overflow:hidden}', ''),
                                ('own', 'body{margin:0;width:1920px;height:1080px;transform-origin:0 0}', '<script>document.body.style.transform=`scale(${innerWidth/1920})`</script>'),
                                ('sheet', 'html{width:900px;margin:0 auto;padding:30px 0 50px}', '')):         # what <html> leaves free the page on the Mac has around its <body>
            (self.folder / f'{name}.html').write_text(f'<!DOCTYPE html><style>{css}</style><h1>{name}</h1><p>words on the page</p>{more}', encoding='utf-8')
        deck = Deck(self.build(self.folder, web=True))
        self.assertEqual({re.search('<h1>(.*?)</h1>', p['html'])[1]: (p['w'], p['h']) for p in deck.pages().values()}, {'cut': (1920, 1080), 'small': (960, 540), **dict.fromkeys(('own', 'sheet', 'wide', 'zoom'), (1280, 720))})
        self.assertEqual(re.findall(r'html\{padding:([^}]+)!important', ''.join(self.blocks(deck))), ['30px 190px 50px 190px'])
        self.assertRegex(self.said, r'cut.html: is written for 1920 x 1080 px[\s\S]*small.html: is written for 960 x 540 px[\s\S]*wide.html: is 2000 x 900 px on a slide of 1280 x 720 px')
        self.assertEqual(re.findall(r'"size": \[(\d+), (\d+)\]', next(self.folder.glob('*_web.html'), self.folder / f'{self.folder.name}.html').read_text(encoding='utf-8'))[1:], [('1920', '1080'), ('1280', '720'), ('1280', '720'), ('960', '540'), ('1280', '720'), ('1280', '720')])

    def test_a_page_stays_on_its_slide(self):
        """What its links name is known to the page, also after a renewal; it does not go away by itself."""
        a, b = self.pages('a', 'b \ud55c')
        Path(a).write_text(PAGE.format('a').replace('<h1', '<script>location.href="old.html";setTimeout(()=>location.reload(),50)</script><a href="b%20%ED%95%9C.html#x">b</a><a href="docs/old.pdf">old</a><a href="https://example.org/">web</a><h1'), encoding='utf-8')
        out = self.build(a, b)
        for _ in range(2):
            self.assertIn('goes to another page by itself (old.html)', self.said)
            self.assertIn('links to old.pdf, not in the deck', self.said)
            told = json.loads(re.search(r'window\.__ihDeck=(\{.*?\});</script>', Deck(out).pages()[1]['html'])[1])
            self.assertEqual([s['file'] for s in told['slides']], ['a.html', 'b \ud55c.html'])
            out = self.build(out)

    def test_what_a_browser_cannot_show_does_not_stop_the_deck(self):
        (self.folder / 'photo.jpg').write_bytes(b'\0\0\0\x18ftypheic' + os.urandom(400000))
        (self.folder / 'odd.html').write_text(f'<!DOCTYPE html><img src="photo.jpg"><p id="p">{"x" * 239}\U0001f680</p><script>document.title="a\\u0001b";p.append("\\u0002");onload=()=>chrome.webview.addEventListener("message",()=>0)</script>', encoding='utf-8')
        self.build(self.folder / 'odd.html')
        self.assertIn('has a picture of 0 MB that no browser can show', self.said)

    def test_the_finished_picture(self):
        """It is taken when the entrance is over, however long that is: a number that counts, letters that come one by one, a slow style. What goes on for
        ever is no reason to wait for ever."""
        page = '''<style>@keyframes a{{to{{opacity:1}}}}i{{opacity:0;animation:a 2.2s forwards}}</style><b>0</b><p></p><i>{0}</i><script>const T=performance.now(),b=document.querySelector("b"),p=document.querySelector("p"),W="letters that come one by one";
(function f(){{const v=Math.min(1,(performance.now()-T)/2000);b.textContent=Math.round(900*v);v<1&&requestAnimationFrame(f)}})();(function f(n){{p.textContent=W.slice(0,n);n<W.length&&setTimeout(f,80,n+1)}})(1)</script>'''
        picture = Tab.picture

        def look(tab, *how, **more):
            looks.append(tab.run('[b.textContent,p.textContent.length,getComputedStyle(document.querySelector("i")).opacity,window.n>9].join()'))
            return picture(tab, *how, **more)
        for extra, on in (('', 'false'), ('<u></u><script>n=0;setInterval(()=>document.querySelector("u").textContent=++n,100)</script>', 'true'),
                          ('<script>n=0;for(const t of [700,1600,2500,3400])setTimeout(()=>document.title=n+=3,t)</script>', 'true')):        # pieces with a pause between them
            looks = []
            with mock.patch.object(Tab, 'picture', look):
                self.build(*self.pages('a', body=page + extra))
            self.assertEqual(looks[2], '900,28,1,' + on, looks)              # the first look, the page as it begins, the finished one

    def test_a_whole_deck_in_one_file(self):
        """Each slide that its keys turn, or that it scrolls to, becomes a slide: where that file is the only one, or its job says so."""
        turned, row, side, many = (self.folder / f'{name}.html' for name in ('turned', 'row', 'side', 'many'))
        parts = ''.join(f'<section><h1>{name}</h1>words of slide {n}</section>' for n, name in enumerate(('one', 'two', 'three'), 1))
        turned.write_text(f'<style>section{{display:none}}.on{{display:block}}</style>{parts}<script>let at=0;const all=document.querySelectorAll("section"),go=n=>{{all[at].className="";all[at=Math.max(0,Math.min(2,at+n))].className="on"}};go(0);'
                          'addEventListener("keydown",e=>{if(e.key==="ArrowRight")go(1);if(e.key==="ArrowLeft")go(-1)})</script>', encoding='utf-8')
        row.write_text(f'<style>body{{margin:0}}section{{height:100vh;overflow:hidden}}</style>{parts}', encoding='utf-8')
        side.write_text(f'<style>html{{overflow-y:hidden}}body{{margin:0;display:flex;width:300vw}}section{{width:100vw;height:100vh}}</style>{parts}', encoding='utf-8')
        titles = lambda deck: [re.search('descr="(\\w*)', self.slide(deck, n))[1] for n in range(1, len(deck.slides) + 1)]
        drawn = self.folder / 'drawn.html'       # by a script, which has its library inside
        drawn.write_text(f'<!DOCTYPE html><noscript>no script</noscript><div id="root"></div><script>/*{"x" * 60000}*/const names=["one","two","three"];let at=0;const draw=()=>root.innerHTML=`<h1>${{names[at]}}</h1>words of slide ${{at+1}}`;draw();'
                         'onkeydown=e=>{at=Math.max(0,Math.min(2,at+(e.key==="ArrowRight")-(e.key==="ArrowLeft")));draw()}</script>', encoding='utf-8')
        for file in turned, row, side, drawn:
            deck = Deck(self.build(file))
            self.assertEqual((titles(deck), sorted(deck.pages())), (['one', 'two', 'three'], [1, 2, 3]))
            self.assertIn('holds a whole deck: slides 1 to 3 here', self.said)
        game = self.folder / 'game.html'         # a key that begins something is no key that turns
        game.write_text('<!DOCTYPE html><div id="start"><h1>Break out</h1>press the space bar</div><div id="game" hidden><h1>score 0</h1><canvas></canvas></div><script>onkeydown=e=>{if(e.key===" "){start.hidden=1;game.hidden=0}}</script>', encoding='utf-8')
        self.assertEqual(len(Deck(self.build(game)).slides), 1)
        again = Deck(self.build(self.folder / 'row.pptm'))         # made anew it stays as it is
        self.assertEqual((titles(again), ['"part": 1' in p['html'] for p in again.pages().values()]), (['one', 'two', 'three'], [False, True, False]))
        self.assertEqual([Deck(self.build(turned, way='shapes')).text(n) for n in (1, 2, 3)], ['one words of slide 1', 'two words of slide 2', 'three words of slide 3'])
        self.pages('a')
        self.assertEqual(len(Deck(self.build(turned, self.folder / 'a.html')).slides), 2)
        many.with_suffix('.json').write_text(json.dumps({'pages': [{'html': 'turned.html', 'split': True}, {'html': 'a.html', 'split': True}, 'row.html']}), encoding='utf-8')
        self.assertEqual(titles(Deck(self.build(many.with_suffix('.json')))), ['one', 'two', 'three', 'a', 'row'])
        self.assertIn('no slides were found in it: it stays one page', self.said)
        many.with_suffix('.json').write_text(json.dumps({'pages': ['turned.html'], 'testClicks': [{'slide': 3, 'eval': 'document.querySelector(".on").innerText'}]}), encoding='utf-8')
        self.build(many.with_suffix('.json'), check=True)
        self.assertRegex(self.said, r'slide 3[\s\S]*=> "three')
        for how, said in ({'split': False}, ''), ({'split': True, 'area': {'left': '50%', 'width': '50%', 'height': '50%'}}, 'in a part of one it stays one page'):
            many.with_suffix('.json').write_text(json.dumps({'pages': [{'html': 'turned.html', **how}]}), encoding='utf-8')
            self.assertEqual(len(Deck(self.build(many.with_suffix('.json'))).slides), 1)
            self.assertIn(said, self.said)

    def test_a_deck_of_an_earlier_build_is_made_anew(self):
        out = self.build(*self.pages('a', 'b'))
        deck = Deck(out)
        page = deck.pages()[2]['html']
        for name, value in (('HTMLSTATE0', '2'), ('HTMLSTATE1', '%EA%B0'), ('HTMLSTATE2', '%80')):
            deck.tag(deck.slides[1], name, value)
        deck.save(out)
        again = Deck(self.build(out))
        self.assertIn('window.__ihState="%EA%B0%80"', again.pages()[2]['html'] + ''.join(again.read(n).decode('utf-8') for n in again.info if 'webextension' in n and n.endswith('.xml')).replace('\\&quot;', '"'))
        self.assertEqual(again.tags(again.slides[1]).get('HTMLSTATE1'), '%EA%B0')
        self.assertEqual(*(re.sub(r'"(id|thumb)": ?"[^"]*"', '', text) for text in (again.pages()[2]['html'], page)))
        self.assertEqual(len(again.slides), 2)
        with ZipFile(out) as z:
            self.assertEqual(len([n for n in z.namelist() if re.search(r'webextension\d*\.xml$', n)]), 2)

    def test_what_somebody_did_with_a_deck_of_an_earlier_build_stays(self):
        """A picture of its own for a page that never rests, a shape made smaller, a page number written into the document."""
        moves = PAGE.replace('</body>', '<script>let x=0;(function f(){{h.style.marginLeft=(x=(x+7)%90)+"px";requestAnimationFrame(f)}})()</script></body>')
        deck = Deck(self.build(*self.pages('a'), *self.pages('b', body=moves), *self.pages('c')))
        for n in (1, 2):
            name = next(p for p in deck.info if '/media/' in p and deck.read(p) == deck.picture(n))
            deck.put(name, base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAIAAAABCAAAAADRSSBWAAAAC0lEQVR4nGNwaAAAAQMAwdQh4PoAAAAASUVORK5CYII='))
        for ext in deck.tree(3).getElementsByTagNameNS(A, 'ext'):
            if ext.getAttribute('cx') == str(deck.width):
                ext.setAttribute('cx', str(deck.width // 2)), ext.setAttribute('cy', str(deck.height // 2))
        again = Deck(self.build(deck.save(self.folder / 'old.pptm')))
        size = [struct.unpack_from('>HH', (jpg := again.picture(n)), jpg.index(b'\xff\xc0') + 5) for n in (1, 2, 3)]
        self.assertEqual(size, [(1440, 2560), (1, 2), (720, 1280)])     # two pixels for a pixel of its place
        self.assertEqual([again.pages()[3][k] for k in 'wh'], [1280, 720])
        self.assertEqual(again.spots(3)[0][1][2:], (deck.width // 2, deck.height // 2))
        for node in [node for _, _, node in again.spots(2)]:
            node.parentNode.removeChild(node)
        self.assertEqual(sorted(Deck(self.build(again.save(self.folder / 'less.pptm'))).pages()), [1, 3])

    def test_a_deck_that_is_open_in_powerpoint_stays_whole(self):
        out = self.build(*self.pages('a'))
        before = out.read_bytes()
        with mock.patch.object(Path, 'replace', side_effect=PermissionError(13, 'Permission denied')):
            self.assertRaisesRegex(ValueError, 'open in PowerPoint', self.build, self.folder / 'a.html')
        self.assertEqual([out.read_bytes(), [p.name for p in self.folder.iterdir() if p.name.startswith('.')]], [before, []])

    def test_what_is_wrong_is_said(self):
        (self.folder / 'bad.html').write_text(PAGE.format('bad').replace('</style>', '.x{backdrop-filter:blur(8px)}</style>').replace('<h1', '<img src="none.png"><div style="height:2000px"></div><h1').replace('window.n=', 'nothing();window.n='), encoding='utf-8')
        self.assertEqual(self.build(self.folder / 'bad.html', check=True), 1)
        for text in ('script error: Uncaught ReferenceError: nothing is not defined', 'not found: none.png', 'px tall on a slide of 720 px', 'perf-backdrop-filter'):
            self.assertIn(text, self.said)
        (self.folder / 'old.html').write_text('<div style="height:100%;background:red">as high as the window by the old rules</div>', encoding='utf-8')
        self.build(self.folder / 'old.html')
        self.assertIn('has no <!DOCTYPE html>', self.said)
        (self.folder / 'new.html').write_text('<h1>the same but for some pixels</h1>', encoding='utf-8')
        self.build(self.folder / 'new.html')
        self.assertNotIn('has no <!DOCTYPE html>', self.said)
        (self.folder / 'fonts.html').write_text(PAGE.format('fonts').replace('</style>', 'h1{font-family:"Malgun Gothic"}b{font-family:"No Such Font"}code{font-family:Menlo}em::after{content:"a";font-family:Consolas}canvas{font-family:Monaco}</style>').replace('<h1', '<em></em><canvas></canvas><script>document.querySelector("canvas").getContext("2d").font="20px Monaco"</script><h1'), encoding='utf-8')
        self.build(self.folder / 'fonts.html')
        self.assertEqual(re.findall('fonts.html: (.*?)[.\n]', self.said), ['font of Windows only: consolas', 'font of Windows only: malgun gothic', 'font of Mac only: monaco'])         # what no letter of the page has is not said
        self.assertEqual(self.build(*self.pages('good'), check=True), 0)
        self.build(self.base('See {{html:good.html}} here', name='with.pptx'), self.folder / 'good.html')
        self.assertIn('slide 1: still says {{html:...}}', self.said)
        self.assertRaisesRegex(ValueError, 'no HTML page in this folder', pptm.read_job, [tempfile.mkdtemp(dir=self.folder)])
        deck = Deck(ROOT / 'assets/template.pptx')
        deck.link(deck.main, VBA, deck.put('ppt/vbaProject.bin', b'macros of somebody', 'application/vnd.ms-office.vbaProject'))
        self.assertRaisesRegex(ValueError, 'has macros of its own', self.build, deck.save(self.folder / 'own.pptm'))
        deck = Deck(self.build(self.folder / 'good.html'))
        parts = vba.read(deck.read('ppt/vbaProject.bin'))
        deck.put('ppt/vbaProject.bin', vba.write({**parts, 'VBA/Module1': vba.pack(b'Attribute VB_Name = "Module1"\r\n')}))
        self.assertRaisesRegex(ValueError, 'has macros of its own', self.build, deck.save(self.folder / 'more.pptm'))

    def test_what_a_page_asks_for_while_the_deck_is_made(self):
        """No text of this page names its files: the addresses are put together. What it asks for goes in, or it is said why not."""
        for name, text in (('a.json', '{"n": 1}'), ('b.js', 'window.b = 1'), ('c.js', 'export default 1'), ('d.css', 'p{background:url(d.svg)}'), ('d.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>'), ('C# 50%.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>')):
            (self.folder / name).write_text(text, encoding='utf-8')
        page = PAGE.format('ask').replace('#123456', 'oklch(20.8% .042 265.755)').replace('window.n=', """const at=(n,x)=>[n,x].join("."),tag=(n,p)=>document.head.append(Object.assign(document.createElement(n),p));
fetch(at("a","json"));tag("script",{src:at("b","js")});tag("link",{rel:"stylesheet",href:at("d","css")});import("./"+at("c","js"));fetch(at("none","json"));new Image().src=encodeURIComponent(at("C# 50%","svg"));window.n=""")
        (self.folder / 'ask.html').write_text(page, encoding='utf-8')
        html, ground = (Deck(self.build(self.folder / 'ask.html')).pages()[1][k] for k in ('html', 'bg'))
        self.assertEqual(ground, 0x2B170F)      # blue, green, red
        files = json.loads(html.split('window.__ihFiles||{},', 1)[1].split(');</script>', 1)[0])
        self.assertEqual(sorted(files), ['C# 50%.svg', 'a.json', 'b.js', 'd.css'])
        self.assertIn(b'url("data:image/svg+xml;base64,', base64.b64decode(files['d.css'].split(',')[1]))
        for text in ('asks for a file that is not there: none.json', 'write import("./c.js")'):
            self.assertIn(text, self.said)

    def test_a_font_says_in_its_tables_what_its_letters_say(self):
        """PowerPoint for Mac takes from there how wide a text field and a space are, Windows from the letters. Digits of one width stay in,
        and the dot between two Korean words is the Korean one, which Chromium would not take by itself."""
        page = PAGE.format('\uac00 x').replace('color', 'font-family:Pretendard;color').replace('<h1', '<b id="b" style="font:100px Noto Sans KR;position:absolute">\uac00\u00b7\uac00</b><h1')
        (self.folder / 'font.html').write_text(page, encoding='utf-8')
        (self.folder / 'job.json').write_text(json.dumps({'pages': ['font.html'], 'testClicks': [{'eval': 'b.offsetWidth'}]}), encoding='utf-8')
        self.assertEqual(self.build(self.folder / 'job.json', check=True), 0)
        self.assertIn('b.offsetWidth => 212', self.said)
        found = {}
        for name, data in re.findall(r'@font-face{font-family:"([^"]+)"[^(]*\(data:font/woff;base64,([^)]+)', Deck(self.build(self.folder / 'font.html')).pages()[1]['html']):
            font = fonts.unpack(base64.b64decode(data))
            tables = {font[i:i + 4]: struct.unpack_from('>I', font, i + 8)[0] for i in range(12, 12 + 16 * font[5], 16)}
            found[name] = [struct.unpack_from('>H', font, tables[t] + n)[0] for t, n in ((b'OS/2', 2), (b'hmtx', 4))] + [b'tnum' in font]
        self.assertEqual(found, {'noto sans kr': [498, 276, False], 'pretendard': [1050, 514, True]})

    def test_a_font_no_browser_can_read(self):
        """The build says so and goes on. The emoji of a system stay with the system."""
        class Tool:
            def cut(self, face, text):
                if face['name'] == 'odd':
                    raise BrowserError('no font')
                return 'AAAA'
        asked, notes = [], []
        with mock.patch.object(fonts.Fonts, 'installed', lambda _, name: asked.append(name) or [{'name': name, 'weight': (400, 400), 'free': True, 'hangul': False}]):
            _, faces = fonts.Fonts(Tool()).embed('<style>p{font-family:Odd,Good,"Noto Color Emoji"}</style><p>x', notes)
        self.assertEqual((asked, [f['family'] for f in faces], notes), (['odd', 'good'], ['good'], ['font odd is not in the file, a browser cannot read it: no font']))

    def test_a_page_is_used_as_a_person_would(self):
        (self.folder / 'use.html').write_text('''<!DOCTYPE html><title>use</title><style>body{margin:0}#box{position:absolute;left:300px;top:100px;width:60px;height:60px;background:red}#far{display:block;margin-top:900px}</style>
<button id="b" onclick="this.textContent='clicked '+ ++n">b</button><input id="i"><div id="box"></div><button id="far" onclick="nothere()">far</button>
<script>var n=0,on,box=document.getElementById("box");box.onpointerdown=e=>{on=e.clientX;box.setPointerCapture(e.pointerId)};box.onpointermove=e=>{if(on)box.style.left=300+e.clientX-on+"px"};box.onpointerup=()=>on=0</script>''', encoding='utf-8')
        steps = [{'click': '#b'}, {'x': 20, 'y': 10}, {'eval': 'b.textContent'}, {'click': '#i'}, {'text': '\uae40\ud558\ub298'}, {'eval': 'i.value'}, {'x': 320, 'y': 120, 'to': [520, 120]}, {'eval': 'box.style.left'},
                 {'x': 640, 'y': 360, 'wheel': 150}, {'eval': 'scrollY'}, {'click': '#far'}]
        (self.folder / 'job.json').write_text(json.dumps({'pages': ['use.html'], 'testClicks': steps}), encoding='utf-8')
        self.assertEqual(self.build(self.folder / 'job.json', check=True, pictures=self.folder / 'shots'), 1)
        (self.folder / 'job.json').write_text(json.dumps({'pages': ['use.html'], 'testClicks': [{'click': '#nobody'}]}), encoding='utf-8')
        said = self.said
        self.assertEqual(self.build(self.folder / 'job.json', check=True), 1)
        self.assertIn('testClicks: nothing in the page is #nobody', self.said)
        self.said = said
        for text in ('step 3: b.textContent => "clicked 2"', 'i.value => "\uae40\ud558\ub298"', 'box.style.left => "500px"', 'scrollY => 150', 'script error: Uncaught ReferenceError: nothere is not defined'):
            self.assertIn(text, self.said)
        self.assertEqual({p.name for p in (self.folder / 'shots').iterdir()}, {'page-01.jpg', *(f'page-01-step{n}.jpg' for n in (1, 2, 4, 5, 7, 9, 11))})

    def test_a_deck_starts_in_the_look_of_a_reference(self):
        (self.folder / 'site.html').write_text('''<!DOCTYPE html><html lang="ko"><title>Site</title><style>body{margin:0;padding:60px;background:#0B1020;color:#E5E7EB;font:18px Inter}h1{font-size:64px}
.card{background:#161D33;border-radius:14px;padding:30px;margin:20px;width:300px;height:180px;float:left}button{background:#E11D48;color:#fff;border:0;border-radius:14px;padding:14px 30px;font-size:18px}</style>
<h1>A headline of the site</h1><button>Start now</button> <button>Read on</button><div class="card"><b>Some</b> words in a card</div><div class="card"><b>And</b> some more in another</div>''', encoding='utf-8')
        said, look, talk = io.StringIO(), self.folder / 'look', self.folder / 'talk'
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            self.assertEqual(style.main([str(self.folder / 'site.html'), '-o', str(look), '--name', 'brand']), 0, said.getvalue())
            self.assertEqual(new.main([str(talk), 'Why now', 'What we do', '--style', str(look)]), 0)
            self.assertEqual(new.main([str(self.folder / 'other'), 'review']), 0)
            self.assertEqual(new.main([str(self.folder / 'none'), '--style', 'no-such-theme']), 1)
            (self.folder / 'own').mkdir()
            (self.folder / 'own/job.json').write_text('["a.html"]', encoding='utf-8')
            self.assertEqual(new.main([str(self.folder / 'own'), 'kpi', '--no-nav']), 0)
            self.assertEqual(json.loads((self.folder / 'own/job.json').read_text(encoding='utf-8')), {'pages': ['a.html', 'pages/01-kpi.html']})
            shot = {1: 'data:image/png;base64,' + base64.b64encode(b'a picture').decode()}        # as PowerPoint for Windows gives them
            with mock.patch.object(style.web, 'pictures', return_value=shot):
                self.assertEqual(style.main([str(self.base('a', 'b')), '-o', str(self.folder / 'house')]), 0, said.getvalue())
        self.assertEqual((self.folder / 'house/ref_01.png').read_bytes(), b'a picture')
        values = json.loads((look / 'style.json').read_text(encoding='utf-8'))['values']
        self.assertEqual([values[k].upper() for k in ('bg', 'surface', 'ink', 'accent')], ['#0B1020', '#161D33', '#E5E7EB', '#E11D48'])
        self.assertEqual(sorted(p.name for p in look.iterdir()), ['design.md', 'preview.png', 'ref_01.png', 'style.json', 'theme-brand.css'])
        first = (talk / 'pages/01-blank.html').read_text(encoding='utf-8')
        self.assertIn('theme-brand.css', first)
        self.assertIn('Why now', first)
        self.assertTrue((talk / 'design/design.md').is_file())
        self.assertEqual([self.build(talk, check=True), self.build(self.folder / 'other', check=True)], [0, 0], self.said)
        self.assertEqual(len(Deck(self.build(talk)).pages()), 2)
        with contextlib.redirect_stdout(said):
            self.assertEqual(new.main([str(talk), 'Why now', 'What we do', 'What it costs']), 0)      # one more: the others stay
        self.assertEqual([Path(p['html']).name for p in pptm.read_job([str(talk)])['pages']], ['01-blank.html', '02-blank.html', '03-blank.html'])

    @unittest.skipUnless(sys.platform == 'win32', 'pptm.cmd is for Windows')
    def test_the_launcher(self):
        """With the Python of this computer, and as on a computer without one: then it brings its own."""
        page, system = self.pages('a b')[0], os.environ['SystemRoot'] + '\\System32'
        for more in {}, {'PATH': system, 'LOCALAPPDATA': str(self.folder / 'local')}:
            ran = subprocess.run([str(ROOT / 'scripts/pptm.cmd'), page], env={**os.environ, **more}, stdin=subprocess.DEVNULL, capture_output=True)
            self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
            self.assertEqual([package(self.folder / 'a b.pptm'), (self.folder / 'a b.pptm').unlink()], [[], None])
        self.assertTrue((self.folder / 'local/ppt-html/python/tools/python.exe').exists())

    def test_the_macros_are_what_their_sources_say(self):
        streams = vba.made()
        self.assertTrue(streams == vba.read(vba.PROJECT.read_bytes()), 'python3 dev/vba.py writes the project anew')
        self.assertTrue(streams == vba.read(vba.write(streams)))

    # ------------------------------------------------ ordinary shapes

    def test_a_page_as_shapes(self):
        out = self.build(ROOT / 'dev/shapes-page.html', way='shapes')
        self.addCleanup(out.unlink)
        deck = Deck(out)
        xml = self.slide(deck, 1)
        with ZipFile(out) as z:
            self.assertNotIn('ppt/vbaProject.bin', z.namelist())
            self.assertIn(b'presentationml.presentation.main+xml', z.read('[Content_Types].xml'))
        self.assertEqual(out.suffix, '.pptx')
        for what, piece in (('the ground of the page', r'<p:bg><p:bgPr><a:gradFill|<p:bg [^>]*><p:bgPr><a:gradFill'), ('gradient at 45 degrees', r'<a:lin ang="18900000" scaled="0"/>'), ('four different corners', '<a:custGeom>'),
                            ('a shadow', '<a:outerShdw '), ('a dashed line', 'prstDash val="dash"'), ('a circle', 'prst="ellipse"'), ('opacity', '<a:alpha val="60000"/>'), ('a table', 'gridSpan="2"'), ('cells over two rows', 'rowSpan="2"'),
                            ('small letters above', 'baseline="30000"'), ('below', 'baseline="-25000"'), ('underline', ' u="sng"'), ('struck out', 'strike="sngStrike"'), ('slanted', ' i="1"'), ('wide letters', r' spc="\d+"'),
                            ('letters in colours', r'<a:rPr[^>]*><a:gradFill'), ('a turned note', 'rot="20880000"'), ('the font, or what this computer has instead', '<a:ea typeface="(Noto Sans KR|Malgun Gothic|Apple SD Gothic Neo)"/>')):
            self.assertRegex(xml, piece, what)
        rel = [r for r in deck.rels(deck.slides[0]).childNodes if r.getAttribute('TargetMode') == 'External']
        self.assertEqual([r.getAttribute('Target') for r in rel], ['https://example.com/a?b=1&c=2'])
        self.assertEqual('needs these fonts on every computer' in self.said, bool(re.search('typeface="(Noto Sans KR|Apple)', xml)))      # Malgun Gothic: on every PC, and with Office on every Mac
        self.assertIn('1 table', self.said)
        text = deck.text(1)
        for piece in ('그라데이션 글자', '양쪽 맞춤 문단은', '저절로 줄이 바뀝니다', '번호 둘', '연남점', '7,210'):
            self.assertIn(piece, text)

    def test_a_drawing_as_shapes(self):
        """What it holds in HTML are words and boxes of the slide; the rest says how it looks in the words that every program knows."""
        (self.folder / 'draw.html').write_text('''<body style="margin:0"><svg width="0" height="0"><symbol id="i" viewBox="0 0 10 10"><path d="M0 0h10v10z" fill="currentColor"/></symbol></svg>
<svg id="a" width="400" height="200" viewBox="0 0 100 50" style="background:#00f"><rect width="20" height="20" style="fill:rgba(255,0,0,.25);transform:rotate(90deg);transform-origin:10px 10px"/><foreignObject x="30" width="60" height="20"><div style="font-size:5px">\uc548\ucabd \uae00</div></foreignObject>
<text x="5" y="45" style="paint-order:stroke;stroke:oklch(1 0 0);stroke-width:3px">out</text></svg><svg id="u" width="20" height="20" style="color:#0a0"><use href="#i"/></svg>''', encoding='utf-8')
        out = self.build(self.folder / 'draw.html', way='shapes')
        self.assertIn('\uc548\ucabd \uae00', Deck(out).text(1))
        with ZipFile(out) as z:
            first, icon = sorted((z.read(n).decode('utf-8') for n in z.namelist() if n.endswith('.svg')), key=len, reverse=True)
        for piece in ('fill:#ff0000;fill-opacity:0.25', 'transform="matrix(0 1 -1 0 20 0)"', 'stroke: rgb(255, 255, 255)'):
            self.assertIn(piece, first)
        self.assertEqual((first.count('<text'), 'foreignObject' in first, 'fill:#00aa00' in icon), (2, False, True))

    def test_what_is_cut_off_is_no_shape(self):
        """Words behind an edge, or after dots; an empty rest below the slide; the slides of a deck that wait below."""
        cut = 'overflow:hidden;width:200px;height:27px;white-space:nowrap;font:20px sans-serif'
        (self.folder / 'cut.html').write_text(f'''<!DOCTYPE html><div style="{cut};text-overflow:ellipsis">a name that is much too long for its place</div><div style="{cut}"><p style="margin:0;translate:-120px">gone before, then seen and gone again</p></div>
<div style="{cut};white-space:normal;height:auto;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2">two lines of a longer text, of which the third one is not there</div>
<table style="table-layout:fixed;width:200px;border-collapse:collapse"><td style="{cut};text-overflow:ellipsis;border:1px solid">a cell that is too long, too</table><div style="height:560px">end</div>''', encoding='utf-8')
        deck = Deck(self.build(self.folder / 'cut.html', way='shapes'))
        self.assertEqual(len(deck.slides), 1)
        self.assertRegex(deck.text(1), r'^a name that is .{3,12}\u2026 .{0,9}then seen .{4,16} two lines of a longer text, .{4,28}\u2026 a cell that is .{3,14}\u2026 end$')
        (self.folder / 'slides.html').write_text('''<!DOCTYPE html><style>section{position:absolute;inset:0;opacity:0;translate:0 30px}.on{opacity:1;translate:0}</style><section class="on"><h1>one</h1></section><section><h1>two</h1></section>
<script>const go=n=>document.querySelectorAll("section").forEach((e,i)=>e.classList.toggle("on",i===n));onkeydown=e=>go(+(e.key==="ArrowRight"))</script>''', encoding='utf-8')
        deck = Deck(self.build(self.folder / 'slides.html', way='shapes'))
        self.assertEqual([deck.text(n) for n in range(1, len(deck.slides) + 1)], ['one', 'two'])
        (self.folder / 'tall.html').write_text('<!DOCTYPE html><h1>top</h1><div style="height:700px"></div><p>below</p>', encoding='utf-8')
        self.assertEqual(len(Deck(self.build(self.folder / 'tall.html', way='shapes')).slides), 2)

    def test_shapes_beside_live_pages(self):
        self.pages('a')
        (self.folder / 'tall.html').write_text('<body style="margin:0">' + ''.join(f'<section style="height:720px;background:#{c}">{n}</section>' for n, c in enumerate(('fee2e2', 'dbeafe', 'dcfce7'), 1)), encoding='utf-8')
        (self.folder / 'list.json').write_text(json.dumps({'w': 1280, 'h': 720, 'bg': '#f8fafc', 'items': [{'t': 'auto', 'type': 92, 'x': 10, 'y': 10, 'w': 90, 'h': 90, 'fill': '#f59e0b'}, {'t': 'text', 'x': 10, 'y': 200, 'w': 300, 'h': 50, 's': '글\n둘', 'z': 30}]}), encoding='utf-8')
        (self.folder / 'job.json').write_text(json.dumps({'pages': [{'html': 'tall.html', 'as': 'shapes'}, 'a.html', 'list.json', {'html': 'cut.html', 'as': 'shapes'}]}), encoding='utf-8')
        (self.folder / 'cut.html').write_text('<body style="margin:0;overflow:hidden"><div style="height:1080px">cut</div>', encoding='utf-8')
        deck = Deck(self.build(self.folder / 'job.json'))
        self.assertEqual([len(deck.slides), sorted(deck.pages()), [deck.text(n) for n in (1, 2, 3, 5, 6)]], [6, [4], ['1', '2', '3', '글 둘', 'cut']])
        self.assertIn('on 3 slides', self.said)
        self.assertIn('prst="star5"', self.slide(deck, 5))
        for n, colour in ((1, 'FEE2E2'), (2, 'DBEAFE'), (5, 'F8FAFC')):
            self.assertIn(colour, self.slide(deck, n))
        only = Deck(self.build(self.folder / 'a.html', way='text'))
        self.assertEqual([only.text(1), only.pages(), only.linked(only.main, VBA)], ['a', {}, None])
        self.assertRegex(self.slide(only, 1), r'<p:bg[ >][\s\S]*(blipFill|solidFill)')

    # ------------------------------------------------ for browsers

    def test_the_slides_of_a_presentation_for_browsers(self):
        self.pages('a')
        base, shots = self.base('one', '{{html:a.html}}'), self.folder / 'shots'
        shots.mkdir()
        for n in (1, 2):
            (shots / f'Slide{n}.png').write_bytes(b'\x89PNG' + bytes([n]))
        deck = Deck(base)
        about = '<p:notes xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree><p:sp><p:nvSpPr><p:nvPr><p:ph type="body"/></p:nvPr></p:nvSpPr><p:txBody><a:p><a:r><a:t>what to say</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:notes>'
        deck.link(deck.slides[0], R + '/notesSlide', deck.put('ppt/notesSlides/notesSlide1.xml', about.encode(), 'application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml'))
        base = deck.save(self.folder / 'two.pptx')

        def slides(**more):
            text = self.build(base, web=True, **more).with_suffix('.html').read_text(encoding='utf-8')
            return json.JSONDecoder().raw_decode(text[text.index('{"size"'):])[0]['slides']
        found = slides(slides=shots)
        self.assertEqual([('image' in s, 'page' in s, s['notes']) for s in found], [(True, False, 'what to say'), (True, True, '')])
        self.assertIn('own 1', found[0]['text'])
        (shots / 'Slide1.png').rename(self.folder / 'Slide1.png')      # only the second: it stays the second
        self.assertEqual([(s['n'], 'image' in s) for s in slides(slides=shots)], [(2, True)])
        none = self.base('one', 'two', name='none.pptx')
        self.assertRaisesRegex(ValueError, 'no picture of slide 1. PowerPoint draws', self.build, none, web=True, slides=shots)
        self.assertFalse((self.folder / 'none.html').exists())
        (self.folder / 'Slide1.png').rename(shots / 'Slide1.png')
        self.assertEqual(self.build(none, web=True, slides=shots).name, 'none.html')
        if sys.platform != 'win32':     # there PowerPoint is asked for the slides
            self.assertEqual([s['n'] for s in slides()], [2])
            self.assertIn('for want of a page: slide 1.', self.said)


if __name__ == '__main__':
    unittest.main()
