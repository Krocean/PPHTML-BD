"""Bring a .pptm made by an earlier ppt-html up to date: one file for Windows, one for Mac. Python 3.9+.

    python3 scripts/upgrade_pptm.py old.pptm -o new.pptm
    python3 scripts/upgrade_pptm.py --in-place deck1.pptm deck2.pptm ...

The decks keep their slides, their pages and their saved state.
- The output (new.pptm) is the file for Windows. The Windows host (VBA, assets/vbaProject.bin) and the engines'
  harness inside each page are the current ones, and every htmlArea is a plain picture that the host brings to
  life. Content blocks of an earlier version are taken out: PowerPoint for Windows takes them for an add-in, and
  one without Microsoft 365 interactive content says that it cannot start it where the page should be.
- new_Mac.pptm, next to it, is the file for PowerPoint for Mac: every page is an interactive content block on the
  same htmlArea (see native_slides.py), with the pptHtml shim and the 1280x720 fit stage. A page with an iframe
  stays a picture there (PowerPoint for Mac replaces such a block with an error line).
A deck whose name ends in _Mac is a file for the Mac and stays one: its blocks and its host are brought up to
date, and no second file is written.

    --no-mac     only the file for Windows
    --one-file   both in one file, as versions 3.2 to 3.6 made it: live on both, with the message above on some PCs
"""

import argparse
import posixpath
import re
import shutil
import sys
import tempfile
from pathlib import Path
from xml.dom import minidom
from xml.parsers.expat import ExpatError
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

from native_slides import (MAC_SUFFIX, add_native_slides, add_shim, fit_stage, keep_permissions, mac_path,
                           remove_native_slides, safe_output)
from portable_pptm import (ASSETS, HEAD_CLOSE, HEAD_OPEN, HOST_NS, TAIL_CLOSE, TAIL_OPEN, XUA, replace_hint,
                           vba_sources_hash)

PR = 'http://schemas.openxmlformats.org/package/2006/relationships'
VBA_REL = 'http://schemas.microsoft.com/office/2006/relationships/vbaProject'
_HEAD = re.compile(re.escape(HEAD_OPEN) + r'[\s\S]*?' + re.escape(HEAD_CLOSE))
_TAIL = re.compile(re.escape(TAIL_OPEN) + r'[\s\S]*?' + re.escape(TAIL_CLOSE))
# The engines' harness (scripts/lib/modern.ps1 and pages.ps1): modern = Edge WebView2, classic = IE11.
HARNESS = {'modern': ('harness-head-wv.txt', 'harness-tail-wv.txt'), 'classic': ('harness-head.txt', 'harness-tail-ppt.txt')}


class NothingForMac(ValueError):
    """No page of the deck can be a content block (every page has an iframe, or no page has a document)."""


def harness(kind):
    head, tail = HARNESS[kind]
    return ((ASSETS / head).read_text(encoding='utf-8').strip(), (ASSETS / tail).read_text(encoding='utf-8').strip())


def strip_harness(doc):
    """The page as written: the harness blocks of the Windows engines (and the meta that goes with them) removed,
    as HtmlPrep.StripHarness does."""
    doc = doc.replace(XUA + HEAD_OPEN, HEAD_OPEN)
    return _TAIL.sub('', _HEAD.sub('', doc))


def swap_harness(doc, kind):
    """The page with the current harness of its engine (HtmlPrep.SwapHarness)."""
    head, tail = harness(kind)
    doc = _HEAD.sub(lambda m: HEAD_OPEN + head + HEAD_CLOSE, doc)
    return _TAIL.sub(lambda m: TAIL_OPEN + tail + TAIL_CLOSE, doc)


def _text(node):
    return ''.join(c.data for c in node.childNodes if c.nodeType in (c.TEXT_NODE, c.CDATA_SECTION_NODE))


def _set_text(node, value):
    while node.firstChild:
        node.removeChild(node.firstChild)
    node.appendChild(node.ownerDocument.createTextNode(value))


