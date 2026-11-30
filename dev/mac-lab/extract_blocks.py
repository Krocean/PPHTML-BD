"""Write the HTML of every interactive content block in a .pptm to slide-N.html files.

python -B dev/mac-lab/extract_blocks.py deck.pptm out_folder
"""
import json
from pathlib import Path
import posixpath
import sys
from xml.dom import minidom
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import native_slides as native


def blocks(deck):
    found = {}
    with ZipFile(deck) as archive:
        for n, part in enumerate(native._slide_parts(archive), 1):
            rels = minidom.parseString(archive.read(native._rels_path(part))).documentElement
            for rel in native._children(rels, native.PR, 'Relationship'):
                if rel.getAttribute('Type') != native.WEB_REL:
                    continue
                web = minidom.parseString(archive.read(native._target(part, rel))).documentElement
                for prop in web.getElementsByTagNameNS(native.WE, 'property'):
                    if prop.getAttribute('name') == 'contentBlockHtml':
                        found[n] = json.loads(prop.getAttribute('value'))
    return found


def main():
    deck, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for n, html in blocks(deck).items():
        (out / f'slide-{n}.html').write_text(html, encoding='utf-8')
        print(f'slide {n}: {len(html.encode()) / 1024:.0f} KB')


if __name__ == '__main__':
    main()
