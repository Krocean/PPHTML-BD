"""Regression tests for package rewrites (run with python -B dev/test_native_slides.py)."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import native_slides as native
BROWSER_TESTS = os.environ.get("PPHTML_TEST_BROWSER") == "1"

# The document PowerPoint for Mac has ready before the page goes in (mac-lab runs 10 and 18): no doctype (quirks
# mode), its own classes on html and body, its own style element, readyState "complete". The page is written in
# after the load event with its scripts run in order, and the attributes of its html and body are not taken over.
# A stand-in for Chromium: what WebKit itself does differently is not seen here.
MAC_HOST = ('<html lang="en" class="html-style"><head><style>.parent-iframe-html-style{}.no-body-styles{display:block;'
            'width:fit-content;height:fit-content}</style></head><body class="no-body-styles"><script>/*HIDDEN*/'
            'addEventListener("load",function(){setTimeout(function(){'
            'var doc=new DOMParser().parseFromString(/*PAGE*/,"text/html");'
            'function add(to,node){var c,k,l;if(node.nodeName==="SCRIPT"){c=document.createElement("script");'
            'c.textContent=node.textContent;to.appendChild(c);return;}c=document.importNode(node,false);to.appendChild(c);'
            'l=[].slice.call(node.childNodes);for(k=0;k<l.length;k++){add(c,l[k]);}}'
            '[[doc.head,document.head],[doc.body,document.body]].forEach(function(p){var l=[].slice.call(p[0].childNodes),k;'
            'for(k=0;k<l.length;k++){add(p[1],l[k]);}});},0);});</script></body></html>')
# The block of the next slide: loaded while it cannot be seen yet, seen a moment later.
MAC_HIDDEN = ('var vis="hidden";Object.defineProperty(document,"visibilityState",{get:function(){return vis;}});'
              'setTimeout(function(){vis="visible";document.dispatchEvent(new Event("visibilitychange"));},400);')


def mac_document(page, hidden=False):
    data = json.dumps(page).replace("<", "\\u003c")
    return MAC_HOST.replace("/*HIDDEN*/", MAC_HIDDEN if hidden else "").replace("/*PAGE*/", data)


def rels(*rows):
    root = ET.Element("Relationships", xmlns=native.PR)
    for rid, rel_type, target in rows:
        ET.SubElement(root, "Relationship", Id=rid, Type=rel_type, Target=target)
    return ET.tostring(root)


def fixture(path):
    slide = f"""<p:sld xmlns:p="{native.P}" xmlns:a="{native.A}" xmlns:r="{native.R}"
          xmlns:mc="{native.MC}" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main"
          mc:Ignorable="p14"><p:cSld><p:spTree>
        <p:pic><p:nvPicPr><p:cNvPr id="9" name="htmlArea" descr="Poster"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr>
        <p:blipFill><a:blip r:embed="rId1"/></p:blipFill>
        <p:spPr><a:xfrm rot="1200"><a:off x="15" y="25"/><a:ext cx="25000" cy="15000"/></a:xfrm></p:spPr>
        </p:pic></p:spTree></p:cSld></p:sld>"""
    with ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", f'<Types xmlns="{native.CT}"/>')
        z.writestr("_rels/.rels", rels(("r0", native.R + "/officeDocument", "ppt/presentation.xml")))
        z.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{native.P}" xmlns:r="{native.R}">'
                   '<p:sldIdLst><p:sldId id="257" r:id="b"/><p:sldId id="256" r:id="a"/></p:sldIdLst></p:presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels", rels(
            ("a", native.R + "/slide", "slides/slide1.xml"),
            ("b", native.R + "/slide", "slides/slide2.xml")))
        for i in range(1, 3):
            z.writestr(f"ppt/slides/slide{i}.xml", slide)
            z.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", rels(("rId1", native.R + "/image", "../media/image1.png")))
        z.writestr("ppt/webextensions/webextension1.xml", "<unrelated/>")
        z.writestr("ppt/media/image1.png", b"untouched image bytes")
        z.writestr("ppt/vbaProject.bin", b"untouched vba bytes")


class NativeBlocks(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.source = Path(work.name) / "original.pptm"
        self.out = Path(work.name) / "with blocks.pptm"
        fixture(self.source)

    def test_geometry_poster_existing_parts_and_slide_order(self):
        html = '<script>/* 한글 😀 */\r\nconst s = "\\\\";</script>'
        native.add_native_slides(self.source, self.out, {1: html})
        with ZipFile(self.source) as src, ZipFile(self.out) as package:
            self.assertIsNone(package.testzip())
            for part in ("ppt/slides/slide1.xml", "ppt/media/image1.png", "ppt/vbaProject.bin",
                         "ppt/webextensions/webextension1.xml"):
                self.assertEqual(src.read(part), package.read(part))
            slide = package.read("ppt/slides/slide2.xml")
            self.assertIn(b'xmlns:p14=', slide)
            xml = ET.fromstring(slide)
            frame = xml.find(f".//{{{native.P}}}graphicFrame")
            self.assertEqual(frame.find(f"{{{native.P}}}xfrm").get("rot"), "1200")
            self.assertEqual(frame.find(f".//{{{native.A}}}off").attrib, {"x": "15", "y": "25"})
            self.assertEqual(frame.find(f".//{{{native.WE}}}webextensionref").get(f"{{{native.R}}}id"), "rId2")
            poster = xml.find(f".//{{{native.MC}}}Fallback/{{{native.P}}}pic")
            self.assertEqual(poster.find(f".//{{{native.A}}}blip").get(f"{{{native.R}}}embed"), "rId1")
            web = ET.fromstring(package.read("ppt/webextensions/webextension2.xml"))
            self.assertEqual(web.find(f"{{{native.WE}}}reference").get("id"), "fa000000210")
            value = web.find(f".//{{{native.WE}}}property").get("value")
            self.assertEqual(json.loads(value), html)

    def test_atomic_failure_and_repeated_updates(self):
        native.add_native_slides(self.source, self.out, {2: "<p>First</p>"})
        first = self.out.read_bytes()
        with self.assertRaises(ValueError):
            native.add_native_slides(self.out, self.out, [
                {"slide": 2, "html": "<p>new</p>"}, {"slide": 1, "html": "<p>x</p>", "shape": "absent"}])
        self.assertEqual(self.out.read_bytes(), first)
        native.add_native_slides(self.out, self.out, {2: "<p>Update</p>"})
        with ZipFile(self.out) as package:
            self.assertEqual(len([p for p in package.namelist() if p.startswith("ppt/webextensions/webextension")]), 2)
            web = ET.fromstring(package.read("ppt/webextensions/webextension2.xml"))
            self.assertEqual(json.loads(web.find(f".//{{{native.WE}}}property").get("value")), "<p>Update</p>")

    def test_cli_adds_the_pptHtml_shim_once(self):
        page = Path(self.source.parent) / "page.html"
        page.write_text("<!doctype html><head><meta charset='utf-8'><script>pptHtml.next()</script>", encoding="utf-8")
        manifest = Path(self.source.parent) / "pages.json"
        manifest.write_text(json.dumps([{"slide": 1, "html": page.name}]), encoding="utf-8")
        script = Path(native.__file__)
        run = subprocess.run([sys.executable, "-B", str(script), str(self.source), str(self.out),
                              "--pages", str(manifest), "--shim"], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as package:
            web = ET.fromstring(package.read("ppt/webextensions/webextension2.xml"))
        html = json.loads(web.find(f".//{{{native.WE}}}property").get("value"))
        self.assertEqual(html.count(native.SHIM_MARK), 1)
        self.assertLess(html.index(native.SHIM_MARK), html.index("pptHtml.next()"))
        # --fit with the canvas html2ppt.ps1 writes for a partial area
        rows = [{"slide": 1, "html": page.name, "canvas": [1280, 468]}]
        manifest.write_text(json.dumps(rows), encoding="utf-8")
        run = subprocess.run([sys.executable, "-B", str(script), str(self.source), str(self.out),
                              "--pages", str(manifest), "--shim", "--fit"], capture_output=True, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        with ZipFile(self.out) as package:
            web = ET.fromstring(package.read("ppt/webextensions/webextension2.xml"))
        html = json.loads(web.find(f".//{{{native.WE}}}property").get("value"))
        self.assertIn(native.FIT_MARK, html)
        self.assertIn("W=1280,H=468", html)
        self.assertNotIn("<iframe", html)

    def test_copied_slide_with_a_shared_content_block(self):
        native.add_native_slides(self.source, self.out, {1: "<p>Original</p>"})
        with ZipFile(self.out) as package:
            parts = {name: package.read(name) for name in package.namelist()}
        parts["ppt/slides/slide1.xml"] = parts["ppt/slides/slide2.xml"]
        parts["ppt/slides/_rels/slide1.xml.rels"] = parts["ppt/slides/_rels/slide2.xml.rels"]
        with ZipFile(self.out, "w") as package:
            for name, value in parts.items():
                package.writestr(name, value)
        native.add_native_slides(self.out, self.out, {1: "<p>A</p>", 2: "<p>B</p>"})
        with ZipFile(self.out) as package:
            values = set()
            for name in ("ppt/webextensions/webextension2.xml", "ppt/webextensions/webextension3.xml"):
                web = ET.fromstring(package.read(name))
                values.add(json.loads(web.find(f".//{{{native.WE}}}property").get("value")))
            self.assertEqual(values, {"<p>A</p>", "<p>B</p>"})
            self.assertNotIn("ppt/webextensions/webextension4.xml", package.namelist())


class BlocksOut(unittest.TestCase):
    """remove_native_slides: the deck for the Windows host alone, for a PowerPoint that asks its add-in store for
    the block and shows a message in place of the page."""

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.source = Path(work.name) / "original.pptm"
        self.out = Path(work.name) / "with blocks.pptm"
        self.plain = Path(work.name) / "windows only.pptm"
        fixture(self.source)

    def rewrite(self, edit):
        with ZipFile(self.out) as package:
            parts = {name: package.read(name) for name in package.namelist()}
        edit(parts)
        with ZipFile(self.out, "w") as package:
            for name, value in parts.items():
                package.writestr(name, value)

    def test_the_picture_is_as_it_was_and_the_parts_of_the_block_are_gone(self):
        native.add_native_slides(self.source, self.out, {1: "<p>A</p>", 2: "<p>B</p>"})
        self.assertEqual(native.remove_native_slides(self.out, self.plain), 2)
        with ZipFile(self.source) as src, ZipFile(self.plain) as package:
            self.assertIsNone(package.testzip())
            self.assertEqual(sorted(package.namelist()), sorted(src.namelist()))
            for part in ("ppt/media/image1.png", "ppt/vbaProject.bin", "ppt/webextensions/webextension1.xml",
                         "ppt/presentation.xml"):
                self.assertEqual(src.read(part), package.read(part))
            for i in (1, 2):
                self.assertEqual(ET.canonicalize(package.read(f"ppt/slides/slide{i}.xml")),
                                 ET.canonicalize(src.read(f"ppt/slides/slide{i}.xml")))
                self.assertEqual(ET.canonicalize(package.read(f"ppt/slides/_rels/slide{i}.xml.rels")),
                                 ET.canonicalize(src.read(f"ppt/slides/_rels/slide{i}.xml.rels")))
            self.assertNotIn(b"webextension", package.read("[Content_Types].xml"))
        # Nothing left to take out: the file is passed on as it is. And the blocks can go in again.
        self.assertEqual(native.remove_native_slides(self.plain, self.plain), 0)
        native.add_native_slides(self.plain, self.plain, {1: "<p>A</p>"})
        with ZipFile(self.plain) as package:
            self.assertIn("ppt/webextensions/webextension2.xml", package.namelist())

    def test_a_block_that_two_slides_share_and_a_picture_only_the_block_used(self):
        native.add_native_slides(self.source, self.out, {1: "<p>Original</p>"})

        def edit(parts):
            # A copied slide shares the block. PowerPoint writes a picture of its own for a block it saves.
            parts["ppt/slides/slide1.xml"] = parts["ppt/slides/slide2.xml"]
            parts["ppt/slides/_rels/slide1.xml.rels"] = parts["ppt/slides/_rels/slide2.xml.rels"]
            parts["ppt/media/image9.png"] = b"the picture PowerPoint drew of the block"
            parts["ppt/webextensions/_rels/webextension2.xml.rels"] = rels(
                ("rId1", native.R + "/image", "../media/image9.png"))
        self.rewrite(edit)
        self.assertEqual(native.remove_native_slides(self.out, self.out), 2)
        with ZipFile(self.out) as package:
            names = package.namelist()
            self.assertNotIn("ppt/webextensions/webextension2.xml", names)
            self.assertNotIn("ppt/webextensions/_rels/webextension2.xml.rels", names)
            self.assertNotIn("ppt/media/image9.png", names)
            self.assertIn("ppt/media/image1.png", names)
            for i in (1, 2):
                slide = package.read(f"ppt/slides/slide{i}.xml")
                self.assertNotIn(b"AlternateContent", slide)
                self.assertEqual(len(ET.fromstring(slide).findall(f".//{{{native.P}}}pic")), 1)
                self.assertNotIn(b"webextension", package.read(f"ppt/slides/_rels/slide{i}.xml.rels"))

    def test_another_add_in_stays_and_a_prefix_of_the_wrapper_is_kept(self):
        native.add_native_slides(self.source, self.out, {1: "<p>A</p>", 2: "<p>B</p>"})
        a16 = "http://schemas.microsoft.com/office/drawing/2014/main"

        def edit(parts):
            # Slide 1 (slide2.xml, webextension2): an add-in from the Office Store, not a content block of ours.
            web = parts["ppt/webextensions/webextension2.xml"]
            parts["ppt/webextensions/webextension2.xml"] = web.replace(
                b'id="fa000000210"', b'id="wa000000000"').replace(b'storeType="sdxcatalog"', b'storeType="OMEX"')
            # Slide 2 (slide1.xml, webextension3): the picture uses a prefix that only its wrapper declares.
            slide = parts["ppt/slides/slide1.xml"].decode("utf-8")
            slide = slide.replace("<mc:AlternateContent ", f'<mc:AlternateContent xmlns:a16="{a16}" ', 1)
            head, tail = slide.split("<mc:Fallback>")
            tail = tail.replace('descr="Poster"/>', 'descr="Poster"><a16:creationId id="{1}"/></p:cNvPr>', 1)
            parts["ppt/slides/slide1.xml"] = (head + "<mc:Fallback>" + tail).encode("utf-8")
        self.rewrite(edit)
        self.assertEqual(native.remove_native_slides(self.out, self.out), 1)
        with ZipFile(self.out) as package:
            names = package.namelist()
            self.assertIn("ppt/webextensions/webextension2.xml", names)
            self.assertNotIn("ppt/webextensions/webextension3.xml", names)
            self.assertIn(b"AlternateContent", package.read("ppt/slides/slide2.xml"))
            plain = ET.fromstring(package.read("ppt/slides/slide1.xml"))
            self.assertIsNotNone(plain.find(f".//{{{native.P}}}pic//{{{a16}}}creationId"))
            self.assertIsNone(plain.find(f".//{{{native.MC}}}AlternateContent"))
            types = package.read("[Content_Types].xml")
            self.assertIn(b"/ppt/webextensions/webextension2.xml", types)
            self.assertNotIn(b"/ppt/webextensions/webextension3.xml", types)


class BlockPages(unittest.TestCase):
    """The page inside a content block: the fit stage and the pptHtml shim."""

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)

    def dump(self, name, text, *extra, budget=None):
        """The DOM of a page after it ran in a headless browser (its scripts leave data-t-* attributes)."""
        import portable_pptm as build
        browser = build.chrome_path()
        self.assertIsNotNone(browser, "Install Chrome or Edge to run the browser test")
        source = self.root / name
        source.write_text(text, encoding="utf-8")
        url = extra[-1] if extra and extra[-1].startswith("http") else source.as_uri()
        args = build.browser_args(browser, self.root, *[a for a in extra if a != url], "--dump-dom", url)
        args = [a if not a.startswith("--window-size=") else "--window-size=967,742" for a in args]
        if budget:
            args = [a if not a.startswith("--virtual-time-budget=") else f"--virtual-time-budget={budget}" for a in args]
        dom = build.run_browser(args, output=True)
        self.assertIsNotNone(dom, "The browser did not finish")
        return dom.decode("utf-8")

    def test_quoted_address_with_a_bracket_is_one_css_token(self):
        # A grain texture as an inline SVG: the quoted address holds ")" and the other kind of quote.
        svg = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'/%3E"
               "%3Crect width='100vw' filter='url(%23n)'/%3E%3C/svg%3E")
        page = ('<!doctype html><style>.a{background:url("' + svg + '")}.b{height:100vh;width:50vw}'
                '@media (max-width:900px){.c{top:1vh}}.d{font-family:"A B";min-height:100vh}'
                ".e{background:url( 'a\\'b)c.png' );left:10vw}.f{src:url(data:font/ttf;base64,AB+12vw/9vh==);right:10vw}"
                '</style><p style="background:url(\'data:image/svg+xml,%3Csvg filter=%22url(%23n)%22/%3E\');'
                "width:50vw;font-family:'A B'\">x</p>")
        stage = native.fit_stage(page)
        self.assertIn('.a{background:url("' + svg + '")}.b{height:720px;width:640px}', stage)
        self.assertIn("@media " + native.MEDIA_FALSE + "{.c{top:7.2px}}", stage)
        self.assertIn('.d{font-family:"A B";min-height:720px}', stage)
        self.assertIn(".e{background:url( 'a\\'b)c.png' );left:128px}", stage)
        self.assertIn(".f{src:url(data:font/ttf;base64,AB+12vw/9vh==);right:128px}", stage)
        self.assertIn("%3E');width:640px;font-family:'A B'\">", stage)
        # An address whose quote never closes is read as before, to the first ")".
        self.assertEqual(native.canvas_units('a{b:url("x.png);c:1vw}d{e:"1vw"}', 1280, 720), 'a{b:url("x.png);c:12.8px}d{e:"1vw"}')

    def test_fit_stage_and_shim_agree_on_the_body_onload_note(self):
        # The fit stage puts the page's <body onload> back; the shim then cannot tell it from PowerPoint's own.
        page = native.fit_stage(native.add_shim('<!doctype html><body onload="go()"><p>x</p>'))
        self.assertIn('if(A.body[i][0]==="onload"){window.__pphtmlOnload=1;}', page)
        self.assertIn("(window.onload!==hostLoad||window.__pphtmlOnload)", page)
        # As the builders write it: the fit stage first, the shim before the page's own scripts.
        self.assertLess(page.index(native.FIT_MARK), page.index(native.SHIM_MARK))

    @unittest.skipUnless(BROWSER_TESTS, "opt-in browser test")
    def test_load_handlers_run_before_pptshow_in_a_document_that_was_already_loaded(self):
        # A page that sets up in its load handler and starts in "pptshow" (the order of a browser and of the
        # Windows host) found nothing set up on the Mac: "pptshow" came first, and <body onload> never ran.
        page = native.fit_stage(native.add_shim(
            '<!doctype html><html lang="ko" class="mine"><head><meta charset="utf-8"></head>'
            '<body class="b" onload="note(\'onload\')"><canvas id="c" width="4" height="4"></canvas><script>'
            'var d=document.documentElement,seen=[],ctx=null;'
            'function note(s){seen.push(s);d.setAttribute("data-t-order",seen.join());}'
            'document.addEventListener("DOMContentLoaded",function(){note("dcl");});'
            'addEventListener("load",function(){ctx=document.getElementById("c").getContext("2d");note("load");});'
            'addEventListener("pptshow",function(){note(ctx?"show":"show before load");});'
            '</script></body></html>'))
        self.assertIn('data-t-order="dcl,onload,load,show"', self.dump("browser.html", page))
        for name, hidden in (("first.html", False), ("next.html", True)):
            dom = self.dump(name, mac_document(page, hidden))
            self.assertIn('data-t-order="dcl,load,onload,show"', dom, name)
            # The page's own attributes are back on the document PowerPoint made.
            self.assertRegex(dom, r'<html[^>]*\bclass="html-style mine"', name)

    @unittest.skipUnless(BROWSER_TESTS, "opt-in browser test")
    def test_wheel_glide_reaches_the_end_of_the_page_in_quirks_mode(self):
        # In quirks mode body.clientHeight is the viewport's, not the body's own box: with the default 8 px
        # margins the glide of a mouse wheel stopped 16 px short of where a trackpad's small steps end.
        page = native.fit_stage(native.add_shim(
            '<!doctype html><html><head><meta charset="utf-8"><style>p{height:400px;margin:0 0 20px}</style></head>'
            '<body><p>1</p><p>2</p><p>3</p><p>4</p><p>5</p><script>addEventListener("load",function(){'
            'setTimeout(function(){var b=document.body,d=document.documentElement,tops=[],to=b.scrollTo,k;'
            'b.scrollTo=function(o){tops.push(o&&o.top);return to.apply(this,arguments);};'
            'for(k=0;k<30;k++){b.dispatchEvent(new WheelEvent("wheel",{deltaY:100,bubbles:true,cancelable:true}));}'
            'b.scrollTop=1e6;d.setAttribute("data-t-wheel",[document.compatMode,tops.length,tops[tops.length-1],'
            'Math.round(b.scrollTop),d.getAttribute("data-pphtml-scroll")].join());},100);});</script></body></html>'))
        for name, text, mode in (("standards.html", page, "CSS1Compat"), ("quirks.html", mac_document(page), "BackCompat")):
            found = re.search(r'data-t-wheel="(\w+),30,(\d+),(\d+),on y', self.dump(name, text))
            self.assertIsNotNone(found, name)
            self.assertEqual(found[1], mode)
            self.assertGreater(int(found[3]), 1000)
            self.assertEqual(found[2], found[3], name)

    @unittest.skipUnless(BROWSER_TESTS, "opt-in browser test")
    def test_block_at_rest_in_the_editing_view_is_not_shown_again_until_it_is_used(self):
        # PowerPoint for Windows, editing view (see test_portable_pptm.py for the rest itself). The frame coming
        # back into view or a load event after the 3 s sent "pptshow" to the resting block: its loops ran again
        # with nothing left to stop them, as the rest only starts once.
        import functools
        import http.server
        import threading

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(self.root)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        mock = ('<script>window.chrome={webview:{}};Object.defineProperty(window,"outerWidth",{get:function(){return 1300;}});'
                'Object.defineProperty(window,"outerHeight",{get:function(){return 730;}});'
                'Object.defineProperty(screen,"width",{get:function(){return 2000;}});'
                'Object.defineProperty(screen,"height",{get:function(){return 1200;}});</script>')
        probe = ('<script>var d=document.documentElement,seen=[];'
                 'addEventListener("ppthide",function(){seen.push("hide");});addEventListener("pptshow",function(){seen.push("show");});'
                 'function put(k){var a=document.getElementById("a").getAnimations()[0];'
                 'd.setAttribute("data-t-"+k,[a?a.playState:"none"].concat(seen).join());}'
                 'setTimeout(function(){document.dispatchEvent(new Event("visibilitychange"));dispatchEvent(new Event("load"));},4000);'
                 'setTimeout(function(){put("rest");dispatchEvent(new PointerEvent("pointermove"));},5000);'
                 'setTimeout(function(){put("woke");},5300);setTimeout(function(){put("again");},9000);</script>')
        page = native.add_shim('<!doctype html><html><head><style>#a{animation:m 1s linear infinite}'
                               '@keyframes m{to{margin-left:100px}}</style></head><body><div id=a>x</div></body></html>')
        page = page.replace("<head>", "<head>" + mock, 1).replace("</body>", probe + "</body>", 1)
        dom = self.dump("edit.html", page, "--host-resolver-rules=MAP block.resources.office.net 127.0.0.1",
                        f"http://block.resources.office.net:{server.server_address[1]}/edit.html", budget=10000)
        self.assertIn('data-t-rest="paused,show,hide"', dom)
        self.assertIn('data-t-woke="running,show,hide,show"', dom)
        self.assertIn('data-t-again="paused,show,hide,show,hide"', dom)


if __name__ == "__main__":
    unittest.main()
