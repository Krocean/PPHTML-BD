"""decks.py OUT NAME... : the decks of plan.sh, made by the builder of this repository.
lab: when the styles of a page count; keys: who gets the keys after a click; nine: nine templates.
A name that ends in "2" is the same deck, but each block writes its page with document.write."""
import html, json, re, sys, zipfile
from pathlib import Path
from xml.dom import minidom
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / 'scripts')); sys.dont_write_bytecode = True
import pptm
from page_prep import js
from deck import Deck, R, A, P
T = ROOT / 'assets' / 'templates'
ZONES = 'none win.blur parent top tab field all copy'.split()

def page(name, n, title, more='', script='', scroll=False):
    """A page with a log. The square in the corner tells run.sh the number of the slide."""
    zones = ''.join(f'<button class="z" style="left:{40 + 150 * i}px">{z}</button>' for i, z in enumerate(ZONES))
    rest = ''.join(f'<section>{i}</section>' for i in range(1, 6)) if scroll else ''
    file = out / f'{name}.html'
    file.write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title><style>:root{{--pc:rgb(1,2,200)}}.pc{{color:var(--pc)}}
html,body{{margin:0;width:1280px;{'' if scroll else 'height:720px;overflow:hidden;'}background:#f8fafc;color:#111;font:22px/30px "Noto Sans KR",sans-serif}}h1{{position:absolute;left:40px;top:6px;margin:0;font:700 36px/50px "Noto Serif KR",serif}}
#log{{position:absolute;left:40px;top:56px;width:1200px;overflow:hidden;margin:0;font:14px/19px "Geist",monospace;white-space:pre}}#bar{{position:absolute;left:40px;top:560px;width:40px;height:10px;background:#e11d48}}section{{height:600px;font-size:200px;line-height:600px;text-align:right}}
.z{{position:absolute;top:580px;width:130px;height:60px;border:2px solid #111;background:#fff;font:700 20px "Noto Sans KR"}}</style></head><body><i style="position:fixed;right:0;bottom:0;width:60px;height:60px;z-index:9;background:rgb({25 * n},{255 - 25 * n},128)"></i>
<h1>{title}</h1><pre id="log"></pre><div id="bar"></div>{zones}{rest}<script>{script}</script><script src="{HERE / 'log.js'}"></script>{more}</body></html>''', encoding='utf-8')
    return str(file)

def build(name, pages):
    assert pptm.main([*map(str, pages), '-o', str(out / f'{name}.pptm')]) == 0
    return out / f'{name}.pptm'

def lab(name):
    build(name, [page('l1', 1, 'styles over time'), page('l2', 2, 'what makes them count', script='window.OPS=1'), T / 'kpi.html', T / 'trend.html'])

def keys(name):
    grab = '<script>addEventListener("pptshow",()=>{window.focus();say("window.focus()")})</script>'
    file = build(name, [page(f'k{n}', n, f'slide {n}', more=grab if n == 4 else '', scroll=n == 7) for n in (1, 2, 3, 4, 5, 7, 8)])
    d = Deck(file)
    def shape(tree, x, y, w, h, color, more='', text=''):
        tree.appendChild(tree.ownerDocument.importNode(minidom.parseString(f'''<p:sp xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:nvSpPr><p:cNvPr id="90" name="native">{more}</p:cNvPr><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x * 9525}" y="{y * 9525}"/><a:ext cx="{w * 9525}" cy="{h * 9525}"/></a:xfrm>
<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></p:spPr><p:txBody><a:bodyPr anchor="ctr"/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US" sz="2800"/><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>''').documentElement, True))
    n = d.add_slide()                      # slide 6 has no page
    order = d.slides; order.insert(5, order.pop())
    ids = d.pres.getElementsByTagNameNS(P, 'sldIdLst')[0]; nodes = [i for i in ids.childNodes if i.nodeType == 1]; ids.insertBefore(nodes[-1], nodes[5])
    shape(d.tree(6), 1220, 660, 60, 60, '%02X%02X80' % (150, 105)); shape(d.tree(6), 100, 100, 500, 100, 'DC2626', text='a slide without a page')
    rid = d.link(d.slides[7], R + '/slide', d.slides[0])
    shape(d.tree(8), 640, 440, 420, 100, 'DC2626', f'<a:hlinkClick r:id="{rid}" action="ppaction://hlinksldjump"/>', 'link to slide 1')
    d.save(file)

def nine(name):
    build(name, [T / f'{n}.html' for n in 'kpi trend whatif pricing matrix process market ask table'.split()])

def written(src, dst):
    load = '<!doctype html><html><head><meta charset="utf-8"><title></title></head><body><script>(function(h){document.open();document.write(h);document.close()})(PAGE)</script></body></html>'
    def new(m): return m[1] + html.escape(json.dumps(load.replace('PAGE', js(json.loads(html.unescape(m[2]))))), quote=True) + '"'
    with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
        for i in a.infolist():
            b = a.read(i)
            z.writestr(i, re.sub(r'(name="contentBlockHtml" value=")([^"]*)"', new, b.decode()).encode() if '/webextension' in i.filename and i.filename.endswith('.xml') else b)

for name in sys.argv[2:]:
    first = name.rstrip('2')
    if not (out / f'{first}.pptm').exists(): globals()[first](first)
    if name != first: written(out / f'{first}.pptm', out / f'{name}.pptm')
