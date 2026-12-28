"""decks.py OUT NAME... : the decks of plan.sh, made by the builder of this repository.
lab: styles, scrolling and modules in a block; keys: who gets the keys after a click; nine: nine templates; shapes: pages as
ordinary shapes, with the browser's own pictures of them beside."""
import sys
from pathlib import Path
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
#box{{position:absolute;left:40px;top:590px;width:300px;height:100px;overflow:auto;background:#e2e8f0}}#box p{{height:1000px;margin:0}}</style></head><body><i class="pc" style="position:fixed;right:0;bottom:0;width:60px;height:60px;z-index:9;background:rgb({25 * n},{255 - 25 * n},128)"></i>
<h1>{title}</h1><pre id="log"></pre><div id="bar"></div>{more}{rest}<script src="{HERE / 'log.js'}"></script></body></html>''', encoding='utf-8')
    return file

def build(name, pages):
    assert pptm.main([*map(str, pages), '-o', str(out / f'{name}.pptm')]) == 0

def lab():
    (out / 'word.js').write_text('export const word = "a module with"; export default () => import.meta.url.length;')
    module = '''<p id="o" style="position:absolute;left:400px;top:600px">-</p><script type="application/json" id="data">{"a":"data"}</script><template id="t"><b> and a template</b></template><script type="module">
