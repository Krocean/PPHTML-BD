"""One page of a deck: from the HTML file to its documents (Windows and web, Mac) and the pictures of its slide."""

import base64
import copy
import json
import re
from contextlib import contextmanager
from html import unescape
from unicodedata import normalize
from urllib.parse import unquote

import block
import fonts
import page_prep
from browser import ORIGIN, BrowserError
from deck import NOT_XML
from page_prep import js

# In place of the slide show: what the page says to its host is kept, and it hears "show" when the build says so.
PROBE = '''(()=>{const said=[],ears=[],clock=performance.now.bind(performance),host={postMessage:m=>said.push(String(m)),addEventListener:(t,f)=>{if(t==="message")ears.push(f)}};
Object.defineProperty(window,"chrome",{value:{webview:host},configurable:true,writable:true});
const due=new Map(),T=window.setTimeout,C=window.clearTimeout,R=window.requestAnimationFrame.bind(window);
window.setTimeout=(f,ms,...a)=>{const id=T(()=>{due.delete(id);typeof f==="function"?f(...a):(0,eval)(f)},ms);due.set(id,clock()+(+ms||0));return id};
window.clearTimeout=id=>{due.delete(id);C(id)};
let away="";navigation.addEventListener("navigate",e=>{if(!e.destination.sameDocument&&/push|replace/.test(e.navigationType))away=e.destination.url});
const drawn=new Set();for(const{prototype:P}of[CanvasRenderingContext2D,OffscreenCanvasRenderingContext2D]){const f=Object.getOwnPropertyDescriptor(P,"font");Object.defineProperty(P,"font",{...f,set(v){f.set.call(this,v);drawn.add(this.font)}})}
const until=(ok,ms)=>new Promise(r=>{const t0=clock();(function f(){const t=clock()-t0;if(ok(t)||t>ms)r(Math.round(t));else T(f,30)})()});
window.__look={show:()=>ears.forEach(f=>f({data:"show"})),ready:()=>until(()=>said.includes("ready"),9000).then(()=>new Promise(r=>R(()=>R(r)))),
settle(ms,whole){__look.show();let last=clock(),n=0;const from=last;
new MutationObserver(()=>{last=clock();n=0}).observe(document,{subtree:true,childList:true,attributes:true,characterData:true});(function f(){n++;R(f)})();
const least=whole||document.querySelector("canvas,video,iframe")?ms:300,early=new Set(due.keys()),far=from+(early.size>1?4500:3000),soon=()=>[...due].some(([id,t])=>t<(early.has(id)?far:Math.max(clock()+750,from+2000))),moving=()=>document.getAnimations().some(a=>a.playState==="running"&&a.effect.getComputedTiming().endTime<1e5);
return until(t=>t>=least&&!moving()&&(whole||n>3&&clock()-last>200&&!soon()),Math.max(ms,5000))
.then(()=>{dispatchEvent(new Event("pptstill"));return until(t=>t>40&&!moving(),1500)})},
own(){const W=innerWidth,H=innerHeight,b=document.body,s=document.head.appendChild(document.createElement("style")),text=e=>(e.innerText||"").length,at=e=>e.getBoundingClientRect(),flat=e=>e.offsetWidth?[e.offsetWidth,e.offsetHeight]:[at(e).width,at(e).height];
s.textContent="body,body>*,body>*>*{flex-shrink:0!important}";
const all=[b,...b.querySelectorAll(":scope>*,:scope>*>*")].filter(e=>at(e).width&&!/^(IMG|VIDEO|PICTURE|IFRAME)$/.test(e.nodeName)),most=e=>2*text(e)>text(b),
set=e=>["height","min-height"].some(k=>/px/.test(e.computedStyleMap().get(k))),
fits=e=>{const r=at(e),[w,h]=flat(e),k=w/W;return Math.abs(r.width/W-1)>.02&&Math.abs(h/H/k-1)<.01&&(k>1.02&&k<3.1||k>.3&&k<.98&&set(e)&&(e===b||r.x<9&&r.y<9&&all.every(x=>x.contains(e)||e.contains(x))))&&(most(e)||!/absolute|fixed/.test(getComputedStyle(e).position))},
least=e=>[Math.min(at(e).width,flat(e)[0]),Math.min(at(e).height,flat(e)[1])],one=(f,g)=>{const e=all.find(f);return e?g(e).map(Math.round):null},
stack=window.__ihGo?.parts()[0],
found={fits:one(fits,flat)||stack&&Math.abs(stack.offsetWidth/W-1)>.02&&flat(stack)||null,over:one(e=>set(e)&&most(e)&&!fits(e)&&(least(e)[0]>W+2||least(e)[1]>H+2),least)};s.remove();return found},
cut(){const H=innerHeight,w=document.createTreeWalker(document.body,4),r=document.createRange();for(let n,p;n=w.nextNode();)if(n.data.trim()){p=n.parentElement;r.selectNodeContents(n);
if([...r.getClientRects()].some(q=>Math.min(q.bottom-H,H-q.top)>q.height/4&&document.elementFromPoint((Math.max(q.left,0)+Math.min(q.right,innerWidth))/2,H-1)===p)&&p.checkVisibility({opacityProperty:true}))return n.data.trim().slice(0,40)}return null},
info(){window.__ihDraws?.(false);const e=document.documentElement,b=document.body,bg=x=>{const c=new OffscreenCanvas(1,1).getContext("2d");c.fillStyle=getComputedStyle(x).backgroundColor;c.fillRect(0,0,1,1);const[r,g,b,a]=c.getImageData(0,0,1,1).data;return a>127?r|g<<8|b<<16:null},
f=getComputedStyle(e),s=f.overflowY+getComputedStyle(b).overflowY,r=e.getBoundingClientRect(),p=k=>parseFloat(f[k])||0,
room=[r.top+scrollY+p("paddingTop"),e.clientWidth-r.right-scrollX+p("paddingRight"),p("paddingBottom")+p("marginBottom"),r.left+scrollX+p("paddingLeft")].map(v=>Math.max(0,Math.round(v*100)/100));
return{away,room:f.transform==="none"&&room.some(v=>v)?room.join("px ")+"px":"",over:__look.own().over,line:__look.cut(),errors:window.__ihErr,bg:bg(b)??bg(e)??16777215,tall:e.scrollHeight,wide:e.scrollWidth,cut:/hidden|clip/.test(s),text:(b.innerText||"").replace(/\\s+/g," ").trim().slice(0,240),
fonts:[...new Set([b,...b.querySelectorAll("*:not(script,style)")].flatMap(e=>[...e.matches("input,textarea,select")||[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())?[getComputedStyle(e)]:[],...["::before","::after"].map(p=>getComputedStyle(e,p)).filter(s=>/"[^"]|\\(/.test(s.content))]).map(s=>s.fontFamily)),...drawn].join().toLowerCase(),
frames:[...document.querySelectorAll("iframe,object,embed")].length}}}})()'''

