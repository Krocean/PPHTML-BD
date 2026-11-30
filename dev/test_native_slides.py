"""Regression tests for package rewrites (run with python -B dev/test_native_slides.py)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import native_slides as native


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


if __name__ == "__main__":
    unittest.main()