def read_deck(archive):
    """(custom XML part name, its DOM, pages [{w, h, modern, classic, nodes}], {slide number: page number})."""
    part, dom = None, None
    for name in archive.namelist():
        if re.match(r'customXml/item\d+\.xml$', name):
            raw = archive.read(name)
            if HOST_NS.encode() in raw:
                part, dom = name, minidom.parseString(raw)
    if dom is None:
        raise ValueError('this is not a deck made by ppt-html (no page data, urn:ppt-html:inline:v1)')
    pages = []
    for page in dom.documentElement.getElementsByTagNameNS(HOST_NS, 'page'):
        field = {n.localName: n for n in page.childNodes if n.nodeType == n.ELEMENT_NODE}
        pages.append({'w': int(_text(field['w']) or 1280), 'h': int(_text(field['h']) or 720),
                      'modern': _text(field['htmlm']) if 'htmlm' in field else '',
                      'classic': _text(field['html']) if 'html' in field else '', 'nodes': field})
    order = {}
    for name in archive.namelist():
        m = re.match(r'ppt/slides/_rels/slide(\d+)\.xml\.rels$', name)
        if not m:
            continue
        for target in re.findall(r'Target="(\.\./tags/tag\d+\.xml)"', archive.read(name).decode('utf-8')):
            tag = archive.read(posixpath.normpath(posixpath.join('ppt/slides', target))).decode('utf-8')
            found = re.search(r'name="HTMLPAGE" val="(\d+)"', tag, re.I)
            if found:
                order[int(m[1])] = int(found[1])
    return part, dom, pages, order


def slide_numbers(archive):
    """{slide part file number: position in the show}: slideN.xml is not always the Nth slide."""
    pres = archive.read('ppt/presentation.xml').decode('utf-8')
    rels = archive.read('ppt/_rels/presentation.xml.rels').decode('utf-8')
    targets = dict(re.findall(r'Id="([^"]+)"[^>]*Target="slides/slide(\d+)\.xml"', rels))
    targets.update({rid: n for n, rid in re.findall(r'Target="slides/slide(\d+)\.xml"[^>]*Id="([^"]+)"', rels)})
    ids = re.findall(r'<p:sldId\b[^>]*r:id="([^"]+)"', pres)
    return {int(targets[rid]): i for i, rid in enumerate(ids, 1) if rid in targets}


def upgrade(source, output, refresh_host=True, notes=print, mac=True):
    """One file. With mac every page is also a content block (the file for PowerPoint for Mac), without it none is
    (the file for Windows). Returns the number of pages that are (mac) or were (not mac) content blocks."""
    source, output = Path(source), Path(output)
    with ZipFile(source) as archive:
        part, dom, pages, order = read_deck(archive)
        position = slide_numbers(archive)
        changes = {}
        if refresh_host:
            if vba_sources_hash() != (ASSETS / 'vbaProject.sources.txt').read_text().split()[-1]:
                raise ValueError('assets/vbaProject.bin is older than scripts/vba: run dev/make-vba-asset.ps1 on Windows')
            rels = minidom.parseString(archive.read('ppt/_rels/presentation.xml.rels'))
            vba = [r.getAttribute('Target') for r in rels.getElementsByTagNameNS(PR, 'Relationship')
                   if r.getAttribute('Type') == VBA_REL]
            if not vba:
                raise ValueError('the deck has no Windows host (VBA project)')
            changes[posixpath.normpath(posixpath.join('ppt', vba[0]))] = (ASSETS / 'vbaProject.bin').read_bytes()
            for page in pages:
                for kind, field in (('modern', 'htmlm'), ('classic', 'html')):
                    if page[kind] and field in page['nodes']:
                        page[kind] = swap_harness(page[kind], kind)
                        _set_text(page['nodes'][field], page[kind])
            changes[part] = dom.toxml(encoding='utf-8')
        deck = re.sub(r'\W', '', source.stem)[:12] or 'deck'
        rows = []
        for slide_file, number in sorted(order.items(), key=lambda kv: position.get(kv[0], kv[0])) if mac else ():
            if not 1 <= number <= len(pages):
                continue
            page = pages[number - 1]
            doc = strip_harness(page['modern'] or page['classic'])
            show = position.get(slide_file, slide_file)
            if not doc.strip():
                notes(f'Slide {show}: the page has no document; on a Mac this slide shows its picture')
                continue
            if re.search(r'<i?frame\b', doc, re.I):
                notes(f'Slide {show}: the page has an iframe; on a Mac this slide shows its picture')
                continue
            if not page['modern']:
                notes(f'Slide {show}: only the IE11 copy of the page is in the deck; the Mac copy is made from it')
            doc = fit_stage(add_shim(doc, f'{deck}:{show}'), page['w'], page['h'])
            rows.append({'slide': show, 'html': doc})
    if mac and not rows:
        raise NothingForMac('no page could be added for PowerPoint for Mac')
    with tempfile.TemporaryDirectory(prefix='pphtml-upgrade-') as temp:
        staged = Path(temp) / ('staged' + source.suffix)
        with ZipFile(source) as src, ZipFile(staged, 'w', ZIP_DEFLATED) as out:
            out.comment = src.comment
            for item in src.infolist():
                if item.filename in changes:
                    out.writestr(item, changes.pop(item.filename))
                else:
                    # In pieces, not whole in memory: a deck can carry a video of hundreds of megabytes.
                    with src.open(item) as old, out.open(item, 'w') as new:
                        shutil.copyfileobj(old, new)
        if not mac:
            count = remove_native_slides(staged, output)
        else:
            add_native_slides(staged, output, rows)
            count = len(rows)
    keep_permissions(output)
    return count