FONT = re.compile(r'font (?:of \w+ only|not found on this computer): ([^.]+)')
PLACES = '[...document.body.querySelectorAll("*")].flatMap(e=>{const r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height]})'

# A file may hold a whole deck when a script of it listens to keys, or when it has screens in a row and something that scrolls.
KEYS = re.compile(r'\bkey(?:down|up|press)\b|\bonkey|scroll-snap-type|\bReveal\.initialize|\bimpress\(\)|\bfullpage\(|\bkeyboard\s*:', re.I)
ROW = re.compile(r'<(?:section|article)\b|<\w+\b[^>]*\bclass\s*=\s*["\'](?:[^"\']*\s)?(?:slide|page|screen|panel|frame)s?(?:-?\d+)?[\s"\']', re.I)
CUT = re.compile(r'(?:^|[}\s,;/])(?:html|body)\b[^{}<>]*\{[^{}]*overflow\s*:\s*(?:hidden|clip)', re.I)
ROLL = re.compile(r'overflow(?:-[xy])?\s*:\s*(?:auto|scroll)|overflow-[xy]-(?:auto|scroll)', re.I)

# What may stutter on a 4K screen: found in the page as it is written, not measured. (name, in the styles, what to do instead)
HEAVY = (('perf-backdrop-filter', r'backdrop-filter\s*:[^;}]*blur\(\s*(?!0(?:px)?\s*\))', 'backdrop-filter: blur() blurs what lies behind it anew with every change there: use a nearly opaque colour'),
         ('perf-blend', r'mix-blend-mode\s*:\s*(?!normal|inherit|initial|unset)\w', 'mix-blend-mode mixes all layers below it with every picture: only for things that stand still'),
         ('perf-filter-anim', r'@keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*?[^{}]*\{[^{}]*filter\s*:[^;}]*blur\(|transition[^;}]*\bfilter\b', 'a blur that moves is computed anew for every picture: fade a blurred copy in instead'),
         ('perf-font-weight-anim', r'@keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*?[^{}]*\{[^{}]*(?:font-weight|font-variation-settings)\s*:', 'letters that change their weight are laid out anew for every picture: lay two weights over each other and fade'),
         ('perf-gradient-follow', r'(?:radial|conic)-gradient\([^;}]*?\bat\s+[^,;}]*var\(', 'a gradient that follows the pointer paints its whole area anew: move a finished picture of the light with transform'),
         ('perf-many-will-change', r'(?:will-change\s*:[\s\S]*?){9}', 'more than 8 places with will-change: keep it for the few small things that move'))


