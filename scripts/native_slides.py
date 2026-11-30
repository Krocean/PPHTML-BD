"""Embed self-contained HTML in PowerPoint's Microsoft 365 interactive content blocks.

The webextension part follows MS-OWEXML. The Microsoft catalog ID and the
JSON-string-valued contentBlockHtml setting were observed in the author's
published PowerPoint-generated example (September 2026), not a public
authoring API. Only the format was inspected, no sample content is included.
https://flowaltdelete.ca/2026/09/09/powerpoint-interactive-slides-skill-first-look/
https://support.microsoft.com/en-us/powerpoint/copilot/create-interactive-slides-with-copilot-in-powerpoint
"""

import argparse
import json
import os
import posixpath
import re
import shutil
import sys
import tempfile
import uuid
from collections.abc import Mapping
from pathlib import Path
from xml.dom import minidom
from xml.parsers.expat import ExpatError
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile


P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
WE = "http://schemas.microsoft.com/office/webextensions/webextension/2010/11"
PCA = "http://schemas.microsoft.com/office/powerpoint/2013/contentapp"
WEB_REL = "http://schemas.microsoft.com/office/2011/relationships/webextension"
WEB_TYPE = "application/vnd.ms-office.webextension+xml"
CATALOG_ID = "fa000000210"
SHIM_FILE = Path(__file__).resolve().parents[1] / "assets" / "harness-native.txt"
SHIM_MARK = "ppt-html portable shim"


def safe_output():
    """Keep a Korean file name from crashing a finished build: piped output (an
    agent, a CI log) is written as UTF-8, and nothing raises on a character the
    console cannot show."""
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream.isatty():
                stream.reconfigure(errors="backslashreplace")
            else:
                stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, OSError, ValueError):
            pass


def insert_early(html, snippet):
    """Insert markup before the page's first script: after <meta charset> when
    that comes first (the encoding declaration stays near the top), else after
    <head>, <html> or the doctype (a snippet before the doctype would switch the
    page to quirks mode)."""
    first = re.search(r"<script\b", html, re.I)
    limit = first.start() if first else len(html)
    for pattern in (r"<meta\b[^>]*\bcharset\b[^>]*>", r"<head\b[^>]*>", r"<html\b[^>]*>", r"<!doctype\b[^>]*>"):
        found = re.search(pattern, html[:limit], re.I)
        if found:
            return html[:found.end()] + snippet + html[found.end():]
    return html[:limit] + snippet + html[limit:]