def main():
    safe_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('decks', type=Path, nargs='+', help='.pptm made by ppt-html')
    parser.add_argument('-o', '--out', type=Path,
                        help=f'output .pptm for Windows (one input deck); the file for Mac is OUT{MAC_SUFFIX}.pptm')
    parser.add_argument('--in-place', action='store_true',
                        help='replace each input deck (written via a temporary file); the file for Mac goes next to it')
    parser.add_argument('--keep-host', action='store_true', help="leave the deck's VBA project and page harness as they are")
    parser.add_argument('--no-mac', action='store_true', help='do not write the file for PowerPoint for Mac')
    parser.add_argument('--one-file', action='store_true',
                        help='one file for Windows and Mac. A PowerPoint for Windows without Microsoft 365 interactive '
                             'content shows a message about an add-in over its pages')
    args = parser.parse_args()
    if args.no_mac and args.one_file:
        parser.error('--no-mac and --one-file exclude each other')
    if bool(args.out) == args.in_place or (args.out and len(args.decks) != 1):
        parser.error('give -o OUT for one deck, or --in-place')
    failed = 0
    for deck in args.decks:
        try:
            if deck.suffix.lower() != '.pptm':
                raise ValueError('a .pptm is expected')
            # In place: the new file is written next to the deck and takes its place in one step (os.replace in
            # add_native_slides). A run that is cut off, or a deck that is open in PowerPoint, leaves the old file
            # whole; copying over it (what shutil.move does on Windows) could leave half a file.
            target = deck if args.in_place else args.out
            notes = lambda s: print(f'{deck.name}: {s}', file=sys.stderr)
            if args.one_file or (target.stem.endswith(MAC_SUFFIX) and not args.no_mac):
                count = upgrade(deck, target, not args.keep_host, notes)
                print(f'{target.resolve()}: {count} page(s) for PowerPoint for Mac, and the Windows host')
                continue
            taken = upgrade(deck, target, not args.keep_host, notes, mac=False)
            print(f'{target.resolve()}: for Windows'
                  + (f' ({taken} content block(s) of an earlier version taken out)' if taken else ''))
            if args.no_mac:
                continue
            # Made from the new file, which has every page: in place, the deck it came from is gone by now.
            mac = mac_path(target)
            try:
                count = upgrade(target, mac, False, notes)
            except NothingForMac as none:
                notes(f'{none}; no file for the Mac was written')
                continue
            print(f'{mac.resolve()}: for PowerPoint for Mac, {count} page(s)')
        except (OSError, ValueError, BadZipFile, KeyError, ExpatError) as error:
            failed += 1
            print(f'{deck}: {error}{replace_hint(error)}', file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
