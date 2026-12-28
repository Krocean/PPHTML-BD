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

def old():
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
    build('old', [page, *(T / f'{n}.html' for n in 'process team features'.split())])

for name in sys.argv[2:]:
    globals()[name]()
