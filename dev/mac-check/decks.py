"""decks.py OUT NAME... : the decks of plan.sh, made by the builder of this repository.
lab: styles, scrolling, modules and files in a block; keys: who gets the keys after a click; nine: nine templates; free: pages written
without the kit; ruler: where on the screen a page stands; shapes: pages as ordinary shapes. free and shapes bring the browser's
own pictures of their pages with them."""
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / 'scripts')); sys.dont_write_bytecode = True
import pptm
T = ROOT / 'assets' / 'templates'

def page(name, n, title, more='', scroll=False):
    """A page with a log. The square in the corner tells run.sh the number of the slide."""
    rest = ''.join(f'<section>{i}</section>' for i in range(1, 6)) if scroll else ''
    file = out / f'{name}.html'
    file.write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title><style>:root{{--pc:rgb(1,2,200)}}.pc{{color:var(--pc)}}
html,body{{margin:0;width:1280px;{'' if scroll else 'height:720px;overflow:hidden;'}background:#f8fafc;color:#111;font:22px/30px "Noto Sans KR",sans-serif}}h1{{position:absolute;left:40px;top:6px;margin:0;font:700 36px/50px "Noto Serif KR",serif}}
#log{{position:absolute;left:40px;top:56px;width:1200px;overflow:hidden;margin:0;font:14px/19px "Geist",monospace;white-space:pre}}#bar{{position:absolute;left:40px;top:560px;width:40px;height:10px;background:#e11d48}}section{{height:600px;font-size:200px;line-height:600px;text-align:right}}
#box{{position:absolute;left:40px;top:590px;width:300px;height:100px;overflow:auto;background:#e2e8f0}}#box p{{height:1000px;margin:0}}#clock{{position:absolute;right:40px;top:8px;font:700 30px/50px "Geist",monospace}}</style></head><body><i class="pc" style="position:fixed;right:0;bottom:0;width:60px;height:60px;z-index:9;background:rgb({25 * n},{255 - 25 * n},128)"></i>
<h1>{title}</h1><b id="clock"></b><pre id="log"></pre><div id="bar"></div>{more}{rest}<script src="{HERE / 'log.js'}"></script></body></html>''', encoding='utf-8')
    return file

def build(name, pages):
    assert pptm.main([*map(str, pages), '-o', str(out / f'{name}.pptm')]) == 0

def beside(count, name):
    """The browser's own pictures of the pages, as the slide show would put them on the screen."""
    from PIL import Image
    for i in range(1, count + 1):
        screen = Image.new('RGB', (1024, 768)); screen.paste(Image.open(out / f'page-{i:02}.jpg').convert('RGB').resize((1024, 576), Image.LANCZOS), (0, 96)); screen.save(out.parent / f'full-{name}-browser-{i}.jpg', quality=95)

def lab():
    (out / 'word.js').write_text('export const word = "a module with"; export default () => import.meta.url.length;')
    module = '''<p id="o" style="position:absolute;left:400px;top:600px">-</p><script type="application/json" id="data">{"a":"data"}</script><template id="t"><b> and a template</b></template><script type="module">
import size, { word } from './word.js'; const o = document.getElementById('o'), d = document.getElementById('data'); o.textContent = [word, JSON.parse(d.textContent).a, d.type, size() > 0].join(' '); o.append(document.getElementById('t').content.cloneNode(true));</script>'''
    build('lab', [page('l1', 1, 'styles, a module', module), page('l2', 2, 'scrolling', '<div id="box"><p>1</p><p>2</p></div>', scroll=True), HERE / 'pages/ways/index.html', ROOT / 'dev/policy-page/index.html'])

def keys():
    build('keys', [page(f'k{n}', n, f'slide {n}', '<input style="position:absolute;left:400px;top:600px;width:300px;font-size:24px" value="text">' if n == 3 else '', scroll=n == 5) for n in range(1, 7)])

def turns():
    """How soon after the key is a page there, and what is seen until then?"""
    P = HERE / 'pages'; (out / 't2.html').write_bytes((P / 'many.html').read_bytes())
    build('turns', [page('t1', 1, 'slide 1'), out / 't2.html', T / 'kpi.html', page('t4', 4, 'slide 4'), P / 'back2.html', T / 'trend.html', page('t7', 7, 'slide 7'), P / 'many.html'])

def nine():
    build('nine', [T / f'{n}.html' for n in 'kpi trend whatif pricing matrix process market ask table'.split()])

def shapes():
    # every line of text stands on a red line, which is a box of its own: does PowerPoint put the letters where the browser does?
    look = f'''<!doctype html><meta charset="utf-8"><title>baselines</title><style>body{{margin:0;height:720px;overflow:hidden;background:#fff;color:#111}}
p{{position:absolute;left:40px;margin:0}}p i{{position:absolute;left:0;width:100%;height:1px;background:#e11d48}}</style>LINES<script>
addEventListener("load", () => document.fonts.ready.then(() => {{ for (const p of document.querySelectorAll("p")) {{ const m = document.createElement("span"); m.style.cssText = "display:inline-block"; p.prepend(m); const y = m.getBoundingClientRect().bottom - p.getBoundingClientRect().top; m.remove(); p.lastChild.style.top = y + "px"; }} }}));</script>'''
    line = lambda text, font, x, y, width='': f'<p style="font:{font};left:{x}px;top:{y}px;{width and f"width:{width}px"}">{text}<i></i></p>'        # noqa: E731
    fonts = ''.join(line(f'{f} 글자 Hpx 38,250', f"56px/1.2 '{f}'", 40, 20 + 100 * i) for i, f in enumerate(('Noto Sans KR', 'Apple SD Gothic Neo', 'Arial', 'Georgia')))
    fonts += ''.join(line(f'여러 줄의 글은 줄 높이 {h}로 섭니다. <b>굵은 글자</b>와 Latin words, 그리고 숫자 2,400이 섞여 있고 저절로 줄이 바뀝니다.', f"{w} 26px/{h} '{f}'", 40 + 600 * (i % 2), 430 + 140 * (i // 2), 560)
                     for i, (f, w, h) in enumerate((('Noto Sans KR', 400, 1.7), ('Noto Sans KR', 700, 1.1), ('Apple SD Gothic Neo', 400, 1.7), ('Arial', 400, 1.1))))
    sizes, x = '', 20
    for weight in 400, 700:
        for part in range(18, 50, 2), range(50, 74, 2):
            y = 10
            for size in part:
                if y + size * 1.25 > 715:
                    x, y = x + 210, 10
                sizes += line(f'글H{size}', f"{weight} {size}px/1.2 'Noto Sans KR'", x, y)
                y += round(size * 1.25)
            x += 150 if part[0] < 50 else 210
    pages = []
    for name, lines in ('s1', fonts), ('s2', sizes):
        pages.append(out / f'{name}.html')
        pages[-1].write_text(look.replace('LINES', lines), encoding='utf-8')
    pages += [ROOT / 'dev' / 'shapes-page.html', T / 'kpi.html', T / 'pricing.html', T / 'table.html']
    assert pptm.main([*map(str, pages), '--shapes', '--pictures', str(out), '-o', str(out / 'shapes.pptx')]) == 0
    beside(len(pages), 'shapes')

def free():
    """Pages as people write them, without the kit: the body out of PowerPoint's element, the old mode evened out, whole backgrounds."""
    files = [HERE / 'pages' / f'{n}.html' for n in 'report places first first2 layer back back2 back3 free full many'.split()]
    assert pptm.main([*map(str, files), '--pictures', str(out), '-o', str(out / 'free.pptm')]) == 0
    beside(len(files), 'free')

def last():
    """What a page of one's own does in the block: checks.html says it itself, the links are clicked, parts come one after another."""
    frag = out / 'frag.html'
    frag.write_text(f'''<!doctype html><meta charset="utf-8"><title>parts</title><link rel="stylesheet" href="{ROOT / 'assets/kit/kit.css'}"><style>body{{margin:0;height:720px;overflow:hidden;font:40px/60px monospace}}p{{margin:40px}}</style>
<p>parts</p><p class="ph-frag">one</p><p class="ph-frag">two</p><p class="ph-frag">three</p><script src="{ROOT / 'assets/kit/kit.js'}"></script><script src="{ROOT / 'assets/kit/kit-deck.js'}"></script><script>PH.deck()</script>''', encoding='utf-8')
    build('last', [HERE / 'pages/checks.html', HERE / 'pages/links.html', frag])

LINKS = {'spot': '<a id="t" href="#down">a spot of the page</a>', 'page': '<a id="t" href="l-spot.html">a page of the deck</a>', 'outside': '<a id="t" href="https://example.com/">outside</a>',
         'blank': '<a id="t" href="https://example.com/" target="_blank">outside, a new window</a>', 'open': """<button id="t" onclick="say('open: ' + window.open('https://example.com/'))">window.open</button>""",
         'hash': """<button id="t" onclick="location.hash = 'down'">location.hash</button>""", 'push': """<button id="t" onclick="history.pushState({a: 1}, '', '?x=1'); say('state ' + JSON.stringify(history.state) + ' search ' + location.search); history.back()">pushState, back</button>""",
         'form': '<form><input name="a" value="1"><button id="t">send</button></form>', 'save': '<a id="t" download="x.txt" href="data:text/plain,hi">save a file</a>',
         'script': """<button id="t" onclick="location.href='l-spot.html'">by a script</button>""",
         'late': """<div id="t"></div><script>document.getElementById('t').innerHTML = '<button style="width:400px;height:120px" onclick="location.href=&#39;l-spot.html&#39;">by a script, made later</button>'</script>""", 'reload': '<button id="t" onclick="location.reload()">reload</button>', 'mail': '<a id="t" href="mailto:someone@example.com">mail</a>',
         'stopped': '<div onclick="event.stopPropagation()"><a id="t" href="l-spot.html">a page of the deck, in a box that keeps the click</a></div>',
         'asks': """<button id="t" onclick="const t0 = Date.now(); say(['alert', alert('A'), 'confirm', confirm('C'), 'prompt', prompt('P', 'x'), Date.now() - t0, 'ms'].join(' '))">alert, confirm, prompt</button>"""}

def links():
    """What a click on a link does in the block, one kind a slide: the target stands in the middle of it."""
    text = (HERE / 'pages/link.html').read_text(encoding='utf-8'); files = []
    for name, target in LINKS.items():
        files.append(out / f'l-{name}.html'); files[-1].write_text(text.replace('NAME', name).replace('TARGET', target), encoding='utf-8')
    build('links', files)

def facts():
    """Popovers, dialogs, the places that a real click tells, view transitions on two grounds, menus of the system: the pages say it."""
    files = [HERE / f'pages/facts{n}.html' for n in (4, 5, 6)]
    for name, ground, ink in ('light', '#e8eefc', '#111'), ('dark', '#101828', '#eee'):
        files.append(out / f'facts7-{name}.html'); files[-1].write_text((HERE / 'pages/facts7.html').read_text(encoding='utf-8').replace('GROUND', ground).replace('INK', ink), encoding='utf-8')
    build('facts', [*files, HERE / 'pages/facts8.html'])

def final():
    """The last look at what the runs before this one found: popovers in a window that is higher than what is seen, places of a real click, the
    wheel on a short page that listens to it and on a map of d3."""
    short = out / 'short.html'; short.write_text((HERE / 'pages/wheel.html').read_text(encoding='utf-8').replace('NAME', 'short').replace('CSS', '').replace('BODY', '').replace('START', ''), encoding='utf-8')
    build('final', [HERE / 'pages/facts4.html', HERE / 'pages/facts6.html', short, HERE / 'pages/facts9.html', HERE / 'pages/words.html', HERE / 'pages/controls.html'])

def same():
    build('same', [HERE / 'pages/same.html', *(HERE / f'pages/r{i}.html' for i in range(1, 9))])

def zoom():
    """What does PowerPoint's zoom do to lengths of every kind, to painted things and to letters under a filter? The pages know what Chrome says."""
    build('zoom', [HERE / f'pages/{n}.html' for n in ['nums', 'names', 'facts10', 'tab1', 'tab2', 'svg1', 'paint1', 'li1', 'li3', *(f's{i:02}' for i in range(1, 16))]])

REAL = """051-exchange-rate-chalkboard:4 010-twelfth-cat-card:5 094-band-bias-pitch:4 095-dog-adoption-proposal:3 028-eink-note-keynote:3,4,9 027-score-marks-rebrand:1 039-open-both-envelopes:3
024-closing-route-map:2,5 059-school-route-safety-map:4,8 087-lifetime-cashflow:2 088-wall-knockdown-plan:3 071-regex-backtracking-freeze:5 081-bus-route-reorg:4
005-market-size-by-hands:1 007-price-increase-breakeven:6 032-interview-assumptions:5 040-handover-calendar:9 056-class-golden-bell:7 057-parent-meeting-duty:3 063-privacy-training-hands:2 030-festival-sponsorship-scale:3
044-causal-dag-proposal:3 046-exit-pillar-talk:5 018-org-reorg-blueprint:5 068-vanishing-chalkboard-cram:3 016-retro-promises:2 076-three-strike-roadmap:2 084-court-timeline-argument:5 037-promotion-evidence-audit:1
002-laundry-receipt-ir:9 019-live-annual-roadmap:5 043-thesis-defense:7,15 003-grant-rubric-eval:11 022-callcenter-bid-tracker:6 075-ab-test-peeking:3 100-apartment-council-meeting:10"""

def real():
    """Two very large pages, one of them packed (block.py), and slides of the published decks, renewed here."""
    import os
    import urllib.request
    from base64 import b64encode
    from io import BytesIO
    from PIL import Image
    from deck import Deck
    def noise():
        b = BytesIO(); Image.frombytes('RGB', (360, 270), os.urandom(360 * 270 * 3)).save(b, 'PNG'); return b64encode(b.getvalue()).decode()
    files = []
    for name, count, fill in ('big1', 20, 0), ('big2', 12, 330000):
        files.append(out / f'{name}.html')
        files[-1].write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title><style>body{{margin:0;height:720px;overflow:hidden;background:#fef9c3;font:24px/1.4 "Noto Sans KR",sans-serif}}
h1{{margin:14px 40px 0;font-size:40px}}p{{margin:0 40px}}div{{position:absolute;left:40px;right:40px;bottom:20px;display:grid;grid-template-columns:repeat(7,1fr);gap:8px}}img{{width:100%;display:block}}</style></head><body>
<h1>아주 큰 장 {name}: 그림 {count}장</h1><p id="o">스크립트가 아직 돌지 않았습니다</p><div>{"".join(f'<img alt="" src="data:image/png;base64,{noise()}">' for _ in range(count))}</div><script type="text/plain">{"A" * fill}</script>
<script>const t=performance.now();setInterval(()=>{{const all=[...document.images];document.getElementById("o").textContent="그려진 그림 "+all.filter(i=>i.complete&&i.naturalWidth).length+" / "+all.length+", 첫 스크립트 "+Math.round(t)+" ms, 문서 "+document.documentElement.outerHTML.length+"자"}},700)</script></body></html>''', encoding='utf-8')
    for x in REAL.split():
        name, slides = x.split(':')
        local = Path(os.environ.get('OLD', out)) / f'{name}.pptm'
        if not local.is_file(): local.write_bytes(urllib.request.urlopen(f'https://github.com/Krocean/ppt-html-100-decks/releases/download/v1.0/{name}.pptm').read())
        pages = Deck(local).pages()
        for n in slides.split(','):
            files.append(out / f'{name[:3]}-{int(n):02}.html'); files[-1].write_text(pages[int(n)]['html'], encoding='utf-8')
    build('real', files)
    from xml.etree import ElementTree
    d = Deck(out / 'real.pptm')
    for n in sorted((n for n in d.info if b'contentBlockHtml' in d.read(n)), key=lambda n: int(re.search(r'\d+', n.split('/')[-1])[0]))[:2]:
        print(n, *(len(json.loads(p.get('value'))) for p in ElementTree.fromstring(d.read(n)).iter() if p.get('name') == 'contentBlockHtml'), 'letters')
    print('slides:', *(f.stem for f in files))

def packs():
    """A packed page stayed white in the real PowerPoint: which part of it does the block refuse? Every page says in a log of its own how far it came."""
    import os
    from base64 import b64encode
    from io import BytesIO
    from PIL import Image
    import block
    import zlib
    def noise():
        b = BytesIO(); Image.frombytes('RGB', (360, 270), os.urandom(360 * 270 * 3)).save(b, 'PNG'); return b64encode(b.getvalue()).decode()
    normal, letters = block.packed, [chr(0x3400 + n) for n in range(0x7000)] + [chr(0xAC00 + n) for n in range(0x1000)]
    def dense(data):
        data += bytes(-len(data) % 15)
        return ''.join([letters[n >> k & 0x7FFF] for n in (int.from_bytes(data[i:i + 15], 'big') for i in range(0, len(data), 15)) for k in range(105, -1, -15)])
    LOG = """const T0=performance.now(),P=document.createElement("pre");P.style.cssText="position:fixed;right:0;top:0;z-index:2147483647;margin:0;background:#ff0;color:#000;font:13px/16px monospace;white-space:pre-wrap;width:560px";
const L=s=>{P.append(Math.round(performance.now()-T0)+" "+s+"\\n");if(P.parentNode!==document.documentElement)document.documentElement.append(P)};addEventListener("error",e=>L("error "+e.message+" "+e.lineno));addEventListener("unhandledrejection",e=>L("rejected "+e.reason));
const IDS=()=>[...document.body.children].map(e=>e.nodeName+(e.id?"#"+e.id:"")+":"+e.offsetHeight).slice(0,9).join(" ");
setTimeout(()=>L("3 s: dom "+document.documentElement.outerHTML.length+" "+innerWidth+"x"+innerHeight+" "+document.visibilityState+" "+IDS()),3000);setTimeout(()=>L("9 s: dom "+document.documentElement.outerHTML.length+" "+IDS()),9000);
"""
    UNPACK = """const unpack=(text,size)=>{const bytes=new Uint8Array(size);for(let i=0,k=0,n=0,bits=0;i<text.length;i++){const c=text.charCodeAt(i);bits=bits<<15|c-(c<0xAC00?0x3400:0x3C00);for(n+=15;n>7;)bytes[k++]=bits>>(n-=8)}return bytes};
const box=document.getElementById("container")||document.body,inflate=b=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("deflate"))).text();
const run=()=>{let n=0;for(const old of box.querySelectorAll("script")){document.body.append(Object.assign(document.createElement("script"),{text:old.text}));old.remove();n++}L("scripts "+n)};
"""
    HOW = {
        'log': """(async()=>{L("start "+TEXT.length+" box "+box.id);const b=unpack(TEXT,SIZE);L("bytes "+b.length);const t=await inflate(b);L("text "+t.length);box.innerHTML=t;L("html "+box.innerHTML.length+" "+box.childNodes.length);run()})().catch(e=>L("failed "+e))""",
        'range': """(async()=>{L("start "+TEXT.length);const t=await inflate(unpack(TEXT,SIZE));L("text "+t.length);const r=document.createRange();r.selectNodeContents(box);const f=r.createContextualFragment(t);L("fragment "+f.childNodes.length);box.replaceChildren(f);L("in "+box.childNodes.length)})().catch(e=>L("failed "+e))""",
        'parts': """(async()=>{L("start "+TEXT.length);const t=await inflate(unpack(TEXT,SIZE)),kept=[];L("text "+t.length);const s=t.replace(/data:image\\/png;base64,[A-Za-z0-9+\\/=]{1000,}/g,m=>(kept.push(m),"data:,"+(kept.length-1)));L("small "+s.length+" kept "+kept.length);box.innerHTML=s;L("html "+box.childNodes.length);run();for(const i of document.querySelectorAll('img[src^="data:,"]')){i.src=kept[+i.getAttribute("src").slice(6)];}L("pictures")})().catch(e=>L("failed "+e))""",
        'sync': """try{L("start "+TEXT.length);const t=new TextDecoder().decode(unpack(TEXT,SIZE));L("text "+t.length);box.innerHTML=t;L("html "+box.childNodes.length);run()}catch(e){L("failed "+e)}"""}
    def packed(doc, height, most=5200000):
        kind = re.search(r'name="pack" content="(\w+)"', doc)
        if not kind: return normal(doc, height, most)
        if kind[1] == 'now': return force(doc, height)
        data = doc.encode('utf-8', 'replace'); data = data if kind[1] == 'sync' else zlib.compress(data, 9); size = len(data)
        return f'<!DOCTYPE html><body><div style="height:{height}px"></div><script>{{{LOG}{UNPACK}const TEXT="{dense(data)}",SIZE={size};{HOW[kind[1]]}}}</script>'
    def force(doc, height):         # the code of now, also for a short page
        data = zlib.compress(doc.encode('utf-8', 'replace'), 9)
        return f'<!DOCTYPE html><body><div style="height:{height}px"></div><script>' + block.asset('packed.js').replace('__PAGE__', f'"{dense(data)}",{len(data)}') + '</script>'
    block.packed = packed
    files = []
    def page(name, kind, count, more=''):
        files.append(out / f'{name}.html')
        files[-1].write_text(f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title>{f'<meta name="pack" content="{kind}">' if kind else ''}<style>body{{margin:0;height:720px;overflow:hidden;background:#fef9c3;font:24px/1.4 "Noto Sans KR",sans-serif}}
h1{{margin:14px 40px 0;font-size:40px}}p{{margin:0 40px}}div{{position:absolute;left:40px;right:40px;bottom:20px;display:grid;grid-template-columns:repeat(10,1fr);gap:6px}}img{{width:100%;display:block}}</style></head><body>
<h1>{name}</h1><p id="o">스크립트가 아직 돌지 않았습니다</p><div id="d">{"".join(f'<img alt="" src="data:image/png;base64,{noise()}">' for _ in range(count))}</div>
<script>const t=performance.now();setInterval(()=>{{const all=[...document.images];document.getElementById("o").textContent="그림 "+all.filter(i=>i.complete&&i.naturalWidth).length+" / "+all.length+", 첫 스크립트 "+Math.round(t)+" ms, 문서 "+document.documentElement.outerHTML.length+"자"}},700)</script>{more}</body></html>""", encoding='utf-8')
    grow = '<script>const one="data:image/png;base64,%s";let k=0;const go=setInterval(()=>{const i=new Image;i.src=one.slice(0,-9)+String(k).padStart(5,"0")+one.slice(-4);document.getElementById("d").append(i);if(++k>19)clearInterval(go)},450)</script>' % noise()
    for a in (('01-small-log', 'log', 0), ('02-small-now', 'now', 0), ('03-40-log', 'log', 10), ('04-51-log', 'log', 13), ('05-55-log', 'log', 14), ('06-78-log', 'log', 20), ('07-78-now', 'now', 20), ('08-grow', '', 0, grow), ('09-78-sync', 'sync', 20), ('10-78-parts', 'parts', 20), ('11-78-range', 'range', 20), ('12-78-log', 'log', 20)): page(*a)
    build('packs', files)

def quick():
    flash('quick', (('f1', ''), ('f2', ''), ('f3', ''), ('f2', 'green'), ('f3', 'green'), ('f4', ''), ('f3', 'green'), ('f2', '')))

def flash(deck='flash', slides=(('f1', ''), ('f2', ''), ('f3', ''), ('f2', 'green'), ('f3', 'green'), ('f4', ''), ('f2', ''))):
    """What is seen from the key to the page on a slow Mac? The pages write down their times. Those of the second round have a green ground
    from their first style on, until block-shim.js paints: is what is seen white before that the page, or not yet?"""
    import block
    real, files = block.document, []
    for n, (name, ground) in enumerate(slides, 1):
        files.append(out / f'{n}-{name}{ground}.html'); files[-1].write_text((HERE / f'pages/{name}.html').read_text(encoding='utf-8').replace('</title>', f' {ground}</title>', 1), encoding='utf-8')
    def document(doc, *more, **named):
        whole = real(doc, *more, **named)
        if ' green</title>' not in doc: return whole
        assert whole.count('<style>/* ppt-html fit stage */') == 1 and len(re.findall(r'(?<=, true\);)\s*paint\(\);', whole)) == 1
        whole = whole.replace('<style>/* ppt-html fit stage */', '<style>/* ground */html{background:#0a0}</style><style>/* ppt-html fit stage */')
        return re.sub(r'(?<=, true\);)\s*paint\(\);', 'for (const s of doc.querySelectorAll("style")) if (s.textContent.startsWith("/* ground")) s.remove(); paint();', whole)
    block.document = document
    build(deck, files)
    block.document = real

def ua():
    build('ua', [HERE / 'pages/ua1.html', HERE / 'pages/controls.html'])

def presses():
    build('presses', [HERE / 'pages/facts6.html', HERE / 'pages/words.html'])

def wheel():
    """Two fingers and a wheel over pages that do not scroll but listen, as a map or a chart does: what makes PowerPoint hand it to them?"""
    text, files, long = (HERE / 'pages/wheel.html').read_text(encoding='utf-8'), [], ''.join(f'<section>{i}</section>' for i in range(1, 8))
    layer = lambda more, size='width:1px;height:1px': f'<i style="position:fixed;left:0;top:0;{size};{more}"></i>'        # noqa: E731
    box = lambda more: f'<div style="position:fixed;left:0;top:0;width:20px;height:20px;overflow:auto;{more}"><div style="height:99px"></div></div>'        # noqa: E731
    for n, (name, body, start) in enumerate((
            ('long', long, ''), ('long, over something fixed', long + '<div id="over"></div>', ''), ('short', '', ''), ('a layer of 1 px', layer('will-change:transform'), ''), ('a hidden layer of 1 px', layer('will-change:transform;visibility:hidden'), ''),
            ('a layer of 0 px', layer('will-change:transform', 'width:0;height:0'), ''), ('a layer of 1 px in 3D', layer('transform:translateZ(0)'), ''), ('a layer over all, for no pointer', layer('will-change:transform;pointer-events:none', 'width:100%;height:100%'), ''),
            ('a hidden layer over all', layer('will-change:transform;visibility:hidden', 'width:100%;height:100%'), ''), ('a hidden box that scrolls', box('visibility:hidden'), ''), ('a clear box that scrolls', box('opacity:0'), ''),
            ('a canvas', '<canvas id="k" width="300" height="200" style="position:absolute;left:700px;top:300px"></canvas>', "const x = document.getElementById('k').getContext('2d'); x.fillStyle = '#fed7aa'; x.fillRect(0, 0, 300, 200);"),
            ('a canvas in 3D', '<canvas id="k" width="300" height="200" style="position:absolute;left:700px;top:300px"></canvas>', "const x = document.getElementById('k').getContext('webgl'); say('webgl ' + !!x); if (x) { x.clearColor(1, .8, .6, 1); x.clear(x.COLOR_BUFFER_BIT); }"),
            ('something that moves', layer('background:#d97757', 'width:9px;height:9px') + '<style>i{animation:m 2s linear infinite}@keyframes m{to{transform:translateX(200px)}}</style>', '')), 1):
        files.append(out / f'w{n:02}.html'); files[-1].write_text(text.replace('NAME', name).replace('CSS', '').replace('BODY', body).replace('START', start), encoding='utf-8')
    build('wheel', files)

def early():
    """A link to the outside that is pressed again and again while its page is loaded: slides 4, 12, 20 as they are, in 8, 16, 24 without the
    line of block-shim.js that waits for the page. The slides between keep PowerPoint from having them ready."""
    import block
    text, real, files = (HERE / 'pages/link.html').read_text(encoding='utf-8'), block.document, []
    for n in range(1, 25):
        name = f'e{n:02}-' + ('between' if n % 4 else 'without' if n % 8 == 0 else 'with')
        files.append(out / f'{name}.html'); files[-1].write_text(text.replace('NAME', name).replace('TARGET', LINKS['outside' if n % 12 else 'page']), encoding='utf-8')
    def document(doc, *more, **named):
        whole = real(doc, *more, **named); guard = re.search(r'for \(const type of \["click", "submit"\]\).*?, true\);', whole)
        return whole.replace(guard[0], '') if '-without</title>' in doc else whole
    block.document = document
    build('early', files)

def ruler(name='ruler', size='16:9'):
    page = str(HERE / 'pages' / 'ruler.html')
    job = {'slideSize': size, 'out': f'{name}.pptm', 'pages': [page, {'html': page, 'area': {'left': 101.3, 'top': 57.7, 'width': 655.5, 'height': 397.3}}]}
    (out / f'{name}.json').write_text(json.dumps(job))
    assert pptm.main([str(out / f'{name}.json')]) == 0

def ruler43():
    ruler('ruler43', '4:3')

def long():
    """A deck as long as they come: all example pages three times. Does it open, and do its last slides turn as fast as its first?"""
    build('long', sorted(T.glob('*.html')) * 3)

def over():
    """A slide of its own with a mark for a page, and a circle that stands above the mark and half beside it: is it seen in the show?"""
    page('o1', 1, 'a page in the middle')
    items = [{'t': 'text', 'x': 40, 'y': 20, 'w': 900, 'h': 60, 's': 'The slide behind the page', 'z': 30}, {'t': 'text', 'x': 140, 'y': 120, 'w': 1000, 'h': 500, 's': '{{html:o1.html}}', 'z': 30},
             {'t': 'ellipse', 'x': 60, 'y': 300, 'w': 200, 'h': 200, 'fill': '#e11d48'}, {'t': 'text', 'x': 700, 'y': 560, 'w': 500, 'h': 50, 's': 'words above the page', 'z': 30}]
    (out / 'items.json').write_text(json.dumps({'w': 1280, 'h': 720, 'bg': '#fef3c7', 'items': items}))
    assert pptm.main([str(out / 'items.json'), '-o', str(out / 'group.pptx')]) == 0
    with ZipFile(out / 'group.pptx') as a, ZipFile(out / 'mark.pptx', 'w') as b:        # the shapes out of their group: a mark stands on the slide itself
        for name in a.namelist():
            b.writestr(name, re.sub(rb'<p:grpSp [^>]*><p:nvGrpSpPr>.*?</p:grpSpPr>|</p:grpSp>', b'', a.read(name), flags=re.S))
    assert pptm.main([str(out / 'mark.pptx'), '-o', str(out / 'over.pptm')]) == 0

for name in sys.argv[2:]:
    globals()[name]()
