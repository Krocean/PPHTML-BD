"""Build a shareable interactive PowerPoint from local HTML using Python 3.9+."""

import argparse
import base64
import html
from html.parser import HTMLParser
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import unicodedata
from urllib.parse import unquote, urlsplit
import uuid
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

import font_pack
from native_slides import add_native_slides, add_shim, fit_stage, insert_early, keep_permissions, safe_output


ASSETS = Path(__file__).resolve().parents[1] / 'assets'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
for prefix, uri in [('p', P), ('a', A), ('r', R)]:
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


def data_uri(kind, data):
    return 'data:' + kind + ';base64,' + base64.b64encode(data).decode('ascii')


# Preserve HTML, JS, SVG element case and attribute spelling. Only the exact
# values of resource attributes need replacing. HTMLParser locates the tags.
ATTR = re.compile(r"""([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?""")
CSS_URL = re.compile(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^'")]*?))\s*\)""", re.I)
CSS_IMPORT = re.compile(r"""(@import\s+)(["'])([^"']+)\2""", re.I)
CSS_STRING = r'"(?:\\.|[^"\\])*"' + '|' + r"'(?:\\.|[^'\\])*'"
# Strings and comments are tokens too: a caption containing "url(example)"
# or a commented-out @import does not name a resource.
CSS_TOKENS = re.compile(r'/\*[\s\S]*?\*/|@import\s+(?:' + CSS_STRING + r')|'
                        + CSS_URL.pattern + '|' + CSS_STRING, re.I)


def local_path(ref, parent, trail):
    u = urlsplit(ref)
    if u.scheme or u.netloc or u.path.startswith(('/', '\\')):
        raise ValueError(f'{parent.name}: use a relative local file or a data URL for {ref}')
    path = (parent.parent / unquote(u.path)).resolve()
    if path in trail:
        raise ValueError(f'Circular resource reference at {path}')
    if not path.is_file():
        raise ValueError(f'{parent.name}: missing resource {ref}')
    return path


def resource(ref, parent, trail, mime=None):
    ref = ref.strip()
    if not ref or ref.startswith('#') or ref.lower().startswith('data:'):
        return ref
    path = local_path(ref, parent, trail)
    kind = mime or mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
    if kind == 'text/css':
        raw = bundle_css(path.read_text(encoding='utf-8-sig'), path, trail | {path}).encode()
    else:
        raw = path.read_bytes()
    url = data_uri(kind, raw)
    fragment = urlsplit(ref).fragment
    return url + ('#' + fragment if fragment else '')


def bundle_css(css, parent, trail):
    def replace(match):
        token = match[0]
        url_token = CSS_URL.fullmatch(token)
        if url_token:
            url = next(v for v in url_token.groups() if v is not None)
            if not url.strip().startswith(('#', 'data:')):
                return 'url("' + resource(url, parent, trail) + '")'
        imported = CSS_IMPORT.fullmatch(token)
        if imported:
            return imported[1] + '"' + resource(imported[3], parent, trail, 'text/css') + '"'
        return token
    return CSS_TOKENS.sub(replace, css)


class PageReader(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=False)
        self.path = path
        self.source = path.read_text(encoding='utf-8-sig')
        self.starts = [0] + [m.end() for m in re.finditer('\n', self.source)]
        self.edits = []
        self.context = ''
        self.script_body = None
        self.headline = []
        self.title = []
        self.body_text = []
        self.feed(self.source)
        self.close()

    def source_offset(self):
        row, col = self.getpos()
        return self.starts[row - 1] + col

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag in ('style', 'script', 'title', 'h1'):
            self.context = tag
        if tag == 'base' and fields.get('href'):
            raise ValueError(f'{self.path}: flatten <base href> before building')
        if tag in ('iframe', 'frame', 'frameset'):
            raise ValueError(f'{self.path.name}: <{tag}>: {FRAME_TEXT}')
        text = self.get_starttag_text()
        start = self.source_offset()
        rel = (fields.get('rel') or '').lower().split()
        ref = fields.get('src' if tag == 'script' else 'href') or ''
        inline_script = (tag == 'script' and not {'defer', 'async', 'integrity'}.intersection(fields))
        inline_css = (tag == 'link' and rel == ['stylesheet'] and
                      not {'disabled', 'integrity', 'onload', 'onerror'}.intersection(fields))
        if ref and not ref.lower().startswith('data:') and (inline_script or inline_css):
            path = local_path(ref, self.path, {self.path})
            content = path.read_text(encoding='utf-8-sig')
            if inline_css:
                content = bundle_css(content, path, {self.path, path})
                tag_name, omit = 'style', {'href', 'rel', 'crossorigin', 'referrerpolicy'}
            else:
                tag_name, omit = 'script', {'src', 'crossorigin', 'referrerpolicy'}
            # HTML raw-text elements terminate even if an end tag is inside
            # a string in JavaScript or CSS. Escape the slash in that case.
            content = re.sub(r'</(?=' + tag_name + r'[\s/>])', lambda m: '<\\/', content, flags=re.I)
            attributes = ''.join(' ' + k + ('="' + html.escape(v, quote=True) + '"' if v is not None else '')
                                 for k, v in attrs if k not in omit)
            replacement = f'<{tag_name}{attributes}>' + content
            if inline_css:
                replacement += '</style>'
            else:
                self.script_body = start + len(text)
            self.edits.append((start, start + len(text), replacement))
            return
        for m in ATTR.finditer(text, re.match(r'<[^\s/>]+', text).end()):
            name = m[1].lower()
            group = next((i for i in (2, 3, 4) if m[i] is not None), None)
            if group is None:
                continue
            orig = html.unescape(m[group])
            trail = {self.path}
            if name == 'style':
                new = bundle_css(orig, self.path, trail)
            elif name in ('src', 'poster') or (name == 'data' and tag == 'object'):
                if tag == 'object' and not orig.startswith('data:'):
                    raise ValueError(f'{self.path.name}: embed nested documents as data URLs')
                mime = 'text/javascript' if tag == 'script' else None
                new = resource(orig, self.path, trail, mime)
            elif name in ('href', 'xlink:href') and (tag in ('image', 'use') or
                    (tag == 'link' and set(rel).intersection(('stylesheet', 'icon', 'preload', 'modulepreload')))):
                mime = 'text/css' if 'stylesheet' in rel else None
                new = resource(orig, self.path, trail, mime)
            elif name == 'srcset' and orig:
                if 'data:' in orig.lower():
                    if not re.fullmatch(r'(?:\s*data:[^\s]+(?:\s+[\d.]+[wx])?\s*,?)+', orig, re.I):
                        raise ValueError(f'{self.path.name}: use a single embedded responsive image')
                    continue
                sources = []
                for item in orig.split(','):
                    parts = item.split()
                    if parts:
                        sources.append(' '.join([resource(parts[0], self.path, trail)] + parts[1:]))
                new = ', '.join(sources)
            else:
                continue
            if new != orig:
                value = html.escape(new, quote=True)
                if group == 4:
                    value = '"' + value + '"'
                self.edits.append((start + m.start(group), start + m.end(group), value))

    def handle_startendtag(self, tag, attrs):
        # "<script src=a.js/>" is an ordinary start tag in HTML: its text runs to </script>.
        self.handle_starttag(tag, attrs)
        if tag == 'script':
            self.set_cdata_mode(tag)
        else:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == 'script' and self.script_body is not None:
            self.edits.append((self.script_body, self.source_offset(), ''))
            self.script_body = None
        if self.context == tag:
            self.context = ''

    def handle_data(self, data):
        if self.context == 'style':
            value = bundle_css(data, self.path, {self.path})
            if value != data:
                start = self.source_offset()
                self.edits.append((start, start + len(data), value))
        elif self.context == 'title':
            self.title.append(data)
        elif self.context == 'h1':
            self.headline.append(data)
        elif self.context != 'script' and data.strip():
            self.body_text.append(data.strip())

    def handle_entityref(self, name):
        if self.context in ('title', 'h1'):
            self.handle_data(html.unescape('&' + name + ';'))

    def handle_charref(self, name):
        self.handle_entityref('#' + name)

    def document(self):
        chunks = []
        previous = 0
        for start, end, value in self.edits:
            chunks.extend((self.source[previous:start], value))
            previous = end
        return ''.join(chunks) + self.source[previous:]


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
    page.write_text(document, encoding='utf-8')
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
    'fetch': 'requests a file or network address while it runs (a content block has neither; put the data in the page)',
    'frame': FRAME_TEXT,
}


