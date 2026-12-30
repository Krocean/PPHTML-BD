"""A .pptx / .pptm file and the HTML pages on its slides. Standard library only.

One file runs in PowerPoint for Windows and for Mac. Each page is on its slide twice:

- for Windows: a picture named htmlArea. The deck's own host (VBA, scripts/vba) puts Edge WebView2 over it during the
  show and takes the page from a custom XML part (urn:ppt-html:inline:v1).
- for the Mac: an interactive content block of Microsoft 365 (a web extension, MS-OWEXML), which runs the page.

mc:AlternateContent tells the two apart. The block asks for a namespace of 2026 (NEW): the PowerPoint that has
interactive content knows it; one that has none is older than the name, takes mc:Fallback and gets the picture, with
no message about an add-in it cannot start. Everything that belongs to the block stands in mc:Choice, so for such a
PowerPoint the slide holds one plain picture. In mc:Choice, from back to front: the first look of the page (seen until
the block has drawn), the block, the finished look on top (for the editing view and the thumbnails; it waits for a click
on a shape beside the slide to come in, so the show never has it), and that shape."""

import json
import posixpath
import re
import shutil
import time
import uuid
from html import escape
from pathlib import Path
from xml.dom import minidom
from xml.etree import ElementTree
from xml.parsers.expat import ExpatError
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
O = 'http://schemas.openxmlformats.org/'
P, A = O + 'presentationml/2006/main', O + 'drawingml/2006/main'
R, PR, CT = O + 'officeDocument/2006/relationships', O + 'package/2006/relationships', O + 'package/2006/content-types'
MC = O + 'markup-compatibility/2006'
WE = 'http://schemas.microsoft.com/office/webextensions/webextension/2010/11'
PCA = 'http://schemas.microsoft.com/office/powerpoint/2013/contentapp'
NEW = 'http://schemas.microsoft.com/office/word/2026/wordml/icanvas'
P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
HOST = 'urn:ppt-html:inline:v1'
ME = 'ppt-html'               # who has saved a file last: PowerPoint puts its user there
WEB, VBA = 'http://schemas.microsoft.com/office/2011/relationships/webextension', 'http://schemas.microsoft.com/office/2006/relationships/vbaProject'
UI, XML = 'http://schemas.microsoft.com/office/2007/relationships/ui/extensibility', R + '/customXml'
MACRO = 'ppaction://macro?name=InlineHtml_Activate'
KINDS = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png', 'gif': 'image/gif', 'bmp': 'image/bmp', 'svg': 'image/svg+xml', 'bin': 'application/vnd.ms-office.vbaProject'}
PML = 'application/vnd.openxmlformats-officedocument.presentationml.'
DECLARE = ' '.join(f'xmlns:{k}="{v}"' for k, v in (('mc', MC), ('we', WE), ('pca', PCA), ('new', NEW), ('p', P), ('a', A), ('r', R)))
AREA, OWN = 'htmlArea', ('htmlArea', 'htmlStill', 'htmlCue')
MARK = re.compile(r'\s*(?:\{\{|\[\[)\s*html\s*:\s*(.+?)\s*(?:\}\}|\]\])\s*$', re.I | re.S)
NOT_XML = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]')
PT = 12700      # drawing units per point


def kids(node, ns, name):
    return [n for n in node.childNodes if n.namespaceURI == ns and n.localName == name] if node else []


def kid(node, ns, *names):
    for name in names:
        node = next(iter(kids(node, ns, name)), None)
    return node


def base(part):
    """The folder that the relationships of a part are relative to, and the part that holds them."""
    folder, name = posixpath.split(part)
    return folder, posixpath.join(folder, '_rels', name + '.rels')


# ---------------------------------------------------------------- the shapes of a page

def _frame(tag, box):
    x, y, w, h = box
    return f'<{tag}:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></{tag}:xfrm>'


def _picture(sid, name, rid, box, words, macro=False):
    act = ''.join(f'<a:{k} r:id="" action="{MACRO}"/>' for k in ('hlinkClick', 'hlinkHover')) if macro else ''
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{name}" descr="{words}">{act}</p:cNvPr><p:cNvPicPr/><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr>{_frame("a", box)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def _choice(yes, no=''):
    return (f'<mc:AlternateContent {DECLARE}><mc:Choice Requires="we pca new">{yes}</mc:Choice>'
            f'<mc:Fallback>{no}</mc:Fallback></mc:AlternateContent>')


