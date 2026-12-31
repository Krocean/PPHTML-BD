#!/usr/bin/env python3
"""pack_one.py job.json : one .pptm that runs in PowerPoint for Windows and in PowerPoint for Mac.

On every slide, from back to front:
  background   the finished still of the slide; on the first slide the first moment of its opening (dark). Windows shows
               it until the live page is there.
  htmlArea     the interactive content block (PowerPoint for Mac, and Windows with macros blocked). The Windows host
               hides it during the show and puts its own browser over the same area. A PowerPoint that does not know
               the block gets the still picture instead (mc:Fallback). The third name in Requires is one of 2026
               (NEW below): PowerPoint for Windows without interactive content would show an error in place of the
               block, and the versions that have none are older than that name. PowerPoint for Mac 16.115 knows it.
  still        the same still on top. It has an entrance effect whose trigger lies outside the slide, so it is seen in
               the editing view and in the thumbnails, and never in the show.
Windows gets ONE page for the whole show: every slide carries the tag HtmlPage=1, and the area of slide n is a little
taller than the slide (step points per slide, below the slide's edge). The host fits the page to the area, so the page
reads the number of the slide from the height of its window. Turning a slide loads, swaps and compiles nothing.

job: { out, title, one: html of the Windows page (or pages: [html, ...] for one page per slide), background "#rrggbb",
       step: 6, slides: [{ title, summary, block: html, still: jpg, first: jpg or png shown before the block draws,
       ground: true = that picture is the background of the slide, too (of the still only the editing view knows then), notes: what the speaker reads, a line = a paragraph }],
       cover: jpg, the small picture that the computer shows for the file }
"""
import hashlib, html, io, json, os, posixpath, re, sys, uuid, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
SKILL = Path(os.environ.get('PPHTML', '/home/user/PPHTML-BD'))
sys.path.insert(0, str(SKILL / 'scripts')); sys.dont_write_bytecode = True
import native_slides as N   # noqa: E402
import page_prep            # noqa: E402
import portable_pptm as P   # noqa: E402

W, H, PT = 12192000, 6858000, 12700
NEW = 'http://schemas.microsoft.com/office/word/2026/wordml/icanvas'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def attr(s): return html.escape(str(s), quote=True)


def picture(sid, name, words, rid, below=0, macro=False, area=H):
    """A picture of the size of the slide; below: EMU by which its frame is taller (the still keeps its shape)."""
    act = ''.join(f'<a:{k} r:id="" action="{P.MACRO}"/>' for k in ('hlinkClick', 'hlinkHover')) if macro else ''
    b = f' b="{round(below / (area + below) * 100000)}"' if below else ''
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{name}" descr="{attr(words)}">{act}</p:cNvPr><p:cNvPicPr/><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect{b}/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{W}" cy="{area + below}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def never(target, trigger):
    """The entrance of shape `target` on a click on shape `trigger`: hidden from the start of the show on."""
    t = f'<p:tgtEl><p:spTgt spid="{trigger}"/></p:tgtEl>'
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" restart="whenNotActive" fill="hold" evtFilter="cancelBubble" nodeType="interactiveSeq"><p:stCondLst><p:cond evt="onClick" delay="0">{t}</p:cond></p:stCondLst>'
            '<p:endSync evt="end" delay="0"><p:rtn val="all"/></p:endSync><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="5" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr><p:cTn id="6" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{target}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par>'
            f'</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:nextCondLst><p:cond evt="onClick" delay="0">{t}</p:cond></p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


def leave(target, wait, dur):
    """The still on top fades by itself after `wait` ms (for a trial on the first slide)."""
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:par><p:cTn id="5" presetID="10" presetClass="exit" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="{wait}"/></p:stCondLst><p:childTnLst>'
            f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="6" dur="{dur}"/><p:tgtEl><p:spTgt spid="{target}"/></p:tgtEl></p:cBhvr></p:animEffect>'
            f'<p:set><p:cBhvr><p:cTn id="7" dur="1" fill="hold"><p:stCondLst><p:cond delay="{dur - 1}"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{target}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="hidden"/></p:to></p:set>'
            '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
            '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


