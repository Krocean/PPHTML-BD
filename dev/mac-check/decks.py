"""decks.py OUT : builds the decks of plan1.sh with the builder of this repository.
lab.pptm: the pages of lab/. Slide 7 gets a red snapshot, a green picture under the block, a blue one on top; slide 8 a native shape with a link above the block.
back.pptm: the same for a PowerPoint that does not know the name in Requires. nine.pptm: nine templates."""
import io, sys, zipfile
from pathlib import Path
from xml.dom import minidom
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / 'scripts')); sys.dont_write_bytecode = True
import pptm
from deck import Deck, R, WEB, A, P, kids, PR
assert pptm.main([str(HERE / 'lab'), '-o', str(out / 'lab0.pptm')]) == 0
T = ROOT / 'assets' / 'templates'
assert pptm.main([str(T / f'{n}.html') for n in 'kpi trend whatif pricing matrix process market ask table'.split()] + ['-o', str(out / 'nine.pptm')]) == 0
def color(text, c):
    im = Image.new('RGB', (1280, 720), c); ImageDraw.Draw(im).text((300, 280), text, fill='white', font=ImageFont.load_default(size=110)); b = io.BytesIO(); im.save(b, 'jpeg'); return b.getvalue()
d = Deck(out / 'lab0.pptm'); part = d.slides[6]
pics = [n for n in d.dom(part).getElementsByTagNameNS(P, 'pic')]
def swap(node, data): node.getElementsByTagNameNS(A, 'blip')[0].setAttributeNS(R, 'r:embed', d.link(part, R + '/image', d.put(d.free('ppt/media/page%d.jpg'), data)))
for n in pics:
    name, choice = n.getElementsByTagNameNS(P, 'cNvPr')[0].getAttribute('name'), n.parentNode.localName == 'Choice'
    if choice: swap(n, color('UNDER', '#15803d') if name == 'htmlStill' else color('TOP', '#1d4ed8'))
web = d.linked(part, WEB); rel = kids(d.rels(web), PR, 'Relationship')[0]
rel.setAttribute('Target', '../media/' + d.put(d.free('ppt/media/page%d.jpg'), color('SNAPSHOT', '#b91c1c')).split('/')[-1])
part = d.slides[7]; tree = d.tree(8); rid = d.link(part, R + '/slide', d.slides[0])
tree.appendChild(tree.ownerDocument.importNode(minidom.parseString(f'''<p:sp xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:nvSpPr><p:cNvPr id="90" name="native link"><a:hlinkClick r:id="{rid}" action="ppaction://hlinksldjump"/></p:cNvPr><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="6096000" y="4500000"/><a:ext cx="4000000" cy="1200000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="DC2626"><a:alpha val="60000"/></a:srgbClr></a:solidFill></p:spPr>
<p:txBody><a:bodyPr anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="en-US" sz="3200" b="1"/><a:t>NATIVE to 1</a:t></a:r></a:p></p:txBody></p:sp>''').documentElement, True))
d.save(out / 'lab.pptm')
with zipfile.ZipFile(out / 'lab.pptm') as src, zipfile.ZipFile(out / 'back.pptm', 'w', zipfile.ZIP_DEFLATED) as z:
    for i in src.infolist():
        b = src.read(i)
        z.writestr(i, b.replace(b'office/word/2026/wordml/icanvas', b'office/word/2099/wordml/nothing') if i.filename.startswith('ppt/slides/slide') else b)