def _shapes(sid, box, words, first, still, block):
    """The shapes of a page on its slide, back to front (first, still, block: relationship ids)."""
    words = escape(words, quote=True)
    plain = _picture(sid, AREA, still, box, words, macro=True)
    if not block:
        return [plain]
    live = (f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{sid}" name="{AREA}" descr="{words}"/><p:cNvGraphicFramePr>'
            f'<a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>{_frame("p", box)}'
            f'<a:graphic><a:graphicData uri="{WE}"><we:webextensionref r:id="{block}"/></a:graphicData></a:graphic></p:graphicFrame>')
    cue = (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid + 3}" name="htmlCue"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
           f'{_frame("a", (-40 * PT, 0, PT, PT))}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr></p:sp>')
    # the picture on top has the name of the area: the host leaves a shape of that name out of what lies above the page
    return [_choice(_picture(sid + 1, 'htmlStill', first, box, words)), _choice(live, plain),
            _choice(_picture(sid + 2, AREA, still, box, words)), _choice(cue)]


def _cue(i, target, trigger):
    """An interactive sequence: shape target comes in on a click on shape trigger. i: the first free time node id."""
    on, at = f'<p:tgtEl><p:spTgt spid="{trigger}"/></p:tgtEl>', '<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
    return (f'<p:seq xmlns:p="{P}" concurrent="1" nextAc="seek"><p:cTn id="{i}" restart="whenNotActive" fill="hold" evtFilter="cancelBubble" nodeType="interactiveSeq">'
            f'<p:stCondLst><p:cond evt="onClick" delay="0">{on}</p:cond></p:stCondLst><p:endSync evt="end" delay="0"><p:rtn val="all"/></p:endSync><p:childTnLst>'
            f'<p:par><p:cTn id="{i + 1}" fill="hold">{at}<p:childTnLst><p:par><p:cTn id="{i + 2}" fill="hold">{at}<p:childTnLst>'
            f'<p:par><p:cTn id="{i + 3}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="clickEffect">{at}<p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{i + 4}" dur="1" fill="hold">{at}</p:cTn><p:tgtEl><p:spTgt spid="{target}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            '<p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
            f'<p:nextCondLst><p:cond evt="onClick" delay="0">{on}</p:cond></p:nextCondLst></p:seq>')


NO_TIMING = f'<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst/></p:cTn></p:par></p:tnLst></p:timing>'


def web_part(html, rid):
    """The content block: Microsoft's own catalog entry for interactive content, with the page as its one property (its letters as they
    are: block.packed counts them)."""
    value = escape(json.dumps(NOT_XML.sub('\ufffd', html), ensure_ascii=False), quote=True)
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<we:webextension xmlns:we="{WE}" xmlns:r="{R}" id="{{{str(uuid.uuid4()).upper()}}}">'
            '<we:reference id="fa000000210" version="1.0.0.0" store="en-US" storeType="sdxcatalog"/><we:alternateReferences/>'
            f'<we:properties><we:property name="contentBlockHtml" value="{value}"/></we:properties><we:bindings/><we:snapshot r:embed="{rid}"/></we:webextension>').encode('utf-8')


