"""decks.py OUT NAME... : the decks of plan.sh, made by the builder of this repository.
lab: styles, scrolling, modules and files in a block; keys: who gets the keys after a click; nine: nine templates; free: pages written
without the kit; ruler: where on the screen a page stands; shapes: pages as ordinary shapes. free and shapes bring the browser's
own pictures of their pages with them."""
import json
import re
import subprocess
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
    """Very large pages: packed ones of several sizes (block.py), one of them with a log, one with two million Hangul letters that goes
    as it is, and one that is short enough as a text but not as the JSON in the file."""
    import os
    from base64 import b64encode
    from io import BytesIO
    from PIL import Image
    import block
    def noise():
        b = BytesIO(); Image.frombytes('RGB', (360, 270), os.urandom(360 * 270 * 3)).save(b, 'PNG'); return b64encode(b.getvalue()).decode()
    normal = block.packed
    LOG = """const T0=performance.now(),P=document.createElement("pre");P.style.cssText="position:fixed;right:0;top:0;z-index:2147483647;margin:0;background:#ff0;color:#000;font:13px/16px monospace;white-space:pre-wrap;width:560px";
const L=s=>{P.append(Math.round(performance.now()-T0)+" "+s+"\\n");if(P.parentNode!==document.documentElement)document.documentElement.append(P)};addEventListener("error",e=>L("error "+e.message+" "+e.lineno));addEventListener("unhandledrejection",e=>L("rejected "+e.reason));
L("start "+document.visibilityState+" "+innerWidth);addEventListener("visibilitychange",()=>L(document.visibilityState));addEventListener("pptshow",()=>L("pptshow"));
setTimeout(()=>L("3 s: dom "+document.documentElement.outerHTML.length+" "+innerWidth+"x"+innerHeight),3000);
"""
    def packed(doc, height, most=5200000):
        kind = re.search(r'name="pack" content="(\w+)"', doc)
        if not kind: return normal(doc, height, most)
        if kind[1] == 'plain': return doc
        done = normal(doc, height, len(doc) - 1 if len(doc) < most else most)
        if kind[1] == 'log':
            done = done.replace('<script>', '<script>{' + LOG, 1).replace('</script>', '}</script>', 1).replace('.text();', '.text(); L("html there " + box.childNodes.length);', 1).replace('old.remove(); }', 'old.remove(); } L("scripts have run");', 1)
            assert done.count('L("html there') == 1 == done.count('L("scripts have run")'), 'packed.js has changed'
        return done
    block.packed = packed
    files = []
    def page(name, kind, count, more=''):
        files.append(out / f'{name}.html')
        files[-1].write_text(f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title>{f'<meta name="pack" content="{kind}">' if kind else ''}<style>body{{margin:0;height:720px;overflow:hidden;background:#e0f2fe;font:24px/1.4 "Noto Sans KR",sans-serif}}
h1{{margin:14px 40px 0;font-size:40px}}p{{margin:0 40px}}div{{position:absolute;left:40px;right:40px;bottom:20px;display:grid;grid-template-columns:repeat(11,1fr);gap:6px}}img{{width:100%;display:block}}</style></head><body>
<h1>{name}</h1><p id="o">스크립트가 아직 돌지 않았습니다</p><div id="d">{"".join(f'<img alt="" src="data:image/png;base64,{noise()}">' for _ in range(count))}</div>{more}
<script>const t=performance.now();setInterval(()=>{{const all=[...document.images];document.getElementById("o").textContent="그림 "+all.filter(i=>i.complete&&i.naturalWidth).length+" / "+all.length+", 첫 스크립트 "+Math.round(t)+" ms, 문서 "+document.documentElement.outerHTML.length+"자, 딸린 글 "+(document.getElementById("x")||{{textContent:""}}).textContent.length+"자"}},700)</script></body></html>""", encoding='utf-8')
    hangul = ''.join(chr(0xAC00 + n * 7919 % 11172) for n in range(1900000))
    for a in (('01-small', 'now', 0), ('02-10', 'now', 10), ('03-20', '', 20), ('04-20-log', 'log', 20), ('05-32', '', 32), ('06-hangul', '', 8, f'<script type="text/plain" id="x">{hangul}</script>'),
              ('07-quotes', 'plain', 10, '<script type="text/plain" id="x">' + 'w" ' * 380000 + '</script>')): page(*a)
    build('packs', files)
    from xml.etree import ElementTree
    from deck import Deck
    d = Deck(out / 'packs.pptm')
    for n in sorted((n for n in d.info if b'contentBlockHtml' in d.read(n)), key=lambda n: int(re.search(r'\d+', n.split('/')[-1])[0])):
        print(n.split('/')[-1], *(f"{len(json.loads(p.get('value')))} letters, {len(p.get('value'))} in the file" for p in ElementTree.fromstring(d.read(n)).iter() if p.get('name') == 'contentBlockHtml'))

def stops():
    """Does a page stand still just after it has come, and does one whose whole body moves come at all? Every page says itself how many
    pictures it got in its first four seconds and where the longest gaps were. Those called late-... begin when the pictures come evenly."""
    import block
    normal = block.document
    def document(doc, *a, **k):
        done = normal(doc, *a, **k)
        if 'name="late"' not in doc: return done
        old = 'line.push(f); native(awake); setTimeout(awake, 700); };'
        assert done.count(old) == 1, 'block-shim.js has changed'
        return done.replace(old, """line.push(f); const from = performance.now(); let n = 0, was = 0; const step = () => { const t = performance.now(), d = t - was; was = t; if (++n > 3 && d < 45 || t - from > 1600) awake(); else native(step); }; native(step); setTimeout(awake, 2500); };
const dot = root.appendChild(doc.createElement("i")); dot.style.cssText = "all:unset;position:fixed;left:0;top:0;font:2px sans-serif;opacity:.02;pointer-events:none"; dot.textContent = ".";""")
    block.document = document
    LOG = """const raw=window["request"+"AnimationFrame"].bind(window),now=()=>performance.now(),T=now(),N=[],F=[],M=[],V=[];let seen=0,shown=0;
const see=()=>{V.push(Math.round(now()-T)+" "+document.visibilityState+" "+Math.round(innerWidth));if(document.visibilityState==="visible"&&!seen){seen=now();raw(function f(){N.push(now());if(now()-seen<4000)raw(f)});const m=setInterval(()=>{M.push(now());if(now()-seen>4000)clearInterval(m)},5)}};
document.addEventListener("visibilitychange",see);see();
addEventListener("pptshow",()=>{V.push(Math.round(now()-T)+" pptshow "+Math.round(innerWidth));if(shown)return;shown=now();(function f(){F.push(now());if(now()-shown<4000)requestAnimationFrame(f)})();
setTimeout(()=>{const gaps=(name,l)=>name+": "+l.length+" in 4 s; first "+l.slice(0,9).map(t=>Math.round(t-seen)).join(" ")+"; longest "+l.slice(1).map((t,i)=>[t-l[i],l[i]-seen]).sort((a,b)=>b[0]-a[0]).slice(0,4).map(([d,at])=>Math.round(d)+" at "+Math.round(at)).join(", ");
const p=document.createElement("pre");p.style.cssText="position:fixed;left:0;right:0;bottom:0;margin:0;z-index:9;background:#036;color:#fff;font:14px/19px monospace;padding:8px 40px 26px;white-space:pre-wrap";
p.textContent=[V.join(" | "),"pptshow "+Math.round(shown-seen)+" ms after the page is seen",gaps("pictures",N),gaps("the page's",F),gaps("timer",M)].join("\\n");document.body.append(p)},4700)});
"""
    GL = """const c=document.querySelector("canvas"),g=c.getContext("webgl"),s=(k,x)=>{const o=g.createShader(k);g.shaderSource(o,x);g.compileShader(o);return o},P=g.createProgram();
g.attachShader(P,s(g.VERTEX_SHADER,"attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}"));g.attachShader(P,s(g.FRAGMENT_SHADER,"precision mediump float;uniform float t;void main(){vec2 u=gl_FragCoord.xy/vec2(1280.,720.);gl_FragColor=vec4(.55+.3*sin(t+u.x*7.),.62+.25*sin(t*1.3+u.y*5.),.85,1.);}"));
g.linkProgram(P);g.useProgram(P);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const U=g.getUniformLocation(P,"t");(function f(){g.uniform1f(U,performance.now()/300);g.drawArrays(g.TRIANGLES,0,3);requestAnimationFrame(f)})();"""
    text = '<h1>%s</h1>' + ''.join(f'<p>{n}. 첫 화면에 나오는 보통 글입니다. Plain text of the first screen, line {n}.</p>' for n in range(1, 8))
    bar, move = '<i id="b"></i>', '(function f(){document.getElementById("b").style.transform=`translateX(${performance.now()/4%1100}px)`;requestAnimationFrame(f)})();'
    drift = '@keyframes d{from{transform:scale(1)}to{transform:scale(1.08) translate(-20px,-10px)}}%s{animation:d 9s ease-in-out infinite alternate}'
    many = text + '<div class="m">' + ''.join(f'<span style="animation-delay:{n * 20}ms">{"가나다라마바사아자차카타파하 "[n % 7:] * 3}</span>' for n in range(60)) + '</div>'
    rise = '@keyframes r{from{opacity:0;transform:translateY(30px)}}h1,p,.m span{animation:r .8s both}'
    files = []
    for n, (name, css, body, script) in enumerate((
            ('first', '', text + bar, move), ('text', '', text + bar, move), ('late-text', '', text + bar, move), ('gl-text', '', '<canvas width="1280" height="720"></canvas>' + text, GL),
            ('late-gl-text', '', '<canvas width="1280" height="720"></canvas>' + text, GL), ('gl', 'h1,p{display:none}', '<canvas width="1280" height="720"></canvas>' + text, GL),
            ('rise', rise, many, ''), ('late-rise', rise, many, ''), ('body-css', drift % 'body', text, ''), ('main-css', drift % 'main', '<main style="position:absolute;inset:0;background:#d9f99d">' + text + '</main>', ''),
            ('body-waapi', '', text, 'document.body.animate([{transform:"scale(1)"},{transform:"scale(1.08) translate(-20px,-10px)"}],{duration:9000,iterations:Infinity,direction:"alternate"});'),
            ('body-js', '', text, '(function f(){document.body.style.transform=`scale(${1.04+.04*Math.sin(performance.now()/1500)})`;requestAnimationFrame(f)})();')), 1):
        files.append(out / f'{n:02d}-{name}.html')
        files[-1].write_text(f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title>{'<meta name="late" content="1">' if 'late' in name else ''}<style>
body{{margin:0;height:720px;overflow:hidden;background:#dbeafe;font:24px/1.4 "Noto Sans KR",sans-serif}}canvas{{position:absolute;inset:0;z-index:-1}}h1{{margin:18px 40px 6px;font-size:44px}}p{{margin:0 40px}}
#b{{position:absolute;left:40px;top:470px;width:100px;height:40px;background:#e11d48}}.m{{margin:10px 40px;font-size:15px}}.m span{{display:inline-block}}{css}</style></head><body>{body.replace('%s', f'{n:02d} {name}')}<script>{LOG}{script}</script></body></html>""", encoding='utf-8')
    build('stops', files)
    block.document = normal

def marks(n):
    """What film.py reads: the number of the slide, a square that changes with every picture, one that is black once the page lives."""
    return '<div style="all:initial;position:fixed;left:600px;top:676px;z-index:99">' + ''.join(f'<i style="position:absolute;left:{k * 44}px;width:40px;height:40px;background:{"#000" if n >> k & 1 else "#fff"}"></i>' for k in range(4)) + """<i id="_c" style="position:absolute;left:220px;width:40px;height:40px;background:#fff"></i><i id="_l" style="position:absolute;left:264px;width:40px;height:40px;background:#fff"></i></div>
<script>(()=>{let n=0;addEventListener("pptshow",()=>{if(window.pptHtml&&/native|web/.test(pptHtml.host))_l.style.background="#000";(function f(){_c.style.background=`rgb(${[0,1,2].map(()=>n%8*30)})`;n++;requestAnimationFrame(f)})()})})()</script>"""

def libs():
    """Pages with thirty libraries, and one that says how its clock goes."""
    if not (out / 'l').is_dir():
        subprocess.run([sys.executable, str(HERE / 'libs.py'), str(out / 'l')], check=True)
    build('libs', [HERE / 'pages/time.html', *sorted((out / 'l').glob('*.html')), HERE / 'pages/lines.html'])

def flibs():
    """What comes in on some of them, for a film."""
    if not (out / 'l').is_dir():
        subprocess.run([sys.executable, str(HERE / 'libs.py'), str(out / 'l')], check=True)
    names, files = 'preloader echarts-dcl chartjs-dcl gsap-dcl jquery lottie motion-inview anime4 apexcharts d3-inline react vue alpine typed progress confetti highcharts'.split(), []
    for n, name in enumerate(names, 1):
        files.append(out / 'l' / f'f{n:02d}-{name}.html'); files[-1].write_text((out / 'l' / f'{name}.html').read_text(encoding='utf-8').replace('<body>', '<body>' + marks(n), 1), encoding='utf-8')
    (out / 'flibs.names').write_text(' '.join(names)); build('flibs', files)
    for f in files:
        f.unlink()

def film(deck='film', kinds=''):
    """What is seen on the screen from the key on, and in a second show: entrances of many kinds. film.py reads the squares at the bottom of a page."""
    need(LIBS)
    cards = lambda count: '<h1 class="r" style="--i:0">%s</h1><div class="g">' + ''.join(f'<section class="r" style="--i:{i}"><b>{i * 137}</b><p>첫 화면에 들어오는 조각 {i}. A piece that comes in, with some words of text in it.</p></section>' for i in range(1, count + 1)) + '</div>'        # noqa: E731
    rise = '@keyframes r{from{opacity:0;transform:translateY(40px)}}.r{animation:r .8s cubic-bezier(.2,.7,.2,1) calc(var(--i)*%s) both}'
    late = '.r{opacity:0;transform:translateY(40px);transition:opacity .8s calc(var(--i)*30ms),transform .8s calc(var(--i)*30ms)}.in .r{opacity:1;transform:none}'
    raf = 'const R=[...document.querySelectorAll(".r")],T=performance.now();(function f(){const t=performance.now()-T;let more=0;R.forEach((e,i)=>{const p=Math.min(1,Math.max(0,(t-i*80)/800)),q=1-(1-p)**3;more|=p<1;e.style.opacity=q;e.style.transform=`translateY(${40-40*q}px)`});if(more)requestAnimationFrame(f)})();'
    lib = lambda name: f'<script src="lib/{name}"></script>'        # noqa: E731
    files, few, many = [], cards(9), cards(66)
    chosen = lambda all: [next(x for x in all if x[0] == k) for k in kinds.split()] if kinds else all        # noqa: E731
    for n, (name, css, body, script) in enumerate(chosen((('start', '', few, ''), ('few', rise % '80ms', few, ''), ('many', rise % '15ms', many, ''), ('class', late, cards(27), 'addEventListener("pptshow",()=>document.body.classList.add("in"));'),
            ('kpi', '', '', ''), ('raf', '', few, raf), ('gsap', '', few + lib('gsap.js'), 'gsap.from(".r",{opacity:0,y:40,duration:.8,stagger:.08})'), ('jquery', '', few + lib('jquery.js'), '$(function(){$(".r").hide().each(function(i){$(this).delay(i*80).fadeIn(800)})});'),
            ('timer', late, few, 'setTimeout(()=>document.body.classList.add("in"),100)'), ('body-js', '', few, '(function f(){document.body.style.transform=`scale(${1.04+.04*Math.sin(performance.now()/1500)})`;requestAnimationFrame(f)})();'),
            ('all', '*{transition:all .6s ease}div>i{transition:none!important}', few, ''), ('right', 'html{direction:rtl}' + rise % '80ms', few, ''),
            ('waapi', '', few, 'document.querySelectorAll(".r").forEach((e,i)=>e.animate([{opacity:0,transform:"translateY(40px)"},{opacity:1,transform:"none"}],{duration:800,delay:i*80,fill:"backwards",easing:"ease-out"}))'),
            ('count', '', few, 'const B=[...document.querySelectorAll("section b")],E=B.map(b=>+b.textContent),T=performance.now();(function f(){const p=Math.min(1,(performance.now()-T)/1500);B.forEach((b,i)=>b.textContent=Math.round(E[i]*p));if(p<1)requestAnimationFrame(f)})()'),
            ('type', '', few, 'document.querySelectorAll("section p").forEach((p,i)=>{const s=p.textContent;let k=0;p.textContent="";const t=setInterval(()=>{p.append(s[k++]);if(k===s.length)clearInterval(t)},25)});'),
            ('chart', '', '<h1>%s</h1><div id="c" style="width:1200px;height:560px;margin:0 40px"></div>' + lib('echarts.js'), 'echarts.init(document.getElementById("c")).setOption({animationDuration:1200,xAxis:{data:[1,2,3,4,5,6]},yAxis:{},series:[{type:"bar",data:[12,19,8,15,21,17]},{type:"line",data:[9,11,14,10,16,20]}]})'))), 1):
        files.append(out / f'{n:02d}-{name}.html'); size = 'grid-template-columns:repeat(3,1fr);gap:16px;font-size:20px' if few in (body, '') or body.startswith(few) else 'grid-template-columns:repeat(9,1fr);gap:8px;font-size:11px'
        if name == 'kpi':
            text = (T / 'kpi.html').read_text(encoding='utf-8').replace('../kit/', f'{T.parent}/kit/').replace('</body>', marks(n) + '</body>')
        else:
            text = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name}</title><style>body{{margin:0;width:1280px;height:720px;overflow:hidden;background:#fff;color:#0f172a;font-family:"Noto Sans KR",sans-serif}}
h1{{margin:16px 40px 12px;font-size:40px;line-height:50px}}.g{{display:grid;margin:0 40px;height:560px;{size}}}section{{background:#1e3a8a;color:#fff;border-radius:12px;padding:.5em .8em;overflow:hidden}}section b{{font-size:1.8em;line-height:1.3}}p{{margin:0;line-height:1.45}}{css}</style></head><body>{body.replace("%s", f"{n:02d} {name}")}{marks(n)}<script>{script}</script></body></html>"""
        files[-1].write_text(text, encoding='utf-8')
    (out / f'{deck}.names').write_text(' '.join(f.stem[3:] for f in files)); build(deck, files)

def play():
    """The first slide has an entrance: is it seen, and in the second show?"""
    import block
    real = block.document          # what the page hears of the window is written at its foot four seconds after each show has begun
    note = ('(window.__lgs||=[]).push([to,covers.toFixed(2),innerWidth].join("/")+"@"+(Date.now()%100000)/1000);const was=live(),')
    tell = ('<script>(()=>{const say=t=>{(window.__lgs||=[]).push(t+"@"+(Date.now()%100000)/1000)};for(const k of["keydown","keyup","pointerdown","pointermove","blur","focus"])addEventListener(k,e=>say(k+" "+(e.key||"")),true);'
            'document.addEventListener("visibilitychange",()=>say(document.visibilityState),true);for(const k of["pptshow","ppthide"])addEventListener(k,()=>{say(k);if(k==="pptshow")setTimeout(()=>{let b=document.getElementById("lg");if(!b){b=document.createElement("div");b.id="lg";'
            'b.style.cssText="position:fixed;left:190px;right:8px;top:4px;background:#ff0;color:#000;font:12px/15px monospace;overflow-wrap:anywhere;z-index:2147483647";document.documentElement.append(b)}b.textContent=__lgs.filter((x,i,a)=>x.split("@")[0]!==(a[i-1]||"").split("@")[0]).slice(-60).join(" ")},4000)})})()</script></body>')
    def logged(doc, *a, **k):
        if not re.search('<title>(gsap|few)', doc): return real(doc, *a, **k)
        doc = real(doc.replace('</body>', tell), *a, **k); assert doc.count('const was = live(), to = where()') == 1
        return doc.replace('const was = live(), to = where()', 'const to = where();' + note + 'none=0', 1)
    block.document = logged; film('play', 'few class kpi gsap timer waapi count right type chart'); block.document = real

def duo():
    film('duo', 'few class kpi raf timer count waapi all')

def win():
    """A show in a window: the file says so."""
    film('full', 'few class kpi waapi')
    with ZipFile(out / 'full.pptm') as a, ZipFile(out / 'win.pptm', 'w') as b:
        for i in a.infolist():
            data = a.read(i)
            if i.filename == 'ppt/presProps.xml':
                assert data.count(b'<p:extLst>') == 1; data = data.replace(b'<p:extLst>', b'<p:showPr><p:browse/><p:sldAll/></p:showPr><p:extLst>')
            b.writestr(i, data)

def fast():
    whole('fast', 'reveal marp-bespoke void replay active snapx widex')

LIBS = {'react.js': 'react@18.3.1/umd/react.production.min.js', 'react-dom.js': 'react-dom@18.3.1/umd/react-dom.production.min.js', 'vue.js': 'vue@3.5.13/dist/vue.global.prod.js', 'gsap.js': 'gsap@3.13.0/dist/gsap.min.js', 'gsap.min.js': 'gsap@3.13.0/dist/gsap.min.js',
        'jquery.js': 'jquery@3.7.1/dist/jquery.min.js', 'swiper.css': 'swiper@11.2.6/swiper-bundle.min.css', 'swiper.js': 'swiper@11.2.6/swiper-bundle.min.js', 'fullpage.css': 'fullpage.js@4.0.41/dist/fullpage.min.css', 'fullpage.js': 'fullpage.js@4.0.41/dist/fullpage.min.js',
        'reset.css': 'reveal.js@6.0.2/dist/reset.css', 'reveal.css': 'reveal.js@6.0.2/dist/reveal.css', 'black.css': 'reveal.js@6.0.2/dist/theme/black.css', 'reveal.js': 'reveal.js@6.0.2/dist/reveal.js', 'apexcharts.js': 'apexcharts@3.54.1/dist/apexcharts.min.js', 'echarts.js': 'echarts@5.6.0/dist/echarts.min.js'}

def need(names):
    """Libraries from npm, and five photographs, in lib/."""
    import shutil
    lib = out / 'lib'
    if lib.is_dir(): return
    lib.mkdir(); npm = out / 'npm-decks'; npm.mkdir()
    subprocess.run(['npm', 'install', '--prefix', str(npm), '--no-audit', '--no-fund', '--silent', '--ignore-scripts', *sorted({re.match(r'[^/]+', p)[0] for p in names.values()})], check=True)
    for name, path in names.items():
        package, _, rest = path.partition('/'); shutil.copy(npm / 'node_modules' / package.rpartition('@')[0] / rest, lib / name)
    from PIL import Image, ImageDraw
    for k, c in enumerate(['#1d4ed8', '#7c3aed', '#db2777', '#ea580c', '#059669'], 1):
        im = Image.blend(Image.effect_noise((1600, 900), 60).convert('RGB'), Image.new('RGB', (1600, 900), c), .6); ImageDraw.Draw(im).rectangle((60, 60, 60 + 90 * k, 120), fill='white'); im.save(lib / f'photo{k}.jpg', quality=80)

def whole(name, names, more=''):
    """Decks in one HTML file, each divided into its slides. more: a script for the end of each."""
    need(LIBS); job = []
    for n in names.split():
        (out / f'{n}.html').write_text((lambda a, b, c: a + more + b + c if b else c + more)(*(HERE / 'pages/d' / f'{n}.html').read_text(encoding='utf-8').rpartition('</body>')), encoding='utf-8'); job.append({'html': f'{n}.html', 'split': True})
    (out / f'{name}.json').write_text(json.dumps({'pages': job})); assert pptm.main([str(out / f'{name}.json'), '-o', str(out / f'{name}.pptm')]) == 0
    from deck import Deck
    count = len(Deck(out / f'{name}.pptm').slides); (out / f'{name}.names').write_text(' '.join(['x'] * count)); print(name, count, 'slides')

def split():
    whole('split', 'vis hash gsap react vue lock steps click pics viewt horiz moving typing swiper fullpage reveal marp-bare marp-bespoke snap vhtall void replay active')

def fsplit():
    whole('fsplit', 'vis gsap lock viewt swiper marp-bare')

def cases():
    """Pages that measure themselves beside what Chrome says (c), grounds of pages (g), HTML in drawings, what comes into sight later, placed photographs, plain controls, the wheel."""
    need(LIBS); files = []
    for k in 'AB':
        files.append(out / f'locks-{k}.html'); files[-1].write_text((HERE / 'pages/facts11.html').read_text(encoding='utf-8').replace('NAME', k), encoding='utf-8')
    late = out / 'late.html'; late.write_text((HERE / 'pages/late.html').read_text(encoding='utf-8').replace('WANTS', '[49,74,47,49,47,47,47,47]'), encoding='utf-8')
    short = out / 'short.html'; short.write_text((HERE / 'pages/wheel.html').read_text(encoding='utf-8').replace('NAME', 'short').replace('CSS', '').replace('BODY', '').replace('START', ''), encoding='utf-8')
    apex = out / 'apex.html'; apex.write_text(re.sub(r'(?s)<script>/\*!.*?</script>', '<script src="lib/apexcharts.js"></script>', (HERE / 'pages/apex.html').read_text(encoding='utf-8')), encoding='utf-8')
    files = [HERE / 'pages/s01.html', *files, *sorted((HERE / 'pages/c').glob('*.html')), *sorted((HERE / 'pages/g').glob('*.html')), HERE / 'pages/placed.html', late, HERE / 'pages/fo.html', HERE / 'pages/fo2.html', apex, HERE / 'pages/controls.html', short]
    (out / 'cases.names').write_text(' '.join(f.stem for f in files)); build('cases', files)

STAMP = """(()=>{const B=document.getElementById("b"),T=[Date.now(),0,0,0],own=window.pptHtml,
put=()=>{const n=[N,...T.map(t=>t%16777216)];n.push(n.reduce((a,x)=>a^x,0xAAAAAA));B.innerHTML=n.map((x,y)=>{let s="";for(let k=0;k<24;k++)s+='<i style="position:absolute;left:'+k*16+'px;top:'+y*16+'px;width:16px;height:16px;background:'+(x>>>k&1?"#000":"#e11")+'"></i>';return s}).join("")};
if(own){if(own.host!=="native")return;document.addEventListener("visibilitychange",()=>{T[1]=T[1]||Date.now()});addEventListener("pptshow",()=>{if(T[2])return;T[2]=Date.now();T[1]=T[1]||T[2];requestAnimationFrame(()=>{T[3]=Date.now();put()})})}
else{const go=()=>{if(T[1]||document.visibilityState!=="visible")return;T[1]=T[2]=Date.now();requestAnimationFrame(()=>{T[3]=Date.now();put()})};document.addEventListener("visibilitychange",go);go()}})()"""

def stamped(name, count, bare):
    """Pages that write down in squares (pace.py) when they were read, seen, shown and drawn. bare: in a block without anything of this tool."""
    import block
    w, h = (960, 540) if bare else (1280, 720); files, real = [], block.document
    for n in range(1, count + 1):
        files.append(out / f'{name}-{n:03}.html')
        files[-1].write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{name} {n}</title><style>body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#fff}}main{{position:absolute;left:0;top:0;width:{w}px;height:{h}px;background:#fff;font:15px/21px sans-serif;color:#0f172a}}
h1{{position:absolute;left:40px;top:14px;margin:0;font-size:34px;line-height:44px}}section{{position:absolute;width:250px;height:90px;background:#1e3a8a;color:#fff;border-radius:10px;padding:8px 14px}}#b{{position:absolute;left:40px;top:400px;width:384px;height:96px;background:#ddd}}</style></head><body><main><h1>{name} {n}</h1>
{"".join(f'<section style="left:{40 + k % 3 * 290}px;top:{70 + k // 3 * 110}px"><b>{n * 137 + k}</b><br>장 {n}의 조각 {k + 1}입니다. A piece with some words of text.</section>' for k in range(9))}<div id="b"></div></main><script>{STAMP.replace("[N,", f"[{n},")}</script></body></html>''', encoding='utf-8')
    if bare: block.document = lambda doc, *a, **k: doc
    (out / f'{name}.names').write_text(' '.join(['x'] * count)); build(name, files); block.document = real

def bare():
    stamped('bare', 100, True)

def own():
    stamped('own', 100, False)

def fastbare():
    """As many slides as fast has, without anything of this tool and with it: what does PowerPoint itself show when they turn so quickly?"""
    stamped('fastbare', 37, True)

def fastown():
    stamped('fastown', 37, False)

def two(name='two', more=()):
    """What does a page hear when it is left, when one comes back to it, and in the next show? Five pages with a log."""
    files = []
    for k in 'ABCDE':
        files.append(out / f'{name}-{k}.html'); files[-1].write_text((HERE / 'pages/facts12.html').read_text(encoding='utf-8').replace('NAME', k), encoding='utf-8')
    build(name, files + list(more))

def pick():
    """And what when another slide is chosen in the editing view?"""
    two('pick')

def stage():
    """Two screens: the show with the presenter's view beside it, the other screen with two dots to a point. The log pages, then real ones."""
    two('stage', [T / f'{n}.html' for n in ('kpi', 'trend', 'table')] + [HERE / f'pages/{n}.html' for n in ('letters', 'tab1', 'lines')])

def hold():
    """What is seen of a page that is on the screen but holds back?"""
    text, files = (HERE / 'pages/hold.html').read_text(encoding='utf-8'), []
    for n, kind in enumerate('edit opacity busy hidden none block ground late plain'.split(), 1):
        files.append(out / f'hold-{n}-{kind}.html'); files[-1].write_text(text.replace('KIND', kind), encoding='utf-8')
    build('hold', files)

SAYS = """<script>(()=>{if(!window.pptHtml||pptHtml.host!=="native")return;const P=Performance.prototype.now.bind(performance),t0=P(),c=()=>new Date(performance.timeOrigin+P()).toISOString().slice(14,23),L=["read "+c()],G=window.__ihGo;
if(G){const w=G.walk;G.walk=async r=>{const a=P();r.then(()=>L.push("fonts "+Math.round(P()-a)));try{await w(r)}finally{L.push("walk from "+Math.round(a-t0)+" for "+Math.round(P()-a)+" ms")}}}
document.addEventListener("visibilitychange",()=>L.push(document.visibilityState+" "+c()));
addEventListener("pptshow",()=>{L.push("show "+c());requestAnimationFrame(()=>L.push("drawn "+c()));setTimeout(()=>{const b=document.createElement("b");b.style.cssText="all:initial;position:fixed;left:0;bottom:0;z-index:2147483647;background:#fff;color:#000;font:15px/18px monospace;white-space:pre";b.textContent=L.join(" | ");document.documentElement.append(b)},900)})})()</script>"""

def late2():
    """The decks whose slides came too late behind eighty others (run 201), each slide with its times."""
    whole('late2', 'reveal marp-bespoke void replay active', SAYS)

def flock():
    whole('flock', 'lock gsap')

def scroll():
    """Pages of random layouts that scroll: each measures itself in the show and says how far it is from what Chrome says."""
    files = sorted((HERE / 'pages/s').glob('*.html')); (out / 'scroll.names').write_text(' '.join(f.stem for f in files)); build('scroll', files)

def seen():
    """What an observer, a class or a frame of the page brings in, over five seconds: does it begin with the slide, in both shows?"""
    build('seen', sorted((HERE / 'pages/e').glob('*.html')))

def screens():
    """One file of four screens that move themselves: each says where it stands."""
    build('screens', [HERE / 'pages/screens.html'])

def cases2():
    """What the window of a block says of its size, grounds that were wrong because of it, a page where everything has a transition, canvases."""
    files = [HERE / 'pages/win.html', *(HERE / f'pages/g/{n}.html' for n in 'html full min short collapse long'.split()), HERE / 'pages/all.html', HERE / 'pages/gl2.html']
    (out / 'cases2.names').write_text(' '.join(f.stem for f in files)); build('cases2', files)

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

def sizes(big):
    """The same photograph with its first size told in several ways: which of them does WebKit take?"""
    import io, base64, struct
    def told(w, h, order='<', head=True, inch=None, more=b''):
        f = io.BytesIO(); big.resize((w, h)).save(f, 'JPEG', quality=60, **({'dpi': (inch, inch)} if inch else {})); data = f.getvalue()
        P = lambda form, *a: struct.pack(order + form, *a); row = lambda tag, kind, value: P('HHI', tag, kind, 1) + (P('HH', value, 0) if kind == 3 else P('I', value))
        tiff = (b'II*\0' if order == '<' else b'MM\0*') + P('I', 8) + P('H', 4) + row(0x11A, 5, 62) + row(0x11B, 5, 70) + row(0x128, 3, 2) + row(0x8769, 4, 78) + P('I', 0) + P('4I', w * 72, 4000, h * 72, 2250) + P('H', 2) + row(0xA002, 4, 4000) + row(0xA003, 4, 2250) + P('I', 0)
        note = b'Exif\0\0' + tiff
        return data[:2] + b'\xff\xe1' + struct.pack('>H', len(note) + 2) + note + data[2 if head else 4 + int.from_bytes(data[4:6], 'big'):]
    ways = {'a-both-2559': told(2559, 1440), 'b-exif-2559': told(2559, 1440, head=False), 'c-big-endian': told(2559, 1440, '>', False), 'd-half-both': told(2000, 1125), 'e-half-exif': told(2000, 1125, head=False), 'f-half-big-endian': told(2000, 1125, '>', False), 'g-half-inches': told(2000, 1125, inch=36), 'h-2560-exif': told(2560, 1440, head=False)}
    for k, v in ways.items(): (out / f'exif-{k}.jpg').write_bytes(v)
    b = {k: 'data:image/jpeg;base64,' + base64.b64encode(v).decode() for k, v in ways.items()}
    (out / 'exif.html').write_text('<!DOCTYPE html><meta charset="utf-8"><pre id="o"></pre>' + ''.join(f'<img class="s" alt="{k}" src="{v}">' for k, v in b.items()) + f'<img class="s" alt="i-srcset" srcset="{b["b-exif-2559"]} 0.63975x">'
        + '<script>setTimeout(()=>{o.textContent="natural sizes: "+[...document.images].map(i=>i.alt+" "+i.naturalWidth+"x"+i.naturalHeight+" shown "+i.width).join(" | ")+" | "},3000)</script>', encoding='utf-8')

def made():
    """Pictures by their size, elements that a page defines itself, the same without anything of this tool, and three libraries of elements."""
    import block, shutil
    from PIL import Image, ImageDraw
    P, npm = HERE / 'pages/m', out / 'npm-made'; npm.mkdir()
    subprocess.run(['npm', 'install', '--prefix', str(npm), '--no-audit', '--no-fund', '--silent', '--ignore-scripts', '@shoelace-style/shoelace@2.20.1', 'iconify-icon@3.0.5', '@lottiefiles/lottie-player@2.0.12'], check=True)
    big = Image.effect_noise((4000, 2250), 60).convert('RGB'); draw = ImageDraw.Draw(big)
    for x in range(0, 4000, 100):
        for y in range(0, 2250, 90): draw.rectangle((x + 20, y + 20, x + 78, y + 68), fill=(x // 16 % 256, y // 9 % 256, (x * 7 + y * 3) // 100 % 256))
    sizes(big)
    big.save(out / 'big.jpg', quality=92); big.save(out / 'big2.jpg', quality=91); big.resize((2000, 1125)).save(out / 'small.jpg', quality=90)
    for f in P.iterdir(): shutil.copy(f, out)
    for name, w, h in ('2els', 1280, 720), ('3raw', 960, 540):
        text = (P / 'els.html').read_text(encoding='utf-8').replace('NAME', name).replace('WIDE', str(w)).replace('HIGH', str(h))
        if name == '3raw': text = text.replace('fetch("data', 'window["fet"+"ch"]("data').replace('new XMLHttpRequest', 'new window["XMLHttp"+"Request"]')          # or the answer would come from files.js
        (out / f'{name}.html').write_text(text, encoding='utf-8')
    real = block.document; block.document = lambda doc, *a, **k: doc if '<title>3raw' in doc else real(doc, *a, **k)
    build('made', [out / f'{n}.html' for n in '1pics 2els 3raw 4shoelace 5iconify 6lottie'.split()]); block.document = real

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