import size, { word } from './word.js'; const o = document.getElementById('o'), d = document.getElementById('data'); o.textContent = [word, JSON.parse(d.textContent).a, d.type, size() > 0].join(' '); o.append(document.getElementById('t').content.cloneNode(true));</script>'''
    build('lab', [page('l1', 1, 'styles, a module', module), page('l2', 2, 'scrolling', '<div id="box"><p>1</p><p>2</p></div>', scroll=True), T / 'kpi.html', T / 'trend.html'])

def keys():
    build('keys', [page(f'k{n}', n, f'slide {n}', '<input style="position:absolute;left:400px;top:600px;width:300px;font-size:24px" value="text">' if n == 3 else '', scroll=n == 5) for n in range(1, 7)])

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
    from PIL import Image
    for i in range(1, len(pages) + 1):      # as the slide show puts them on the screen
        screen = Image.new('RGB', (1024, 768)); screen.paste(Image.open(out / f'page-{i:02}.jpg').convert('RGB').resize((1024, 576), Image.LANCZOS), (0, 96)); screen.save(out.parent / f'full-browser-{i}.jpg', quality=95)

def old_page():
    """Boxes that the old mode of PowerPoint's document would move; each says how high it is. The page looks the same in a browser."""
    img = "<img class='in' alt='' src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2240%22 height=%2230%22%3E%3Crect width=%2240%22 height=%2230%22 fill=%22%2336c%22/%3E%3C/svg%3E'>"
    cell, into = "<div class='x'><div class='in'></div></div>", lambda c, more='': f"<div class='x {c}' style='{more}'><div class='in'></div></div>"
    boxes = [('row', cell), ('row', into('f1')), ('col', into('f1')), ('col', cell), ('col ce', into('f1')), ('row ce', cell), ('g', cell), ('g ce', cell), ('', cell), ('', cell.replace('in', 'in mn')), ('col', "<div class='x f1'><div><div class='in'></div></div></div>"),
             ('', into('', 'aspect-ratio:16/9')), ('', f"<div class='x'>{img}</div>"), ('', f"<div class='x' style='aspect-ratio:16/9'>{img}</div>"), ('g', f"<div class='x' style='min-height:0'>{img}</div>"), ('', "<div class='x'><b class='bl'>a block</b> <small>small</small></div>"),
             ('', "<div class='x'><small>small</small></div>"), ('', "<div class='x'><b class='bl'>a</b> <small>small</small> <b class='bl'>b</b></div>")]
    page = out / 'places.html'
    page.write_text("""<!doctype html><html><head><meta charset="utf-8"><title>places</title><style>*{box-sizing:border-box}body{margin:0;height:720px;overflow:hidden;font:16px/28px 'Noto Sans KR';padding:16px;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;align-content:start}
.w{background:#dde;height:200px;padding:6px;position:relative}.x{background:#9cf;padding:10px}.in{height:100%;background:#36c}.mn{height:auto;min-height:80%}.row{display:flex}.col{display:flex;flex-direction:column}.g{display:grid}.f1{flex:1}.ce{align-items:center}.bl{display:block}small{font-size:10px;line-height:1}
.w::after{content:attr(title);position:absolute;right:4px;bottom:2px;font:700 18px/22px 'Noto Sans KR';color:#c00}</style></head><body>""" + ''.join(f'<div class="w {c}">{x}</div>' for c, x in boxes) + """<script>
addEventListener('load',()=>setInterval(()=>{for(const w of document.querySelectorAll('.w'))w.title=[...w.querySelectorAll('.x,.in')].map(e=>Math.round(e.offsetHeight)).join(' / ')},300))</script></body></html>""", encoding='utf-8')
    return page

def old():
    build('old', [old_page(), *(T / f'{n}.html' for n in 'process team features'.split())])

def wrap():
    """PowerPoint puts the body of a page into an element of its own. What is that element, and which way of dealing with it does the show stand?"""
    import block
    plain, park = block.asset, 'root.appendChild(hold);'
    def lab(name):
        text = plain(name)
        if name == 'block-shim.js':
            assert text.count(park) == 1 and text.count('hold.before(...hold.childNodes);') == 1
            text = text.replace(park, 'if(root.dataset.way==="remove")hold.remove();else ' + park)
            text = text.replace('hold.before(...hold.childNodes);', 'if(root.dataset.way==="contents"){hold.style.display="contents";continue}if(root.dataset.way==="stay")continue;hold.before(...hold.childNodes);')
            text = text.replace('const unpack = end => {', """const unpack = end => { window.labChain = []; for (let e = end.parentNode; e && e.nodeType === 1; e = e.parentNode) { const c = getComputedStyle(e);
labChain.push(e.nodeName + (e.id && "#" + e.id) + [...e.attributes].filter(a => a.name !== "id" && !/^data-(way|pphtml)/.test(a.name)).map(a => "[" + a.name + "=" + a.value.slice(0, 50) + "]").join("") + " " + [c.display, c.position, c.width, c.height, c.overflow].join(" ") + " | " + [...e.children].map(x => x.nodeName + (x.id && "#" + x.id)).join(" ").slice(0, 90)); }""", 1)
            assert 'labChain' in text
        return text
    block.asset = lab
    old_page()
    places = (out / 'places.html').read_text(encoding='utf-8')
    note = """<pre id="log" style="position:fixed;left:16px;top:648px;width:1250px;height:72px;margin:0;overflow:hidden;font:9px/10px monospace;white-space:pre;color:#111;z-index:9"></pre><script>{const L=[],o=document.getElementById("log"),
say=t=>{L.push(t);o.textContent=L.join("\\n")};(window.labChain||["no chain"]).forEach(say);say(["text-wrap:pretty","animation-timeline:scroll()","anchor-name:--a","text-box-trim:trim-both","width:stretch","width:fit-content","corner-shape:squircle","field-sizing:content","interpolate-size:allow-keywords"].map(x=>x.split(":")[0]+" "+(CSS.supports(...x.split(":"))?1:0)).join(", "));
const size=n=>L.push(n+" "+visualViewport.width.toFixed(1)+"x"+visualViewport.height.toFixed(1)+" root "+document.documentElement.offsetWidth+"x"+document.documentElement.offsetHeight+" "+document.visibilityState)&&(o.textContent=L.slice(0,4).join("\\n")+"\\n"+L.slice(4).join(" ; "));
size("script");for(const t of [300,1000,3000])setTimeout(size,t,t);for(const e of["pptshow","resize"])addEventListener(e,()=>size(e))}</script>"""
    files = []
    for way in 'park', 'remove', 'contents', 'stay':
        files.append(out / f'w-{way}.html')
        files[-1].write_text(places.replace('<html>', f'<html data-way="{way}">').replace('</body>', note.replace('\\\\n', '\\n') + '</body>'), encoding='utf-8')
    free = """<!doctype html><html data-way="park"><head><meta charset="utf-8"><title>free</title><style>*{box-sizing:border-box;margin:0}html,body{height:100%}body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;background:linear-gradient(#eef,#fff);font:20px/1.5 "Noto Sans KR"}
body>h1{font-size:60px}body>p:last-of-type{color:#c00}.row{display:flex;gap:16px}.card{width:200px;padding:16px;background:#fff;border:1px solid #ccd}.card>div{height:100%;background:#dfe}</style></head><body><h1>Free page</h1><p>first line</p><div class="row"><div class="card"><div>a<br>b<br>c</div></div><div class="card"><div>one</div></div></div><p>last line</p></body></html>"""
    full = """<!doctype html><html data-way="park"><head><meta charset="utf-8"><title>full</title><style>html,body{height:100%;margin:0}.slide{height:100%;display:grid;place-items:center;background:#123;color:#fff}.slide>div{height:50%;width:50%;background:#456;display:flex;align-items:center;justify-content:center}</style></head><body><div class="slide"><div>center</div></div></body></html>"""
    for name, text in ('w-free', free), ('w-full', full):
        files.append(out / f'{name}.html'); files[-1].write_text(text, encoding='utf-8')
    build('wrap', files)
    block.asset = plain

def lines():
    """Where PowerPoint puts a line of text: sizes across, line heights down; the red mark on the left is where the baseline should be."""
    import json
    from math import ceil, floor
    specs = []
    def put(items, x, base, size, high, font, text='H8'):
        items.append({'t': 'rect', 'x': x, 'y': base, 'w': 12, 'h': 1, 'fill': '#e11d48'})
        items.append({'t': 'text', 'x': x + 14, 'y': base - 50, 'w': 300, 'h': 90, 's': text, 'f': font, 'z': size * 2, 'base': base, 'ar': .8103, 'wrap': True, **({'lh': high * 2} if high else {})})
    for font in 'Noto Sans KR', 'Arial':
        items, x = [], 10
        for size in 13.5, 16.5, 19.5, 21, 24, 28.5, 31.5, 33, 34.5, 36, 39, 40.5, 42, 48:
            n = 1.2 * size
            for i, high in enumerate((0, n, n, ceil(n), floor(n), ceil(n) + 1, floor(n) - 2, 1.3 * n, 1.7 * size, 1.1 * size)):
                put(items, x, 100 + 104 * i, size, high, font, '글H8' if i == 2 else 'H8')
            x += round(size * 3.2) + 30
        specs.append(items)
    items = []
    for size, x0 in (31.5, 10), (48, 900):
        for i in range(63):
            put(items, x0 + i // 9 * (118 if size < 40 else 144), 110 + 114 * (i % 9), size, 1.2 * size - 3 + .2 * i, 'Noto Sans KR')
    specs.append(items)
    files = []
    for i, items in enumerate(specs, 1):
        files.append(out / f'lines-{i}.json')
        files[-1].write_text(json.dumps({'w': 1920, 'h': 1080, 'bg': '#ffffff', 'group': False, 'items': items}), encoding='utf-8')
    assert pptm.main([*map(str, files), '-o', str(out / 'lines.pptx')]) == 0

def speed():
    """What takes the time when a deck is made here."""
    import browser, time
    used = {}
    def timed(owner, name, key=lambda a: ''):
        plain = getattr(owner, name)
        def run(*a, **k):
            start = time.time()
            try:
                return plain(*a, **k)
            finally:
                used.setdefault(f'{name} {key(a)}', []).append(time.time() - start)
        setattr(owner, name, run)
    import deck, fonts, page_prep, pages
    timed(browser.Browser, '__init__'); timed(browser.Browser, 'close'); timed(browser.Browser, 'call', lambda a: a[1]); timed(browser.Tab, 'open'); timed(browser.Tab, '__init__'); timed(browser.Tab, 'run', lambda a: ' '.join(a[1].split())[:50])
    timed(browser.Tab, 'picture'); timed(deck.Deck, 'save'); timed(pages.Page, 'read'); timed(pages.Page, 'look'); timed(browser.Tool, 'cut')
    for name in dir(fonts):
        if callable(getattr(fonts, name)) and getattr(getattr(fonts, name), '__module__', '') == 'fonts' and name.islower(): timed(fonts, name)
    for more in [], [], ['--shapes'], ['--check']:
        used.clear(); start = time.time()
        code = pptm.main([*(str(T / f'{n}.html') for n in 'kpi trend whatif pricing matrix process market ask table'.split()), *more, *([] if more == ['--check'] else ['-o', str(out / ('speed-shapes.pptx' if more else 'speed.pptm'))])])
        print('=====', more, code, round(time.time() - start, 1), 's')
        for name, all_ in sorted(used.items(), key=lambda x: -sum(x[1]))[:32]:
            print(f'{sum(all_):7.2f} s in {len(all_):3} calls, longest {max(all_):5.2f}  {name}')

for name in sys.argv[2:]:
    globals()[name]()
