"""Tests for scripts/upgrade_pptm.py: a deck from an earlier (Windows only) build gets the Mac copy and the
current Windows host. Run: python -B dev/test_upgrade_pptm.py"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import native_slides  # noqa: E402
import portable_pptm as build  # noqa: E402
import upgrade_pptm as upgrade  # noqa: E402

OLD_HEAD = '<script>window.oldHarness=1;</script>'


def windows_only(deck, out):
    """The deck as an earlier Windows build left it: the htmlArea is a plain picture again (no content block),
    and the pages carry an older harness."""
    with ZipFile(deck) as src, ZipFile(out, 'w', ZIP_DEFLATED) as dst:
        for item in src.infolist():
            name = item.filename
            data = src.read(item)
            if name.startswith('ppt/webextensions/'):
                continue
            if re.match(r'ppt/slides/slide\d+\.xml$', name):
                data = re.sub(rb'<mc:AlternateContent\b[\s\S]*?<mc:Fallback>([\s\S]*?)</mc:Fallback></mc:AlternateContent>',
                              rb'\1', data)
            elif re.match(r'ppt/slides/_rels/slide\d+\.xml\.rels$', name):
                data = re.sub(rb'<Relationship [^>]*webextension[^>]*/>', b'', data)
            elif name == '[Content_Types].xml':
                data = re.sub(rb'<Override [^>]*webextension[^>]*/>', b'', data)
            elif name == 'customXml/item1.xml':
                pages = ET.fromstring(data)
                head = re.escape(build.HEAD_OPEN) + r'[\s\S]*?' + re.escape(build.HEAD_CLOSE)
                for field in pages.iter('{urn:ppt-html:inline:v1}htmlm'):
                    field.text = re.sub(head, lambda m: build.HEAD_OPEN + OLD_HEAD + build.HEAD_CLOSE, field.text or '')
                data = ET.tostring(pages, encoding='utf-8', xml_declaration=True)
            elif name == 'ppt/vbaProject.bin':
                data = b'an older VBA project'
            dst.writestr(item, data)


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'cover.html').write_text('<!doctype html><title>Cover</title><p>cover', encoding='utf-8')
        (self.root / 'live.html').write_text('<!doctype html><title>Live</title><style>p{width:50vw}</style>'
                                             '<button onclick="pptHtml.next()">next</button><p>live</p>', encoding='utf-8')
        (self.root / 'frame.html').write_text('<!doctype html><title>Frame</title><p>frame', encoding='utf-8')
        self.deck = self.root / 'new.pptm'
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(self.deck),
                              '--no-check', '--static-slide', '1', str(self.root / 'cover.html'), str(self.root / 'live.html'),
                              str(self.root / 'frame.html')], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.old = self.root / 'old.pptm'
        windows_only(self.deck, self.old)

    def test_an_old_windows_deck_gets_the_mac_copy_and_the_current_host(self):
        with ZipFile(self.old) as deck:
            self.assertFalse(any(n.startswith('ppt/webextensions/') for n in deck.namelist()))
        out = self.root / 'up.pptm'
        notes = []
        self.assertEqual(upgrade.upgrade(self.old, out, notes=notes.append), 2)
        with ZipFile(out) as deck:
            self.assertIsNone(deck.testzip())
            self.assertEqual(deck.read('ppt/vbaProject.bin'), (ROOT / 'assets' / 'vbaProject.bin').read_bytes())
            data = deck.read('customXml/item1.xml').decode('utf-8')
            self.assertNotIn('oldHarness', data)
            self.assertIn('window.__ihErr=[]', data)
            slides = {n: deck.read(f'ppt/slides/slide{n}.xml').decode('utf-8') for n in (1, 2, 3)}
            self.assertNotIn('AlternateContent', slides[1])
            for n in (2, 3):
                self.assertEqual(slides[n].count('<mc:AlternateContent'), 1)
            webs = sorted(n for n in deck.namelist() if re.match(r'ppt/webextensions/webextension\d+\.xml$', n))
            self.assertEqual(len(webs), 2)
            docs = [json.loads(re.search(r'name="contentBlockHtml" value="([^"]*)"', deck.read(w).decode('utf-8'))[1]
                               .replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&'))
                    for w in webs]
        live = next(d for d in docs if '>live<' in d)
        self.assertIn(native_slides.FIT_MARK, live)
        self.assertIn('pptHtml={host:"native"', live)
        self.assertIn('p{width:640px}', live)
        self.assertNotIn(build.HEAD_OPEN, live)
        self.assertNotIn('window.__ihErr', live)
        self.assertEqual(notes, [])
        # Again: the blocks are updated in place, not wrapped twice.
        again = self.root / 'again.pptm'
        self.assertEqual(upgrade.upgrade(out, again, notes=notes.append), 2)
        with ZipFile(again) as deck:
            self.assertEqual(len([n for n in deck.namelist() if re.match(r'ppt/webextensions/webextension\d+\.xml$', n)]), 2)
            self.assertEqual(deck.read('ppt/slides/slide2.xml').decode('utf-8').count('<mc:AlternateContent'), 1)

    def test_no_mac_takes_the_blocks_out_and_they_can_go_in_again(self):
        def blocks(path):
            with ZipFile(path) as deck:
                self.assertIsNone(deck.testzip())
                text = b''.join(deck.read(n) for n in deck.namelist() if n.endswith(('.xml', '.rels')))
                return (len([n for n in deck.namelist() if n.startswith('ppt/webextensions/')]),
                        text.count(b'<mc:AlternateContent'), text.count(b'fa000000210'), deck.read('ppt/vbaProject.bin'))
        self.assertEqual(blocks(self.deck)[:2], (4, 2))
        # --keep-host: only the blocks go, the host in the deck stays as it is.
        kept = self.root / 'kept.pptm'
        windows_only(self.deck, kept)
        native_slides.add_native_slides(kept, kept, {2: '<p>live</p>', 3: '<p>frame</p>'})
        plain = self.root / 'windows.pptm'
        notes = []
        self.assertEqual(upgrade.upgrade(kept, plain, refresh_host=False, notes=notes.append, mac=False), 2)
        self.assertEqual(blocks(plain)[:3], (0, 0, 0))
        self.assertEqual(blocks(plain)[3], b'an older VBA project')
        self.assertEqual(notes, [])
        with ZipFile(plain) as deck, ZipFile(self.old) as old:
            # The same slides as a build for Windows alone: a plain picture that starts the host.
            for n in (1, 2, 3):
                self.assertEqual(deck.read(f'ppt/slides/slide{n}.xml'), old.read(f'ppt/slides/slide{n}.xml'))
                self.assertIn(b'name="htmlArea"', deck.read(f'ppt/slides/slide{n}.xml'))
        # With the current host (the default), from the command line, in place; a second run finds nothing.
        copy = self.root / 'copy.pptm'
        copy.write_bytes(self.deck.read_bytes())
        for line in (b'for Windows (2 content block(s) of an earlier version taken out)', b'for Windows'):
            run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'upgrade_pptm.py'), '--no-mac', '--in-place',
                                  str(copy)], capture_output=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue(run.stdout.rstrip().endswith(line), run.stdout)
            self.assertFalse((self.root / 'copy_Mac.pptm').exists())
            self.assertEqual(blocks(copy)[:3], (0, 0, 0))
            self.assertEqual(blocks(copy)[3], (ROOT / 'assets' / 'vbaProject.bin').read_bytes())
        # The deck for Windows alone is a deck the upgrade takes: the copy for a Mac goes in again.
        self.assertEqual(upgrade.upgrade(plain, self.root / 'both.pptm', notes=notes.append), 2)
        self.assertEqual(blocks(self.root / 'both.pptm')[:2], (4, 2))

    def test_harness_helpers_and_the_command_line(self):
        doc = '<head>' + build.XUA + build.HEAD_OPEN + 'x' + build.HEAD_CLOSE + '<p>a' + build.TAIL_OPEN + 'y' + build.TAIL_CLOSE
        self.assertEqual(upgrade.strip_harness(doc), '<head><p>a')
        head, tail = upgrade.harness('modern')
        self.assertIn(build.HEAD_OPEN + head + build.HEAD_CLOSE, upgrade.swap_harness(doc, 'modern'))
        self.assertIn(build.TAIL_OPEN + tail + build.TAIL_CLOSE, upgrade.swap_harness(doc, 'modern'))
        copy = self.root / 'copy.pptm'
        copy.write_bytes(self.old.read_bytes())
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'upgrade_pptm.py'), '--in-place', str(copy)],
                             capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        # The deck is the file for Windows; the one for the Mac is written next to it.
        mac = self.root / 'copy_Mac.pptm'
        self.assertIn(b'copy_Mac.pptm: for PowerPoint for Mac, 2 page(s)', run.stdout)

        def parts(path):
            with ZipFile(path) as deck:
                self.assertIsNone(deck.testzip())
                return len([n for n in deck.namelist() if re.match(r'ppt/webextensions/webextension\d+\.xml$', n)])
        self.assertEqual((parts(copy), parts(mac)), (0, 2))
        # A file for the Mac stays one; --one-file puts both into one file.
        for option, deck in (([], mac), (['--one-file'], copy)):
            run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'upgrade_pptm.py'), *option, '--in-place',
                                  str(deck)], capture_output=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn(b'2 page(s) for PowerPoint for Mac, and the Windows host', run.stdout)
            self.assertEqual(parts(deck), 2)
        self.assertFalse((self.root / 'copy_Mac_Mac.pptm').exists())
        not_ours = self.root / 'plain.pptm'
        with ZipFile(not_ours, 'w') as deck:
            deck.writestr('ppt/presentation.xml', '<p/>')
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'upgrade_pptm.py'), '-o', str(self.root / 'x.pptm'),
                              str(not_ours)], capture_output=True, check=False)
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'not a deck made by ppt-html', run.stderr)


class InPlaceTests(unittest.TestCase):
    """--in-place and decks with large parts. The deck is built with a ready picture (no browser)."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'decks'
        self.root.mkdir()
        work = Path(self.temp.name)
        (work / 'live.html').write_text('<!doctype html><title>Live</title><p>live</p>', encoding='utf-8')
        (work / 'p.png').write_bytes(build.TRANSPARENT)
        run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'portable_pptm.py'), '--one-file', '-o', str(work / 'new.pptm'),
                              '--no-check', '--preview', str(work / 'p.png'), str(work / 'live.html')],
                             capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.deck = self.root / '발표 자료.pptm'
        windows_only(work / 'new.pptm', self.deck)

    def blocks(self):
        with ZipFile(self.deck) as deck:
            self.assertIsNone(deck.testzip())
            return len([n for n in deck.namelist() if re.match(r'ppt/webextensions/webextension\d+\.xml$', n)])

    def test_in_place_puts_the_new_file_in_one_step(self):
        # On Windows the deck used to be copied over (shutil.move cannot rename onto a file there): a run cut off
        # in the middle of that copy left half a deck. Here every move or copy onto a file is cut off like that;
        # the new file has to arrive by os.replace alone.
        code = ('import shutil, sys\n'
                'def cut(src, dst, *args, **kwargs):\n'
                '    open(dst, "wb").close()\n'
                '    raise OSError("cut off while copying")\n'
                'shutil.move = shutil.copy = shutil.copy2 = shutil.copyfile = cut\n'
                'sys.path.insert(0, sys.argv[1])\n'
                'import upgrade_pptm\n'
                'sys.argv = ["upgrade_pptm.py", "--in-place", sys.argv[2]]\n'
                'upgrade_pptm.main()\n')
        run = subprocess.run([sys.executable, '-B', '-c', code, str(ROOT / 'scripts'), str(self.deck)],
                             capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b'for PowerPoint for Mac, 1 page(s)', run.stdout)
        self.assertEqual(self.blocks(), 0)
        # Nothing else is left next to the deck (no work folder, no temporary file) but the file for the Mac.
        mac = self.deck.with_name(self.deck.stem + '_Mac.pptm')
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), sorted([self.deck.name, mac.name]))
        self.deck = mac
        self.assertEqual(self.blocks(), 1)

    @unittest.skipUnless(os.name == 'nt', 'only Windows keeps an open file from being replaced')
    def test_a_deck_held_open_is_left_whole_and_the_message_says_why(self):
        original = self.deck.read_bytes()
        with open(self.deck, 'rb'):     # no delete sharing, as a program holds its document
            run = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'upgrade_pptm.py'), '--in-place',
                                  str(self.deck)], capture_output=True, check=False)
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'open in PowerPoint', run.stderr)
        self.assertNotIn(b'Traceback', run.stderr)
        self.assertEqual(self.deck.read_bytes(), original)
        self.assertEqual([p.name for p in self.root.iterdir()], [self.deck.name])

    def test_parts_that_do_not_change_are_not_read_whole(self):
        # A deck can carry a video of hundreds of megabytes: such a part is passed on in pieces.
        media = bytes(range(256)) * 4096
        with ZipFile(self.deck, 'a') as deck:
            deck.writestr('ppt/media/media1.mp4', media)
        read, whole = ZipFile.read, []

        def spy(archive, name, *args, **kwargs):
            whole.append(getattr(name, 'filename', name))
            return read(archive, name, *args, **kwargs)
        out = self.root / 'up.pptm'
        with patch.object(ZipFile, 'read', spy):
            self.assertEqual(upgrade.upgrade(self.deck, out, notes=lambda note: None), 1)
        self.assertIn('ppt/presentation.xml', whole)
        self.assertNotIn('ppt/media/media1.mp4', whole)
        with ZipFile(out) as deck:
            self.assertIsNone(deck.testzip())
            self.assertEqual(deck.read('ppt/media/media1.mp4'), media)
            self.assertEqual(deck.read('ppt/vbaProject.bin'), (ROOT / 'assets' / 'vbaProject.bin').read_bytes())


if __name__ == '__main__':
    unittest.main()