def slide_xml(s, below, block):
    words = s['title'] + ('. ' + s['summary'] if s.get('summary') else '')
    pic = picture(4, 'htmlArea', words, 'rIdFirst' if s.get('ground') else 'rIdStill', below, macro=True)
    if block:
        area = (f'<mc:AlternateContent xmlns:mc="{N.MC}" xmlns:we="{N.WE}" xmlns:pca="{N.PCA}" xmlns:new="{NEW}"><mc:Choice Requires="we pca new"><p:graphicFrame>'
                f'<p:nvGraphicFramePr><p:cNvPr id="4" name="htmlArea" descr="{attr(words)}"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
                f'<p:xfrm><a:off x="0" y="0"/><a:ext cx="{W}" cy="{H + below}"/></p:xfrm><a:graphic><a:graphicData uri="{N.WE}"><we:webextensionref r:id="rIdBlock"/></a:graphicData></a:graphic></p:graphicFrame></mc:Choice>'
                f'<mc:Fallback>{pic}</mc:Fallback></mc:AlternateContent>')
    else:
        area = pic
    top = s.get('top', 'never')
    trig = '' if top != 'never' else (f'<p:sp><p:nvSpPr><p:cNvPr id="6" name="off"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{-40 * PT}" y="0"/><a:ext cx="{PT}" cy="{PT}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr></p:sp>')
    still = '' if top == 'none' else picture(5, 'still', words, 'rIdStill') if not s.get('topBox') else picture(5, 'still', words, 'rIdStill').replace(f'<a:ext cx="{W}" cy="{H}"/>', f'<a:ext cx="{s["topBox"][0] * PT}" cy="{s["topBox"][1] * PT}"/>')
    timing = never(5, 6) if top == 'never' else leave(5, *s['leave']) if top == 'leave' else ''
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<p:sld xmlns:p="{N.P}" xmlns:a="{N.A}" xmlns:r="{N.R}"><p:cSld>'
            f'<p:bg><p:bgPr><a:blipFill dpi="0" rotWithShape="1"><a:blip r:embed="{'rIdFirst' if s.get('ground') else 'rIdStill'}"/><a:srcRect/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>'
            '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'{area}{still}{trig}</p:spTree><p:custDataLst><p:tags r:id="rIdHostTag"/></p:custDataLst></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>{timing}</p:sld>').encode('utf-8')


def rels_xml(rows):
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + ''.join(f'<Relationship Id="{i}" Type="{t}" Target="{g}"/>' for i, t, g in rows) + '</Relationships>').encode('utf-8')


# ---------- what the speaker reads ----------
OPEN = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<p:%s xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="' + REL + '" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld>')
TREE = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '<p:sp><p:nvSpPr><p:cNvPr id="2" name="슬라이드 이미지"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"%s/></p:nvPr></p:nvSpPr><p:spPr>%s</p:spPr></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="3" name="메모"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body"%s/></p:nvPr></p:nvSpPr><p:spPr>%s</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/>%s</p:txBody></p:sp></p:spTree></p:cSld>')
PLACE = '<a:xfrm><a:off x="685800" y="%d"/><a:ext cx="5486400" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
LEVEL = ('<a:lvl%dpPr marL="%d" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="1" hangingPunct="1"><a:defRPr sz="1200" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill>'
         '<a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl%dpPr>')
def paragraphs(text):
    return ''.join('<a:p><a:r><a:rPr lang="ko-KR"/><a:t>' + html.escape(t, quote=False) + '</a:t></a:r></a:p>' if t.strip() else '<a:p><a:endParaRPr lang="ko-KR"/></a:p>' for t in text.strip().split('\n'))
