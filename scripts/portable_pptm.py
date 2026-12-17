"""Build a shareable interactive PowerPoint from local HTML using Python 3.9+."""

import argparse
import base64
import contextlib
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import unicodedata
import uuid
import zlib
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

import font_pack
from native_slides import (MAC_SUFFIX, add_native_slides, add_shim, fit_stage, insert_early, keep_permissions, mac_path,
                           safe_output)
import page_prep


ASSETS = Path(__file__).resolve().parents[1] / 'assets'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
for prefix, uri in [('p', P), ('a', A), ('r', R), ('ds', 'http://schemas.openxmlformats.org/officeDocument/2006/customXml')]:
    ET.register_namespace(prefix, uri)

PNG = b'\x89PNG\r\n\x1a\n'
# Characters XML 1.0 does not allow: a title with one would make PowerPoint repair the file.
NOT_XML = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]')
FRAME_TEXT = ('PowerPoint for Mac replaces a slide whose page has an iframe with "Simulated crash due to iframe '
              'addition."; put that content in the page itself')
# A transparent pixel lets a readable native PowerPoint text box below it show through.
TRANSPARENT = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNgYAAAAAMA'
    'ASsJTYQAAAAASUVORK5CYII=')


# ---------------------------------------------------------------- the Windows host
# A deck made here also carries what the Windows builder (scripts/html2ppt.ps1) puts in its decks, so that
# PowerPoint for Windows shows every page live with the same host (scripts/vba, Edge WebView2), also where it
# has no interactive content blocks: the VBA project, the ribbon hook that starts it, the pages in a custom XML
# part (urn:ppt-html:inline:v1), the deck tag InlineHtml and a slide tag HtmlPage per page. PowerPoint for Mac
# runs the content blocks of the second file (OUT_Mac.pptm); the host code stays idle there (it is compiled for
# Windows only).
VBA_SOURCES = ('modInline.bas', 'modWv2.bas', 'modShapes.bas', 'clsAppEvents.cls', 'clsDomBridge.cls', 'frmInline.frm')
HOST_NS = 'urn:ppt-html:inline:v1'
HEAD_OPEN, HEAD_CLOSE, TAIL_OPEN, TAIL_CLOSE = '<!--ih:head-->', '<!--/ih:head-->', '<!--ih:tail-->', '<!--/ih:tail-->'
XUA = '<meta http-equiv="X-UA-Compatible" content="IE=edge"><meta charset="utf-8">'
MACRO = 'ppaction://macro?name=InlineHtml_Activate'


def vba_sources_hash(folder=None):
    """Digest of the host's VBA sources, as dev/make-vba-asset.ps1 records it next to assets/vbaProject.bin."""
    folder = folder or Path(__file__).resolve().parent / 'vba'
    digest = hashlib.sha256()
    for name in VBA_SOURCES:
        text = (folder / name).read_bytes().decode('utf-8').replace('\r\n', '\n')
        digest.update(f'{name}\n{text}'.encode('utf-8'))
    return digest.hexdigest()


def _markup(doc):
    """The document with comments and the text of scripts and style sheets blanked out (same length)."""
    def blank(m):
        return ' ' * len(m[0]) if m[1] is None else m[1] + ' ' * (len(m[0]) - len(m[1]))
    # The text of a script or style sheet is taken a run without "<" at a time: an embedded font is megabytes long.
    return re.sub(r'<!--[\s\S]*?(?:-->|$)|(<(script|style)\b[^>]*>)[^<]*(?:<(?!/\2\s*>)[^<]*)*', blank, doc, flags=re.I)


def windows_page(doc, deck):
    """The page for the Windows host's modern engine, as HtmlPrep.FinishModern makes it: html, head and body
    made explicit, the engine's harness at both ends, the deck list for the slide picker after the head part."""
    head = (ASSETS / 'harness-head-wv.txt').read_text(encoding='utf-8').strip()
    tail = (ASSETS / 'harness-tail-wv.txt').read_text(encoding='utf-8').strip()
    doc = re.sub(r'^﻿?\s*<!doctype\b[^>]*>', '', doc.strip(), flags=re.I).strip()
    found = {tag: re.search(rf'<{tag}\b', _markup(doc), re.I) for tag in ('html', 'head', 'body')}
    if not any(found.values()):
        doc = '<html>\n<head>\n</head>\n<body>\n' + doc + '\n</body>\n</html>'
    else:
        if not found['html']:
            doc = '<html>\n' + doc + '\n</html>'
        if not found['head']:
            at = re.search(r'<html\b[^>]*>', _markup(doc), re.I).end()
            doc = doc[:at] + '\n<head>\n</head>' + doc[at:]
        if not found['body']:
            at = re.search(r'</head\s*>', _markup(doc), re.I).end()
            doc = doc[:at] + '\n<body>' + doc[at:]
            at = list(re.finditer(r'</html\s*>', _markup(doc), re.I))[-1].start()
            doc = doc[:at] + '</body>\n' + doc[at:]
    at = re.search(r'<head\b[^>]*>', _markup(doc), re.I).end()
    manifest = json.dumps(deck, ensure_ascii=False).replace('</', '<\\/')
    doc = doc[:at] + XUA + HEAD_OPEN + head + HEAD_CLOSE + '<script>window.__ihDeck=' + manifest + ';</script>' + doc[at:]
    ends = list(re.finditer(r'</body\s*>', _markup(doc), re.I))
    block = TAIL_OPEN + tail + TAIL_CLOSE
    doc = doc[:ends[-1].start()] + block + doc[ends[-1].start():] if ends else doc + block
    return '<!DOCTYPE html>\n' + doc + '\n'


