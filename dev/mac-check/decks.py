"""decks.py OUT NAME... : the decks of plan.sh, made by the builder of this repository.
lab: styles, scrolling and modules in a block; keys: who gets the keys after a click; nine: nine templates."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / 'scripts')); sys.dont_write_bytecode = True
import block, pptm
T = ROOT / 'assets' / 'templates'
# how long the scripts of a page wait for its styles; if that is not enough: what helps?
OPS = '''window.__tried="";const tries={layout:()=>doc.body.offsetHeight,attribute:()=>root.setAttribute("data-x",1),style:()=>doc.head.appendChild(doc.createElement("style")),
toggle:()=>{for(const s of doc.styleSheets){const d=s.disabled;s.disabled=!d;s.disabled=d}},clone:()=>doc.querySelectorAll("style").forEach(s=>s.replaceWith(s.cloneNode(true)))};
const attempt=left=>{const n=(270-left)/5,name=Object.keys(tries)[n];if(name){tries[name]();window.__tried+=name+"="+getComputedStyle(spot).position+" "}};'''
WAIT = 'if (left && getComputedStyle(spot).position !== "fixed") return'
plain = block.asset
def asset(name):
    text = plain(name)
    if name == 'block-shim.js':
        assert WAIT in text
        text = text.replace(WAIT, 'window.__polls=300-left;' + WAIT.replace('return', '{ attempt(left); return').rstrip(), 1).replace('setTimeout(begin, 5, left - 1);', 'setTimeout(begin, 5, left - 1); }', 1).replace('const begin =', OPS + 'const begin =', 1)
    return text
block.asset = asset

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

for name in sys.argv[2:]:
    globals()[name]()
