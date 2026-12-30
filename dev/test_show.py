"""The page in a slide show: keys, wheel, first and last moment. A page is built as for a deck and driven in Chrome or Edge with
real key events. In place of PowerPoint for Windows stands a host that writes down what it is told; in place of PowerPoint for
Mac a page that treats a content block as that does (measured, references/mac-powerpoint.md); the version for browsers is itself.

  python3 dev/test_show.py -v"""

import base64
import json
import re
import shutil
import struct
import sys
import tempfile
import time
import unittest
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.dont_write_bytecode = True
import block                            # noqa: E402
import page_prep                        # noqa: E402
import pptm                             # noqa: E402
from browser import ORIGIN, Browser     # noqa: E402
from pages import Page                  # noqa: E402

HOST = '''window.said=[];{const ears=[];let seen=performance.getEntriesByType("navigation")[0].type==="reload";const{Event}=window;for(const[k,get]of[["hidden",()=>!seen],["visibilityState",()=>seen?"visible":"hidden"]])Object.defineProperty(Document.prototype,k,{get});
window.chrome={webview:{postMessage:m=>said.push(String(m)),addEventListener:(t,f)=>{if(t==="message")ears.push(f)}}};
window.hear=c=>{if(seen!==(seen=c!=="hide"&&(seen||/warm|show/.test(c))))document.dispatchEvent(new Event("visibilitychange"));ears.forEach(f=>f({data:c}))}}'''
KEYS = {'Space': (32, ' '), 'ArrowRight': (39, ''), 'ArrowLeft': (37, ''), 'ArrowDown': (40, ''), 'ArrowUp': (38, ''), 'PageDown': (34, ''), 'PageUp': (33, ''),
        'Home': (36, ''), 'End': (35, ''), 'Enter': (13, '\r'), 'Escape': (27, ''), 'Tab': (9, ''), 'KeyA': (65, 'a')}
TALL = '<style>body{margin:0}section{height:720px}</style><section>1</section><section>2</section><section>3</section>'


# PowerPoint for Mac around a content block: the page is written into a document that is there already: its styles into <head>, what
# else it has into an element inside another one of <body>, beside a third, each script made anew behind them and run before a style
# counts. The block has no size at first and is hidden; its fonts have no address; every second picture until somebody clicks. Some
# functions cannot be replaced; links to a spot of the page and to the internet have a listener of PowerPoint's; a block that loads
# itself again stays empty.
# ppt.edit() and ppt.show() put it where it was measured to be in the editing view and in a show on five displays (ppt.screen):
# in the show the edges of its area go outward to whole pixels and by one more; its zoom is cut to two digits. Its window is as high as the page in pixels, more
# than is seen of it. #slide is the slide. A display 960 px wide needs no zoom, by which a browser rounds the lines of a text.
MAC = '''<!DOCTYPE html><style>body{margin:0;overflow:hidden;background:#000}#slide{position:absolute;left:0;top:0;width:960px;height:540px}
iframe{position:absolute;border:0;width:0;height:0}</style><div id="slide"></div><iframe id="f" src="block"></iframe><script>
var ppt={area:[0,0,960,540],screen:[960,720],put(l,t,r,b,z,vis){const f=document.getElementById("f"),seen=(b-t)/z,high=Math.max(seen,ppt.high||ppt.area[3]*4/3);
f.style.cssText=`width:${(r-l)/z}px;height:${high}px;clip-path:inset(0 0 ${high-seen}px);zoom:${z};left:${l/z}px;top:${t/z}px`;f.contentWindow.vis(vis)},
edit(part=.5738){const k=part*ppt.screen[0]/960,[x,y,w,h]=ppt.area.map(v=>v*k);ppt.put(x,y,x+w,y+h,Math.floor(k*100)/100,"visible")},show(vis="visible"){const k=ppt.screen[0]/960,[x,y,w,h]=ppt.area.map(v=>v*k);
ppt.put(Math.floor(x)-1,Math.floor(y)-1,Math.ceil(x+w)+1,Math.ceil(y+h)+1,Math.floor(k*100)/100,vis)},leave(){ppt.show("hidden")}}</script>'''
POLICY = "default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval'; style-src 'unsafe-inline'; img-src data:"
BLOCK = f'<html class="html-style"><head><meta http-equiv="Content-Security-Policy" content="{POLICY}">' + '''<style>.parent-iframe-html-style{}.html-style{width:min-content;height:fit-content}.no-body-styles{display:block;width:fit-content}</style></head>
<body class="no-body-styles"><div id="editor"></div><div id="root"><div id="container"></div></div><script>window.log=[];window.went=[];(()=>{const{Event}=window,later=setTimeout.bind(window);
addEventListener("keydown",e=>{const a=e.composedPath()[0],typed=a.matches&&a.matches("input,textarea,[contenteditable],[data-uses]");if(e.isTrusted&&!typed)later(()=>{if(!e.defaultPrevented)went.push(e.keyCode)})},true);for(const[P,k]of[[EventTarget.prototype,"addEventListener"],[HTMLScriptElement.prototype,"setAttribute"]]){const f=P[k];P[k]=function(...a){return f.apply(this,a)}}
for(const[P,names]of[[Element.prototype,"setAttribute setAttributeNS removeAttribute toggleAttribute attachShadow"],[Node.prototype,"textContent nodeValue"],[HTMLElement.prototype,"click"]])for(const k of names.split(" ")){const d=Object.getOwnPropertyDescriptor(P,k);d.configurable=false;if("value"in d)d.writable=false;Object.defineProperty(P,k,d)}let state="hidden",slow=true,odd=0;const raf=requestAnimationFrame.bind(window),waiting=[];addEventListener("pointerdown",()=>{slow=false},true);
for(const[k,o,v]of[["visibilityState",Document.prototype,()=>state],["hidden",Document.prototype,()=>state==="hidden"],["width",screen,()=>window.parent.ppt.screen[0]],["height",screen,()=>window.parent.ppt.screen[1]],["availTop",screen,()=>25],["availHeight",screen,()=>673],
["width",visualViewport,()=>parseFloat(frameElement.style.width)||0]])Object.defineProperty(o,k,{get:v});
for(const k of["deltaX","deltaY"]){const p=WheelEvent.prototype,{get}=Object.getOwnPropertyDescriptor(p,k);Object.defineProperty(p,k,{configurable:true,get(){return get.call(this)*(frameElement.style.zoom||1)}})}
Object.defineProperty(window,"requestAnimationFrame",{value:f=>state==="hidden"?waiting.push(f):slow?raf(()=>raf(f)):raf(f)});
window.vis=v=>{if(v!==state){state=v;document.dispatchEvent(new Event("visibilitychange"));if(v==="visible")waiting.splice(0).forEach(f=>requestAnimationFrame(f))}};
for(const e of["pptshow","ppthide"])addEventListener(e,()=>log.push(e));addEventListener("error",e=>log.push(e.message));
addEventListener("load",()=>performance.getEntriesByType("navigation")[0].type==="reload"||setTimeout(()=>{const page=new DOMParser().parseFromString(PAGE,"text/html"),styles=[...page.querySelectorAll("style")],scripts=[...page.scripts];
const late=styles.map((n,i)=>{const s=document.importNode(n,true);s.id="dynamic-style-"+i;document.head.append(s);return s}).filter(s=>!s.media);late.forEach(s=>s.media="not all");setTimeout(()=>late.forEach(s=>s.removeAttribute("media")),40);[...styles,...scripts].forEach(n=>n.remove());
document.getElementById("container").innerHTML=page.head.innerHTML+page.body.innerHTML;
const links=(what,f)=>document.querySelectorAll(what).forEach(a=>a.addEventListener("click",e=>{e.preventDefault();f(a.getAttribute("href"))}));
links('a[href*=":"]',()=>{});links('a[href^="#"]:not([href="#"])',to=>document.getElementById(to.slice(1))?.scrollIntoView());document.querySelectorAll('a[href*=":"]').forEach(a=>a.setAttribute("href","#"));
scripts.forEach((n,i)=>{const s=document.createElement("script");s.id="dynamic-script-"+i;s.textContent=n.textContent;document.body.append(s)});window.written=true}))})()</script></body></html>'''

SILENCE = 'data:audio/wav;base64,' + base64.b64encode(struct.pack('<4sI8sIHHIIHH4sI', b'RIFF', 8036, b'WAVEfmt ', 16, 1, 1, 8000, 8000, 1, 8, b'data', 8000) + b'\x80' * 8000).decode()


def document(body, slides=(), step=None):
    page = Page.__new__(Page)
    page.doc, page.faces, page.slide, page.state, page.step = page_prep.whole(body), [], 1, '', step
    return page.live({'id': 'test', 'total': 3, 'slides': list(slides)})


class Driven:
    """What a test does with a page: tab is where it is, inside the window its code runs in."""
    inside = 'window'

    def run(self, code):
        return self.tab.run(code if self.inside == 'window' else f'{self.inside}.eval({json.dumps(code)})')

    def wait(self, code, seconds=3):
        end = time.time() + seconds
        while not self.run(f'!!({code})'):
            if time.time() > end:
                raise AssertionError(f'did not come: {code}')
            time.sleep(.03)

    def key(self, name, shift=False):
        code, text = KEYS[name]
        info = {'code': name, 'key': text or name if name != 'Enter' else 'Enter', 'windowsVirtualKeyCode': code, 'modifiers': 8 if shift else 0}
        self.tab.call('Input.dispatchKeyEvent', {**info, 'type': 'keyDown' if text else 'rawKeyDown', **({'text': text} if text else {})})
        self.tab.call('Input.dispatchKeyEvent', {**info, 'type': 'keyUp'})
        time.sleep(.05)

    def click(self, x, y):
        for kind in ('mousePressed', 'mouseReleased'):
            self.tab.call('Input.dispatchMouseEvent', {'type': kind, 'x': x, 'y': y, 'button': 'left', 'clickCount': 1})

    def still(self, code='scrollY'):
        """Waits until a smooth scroll has come to its end; the place."""
        last = None
        while last != (now := self.run(f'Math.round({code})')):
            last = now
            time.sleep(.12)
        return now


class Show(Driven):
    """One page in the show."""

    def __init__(self, browser, body, host=HOST, shown=True, slides=(), step=None):
        data = document(body, slides, step).encode()
        self.tab = browser.tab(lambda url, _: ('text/html; charset=utf-8', data) if url == ORIGIN else None)
        self.tab.size(1280, 720, 1)
        if host:
            self.tab.call('Page.addScriptToEvaluateOnNewDocument', {'source': host})
        self.tab.open()
        if shown:
            self.run('hear("show")')
        self.wait('said.includes("ready")')
        self.run('said.length=0')

    def key(self, name, shift=False):
        super().key(name, shift)
        return self.said()

    def wheel(self, dy, dx=0):
        self.tab.call('Input.dispatchMouseEvent', {'type': 'mouseWheel', 'x': 600, 'y': 300, 'deltaX': dx, 'deltaY': dy})
        time.sleep(.06)
        return self.said()

    def said(self):
        """What the host was told since the last time, without its heartbeat."""
        return [c for c in json.loads(self.run('JSON.stringify(said.splice(0))')) if c.split()[0] not in ('tick', 'vp', 'ready')]