def corner_color(png):
    """OLE colour (0xBBGGRR) of the top-left pixel of an 8-bit RGB(A) PNG: the page background the host paints
    before the page has drawn itself. White when the picture cannot be read."""
    try:
        pos, idat, header = 8, [], None
        while pos + 8 <= len(png):
            size, kind = struct.unpack('>I4s', png[pos:pos + 8])
            data = png[pos + 8:pos + 8 + size]
            if kind == b'IHDR':
                header = struct.unpack('>IIBB', data[:10])
            elif kind == b'IDAT':
                idat.append(data)
            elif kind == b'IEND':
                break
            pos += 12 + size
        if not header or header[2] != 8 or header[3] not in (2, 6):
            return 0xFFFFFF
        # The first pixel of the first row is stored as it is under every PNG filter.
        row = zlib.decompressobj().decompress(b''.join(idat), 4)
        return row[1] | row[2] << 8 | row[3] << 16
    except (struct.error, zlib.error, IndexError):
        return 0xFFFFFF


def host_data(pages):
    """The custom XML part of the Windows host. pages: (OLE background colour, modern-engine document) in page order."""
    # generator: where the deck came from, as in a Windows build (readers only look at the <page> children)
    root = ET.Element('inlineHtml', xmlns=HOST_NS, generator='PPHTML-BD https://github.com/Krocean/PPHTML-BD')
    for bg, doc in pages:
        page = ET.SubElement(root, 'page')
        for name, value in (('bg', str(bg)), ('w', '1280'), ('h', '720'), ('settle', '1500'), ('html', ''),
                            ('htmlm', NOT_XML.sub('�', doc))):
            ET.SubElement(page, name).text = value
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)


def replace_hint(error):
    """Added to the system's message when the finished file could not be put in place of an existing one: Windows
    does not replace a file that a program holds open, and says only "Access is denied"."""
    if os.name == 'nt' and isinstance(error, PermissionError) and getattr(error, 'filename2', None):
        return ' (is the presentation open in PowerPoint? Close it there and run again)'
    return ''


class PageReader(HTMLParser):
    """A page file: the one document made of it and its local files (scripts/page_prep.py, the same preparation
    as the Windows builder's), and its words for the slide (title, first heading, body text).

    A file the page links that is not there, or an address of the internet where a file is needed, is a
    ValueError: a content block has neither a folder nor a network."""

    def __init__(self, path):
        super().__init__(convert_charrefs=False)
        self.path = path
        self.source, encoding = page_prep.read_page(str(path))
        self.prep = page_prep.begin(self.source, os.path.dirname(os.path.abspath(str(path))), True, 0, encoding)
        wrong = []
        if self.prep.missing:
            wrong.append('missing resource ' + ', '.join(self.prep.missing))
        if self.prep.external:
            wrong.append('use a relative local file or a data URL for ' + ', '.join(self.prep.external))
        if wrong:
            raise ValueError(f'{path.name}: ' + '; '.join(wrong))
        self.context = ''
        self.headline = []
        self.title = []
        self.body_text = []
        self.feed(self.source)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script', 'title', 'h1'):
            self.context = tag

    def handle_startendtag(self, tag, attrs):
        # "<script src=a.js/>" is an ordinary start tag in HTML: its text runs to </script>.
        self.handle_starttag(tag, attrs)
        if tag == 'script':
            self.set_cdata_mode(tag)
        else:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.context == tag:
            self.context = ''

    def handle_data(self, data):
        if self.context == 'title':
            self.title.append(data)
        elif self.context == 'h1':
            self.headline.append(data)
        elif self.context not in ('script', 'style') and data.strip():
            self.body_text.append(data.strip())

    def handle_entityref(self, name):
        if self.context in ('title', 'h1'):
            self.handle_data(html.unescape('&' + name + ';'))

    def handle_charref(self, name):
        self.handle_entityref('#' + name)

    def document(self):
        """The page with its files inside, as page_prep.begin leaves it (no doctype, no harness)."""
        return self.prep.doc