def check_page(browser, document, folder):
    """Load the page as the content block would and return its problems, or None
    when the browser could not be used."""
    folder = Path(tempfile.mkdtemp(prefix='check-', dir=folder))
    page = folder / 'check.html'
    page.write_text(insert_early(document, CHECK), encoding='utf-8')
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


def slide_content(width, height, title, summary, has_image, links):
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


def make_base(template, output, pages, links):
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
            out.writestr('ppt/media/'+image, preview or TRANSPARENT)
            out.writestr('ppt/slides/'+slide, slide_content(width, height, title, summary, bool(preview), links[n]))
            out.writestr('ppt/slides/_rels/'+slide+'.rels', xml(local))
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
    parser.add_argument('pages', type=Path, nargs='+', help='UTF-8 HTML pages in slide order')
    parser.add_argument('-o', '--out', type=Path, required=True, help='output .pptm')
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
        documents, pages, problems = {}, [], []
        browser = chrome_path() if not (args.preview and args.no_check) else None
        if not browser and not args.no_check:
            print('Note: no Chrome or Edge was found, so the pages were not loaded to look for script errors.',
                  file=sys.stderr)
        # Every content block of PowerPoint for Mac shares one localStorage: saved state is kept per deck and slide.
        deck = uuid.uuid4().hex[:12]
        with tempfile.TemporaryDirectory(prefix='pphtml-') as temp:
            folder = Path(temp).resolve()
            for n, source in enumerate(args.pages, 1):
                page = PageReader(source.resolve())
                doc = page.document()
                if args.fonts == 'auto':
                    faces, installed = font_pack.plan(doc)
                    doc = font_pack.embed(doc, faces, insert_early)
                    if faces:
                        size = sum(face['file'].stat().st_size for face in faces) / 1048576
                        names = ', '.join(sorted({face['family'] for face in faces}))
                        print(f'Slide {n}: font pack embedded: {names} ({size:.1f} MB)', file=sys.stderr)
                    if installed:
                        print(f'Slide {n}: note: shown only where installed: {", ".join(installed)}', file=sys.stderr)
                # Pages written for the Windows host call pptHtml.next() or wait for "pptshow".
                doc = add_shim(doc, f'{deck}:{n}')
                if not args.no_fit:
                    # Checked and captured as shipped (at 1280x720 the stage is not scaled).
                    doc = fit_stage(doc)
                title = NOT_XML.sub('', ''.join(page.title or page.headline)).strip() or source.stem
                if args.preview:
                    image = args.preview[n-1].read_bytes()
                    if not image.startswith(PNG):
                        raise ValueError(f'{args.preview[n-1]} is not a PNG file')
                else:
                    image = capture(browser, doc, folder) if browser else None
                if not image:
                    print(f'Slide {n}: using a static text preview. Supply --preview for a rendered image.', file=sys.stderr)
                if browser and not args.no_check:
                    found = check_page(browser, doc, folder)
                    if found is None:
                        print(f'Slide {n}: note: the page could not be checked in {Path(browser).name}.', file=sys.stderr)
                    problems += [f'Slide {n} ({source.name}): ERROR {p}' for p in found or []]
                if n not in args.static_slide:
                    documents[n] = doc
                pages.append((title, NOT_XML.sub('', ' '.join(page.body_text)), image))
            if problems:
                print('\n'.join(problems), file=sys.stderr)
                parser.exit(2, f'{parser.prog}: fix the pages above (or pass --no-check); nothing was written.\n')
            base = folder / 'prepared.pptm'
            make_base(ASSETS / 'portable-template.pptx', base, pages, links)
            if documents:
                add_native_slides(base, args.out, documents)
            else:
                deliver_static(base, args.out)
    except (OSError, ValueError, BadZipFile) as exc:
        parser.exit(1, f'{parser.prog}: {exc}\n')
    print(args.out.resolve())


if __name__ == '__main__':
    main()