FIT_MARK = "ppt-html fit stage"
# The outer document PowerPoint loads. %(...)s fields: title, width, height, srcdoc (attribute-escaped page).
FIT_PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>%(title)s</title><style>/* ppt-html fit stage */
html,body{margin:0;padding:0;width:100%%;height:100%%;overflow:hidden;background:transparent}
html.html-style{width:100%%!important;max-width:none!important;margin:0!important}
#stage{position:absolute;left:0;top:0;width:%(width)dpx;height:%(height)dpx;border:0;transform-origin:0 0}
</style></head><body><iframe id="stage" title="%(title)s" srcdoc="%(srcdoc)s"></iframe><script>(function(){
var f=document.getElementById("stage"),W=%(width)d,H=%(height)d;
function fit(){var d=document.documentElement,w=d.clientWidth||innerWidth,h=Math.min(d.clientHeight||innerHeight,w*H/W),s=Math.min(w/W,h/H);
f.style.transform="scale("+s+")";f.style.left=(w-W*s)/2+"px";f.style.top=(h-H*s)/2+"px";}
addEventListener("resize",fit);fit();
f.addEventListener("load",function(){try{var c=f.contentDocument,b=getComputedStyle(c.body).backgroundColor;
document.body.style.background=(b&&b!=="rgba(0, 0, 0, 0)"&&b!=="transparent")?b:getComputedStyle(c.documentElement).backgroundColor;}catch(e){}});
})();</script></body></html>"""


def fit_stage(html, width=1280, height=720, title=""):
    """Run a page written for a width x height canvas in an iframe of exactly that
    size, scaled to the content block's width.

    Measured in PowerPoint for Mac 16.115 (dev/mac-lab): a block on a full 16:9
    slide shown 1024 x 576 on a 1024 x 768 screen gets a 967 x 742 CSS px viewport
    (device pixel ratio 1.06), so the bottom of a page laid out for it is cut off,
    and PowerPoint adds its own html-style rules to the document. The page itself
    stays untouched in the iframe (vw, vh and media queries see its canvas), and
    the height comes from the width and the canvas aspect, the way the Windows
    host scales its fixed window.
    """
    if FIT_MARK in html:
        return html
    srcdoc = html.replace("&", "&amp;").replace('"', "&quot;")
    title = title.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    return FIT_PAGE % {"title": title, "width": width, "height": height, "srcdoc": srcdoc}


def add_shim(html):
    """Give a page the pptHtml API the Windows host provides (see assets/harness-native.txt).

    In a content block navigation is a no-op, pptshow fires once the page has
    loaded and saveState lasts while the page is open.
    """
    if SHIM_MARK in html:
        return html
    return insert_early(html, SHIM_FILE.read_text(encoding="utf-8").strip())


def _children(parent, ns, name):
    return [node for node in parent.childNodes
            if node.namespaceURI == ns and node.localName == name]


def _one(parent, ns, name):
    matches = _children(parent, ns, name)
    if len(matches) != 1:
        raise ValueError(f"Expected one {name} in {parent.nodeName}, found {len(matches)}")
    return matches[0]


def _add(parent, ns, tag, **attrs):
    node = parent.ownerDocument.createElementNS(ns, tag)
    for key, value in attrs.items():
        node.setAttribute(key, value)
    parent.appendChild(node)
    return node


def _xml(doc):
    # Keep original namespace declarations, including prefixes used only by
    # mc:Requires or mc:Ignorable. ElementTree would discard such bindings.
    return doc.toxml(encoding="utf-8")


def _rels_path(part):
    folder, name = posixpath.split(part)
    return posixpath.join(folder, "_rels", name + ".rels")


def _target(source, rel):
    if rel.getAttribute("TargetMode") == "External":
        raise ValueError(f"Expected an embedded target in {source}")
    target = rel.getAttribute("Target")
    path = posixpath.normpath(posixpath.join(posixpath.dirname(source), target)).lstrip("/")
    if not target or path.startswith("../") or path == "..":
        raise ValueError(f"Invalid part target {target!r} in {source}")
    return path


def _relationship(relationships, rid, rel_type):
    matches = [rel for rel in _children(relationships, PR, "Relationship")
               if rel.getAttribute("Id") == rid and rel.getAttribute("Type") == rel_type]
    if len(matches) != 1:
        raise ValueError(f"Expected one {rel_type.rsplit('/', 1)[-1]} relationship for {rid!r}")
    return matches[0]


def _new_relationship(root, rel_type, target):
    ids = {rel.getAttribute("Id") for rel in _children(root, PR, "Relationship")}
    index = 1
    while f"rId{index}" in ids:
        index += 1
    tag = f"{root.prefix}:Relationship" if root.prefix else "Relationship"
    return _add(root, PR, tag, Id=f"rId{index}", Type=rel_type, Target=target)


def _web_part(html, image_rid):
    doc = minidom.parseString(f'<we:webextension xmlns:we="{WE}" xmlns:r="{R}"/>')
    root = doc.documentElement
    root.setAttribute("id", "{" + str(uuid.uuid4()).upper() + "}")
    _add(root, WE, "we:reference", id=CATALOG_ID, version="1.0.0.0",
         store="en-US", storeType="sdxcatalog")
    _add(root, WE, "we:alternateReferences")
    props = _add(root, WE, "we:properties")
    _add(props, WE, "we:property", name="contentBlockHtml", value=json.dumps(html, ensure_ascii=True))
    _add(root, WE, "we:bindings")
    _add(root, WE, "we:snapshot").setAttributeNS(R, "r:embed", image_rid)
    return _xml(doc)


def _locate_shape(tree, name):
    found = []
    for child in tree.childNodes:
        wrapper = child.namespaceURI == MC and child.localName == "AlternateContent"
        parent = _children(child, MC, "Fallback") if wrapper else []
        shapes = list(parent[0].childNodes) if parent else [child]
        for shape in shapes:
            if shape.namespaceURI != P or shape.localName not in ("pic", "sp"):
                continue
            nv = _one(shape, P, "nvPicPr" if shape.localName == "pic" else "nvSpPr")
            props = _one(nv, P, "cNvPr")
            if props.getAttribute("name") == name:
                found.append((shape, props, child if wrapper else None))
    if len(found) != 1:
        raise ValueError(f"Expected one top-level picture named {name!r}, found {len(found)}")
    return found[0]


def _wrap_shape(tree, shape, props, xfrm, rid):
    doc = tree.ownerDocument
    alternate = doc.createElementNS(MC, "mc:AlternateContent")
    for prefix, uri in (("mc", MC), ("we", WE), ("pca", PCA), ("p", P), ("a", A), ("r", R)):
        alternate.setAttribute("xmlns:" + prefix, uri)
    tree.replaceChild(alternate, shape)
    choice = _add(alternate, MC, "mc:Choice", Requires="we pca")
    frame = _add(choice, P, "p:graphicFrame")
    nv = _add(frame, P, "p:nvGraphicFramePr")
    nv.appendChild(props.cloneNode(True))
    _add(_add(nv, P, "p:cNvGraphicFramePr"), A, "a:graphicFrameLocks", noGrp="1")
    _add(nv, P, "p:nvPr")
    # graphicFrame uses p:xfrm, while a picture uses a:xfrm. Copy its
    # rotation/flips as well as its offset and extent.
    frame_xfrm = _add(frame, P, "p:xfrm")
    for key, value in xfrm.attributes.items():
        frame_xfrm.setAttribute(key, value)
    for node in xfrm.childNodes:
        frame_xfrm.appendChild(node.cloneNode(True))
    data = _add(_add(frame, A, "a:graphic"), A, "a:graphicData", uri=WE)
    _add(data, WE, "we:webextensionref").setAttributeNS(R, "r:id", rid)
    _add(alternate, MC, "mc:Fallback").appendChild(shape)


def _picture_image(shape):
    props = _one(shape, P, "spPr")
    fill = (_one(shape, P, "blipFill") if shape.localName == "pic"
            else _one(props, A, "blipFill"))
    return _one(props, A, "xfrm"), _one(fill, A, "blip").getAttributeNS(R, "embed")


def _slide_parts(archive):
    top = minidom.parseString(archive.read("_rels/.rels")).documentElement
    main = next((item for item in _children(top, PR, "Relationship")
                 if item.getAttribute("Type") == R + "/officeDocument"), None)
    if main is None:
        raise ValueError("Missing the presentation package relationship")
    part = _target("", main)
    pres = minidom.parseString(archive.read(part)).documentElement
    rels = minidom.parseString(archive.read(_rels_path(part))).documentElement
    slides = _children(_one(pres, P, "sldIdLst"), P, "sldId")
    return [_target(part, _relationship(rels, slide.getAttributeNS(R, "id"), R + "/slide"))
            for slide in slides]


def _update_existing(archive, part, wrapper, rels, html, changes, inbound_count):
    choice = _one(wrapper, MC, "Choice")
    refs = choice.getElementsByTagNameNS(WE, "webextensionref")
    if len(refs) != 1:
        raise ValueError("Selected picture already belongs to a different alternate-content object")
    rid = refs[0].getAttributeNS(R, "id")
    ref = _relationship(rels, rid, WEB_REL)
    web_part = _target(part, ref)
    doc = minidom.parseString(archive.read(web_part))
    primary = _one(doc.documentElement, WE, "reference")
    if primary.getAttribute("id") != CATALOG_ID or primary.getAttribute("storeType") != "sdxcatalog":
        raise ValueError("Selected picture already belongs to a different Office content add-in")
    props = _one(doc.documentElement, WE, "properties")
    settings = [p for p in _children(props, WE, "property")
                if p.getAttribute("name") == "contentBlockHtml"]
    if len(settings) != 1:
        raise ValueError("Selected interactive block has no unique contentBlockHtml property")
    slide_refs = wrapper.ownerDocument.getElementsByTagNameNS(WE, "webextensionref")
    if sum(node.getAttributeNS(R, "id") == rid for node in slide_refs) == 1:
        if inbound_count[web_part] == 1:
            settings[0].setAttribute("value", json.dumps(html, ensure_ascii=True))
            changes[web_part] = _xml(doc)
            return True
        rels.removeChild(ref)
        inbound_count[web_part] -= 1
    # Duplicated slides may share a webextension. Detach this picture from the
    # old block, then allocate a private part and slide relationship below.
    return False


def _web_reference_counts(archive):
    counts = {}
    for rel_part in archive.namelist():
        if not rel_part.endswith(".rels") or "/_rels/" not in rel_part:
            continue
        source = rel_part.replace("/_rels/", "/")[:-5]
        root = minidom.parseString(archive.read(rel_part)).documentElement
        for rel in _children(root, PR, "Relationship"):
            if rel.getAttribute("Type") == WEB_REL and rel.getAttribute("TargetMode") != "External":
                target = _target(source, rel)
                counts[target] = counts.get(target, 0) + 1
    return counts


def _changes_for(archive, pages):
    content_types = minidom.parseString(archive.read("[Content_Types].xml"))
    changes = {}
    names = set(archive.namelist())
    slides = _slide_parts(archive)
    used_names = {name.casefold() for name in names}
    inbound = None

    selected = set()
    next_index = 1
    for row in pages:
        slide, html, name = row["slide"], row["html"], row.get("shape", "htmlArea")
        if type(slide) is not int or not 1 <= slide <= len(slides):
            raise ValueError(f"Slide number {slide!r} is outside 1..{len(slides)}")
        if slide in selected:
            raise ValueError(f"Slide {slide} appears more than once")
        if not isinstance(html, str) or not html.strip():
            raise ValueError(f"Slide {slide} has empty HTML")
        selected.add(slide)
        part = slides[slide - 1]
        doc = minidom.parseString(archive.read(part))
        tree = _one(_one(doc.documentElement, P, "cSld"), P, "spTree")
        shape, props, wrapper = _locate_shape(tree, name)
        rel_path = _rels_path(part)
        rels = minidom.parseString(archive.read(rel_path))
        root = rels.documentElement
        xfrm, image_id = _picture_image(shape)
        image = _target(part, _relationship(root, image_id, R + "/image"))
        if image not in names:
            raise ValueError(f"Slide {slide} references a missing poster image")
        if wrapper:
            if inbound is None:
                inbound = _web_reference_counts(archive)
            if _update_existing(archive, part, wrapper, root, html, changes, inbound):
                continue
            tree.replaceChild(shape, wrapper)
        folder = posixpath.join(posixpath.dirname(posixpath.dirname(part)), "webextensions")
        while True:
            web_part = f"{folder}/webextension{next_index}.xml"
            next_index += 1
            if web_part.casefold() not in used_names and _rels_path(web_part).casefold() not in used_names:
                break
        rel = _new_relationship(root, WEB_REL, posixpath.relpath(web_part, posixpath.dirname(part)))
        _wrap_shape(tree, shape, props, xfrm, rel.getAttribute("Id"))
        changes[part] = _xml(doc)
        changes[rel_path] = _xml(rels)
        web_rels = minidom.parseString(f'<Relationships xmlns="{PR}"/>')
        image_rel = _new_relationship(web_rels.documentElement, R + "/image", posixpath.relpath(image, folder))
        changes[web_part] = _web_part(html, image_rel.getAttribute("Id"))
        changes[_rels_path(web_part)] = _xml(web_rels)
        types_root = content_types.documentElement
        override = f"{types_root.prefix}:Override" if types_root.prefix else "Override"
        _add(types_root, CT, override, PartName="/" + web_part, ContentType=WEB_TYPE)
    if not selected:
        raise ValueError("Specify at least one HTML slide")
    if next_index > 1:
        changes["[Content_Types].xml"] = _xml(content_types)
    return changes


def add_native_slides(source, output, pages):
    """Embed HTML selected by 1-based presentation order. A source and output
    may be the same file. Pages is either {slide_number: html_text} or a list
    of {slide, html, shape?} records. HTML must contain its own resources.
    """
    source, output = Path(source), Path(output)
    if source.suffix.lower() != output.suffix.lower() or output.suffix.lower() not in (".pptx", ".pptm"):
        raise ValueError("Input and output must have matching .pptx or .pptm extensions")
    if isinstance(pages, Mapping):
        pages = [{"slide": slide, "html": html} for slide, html in pages.items()]
    temp_name = None
    try:
        with ZipFile(source) as archive:
            if len(set(archive.namelist())) != len(archive.infolist()):
                raise ValueError("Ambiguous duplicate part names in the presentation")
            changes = _changes_for(archive, pages)
            with tempfile.NamedTemporaryFile(prefix=".pphtml-", suffix=output.suffix,
                                             dir=output.parent, delete=False) as temp:
                temp_name = temp.name
            with ZipFile(temp_name, "w", compression=ZIP_DEFLATED) as result:
                result.comment = archive.comment
                for entry in archive.infolist():
                    if entry.filename in changes:
                        result.writestr(entry, changes.pop(entry.filename))
                    else:
                        with archive.open(entry) as src, result.open(entry, "w") as dest:
                            shutil.copyfileobj(src, dest)
                for name, data in changes.items():
                    result.writestr(name, data)
        os.replace(temp_name, output)
        temp_name = None
    finally:
        if temp_name is not None:
            os.unlink(temp_name)


def main():
    safe_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pages", required=True, type=Path,
                        help='UTF-8 JSON array of {"slide": 1, "html": "page.html", "shape": "htmlArea"}')
    parser.add_argument("--shim", action="store_true",
                        help="add the pptHtml API of the Windows host (no-op navigation) to every page")
    parser.add_argument("--fit", action="store_true",
                        help='run each page in an iframe of its "canvas": [w, h] (default 1280x720) scaled to the block')
    args = parser.parse_args()
    try:
        rows = json.loads(args.pages.read_text(encoding="utf-8-sig"))
        if not isinstance(rows, list):
            raise ValueError("The page manifest must be an array")
        for row in rows:
            row["html"] = (args.pages.parent / row["html"]).read_text(encoding="utf-8-sig")
            if args.shim:
                row["html"] = add_shim(row["html"])
            if args.fit:
                width, height = row.pop("canvas", None) or (1280, 720)
                row["html"] = fit_stage(row["html"], int(width), int(height))
        add_native_slides(args.source, args.output, rows)
    except (OSError, BadZipFile, ExpatError, KeyError, ValueError, TypeError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