@contextlib.contextmanager
def work_folder():
    """A temporary folder for one build. A headless browser's helper processes can hold a profile file for a
    moment after it quits (Windows, WinError 32 on a busy PC): the deck is written by then, so a folder that
    cannot be removed is left behind instead of failing the build (Python 3.9 has no ignore_cleanup_errors)."""
    temp = tempfile.mkdtemp(prefix='pphtml-')
    try:
        yield temp
    finally:
        shutil.rmtree(temp, ignore_errors=True)


def chrome_path():
    candidates = [
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
        Path(os.environ.get('PROGRAMFILES(X86)', '')) / 'Microsoft/Edge/Application/msedge.exe',
        Path(os.environ.get('PROGRAMFILES', '')) / 'Google/Chrome/Application/chrome.exe',
        shutil.which('chromium'), shutil.which('google-chrome'), shutil.which('chromium-browser'),
    ]
    return next((str(p) for p in candidates if p and Path(p).is_file()), None)


def run_browser(args, output=False):
    """Run one headless browser. Returns its standard output when output is
    true, b'' otherwise, or None when it could not start or ran out of time."""
    try:
        # Browser helpers inherit stderr. A regular log file stays locked on
        # Windows if a helper outlives the process that wrote the screenshot.
        with subprocess.Popen(args, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE if output else subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, start_new_session=os.name != 'nt') as process:
            try:
                if output:
                    return process.communicate(timeout=60)[0]
                process.wait(timeout=60)
                return b''
            except subprocess.TimeoutExpired:
                try:
                    if os.name == 'nt':
                        subprocess.run(['taskkill.exe', '/PID', str(process.pid), '/T', '/F'],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
                                       creationflags=subprocess.CREATE_NO_WINDOW, check=False)
                    else:
                        os.killpg(process.pid, signal.SIGKILL)
                except (OSError, subprocess.TimeoutExpired):
                    pass
                finally:
                    process.kill()
                return None
    except OSError:
        return None


def browser_args(browser, folder, *extra):
    # The 1280 x 720 CSS viewport of every page (see slide_content).
    return [browser, '--headless=new', '--disable-gpu', '--disable-extensions', '--disable-background-networking',
            '--no-first-run', '--hide-scrollbars', '--window-size=1280,720', '--virtual-time-budget=1800',
            '--timeout=15000', '--user-data-dir=' + str(folder / 'browser'), *extra]


def capture(browser, document, folder):
    # A Chromium profile belongs to one running browser. Isolate every page
    # even when the caller requests multiple captures in the same directory.
    folder = Path(tempfile.mkdtemp(prefix='capture-', dir=folder))
    page = folder / 'preview.html'
    out = folder / 'preview.png'
    # With a byte order mark: a prepared page names no encoding (in the deck it is text, not bytes).
    page.write_text(document, encoding='utf-8-sig')
    # Keep the authored CSS viewport. Chromium paints text and vectors at
    # three device pixels per CSS pixel for a 3840 x 2160 poster.
    run_browser(browser_args(browser, folder, '--force-device-scale-factor=3',
                             '--screenshot=' + str(out), page.as_uri()))
    if out.is_file():
        image = out.read_bytes()
        if image.startswith(PNG) and image.endswith(b'\x00\x00\x00\x00IEND\xaeB\x60\x82'):
            return image
    return None


# Runs first in the checked copy of a page. A content block has no files and no
# network beside the page, so a request at run time is reported like an error.
# It stands before the table of files that are inside the page (assets/harness-files.txt),
# so a request that the table answers reaches it as a data: address and is not reported.
CHECK = ('<script>/* ppt-html check */(function(){var r=[],d=document.documentElement;function put(k,v){'
         'r.push(k+": "+String(v).slice(0,240));try{d.setAttribute("data-pphtml-check",JSON.stringify(r));}'
         'catch(e){}}function remote(u){return !/^(data|blob|about|javascript):/i.test(String(u));}'
         'window.addEventListener("error",function(e){var t=e.target;if(t&&t!==window&&t.tagName){'
         'put("load","<"+t.tagName.toLowerCase()+"> "+(t.src||t.href||"(inline module import?)"));return;}'
         'put("error",(e.message||"script error")+(e.lineno?" (line "+e.lineno+")":""));},true);'
         'window.addEventListener("unhandledrejection",function(e){var x=e.reason;'
         'put("error","promise: "+(x&&x.message?x.message:x));});var f=window.fetch;if(f){window.fetch=function(u){'
         'var s=u&&u.url?u.url:u;if(remote(s)){put("fetch",s);}return f.apply(this,arguments);};}'
         'var o=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(m,u){if(remote(u)){'
         'put("fetch",u);}return o.apply(this,arguments);};window.addEventListener("load",function(){'
         'setTimeout(function(){if(document.querySelector("iframe,frame")){put("frame","a script adds one");}'
         'd.setAttribute("data-pphtml-ready","1");},0);});})();</script>')