def modules(project):
    """The names of what is in a VBA project, a compound file [MS-CFB]: its modules among them."""
    size, word = 1 << project[30], lambda at: int.from_bytes(project[at:at + 4], 'little')
    found, n = set(), word(48)
    while n < 0xFFFFFFFD:
        found |= {project[at:at + max(0, project[at + 64] - 2)].decode('utf-16-le') for at in range((n + 1) * size, (n + 2) * size, 128)}
        n = word((word(76 + n // (size // 4) * 4) + 1) * size + n % (size // 4) * 4)
    return {name for name in found if not name.startswith('__SRP_')}


def said(node, between=''):
    """The text of a shape, of a line of it, of a slide."""
    return between.join(t.firstChild.data for t in node.getElementsByTagNameNS(A, 't') if t.firstChild)


def kept(path):
    """Why a file with the name of a new one stays; None for one of this tool that nobody has saved since."""
    try:
        deck = Deck(path)
    except ValueError:
        return 'it is not from this tool'
    who = ''.join(text.data for node in deck.about('lastModifiedBy') for text in node.childNodes)
    return 'it is not from this tool' if 'INLINEHTML' not in deck.tags(deck.main) else f'{who} has saved it in PowerPoint since' if who not in ('', ME) else None


class Deck:
    """Deck(file) reads a presentation, save(file) writes it. Slides are counted from 1 in the order of the show."""

    def __init__(self, path):
        self.path = Path(path)
        try:
            self.zip = ZipFile(self.path)
            self.info = {i.filename: i for i in self.zip.infolist()}
            if len(self.info) != len(self.zip.infolist()):
                raise ValueError(f'{self.path.name}: two parts of the file have the same name')
            self.data, self.doms = {}, {}
            self.main = self.linked('', R + '/officeDocument')
            self.pres = self.dom(self.main).documentElement
            if self.pres.namespaceURI != P:
                raise ValueError(f'{self.path.name}: not a presentation this tool can read (save it as .pptx in PowerPoint first)')
        except (BadZipFile, KeyError, ExpatError, TypeError):
            raise ValueError(f'{self.path.name}: not a .pptx or .pptm file. An old .ppt or a file with a password has to be '
                             'opened in PowerPoint and saved as .pptx without a password first') from None
        size = kid(self.pres, P, 'sldSz')
        self.width, self.height = int(size.getAttribute('cx')), int(size.getAttribute('cy'))
        self.slides = [self.target(self.main, self.rel(self.main, s.getAttributeNS(R, 'id')))
                       for s in kids(kid(self.pres, P, 'sldIdLst'), P, 'sldId')]

    # ------------------------------------------------ parts and relationships

    def __contains__(self, name):
        return name in self.data or name in self.doms or name in self.info

    def read(self, name):
        if name in self.doms:
            return self.doms[name].toxml(encoding='utf-8')
        return self.data[name] if name in self.data else self.zip.read(name)

    def dom(self, name):
        if name not in self.doms:
            self.doms[name] = minidom.parseString(self.read(name))
        return self.doms[name]

    def put(self, name, data, kind=None):
        self.doms.pop(name, None)
        self.data[name] = data
        types = self.dom('[Content_Types].xml').documentElement
        ext = name.rsplit('.', 1)[-1].lower()
        if kind:
            self._type(types, 'Override', 'PartName', '/' + name, kind)
        elif ext in KINDS and not any(t.getAttribute('Extension').lower() == ext for t in kids(types, CT, 'Default')):
            self._type(types, 'Default', 'Extension', ext, KINDS[ext])
        return name

    @staticmethod
    def _type(types, tag, key, value, kind):
        node = next((t for t in kids(types, CT, tag) if t.getAttribute(key).lower() == value.lower()), None)
        if node is None:
            node = types.ownerDocument.createElementNS(CT, (types.prefix + ':' if types.prefix else '') + tag)
            node.setAttribute(key, value)
            types.insertBefore(node, types.firstChild if tag == 'Default' else None)
        node.setAttribute('ContentType', kind)

    def free(self, pattern):
        """The first unused part name of a pattern such as ppt/media/page%d.jpg."""
        n = 1
        while pattern % n in self:
            n += 1
        return pattern % n

    def rels(self, part):
        name = base(part)[1]
        if name not in self:
            self.doms[name] = minidom.parseString(f'<Relationships xmlns="{PR}"/>')
        return self.dom(name).documentElement

    def rel(self, part, rid):
        return next(r for r in kids(self.rels(part), PR, 'Relationship') if r.getAttribute('Id') == rid)

    @staticmethod
    def target(part, rel):
        return posixpath.normpath(posixpath.join('/' + base(part)[0], rel.getAttribute('Target'))).lstrip('/')

    def linked(self, part, kind, every=False):
        found = [self.target(part, r) for r in kids(self.rels(part), PR, 'Relationship')
                 if r.getAttribute('Type') == kind and r.getAttribute('TargetMode') != 'External']
        return found if every else next(iter(found), None)

    def link(self, part, kind, target, outside=False):
        """The id of a relationship from part to another part, or to an address outside the file."""
        root = self.rels(part)
        used = {r.getAttribute('Id') for r in kids(root, PR, 'Relationship')}
        rid = next(f'rId{n}' for n in range(1, len(used) + 2) if f'rId{n}' not in used)
        node = root.ownerDocument.createElementNS(PR, (root.prefix + ':' if root.prefix else '') + 'Relationship')
        for key, value in (('Id', rid), ('Type', kind), ('Target', target if outside else posixpath.relpath(target, base(part)[0] or '.'))) + ((('TargetMode', 'External'),) if outside else ()):
            node.setAttribute(key, value)
        root.appendChild(node)
        return rid

    # ------------------------------------------------ slides

    def tree(self, number):
        return kid(self.dom(self.slides[number - 1]).documentElement, P, 'cSld', 'spTree')

    def _box(self, shape, part):
        """The place of a shape; a placeholder without one of its own has that of its layout or master."""
        for where in ('spPr', 'xfrm', 'grpSpPr'):
            node = kid(shape, P, where)
            frame = node if where == 'xfrm' else kid(node, A, 'xfrm')
            if frame:
                off, ext = kid(frame, A, 'off'), kid(frame, A, 'ext')
                return tuple(int(n.getAttribute(k)) for n, k in ((off, 'x'), (off, 'y'), (ext, 'cx'), (ext, 'cy')))
        mark = next(iter(shape.getElementsByTagNameNS(P, 'ph')), None)
        above = self.linked(part, R + '/slideLayout') or self.linked(part, R + '/slideMaster')
        if mark is None or above is None:
            return None
        key = (mark.getAttribute('idx') or '0', {'ctrTitle': 'title', '': 'body'}.get(mark.getAttribute('type'), mark.getAttribute('type') or 'body'))
        for other in self.dom(above).getElementsByTagNameNS(P, 'ph'):
            mine = (other.getAttribute('idx') or '0', {'ctrTitle': 'title', '': 'body'}.get(other.getAttribute('type'), other.getAttribute('type') or 'body'))
            if mine[1] == key[1] and (mine[0] == key[0] or part.startswith('ppt/slideLayouts') or key[1] == 'title'):
                return self._box(other.parentNode.parentNode.parentNode, above)
        return None

    @staticmethod
    def _shape(node):
        """(name, alternative text, shape); one in mc:AlternateContent is looked at in its Choice."""
        if node.localName == 'AlternateContent':
            node = next((n for n in (kid(node, MC, 'Choice') or node).childNodes if n.nodeType == n.ELEMENT_NODE), node)
        props = next((n for n in node.getElementsByTagNameNS(P, 'cNvPr')), None) if node.nodeType == node.ELEMENT_NODE else None
        return (props.getAttribute('name'), props.getAttribute('descr'), node) if props else ('', '', node)

    def spots(self, number):
        """Where a slide wants a page: [(file or None, place, shape)]. file: from {{html:file}}, None: a page is there already."""
        part, found = self.slides[number - 1], []
        for node in self.tree(number).childNodes:
            name, words, shape = self._shape(node)
            text = said(shape) if shape.localName == 'sp' else ''
            mark = MARK.match(text) or MARK.match(words)
            if mark or name == AREA:
                place = self._box(shape, part)
                if place:
                    found.append((mark[1] if mark else None, place, node))
        return found

    def around(self, number, box):
        """What has to be said of the shapes of a slide that share the place of its page."""
        shapes, above, below = [self._shape(n) for n in self.tree(number).childNodes], [], []
        mine = [i for i, (name, words, shape) in enumerate(shapes) if name in OWN or MARK.match(words) or MARK.match(said(shape))]
        for i, (name, _, shape) in enumerate(shapes):
            at, text = name and i not in mine and self._box(shape, self.slides[number - 1]), ' '.join(said(shape, ' ').split())
            if at and all(at[k] < box[k] + box[k + 2] and box[k] < at[k] + at[k + 2] for k in (0, 1)):
                if mine and i > mine[-1]:
                    above.append(name)
                elif text:
                    below.append(f'"{text[:40]}"')
        return ['PowerPoint for Mac does not show in the show what stands above a page: ' + ', '.join(above)] * bool(above) \
            + ['covers what the slide says there: ' + ', '.join(below)] * bool(below)

    def title(self, number):
        for shape in self.tree(number).getElementsByTagNameNS(P, 'sp'):
            if any(ph.getAttribute('type') in ('title', 'ctrTitle') for ph in shape.getElementsByTagNameNS(P, 'ph')):
                return ' '.join(said(shape).split())
        return ''

    def hidden(self, number):
        return self.dom(self.slides[number - 1]).documentElement.getAttribute('show') in ('0', 'false')

    def notes(self, number):
        """What the speaker has written under a slide."""
        part = self.linked(self.slides[number - 1], R + '/notesSlide')
        for shape in self.dom(part).getElementsByTagNameNS(P, 'sp') if part else ():
            if any(ph.getAttribute('type') == 'body' for ph in shape.getElementsByTagNameNS(P, 'ph')):
                return '\n'.join(said(line) for line in shape.getElementsByTagNameNS(A, 'p')).strip()
        return ''

    def text(self, number):
        return ' '.join(said(self.tree(number), ' ').split())

    def links(self, number):
        """What a click does on a slide: [((left, top, width, height), address or None, slide or None)]."""
        part, found, jumps = self.slides[number - 1], [], dict(nextslide=number + 1, previousslide=number - 1, firstslide=1, lastslide=len(self.slides))
        for click in self.tree(number).getElementsByTagNameNS(A, 'hlinkClick'):
            shape, action, rid = click.parentNode, click.getAttribute('action'), click.getAttributeNS(R, 'id')
            while shape.parentNode.localName not in ('spTree', 'grpSp', 'Choice', 'Fallback'):
                shape = shape.parentNode
            rel = self.rel(part, rid) if rid else None
            href, to = rel.getAttribute('Target') if rel else '', self.target(part, rel) if rel else ''
            href = href if re.match(r'(https?|mailto):', href, re.I) else None
            slide = None if href else self.slides.index(to) + 1 if to in self.slides else jumps.get(action.partition('jump=')[2])
            place = self._box(shape, part) if href or 0 < (slide or 0) <= len(self.slides) else None
            while place and shape.parentNode.localName == 'grpSp':      # in a group, places are in the group's own measure
                shape = shape.parentNode
                inner = kid(kid(shape, P, 'grpSpPr'), A, 'xfrm')
                if inner:
                    (x, y, w, h), at, size = self._box(shape, part), kid(inner, A, 'chOff'), kid(inner, A, 'chExt')
                    kx, ky = w / (int(size.getAttribute('cx')) or 1), h / (int(size.getAttribute('cy')) or 1)
                    place = x + (place[0] - int(at.getAttribute('x'))) * kx, y + (place[1] - int(at.getAttribute('y'))) * ky, place[2] * kx, place[3] * ky
            if place:
                found.append((place, href, slide))
        return found

    def resize(self, width, height):
        """Another slide size; what is on masters, layouts and slides keeps its proportion."""
        if not all(72 * PT <= v <= 4032 * PT for v in (width, height)):
            raise ValueError('a slide is 72 to 4032 points wide and high')
        factor = {'x': width / self.width, 'y': height / self.height}
        size = kid(self.pres, P, 'sldSz')
        for key, value in (('cx', width), ('cy', height)):
            size.setAttribute(key, str(value))
        if size.hasAttribute('type'):
            size.removeAttribute('type')
        masters = self.linked(self.main, R + '/slideMaster', every=True)
        for part in masters + [n for m in masters for n in self.linked(m, R + '/slideLayout', every=True)] + self.slides:
            for node in [n for tag in ('off', 'ext', 'chOff', 'chExt') for n in self.dom(part).getElementsByTagNameNS(A, tag)]:
                for key in [k for k in ('x', 'y', 'cx', 'cy') if node.hasAttribute(k)]:
                    node.setAttribute(key, str(round(int(node.getAttribute(key)) * factor[key[-1]])))
        self.width, self.height = width, height

    def add_slide(self, after=None):
        """An empty slide behind another one (or at the end), on the blank layout of that one's master. Returns its number."""
        after = len(self.slides) if after is None else after
        near = self.linked(self.slides[after - 1], R + '/slideLayout') if self.slides else None
        master = self.linked(near, R + '/slideMaster') if near else self.linked(self.main, R + '/slideMaster')
        layouts = [(self.dom(n).documentElement, n) for n in self.linked(master, R + '/slideLayout', every=True)]
        layout = min(layouts, key=lambda l: (l[0].getAttribute('type') != 'blank', len(l[0].getElementsByTagNameNS(P, 'ph'))))[1]
        part = self.put(self.free('ppt/slides/slide%d.xml'), (
            f'<p:sld xmlns:a="{A}" xmlns:r="{R}" xmlns:p="{P}"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>').encode(), PML + 'slide+xml')
        self.link(part, R + '/slideLayout', layout)
        listing = kid(self.pres, P, 'sldIdLst')
        if listing is None:
            listing = self.pres.ownerDocument.createElementNS(P, 'p:sldIdLst')
            self.pres.insertBefore(listing, next(n for n in self.pres.childNodes if n.localName in ('sldSz', 'notesSz')))
        entry = self.pres.ownerDocument.createElementNS(P, 'p:sldId')
        number = str(max([255] + [int(s.getAttribute('id')) for s in kids(listing, P, 'sldId')]) + 1)
        entry.setAttribute('id', number)
        entry.setAttributeNS(R, 'r:id', self.link(self.main, R + '/slide', part))
        old = kids(listing, P, 'sldId')
        before = old[after - 1] if old else None
        listing.insertBefore(entry, before.nextSibling if before else None)
        for member in [n for n in self.pres.getElementsByTagNameNS(P14, 'sldId') if before and n.getAttribute('id') == before.getAttribute('id')]:
            node = member.ownerDocument.createElementNS(P14, 'p14:sldId')       # it goes into the section of the slide before it
            node.setAttribute('id', number)
            member.parentNode.insertBefore(node, member.nextSibling)
        self.slides.insert(after, part)
        return after + 1

    def place(self, number, words, still, first=None, html=None, box=None):
        """Puts a page on a slide: still and first are pictures (jpg bytes), html the document of the content block
        (None: the slide gets the picture only). box: its place; the page takes over that of the shape in it."""
        part = self.slides[number - 1]
        box = box or (0, 0, self.width, self.height)
        rid = self.link(part, R + '/image', self.put(self.free('ppt/media/page%d.jpg'), still))
        early = self.link(part, R + '/image', self.put(self.free('ppt/media/page%d.jpg'), first)) if html and first else rid
        block = None
        if html:
            web = self.free('ppt/webextensions/webextension%d.xml')
            block = self.link(part, WEB, web)
            self.put(web, b'', 'application/vnd.ms-office.webextension+xml')
            self.data[web] = web_part(html, self.link(web, R + '/image', self.target(part, self.rel(part, early))))
        sid = self.free_id(number)
        self.draw(number, _shapes(sid, box, words, early, rid, block), box, cue=(sid + 2, sid + 3) if html else None)

    def free_id(self, number):
        return max(int(n.getAttribute('id') or 0) for n in self.tree(number).ownerDocument.getElementsByTagNameNS(P, 'cNvPr')) + 1

    def draw(self, number, shapes, box, ground=None, cue=None):
        """Puts shapes (XML) on a slide where a page or the shape that asks for one is; what an earlier build put there goes.
        ground: the fill of the slide itself."""
        tree = self.tree(number)
        old = [n for n in tree.childNodes if self._shape(n)[0] in OWN]
        old += [n for _, place, n in self.spots(number) if place == box and n not in old]
        spot = next((n for n in tree.childNodes if n in old), kid(tree, P, 'extLst'))
        gone = {n.getAttribute('id') for o in old for n in o.getElementsByTagNameNS(P, 'cNvPr')}
        spaces, slide = {'xmlns:p': P, 'xmlns:a': A, 'xmlns:r': R}, tree.ownerDocument
        space = ' '.join(f'{k}="{v}"' for k, v in spaces.items())
        for node in minidom.parseString(f'<x {space}>{"".join(shapes)}</x>'.encode('utf-8')).documentElement.childNodes:
            node = tree.insertBefore(slide.importNode(node, True), spot)
            for name, value in spaces.items():
                node.setAttribute(name, value)
        for node in old:
            tree.removeChild(node)
        if ground:
            for node in kids(tree.parentNode, P, 'bg'):
                tree.parentNode.removeChild(node)
            tree.parentNode.insertBefore(slide.importNode(minidom.parseString(f'<p:bg {space}><p:bgPr>{ground}<a:effectLst/></p:bgPr></p:bg>').documentElement, True), tree.parentNode.firstChild)
        self._timing(slide.documentElement, gone, cue)

    def _timing(self, slide, gone, cue):
        """The slide's own animations stay; for the content block the cue of the picture on top joins them."""
        plain = None
        for node in list(slide.childNodes):
            times = [node] if node.localName == 'timing' else node.getElementsByTagNameNS(P, 'timing') if node.localName == 'AlternateContent' else []
            if not times:
                continue
            slide.removeChild(node)
            fall = kid(node, MC, 'Fallback')
            plain = node if fall is None or f'"{NEW}"' not in node.toxml() else kid(fall, P, 'timing')
        if plain is not None:       # nothing may point at shapes that are gone, and no list may be left empty
            for spot in [s for s in plain.getElementsByTagName('*') if s.getAttribute('spid') in gone]:
                while spot is not plain and spot.parentNode and (not re.match('seq|par|excl|bld', spot.localName) or len([n for n in spot.parentNode.childNodes if n.namespaceURI]) == 1):
                    spot = spot.parentNode
                if spot is plain:
                    plain = None
                elif spot.parentNode:
                    spot.parentNode.removeChild(spot)
        if plain is not None and not plain.getElementsByTagNameNS(P, 'childTnLst'):
            plain = None            # what PowerPoint writes for a slide without an animation
        if cue:
            live = (plain or minidom.parseString(NO_TIMING).documentElement).cloneNode(True)
            for root in [live] if live.localName == 'timing' else live.getElementsByTagNameNS(P, 'timing'):
                ids = [int(n.getAttribute('id') or 0) for n in root.getElementsByTagNameNS(P, 'cTn')]
                holder = kid(root, P, 'tnLst', 'par', 'cTn', 'childTnLst')
                holder.appendChild(holder.ownerDocument.importNode(minidom.parseString(_cue(max(ids) + 1, *cue)).documentElement, True))
            both = minidom.parseString(_choice('', '')).documentElement
            kid(both, MC, 'Choice').appendChild(both.ownerDocument.importNode(live, True))
            if plain is not None:
                kid(both, MC, 'Fallback').appendChild(both.ownerDocument.importNode(plain, True))
            plain = both
        if plain is not None:
            slide.insertBefore(slide.ownerDocument.importNode(plain, True), kid(slide, P, 'extLst'))

    # ------------------------------------------------ the host for Windows

    def tags(self, part):
        """{NAME: value} of the tags of a slide or, with self.main, of the presentation."""
        name = self.linked(part, R + '/tags')
        return {t.getAttribute('name').upper(): t.getAttribute('val') for t in kids(self.dom(name).documentElement, P, 'tag')} if name else {}

    def tag(self, part, name, value):
        where = self.linked(part, R + '/tags')
        if not where:
            where = self.put(self.free('ppt/tags/tag%d.xml'), f'<p:tagLst xmlns:p="{P}"/>'.encode(), PML + 'tags+xml')
            root = self.dom(part).documentElement
            holder = root if part == self.main else kid(root, P, 'cSld')
            data = kid(holder, P, 'custDataLst')
            if data is None:
                data = root.ownerDocument.createElementNS(P, 'p:custDataLst')
                before = ('sldMasterIdLst', 'notesMasterIdLst', 'handoutMasterIdLst', 'sldIdLst', 'sldSz', 'notesSz', 'smartTags',
                          'embeddedFontLst', 'custShowLst', 'photoAlbum', 'bg', 'spTree')
                last = [n for n in holder.childNodes if n.localName in before][-1]
                holder.insertBefore(data, last.nextSibling)
            node = root.ownerDocument.createElementNS(P, 'p:tags')
            node.setAttributeNS(R, 'r:id', self.link(part, R + '/tags', where))
            data.appendChild(node)
        root = self.dom(where).documentElement
        node = next((t for t in kids(root, P, 'tag') if t.getAttribute('name').upper() == name), None)
        if value is None:
            if node is not None:
                root.removeChild(node)
            return
        if node is None:
            node = root.appendChild(root.ownerDocument.createElementNS(P, 'p:tag'))
        node.setAttribute('name', name)
        node.setAttribute('val', str(value))

    def pages(self):
        """The pages an earlier build put in: {slide number: {html, w, h, settle, bg}} (their harness is still in them)."""
        for name in self.linked(self.main, XML, every=True):
            raw = self.read(name)
            if HOST.encode() not in raw:
                continue
            rows = []
            for page in ElementTree.fromstring(raw).iter('{%s}page' % HOST):
                field = {n.tag.split('}')[1]: n.text or '' for n in page}
                rows.append({'html': field.get('htmlm') or field.get('html', ''), 'w': int(field.get('w') or 1280), 'h': int(field.get('h') or 720),
                             'settle': int(field.get('settle') or 1500), 'bg': int(field.get('bg') or 0xFFFFFF)})
            numbers = {i: int(self.tags(s).get('HTMLPAGE') or 0) for i, s in enumerate(self.slides, 1)}
            return {i: rows[n - 1] for i, n in numbers.items() if 0 < n <= len(rows)}
        return {}

    def picture(self, number):
        """The picture that an earlier build gave the page of a slide, None without one."""
        part = self.slides[number - 1]
        found = [b.getAttributeNS(R, 'embed') for file, _, shape in self.spots(number) if not file for b in shape.getElementsByTagNameNS(A, 'blip')]
        rel = self.rel(part, found[-1]) if found else None      # the topmost one is the finished look
        return self.read(self.target(part, rel)) if rel else None

    def ours(self):
        """Has this tool written the deck, now or in an earlier version?"""
        return self.tags(self.main).get('INLINEHTML') == '1'

    def about(self, name):
        """The property of the document of that name (title, modified ...): its node in a list, which is empty without one."""
        core = self.linked('', PR + '/metadata/core-properties')
        return self.dom(core).getElementsByTagNameNS('*', name) if core else []

    def foreign_macros(self):
        """Macros of a person: a project in a deck that is not ours, or a module that somebody has added to one that is."""
        project = self.linked(self.main, VBA)
        return bool(project) and (not self.ours() or bool(modules(self.read(project)) - modules((ASSETS / 'vbaProject.bin').read_bytes())))

    def host(self, pages):
        """The host and its pages: {slide number: {html, w, h, settle, bg}}. Without pages it leaves the file."""
        if not pages:
            for part, kinds in ((self.main, (VBA, XML)), ('', (UI,))):
                for rel in [r for r in kids(self.rels(part), PR, 'Relationship') if r.getAttribute('Type') in kinds]:
                    if rel.getAttribute('Type') != XML or HOST.encode() in self.read(self.target(part, rel)):
                        rel.parentNode.removeChild(rel)
            for part in [self.main] + self.slides:
                for name in [n for n in self.tags(part) if n.startswith(('HTML', 'INLINEHTML'))]:
                    self.tag(part, name, None)
            self.tag(self.main, 'INLINEHTML', 0)
            return
        project = self.linked(self.main, VBA) or 'ppt/vbaProject.bin'
        self.put(project, (ASSETS / 'vbaProject.bin').read_bytes())
        if not self.linked(self.main, VBA):
            self.link(self.main, VBA, project)
        if not self.linked('', UI):
            # PowerPoint for Windows calls InlineHtml_OnLoad when the file opens with macros allowed
            self.link('', UI, self.put('customUI/customUI14.xml', (
                b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<customUI xmlns="http://schemas.microsoft.com/office/2009/07/customui" '
                b'onLoad="InlineHtml_OnLoad"><ribbon/></customUI>')))
        rows = ''.join(f'<page><bg>{p["bg"]}</bg><w>{p["w"]}</w><h>{p["h"]}</h><settle>{p["settle"]}</settle><html/>'
                       f'<htmlm>{escape(NOT_XML.sub(chr(0xFFFD), p["html"]), quote=False)}</htmlm></page>' for _, p in sorted(pages.items()))
        data = (f'<?xml version="1.0" encoding="UTF-8"?>\n<inlineHtml xmlns="{HOST}" generator="PPHTML-BD https://github.com/Krocean/PPHTML-BD">'
                f'{rows}</inlineHtml>').encode('utf-8')
        item = next((n for n in self.linked(self.main, XML, every=True) if HOST.encode() in self.read(n)), None)
        if not item:
            item = self.free('customXml/item%d.xml')
            self.link(self.main, XML, item)
            props = self.put(self.free('customXml/itemProps%d.xml'), (
                f'<ds:datastoreItem xmlns:ds="{O}officeDocument/2006/customXml" ds:itemID="{{{str(uuid.uuid4()).upper()}}}"><ds:schemaRefs>'
                f'<ds:schemaRef ds:uri="{HOST}"/></ds:schemaRefs></ds:datastoreItem>').encode(), 'application/vnd.openxmlformats-officedocument.customXmlProperties+xml')
            self.link(item, R + '/customXmlProps', props)
        self.put(item, data)
        self.tag(self.main, 'INLINEHTML', 1)
        order = {slide: n for n, slide in enumerate(sorted(pages), 1)}
        for number, part in enumerate(self.slides, 1):
            if number in order or 'HTMLPAGE' in self.tags(part):
                self.tag(part, 'HTMLPAGE', order.get(number))

    # ------------------------------------------------ writing

    def save(self, out, title=None, thumbnail=None):
        types = self.dom('[Content_Types].xml').documentElement
        self._type(types, 'Override', 'PartName', '/' + self.main, 'application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml' if self.linked(self.main, VBA) else PML + 'presentation.main+xml')
        if thumbnail:
            root = self.rels('')
            for rel in [r for r in kids(root, PR, 'Relationship') if r.getAttribute('Type') == PR + '/metadata/thumbnail']:
                root.removeChild(rel)
            self.link('', PR + '/metadata/thumbnail', self.put('docProps/thumbnail.jpeg', thumbnail))
        now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        for name, value in {'lastModifiedBy': ME, 'modified': now, **({} if title is None else {'title': NOT_XML.sub('', title), 'created': now})}.items():
            for node in self.about(name):
                for text in list(node.childNodes):
                    node.removeChild(text)
                node.appendChild(node.ownerDocument.createTextNode(value))
        for part in self.slides:        # links of a slide to pictures, blocks and tags that it no longer shows
            used = set(re.findall(r'\br:\w+="([^"]+)"', self.read(part).decode('utf-8')))
            for rel in kids(self.rels(part), PR, 'Relationship'):
                if rel.getAttribute('Type') in (R + '/image', WEB) and rel.getAttribute('Id') not in used:
                    rel.parentNode.removeChild(rel)
        keep, look = ['[Content_Types].xml'], ['']      # what nothing leads to leaves the file
        while look:
            part = look.pop()
            if base(part)[1] in self:
                keep.append(base(part)[1])
                for rel in kids(self.rels(part), PR, 'Relationship'):
                    name = self.target(part, rel)
                    if rel.getAttribute('TargetMode') != 'External' and name in self and name not in keep:
                        keep.append(name)
                        look.append(name)
        for node in [t for t in kids(types, CT, 'Override') if t.getAttribute('PartName').lstrip('/') not in keep]:
            types.removeChild(node)
        out = Path(out)
        draft = out.with_name(f'.{out.stem}-{uuid.uuid4().hex[:6]}.tmp')
        try:
            with ZipFile(draft, 'w', ZIP_DEFLATED) as file:
                for name in keep:
                    if name in self.data or name in self.doms:
                        entry = ZipInfo(name, time.localtime()[:6])
                        entry.external_attr = 0o600 << 16
                        packed = name.rsplit('.', 1)[-1].lower() in ('jpg', 'jpeg', 'png', 'gif', 'mp4', 'm4a', 'mp3')
                        file.writestr(entry, self.read(name), ZIP_STORED if packed else ZIP_DEFLATED)
                    else:               # in pieces: a deck can carry a video of hundreds of megabytes
                        with self.zip.open(name) as a, file.open(self.info[name], 'w') as b:
                            shutil.copyfileobj(a, b, 1 << 20)
            self.zip.close()            # Windows does not replace a file that is open here
            draft.replace(out)
        except PermissionError as error:
            raise ValueError(f'{out}: {error.strerror}. If the presentation is open in PowerPoint, close it there and run again') from None
        finally:
            draft.unlink(missing_ok=True)
        return out