def heavy(doc):
    allowed = ' '.join(re.findall(r'<!--\s*ppt-html-allow:([^>]*?)-->', doc))
    styles = '\n'.join(re.findall(r'<style\b[^>]*>([\s\S]*?)</style>', doc, re.I) + re.findall(r'\sstyle\s*=\s*"([^"]*)"', doc, re.I))
    styles = re.sub(r'/\*[\s\S]*?\*/|url\([^)]*\)', '', styles)
    follows = re.search(r'pointermove|mousemove', doc)
    return [f'[{name}] {text}' for name, where, text in HEAVY if name not in allowed and re.search(where, styles, re.I) and (follows or name != 'perf-gradient-follow')]


class Page:
    """slide: its number in the deck; box: its place on the slide (left, top, width, height in points); way: "live", "shapes"
    or "text" (shapes.py)."""
    step = None         # which slide of a file that holds a whole deck (split)

    def __init__(self, name, slide, box, file=None, doc='', state='', settle=None, way='live', deck=False):
        self.name = normalize('NFC', name)          # a Mac hands over the names of files with their Hangul in pieces
        self.slide, self.box, self.file, self.doc, self.state, self.way, self.deck = slide, box, file, doc, state, way, deck          # deck: it is to be divided (split); None: find out
        self.width, self.height, self.sharp = round(box[2] * 4 / 3), round(box[3] * 4 / 3), 2
        self.link = normalize('NFC', file.name) if file else ''         # what links of the other pages call it
        self.settle, self.notes, self.errors, self.title, self.faces, self.before, self.used, self.prep = settle, [], [], '', [], None, [], page_prep.Prep('')

    def read(self):
        """The page with everything it uses inside; of a page that is in the deck already, what an earlier build added goes out."""
        if self.file and self.file.suffix.lower() == '.json':
            return      # a list of shapes (shapes.py)
        if self.file:
            page = self.prep = page_prep.prepare(self.file)
            self.doc, self.notes = page.doc, [f'not found: {m}' for m in page.missing] + page.notes
            if page.external:
                self.notes.append('cannot be had from the internet: ' + ', '.join(page.external[:5]))
            self.notes += heavy(self.doc)
            said = {}
        else:
            self.step = json.loads((re.search(r'window\.__ihStep=(\{[^}]*\});', self.doc) or ['', 'null'])[1])
            deck = json.loads((re.search(r'window\.__ihDeck=(\{.*?\});</script>', self.doc) or ['', '{}'])[1])
            said = next((s for s in deck.get('slides', ()) if s.get('n') == deck['n']), {})
            self.link = said.get('file', '')
            self.doc = page_prep.strip_harness(self.doc)
        if len(self.doc) > 70 << 20:
            raise ValueError(f'{self.name}: is {len(self.doc) >> 20} MB with all that it uses, and a page can have 70. Make its videos shorter or smaller')
        self.doc = page_prep.new_kit(self.doc)
        title = re.search(r'<title[^>]*>([\s\S]*?)</title>', self.doc, re.I)
        self.title = said.get('title') or normalize('NFC', ' '.join(unescape(title[1]).split()) if title else '')

    def dress(self, maker, tool):
        """The fonts go in, large pictures get the size that a slide can show."""
        if maker:
            self.doc, self.faces = maker.embed(self.doc, self.notes)
        small = {}

        def picture(m):
            if m[0] not in small:
                small[m[0]] = m[0]
                try:
                    kind, less = tool.lighter(base64.b64decode(m[1] + '=' * (-len(m[1]) % 4)), 2 * self.width) if len(m[1]) > 400000 else ('', m[1])
                    if len(less) < .8 * len(m[1]):
                        small[m[0]] = f'data:image/{kind};base64,{less}'
                except BrowserError:
                    self.notes.append(f'has a picture of {len(m[1]) * 3 >> 22} MB that no browser can show (a photo of an iPhone, HEIC, with another ending?): save it as JPEG or PNG')
            return small[m[0]]
        self.doc = re.sub(r'data:image/(?:png|jpeg|bmp);base64,([A-Za-z0-9+/=]+)', picture, self.doc)

    def split(self, browser, deck):
        """A page for each slide of a file that holds a whole deck; of every other one, and of one made for this tool, that page alone."""
        own = self.own() if self.deck is None else ''
        if self.deck and self.part:
            self.notes.append('"split": true is for a page that fills its slide: in a part of one it stays one page')
        if not self.doc or self.part or not self.deck and ('ppthtml' in own.lower() or not KEYS.search(own) and (len(ROW.findall(own)) < 2 or CUT.search(own) and not ROLL.search(own))):
            return [self]
        self.step, large = {'at': 200}, set(re.findall(r'data:image/[^"\')\s]{20000,}', self.doc))
        try:
            with self.tab(browser, deck) as tab:
                found = tab.run(f'({page_prep.asset("find-slides.js")})({js(bool(large))})', 120)
        except BrowserError as error:
            found = self.notes.append(f'could not be looked through for slides: {error}')
        self.step, pages, slides = None, [], found['slides'] if found else ()
        shown = {pic for slide in slides for pic in slide['pics']}
        for n, slide in enumerate(slides):
            page = copy.copy(self)
            page.title, page.step = slide['title'] or self.title, {'key': found['key'], 'at': n, 'click': found['click']} if 'key' in found else {'part': n}
            if n:
                page.notes, page.errors, page.link = [], [], ''
            away = shown - {pic for near in slides[max(0, n - ('key' in found)):n + 1] for pic in near['pics']}
            for pic in large:           # a large picture of another slide: an empty one of its size stands in its place
                size = found['sizes'][name] if (name := f'{len(pic)}{pic[-40:]}') in away else None
                if size:
                    page.doc = page.doc.replace(pic, 'data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20width=%22{}%22%20height=%22{}%22/%3E'.format(*size))
            pages.append(page)
        if self.deck and not pages:
            self.notes.append('"split": true, but no slides were found in it: it stays one page')
        return pages or [self]

    def own(self):
        """The page without its data and its libraries. (One without a word draws itself: its large script is not only a library.)"""
        doc = re.sub(r'data:[\w/+.;=-]+,[^"\')\s]{200,}', '', self.doc)
        own = re.sub(r'<script\b[^>]*>([\s\S]*?)</script>', lambda m: m[0] if len(m[1]) < 50000 else '', doc)
        return own if re.search(r'\w', re.sub(r'<(script|style|title|noscript)\b[\s\S]*?</\1>|<[^>]*>', '', own)) else doc

    def live(self, deck, state=False):
        """The document for PowerPoint for Windows and for the web version. deck: what the page learns about its deck."""
        root = 'history.replaceState(null,"","/");' if 'pushState' in self.doc else ''       # where a router looks for its first page
        step = [f'window.__ihStep={js(self.step)};', page_prep.asset('step.js') + ' '] if self.step else ['', '']
        start = f'<script>{step[0]}(()=>{{{page_prep.asset("time.js")} {page_prep.asset("keys.js")} {step[1]}{page_prep.asset("page-head.js")}}})();{root}window.__ihDeck={js(dict(deck, n=self.slide))};</script>'
        doc = page_prep.finish(self.doc, start, f'<script>{page_prep.asset("page-tail.js")}</script>', fonts.css(self.faces))
        if state and self.state:
            doc = doc.replace(page_prep.HEAD_CLOSE, f'{page_prep.HEAD_CLOSE}<script>window.__ihState={js(self.state)};</script>', 1)
        return doc

    def block(self, deck, slide):
        """The document for PowerPoint for Mac; None for a page that it does not show there: one with a frame, or a very large one."""
        if self.frames:
            self.notes.append('has a frame (<iframe>): PowerPoint for Mac shows its picture only')
            return None
        own = self.own()
        if re.search(r'<(?:audio|video)\b', own) or re.search(r'data:(?:audio|video)/(?:[\w.;=+/,-]{999}|[\w.+-]+;base64,["\'`])', self.doc):
            self.notes.append('has sound or video, which PowerPoint for Mac does not play: give a <video> a poster')
        if re.search(r'\blocation\.reload\(|\bhistory\.go\(0?\)', own):
            self.notes.append('loads itself again (location.reload()), which PowerPoint for Mac does not do: let a function of the page set it back')
        doc = block.packed(block.document('<!DOCTYPE html>\n' + page_prep.whole(self.doc), self.width, self.height, self.box, slide, {'id': deck['id'], 'n': self.slide, 'total': deck['total']}, self.faces, self.state, self.step, self.cover, self.room), self.height)
        if not doc:
            self.notes.append('has more than PowerPoint for Mac can hold in one page (9 MB of pictures and data): it shows its picture only')
        return doc

    @contextmanager
    def tab(self, browser, deck, skip=0):
        """The page in a tab, loaded and before its entrance. What it still asked for goes into it afterwards. skip: letters at its start to leave out"""
        doc, late = self.live(deck, state=True)[skip:].encode('utf-8', 'replace'), {}

        def serve(url, what):
            if url in (ORIGIN, ORIGIN + 'favicon.ico'):
                return ('text/html; charset=utf-8', doc) if url == ORIGIN else ('image/x-icon', b'')
            name = self.prep.key(url[len(ORIGIN):]) if url.startswith(ORIGIN) else url
            if name == url and what not in ('Image', 'Media', 'Font', 'Script', 'Stylesheet'):
                return None
            found = self.prep.late(url.replace(ORIGIN, '', 1))      # as it was asked for: a name may have a # of its own
            if found:       # a script asked for it: it goes into the page like everything else
                late[name] = found
                kind, _, data = found[5:].partition(';base64,')
                return kind, base64.b64decode(data)
        with browser.tab(serve) as tab:
            def load(width, height):
                """The size that the page is written for, when it has that proportion and is another."""
                self.width, self.height, self.sharp = width, height, 2 * round(self.box[2] * 4 / 3) / width      # its picture: twice the pixels of its place
                tab.size(width, height, self.sharp)
                if not tab.open(seconds=20):
                    self.notes.append('did not finish loading in 20 seconds')
                tab.run('__look.ready()', 10)
                return tab.run('__look.own()')['fits']
            tab.call('Page.addScriptToEvaluateOnNewDocument', {'source': PROBE})
            size = self.width, self.height
            try:
                own = load(*size)
                if own and load(*own):      # that one follows the window
                    load(*size)
                elif own:
                    self.notes.append(f'is written for {own[0]} x {own[1]} px: it is shown as large as the slide')
                yield tab
            except BrowserError as error:
                raise BrowserError(f'{self.name}: {error}') from None
            for url in dict.fromkeys(tab.asked):
                name = unquote(url[len(ORIGIN):])[:200]
                if not url.startswith(ORIGIN):
                    self.notes.append(f'needs the internet during the show, which a page does not have in PowerPoint for Mac: {url[:200]}')
                elif not any(name in note for note in self.notes):
                    self.notes.append(f'asks for a file that is not there: {name}' if not self.prep.has(url.replace(ORIGIN, '', 1))
                                      else f'imports a module whose address it puts together, which is not in the show: write import("./{name}")')
        if late:
            table = page_prep.file_table(late)
            self.doc = page_prep.insert(page_prep.whole(self.doc), r'<head\b[^>]*>', table.split('</script>')[0] + '</script>' if 'window.__ihFiles=' in self.doc else table)

    def look(self, browser, deck, tool):
        """What goes wrong in the page, its first look, its finished look."""
        with self.tab(browser, deck) as tab:
            self.first, start = tab.picture(quality=60), tab.picture()
            places = self.prep.old and tab.run(PLACES)
            tab.run(f'__look.settle({self.settle or 1500},{js(bool(self.settle))})')
            self.still = tab.picture()
            if self.still == start:
                self.first = None
            if self.before and tab.picture() != self.still:     # it still moves: the picture it had shows it at its best
                self.still = tool.jpeg(self.before) or self.still
            self.cover = tool.ground(start), 'data:image/webp;base64,' + tool.shrink(self.still, 1920, .6), not self.first or bool(self.step)
            info = tab.run('__look.info()')
            small = (self.width, self.height, 192 / self.width / self.sharp)
            self.thumb = 'data:image/webp;base64,' + page_prep.b64(tab.picture(45, small, 'webp'))
            self.icon = tab.picture(70, small) if self.slide == 1 else None
        if places:
            with self.tab(browser, deck, len('<!DOCTYPE html>')) as tab:
                if any(abs(a - b) > 40 for a, b in zip(places, tab.run(PLACES))):
                    self.notes.append('has no <!DOCTYPE html>: a browser lays it out by its old rules, the deck by those of today, and the two look different. '
                                      'With that as its first line it is the same in both (a height in % then needs html, body { height: 100% })')
            self.notes = list(dict.fromkeys(self.notes))
        self.errors, self.bg, self.text, self.frames, self.room = info['errors'], info['bg'], NOT_XML.sub('', info['text']), info['frames'], info['room']
        self.notes = [note for note in self.notes if not (font := FONT.match(note)) or font[1] in info['fonts']]        # libraries name more than a page uses
        if self.way != 'live':
            return
        if info['away']:
            self.notes.append(f'goes to another page by itself ({info["away"].replace(ORIGIN, "")[:200]}): in a deck it stays on its slide')
        files = {(s.get('file') or '').split('/')[-1] for s in deck['slides']}
        lost = {normalize('NFC', unquote(m[2]).split('/')[-1]) for m in re.finditer(r'<a\s[^>]*?\bhref\s*=\s*(["\'])(?![a-z][\w+.-]*:|//)([^"\'?#<>{}$]+)(?:[?#][^"\']*)?\1', self.doc, re.I)} - files - {''}
        if lost:
            self.notes.append(f'links to {", ".join(sorted(lost)[:5])}, not in the deck: a click on it does nothing (one to a page of the deck turns to its slide, one to the internet opens a window)')
        if info['cut']:
            if info['over'] and not self.step:
                wide, tall = info['over']
                self.notes.append(f'is {wide} x {tall} px on a slide of {self.width} x {self.height} px, and hides what does not fit (overflow: hidden). "slideSize": "{wide * .75:g}x{tall * .75:g}" in a job file makes slides of its size')
            elif info['line']:
                self.notes.append(f'the lower edge of the slide cuts through a line of text: {info["line"]}')
            return
        if info['tall'] > self.height + 2:
            self.notes.append(f'is {info["tall"]} px tall on a slide of {self.height} px: it scrolls (Space goes through it, then on)')
        if info['wide'] > self.width + 2:
            self.notes.append(f'is {info["wide"]} px wide on a slide of {self.width} px')