CHECK_TEXT = {
    'error': 'script error',
    'load': 'could not load',
    'fetch': 'requests a file or network address while it runs that is not inside the page (a content block has '
             'neither a folder nor a network; write the address of a local file in full in the script, or put the '
             'data in the page)',
    'frame': FRAME_TEXT,
}


def check_page(browser, document, folder, frames=False):
    """Load the page as the content block would and return its problems, or None
    when the browser could not be used. frames: the page is known to have a frame
    (it gets no content block), so a frame is not a problem."""
    folder = Path(tempfile.mkdtemp(prefix='check-', dir=folder))
    page = folder / 'check.html'
    page.write_text(insert_early(document, CHECK), encoding='utf-8-sig')
    dom = run_browser(browser_args(browser, folder, '--dump-dom', page.as_uri()), output=True)
    if not dom:
        return None
    root = re.search(rb'<html\b[^>]*>', dom)
    if not root:
        return None
    tag = root[0].decode('utf-8', 'replace')
    problems = []
    found = re.search(r'\sdata-pphtml-check="([^"]*)"', tag)
    if found:
        for row in json.loads(html.unescape(found[1])):
            kind, _, text = row.partition(': ')
            if kind == 'frame' and frames:
                continue
            problems.append(f'{CHECK_TEXT.get(kind, kind)}: {text}')
    if 'data-pphtml-ready=' not in tag:
        problems.append('the page did not finish loading within 1.8 seconds')
    return problems


def q(namespace, name):
    return '{' + namespace + '}' + name


def xml(element):
    # System.IO.Packaging requires the unprefixed OPC part vocabulary.
    # ElementTree's default ns0:Types / ns0:Relationships fails on these readers.
    if element.tag in (q(CT, 'Types'), q(PKG, 'Relationships')):
        ns, tag = element.tag[1:].split('}', 1)
        root = ET.Element(tag, xmlns=ns)
        for child in element:
            ET.SubElement(root, child.tag.split('}', 1)[1], child.attrib)
        element = root
    return ET.tostring(element, encoding='utf-8', xml_declaration=True)