def notes_into(parts, notes):
    """A notes page for every slide, and the master they need (with a theme of its own: PowerPoint wants one for every master). Returns the overrides for [Content_Types].xml"""
    edge = '<a:noFill/><a:ln w="12700"><a:solidFill><a:prstClr val="black"/></a:solidFill></a:ln>'; new = {}; rel = 'ppt/_rels/presentation.xml.rels'
    new['ppt/notesMasters/notesMaster1.xml'] = (OPEN % 'notesMaster').replace('<p:cSld>', '<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>') + TREE % (' idx="2"', PLACE % (1143000, 3086100) + edge, ' sz="quarter" idx="3"', PLACE % (4400550, 3600450), paragraphs('메모')) + (
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:notesStyle>' + ''.join(LEVEL % (n, (n - 1) * 457200, n) for n in range(1, 10)) + '</p:notesStyle></p:notesMaster>')
    new['ppt/notesMasters/_rels/notesMaster1.xml.rels'] = rels_xml([('rId1', REL + '/theme', '../theme/theme2.xml')]); new['ppt/theme/theme2.xml'] = parts['ppt/theme/theme1.xml']; assert 'ppt/theme/theme2.xml' not in parts
    for n, t in enumerate(notes, 1):
        new[f'ppt/notesSlides/notesSlide{n}.xml'] = OPEN % 'notes' + TREE % ('', '', ' idx="1"', '', paragraphs(t)) + '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'
        new[f'ppt/notesSlides/_rels/notesSlide{n}.xml.rels'] = rels_xml([('rId1', REL + '/notesMaster', '../notesMasters/notesMaster1.xml'), ('rId2', REL + '/slide', f'../slides/slide{n}.xml')])
    new[rel] = parts[rel].replace(b'</Relationships>', f'<Relationship Id="rIdNotes" Type="{REL}/notesMaster" Target="notesMasters/notesMaster1.xml"/></Relationships>'.encode()); show = parts['ppt/presentation.xml']; assert show.count(b'</p:sldMasterIdLst>') == 1 and b'notesMasterIdLst' not in show
    new['ppt/presentation.xml'] = show.replace(b'</p:sldMasterIdLst>', b'</p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rIdNotes"/></p:notesMasterIdLst>')
    parts.update({k: v if isinstance(v, bytes) else v.encode('utf-8') for k, v in new.items()}); kind = 'application/vnd.openxmlformats-officedocument.'
    return ''.join(f'<Override PartName="/{k}" ContentType="{kind}{t}+xml"/>' for k, t in [('ppt/notesMasters/notesMaster1.xml', 'presentationml.notesMaster'), ('ppt/theme/theme2.xml', 'theme')] + [(f'ppt/notesSlides/notesSlide{n}.xml', 'presentationml.notesSlide') for n in range(1, len(notes) + 1)])


def ole(colour):
    r, g, b = (int(colour.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)); return r | g << 8 | b << 16


def same_ids(job, docs):
    """The ids inside the file come from what is in it: the same deck gives the same file, a changed one has other ids."""
    h = hashlib.sha256(json.dumps({k: v for k, v in job.items() if k != 'out'}, sort_keys=True, ensure_ascii=False).encode('utf-8')); n = [0]
    for f in [*docs, *(s[k] for s in job['slides'] for k in ('block', 'still', 'first') if s.get(k))]: h.update(Path(f).read_bytes())
    def one_more(): n[0] += 1; return uuid.UUID(bytes=hashlib.sha256(h.digest() + n[0].to_bytes(4, 'big')).digest()[:16], version=4)
    uuid.uuid4 = one_more


def web_part(doc):
    """As native_slides.py makes it, but every letter stays a letter: there a letter that is not ASCII becomes six (\\uXXXX), and a page may only have so many (deck.mjs: LIMIT, dense)."""
    keep = json.dumps
    try: json.dumps = lambda x, **k: keep(x, **{**k, 'ensure_ascii': False}); return N._web_part(doc, 'rId1')
    finally: json.dumps = keep


def main():
    job = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')); slides = job['slides']; total = len(slides); step = job.get('step', 6)
    out = Path(job['out']); one = job.get('one'); docs = [one] if one else job['pages']; same_ids(job, docs); deck = uuid.uuid4().hex[:12]
    listing = [{'n': i, 'title': s['title']} for i, s in enumerate(slides, 1)]
    read = lambda f: page_prep.skeleton(Path(f).read_text(encoding='utf-8'))
    data = P.host_data([(ole(job.get('background', '#000000')), P.windows_page(read(f), {'id': deck, 'n': i, 'total': total, 'slides': listing})) for i, f in enumerate(docs, 1)])
    host = {'slides': {n: 1 if one else n for n in range(1, total + 1)}, 'data': data}
    base = out.with_suffix('.base'); P.make_base(P.ASSETS / 'portable-template.pptx', base, [(s['title'], s.get('summary', ''), b'') for s in slides], {n: [] for n in range(1, total + 1)}, host)
    parts = {}
    with zipfile.ZipFile(base) as z:
        for n in z.namelist():
            if not re.match(r'ppt/(slides/|media/portable-preview)', n): parts[n] = z.read(n)
        layout = re.search(r'Target="(\.\./slideLayouts/[^"]+)"', z.read('ppt/slides/_rels/slide1.xml.rels').decode())[1]
    base.unlink()
    types = parts['[Content_Types].xml'].decode('utf-8'); extra = ''
    # PowerPoint for Windows with macros blocked, a slow computer: between two pages its own slide is seen for a moment before its picture has been read: then it is the ground of the master that stands there, and that was white
    m = parts['ppt/slideMasters/slideMaster1.xml'].decode('utf-8'); dark = re.sub(r'<p:bg>.*?</p:bg>', '<p:bg><p:bgPr><a:solidFill><a:srgbClr val="' + job.get('background', '#000000').strip('#') + '"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>', m, count=1, flags=re.S); assert dark != m; parts['ppt/slideMasters/slideMaster1.xml'] = dark.encode('utf-8')
    # nothing of the slide is drawn over the live page of the Windows host (it would export the still on top at every start)
    tag = parts['ppt/tags/tag1.xml'].decode('utf-8'); assert 'INLINEHTML' in tag; parts['ppt/tags/tag1.xml'] = re.sub(r'(<p:tag name="INLINEHTML"[^>]*/>)', r'\1<p:tag name="HTMLOVER" val="0"/>', tag).encode('utf-8'); assert b'HTMLOVER' in parts['ppt/tags/tag1.xml']
    noted = any(s.get('notes') for s in slides); extra += notes_into(parts, [s.get('notes', '') for s in slides]) if noted else ''
    for n, s in enumerate(slides, 1):
        below = round(s.get('below', (n - 1) * step) * PT) if one or 'below' in s else 0
        still, first = Path(s['still']), Path(s.get('first') or s['still']); parts[f'ppt/media/still{n}{still.suffix}'] = still.read_bytes()
        rows = [('rIdLayout', REL + '/slideLayout', layout), ('rIdStill', REL + '/image', f'../media/still{n}{still.suffix}'), ('rIdHostTag', REL + '/tags', f'../tags/tag{n + 1}.xml')]
        if noted: rows.append(('rIdNotes', REL + '/notesSlide', f'../notesSlides/notesSlide{n}.xml'))
        if s.get('block'):
            doc = page_prep.plain_document(read(s['block'])); doc = N.add_shim(doc, f'{deck}:{n}'); doc = re.sub(r'^(\s*<!DOCTYPE html>\s*)+', '<!DOCTYPE html>\n', doc, flags=re.I)
            same = first == still; name = f'still{n}{still.suffix}' if same else f'first{n}{first.suffix}'
            if not same: parts['ppt/media/' + name] = first.read_bytes()
            parts[f'ppt/webextensions/webextension{n}.xml'] = web_part(doc)
            parts[f'ppt/webextensions/_rels/webextension{n}.xml.rels'] = rels_xml([('rId1', REL + '/image', '../media/' + name)])
            rows.append(('rIdBlock', N.WEB_REL, f'../webextensions/webextension{n}.xml'))
            if s.get('ground'): rows.append(('rIdFirst', REL + '/image', '../media/' + name))
            extra += f'<Override PartName="/ppt/webextensions/webextension{n}.xml" ContentType="{N.WEB_TYPE}"/>'
        parts[f'ppt/slides/slide{n}.xml'] = slide_xml(s, below, bool(s.get('block'))); parts[f'ppt/slides/_rels/slide{n}.xml.rels'] = rels_xml(rows)
    if job.get('cover'):
        parts['docProps/thumbnail.jpeg'] = Path(job['cover']).read_bytes(); r = parts['_rels/.rels'].decode('utf-8')
        if 'metadata/thumbnail' not in r: parts['_rels/.rels'] = r.replace('</Relationships>', '<Relationship Id="rIdThumb" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail" Target="docProps/thumbnail.jpeg"/></Relationships>').encode('utf-8')
    for ext, kind in (('jpg', 'image/jpeg'), ('jpeg', 'image/jpeg'), ('png', 'image/png')):
        if f'Extension="{ext}"' not in types: extra = f'<Default Extension="{ext}" ContentType="{kind}"/>' + extra
    parts['[Content_Types].xml'] = types.replace('</Types>', extra + '</Types>').encode('utf-8')
    core = parts.get('docProps/core.xml', b'').decode('utf-8')
    if core and job.get('title'): core = re.sub(r'<dc:title>.*?</dc:title>|<dc:title/>', '<dc:title>' + html.escape(job['title']) + '</dc:title>', core, flags=re.S); parts['docProps/core.xml'] = core.encode('utf-8')
    tmp = out.with_suffix('.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in ['[Content_Types].xml'] + [k for k in parts if k != '[Content_Types].xml']:
            i = zipfile.ZipInfo(n, (2026, 12, 28, 0, 0, 0)); i.external_attr = 0o600 << 16  # the same deck gives the same file, byte for byte
            z.writestr(i, parts[n], zipfile.ZIP_STORED if re.search(r'\.(jpg|jpeg|png)$', n) else zipfile.ZIP_DEFLATED, 9)
    check(tmp); os.replace(tmp, out)
    print(f'{out.name}: {total} slides, one file for Windows and Mac, {out.stat().st_size / 1048576:.1f} MB')


def check(file):
    """Every part is well formed, has a content type, and every link inside the file leads somewhere."""
    with zipfile.ZipFile(file) as z:
        bad = [z.testzip()] if z.testzip() else []; names = z.namelist(); known = set(names)
        if len(known) != len(names): bad.append('a part twice')
        t = ET.fromstring(z.read('[Content_Types].xml')); ext = {e.get('Extension').lower() for e in t if e.tag.endswith('Default')}; over = {e.get('PartName') for e in t if e.tag.endswith('Override')}
        for n in names:
            if n.endswith(('.xml', '.rels')):
                try: root = ET.fromstring(z.read(n))
                except ET.ParseError as e: bad.append(f'{n}: {e}'); continue
                if n.endswith('.rels'):
                    base = posixpath.dirname(posixpath.dirname(n))
                    for r in root:
                        g = r.get('Target')
                        if r.get('TargetMode') != 'External' and (g.lstrip('/') if g.startswith('/') else posixpath.normpath(posixpath.join(base, g))) not in known: bad.append(f'{n} -> {g}')
            if '/' + n not in over and n.rsplit('.', 1)[-1].lower() not in ext and n != '[Content_Types].xml': bad.append('no content type: ' + n)
        bad += [f'type of a missing part: {o}' for o in over if o.lstrip('/') not in known]
        for n in names:
            if re.fullmatch(r'ppt/slides/slide\d+\.xml', n):
                x = z.read(n).decode('utf-8'); ids = {i for i in re.findall(r'r:(?:id|embed)="([^"]+)"', x)}; have = set(re.findall(r'Id="([^"]+)"', z.read(n.replace('slides/', 'slides/_rels/') + '.rels').decode()))
                if ids - have: bad.append(f'{n}: {ids - have}')
    if bad: raise SystemExit('the file is not right: ' + '; '.join(bad[:6]))


if __name__ == '__main__':
    main()