class Mac(Driven):
    """One page in the content block of PowerPoint for Mac. covered: does the picture of the finished page lie over it?"""
    inside, before, most, covered = 'f.contentWindow', '', 5200000, '!!document.querySelector("html>pphtml-i[style*=visible]")'

    def __init__(self, browser, body, area=(0, 0, 960, 540), faces=(), slides=(), step=None):
        deck = {'id': 'test', 'n': 1, 'total': 3, **({'slides': list(slides)} if slides else {})}
        doc = block.document('<!DOCTYPE html>\n' + page_prep.whole(body), round(area[2] * 4 / 3), round(area[3] * 4 / 3), area, (960, 540), deck, faces, step=step, look=('#c0ffee', 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAgAAAACwAAAAAAQABAAACAkQBADs=', bool(step)))
        frame = BLOCK.replace('PAGE', page_prep.js(block.packed(doc, round(area[3] * 4 / 3), self.most))).replace('window.log=[];', 'window.log=[];' + self.before)
        self.tab = browser.tab(lambda url, _: ('text/html; charset=utf-8', {ORIGIN: MAC, ORIGIN + 'block': frame}[url].encode()) if url in (ORIGIN, ORIGIN + 'block') else None)
        self.tab.size(1024, 576, 1)
        self.tab.open()
        self.tab.run(f'ppt.area={list(area)}')
        self.wait('window.written&&window.__ihRun')

    def key(self, name, shift=False):
        """What goes on to PowerPoint, said as the host on Windows is told."""
        super().key(name, shift)
        return [f'key{k}' for k in json.loads(self.run('JSON.stringify(went.splice(0))'))]

    def click(self, x, y):
        """In px of the page, as in the other show."""
        super().click(x * .75, y * .75)

    def ppt(self, what, seconds=.3):
        self.tab.run(f'ppt.{what}()')
        time.sleep(seconds)


class OlderMac(Mac):
    """Up to macOS 15 nothing tells a page that a script is about to set its address."""
    before = 'delete window.navigation;'


class PatientMac(Mac):
    """What is to happen after twenty seconds waits in later."""
    before = 'window.later=[];setTimeout=(t=>(f,ms,...a)=>ms===20000?later.push(()=>f(...a)):t(f,ms,...a))(setTimeout);'


class LargeMac(Mac):
    """With so few letters in a block every page is a large one and comes compressed."""
    most = 60000


class Web(Driven):
    """The version for browsers, as the command makes it from a folder."""

    def __init__(self, browser, pages):
        self.folder = Path(tempfile.mkdtemp())
        for name, body in pages.items():
            (self.folder / name).write_text(body, encoding='utf-8')
        self.told = []
        out, self.bad = pptm.build(pptm.read_job([str(self.folder)]), web=True, say=self.told.append)
        data = out.with_suffix('.html').read_bytes()
        shutil.rmtree(self.folder)
        self.tab = browser.tab(lambda url, _: ('text/html; charset=utf-8', data) if url == ORIGIN else None)
        self.tab.size(1280, 764, 1)
        self.tab.open()

    def at(self, slide):
        """Waits until this slide is shown and its page has heard so."""
        self.wait(f'count.textContent==="{slide} / 3"&&[...document.querySelectorAll("iframe")].some(f=>f.style.visibility==="visible"&&f.contentWindow.n==={slide}&&f.contentWindow.on)')


class Keys(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser = Browser()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()

    def show(self, body, **more):
        show = Show(self.browser, body, **more)
        self.addCleanup(show.tab.close)
        return show

    def both(self, body, slides=(), shows=(Show, Mac)):
        """The page in both shows, one after another, with the keyboard in it."""
        for place in (show(self.browser, body, slides=slides) for show in shows):
            self.addCleanup(place.tab.close)
            if isinstance(place, Mac):
                place.ppt('show')
            place.click(1000, 540)
            try:
                yield place
            except GeneratorExit:
                print(f'(in {type(place).__name__})')

    def test_every_key_reaches_the_show_from_a_page_that_fits(self):
        s = self.show('<h1>fits</h1>')
        for name in ('Space', 'ArrowRight', 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', 'Enter', 'Escape'):
            self.assertEqual(s.key(name), [f'key{KEYS[name][0]}'], name)
        self.assertEqual(s.key('Space', shift=True), ['key33'])         # Shift+Space goes back
        self.assertEqual(s.key('KeyA'), [])

    def test_a_page_that_is_cut_off_does_not_swallow_the_space_bar(self):
        for style in ('html,body{height:720px;overflow:hidden}', 'body{overflow:hidden}', 'html{overflow:clip}', 'html,body{height:100%;margin:0;overflow:auto}body{overflow:hidden!important}'):
            for s in self.both(f'<style>{style}</style><div style="height:900px">taller than the slide</div>'):
                self.assertEqual(s.key('Space'), ['key32'], style)
                if type(s) is Show:         # on the Mac PowerPoint has the keyboard after that
                    self.assertEqual([s.key('PageDown'), s.key('ArrowDown')], [['key34'], ['key40']], style)

    def test_space_goes_through_a_page_that_scrolls_and_then_on(self):
        s = self.show(TALL)
        places = []
        for _ in range(3):
            self.assertEqual(s.key('Space'), [])
            places.append(s.still())
        self.assertEqual(places[-1], 1440)
        self.assertEqual(places, sorted(set(places)))
        self.assertEqual(s.key('Space'), ['key32'])
        self.assertEqual(s.key('Space', shift=True), [])                # back up through the page first
        self.assertLess(s.still(), 1440)
        s.run('scrollTo(0,0)')
        self.assertEqual([s.key('Space', shift=True), s.key('PageUp'), s.key('ArrowUp')], [['key33'], ['key33'], ['key38']])
        self.assertEqual(s.key('ArrowRight'), ['key39'])                # the arrows to the side always turn the slide
        self.assertEqual(s.key('End'), [])
        self.assertEqual(s.still(), 1440)

    def test_empty_space_below_is_nothing_to_scroll_to(self):
        cut = '<p>the last line is cut off</p>'
        for body, keys in (('<style>main{min-height:100vh;background:#cde}</style><main><h1>16 px more: the margins of the body</h1></main>', ['key32']),
                           ('<style>section{height:690px}</style><section>text</section>' + cut, []),
                           ('<style>body{margin:0}img{display:block;height:760px;width:300px}</style><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=">', []),
                           ('<style>body{margin:0}main{height:720px;overflow:auto}p{height:660px}ul{height:60px}</style><main><p>text</p><ul></ul></main>', ['key32']),
                           ('<style>body{margin:0}main{height:720px;overflow:auto}</style><main>' + 'text<br>' * 41 + '</main>', []),
                           ('<style>body{margin:0 0 60px}main{height:690px}p{margin:0}footer{position:fixed;left:0;right:0;bottom:0;height:60px}</style><main>text</main><p>under the bar</p><footer>bar</footer>', []),
                           ('<div style="height:900px">text</div>', [])):          # more than a hundred: the page may move something by that
            for s in self.both(body):
                self.assertEqual(s.key('Space'), keys, body)

    def test_what_scrolls_may_be_the_body_or_a_box_that_fills_the_page(self):
        place = '(scrollY||document.body.scrollTop||document.querySelector("main").scrollTop)'
        for css in ('html,body{height:100%;margin:0;overflow-x:hidden}section{height:100vh}', 'html,body{height:100%;margin:0}main{height:100vh;overflow-y:auto}section{height:100vh}'):
            for s in self.both(page(css, f'<main>{PARTS}</main>')):
                for want in (630, 1260, 1440):
                    self.assertEqual((s.key('Space'), s.still(place)), ([], want), css)
                self.assertEqual(s.key('Space'), ['key32'])
                if isinstance(s, Show):
                    s.wheel(-300)
                    self.assertEqual((s.said(), s.still(place)), ([], 1140))
                    s.wheel(900)
                    self.assertEqual((s.said(), s.still(place)), ([], 1440))
                    time.sleep(.6)
                    self.assertEqual(s.wheel(100), ['next'])

    def test_down_goes_from_part_to_part_where_a_page_snaps(self):
        for s in self.both(page('body{margin:0}main{height:720px;overflow:auto;scroll-snap-type:y mandatory}section{height:720px;scroll-snap-align:start}', f'<main>{PARTS}</main>')):
            self.assertEqual((s.key('ArrowDown'), s.still('document.querySelector("main").scrollTop')), ([], 720))

    def test_esc_closes_what_is_open_first(self):
        for s in self.both('<dialog id="g"><p>x</p></dialog><div id="p" popover>y</div>'):
            for way in ('g.showModal()', 'p.showPopover()'):
                s.run(way)
                self.assertEqual((s.key('Escape'), s.run('g.open||p.matches(":popover-open")')), ([], False), way)
            self.assertEqual(s.key('Escape'), ['key27'])

    def test_enter_is_for_the_dialog_that_a_click_has_opened(self):
        for s in self.both('<button style="position:fixed;left:0;top:0;width:90px;height:60px" onclick="d.showModal()">open</button><dialog id="d"><button data-uses onclick="window.yes=1;d.close()">yes</button></dialog>'):
            s.click(40, 30)
            self.assertEqual((s.run('d.open'), s.key('Enter'), s.run('[d.open,window.yes].join()')), (True, [], 'false,1'))
            self.assertEqual(s.key('Space'), ['key32'])

    def test_links(self):
        body = ('<style>body{margin:0}</style><script>location.href="x.pdf";location.replace("https://example.com/")</script><a id="a" href="#z">1</a><a id="b" href="#">2</a><a id="c" href="next%20page.html">3</a><a id="d" href="x.pdf">4</a><a id="e" href="https://example.com/">5</a><a id="g" href="#/part%">6</a><form id="f"><input name="q"></form>'
                '<div style="height:1000px"></div><h2 id="z" style="margin:0">z</h2><div style="height:1000px"></div><script>window.hinted=()=>!!document.querySelector("[data-pphtml-tip]");addEventListener("hashchange",()=>{window.went=location.hash})</script>')
        body += '<a id="h" href="../index.html">8</a><a id="i" href="https://example.com/next%20page.html">9</a>'
        for s in self.both(body, slides=[{'n': 1, 'file': 'one/index.html'}, {'n': 2, 'file': 'next page.html'}, {'n': 3, 'file': 'index.html'}]):
            s.run('window.alive=1;a.click()')
            top = s.still()
            self.assertLess(s.run('Math.abs(z.getBoundingClientRect().top)'), 1.5)
            self.assertGreater(top, 900)
            self.assertEqual(s.run('window.went+z.matches(":target")'), '#ztrue')
            s.run('g.click()')                                          # a page that shows its parts itself
            self.assertEqual((s.still(), s.run('window.went')), (top, '#/part%'))
            s.run('b.click()')
            self.assertEqual(s.still(), 0)
            s.run('location.hash="z"')
            self.assertEqual(s.still(), top)
            s.run('location.hash=""')
            self.assertEqual(s.still(), 0)
            for way in ('d.click()', 'f.requestSubmit()'):              # a file that is not in the deck, a form for no server: the page stays
                s.run(way)
                time.sleep(.2)
                self.assertEqual(s.run('window.alive'), 1, way)
            s.run('c.click()')
            time.sleep(.2)
            if isinstance(s, Show):
                self.assertEqual((s.said(), s.run('window.alive')), (['goto2'], 1))
                for way, to in ('location.href="next%20page.html"', 2), ('h.click()', 3):
                    s.run(way)
                    time.sleep(.2)
                    self.assertEqual((s.said(), s.run('window.alive')), ([f'goto{to}'], 1))
            else:
                self.assertEqual((s.run('hinted()'), s.run('window.alive')), (True, 1))
            self.assertEqual(s.run('e.click();i.click();e.target+i.target'), '_blank_blank' if isinstance(s, Show) else '')      # a window of its own, not in place of the page; PowerPoint for Mac opens none

    def test_a_script_that_sets_the_address(self):
        """A page never leaves its slide, whoever asks for it, also where nothing says so in time (macOS 15)."""
        body = ('<p>x</p><button id="a" onclick="location.href=\'b.html\'">1</button><button id="b" onclick="location=\'b.html\'">2</button><button id="c">3</button><button id="d" onclick="window.location.replace(\'c.pdf\')">4</button><form><input name="q"></form><p id="late"></p>'
                '<script>window.hinted=()=>{const t=document.querySelector("[data-pphtml-tip]"),on=t&&t.style.opacity==="1";if(on)t.style.opacity=0;return !!on};c.onclick=()=>{document.location.assign("b.html")};'
                'late.innerHTML="<button id=e onclick=\\"location.href=\'b.html\'\\">5</button>";(()=>{const location={href:"own"};location.href="mine";window.mine=location.href+"a-b".replace("-",location.href)})()</script>')
        for s in self.both(body, slides=[{'n': 1, 'file': 'a.html'}, {'n': 2, 'file': 'b.html'}], shows=(Show, Mac, OlderMac)):
            self.assertEqual(s.run('window.mine'), 'mineamineb')        # a variable of the page
            s.run('window.alive=1')
            for name in 'abcde':
                s.run(f'{name}.click()')
                time.sleep(.15)
                told = s.said() == ['goto2'] if isinstance(s, Show) else s.run('hinted()')
                self.assertEqual((told, s.run('window.alive')), (name != 'd', 1), name)
            s.run('document.forms[0].submit()')
            time.sleep(.15)
            self.assertEqual(s.run('window.alive'), 1)

    def test_back_is_the_slide_before_where_the_page_began(self):
        for s in self.both('<p>x</p><script>window.went=[];addEventListener("popstate",e=>went.push(e.state));window.alive=1</script>', shows=(Show, Mac, OlderMac)):
            if not isinstance(s, OlderMac):     # what the page adds itself it can go through; there nothing tells where it stands
                s.run('went.length=0;history.pushState({a:1},"");history.pushState({a:2},"");history.back()')
                s.wait('window.went.length===1')
                self.assertEqual(s.run('went[0].a+","+!!document.querySelector("[data-pphtml-tip]")'), '1,false')
                s.run('history.go(-1)')
                s.wait('window.went.length===2')
            s.run('history.back()')
            time.sleep(.15)
            self.assertEqual((s.said() if isinstance(s, Show) else s.run('!!document.querySelector("[data-pphtml-tip]")'), s.run('window.alive')), (['prev'] if isinstance(s, Show) else True, 1))

    def test_a_page_that_loads_itself_again_begins_again(self):
        s = self.show('<style>@keyframes go{to{margin-left:300px}}#b{animation:go .1s linear both}</style><button onclick="location.reload()">1</button><a href="">2</a><a href="own page.html">3</a><button onclick="location.href=location.href">4</button>'
                      '<p id="b">x</p><form><input name="a"></form><script>window.n=sessionStorage.n=+(sessionStorage.n||0)+1;addEventListener("pptshow",()=>{window.on=true})</script>', slides=[{'n': 1, 'file': 'own page.html'}])
        for n in range(1, 6):
            s.wait(f'window.n==={n}&&window.on&&getComputedStyle(b).marginLeft==="300px"')
            s.run('document.forms[0].requestSubmit()')          # a form that is for no server is no such button
            time.sleep(.1)
            self.assertEqual(s.run('window.n'), n)
            if n < 5:
                s.run(f'document.querySelectorAll("a,button")[{n - 1}].click()')

    def test_names_that_a_page_takes_for_itself(self):
        body = '<script>const screen=[1],performance=1,parent=2,history=3,event=4;class Event{}class Map{}function scrollTo(){window.hit=1}function open(){window.hit=2}addEventListener("pptshow",()=>{window.shown=1})</script>' + TALL
        for s in self.both(body):
            for want in (630, 1260, 1440):
                self.assertEqual((s.key('Space'), s.still()), ([], want))
            self.assertEqual((s.key('Space'), s.run('[window.hit,shown].join()')), (['key32'], ',1'))

    def test_what_is_in_a_root_of_its_own(self):
        body = ('<div id="a"></div><div id="b" data-uses></div><script>const r=a.attachShadow({mode:"open"});r.innerHTML="<input><div style=\'width:300px;height:100px;overflow:auto\' tabindex=0><p style=\'height:400px\'>x</p></div>";'
                'const c=b.attachShadow({mode:"closed"});c.innerHTML="<input>";window.inner=c.firstChild</script>')
        for s in self.both(body):
            s.run('inner.focus()')
            self.assertEqual([s.key('KeyA'), s.key('Space'), s.key('ArrowRight'), s.run('inner.value')], [[], [], [], 'a '])
            s.run('a.shadowRoot.querySelector("input").focus()')
            self.assertEqual([s.key('KeyA'), s.key('Space'), s.key('ArrowRight'), s.key('KeyA')], [[]] * 4)
            self.assertEqual(s.run('a.shadowRoot.querySelector("input").value'), 'a a')
            s.run('a.shadowRoot.querySelector("div").focus()')
            self.assertEqual(s.key('Space'), [])
            s.wait('a.shadowRoot.querySelector("div").scrollTop>50')

    def test_a_slider_is_moved_with_the_keyboard_that_reached_it(self):
        s = self.show('<input id="i" type="range" style="position:fixed;left:0;top:0;width:400px;height:40px">')
        s.key('Tab')
        self.assertEqual([s.key('ArrowRight'), s.key('ArrowUp'), s.run('i.value')], [[], [], '52'])
        s.run('i.blur()')
        s.click(200, 20)
        self.assertEqual([s.run('i.value'), s.key('ArrowRight')], [s.run('i.value'), ['key39']])

    def test_a_clicked_button_leaves_the_space_bar_to_the_show(self):
        s = self.show('<button style="position:fixed;left:20px;top:20px;width:200px;height:60px" onclick="window.n=(window.n||0)+1">x</button>')
        s.click(60, 40)
        self.assertEqual(s.run('n'), 1)
        self.assertEqual([s.key('Space'), s.key('Enter')], [['key32'], ['key13']])
        self.assertEqual(s.run('n'), 1)
        s.key('Tab')
        s.key('Tab')                                                    # reached with the keyboard, it is worked with the keyboard
        self.assertEqual(s.run('document.activeElement.tagName'), 'BUTTON')
        self.assertEqual([s.key('Space'), s.key('Enter')], [[], []])
        self.assertEqual(s.run('n'), 3)

    def test_a_clicked_button_on_a_page_that_scrolls(self):
        s = self.show(TALL + '<button style="position:fixed;left:20px;top:20px;width:200px;height:60px" onclick="window.n=(window.n||0)+1">x</button>')
        s.click(60, 40)
        self.assertEqual(s.key('Space'), [])
        self.assertGreater(s.still(), 500)
        self.assertEqual(s.run('n'), 1)

    def test_typing_stays_in_the_page(self):
        s = self.show('<input id="i"><textarea id="t"></textarea><div id="d" contenteditable>x</div>')
        for field in 'itd':
            s.run(f'document.getElementById("{field}").focus()')
            self.assertEqual([s.key('KeyA'), s.key('Space'), s.key('ArrowRight'), s.key('PageDown'), s.key('Enter')], [[]] * 5, field)
            self.assertEqual(s.key('Escape'), [])
            self.assertEqual(s.run('document.activeElement.tagName'), 'BODY')
            self.assertEqual(s.key('Space'), ['key32'])
        self.assertEqual(s.run('i.value'), 'a ')

    def test_a_page_can_keep_its_keys(self):
        s = self.show('<script>addEventListener("keydown",e=>{if(e.key==="ArrowRight")e.preventDefault()})</script>')
        self.assertEqual([s.key('ArrowRight'), s.key('Space')], [[], ['key32']])
        s.run('pptHtml.keepKeys=true')
        self.assertEqual([s.key('Space'), s.key('Escape')], [[], []])

    def test_a_box_that_scrolls(self):
        s = self.show('<div id="b" tabindex="0" style="height:300px;width:600px;overflow:auto"><div style="height:700px">long</div></div>')
        self.assertEqual(s.key('Space'), ['key32'])                     # nothing says that the keys are for the box
        s.click(300, 150)
        self.assertEqual(s.key('Space'), [])
        s.wait('b.scrollTop>100')
        s.run('b.scrollTop=400')
        self.assertEqual(s.key('Space'), ['key32'])

    def test_the_wheel(self):
        s = self.show('<h1>fits</h1>')
        self.assertEqual(s.wheel(120), ['next'])
        self.assertEqual(s.wheel(120), [])                              # one turn of the finger is one slide
        time.sleep(.6)
        self.assertEqual(s.wheel(-120), ['prev'])
        s = self.show(TALL)
        self.assertEqual(s.wheel(300), [])
        self.assertGreater(s.still(), 200)
        s.run('scrollTo(0,1e5)')
        self.assertEqual(s.wheel(100), [])                              # the turn that came to the end does not go over it
        time.sleep(.6)
        self.assertEqual(s.wheel(100), ['next'])
        time.sleep(.6)
        said = [c for _ in range(30) for c in s.wheel(8)]               # one push on a trackpad goes on for two seconds
        self.assertIn(said, (['next'], ['next'] * 2))
        time.sleep(1.6)
        self.assertEqual([c for _ in range(9) for c in s.wheel(10, 60)], [])        # two fingers that go to the side

    def test_show_and_hide(self):
        style = '<style>@keyframes a{to{opacity:.5}}p{animation:a 9s}</style><p>x</p>'
        s = self.show(style + '<div id="r"></div><script>document.adoptedStyleSheets=[new CSSStyleSheet()];r.attachShadow({mode:"open"}).innerHTML=%s;window.log=[];addEventListener("pptshow",()=>log.push("show"));'
                      'addEventListener("ppthide",()=>log.push("hide"));window.look=()=>[document,r.shadowRoot].map(x=>getComputedStyle(x.querySelector("p")).animationPlayState).join();log.push(look())</script>' % json.dumps(style))
        self.assertEqual(s.run('log.join()'), 'paused,paused,show')
        self.assertEqual(s.run('look()+document.adoptedStyleSheets.length'), 'running,running1')
        s.run('hear("hide")')
        self.assertEqual(s.run('log.join()'), 'paused,paused,show,hide')
        s.run('hear("warm")')
        s.wait('said.includes("warm")')

    def test_sound_waits_for_its_slide(self):
        show = self.show(f'<audio id="a" autoplay loop src="{SILENCE}"></audio><audio id="b" loop src="{SILENCE}"></audio><p id="r"></p><script>b.play();window.c=new Audio(b.src);c.loop=true;c.play();'
                         'const s=r.attachShadow({mode:"closed"});s.append(a.cloneNode());window.all=[a,b,c,s.firstChild];window.own=b.cloneNode();addEventListener("ppthide",()=>own.pause())</script>', shown=False)
        time.sleep(.4)
        for own in ('true', 'false', 'true'):
            self.assertEqual(show.run('all.map(m=>m.paused).join()'), 'true,true,true,true')
            show.run('hear("show")')
            show.wait('all.every(m=>!m.paused)')
            if own == 'false':
                show.run('own.play()')
            self.assertEqual(show.run('own.paused+""'), own)            # what the page has stopped itself it starts itself
            show.run('hear("hide")')

    def test_a_page_of_the_kit_waits_as_its_entrance_begins(self):
        page = page_prep.prepare(ROOT / 'assets' / 'templates' / 'kpi.html')
        show = self.show(page.doc, shown=False)
        look = ('[getComputedStyle(document.querySelector("h1")).opacity,document.querySelectorAll(".ph-chart.is-in").length,'
                '[...document.querySelectorAll(".ph-kpi b")].filter(b=>/[1-9]/.test(b.textContent)).length].join()')
        show.wait('document.querySelector(".ph-colbar")')
        begin = show.run(look)
        self.assertRegex(begin, '^0,0,')
        for _ in range(2):
            show.run('hear("show")')
            self.assertLess(float(show.run(look).split(',')[0]), .5)
            show.wait('getComputedStyle(document.querySelector("h1")).opacity==="1"&&document.querySelector(".ph-chart.is-in")')
            self.assertNotEqual(show.run(look), begin)
            show.run('hear("hide")')
            time.sleep(1)
            self.assertEqual(show.run(look), begin)

    def test_parts_that_come_one_after_another_are_all_in_the_picture(self):
        kit = ''.join(f'<script>{(ROOT / "assets/kit" / name).read_text(encoding="utf-8")}</script>' for name in ('kit.js', 'kit-deck.js'))
        body = (f'<p class="ph-frag">1</p><p class="ph-frag">2</p><b id="n"></b>{kit}<script>PH.deck();const on=()=>document.querySelectorAll(".ph-frag.is-on").length;'
                'PH.onShow(()=>{n.textContent=on()+" of 2"});const next=PH.beforeNext;PH.beforeNext=()=>next()&&!!(n.title+=on())</script>')
        s = self.show(body)
        look = 'n.textContent+", "+on()'
        self.assertEqual(s.run(look), '0 of 2, 0')
        self.assertEqual([s.key('Space'), s.run(look), s.key('ArrowRight'), s.run(look), s.key('Space')], [[], '0 of 2, 1', [], '0 of 2, 2', ['key32']])
        s.run('hear("hide");hear("show");PH.next()')
        self.assertEqual([s.run(look), s.said()], ['0 of 2, 1', []])
        s.run('dispatchEvent(new Event("pptstill"))')
        self.assertEqual(s.run(look), '2 of 2, 2')
        s.run('hear("hide");hear("show")')
        self.assertEqual(s.run(look), '0 of 2, 0')
        m = Mac(self.browser, body)                                     # PowerPoint for Mac keeps the keys for itself: there they come alone
        self.addCleanup(m.tab.close)
        m.ppt('show')
        self.assertEqual(m.run('on()'), 0)
        m.wait('on()===2')
        self.assertEqual(m.run('n.title'), '12')                        # and what the page does at each

    def test_a_page_with_a_global_named_chrome(self):
        """At the top of a script "var chrome" is window.chrome, the way to PowerPoint: the page keeps its own, the host hears it all the same."""
        s = self.show('<script>var chrome={finish:"mirror"}</script>')
        self.assertEqual([s.run('chrome.finish+pptHtml.addShapes([],"new")'), s.said()[0].split()[0], s.key('Space')], ['mirrortrue', 'shapes', ['key32']])

    def test_errors_and_saving(self):
        s = self.show('<script>setTimeout(()=>{throw new Error("late")},50)</script>')
        s.wait('said.some(c=>c.startsWith("err")&&c.includes("late"))')
        s.said()
        s.run('pptHtml.saveState("가 나")')
        self.assertEqual(s.said(), ['save\n%EA%B0%80%20%EB%82%98'])
        s.run('pptHtml.gotoSlide(3)')
        self.assertEqual(s.said(), ['goto3'])


class Block(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser = Browser()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()

    def mac(self, body, **more):
        mac = Mac(self.browser, body, **more)
        self.addCleanup(mac.tab.close)
        return mac

    def test_the_slide_is_filled_and_measured_in_its_own_pixels(self):
        page = ('<style>body{margin:0;background:#fff}i{position:fixed;width:100vw;height:100vh;left:0;top:0;box-sizing:border-box;border:20px solid #f00}</style><i></i>'
                '<script>addEventListener("pointerdown",e=>window.at=[e.clientX,e.clientY].map(Math.round))</script>')
        for area, wide, tall in (((0, 0, 960, 540), 1280, 720), ((101.3, 57.7, 655.5, 397.3), 874, 530)):
            m = self.mac(page, area=area)
            for state, *screen in ('edit', 1024, 768), ('show', 1024, 768), ('show', 1280, 720), ('show', 1344, 1008), ('show', 1600, 900), ('show', 1920, 1080):
                m.tab.run(f'ppt.screen={screen}')
                m.ppt(state, .2)
                place = m.tab.run('(()=>{const f=document.getElementById("f"),b=f.getBoundingClientRect(),k=b.width/parseFloat(f.style.width),m=new DOMMatrix(f.contentWindow.getComputedStyle(f.contentDocument.documentElement).transform);'
                                  f'return[b.left+m.e*k,b.top+m.f*k,b.left+(m.e+{wide}*m.a)*k]}})()')
                k = screen[0] / 960 * (.5738 if state == 'edit' else 1)
                for is_, want, more in zip(place, (area[0] * k, area[1] * k, (area[0] + area[2]) * k), (0, 0, .5)):       # to the edge, also when WebKit cuts it to whole pixels
                    self.assertTrue(want - .02 < is_ < want + .02 + more, f'{state} {screen} {area}: {is_} for {want}')
                self.assertEqual(m.run('[innerWidth,innerHeight,document.querySelector("i").getBoundingClientRect().width].map(Math.round).join()'), f'{wide},{tall},{wide}')
                if screen[0] == 1024:
                    Driven.click(m, (area[0] + area[2] * .5) * k, (area[1] + area[3] * .5) * k)
                    self.assertEqual(m.run('at.join()'), f'{wide // 2},{tall // 2}', state)

    def test_sixty_pictures_a_second_before_a_click(self):
        m = self.mac('<script>window.n=0;let id=0;(function f(){n++;id=requestAnimationFrame(f)})();window.slow=0;(function f(){slow++;window["requestAnimationFrame"](f)})();window.stop=()=>cancelAnimationFrame(id)</script>')
        m.ppt('show', .5)
        count = 'new Promise(r=>{const a=n,b=slow;setTimeout(()=>r([n-a,slow-b]),1000)})'
        page, native = m.run(count)
        self.assertGreater(page, 50)
        self.assertLess(native, 40)
        m.run('stop()')
        self.assertLess(m.run(count)[0], 2)
        self.assertEqual(m.run('new Promise(r=>{let b;window.ran="";requestIhAnimationFrame(()=>{ran+="a";cancelIhAnimationFrame(b)});b=requestIhAnimationFrame(()=>{ran+="b"});setTimeout(()=>r(ran),200)})'), 'a')     # taken back in the same moment

    def test_life_of_a_page(self):
        m = self.mac('<style>@keyframes a{to{opacity:.5}}p{animation:a 99s}</style><p>x</p><script>log.push(getComputedStyle(document.querySelector("p")).animationPlayState);'
                     'document.addEventListener("DOMContentLoaded",()=>log.push("ready"));addEventListener("load",()=>log.push("load"))</script>')
        state = 'getComputedStyle(document.querySelector("p")).animationPlayState'
        time.sleep(.3)
        self.assertEqual(m.run('log.splice(0).join()'), 'paused,ready,load')
        m.ppt('show')
        self.assertEqual([m.run('log.splice(0).join()'), m.run(state)], ['pptshow', 'running'])
        m.ppt('leave')
        self.assertEqual([m.run('log.splice(0).join()'), m.run(state)], ['ppthide', 'paused'])
        m.ppt('show')
        self.assertEqual([m.run('log.splice(0).join()'), m.run(state)], ['pptshow', 'running'])

    def test_nothing_grows_with_the_zoom_of_powerpoint(self):
        """The zoom that comes with the show lets WebKit move everything with a transition from 640px to 640px: that is over at once, as is what the block changes itself.
        What a script has begun before starts with the slide, from where it stood."""
        m = self.mac('<style>*{transition:all 1s}body{margin:0}</style><p id="a" style="width:640px">a</p><p id="b" style="width:100px">b</p><p id="c" style="width:100px">c</p>'
                     '<script>window.wide=(e,w)=>{document.body.offsetWidth;e.style.width=w+"px";document.body.offsetWidth};wide(b,500);wide(c,400);c.style.width="100px"</script>')
        m.wait('window.wide&&b.getAnimations()[0].playState==="paused"')
        m.run('wide(a,320);for(const x of a.getAnimations())x.effect.setKeyframes([{width:"320px"},{width:"320px"}])')
        wide = '[a,b,c].map(e=>Math.round(e.getBoundingClientRect().width)).join()'
        self.assertEqual(m.run(wide), '320,100,100')
        m.ppt('show', 0)
        m.wait('log.includes("pptshow")')
        self.assertEqual(m.run('[document.documentElement,a].map(e=>e.getAnimations().length).join()'), '0,0')
        m.wait('b.getAnimations().length===0')
        self.assertEqual(m.run(wide), '320,500,100')

    def test_a_page_where_everything_glides(self):
        """With "* { transition: all }" only what the page itself does glides: not the way out of PowerPoint's styles, nor what the block asks and changes."""
        m = self.mac('<style>*{transition:all 1s}body{margin:0;background:#123;font-size:30px}div{width:300px;height:100px}</style><div id="a"></div><p>x</p>')
        m.ppt('show')
        gliding = 'document.getAnimations().map(a=>a.transitionProperty+" of "+a.effect.target.nodeName).join()'
        for change, then in ('', '1'), ('__pphtmlRoom(1)', '1'), ('document.body.insertAdjacentHTML("beforeend","<p>y</p><p style=height:900px>z</p>")', 'document.documentElement.hasAttribute("data-pphtml-scroll")'):
            m.run(change)
            m.wait(then)
            self.assertEqual(m.run(gliding), '', change)
        self.assertEqual(m.run('a.style.width="400px";' + gliding), 'width of DIV')

    def test_a_block_that_is_a_list_item_for_its_lines(self):
        """Only there WebKit gives every line the height that the block says. It may be one also where the page states what it is, gives way to "none", and nobody is told."""
        m = self.mac('<style>.a{display:block}.b{display:flex}.b i{display:inline-block!important}.off{display:none}</style><p class="a">x</p><div class="b"><i>y</i></div>')
        said = '[...document.querySelectorAll("p,.b>i")].map(e=>[e.computedStyleMap().get("display"),getComputedStyle(e).display].join("/")).join()'
        m.wait(said + '==="block/block,block/block"')
        m.run('for(const e of document.querySelectorAll("p,.b>i"))e.setAttribute("data-pphtml-item","")')
        m.wait(said + '==="list-item/block,list-item/block"')
        self.assertEqual(m.run('document.querySelector("p").className="off";' + said), 'none/none,list-item/block')

    def test_the_window_of_the_block_is_higher_than_the_page(self):
        """By a pixel or two in the show, by much more in the editing view: what is as high as the window does not scroll for that."""
        for style, high in ('', 720), ('html{height:100%}body{margin:40px;height:300px}', 720), ('html{padding:10px}body{margin:30px}', 720), ('body{height:900px;margin:0}p{margin:0}', 900):
            m = self.mac(f'<style>{style}</style><p>x</p>')
            for window in 720, 722, 960:
                m.tab.run(f'ppt.high={window}')
                m.ppt('show')
                self.assertEqual(m.run('[document.documentElement.getAttribute("data-pphtml-scroll")?.slice(0,2)||"",document.documentElement.scrollHeight].join()'), f'{"on" * (high > 720)},{high}', (style, window))

    def test_a_page_rests_when_its_slide_has_gone(self):
        """PowerPoint for Mac keeps all of them."""
        m = self.mac('<p>x</p>')
        m.ppt('show')
        m.run('window.n=0;{const look=__pphtmlGround;window.__pphtmlGround=()=>{n++;look()}}')
        m.wait('n')
        m.ppt('leave', .1)
        n = m.run('n')
        time.sleep(1.1)
        self.assertEqual(m.run('n'), n)
        m.ppt('show', .1)
        m.wait(f'n>{n}')

    def test_the_entrance_is_for_the_audience(self):
        """In the editing view the page waits under its picture. Then its entrance is whole, also what a script counts; and in the next show, for
        which PowerPoint for Mac keeps the page, it plays once more: what the style sheets and the scripts have moved, and a chart is made anew."""
        m = PatientMac(self.browser, '''<style>@keyframes a{from{opacity:0}}p{animation:a .4s}q{display:block;opacity:0;transition:opacity .4s}.in{opacity:1}</style><p>x</p><q>y</q><u>z</u><b>0</b><i _echarts_instance_="1"></i>
<script>let made=0;window.echarts={getInstanceByDom:()=>({getOption:()=>({}),clear(){},setOption(){made++},getZr:()=>({animation:{pause(){},resume(){}}})})};const[p,q,u,b]=["p","q","u","b"].map(n=>document.querySelector(n));setTimeout(()=>q.className="in",50);u.animate([{opacity:0},{opacity:1}],{duration:400,fill:"both"});
let n=0;(function f(){b.textContent=++n;n<9&&requestAnimationFrame(f)})();window.at=()=>[p,q,u].map(e=>+getComputedStyle(e).opacity)</script>''')
        self.addCleanup(m.tab.close)
        start, end = 'at().every(v=>v<.5)', 'at().join()+b.textContent==="1,1,19"'
        waits = m.covered + '+document.getAnimations().some(a=>a.playState==="running")'
        for turn in range(3):
            m.ppt('edit', 1.2 if turn == 0 else .3)                     # after a show its entrance stands at the beginning at once
            self.assertEqual(m.run(waits.replace('+', '+" "+') + '+(n<3)'), 'true false' + ('true' if turn == 0 else 'false'))
            if turn == 2:                                               # and only once: another slide has been looked at meanwhile
                m.ppt('leave')
                m.wait('later.splice(0).map(f=>f()).length')
            m.ppt('show', .05)
            self.assertTrue(m.run(f'!{m.covered}&&{start}&&made==={turn}'), m.run('at()+" "+made'))
            for what in 'edit', 'leave', 'show':                        # PowerPoint moves it to another window as the show begins
                m.ppt(what, .02)
            self.assertFalse(m.run(end), m.run('at().join()'))
            m.wait(end)
            m.ppt('leave', .1)
            m.ppt('show', .6)                                           # a step back: as it was
            self.assertTrue(m.run(end), m.run('at().join()'))
        m.ppt('leave')                                                  # the next show some time later
        m.wait('later.splice(0).forEach(f=>f()),' + start)
        m.ppt('show', .05)
        self.assertTrue(m.run(start), m.run('at().join()'))
        m.wait(end)

    def test_what_scripts_have_written_plays_once_more(self):
        """What a script has written in its first seconds, numbers, letters, styles, is a film in the next show. What goes on, what the page begins anew by
        itself and what a click has changed is left to the page; a page that was left in the midst of it goes on to its end; and a click ends the film.
        Then every element has the children again that the scripts of the page know."""
        page = '''<b>0</b><p>&gt; </p><div><i style="color:red">x</i></div><u>0</u><s>7</s><button onclick="q.textContent='new'">x</button><q>old</q><ul></ul><script>
const[b,p,i,u,s,q,l]=["b","p","i","u","s","q","ul"].map(n=>document.querySelector(n)),T=performance.now(),W="typed by hand";let k=0;const id=setInterval(()=>{p.append(W[k++]);if(!W[k])clearInterval(id)},60);
const L=[..."1234567"].map(()=>document.createElement("li"));L.forEach((e,n)=>setTimeout(()=>{const T=performance.now();l.append(e);(function f(){const v=Math.min(1,(performance.now()-T)/300);e.style.opacity=v;v<1&&requestAnimationFrame(f)})()},n*70));setTimeout(()=>i.after("!"),850);
(function f(){const v=Math.min(1,(performance.now()-T)/800);b.innerHTML=Math.round(v*900)+"<small> &amp; up</small>";i.style.opacity=v;v<1&&requestAnimationFrame(f)})();setInterval(()=>u.textContent=Date.now(),50);
addEventListener("pptshow",()=>{const T=performance.now(),to=+s.textContent;(function f(){const v=Math.min(1,(performance.now()-T)/800);s.textContent=Math.round(v*to);v<1&&requestAnimationFrame(f)})()});
window.at=()=>[b.innerHTML,p.innerHTML,i.style.cssText,s.textContent,q.textContent].join("|")</script>'''
        end, early = 'at()==="900<small> &amp; up</small>|&gt; typed by hand|color: red; opacity: 1;|7|old"&&p.childNodes.length===14&&L.every((e,n)=>l.children[n]===e&&e.style.opacity==="1")', 'parseInt(b.innerText)<800&&p.textContent.length<14&&!(L[6].style.opacity>.9)&&i.style.opacity<.9&&s.textContent<6&&(Date.now()-u.textContent<200||+u.textContent<1)'
        m = PatientMac(self.browser, page)
        self.addCleanup(m.tab.close)
        for turn in range(3):
            m.ppt('show', .05)
            self.assertTrue(m.run(early), (turn, m.run('at()')))
            if turn == 1:
                m.click(*m.run('(r=>[r.x+5,r.y+5])(document.querySelector("button").getBoundingClientRect())'))
                self.assertEqual(m.run('at().replace(/\\|\\d\\|/,"|")'), '900<small> &amp; up</small>|&gt; typed by hand|color: red; opacity: 1;|new')
                m.run('q.textContent="old"')
            m.wait(end)
            time.sleep(3 if turn == 0 else .1)                          # the tape is not cut in the midst of it
            m.ppt('leave', .1)
            m.ppt('show', .05)                                          # a step back: as it was
            self.assertEqual(m.run('b.textContent'), '900 & up')
            m.wait(end)
            m.ppt('edit', .1)
            self.assertTrue(m.run('parseInt(b.innerText)<99&&p.textContent.length<4&&L[0].style.opacity<.5'), m.run('at()'))          # before anybody turns to it
        m.ppt('show', .05)
        m.run('for(const T=performance.now();performance.now()-T<600;);')          # the screen stands still, the film goes on from there
        self.assertLess(m.run('parseInt(b.innerText)'), 400)
        m = PatientMac(self.browser, page.replace('to=+s.textContent', 'to=7'))
        self.addCleanup(m.tab.close)
        m.ppt('show', .2)
        m.ppt('edit', .5)
        m.ppt('show')
        m.wait(end)

    def test_steps_come_once_more(self):
        """What a script lets come step by step comes so in the next show as well, a class with an animation, a line, a part that is seen at once; and
        what somebody else writes meanwhile stays, also beside a line that is still to come. No element is put into the page a second time. A page that goes
        on by itself, as one with pictures in turn, is left as it stands."""
        steps = '<style>x-l{display:block;height:9px}</style><ul></ul>' + '<p>x</p>' * 4 + '''<script>let met=0;customElements.define("x-l",class extends HTMLElement{connectedCallback(){met++}});
const line=()=>document.createElement("x-l"),P=[...document.querySelectorAll("p")],l=document.querySelector("ul"),L=P.map(line);
P.forEach((e,i)=>setTimeout(()=>{e.classList.add("in");l.append(L[i])},150+250*i));window.at=()=>P.map(LOOK).join("")+[...l.children].filter(e=>e.offsetHeight).length</script>'''
        for style, look in ('p{visibility:hidden}.in{visibility:visible}', 'e=>+(getComputedStyle(e).visibility==="visible")'), ('@keyframes a{from{opacity:0}}p{opacity:0}.in{animation:a .1s both;opacity:1}', 'e=>+(getComputedStyle(e).opacity>.9)'):
            m = PatientMac(self.browser, f'<style>{style}</style>' + steps.replace('LOOK', look))
            self.addCleanup(m.tab.close)
            for turn in range(3):
                m.ppt('show', .05)
                self.assertEqual(m.run('at()'), '00000')
                m.wait('at()==="11002"')
                if turn == 2:
                    m.run('P[3].classList.add("over"),' + ('l.append(L[4]=line())' if 'animation' in style else 'L.splice(2,0,line()),l.insertBefore(L[2],L[3])'))
                m.wait('/^1111[45]$/.test(at())&&L.every((e,i)=>l.children[i]===e)')
                self.assertEqual(m.run('met'), 5 if turn == 2 else 4)
                self.assertEqual(m.run('P[3].className'), 'in over' if turn == 2 else 'in')
                time.sleep(2.2 if turn == 0 else .1)
                m.ppt('edit', .1)
            m.ppt('show', .05)
            self.assertEqual(m.run('at()'), '00005' if 'animation' in style else '11115')          # the style sheet's animations begin anew all the same
            m.wait('at()==="11115"')
        # numbers on a reel, which its script puts in for the time that they roll (Odometer)
        m = PatientMac(self.browser, '''<style>h1{height:20px;overflow:hidden}s{display:block;transition:transform .5s linear}.go s{transform:translateY(-90px)}</style><h1>0</h1><script>const h=document.querySelector("h1"),way=new Set();
setTimeout(()=>{const s=document.createElement("s");s.textContent="0 1 2";h.replaceChildren(s);s.offsetHeight;h.className="go";s.ontransitionend=()=>{h.replaceChildren("2");h.className=""}},100);
(function f(){const s=h.firstElementChild;if(s)way.add(new DOMMatrix(getComputedStyle(s).transform).f|0);requestAnimationFrame(f)})()</script>''')
        self.addCleanup(m.tab.close)
        for turn in range(3):
            m.ppt('show', .05)
            m.wait('h.innerHTML==="2"&&way.size')
            self.assertGreater(m.run('[...way].filter(y=>y<-5&&y>-85).length'), 4, turn)
            time.sleep(2 if turn == 0 else .1)
            m.run('way.clear()')
            m.ppt('edit', .1)
        for stop in '', 'document.addEventListener("visibilitychange",()=>{clearInterval(id);if(!document.hidden)id=setInterval(f,700)});':
            m = PatientMac(self.browser, '<p class="on">1</p><p>2</p><script>const P=document.querySelectorAll("p");let i=0;const f=()=>{P[i].classList.remove("on");i=1-i;P[i].classList.add("on")};let id=setInterval(f,700);' + stop + '</script>')
            self.addCleanup(m.tab.close)
            m.ppt('show', 2.7)
            m.ppt('edit', .1)
            m.ppt('show')
            for _ in range(20):
                self.assertEqual(m.run('document.querySelectorAll(".on").length'), 1)
                time.sleep(.1)

    def test_the_next_show_knows_what_has_happened(self):
        """What a script did at the end of an entrance is not done once more, a panel that was closed stays closed, and what followed the pointer does not move by
        itself. After its entrance an element moves with its class as before. And who hears of the show anew at each step is told once."""
        m = PatientMac(self.browser, '''<style>body{margin:0}@keyframes in{from{opacity:0}}h1,.in{animation:in .2s both}div{width:60px;height:60px}.up{transform:translateX(90px)}p{opacity:0;transition:opacity .2s}.on{opacity:1}i{position:absolute;top:300px}</style>
<h1>A</h1><u></u><div class="in"></div><p><button>x</button></p><i>tip</i><script>const [h,u,d,p,b,i]=["h1","u","div","p","button","i"].map(n=>document.querySelector(n));let most=0,told=0;window.tips=new Set();
h.onanimationend=()=>{let k=0;const id=setInterval(()=>{u.append("word"[k++]);k<4||clearInterval(id)},40)};d.onanimationend=()=>{d.className=""};setTimeout(()=>{p.className="on"},100);b.onclick=()=>{p.className=""};onpointermove=e=>{i.style.left=e.clientX+"px"};
let heard;const hear=()=>{removeEventListener("pptshow",heard);addEventListener("pptshow",heard=()=>{if(++told<50)Promise.resolve().then(hear)})};hear();requestAnimationFrame(function f(){most=Math.max(most,getComputedStyle(p).opacity);tips.add(i.style.left);requestAnimationFrame(f)});
window.at=()=>[u.textContent,d.getBoundingClientRect().left,most,[...tips],told].join()</script>''')
        self.addCleanup(m.tab.close)
        m.ppt('show', .6)
        for x in range(100, 350, 50):
            m.tab.call('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': x, 'y': 500})
            time.sleep(.06)
        time.sleep(2.2)
        self.assertRegex(m.run('at()'), '^word,0,1,,.+px,1$')
        m.click(*m.run('(r=>[r.x+5,r.y+5])(b.getBoundingClientRect())'))
        left = m.run('i.style.left')
        for turn in 2, 3:
            m.ppt('edit', .3)
            m.run('most=0;tips.clear()')
            m.ppt('show', 1.2)
            self.assertEqual(m.run('at()'), f'word,0,0,{left},{turn}')
            m.run('d.className="up"')
            self.assertEqual(m.run('d.getBoundingClientRect().left'), 90)
            m.run('d.className=""')

    def test_a_page_that_was_scrolled_begins_at_its_top(self):
        """In the next show; a box that its script keeps at the last line is there with each line."""
        m = PatientMac(self.browser, '<style>div{height:90px;overflow:auto}</style><div></div>' + TALL + '''<script>const d=document.querySelector("div");
for(let i=0;i<9;i++)setTimeout(()=>{const p=document.createElement("p");p.append(i);d.append(p);d.scrollTop=1e9},100*i);
window.at=()=>[Math.round(document.documentElement.scrollTop/100),d.scrollTop+d.clientHeight>d.scrollHeight-2,[...d.children].filter(e=>e.offsetHeight).length].join()</script>''')
        self.addCleanup(m.tab.close)
        m.ppt('show', 1.2)
        for _ in range(2):
            m.click(500, 500)
            m.key('Space')
            m.wait('at()==="6,true,9"')
            m.ppt('edit', .3)
            m.ppt('show', .05)
            self.assertRegex(m.run('at()'), '^0,true,[0-5]$')
            m.wait('at()==="0,true,9"')

    def test_letters_typed_beside_those_that_hold_a_line(self):
        m = self.mac('<style>div{font-size:30px;line-height:60px;width:400px}b{font-size:20px}</style><div contenteditable><b>One</b><br><b>Two</b><br><b>Three</b></div>')
        m.ppt('show', .5)
        m.click(*m.run('(r=>[r.right-2,r.y+9])(document.querySelectorAll("b")[1].getBoundingClientRect())'))
        m.key('End')
        for _ in 'aaa':
            m.key('KeyA')
            time.sleep(.2)
        self.assertEqual(m.run('document.querySelector("div").innerText.replace(/\\ufeff/g,"")'), 'One\nTwoaaa\nThree')

    def test_a_show_in_a_window(self):
        """It is as small as the editing view: a page has waited unseen for it, or it gets another size there. And a click helps in any case."""
        for how in 'unseen', 'size', 'click':
            m = self.mac('<p>x</p>')
            if how != 'unseen':
                m.tab.run('ppt.edit()')
            m.wait('window.written&&getComputedStyle(document.body).marginTop==="8px"')
            time.sleep(.8 if how == 'unseen' else 1.2)
            m.ppt('edit')
            self.assertEqual(m.run('log.join()'), 'pptshow' if how == 'unseen' else '', how)
            m.tab.run('ppt.edit(.7)') if how == 'size' else m.click(300, 200)
            m.wait('log.join()==="pptshow"&&!' + m.covered)
        m.run('getSelection().selectAllChildren(document.body)')
        self.assertTrue(m.run('getSelection()+""').strip())
        m.ppt('show')                                                   # what somebody has marked there is not marked in the show
        m.wait('!getSelection().rangeCount')

    def test_the_picture_over_a_page(self):
        """It is there as long as the page waits (the presenter sees it as the next slide), and goes with the size of the show, before anybody sees the page.
        A slide of a whole deck that somebody asks for before it is there shows it until then, and has its entrance behind it."""
        m = self.mac('<p>x</p>')
        m.wait(m.covered)
        m.ppt('leave', .1)                                              # the size of a show, and still hidden
        self.assertFalse(m.run(m.covered))
        m.ppt('show')
        m.ppt('leave', .1)
        self.assertFalse(m.run(m.covered))

        class Slow(Mac):
            before = 'let go;Object.defineProperty(document.fonts,"ready",{value:new Promise(r=>go=r)});'
        m = Slow(self.browser, '''<style>div{transition:margin 1s}</style><div>x</div><script>let at=0;onkeydown=()=>{document.querySelector("div").style.marginLeft=++at*100+"px"}</script>''', step={'key': ' ', 'at': 2, 'click': 0})
        self.addCleanup(m.tab.close)
        m.ppt('show')
        left = '+" "+getComputedStyle(document.querySelector("div")).marginLeft'
        self.assertEqual(m.run(m.covered + left), 'true 0px')
        m.run('go()')
        m.wait('!' + m.covered)
        self.assertEqual(m.run(m.covered + left), 'false 200px')

    def test_a_page_that_somebody_turns_to_too_early(self):
        """It has not begun, or is still being unpacked: the colour of its ground is seen, and its finished picture where that gives no entrance
        away. The page is not seen as it comes. A mistake in what this tool does does not leave it covered."""
        hold = 'window.held=[];setTimeout=(t=>(f,ms,...a)=>window.__ihRun&&!window.free?held.push(()=>f(...a)):t(f,ms,...a))(setTimeout);'
        ground = lambda m: zlib.decompressobj().decompress(m.tab.picture(kind='png', clip=(8, 8, 1)).split(b'IDAT', 1)[1], 4)[1:].hex()
        for most, before, step, first in ((Mac.most, hold, None, 'c0ffee'), (LargeMac.most, hold, None, 'c0ffee'), (Mac.most, hold, {'key': ' ', 'at': 0, 'click': 0}, '000080'),
                                          (Mac.most, 'Object.defineProperty(document,"readyState",{get(){throw 1}});', None, None)):
            m = type('Early', (Mac,), {'before': before, 'most': most})(self.browser, '<style>body{margin:0;background:#fedcba}</style><p>x</p>', step=step)
            self.addCleanup(m.tab.close)
            m.ppt('show')
            if first:
                self.assertEqual(ground(m), first)
                m.run('free=true;held.splice(0).forEach(f=>f())')
            m.wait('!document.querySelector("[data-pphtml-lid]")&&!' + m.covered)
            time.sleep(.1)
            self.assertEqual(ground(m), 'fedcba')

    def test_keys_go_on_to_powerpoint(self):
        m = self.mac(TALL + '<script>addEventListener("keydown",e=>setTimeout(()=>(window.kept=window.kept||[]).push(e.defaultPrevented||!document.hasFocus())))</script>')
        m.ppt('show')
        m.click(500, 300)
        kept = 'JSON.stringify((window.kept||[]).splice(0))'
        for place in (630, 1260, 1440):
            m.key('Space')
            self.assertEqual(m.run(kept), '[true]')
            self.assertEqual(m.still(), place)
        for name, focus in (('ArrowRight', True), ('ArrowLeft', True), ('PageDown', True), ('Space', False), ('Enter', False)):
            m.click(500, 300)
            m.key(name)
            self.assertEqual(m.run(kept), '[false]', name)              # not used by the page: PowerPoint gets it
            self.assertEqual(m.run('new Promise(r=>setTimeout(()=>r(document.hasFocus()),50))'), focus, name)       # then the keyboard
        # at the end of the page nothing may take the key, not even for a fraction of a pixel; then it scrolls again
        m.run('new MutationObserver(()=>window.flow=(window.flow||"")+document.body.style.overflow+";").observe(document.body,{attributes:true})')
        m.click(500, 300)
        m.key('PageDown')
        self.assertEqual(m.run('flow+document.body.style.overflow'), 'hidden;;')
        m.key('PageUp')
        self.assertEqual(m.still(), 810)
        self.assertEqual(m.run('document.querySelectorAll("[data-pphtml-tip]").length'), 0)
        m.run('pptHtml.next()')                                         # a button of the page cannot turn the slide: it says what can
        self.assertEqual(m.run('document.querySelectorAll("[data-pphtml-tip]").length'), 1)

    def test_a_page_with_files_says_the_same_on_windows_and_on_the_mac(self):
        """dev/policy-page asks for its files in the ways libraries do: requests, pictures and backgrounds given in eight ways each, a
        script made by a script, a font, workers that end and fail, modules that import each other, JSON, a late one and one that imports the script of the page."""
        doc = page_prep.prepare(ROOT / 'dev/policy-page/index.html').doc
        want = {'json': '200,3,application/json;charset=utf-8', 'buffer': '31', 'sync': '200,3', 'events': 'loadstart,2,3,progress,4,load,loadend', 'aborted': 'quiet,0,0', 'script': 'classic,classic', 'sheet': '3px,true', 'blob': '3,text,2', 'request': 'true,200,31,true',
                'bytes': '31', 'pictures': '3,' * 7 + '3', 'backgrounds': '3,' * 7 + '3', 'font': 'loaded,true,true', 'worker': '11,12,true', 'workers': '13,true,true,15,true', 'modules': '5,2,2,7,9,Shape,true,conf,late,fn,true', 'plain': 'ran', 'entry': '1,1', 'signs': '8,20,20', 'inside': 'a \uac00,200,2'}
        mac, windows = self.mac(doc), Show(self.browser, doc)
        self.addCleanup(windows.tab.close)
        mac.ppt('show')
        found = 'JSON.stringify(Object.fromEntries([...document.documentElement.attributes].filter(a=>a.name.startsWith("data-t-")).map(a=>[a.name.slice(7),a.value])))'
        for place in (mac, windows):
            place.wait(f'Object.keys(JSON.parse({found})).length==={len(want)}', 5)
            self.assertEqual(json.loads(place.run(found)), want, type(place).__name__)

    def test_what_a_script_calls_by_another_name(self):
        """The builder and the block find the same places, and leave alone what is a text or may be a variable of the page."""
        texts = {'location.href="a.html"': '__ihAt(location).href="a.html"', 'window.location.href = x': '__ihAt(window.location).href = x', 'top.location=u': '__ihAt(top.location).href=u', 'location.assign(u);location.reload()': '__ihAt(location).assign(u);__ihAt(location).reload()',
                 'location.replace(u)': '__ihAt(location).replace(u)', 'document.location =u': '__ihAt(document.location).href =u', 'cancelAnimationFrame(requestAnimationFrame(f))': 'cancelIhAnimationFrame(requestIhAnimationFrame(f))',
                 'clearTimeout(setTimeout(f,9));window.setInterval': 'clearIhTimeout(setIhTimeout(f,9));window.setIhInterval', **{t + 'requestAnimationFrame(f)': t + 'requestIhAnimationFrame(f)' for t in ('x=/"/.test(a);', "// it's\n", '/* "a */', 'return/[/\'"]/g;', 'a="\\"";', "s.split(/'/),")},
                 **{t: t for t in ('location="a"', 'a.location.href=1', 'location.href==1', 'x=location.href', '"location.href=1"', "'requestAnimationFrame'", 'requestTimeout=1;mySetTimeout()', 'my_location.href=2', 'const location=1', 'x=>location=>1')}}
        code = 'setTimeout(() => clearInterval(id), 9);\nwindow.location.href = "#";'
        mac = self.mac(f'<pre></pre><script>document.querySelector("pre").textContent=`{code}`</script>')
        mac.wait(f'document.querySelector("pre").innerText==={json.dumps(code)}')
        self.assertEqual([[block.renamed(t) for t in texts], json.loads(mac.run(f'JSON.stringify({json.dumps(list(texts))}.map(t=>__ihCode(t)))'))], [list(texts.values())] * 2)
        self.assertEqual([block.renamed('location = "a"', True), mac.run('__ihCode(\'location = "a"\',true)')], ['__ihAt(location).href = "a"'] * 2)

    def test_the_old_mode_of_its_document_moves_nothing(self):
        """The document of PowerPoint for Mac is in quirks mode; every element is where it is in a page of its own."""
        page = '''<style>@layer base{table{font-size:20px;color:red}}td,th{border:1px solid;padding:6px}.high td{height:40px}.wide20 input,.wide20 textarea{width:200px;height:30px}</style><!-- --><div><h1>First</h1></div>
<table><tr><td><p>p</p></td><th><h3>h3</h3><p>last</p></th><td><ul><li>li</li></ul></td></tr></table><table class="high" style="border-collapse:collapse"><tr><td>a</td></tr></table><div class="wide20"><input><input type="search"><textarea></textarea></div>
<style>body{margin:0;font:16px/1.6 sans-serif}#a{display:grid;grid-template-columns:1fr 1fr;height:200px}#a>*,#b>*{padding:10px}#a .in,.box .in,.box img{height:100%}
#b{display:flex;flex-direction:column;height:150px}#b>*{flex:1}small{font-size:9px}.icon i{font-size:60px}.icon i::before{content:"i";display:inline-block;line-height:1}.dark .fact{height:40%}.wide{aspect-ratio:16/9;width:160px}b.t{display:block}input{padding:5px}</style>
<div id="a"><div><div class="in">1</div></div><div><div><div class="in">2</div></div></div></div><div id="b"><div><div class="in" style="height:100%">3</div></div></div>
<div class="box"><div class="in">4</div><img alt="" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='30'/%3E"></div><div class="wide box"><div class="in">5</div></div>
<div class="fact"><b class="t">Title</b> <small>small</small></div><p><small>
 <b> only</b> </small></p><form><b class="t">Label</b> <input> <b class="t">End</b></form><div class="dot"><span></span></div><ul><li><small>one</small></li></ul>
<table style="width:400px"><tr><th style="width:90px">a</th><th>b</th></tr><tr><td class="longer">more words than there is room for</td><td>b</td></tr></table><div style="width:90px"><b class="t">1</b> <button style="width:99px;height:30px">2</button> <b class="t">3</b></div>
<p>line<br></p><p><small>one</small><br><small>two</small><br>\n<small>three</small><!-- --> </p><div><b class="t">1</b><small>no blank</small><b class="t">2</b><small>end</small></div>
<div style="position:absolute;top:0;right:0;display:flex"><span style="display:flex"><i style="flex:0 0 60px">x</i><i>y</i></span></div><div style="position:absolute;top:99px;right:0;display:flex"><span>an empty end <b>1</b> / 9 <i></i></span></div>
<p>a <b class="whole" style="white-space:nowrap">piece in one</b> line</p><div style="display:flex;flex-direction:column"><div class="grid" style="display:grid;flex:0 0 99px"><i>1</i></div></div><div class="stand" style="display:flex"><i style="writing-mode:vertical-rl">upright</i></div><div class="icon"><i></i></div>''' + '''<style>.s,.s td{width:200px;font-size:20px;line-height:30px}.s p,h4{margin:0}.s img,.row img{height:50px;width:100%}.row{display:flex;width:300px;height:auto}</style>
<div class="s"><p><small>W</small></p><h4>t</h4><small>W</small><h4>t</h4></div><table class="s"><tr><td><small>W</small></td></tr></table><button class="s"><small>W</small></button>
<div class="s"><img alt=""><p>x</p><b style="float:right;height:9px">f</b> <img alt=""></div><div class="s" style="white-space:nowrap"><h4>t</h4><img alt="" style="width:250px"></div>
<div class="row"><div style="flex:1"><img alt="" style="height:100%"></div><p style="flex:1;margin:0;height:120px">1</p></div><div class="row"><p style="flex:1">1</p><div style="flex:1;aspect-ratio:4/3"><img alt="" style="height:100%"></div></div>
<div class="s"><div><div style="height:50%"><p>1</p></div><p style="margin-bottom:20px;height:50%">2</p></div><p>3</p></div><div style="display:grid;grid-template-columns:40px 1fr"><table><tr><td>letters</td><td>letters</td></tr></table></div>'''.replace('W', 'word ' * 20)
        places = 'JSON.stringify([...document.body.querySelectorAll("*")].filter(e=>!/^(SCRIPT|STYLE|BR)$/.test(e.nodeName)).map(e=>{const r=e.getBoundingClientRect();return[e.nodeName+"."+e.className,r.left,r.top,r.width,r.height]}))'

        def same(change=''):
            was, now = json.loads(live.run(places)), json.loads(mac.run(places))
            self.assertEqual([x[0] for x in now], [x[0] for x in was])
            self.assertEqual([(a, b) for a, b in zip(was, now) if max(abs(x - y) for x, y in zip(a[1:], b[1:])) > .3], [], change)
        live, mac = Show(self.browser, page), Mac(self.browser, page)
        mac.ppt('show')
        self.assertEqual((live.run('document.compatMode'), mac.run('Object.getOwnPropertyDescriptor(Document.prototype,"compatMode").get.call(document)')), ('CSS1Compat', 'BackCompat'))
        same()
        self.assertEqual(mac.run('[...document.querySelectorAll(".longer,span>i,.whole,.grid")].map(e=>e.style.width||e.style.height||e.style.whiteSpace).join()'), '90px,60px,,,pre,99px')      # what WebKit does not count in that mode, or at all
        for change in ('document.querySelector(".fact").innerHTML="<b class=t>2</b><small>x</small>"', 'document.querySelector(".dot").className="box in"', 'document.querySelector("#a").className="off";document.querySelector("p").append(" text")',
                       'document.head.append(Object.assign(document.createElement("style"),{id:"late",textContent:"form{height:50%}"}))', 'late.textContent="ul,.fact{height:30%}"', 'late.remove()', 'document.documentElement.className="dark"'):
            live.run(change), mac.run(change)
            time.sleep(.2)
            same(change)
        mac.run('again=0;new MutationObserver(r=>{again+=r.length}).observe(document.querySelector(".stand"),{attributes:true});dispatchEvent(new Event("resize"))')
        time.sleep(.1)
        self.assertEqual(mac.run('again'), 2)      # built anew for another zoom: WebKit keeps the first size of an upright text there

    def test_lines_without_a_text_of_their_own_in_webkit(self):
        """There a line is as high as its box says also in the old mode, where the box is a list item or an inline element with an edge. Chrome is told here that it does so in all its lines."""
        class Webkit(Mac):
            before = 'const high=Object.getOwnPropertyDescriptor(HTMLElement.prototype,"offsetHeight").get;Object.defineProperty(HTMLElement.prototype,"offsetHeight",{get(){return high.call(this)*(this.style.display==="list-item"?2:1)}});'
        mac = Webkit(self.browser, '<style>p{margin:0}a{font-size:30px}.own{padding:0 4px}.flex{display:flex}</style><p>text</p><p><b>b</b></p><p><b>b</b><br><b>c</b></p><p>a <a>text</a></p><p><a><b>b</b> <b>c</b></a></p><p><a class="own"><b>b</b></a></p>'
                     '<p class="flex"><b>b</b></p><div><p>a</p></div><p><a><span class="flex">a</span><b>b</b></a></p><ol><li><b>b</b></li></ol><table><tr><td><b>b</b></td></tr></table>')
        mac.ppt('show')
        self.assertEqual(mac.run('[...document.querySelectorAll("p,a,div p,li,td")].map(e=>[e.nodeName,...["item","line"].filter(k=>e.hasAttribute("data-pphtml-"+k)),e.style.padding||e.style.paddingLeft||e.style.paddingRight].filter(x=>x).join(" ")).join()'),
                         'P,P item,P item,P item,A,P item,A 0.02px,P item,A,P,P,P,A 0.02px,LI,TD line')

    def test_elements_that_a_script_defines(self):
        """They live also where they stood in the page before, with every attribute and child; and one with a root of its own gets no line for what it holds."""
        page = ('<style>body{margin:0;font:20px/40px Arial}b{font:10px/12px Arial}</style><x-card id="a" @click="1" :to="2"><b>text</b></x-card><x-card id="c"><template shadowrootmode="open"><slot></slot></template><b>text</b></x-card><x-plain><b>text</b></x-plain>'
                '<x-never><b>text</b></x-never><p>end</p><script>setTimeout(()=>{class Card extends HTMLElement{connectedCallback(){window.met=[...window.met||[],this.id,...this.getAttributeNames().filter(n=>!/pphtml/.test(n)),this.children.length];if(!this.shadowRoot)this.attachShadow({mode:"open"}).innerHTML='
                '"<style>:host{display:block}div{height:50px}</style><div><slot></slot></div>"}}customElements.define("x-card",Card);customElements.define("x-plain",class extends HTMLElement{})},5)</script>')
        found = 'JSON.stringify([window.met,[...document.querySelectorAll("x-card,x-plain,x-never,p")].map(e=>Math.round(e.getBoundingClientRect().top))])'
        mac, windows = self.mac(page), Show(self.browser, page)
        self.addCleanup(windows.tab.close)
        mac.ppt('show', .3)
        self.assertEqual(json.loads(mac.run(found)), json.loads(windows.run(found)))
        self.assertEqual(json.loads(mac.run(found))[0], ['a', 'id', '@click', ':to', 1, 'c', 'id', 1])

    def test_what_comes_into_sight_later(self):
        """What a page shows without a change of its elements, by :checked, :focus, :target, an attribute, the element before it, a popover, has the lines of any browser."""
        line = '<svg width="9" height="40"></svg>'
        page = ('<style>body{font:16px/1.5 sans-serif}p{margin:0;border:0;padding:0}.x{display:none}#a:checked+.x,#b:focus-within .x,#c:target,#d[data-on] .x,.on+.x,#f:not(:placeholder-shown)+.x{display:block}</style>'
                f'<input type="checkbox" id="a"><p class="x">{line}</p><div id="b" tabindex="0"><p class="x">{line}</p></div><p class="x" id="c">{line}</p><div id="d"><p class="x">{line}</p></div><b id="e">e</b><p class="x">{line}</p>'
                f'<input id="f" placeholder=" "><p class="x">{line}</p><p id="g" popover>{line}</p>')
        live, mac = Show(self.browser, page), Mac(self.browser, page)
        mac.ppt('show')
        high = '[...document.querySelectorAll("p")].map(e=>Math.round(e.getBoundingClientRect().height)).join()'
        self.assertEqual(live.run(high), '0,0,0,0,0,0,0')
        for t in live, mac:
            t.run('a.click();b.focus();location.hash="c";d.dataset.on=1;e.className="on";f.value="x";f.dispatchEvent(new Event("input",{bubbles:true}));g.showPopover()')
        time.sleep(.2)
        self.assertEqual((mac.run(high), int(live.run(high)[:2]) > 42), (live.run(high), True))

    def test_html_in_a_drawing(self):
        """What gets a layer of its own in a <foreignObject>, WebKit paints without the scales of the drawing and of PowerPoint: it has them as its own then. Chrome is told here that it does so too; where a script finds the element stays the same."""
        class Webkit(Mac):
            before = 'document.elementFromPoint=()=>document.documentElement;'
        page = ('<style>body{margin:0}svg{position:absolute;left:100px;top:50px}</style><svg viewBox="0 0 100 50" width="400" height="200"><g transform="translate(10,5)"><foreignObject x="5" y="5" width="60" height="30">'
                '<div style="position:relative;height:12px">a<b style="position:absolute;right:0">b</b></div><div>c</div><div><i style="display:block;opacity:.5">d</i></div></foreignObject></g></svg><p style="height:2000px"></p><svg id="low" style="top:1500px" width="50" height="40"></svg>')
        live, mac = Show(self.browser, page), Webkit(self.browser, page)
        mac.ppt('show')
        places = 'JSON.stringify([...document.querySelectorAll("foreignObject *,#low")].map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height].map(Math.round)}))'
        self.assertEqual((mac.run(places), mac.run('[...document.querySelectorAll("foreignObject *")].map(e=>e.style.scale).join()')), (live.run(places), '4,,,,4'))
        for t in live, mac:
            t.run('low.scrollIntoView({block:"center"});document.querySelector("foreignObject div").style.position="static"')
        time.sleep(.6)
        self.assertEqual((mac.run(places), mac.run('document.querySelector("foreignObject div").style.scale+document.querySelectorAll("body>i").length')), (live.run(places), '0'))

    def test_a_column_is_as_wide_as_it_says(self):
        """WebKit shares out the room of a table in another way as soon as a text breaks into lines, forgets the pixels of a column with a
        long word, and since macOS 26 PowerPoint's zoom counts twice in those of a <col>: so the cells say how wide a column is elsewhere."""
        page = ('<style>td{padding:4px 9px;border:3px solid}.b td{box-sizing:border-box}.c{border-collapse:collapse}</style>' + ''.join(
            f'<table class="{kind}"><col style="width:153px"><col width="206"><col style="width:20%"><tr><td>a<td>b<td>c<td>d<tr><td colspan="2">e<td>f<td>g</table>' for kind in ('a', 'b', 'c', 'b c'))
            + '<table style="table-layout:fixed;width:300px"><col width="99"><tr><td>h<td>i</table><table style="table-layout:fixed;width:300px"><tr><td>j<td>k<tr><td style="width:200px">l<td>m</table>'
            '<table class="c" style="width:400px"><tr><th style="width:50px">n<th>o<tr><td>supercalifragilistic<td>p</table><div id="in" style="width:600px"><table class="c" style="width:100%"><tr><th>q<th style="width:20%">r<th>s'
            '<th style="width:60px">t<tr><td>a text that goes on for a while<td>u<td>another one which is longer still, so that it breaks into many lines<td>v w</table></div>')
        live, mac = Show(self.browser, page), Mac(self.browser, page)
        mac.ppt('show')
        for change in '1', 'document.querySelector("#in").style.width="450px"', 'document.querySelector("#in td").textContent="short"':
            wide = [(t.run(change), time.sleep(.3), json.loads(t.run('JSON.stringify([...document.querySelectorAll("td,th")].map(c=>c.getBoundingClientRect().width))')))[2] for t in (live, mac)]
            self.assertEqual([(a, b) for a, b in zip(*wide) if abs(a - b) > .3], [], change)
        self.assertEqual(mac.run('[...document.querySelectorAll("col")].map(c=>c.style.width).join()'), 'auto,auto,20%,' * 4)
        self.assertEqual(mac.run('[...document.querySelectorAll("#in th")].map(c=>/px$/.test(c.style.width)).join()'), 'true,false,true,true')

    def test_the_lines_of_a_drawing_are_said_in_numbers(self):
        """The pixels that the parts of a drawing take over from its <svg>, or from around it, WebKit multiplies by PowerPoint's zoom once more: icons had lines twice as thick."""
        page = ('<style>.a{stroke-width:3px;stroke-dasharray:4px 2px}.b{stroke-width:5}.c{stroke-width:max(1px,.1em)}</style><svg class="a"><path/></svg><svg class="b" stroke-width="2"><path/></svg><svg stroke-width="2.5"><path/></svg>'
                '<div class="a"><svg stroke-dashoffset="4px"><path/></svg></div><svg class="c"><path/></svg><svg id="x"><path/></svg>')
        look = '[...document.querySelectorAll("path")].map(e=>(s=>[s.strokeWidth,s.strokeDasharray,s.strokeDashoffset])(getComputedStyle(e))).join(" ")'
        live, mac = Show(self.browser, page), Mac(self.browser, page)
        mac.ppt('show')
        for change in '1', 'x.setAttribute("stroke-width","7")', 'x.style.strokeWidth="8px"':
            looks = [(t.run(change), time.sleep(.1), t.run(look))[2] for t in (live, mac)]
            self.assertEqual(looks[1], looks[0], change)
        self.assertEqual(mac.run('[...document.styleSheets[0].cssRules].map(r=>r.style.strokeWidth+r.style.strokeDasharray).join("|")+x.style.strokeWidth'), '34, 2|5|max(1px, 0.1em)8')
        self.assertEqual(re.findall(r'svg\[(.*?)\]\{(.*?)\}', mac.run('[...document.querySelectorAll("style")].at(-1).textContent')),
                         [('stroke-width="2"', 'stroke-width:2'), ('stroke-width="2.5"', 'stroke-width:2.5'), ('stroke-dashoffset="4px"', 'stroke-dashoffset:4'), ('stroke-width="7"', 'stroke-width:7')])

    def test_an_element_looks_by_itself_as_in_chrome(self):
        """What block.py lays below the page is what Chrome does by itself, WebKit and the old mode not: in Chrome nothing may change."""
        page = '''<style>#b{border:1px solid red;color:blue}#b tr{border-bottom:2px solid}ol ol{color:red}</style><section><h1>1</h1><article><h1>1</h1><h2>2</h2><h5>5</h5><h6>6</h6></article></section><h3>3</h3><h4>4</h4><p>p<a href="#">a</a></p>
<pre>pre</pre><blockquote>q</blockquote><hr><ul><li>1<ol><li>2<menu><li>3</li></menu></li></ol></li></ul><dl><dt>t</dt><dd>d<ul><li>x</li></ul></dd></dl><details><summary>s</summary>x</details><details open><summary>s</summary>x</details>
<table><caption>c</caption><tr><td>2</td></tr></table><table id="b"><thead><tr><th>1</th></tr></thead><tr><td>2</td></tr><tfoot><tr><td>3</td></tr></tfoot></table><form><fieldset><legend>l</legend><label>l</label></fieldset></form><small>s</small><code>c</code><sub>s</sub>
<button>b</button><button disabled>b</button><select><option>o</option></select><select multiple><option>o</option></select><textarea placeholder="t">t</textarea><progress></progress><meter></meter><dialog open>d</dialog>''' + ''.join(
            f'<input type="{t}" placeholder="h">' for t in 'text search email number password checkbox radio range color file image button submit reset date time month week datetime-local'.split())
        looks = '''JSON.stringify([...document.body.querySelectorAll("*")].filter(e=>!/^(SCRIPT|STYLE)$/.test(e.nodeName)&&!e.closest("[data-pphtml-body]")).flatMap(e=>["","::placeholder","::marker"].map(at=>{const s=getComputedStyle(e,at);
return e.nodeName+" "+(e.type||e.id)+at+" "+[...s].filter(k=>!/^--/.test(k)&&!(/^(LI|SUMMARY)$/.test(e.nodeName)&&(k==="list-style-type"||at&&/size|width|height|origin|margin/.test(k)))).map(k=>k+":"+s.getPropertyValue(k)).join(";")})))'''
        live, mac = Show(self.browser, page), Mac(self.browser, page)
        mac.ppt('show')
        was, now = (json.loads(x.run(looks)) for x in (live, mac))
        self.assertEqual(len(now), len(was))
        for a, b in zip(was, now):
            self.assertEqual(b.split(';'), a.split(';'))

    def test_a_line_breaks_beside_a_sign(self):
        """With "keep-all" WebKit breaks a line at blanks only. What block-shim.js puts into a text is where every other browser breaks it."""
        rule = re.search(r'const signs = (/.*?/giu);', page_prep.asset('block-shim.js'))[1]
        page = Show(self.browser, '<p id="p" style="word-break:keep-all;width:1px">')
        self.assertEqual(json.loads(page.run('JSON.stringify((()=>{const r=document.createRange(),odd=[];for(const x of "·()[]{}「」『』《》〈〉【】“”‘’\\x22\\x27,./-–—~…:;!?%‰+−±=×÷→←↔⇒&@#*|_•※★☆○●■□▲▼▶◀♥℃°㎡㈜①§©®₩$€、。・〜！？，．（）／：％😀")for(const[a,b]of["가나","A나","가B","1나","가2","ab","12"]){const t=a+x+b;p.textContent=t;'
            'const n=p.firstChild;let s="",last=null;for(let i=0;i<t.length;i++){if(t.charCodeAt(i)>>10!==55){r.setStart(n,i-(t.charCodeAt(i)>>10===55?1:0));r.setEnd(n,i+1);const y=r.getBoundingClientRect().top;if(last!==null&&y-last>5)s+="|";last=y}s+=t[i]}'
            'const mine=t.replace(' + rule + ',"$&|");if(mine!==s)odd.push(mine+" "+s)}return odd})())')), [])

    def test_what_is_in_the_body_is_in_the_body(self):
        """PowerPoint for Mac puts it into an element of its own: a body that is a flex box or a grid had one item, and a slide of 100 % no height."""
        kids = 'JSON.stringify([...document.body.children].filter(e=>!/^(SCRIPT|STYLE)$/.test(e.nodeName)).map(e=>{const r=e.getBoundingClientRect();return[e.nodeName,...[r.left,r.top,r.width,r.height].map(Math.round)].join(" ")}))'
        for page in ('<style>html,body{height:100%}body{margin:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px}body>p{width:300px;height:40px;margin:0}</style><p>1</p><p>2</p><p>3</p>',
                     '<style>body{margin:0;height:720px;display:grid;grid-template-columns:1fr 2fr}</style><h1>a</h1><h2>b</h2><p>c</p><script>document.body.append(document.createElement("hr"))</script>',
                     '<style>html,body{height:100%;margin:0}main{height:100%}</style><main>x</main>',
                     '<title>t</title><script>window.home=[document.currentScript.parentNode.nodeName]</script><style>h1:first-child{color:red}table{margin-top:9px}</style><h1>1</h1>'
                     '<table><tr><td>2<script>home.push(document.currentScript.parentNode.nodeName)</script></table>',
                     '<p>1</p><script>document.currentScript.insertAdjacentHTML("afterend", "<b>2</b>")</script><p>3</p>'):
            live, mac = Show(self.browser, page), Mac(self.browser, page)
            mac.ppt('show')
            self.assertEqual(json.loads(mac.run(kids)), json.loads(live.run(kids)))
            self.assertEqual(mac.run('(e=>e.offsetWidth+"x"+e.offsetHeight)(document.getElementById("container"))'), '1280x720')      # PowerPoint makes the block as high as this
            for code in ('""+window.home', 'document.title', '(e=>e&&getComputedStyle(e).color)(document.querySelector("h1"))'):
                self.assertEqual(mac.run(code), live.run(code))
            self.assertEqual(mac.run('[...document.scripts].filter(s=>/^__ihRun/.test(s.text)).length+document.querySelectorAll("[data-pphtml-at],[data-pphtml-body]").length'), 0)

    def test_the_background_is_as_large_as_the_page(self):
        """WebKit paints that of a scaled page only as wide as the window; a box behind the page has it too, in the place where a browser has it and also while it moves."""
        behind = ('JSON.stringify([document.body.shadowRoot,document.documentElement].flatMap(x=>x?[...x.children]:[]).filter(e=>getComputedStyle(e).zIndex<-9).map(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();'
                  'return[s.backgroundImage==="none"?s.backgroundColor:"picture",Math.round(r.width),Math.round(r.height)].join(" ")}).filter(x=>!x.startsWith("rgba(0, 0, 0, 0)")))')
        white, whole = 'rgb(255, 255, 255)', ' 1280 720'
        for css, want in (('body{background:#123}', [white + whole, 'rgb(17, 34, 51)' + whole]), ('html{background:#123}body{background:#fff;width:300px}', [white + whole, 'rgb(17, 34, 51)' + whole]),
                          ('body{background:rgba(0,0,255,.5)}', [white + whole, 'rgba(0, 0, 255, 0.5)' + whole]), ('p{color:red}', [white + whole]),
                          ('body{background:url(data:image/gif;base64,R0lGODlhAQABAAAAACw=)}', ['picture 1286 726', white + ' 1276 716', 'picture' + whole])):
            mac = self.mac(f'<style>{css}</style><p>x</p>')
            mac.ppt('show')
            self.assertEqual(json.loads(mac.run(behind)), want)
        self.assertIs(mac.run('document.body.shadowRoot===null'), True)         # with one WebKit builds the page anew for each element that comes into <body>
        mac = self.mac('<style>html{height:25%}body{margin:0;background:linear-gradient(red,blue)}body.on{transition:background-color .2s;background:#00f}</style><p>x</p>')
        mac.ppt('show')
        last = '(e=>[parseFloat(getComputedStyle(e).height),parseFloat(getComputedStyle(e).paddingBottom),getComputedStyle(e).backgroundColor]+"")([...document.querySelectorAll("html>pphtml-i")].filter(e=>getComputedStyle(e).zIndex<-9).pop())'
        self.assertEqual(mac.run(last), '180,540,rgba(0, 0, 0, 0)')             # the gradient begins again below the page
        mac.run('document.body.className="on"')
        mac.wait(last + '==="720,0,rgb(0, 0, 255)"')

    def test_what_a_block_cannot_do_is_said(self):
        """Loading itself again leaves it empty, and no window comes: neither that of alert or confirm nor one for a link. A note tells."""
        mac = self.mac('<button onclick="location.reload()">1</button><button onclick="alert(\'a &lt;b&gt;\\nc\')">2</button><a href="">3</a><button onclick="history.go(0)">4</button><a href="https://example.com/a">5</a>'
                       '<button onclick="window.open(\'https://example.com/b\')">6</button><p id="late"></p><a href="https://example.com/d" onclick="event.preventDefault()">8</a><script>late.innerHTML=\'<a href="https://example.com/c">7</a>\';window.first=1;window.note=()=>document.querySelector("[data-pphtml-tip]")?.textContent</script>')
        mac.ppt('show')
        mac.tab.run('f.focus()')
        again = 'PowerPoint for Mac 에서는 이 페이지를 다시 시작할 수 없습니다This page cannot start again in PowerPoint for Mac'
        for n, text in enumerate((again, 'a <b>\nc', again, again, 'https://example.com/a', 'https://example.com/b', 'https://example.com/c', '')):
            mac.run(f'note()&&(document.querySelector("[data-pphtml-tip]").firstChild.data="");document.querySelectorAll("button,a")[{n}].click()')
            time.sleep(.15)
            self.assertEqual(mac.run('[window.first,note()].join()'), '1,' + text)
        self.assertTrue(mac.run('confirm("sure?")'))

    def test_what_is_pressed_before_the_page_has_begun(self):
        """On a slow Mac a click waits until the page is written. A link that the browser follows would leave the block empty."""
        class Early(Mac):
            before = 'Object.defineProperty(window,"written",{configurable:true,set(value){Object.defineProperty(window,"written",{value});document.querySelectorAll("a,button").forEach(e=>e.click())}});'
        for body in ('<a href="b.html"><b>1</b></a>', '<form action="c.html"><button>2</button></form>'):
            mac = Early(self.browser, body)
            self.addCleanup(mac.tab.close)
            mac.ppt('show')
            self.assertEqual(mac.run('log.join()+location.search'), 'pptshow', body)

    def test_dialogs_sizes_and_the_wheel_belong_to_the_canvas(self):
        m = self.mac('<style>#g{box-sizing:border-box;padding:0;border:0;width:400px;height:200px}#g::backdrop{background:rgb(1,2,3)}p{height:400px;margin:0 0 20px}'
                     '@media (max-width:1000px){p{color:red}}@media (min-width:1200px){p{opacity:.5}}</style>' + '<p>x</p>' * 5 + '<dialog id="g"><button>ok</button></dialog>')
        m.ppt('show')
        self.assertRegex(m.run('document.documentElement.getAttribute("data-pphtml-scroll")'), '^on y')       # PowerPoint hands the wheel only to a box that scrolls
        self.assertEqual(m.run('(s=>s.color+s.opacity+matchMedia("(min-width:1200px)").matches)(getComputedStyle(document.querySelector("p")))'), 'rgb(0, 0, 0)0.5true')
        self.assertEqual(m.run('g.showModal();(b=>[b.left,b.top].map(Math.round)+getComputedStyle(document.querySelector("[data-pphtml-backdrop]")).backgroundColor+(document.elementFromPoint(10,10)===g))(g.getBoundingClientRect())'),
                         '440,260rgb(1, 2, 3)true')
        m.key('Escape')
        self.assertEqual(m.run('g.open+""+document.querySelector("[data-pphtml-backdrop]")'), 'falsenull')
        for _ in range(8):
            m.tab.call('Input.dispatchMouseEvent', {'type': 'mouseWheel', 'x': 500, 'y': 300, 'deltaX': 0, 'deltaY': 300})
        end = m.still()
        m.run('document.body.scrollTop=1e6')
        self.assertEqual(end, m.still())                                # to the very end, although the page is in quirks mode
        self.assertGreater(end, 1300)

    def test_places_in_a_chart_and_the_wheel_over_something_fixed(self):
        """WebKit leaves the scale of the page out of what getScreenCTM says of an <svg>, by which d3 and others know where in it the pointer is."""
        class Webkit(Mac):
            before = ('SVGGraphicsElement.prototype.getScreenCTM=function(){let o=this;while(o.ownerSVGElement)o=o.ownerSVGElement;'
                      'const m=this.getCTM(),r=box.call(o);m.e+=r.left;m.f+=r.top;return m};const box=Element.prototype.getBoundingClientRect;')
        for kind in Mac, Webkit:
            m = kind(self.browser, '<style>body{margin:0}section{height:900px}svg{position:fixed;left:200px;top:100px;width:400px;height:200px}</style><section></section><svg viewBox="0 0 100 50"><g transform="translate(20,10)"><rect id="r" width="50" height="30"/></g></svg>'
                     '<script>addEventListener("wheel",()=>{});r.onmousemove=e=>window.at=[r,r.ownerSVGElement].map(s=>{const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(s.getScreenCTM().inverse());return[p.x,p.y].map(Math.round)}).join()</script>')
            self.addCleanup(m.tab.close)
            m.tab.run('ppt.screen=[1024,768]')
            m.ppt('show')
            m.tab.call('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': 320, 'y': 160})      # 400, 200 in the page
            self.assertEqual(m.run('at'), '30,15,50,25')
            for _ in range(4):
                m.tab.call('Input.dispatchMouseEvent', {'type': 'mouseWheel', 'x': 320, 'y': 160, 'deltaX': 0, 'deltaY': 30})
            self.assertAlmostEqual(m.still(), 120 / 1.06, delta=2)               # PowerPoint zooms the block by 1.06 here: the page follows the fingers
        layer = '(e=>e&&getComputedStyle(e).willChange)(document.querySelector("html>b"))'
        self.assertEqual(m.run(layer), 'transform')                             # without one PowerPoint keeps the wheel for itself
        m = self.mac('<p>x</p><script>x=1</script>')
        m.ppt('show')
        self.assertIsNone(m.run(layer))

    def test_a_block_in_powerpoint_for_windows(self):
        """It loads a block as any other page and keeps every one running that it has drawn: one that is smaller than most of the
        screen (the editing view) waits, until it is used. A large page comes compressed there too."""
        doc = block.document('<!DOCTYPE html>\n' + page_prep.whole('<style>@keyframes a{to{margin-left:9px}}p{animation:a 1s infinite}</style><p>x</p><script>log=[];for(const e of["load","pptshow","ppthide"])addEventListener(e,()=>log.push(e))</script>'),
                             1280, 720, (0, 0, 960, 540), (960, 540), {'id': 'test', 'n': 1, 'total': 3}, ())

        def windows(width, height, most=5200000):
            tab = self.browser.tab(lambda *_: ('text/html; charset=utf-8', block.packed(doc, 720, most).encode()))
            self.addCleanup(tab.close)
            tab.call('Page.addScriptToEvaluateOnNewDocument', {'source': 'window.chrome={webview:{}};for(const[o,n,v]of[[window,"outerWidth",%d],[window,"outerHeight",%d],[screen,"width",2000],[screen,"height",1200]])Object.defineProperty(o,n,{get:()=>v})' % (width, height)})
            tab.open('https://block.resources.office.net/')
            return tab
        state = 'log.join()+" "+document.querySelector("p").getAnimations()[0].playState'
        edit, show, large = windows(1300, 730), windows(1990, 1120), windows(1990, 1120, 60000)
        time.sleep(1.2)
        self.assertEqual([edit.run(state), show.run(state), large.run(state)], ['load paused', 'load,pptshow running', 'load,pptshow running'])
        edit.run('dispatchEvent(new PointerEvent("pointerdown"))')
        time.sleep(.2)
        self.assertEqual(edit.run(state), 'load,pptshow running')

    def test_nothing_is_refused(self):
        page = page_prep.prepare(ROOT / 'assets' / 'templates' / 'kpi.html')
        m = self.mac(page.doc)
        m.ppt('show', 1.5)
        self.assertEqual(m.run('log.join()'), 'pptshow')
        self.assertEqual(m.run('getComputedStyle(document.querySelector(".ph-colbar")).backgroundColor'), 'rgb(47, 107, 255)')


def page(css, *body, head=''):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style>{head}</head><body>{"".join(body)}</body></html>'


def boxes(*names):
    return 'return' + json.dumps(names) + '.map(s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.left,r.top,r.width,r.height].map(Math.round)}).join(" ")'


def near(*names):
    """What is on top of everything may stand a pixel beside its place: a block is a little larger than its slide."""
    return boxes(*names).replace('Math.round', 'v=>Math.round(v/5)*5')


def moved(css, body, *names):
    """Where parts are before the first scroll, at 300 px and back at the top."""
    return page(css, body), [boxes(*names), 'scrollTo({top:300,behavior:"instant"})', boxes(*names) + '+" "+Math.round(scrollY)', 'scrollTo({top:0,behavior:"instant"})', boxes(*names)]


PARTS, LONG, Y = '<section>1</section><section>2</section><section>3</section>', '<div style="height:900px">x</div>', 'return Math.round(scrollY)'
DOT = 'data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'{}\' height=\'{}\'/%3E'


class AsInABrowser(unittest.TestCase):
    """A page does in both shows what it does in a browser. Of each: the page and what is asked of it one after another."""
    PAGES = {
        'sizes of the window in a style': (page(
            '/* it\'s 3vh */body{margin:0}#a{height:50VH;width:calc(100vw - 10px);background:url("data:image/svg+xml,%3Csvg viewBox=\'0 0 9vw 9\'%3E(%3C/svg%3E")}#b{height:20dvh;width:.5vmin}#c::after{content:"5vh"}.h-\\[60vh\\]{height:60vh}'
            '@media screen and (min-width:75em) and (max-width: 1280px){#b{color:red}}@media (400px<=width<=700px),(aspect-ratio:16/9){#c{color:red}}@media not all and (max-width:1000px){#a{color:red}}',
            '<div id="a"></div><div id="b"></div><div id="c"></div><div id="d" class="h-[60vh]"></div><svg id="e" width="50vw" height="50vh"></svg>',
            f'<picture><source media="(min-width:1200px)" srcset="{DOT.format(40, 30)}"><img id="f" src="{DOT.format(4, 3)}"></picture>', head='<style media="(max-width:1100px)">svg{opacity:.5}</style>'),
            [boxes('#a', '#b', '#c', '#d', '#e', '#f'), 'return[a,b,c,d,e].map(x=>getComputedStyle(x).color+getComputedStyle(x).opacity)+getComputedStyle(c,"::after").content+getComputedStyle(a).backgroundImage']),
        'sizes of the window that a script writes': (page('body{margin:0}', '<div id="a"></div><div id="b"></div><div id="c"></div><div id="d" class="full"></div><div id="e"></div><div id="f"></div><div id="g"></div>',
            '<script>a.style.height="50vh";b.style.setProperty("height","50vh");c.innerHTML="<p style=\'height:50vh\'></p>";const s=document.createElement("style"),t=document.createElement("style"),u=new CSSStyleSheet();'
            's.textContent=".full{height:50vh}@media (min-width:1200px){.full{width:50vw}}@media (width >= 75rem){#e{width:10vw;height:10vh}}@media (max-width:1100px){#e{width:1px}}";document.head.append(s,t);'
            't.sheet.insertRule("#f{height:25vh}");u.replaceSync("#g{height:25vh;width:25vw}");document.adoptedStyleSheets=[...document.adoptedStyleSheets,u]</script>'),
            [boxes('#a', '#b', '#c p', '#d', '#e', '#f', '#g'), 'return["(width >= 1100px)","(width < 1100px)","(800px <= width <= 1300px)","(min-width: 1281px)","(height > 719px)","(orientation:landscape)"].map(q=>+matchMedia(q).matches).join("")']),
        'a card in the middle that is taller than the slide': moved('html{background:#ccc}body{max-width:800px;margin:40px auto;padding:20px;background:#fff}', '<h1>t</h1>' + LONG, 'h1', 'body'),
        'a column in the middle': moved('body{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;padding:40px;box-sizing:border-box}p{width:500px;height:200px;margin:0}', '<p>1</p>' * 6, 'p', 'p:last-of-type'),
        'a narrow article with a band across': moved('body{max-width:800px;margin:0 auto;padding:40px 20px}.band{width:100vw;margin-left:calc(50% - 50vw);height:60px}', '<h1>t</h1><p>text</p><div class="band"></div>' + LONG, 'h1', 'p', '.band'),
        'a badge beside margins': moved('.badge{position:absolute;right:20px;top:20px;width:50px;height:50px}', '<h1>t</h1><p>text</p><div class="badge"></div>' + LONG, 'h1', 'p', '.badge'),
        'a grid with head and foot': moved('body{margin:0;display:grid;grid-template:auto 1fr auto/200px 1fr;min-height:100vh}header,footer{grid-column:1/3;height:60px}', f'<header>h</header><aside>a</aside><main>{LONG}</main><footer>f</footer>', 'header', 'aside', 'main', 'footer'),
        'a head that stays': moved('body{margin:0;display:flex;flex-direction:column;min-height:100vh}main{flex:1}header{position:sticky;top:0;height:60px}footer{height:80px}', f'<header>h</header><main>{LONG}</main><footer>f</footer>', 'header', 'main', 'footer'),
        'a head that stays in a body with a padding': moved('body{margin:0;padding:40px;border-top:5px solid}header{position:sticky;top:0;height:60px}', f'<header>h</header>{LONG}', 'header', 'div'),
        'a foot at the end of the whole page': moved('html{position:relative;min-height:100%}body{margin:0 0 80px}footer{position:absolute;left:0;right:0;bottom:0;height:80px}', f'<h1>t</h1>{LONG}<footer>f</footer>', 'h1', 'footer'),
        'a bar at the lower edge': moved('body{margin:0;padding:10px 20px 30px}nav{position:sticky;bottom:0;height:50px}', f'<h1>t</h1>{LONG}<nav>n</nav>', 'h1', 'nav'),
        'a wide body with parts in the middle and at the right': (page('body{box-sizing:border-box;margin:0;width:1800px;height:100vh;padding:20px}p{width:300px;margin:0 auto}#b{margin-right:0}', '<p>a</p><p id="b">b</p>'),
            [boxes('p', '#b'), 'scrollTo({left:1e6,behavior:"instant"})', boxes('p', '#b') + '+scrollX']),
        'a page of floating cards': (page('body{margin:0;padding:20px}i{float:left;width:260px;height:240px;margin:0 20px 20px 0}', '<i>1</i>' * 14), ['scrollTo({top:1e6,behavior:"instant"})', Y]),
        'a page that is short again': (page('body{margin:0}main{min-height:100vh;display:grid;place-content:center}#a{width:300px;height:900px}.s #a{height:100px}', '<main><div id="a">x</div></main>'),
            ['scrollTo({top:100,behavior:"instant"})', boxes('#a'), 'document.body.className="s"', '', '', boxes('#a') + '+scrollY+document.documentElement.scrollHeight']),
        'elements of its own with a box in them': (page('', '<p>1</p><x-a>2</x-a><x-a><b>3</b></x-a><p id="b">4</p><x-b><div>5</div></x-b><p id="c">6</p><script>for(const[k,t]of[["x-a","<div style=\'padding:9px\'>x <slot></slot></div>"],'
            '["x-b","<slot></slot>"]])customElements.define(k,class extends HTMLElement{constructor(){super();this.attachShadow({mode:"open"}).innerHTML=t}})</script>'), [boxes('p', '#b', '#c')]),
        'places in a body with margins': moved('body{position:relative;margin:30px 20px}i{position:absolute;width:10%;height:9%}#a{left:0;top:50%}#b{right:0;bottom:0}', f'<h1>t</h1><i id="a"></i><i id="b"></i>{LONG}<p>text</p>', 'h1', '#a', '#b', 'p'),
        'a body with margins that is measured again': (page('body{position:relative;margin:30px;min-height:900px}', '<p>text</p>'), ['', '', '', 'scrollTo({top:1e6,behavior:"instant"})', '', 'return Math.round(scrollY)']),
        'places on a sheet of paper': moved('html{background:#345}body{margin:40px;background:#fff}i{position:absolute;right:10%;top:20%;width:10%;height:50px}', f'<h1>t</h1><i></i>{LONG}', 'h1', 'i', 'div'),
        'parts that all stand by themselves': moved('body{margin:0}div{position:absolute;left:0;width:200px;height:100px}', '<div style="top:0">a</div><div id="z" style="top:1500px">b</div>', 'div', '#z'),
        'screens side by side in a wide body': (page('html{overflow-y:hidden}body{margin:0;display:flex;width:400vw}section{width:100vw;height:100vh}', '<section>1</section><section id="b">2</section>' * 2), [boxes('section', '#b'), 'scrollTo({left:1280,behavior:"instant"})', boxes('section', '#b') + '+scrollX']),
        'places in a wide body': (page('body{margin:0;position:relative;width:400vw;height:100vh}i{position:absolute;left:25%;width:25%;height:100%}#b{left:auto;right:20px;width:90px}', '<i></i><i id="b"></i>'), [boxes('i', '#b'), 'scrollTo({left:1280,behavior:"instant"})', boxes('i', '#b') + '+scrollX']),
        **{'parts of a body that is ' + css: (page('body{margin:0;gap:20px;display:' + css + '}i{flex:0 0 380px;min-height:40px}', '<i>1</i><i id="b">2</i><i>3</i><i id="d">4</i>' * 3), [boxes('i', '#b', '#d'), 'scrollTo({top:400,behavior:"instant"})', boxes('i', '#b', '#d') + '+scrollY'])
           for css in ('flex;flex-flow:column wrap;align-content:center;height:150vh', 'flex;flex-direction:column-reverse;min-height:150vh', 'flex;flex-wrap:wrap;align-items:end;min-height:150vh}#b{order:3', 'flex;flex-wrap:wrap}i{height:260px', 'flex;flex-wrap:wrap;align-content:space-between;min-height:150vh', 'flex;align-items:end;min-height:150vh', 'grid;align-content:space-between;min-height:150vh', 'grid;align-items:end;min-height:150vh', 'grid;place-items:center;height:100vh')},
        'places in a body that a margin has moved down': (page('body{margin:0;position:relative}#a{position:absolute;top:50px;width:30px;height:10%}#b{height:1500px}', '<h1>1</h1><i id="a"></i><div id="b"></div>'), [boxes('#a', '#b')]),
        'what a script measures of a page that scrolls': (page('body{margin:0}section{height:720px}', PARTS), ['scrollTo({top:300,behavior:"instant"})', 'const b=document.body,h=document.documentElement;return[innerHeight+scrollY>=b.offsetHeight,'
            'b.offsetHeight,b.scrollHeight,h.offsetHeight,h.scrollHeight,b.clientHeight,h.clientHeight,document.scrollingElement===h].join()+[b,h].map(e=>e.getBoundingClientRect()).map(r=>[r.left,r.top,r.width,r.height])']),
        'what a script measures before the slide comes up': (page('#a{position:fixed;inset:0}#b{position:absolute;width:50%;height:100%}',
            '<i id="a"></i><i id="b"></i><script>window.n=[a,b].map(e=>[e.offsetWidth,e.getBoundingClientRect().height])+" "+[innerWidth,innerHeight]</script>'), ['return n']),
        **{'a page with a height of its own, ' + css: (page('body{margin:0;position:relative}#z{position:absolute;bottom:0;left:0;width:90px;height:60px}' + css, '<div>x</div><b id="z"></b>'), [boxes('#z'), 'scrollTo({top:1e6,behavior:"instant"})', boxes('#z') + '+Math.round(scrollY)'])
           for css in ('body{height:3000px}', 'body{min-height:300vh}', 'html{height:3000px}')},
        'what reaches to the end of a page': (page('body{margin:0;position:relative}section{height:720px}#a{position:absolute;top:0;bottom:0;left:50%;width:3px}#b{position:absolute;bottom:20px;height:10%;left:0;width:9px}body::before{content:"";position:absolute;inset:0}',
            PARTS, '<i id="a"></i><i id="b"></i>'), [boxes('#a', '#b'), 'scrollTo({top:300,behavior:"instant"});document.querySelector("section").remove()', '', '', boxes('#a', '#b') + '+scrollY+getComputedStyle(document.body,"::before").height']),
        'heights in per cent in a body without one': (page('body{margin:0}img,svg{display:block}#a,#c{height:50%}#b{min-height:50%}', f'<div id="a"><p>1</p></div><div id="b">2</div><img id="c" src="{DOT.format(40, 30)}"><svg id="d" viewBox="0 0 300 10" width="100%" height="100%"></svg>'), [boxes('#a', '#b', '#c', '#d')]),
        'dialogs in all places': (page('dialog{box-sizing:border-box;width:400px;height:200px}header{position:relative;z-index:1;height:50px}#m{transform:translate(0)}main{position:relative;z-index:2;height:600px}',
            '<header><div id="m"><dialog id="a">1</dialog></div></header><main>x</main><div id="h"><template shadowrootmode="open"><style>dialog{box-sizing:border-box;width:50vw;height:10vh}</style><dialog>2</dialog></template></div>'),
            ['a.showModal()', boxes('#a') + '+(document.elementFromPoint(640,360)===a)', 'a.close()', 'const d=h.shadowRoot.querySelector("dialog");d.showModal();const r=d.getBoundingClientRect();return[r.left,r.top,r.width,r.height]+""+(document.elementFromPoint(640,360)===h)']),
        'a dialog in a part that is just coming': (page('@keyframes c{from{transform:translateY(90px)}}main{animation:c 99s}dialog{box-sizing:border-box;width:400px;height:200px}', '<main><p>x</p><dialog id="a">1</dialog></main>'),
            ['a.showModal()', near('#a') + '+(document.elementFromPoint(640,360)===a)', 'a.close();return a.open']),
        'popovers in all places': (page('[popover]{margin:0;inset:auto;box-sizing:border-box;width:200px;height:100px;border:0;padding:0}button{position:absolute;box-sizing:border-box;width:100px;height:40px}#a{margin:auto;inset:0}#b{right:20px;bottom:20px}#c{left:400px;top:200px}'
            '#d{position-anchor:--x;top:anchor(bottom);left:anchor(left)}#e{position-area:top}#f{top:10%;left:20px;height:60%}#g{top:anchor(--z bottom);left:anchor(--z left);position-try-fallbacks:flip-block}#h{position-anchor:--z;position-area:bottom right}div{transform:translateY(-5px);overflow:hidden;width:90px;height:90px}', '<button id="x" style="left:900px;top:100px;anchor-name:--x">x</button><button id="y" popovertarget="e" style="left:100px;top:600px">y</button><button id="z" style="left:400px;top:640px;anchor-name:--z">z</button>',
            '<div><i popover="manual" id="c"></i></div>', *(f'<i popover="manual" id="{k}"></i>' for k in 'abdefgh')),
            ['for(const p of[a,b,c,d,f,g,h])p.showPopover();y.click()', near('#a', '#b', '#c', '#d', '#e', '#f', '#g', '#h') + '+[a,b,c,d,e,f,g,h].map(p=>{const r=p.getBoundingClientRect();return document.elementFromPoint(r.left+50,r.top+50)===p})']),
        'whole numbers': (page('body{margin:33.3px}section{height:720px}', PARTS), ['return document.documentElement.scrollHeight']),
        'the window as other functions say it': (page('body{margin:0}#a{position:absolute;left:0;top:300px;width:50vw;height:100px}', '<div id="a"></div><script>new IntersectionObserver(([r])=>{window.n=[r.boundingClientRect,r.intersectionRect].map(r=>[r.x,r.y,r.width,r.height])}).observe(a)</script>'),
            ['a.animate([{width:"10vw"},{width:"25vw"}],{duration:1,fill:"forwards"});const v=visualViewport;return[v.width,v.height,v.pageTop]+" "+n', boxes('#a')]),
        'a page that is locked for a while': (page('body{margin:0}section{height:720px}.lock{overflow:hidden}', PARTS), ['scrollTo({top:500,behavior:"instant"})', Y, 'document.body.classList.add("lock")', 'scrollTo({top:600,behavior:"instant"})', Y,
            'document.body.classList.remove("lock")', Y, 'document.body.style.overflow="hidden"', Y, 'document.body.style.overflow=""', 'scrollTo({top:1e6,behavior:"instant"})', Y]),
        'a class that comes with the scroll': (page('body{margin:0}section{height:720px}.s section{opacity:.9}', PARTS, '<script>addEventListener("scroll",()=>document.body.classList.toggle("s",scrollY>50))</script>'), ['scrollTo({top:900,behavior:"smooth"})', '', '', '', Y]),
        'an animation that goes with the scroll': (page('body{margin:0}section{height:720px}@keyframes g{from{transform:scaleX(0)}}i{position:fixed;left:0;top:0;width:1000px;height:4px;transform-origin:0 0;animation:g linear;animation-timeline:scroll(root)}#n{animation-timeline:scroll()}', '<i></i><i id="n"></i>', PARTS),
            [boxes('i', '#n'), 'scrollTo({top:720,behavior:"instant"})', '', boxes('i', '#n')]),
        'pictures that fade in, the last moments of loading': (page('img{opacity:0}.in{opacity:1}', f'<img id="i" src="{DOT.format(4, 3)}"><script>window.n=[];i.addEventListener("load",()=>i.classList.add("in"));document.addEventListener("readystatechange",()=>n.push(document.readyState));'
            'for(const[o,e]of[[document,"DOMContentLoaded"],[window,"load"]])o.addEventListener(e,()=>n.push(e))</script>'), ['return i.className+n']),
        'document.write': (page('', '<p>© <script>document.write(2026)</script> we</p><script>document.write("<table>");for(let i=0;i<3;i++)document.write("<tr><td>"+i+"</td></tr>");document.write("</table>")</script><p>after</p>'),
            ['return[...document.body.children].filter(e=>e.nodeName!=="SCRIPT").map(e=>e.innerText.trim().replace(/\\s+/g," ")).join("|")']),
        'the last element and the first style sheet of a page': (page('p{color:#000}body>*:last-child{color:red}', '<p>a</p><p id="z">b</p><script>document.styleSheets[0].insertRule("#z{margin:9px}",0);document.currentScript.remove()</script>'),
            ['return getComputedStyle(z).color+getComputedStyle(z).margin+document.styleSheets.length']),
        'a tip on something without a text of its own': (page('[data-tip]{position:relative;display:inline-block}[data-tip]:focus::before{content:attr(data-tip);position:absolute;top:30px;left:0;padding:8px 12px}', '<button data-tip="Home" id="a"><b>x</b></button>'),
            ['a.focus()', 'const s=getComputedStyle(a,"::before");return[s.content,s.position,s.paddingLeft].join()']),
        'names that PowerPoint has itself': (page('#editor{position:absolute;left:10px;top:10px;width:300px;height:200px;border:9px solid red}', '<div id="editor">e</div><div id="container">c</div><div id="root">r</div><script>container.textContent="new";root.dataset.x=1;editor.style.color="red"</script>'),
            ['return[container.textContent,root.dataset.x,editor.style.color]+[...document.querySelectorAll("#editor")].filter(e=>getComputedStyle(e).visibility==="visible"&&e.offsetWidth>100).length']),
        'what is there for a page without scripts': (page('p{color:#000}', '<noscript><style>p{color:red}</style><p>no</p></noscript><p>b</p>'), ['return[...document.querySelectorAll("p")].map(p=>getComputedStyle(p).color).join()']),
        'a margin that a later style takes away': (page('', '<h1 id="a">A</h1><script>const s=document.createElement("style");s.textContent="h1{margin:0}";document.head.append(s)</script>'), [boxes('h1')]),
        'boxes in inline elements, and what becomes a box later': (page('.box{display:block;padding:9px}small{font-size:9px}#e{height:20px}', '<p>x</p><a href="#"><div class="box" id="a">a</div></a><div><small><b><p id="b">b</p></b></small></div><pre><code id="c">c</code></pre>'
            '<div><canvas id="d" width="40" height="30"></canvas></div><div><small hidden>s</small></div><div id="e"></div><p id="z">z</p><script>addEventListener("load",()=>{c.className="box";d.style.display="block"})</script>'),
            [boxes('#a', '#b', '#c', '#d', '#z') + '+document.compatMode', 'c.className="";d.style.display="";document.querySelector("small[hidden]").style.display="inline"', '', boxes('#c', '#d', '#z'),
             'const i=document.createElement("i");e.append(i);i.className="x";i.remove();e.style.height="auto";e.innerHTML="<small>s</small>"', '', boxes('#e', '#z')]),
        'the signs of a list': (page('ul,ol{margin:0 0 9px;width:300px;font:20px/1.5 sans-serif}.in{list-style-position:inside}.own li::marker{content:"→ ";color:red}.big li::marker{font-size:40px}.f li{display:flex}p{margin:0;padding:0 5px}',
            *(f'<{tag} class="{css}" style="list-style-type:{kind}"><li>one<li><b>two</b> more<li><p>three</p></{tag.split()[0]}>' for tag, css, kind in (('ul', '', 'disc'), ('ul', 'in', 'circle'), ('ol', 'in', 'decimal'), ('ol start="9"', '', 'lower-alpha'),
                ('ul', 'in own', 'disc'), ('ul', 'big', 'square'), ('ul', 'f', 'disc'), ('ul', 'in', 'none'), ('ul', 'in', "'– '"))), '<details class="in"><summary>s</summary>x</details>'),
            ['const r=document.createRange(),n=v=>Math.round(v);window.look=()=>[...document.querySelectorAll("li,summary")].map(e=>{const w=document.createTreeWalker(e,4);r.selectNodeContents(w.nextNode());return[e,r].map(x=>x.getBoundingClientRect()).map(b=>[b.left,b.top,b.right,b.bottom].map(n))}).join(" ")',
             'return look()', 'document.querySelectorAll("ul,ol").forEach(e=>e.classList.toggle("in"))', 'return look()']),
        'a drawing with lengths of its letters': (page('body{margin:0;font:20px sans-serif;letter-spacing:.1em}svg{display:block;font-size:10px}rect{transform:translate(30px,5px)}', '<svg width="300" height="200"><text x="2em" y="40" id="a">a<tspan id="b" x="20" dy="1.5em">b</tspan></text><rect id="c" x="1em" y="50" width="5em" height="20"/></svg>'),
            [boxes('#a', '#b', '#c') + '+a.getAttribute("x")+b.getAttribute("dy")+getComputedStyle(a).letterSpacing', 'b.setAttribute("dy","3em")', boxes('#b') + '+b.getAttribute("dy")']),
        # as far as it is black it keeps the line beside it away
        'a gradient in pixels': (page('i{float:left;width:100px;height:12px;shape-image-threshold:.5}b{display:inline-block;width:1px;height:12px}#a{background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' data-a=\'linear-gradient(red 9px,blue)\'/%3E")}', '<div id="a">a</div>', *(
            f'<div><i style="shape-outside:{g}"></i>x<b></b>x</div>' for g in ('linear-gradient(90deg,#000 20px,#0000 20px)', 'linear-gradient(90deg,#000 calc(20px + 1vw),#0000 0)', 'radial-gradient(circle 60px at 0 50%,#000 99.9%,#0000 0)', 'radial-gradient(70px circle at 0 0,#000 99.9%,#0000 0)',
                'radial-gradient(30px at 20px 50%,#000 99.9%,#0000 0)', 'radial-gradient(80px 400px at 0 50%,#000 99.9%,#0000 0)', 'radial-gradient(circle clamp(9px,50vw,50px) at 0 50%,#000 99.9%,#0000 0)', 'radial-gradient(circle at 0 50%,#000 40px,#0000 0)', 'conic-gradient(from 180deg at 90px 50%,#000 50%,#0000 0)',
                'repeating-linear-gradient(90deg,#000 0 55px,#0000 55px 200px)'))), ['return[...document.querySelectorAll("b")].map(b=>Math.round(b.getBoundingClientRect().left))+getComputedStyle(a).backgroundImage']),
        'a gradient that goes with the zoom of PowerPoint': (page('i{float:left;width:100px;height:12px;shape-image-threshold:.5}', '<script>CSS.supports=()=>true;'
            'for(const g of["linear-gradient(90deg,#000 20px,#0000 20px)","linear-gradient(90deg,#000 calc(20px + 1vw),#0000 0)","radial-gradient(circle at 20px 50%,#000 50%,#0000 0)","radial-gradient(circle clamp(9px,50vw,50px) at 0 50%,#000 99.9%,#0000 0)","radial-gradient(circle at 0 50%,#000 40px,#0000 0)",'
            '"conic-gradient(from 180deg at 90px 50%,#000 50%,#0000 0)"]){const d=document.createElement("div");d.innerHTML="<i></i>x<b>y</b>";document.body.append(d);d.firstChild.style.shapeOutside=g}</script>'), ['return[...document.querySelectorAll("b")].map(b=>Math.round(b.getBoundingClientRect().left)).join()']),
        'what WebKit knows in parts or by another name': (page('', '<p id="a">a</p><p id="b">b</p><p id="c">c</p><p id="d">d</p><p id="e" style="text-decoration:underline">e</p><details open><summary>s</summary></details><script>CSS.supports=()=>false;'
            'document.head.append(Object.assign(document.createElement("style"),{textContent:":root{--c:red;--w:3px}#a{text-decoration:underline 4px #e11;user-select:none}#b{text-decoration:var(--c) dotted overline line-through var(--w)!important}#c{text-decoration:underline rgb(1 2 3 / 50%) wavy calc(1px + .1em);-webkit-box-decoration-break:clone}'
            'details:open{color:rgb(4,5,6)}"}));d.style.textDecoration="overline 5px blue";d.style.userSelect="all"</script>'),
            ['return[a,b,c,d,e].map(e=>getComputedStyle(e)).map(s=>[s.textDecorationLine,s.textDecorationStyle,s.textDecorationColor,s.textDecorationThickness,s.userSelect]).join(" ")+getComputedStyle(document.querySelector("details")).color+d.style.userSelect']),
        **{f'a margin that goes through the body, or does not ({html or "body"} hides)': (page(f'{html}body{{margin:0;position:relative;overflow:hidden;background:#eee}}h1{{margin:40px 0}}i{{position:absolute;left:0;top:0;width:9px;height:9px}}', '<h1>t</h1><i></i>'),
            [boxes('body', 'h1', 'i'), 'document.body.style.overflow="clip"', '', boxes('body', 'h1', 'i')]) for html in ('', 'html,')},
        **{'a page that begins at the right, ' + css: (page(css + 'body{margin:0}#a{width:300px;height:200px}i{display:none!important;width:9px!important}', '<div id="a">a</div>'), [boxes('#a')])
           for css in ('html{direction:rtl}', 'body{direction:rtl}', 'html{writing-mode:vertical-rl}')},
        'a page that is turned round': (page('body{margin:0}#a{width:300px;height:200px}', '<div id="a">a</div>'), [boxes('#a'), 'document.documentElement.dir="rtl"', '', boxes('#a')]),
        'the roots of parts': (page('', '<div id="a"><template shadowrootmode="open"><style>p{color:red;width:50vw}</style><p>1</p><slot></slot></template><b>2</b></div>'), ['return[a.shadowRoot&&(s=>s.color+s.width)(getComputedStyle(a.shadowRoot.querySelector("p"))),a.innerText.trim(),a.children.length].join()']),
    }

    def test_every_page(self):
        browser = Browser()
        self.addCleanup(browser.close)

        def plain(body):
            tab = browser.tab(lambda url, _: ('text/html; charset=utf-8', body.encode()) if url == ORIGIN else None)
            tab.size(1280, 720, 1)
            tab.open()
            place = Driven()
            place.tab = tab
            tab.run('new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')      # what goes with the scroll begins with the second picture
            return place

        def asked(job):
            (name, (body, steps)), kind = job
            place, said = {'browser': plain, 'Windows': lambda b: Show(browser, b), 'Mac': lambda b: Mac(browser, b), 'large on a Mac': lambda b: LargeMac(browser, b)}[kind](body), []
            if 'Mac' in kind:
                place.ppt('show')
            for code in steps:
                said.append(place.run(f'(()=>{{{code}}})()'))
                time.sleep(.25)
            place.tab.close()
            return name, kind, said
        with ThreadPoolExecutor(6) as pool:
            done = list(pool.map(asked, [(item, kind) for item in self.PAGES.items() for kind in ('browser', 'Windows', 'Mac', 'large on a Mac')]))
        want = {name: said for name, kind, said in done if kind == 'browser'}
        self.assertIsNone(block.packed(''.join(map(str, range(9999))), 720, 999))        # still too much
        for name, kind, said in done:
            with self.subTest(name, show=kind):
                self.assertEqual(said, want[name])


class Browsers(unittest.TestCase):
    def test_the_time_of_a_page_begins_with_its_slide(self):
        """What a script starts, by a timer, a picture, its own clock, the Web Animations, a class with a transition, or when it is seen: however
        long the page has waited, all of that is seen from its beginning. What gets the page ready has run by then."""
        page = '''<style>b,i{opacity:0}b,q{transition:opacity .3s}.on b{opacity:1}@keyframes c{to{opacity:1}}i{animation:c .3s both}em{transition:opacity .6s}</style><b>b</b><i>i</i><u>u</u><s>s</s><q>q</q><em>e</em><p></p>
<svg><rect width="9" height="9"><animate attributeName="x" to="90" dur=".3s" fill="freeze"/></rect></svg><div _echarts_instance_="1"></div><script>
const {now}=Date,gsap=now(),at={},t0=performance.now(),note=k=>at[k]??=window.seen?"after":"before",one=s=>document.querySelector(s);let n=0;window.told=()=>JSON.stringify(at);
at.sees=[document.hidden,document.visibilityState]+"";note("w"+document.body.offsetWidth*0);one("q").style.opacity=one("em").style.opacity=.5;one("em").ontransitionend=()=>note("slow transition");setTimeout(()=>note("short timer"),5);setTimeout(()=>note("long timer"),120);clearTimeout(""+setTimeout(()=>note("taken back"),60));
const own=one("p").attachShadow({mode:"open"});own.innerHTML="<style>@keyframes c{to{opacity:1}}i{animation:c .3s both}b{transition:opacity .6s}</style><i>i</i><b>b</b><u>u</u>";const [ri,rb,ru]=["i","b","u"].map(n=>own.querySelector(n));rb.offsetWidth;rb.style.opacity=.5;
ri.onanimationend=()=>note("css animation in a root");rb.ontransitionend=()=>note("transition in a root");ru.animate([{opacity:0},{opacity:1}],300).onfinish=()=>note("animation in a root");
at.goes=1;document.addEventListener("visibilitychange",()=>{document.hidden||at.goes++});
const id=setInterval(()=>{note("interval");if(++n>3){clearInterval(id);note("interval ends")}},20);
requestAnimationFrame(()=>{note("first picture");requestAnimationFrame(t=>{note("second picture");at.clock=[t,performance.now(),document.timeline.currentTime,new Event("x").timeStamp].every(t=>Math.abs(t-t0)<90)&&Math.max(now()-gsap,Date.now()-jQuery.timers[0].anim.startTime)<90})});
one("u").animate([{opacity:0},{opacity:1}],300).onfinish=()=>note("animation");one("i").onanimationend=()=>note("css animation");one("b").ontransitionend=()=>note("transition");
const timed=one("s").animate([{opacity:0},{opacity:1}],300),line=new MessageChannel,day=Date.now();timed.startTime=performance.now();timed.onfinish=()=>note("animation by the clock");one("animate").addEventListener("endEvent",()=>one("svg").getCurrentTime()>.2&&note("drawing"));
new Function("f","setTimeout(f,120)")(()=>note("code of a text"));addEventListener("resize",e=>note(e.isTrusted?"window":"resize"));setTimeout(()=>dispatchEvent(new Event("resize")),120);
line.port1.onmessage=()=>Date.now()-day<200?line.port2.postMessage(0):requestAnimationFrame(()=>requestAnimationFrame(()=>note("late picture")));line.port2.postMessage(0);
const c=document.createElement("canvas").transferControlToOffscreen(),w=new Worker(URL.createObjectURL(new Blob(["onmessage=e=>e.data?postMessage('has the canvas'):requestAnimationFrame(()=>requestAnimationFrame(()=>postMessage('draws')))"])));
w.onmessage=e=>note("worker "+e.data);w.postMessage(c,[c]);w.postMessage(0);window.Highcharts={Fx:class{startTime=+new Date;step(){if(window.seen)at.fx??=Date.now()-this.startTime<90;requestAnimationFrame(()=>this.step())}}};new Highcharts.Fx().step();
window.jQuery={timers:[{anim:{startTime:Date.now()}}]};window.echarts={getInstanceByDom:()=>({getZr:()=>({animation:{pause:()=>note("chart stands"),resume:()=>note("chart goes")}})})};
addEventListener("load",()=>{note("load");at.places=["q","em"].map(s=>(+getComputedStyle(one(s)).opacity).toFixed(1)).join();document.body.className="on"});new IntersectionObserver(l=>l.some(e=>e.isIntersecting)&&note("seen")).observe(one("b"));while(performance.now()-t0<3);</script>'''
        want = {**dict.fromkeys(('w0', 'load', 'short timer', 'first picture', 'chart stands', 'worker has the canvas'), 'before'), 'clock': True, 'fx': True, 'goes': 1, 'sees': 'false,visible', 'places': '0.5,1.0', **dict.fromkeys(('worker draws', 'second picture', 'late picture', 'seen', 'long timer', 'interval', 'interval ends', 'code of a text', 'resize',
                'animation', 'animation by the clock', 'css animation', 'transition', 'slow transition', *(f'{k} in a root' for k in ('css animation', 'transition', 'animation')), 'drawing', 'chart goes'), 'after')}
        with Browser() as browser:
            windows, web = Show(browser, page, shown=False), Web(browser, {'1.html': '<p>x</p>', '2.html': page, '3.html': '<p>y</p>'})
            inside = '[...document.querySelectorAll("iframe")].map(f=>f.contentWindow).find(w=>w.told)'
            web.wait(inside)
            web.inside = inside
            macs = [kind(browser, page_prep.file_table({}, True) + page) for kind in (Mac, OlderMac, LargeMac)]
            macs[0].ppt('edit')
            time.sleep(1)
            for m, show in *((m, lambda m=m: m.ppt('show')) for m in macs), (windows, lambda: windows.run('hear("show")')), (web, lambda: web.key('ArrowRight')):
                self.assertEqual({k for k, v in json.loads(m.run('told()')).items() if v == 'before'}, {k for k, v in want.items() if v == 'before'}, type(m).__name__)
                m.run('seen=1')
                show()
            time.sleep(1.2)
            for m in *macs, windows, web:
                self.assertEqual(json.loads(m.run('told()')), want, type(m).__name__)

    def test_one_slide_of_a_whole_deck(self):
        """A file that holds a whole deck is a page for each of its slides (Page.split). While it waits it is the slide before its own; then it turns as
        its author made it, also one that loads slowly, answers a key some messages later and takes none while something moves. The keys are the show's,
        and so is what leads to another of its slides."""
        turned = '''<style>body{margin:0}section{height:720px;display:none;opacity:0;transition:opacity .3s}.on{display:block}.in{opacity:1}button{position:fixed;left:600px;top:0}</style><section id="a">1</section><section id="b">2</section>
<section id="c">3<button style="top:200px" onclick="event.preventDefault();this.nextElementSibling.hidden=false">Preview</button><i hidden>i</i></section><button>\u203a</button><script>let at=0,busy=true;window.low=1;const {port1,port2}=new MessageChannel(),all=document.querySelectorAll("section"),come=()=>{const e=all[at];e.className="on";setTimeout(()=>{e.className="on in"},20);e.ontransitionend=()=>{busy=false}};
come();port1.onmessage=()=>{all[at++].className="";come()};onkeydown=e=>{if(e.key==="ArrowRight"&&!busy&&all[at+1]){busy=true;port2.postMessage(0)}};onload=()=>{for(const t=Date.now();Date.now()-t<500;);};addEventListener("pptshow",function f(){if(c.offsetWidth)low=Math.min(low,getComputedStyle(c).opacity);requestAnimationFrame(f)})</script>'''
        row = ('<style>html{overflow-x:hidden}body{margin:0}section{height:720px;translate:0 60px;transition:translate .3s}.in{translate:0}a{position:fixed;left:600px;top:0;z-index:1}</style><a href="#c">3</a><section id="a">1</section><section id="b">2</section><section id="c">3</section>'
               '<script>window.low=0;const io=new IntersectionObserver(l=>l.forEach(e=>e.target.classList.toggle("in",e.isIntersecting)));document.querySelectorAll("section").forEach(e=>io.observe(e))</script>')
        look = '[...document.querySelectorAll("section")].filter(e=>e.checkVisibility({visibilityProperty:true})&&Math.abs(e.getBoundingClientRect().top)<2).map(e=>e.id+getComputedStyle(e).opacity).join()'
        tip = 'document.querySelector("[data-pphtml-tip]")?.textContent.includes("Space")'
        with Browser() as browser:
            for kind in Show, Mac:
                for body, step, own, told in (turned, {'key': 'ArrowRight', 'at': 2, 'click': 1}, 'c1', [['next'], ['next']]), (row, {'part': 1}, 'b1', [[], ['goto2']]):
                    s = kind(browser, body, step=step, **{'shown': False} if kind is Show else {})
                    if 'at' in step:
                        s.wait(look + '==="b1"')
                    s.run('hear("show")') if kind is Show else s.ppt('show')
                    s.wait(f'{look}==="{own}"&&low<.5')
                    if 'at' in step:
                        s.click(605, 209)
                        self.assertEqual(s.run('document.querySelector("i").hidden'), False)
                    s.click(300, 500)
                    if kind is Show:
                        self.assertEqual([s.said(), s.click(605, 9) or s.said(), s.run('c.scrollIntoView()') or s.said(), s.key('Space')], [*told, told[1] if 'part' in step else [], ['key32']])
                    else:
                        self.assertEqual([bool(s.run(tip)), s.key('Space')], [bool(told[0]), ['key32']])
                        s.click(605, 9)
                        s.wait(tip)
                    self.assertEqual(s.run(look), own)
                    if kind is Mac:                                 # and in the next show it comes in once more
                        s.ppt('edit', .6)
                        s.run(f'window.seen=[];(function f(){{if(!{s.covered})seen.push({look});requestAnimationFrame(f)}})()')
                        s.ppt('show')
                        s.wait(f'{look}==="{own}"&&seen.some(x=>x!=="{own}")')

    def test_the_web_version(self):
        browser = Browser()
        self.addCleanup(browser.close)
        mark = '<script>window.on=false;addEventListener("pptshow",()=>{on=true});addEventListener("ppthide",()=>{on=false});window.n=%d</script>'
        own = '<script>history.pushState(null,"","?tab=2");const parent=1;</script>'
        w = Web(browser, {'1.html': '<title>one</title><h1>fits</h1><a href="10.html">last</a>' + mark % 1 + own, '2.html': TALL + mark % 2 + own, '10.html': '<title>ten</title><h1>last</h1>' + mark % 3})
        self.assertEqual([w.bad, [t for t in w.told if 'error' in t]], [0, []])
        w.at(1)
        w.wait('[...document.querySelectorAll("iframe")].some(f=>f.contentWindow.n===2&&f.contentDocument.body.hasAttribute("data-ih-ready"))')       # the next one is there already
        self.assertFalse(w.run('[...document.querySelectorAll("iframe")].find(f=>f.contentWindow.n===2).contentWindow.on'))
        w.run('addEventListener("keydown",()=>window.t0=performance.now(),true);[...document.querySelectorAll("iframe")].forEach(f=>f.contentWindow.addEventListener("keydown",()=>window.t0=performance.now(),true));'
              'new MutationObserver(()=>{if([...document.querySelectorAll("iframe")].some(f=>f.style.visibility==="visible"&&f.contentWindow.n===2))window.t1=window.t1||performance.now()}).observe(stage,{subtree:true,attributes:true})')
        w.key('Space')
        w.at(2)
        self.assertLess(w.run('t1-t0'), 120)
        inside = '[...document.querySelectorAll("iframe")].find(f=>f.contentWindow.n===2).contentWindow.scrollY'
        for place in (630, 1260, 1440):                                 # Space goes through the page that scrolls ...
            w.key('Space')
            self.assertEqual(w.still(inside), place)
        w.key('Space')                                                  # ... and then on
        w.at(3)
        w.key('Space')
        time.sleep(.2)
        self.assertEqual(w.run('count.textContent'), '3 / 3')
        w.key('ArrowLeft')
        w.at(2)
        w.key('Home')
        w.key('ArrowLeft')
        w.at(1)
        w.run('[...document.querySelectorAll("iframe")].find(f=>f.contentWindow.n===1).contentDocument.querySelector("a").click()')
        w.at(3)
        w.key('Home')
        w.at(1)
        w.run('bGrid.click()')
        self.assertEqual(w.run('[...document.querySelectorAll("#grid div")].map(e=>e.textContent).join()'), '1. one,2. 2.html,3. ten')
        w.run('document.querySelectorAll("#grid div")[2].click()')
        w.at(3)
        w.run('window.end=[...document.querySelectorAll("iframe")].find(f=>f.contentWindow.n===3);end.contentWindow.first=1;end.contentWindow.location.reload()')       # a button "once more"
        w.wait('!end.contentWindow.first&&end.contentWindow.on')

    def test_a_slide_that_waits_is_still(self):
        """In the web version the next slide is there before its time: it takes no keys, draws nothing, and its entrance has not begun."""
        browser = Browser()
        self.addCleanup(browser.close)
        mark = '<h1>x</h1><script>window.on=false;addEventListener("pptshow",()=>{on=true});window.n=%d</script>'
        busy = '<style>@keyframes in{from{opacity:0}}h1{animation:in 9s both}</style><input id="i"><script>i.focus();window.d=0;(function f(){d++;requestAnimationFrame(f)})()</script>'
        w = Web(browser, {'1.html': mark % 1, '2.html': busy + mark % 2, '3.html': mark % 3})
        two = '[...document.querySelectorAll("iframe")].find(f=>f.contentWindow.n===2).contentWindow.'
        look = lambda: [float(v) for v in w.run(f'[{two}d,{two}document.getAnimations()[0].currentTime].join()').split(',')]
        w.at(1)
        w.wait('[...document.querySelectorAll("iframe")].some(f=>f.contentWindow.n===2&&f.contentDocument.body.hasAttribute("data-ih-ready"))')
        time.sleep(.4)
        before = look()
        time.sleep(.3)
        self.assertEqual((look(), before[0] < 9, before[1]), (before, True, 0))
        w.key('Space')
        w.at(2)
        w.key('KeyA')
        time.sleep(.3)
        self.assertEqual((w.run(two + 'i.value'), look()[0] > before[0] + 5, 0 < look()[1] < 3000), ('a', True, True))
        w.run('prev.click()')
        w.at(1)
        time.sleep(.1)                                                  # a picture that was asked for already
        before = look()
        time.sleep(.3)
        self.assertEqual(look()[0], before[0])


if __name__ == '__main__':
    unittest.main()