def slide_content(width, height, title, summary, has_image, links, host=False):
    # All source pages use the skill's normal 1280x720 canvas. Uniformly fit
    # it above native navigation, including the associated fallback picture.
    point = 12700  # DrawingML units per typographic point
    footer = 36 * point if links else 0
    h = min(height - footer, width * 9 // 16)
    w = h * 16 // 9
    x = (width - w) // 2
    y = (height - footer - h) // 2
    root = ET.fromstring(f'''<p:sld xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}">
        <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
        <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>
        <a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>
        <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>''')
    tree = root.find('.//' + q(P, 'spTree'))

    def caption(sid, name, words, left, top, cx, cy, point_size, link='', primary=False):
        action = f'<a:hlinkClick r:id="{link}" action="ppaction://hlinksldjump"/>' if link else ''
        bg = '354DCB' if primary else 'EDF1F7'
        fill = f'<a:solidFill><a:srgbClr val="{bg}"/></a:solidFill>' if link else '<a:noFill/>'
        color = 'FFFFFF' if primary else '23354D'
        align = 'ctr' if link else 'l'
        geometry = 'roundRect' if link else 'rect'
        margin = ' lIns="0" rIns="0" tIns="0" bIns="0"' if link else ''
        shape = ET.fromstring(f'''<p:sp xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}">
            <p:nvSpPr><p:cNvPr id="{sid}" name="{name}">{action}</p:cNvPr><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
            <p:spPr><a:xfrm><a:off x="{left}" y="{top}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
            <a:prstGeom prst="{geometry}"><a:avLst/></a:prstGeom>{fill}<a:ln><a:noFill/></a:ln></p:spPr>
            <p:txBody><a:bodyPr anchor="ctr"{margin}><a:normAutofit/></a:bodyPr><a:lstStyle/>
            <a:p><a:pPr algn="{align}"/><a:r><a:rPr lang="ko-KR" sz="{point_size * 100}">
            <a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:rPr><a:t/></a:r></a:p></p:txBody></p:sp>''')
        shape.find('.//' + q(A, 't')).text = words
        tree.append(shape)

    if not has_image:
        caption(2, 'Page title', title[:160], x+w//16, y+h//6, w*7//8, h//4, 36)
        caption(3, 'Page summary', summary[:360], x+w//16, y+h*2//5, w*7//8, h*2//5, 19)
    pic = ET.fromstring(f'''<p:pic xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:nvPicPr>
        <p:cNvPr id="4" name="htmlArea"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr>
        <p:blipFill><a:blip r:embed="rIdImage"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>
        <p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>
        <a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>''')
    pic.find('.//' + q(P, 'cNvPr')).set('descr', title)
    tree.append(pic)
    if host:
        # As in a Windows build: the picture starts the host when it is clicked or pointed at (a fallback for
        # PCs where the ribbon hook did not run), and the slide tag HtmlPage says which page is its own.
        props = pic.find('.//' + q(P, 'cNvPr'))
        for kind in ('hlinkClick', 'hlinkHover'):
            ET.SubElement(props, q(A, kind), {q(R, 'id'): '', 'action': MACRO})
        tags = ET.Element(q(P, 'custDataLst'))
        ET.SubElement(tags, q(P, 'tags'), {q(R, 'id'): 'rIdHostTag'})
        root.find(q(P, 'cSld')).append(tags)
    if links:
        gap = min(7 * point, w // (5 * len(links)))
        # Fit each label in its own button and keep every link outside the live HTML.
        sizes = []
        for record in links:
            cells = sum(2 if unicodedata.east_asian_width(c) in ('W', 'F') else 1 for c in record['label'])
            sizes.append(max(66, 24 + 7 * cells) * point)
        factor = min(1, (w - gap * (len(links) - 1)) / sum(sizes))
        left = x
        for i, (record, size) in enumerate(zip(links, sizes)):
            button_width = int(size * factor)
            caption(i+5, f'Go to slide {record["to"]}', record['label'], left, height-footer+5*point,
                    button_width, footer-10*point, 13, f'rIdLink{i+1}', primary=len(links) > 1 and i == 0)
            left += button_width + gap
    return xml(root)


def add_host_parts(out, pres, rels, types, package_rels, host):
    """Write the parts of the Windows host (see "the Windows host" above). host: {slide number: page number},
    data: the custom XML part."""
    tag_type = 'application/vnd.openxmlformats-officedocument.presentationml.tags+xml'

    def tag_part(name, value):
        root = ET.Element(q(P, 'tagLst'))
        ET.SubElement(root, q(P, 'tag'), name=name, val=value)
        return xml(root)
    out.writestr('ppt/vbaProject.bin', (ASSETS / 'vbaProject.bin').read_bytes())
    ET.SubElement(rels, q(PKG, 'Relationship'), Id='rIdHostVba',
                  Type='http://schemas.microsoft.com/office/2006/relationships/vbaProject', Target='vbaProject.bin')
    if not any(c.get('Extension') == 'bin' for c in types):
        ET.SubElement(types, q(CT, 'Default'), Extension='bin', ContentType='application/vnd.ms-office.vbaProject')
    # The ribbon hook: PowerPoint for Windows calls InlineHtml_OnLoad when the file opens with macros allowed.
    out.writestr('customUI/customUI14.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
                 '<customUI xmlns="http://schemas.microsoft.com/office/2009/07/customui" onLoad="InlineHtml_OnLoad">'
                 '<ribbon/></customUI>')
    ET.SubElement(package_rels, q(PKG, 'Relationship'), Id='rIdPptHtmlUi',
                  Type='http://schemas.microsoft.com/office/2007/relationships/ui/extensibility',
                  Target='customUI/customUI14.xml')
    out.writestr('customXml/item1.xml', host['data'])
    props = ET.Element('{http://schemas.openxmlformats.org/officeDocument/2006/customXml}datastoreItem')
    ds = 'http://schemas.openxmlformats.org/officeDocument/2006/customXml'
    props.set(f'{{{ds}}}itemID', '{' + str(uuid.uuid4()).upper() + '}')
    ET.SubElement(ET.SubElement(props, f'{{{ds}}}schemaRefs'), f'{{{ds}}}schemaRef', {f'{{{ds}}}uri': HOST_NS})
    out.writestr('customXml/itemProps1.xml', ET.tostring(props, encoding='utf-8', xml_declaration=True))
    item_rels = ET.Element(q(PKG, 'Relationships'))
    ET.SubElement(item_rels, q(PKG, 'Relationship'), Id='rId1', Target='itemProps1.xml',
                  Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXmlProps')
    out.writestr('customXml/_rels/item1.xml.rels', xml(item_rels))
    ET.SubElement(types, q(CT, 'Override'), PartName='/customXml/itemProps1.xml',
                  ContentType='application/vnd.openxmlformats-officedocument.customXmlProperties+xml')
    ET.SubElement(rels, q(PKG, 'Relationship'), Id='rIdHostData', Target='../customXml/item1.xml',
                  Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXml')
    # The deck tag InlineHtml=1 (PowerPoint keeps tag names in capitals) ...
    out.writestr('ppt/tags/tag1.xml', tag_part('INLINEHTML', '1'))
    ET.SubElement(types, q(CT, 'Override'), PartName='/ppt/tags/tag1.xml', ContentType=tag_type)
    ET.SubElement(rels, q(PKG, 'Relationship'), Id='rIdHostTags', Type=R + '/tags', Target='tags/tag1.xml')
    data = ET.Element(q(P, 'custDataLst'))
    ET.SubElement(data, q(P, 'tags'), {q(R, 'id'): 'rIdHostTags'})
    # custDataLst comes after sldSz / notesSz / smartTags / embeddedFontLst / custShowLst / photoAlbum.
    children = list(pres)
    before = {q(P, n) for n in ('sldMasterIdLst', 'notesMasterIdLst', 'handoutMasterIdLst', 'sldIdLst', 'sldSz',
                                'notesSz', 'smartTags', 'embeddedFontLst', 'custShowLst', 'photoAlbum')}
    pres.insert(max((i + 1 for i, c in enumerate(children) if c.tag in before), default=0), data)
    # ... and HtmlPage=N on each slide of a live page.
    for slide, page in host['slides'].items():
        out.writestr(f'ppt/tags/tag{slide + 1}.xml', tag_part('HTMLPAGE', str(page)))
        ET.SubElement(types, q(CT, 'Override'), PartName=f'/ppt/tags/tag{slide + 1}.xml', ContentType=tag_type)


def make_base(template, output, pages, links, host=None):
    with ZipFile(template) as src, ZipFile(output, 'w', ZIP_DEFLATED) as out:
        pres = ET.fromstring(src.read('ppt/presentation.xml'))
        rels = ET.fromstring(src.read('ppt/_rels/presentation.xml.rels'))
        types = ET.fromstring(src.read('[Content_Types].xml'))
        package_rels = ET.fromstring(src.read('_rels/.rels'))
        ids = pres.find(q(P, 'sldIdLst'))
        ids.clear()
        size = pres.find(q(P, 'sldSz'))
        width, height = int(size.get('cx')), int(size.get('cy'))
        for rel in list(rels):
            if rel.get('Type') == R + '/slide':
                rels.remove(rel)
        for entry in list(types):
            name = entry.get('PartName', '')
            if name.startswith('/ppt/slides/'):
                types.remove(entry)
            elif name == '/ppt/presentation.xml':
                entry.set('ContentType', 'application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml')
        if not any(c.get('Extension') == 'png' for c in types):
            ET.SubElement(types, q(CT, 'Default'), Extension='png', ContentType='image/png')
        updated = {'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels', '[Content_Types].xml',
                   '_rels/.rels', 'docProps/app.xml'}
        for rel in list(package_rels):
            if rel.get('Type') == PKG + '/metadata/thumbnail':
                updated.add(rel.get('Target').lstrip('/'))
                # The blank template's JPEG describes another deck. PowerPoint
                # desktop rejects a PNG package thumbnail on some builds.
                # Each slide still has its own embedded preview picture.
                package_rels.remove(rel)
        for item in src.infolist():
            if item.filename not in updated and not item.filename.startswith('ppt/slides/'):
                out.writestr(item, src.read(item))
        # Use the blank layout actually selected by the template's one source slide.
        template_rels = ET.fromstring(src.read('ppt/slides/_rels/slide1.xml.rels'))
        layout = next(r.get('Target') for r in template_rels if r.get('Type') == R + '/slideLayout')
        for n, (title, summary, preview) in enumerate(pages, 1):
            slide = f'slide{n}.xml'
            rid = f'rIdPage{n}'
            ET.SubElement(rels, q(PKG, 'Relationship'), Id=rid, Type=R+'/slide', Target='slides/'+slide)
            ET.SubElement(ids, q(P, 'sldId'), {'id': str(255+n), q(R, 'id'): rid})
            ET.SubElement(types, q(CT, 'Override'), PartName='/ppt/slides/'+slide,
                          ContentType='application/vnd.openxmlformats-officedocument.presentationml.slide+xml')
            local = ET.Element(q(PKG, 'Relationships'))
            ET.SubElement(local, q(PKG, 'Relationship'), Id='rIdLayout', Type=R+'/slideLayout', Target=layout)
            image = f'portable-preview-{n}.png'
            ET.SubElement(local, q(PKG, 'Relationship'), Id='rIdImage', Type=R+'/image', Target='../media/'+image)
            for i, record in enumerate(links[n], 1):
                ET.SubElement(local, q(PKG, 'Relationship'), Id=f'rIdLink{i}', Type=R+'/slide',
                              Target=f'slide{record["to"]}.xml')
            hosted = bool(host) and n in host['slides']
            if hosted:
                ET.SubElement(local, q(PKG, 'Relationship'), Id='rIdHostTag', Type=R+'/tags', Target=f'../tags/tag{n + 1}.xml')
            out.writestr('ppt/media/'+image, preview or TRANSPARENT)
            out.writestr('ppt/slides/'+slide, slide_content(width, height, title, summary, bool(preview), links[n], hosted))
            out.writestr('ppt/slides/_rels/'+slide+'.rels', xml(local))
        if host:
            add_host_parts(out, pres, rels, types, package_rels, host)
        out.writestr('ppt/presentation.xml', xml(pres))
        out.writestr('ppt/_rels/presentation.xml.rels', xml(rels))
        out.writestr('[Content_Types].xml', xml(types))
        out.writestr('_rels/.rels', xml(package_rels))
        app = ET.Element('Properties', xmlns='http://schemas.openxmlformats.org/officeDocument/2006/extended-properties')
        ET.SubElement(app, 'Application').text = 'PPHTML-BD'
        ET.SubElement(app, 'Slides').text = str(len(pages))
        out.writestr('docProps/app.xml', xml(app))


def read_links(file, count):
    slides = {n: [] for n in range(1, count + 1)}
    if file:
        data = json.loads(file.read_text(encoding='utf-8-sig'))
        if not isinstance(data, list):
            raise ValueError('--links expects a JSON array of {slide, to, label}')
        for row in data:
            if (not isinstance(row, dict) or type(row.get('slide')) is not int or row['slide'] not in slides
                    or type(row.get('to')) is not int or row['to'] not in slides
                    or not isinstance(row.get('label'), str) or not row['label'].strip()):
                raise ValueError(f'Invalid navigation button {row!r}')
            slides[row['slide']].append(row)
    return slides


def deliver_static(base, output):
    # The system temp directory and the destination may be on different volumes.
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix='.pphtml-', suffix='.pptm', delete=False) as file:
        pending = Path(file.name)
    try:
        shutil.copyfile(base, pending)
        os.replace(pending, output)
        keep_permissions(output)
    finally:
        pending.unlink(missing_ok=True)


def main():
    safe_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', type=Path, nargs='+',
                        help='HTML pages in slide order; the local files a page uses are put inside it')
    parser.add_argument('-o', '--out', type=Path, required=True,
                        help='output .pptm: the file for Windows. The same deck for PowerPoint for Mac is written next '
                             'to it, as OUT_Mac.pptm')
    parser.add_argument('--preview', type=Path, action='append', help='16:9 still PNG, once per page in order')
    parser.add_argument('--links', type=Path, help='JSON array of native navigation buttons')
    parser.add_argument('--static-slide', type=int, action='append', default=[],
                        help='keep this 1-based slide as an ordinary PowerPoint preview with native buttons; repeatable')
    parser.add_argument('--fonts', choices=('auto', 'off'), default='auto',
                        help="auto: put the skill's font pack faces a page uses inside it (assets/fonts)")
    parser.add_argument('--no-fit', action='store_true',
                        help='hand the page to PowerPoint as it is instead of holding it at 1280x720 scaled to the slide')
    parser.add_argument('--no-check', action='store_true',
                        help='skip loading every page in Chrome or Edge to look for script errors and file requests')
    parser.add_argument('--one-file', action='store_true',
                        help='one file for Windows and Mac. A PowerPoint for Windows without Microsoft 365 interactive '
                             'content then shows a message about an add-in over its pages')
    parser.add_argument('--no-windows-host', action='store_true',
                        help='leave out the Windows host (VBA): no macro warning on opening, but PowerPoint for '
                             'Windows then shows a page live only where it runs interactive content blocks')
    args = parser.parse_args()
    if args.out.suffix.lower() != '.pptm':
        parser.error('the output name must end in .pptm')
    if not args.out.parent.is_dir():
        parser.error(f'the output folder does not exist: {args.out.parent}')
    if args.preview and len(args.preview) != len(args.pages):
        parser.error('supply one --preview PNG per page')
    if any(n < 1 or n > len(args.pages) for n in args.static_slide):
        parser.error('--static-slide must be a slide number in this presentation')
    try:
        links = read_links(args.links, len(args.pages))
        documents, pages, problems, host_docs, framed = {}, [], [], {}, []
        if not args.no_windows_host and vba_sources_hash() != (ASSETS / 'vbaProject.sources.txt').read_text().split()[-1]:
            raise ValueError('assets/vbaProject.bin is older than scripts/vba: run dev/make-vba-asset.ps1 on Windows')
        browser = chrome_path() if not (args.preview and args.no_check) else None
        if not browser and not args.no_check:
            print('Note: no Chrome or Edge was found, so the pages were not loaded to look for script errors.',
                  file=sys.stderr)
        # Every content block of PowerPoint for Mac shares one localStorage: saved state is kept per deck and slide.
        deck = uuid.uuid4().hex[:12]
        with work_folder() as temp:
            folder = Path(temp).resolve()
            for n, source in enumerate(args.pages, 1):
                page = PageReader(source.resolve())
                for note in page.prep.notes:
                    print(f'Slide {n}: note: {note}', file=sys.stderr)
                # html, head and body made explicit, as the Windows builder's modern-engine document has them
                doc = page_prep.skeleton(page.document())
                if args.fonts == 'auto':
                    faces, installed = font_pack.plan(doc)
                    doc = font_pack.embed(doc, faces, insert_early)
                    if faces:
                        size = sum(face['file'].stat().st_size for face in faces) / 1048576
                        names = ', '.join(sorted({face['family'] for face in faces}))
                        print(f'Slide {n}: font pack embedded: {names} ({size:.1f} MB)', file=sys.stderr)
                    if installed:
                        print(f'Slide {n}: note: shown only where installed: {", ".join(installed)}', file=sys.stderr)
                # The Windows host gets the page as written (its harness brings pptHtml and the canvas).
                host_docs[n] = doc
                # The content block gets the same document without a harness, as html2ppt.ps1 hands it over.
                doc = page_prep.plain_document(doc)
                # A page with a frame gets no block, as in a deck of the Windows builder: PowerPoint for Mac
                # would replace the slide with an error line. The Windows host shows the page, a Mac its picture.
                frames = n not in args.static_slide and re.search(r'<(iframe|frame)\b', doc, re.I) is not None
                if frames and args.no_windows_host:
                    raise ValueError(f'{source.name}: {FRAME_TEXT}')
                if frames:
                    framed.append(n)
                    print(f'Slide {n}: the page has an iframe; on a Mac this slide shows its picture', file=sys.stderr)
                # Pages written for the Windows host call pptHtml.next() or wait for "pptshow".
                doc = add_shim(doc, f'{deck}:{n}')
                if not args.no_fit:
                    # Checked and captured as shipped (at 1280x720 the stage is not scaled).
                    doc = fit_stage(doc)
                # A name from a Mac folder can be decomposed Hangul (NFD), which Windows shows as loose letters.
                title = (NOT_XML.sub('', ''.join(page.title or page.headline)).strip()
                         or unicodedata.normalize('NFC', source.stem))
                if args.preview:
                    image = args.preview[n-1].read_bytes()
                    if not image.startswith(PNG):
                        raise ValueError(f'{args.preview[n-1]} is not a PNG file')
                else:
                    image = capture(browser, doc, folder) if browser else None
                if not image:
                    print(f'Slide {n}: using a static text preview. Supply --preview for a rendered image.', file=sys.stderr)
                if browser and not args.no_check:
                    found = check_page(browser, doc, folder, frames or n in args.static_slide)
                    if found is None:
                        print(f'Slide {n}: note: the page could not be checked in {Path(browser).name}.', file=sys.stderr)
                    problems += [f'Slide {n} ({source.name}): ERROR {p}' for p in found or []]
                if n not in args.static_slide and not frames:
                    documents[n] = doc
                pages.append((title, NOT_XML.sub('', ' '.join(page.body_text)), image))
            if problems:
                print('\n'.join(problems), file=sys.stderr)
                parser.exit(2, f'{parser.prog}: fix the pages above (or pass --no-check); nothing was written.\n')
            host = None
            # the slides of live pages: those with a content block, and those with a frame (Windows host only)
            live = sorted(set(documents) | set(framed))
            if live and not args.no_windows_host:
                listing = [{'n': i, 'title': title} for i, (title, _, _) in enumerate(pages, 1)]
                order = {slide: page for page, slide in enumerate(live, 1)}
                data = host_data([(corner_color(pages[slide - 1][2] or b''),
                                   windows_page(host_docs[slide], {'id': deck, 'n': slide, 'total': len(pages),
                                                                   'slides': listing}))
                                  for slide in live])
                host = {'slides': order, 'data': data}
            base = folder / 'prepared.pptm'
            make_base(ASSETS / 'portable-template.pptx', base, pages, links, host)
            # Two files, one for each PowerPoint (native_slides.mac_path says why). Without the Windows host the
            # content blocks are the only live copy there is, so that deck is one file.
            one_file = args.one_file or args.out.stem.endswith(MAC_SUFFIX)
            mac = mac_path(args.out) if documents and host and not one_file else None
            if mac:
                add_native_slides(base, mac, documents)
            if documents and not mac:
                add_native_slides(base, args.out, documents)
            else:
                deliver_static(base, args.out)
    except (OSError, ValueError, BadZipFile) as exc:
        parser.exit(1, f'{parser.prog}: {exc}{replace_hint(exc)}\n')
    print(args.out.resolve())
    if mac:
        print(mac.resolve())


if __name__ == '__main__':
    main()
