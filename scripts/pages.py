"""One page of a deck: from the HTML file to its documents (Windows and web, Mac) and the pictures of its slide."""

import base64
import json
import re
from html import unescape

import block
import fonts
import page_prep
from browser import ORIGIN

# In place of the slide show: what the page says to its host is kept, and it hears "show" when the build says so.
PROBE = '''(()=>{const said=[],host={postMessage:m=>said.push(String(m)),addEventListener:(t,f)=>{if(t==="message")host.hear=f}};
Object.defineProperty(window,"chrome",{value:{webview:host},configurable:true,writable:true});
const due=new Set(),T=window.setTimeout,C=window.clearTimeout,R=window.requestAnimationFrame.bind(window);
window.setTimeout=(f,ms,...a)=>{const id=T(()=>{due.delete(id);typeof f==="function"?f(...a):(0,eval)(f)},ms);if(!(ms>4000))due.add(id);return id};
window.clearTimeout=id=>{due.delete(id);C(id)};
const until=(ok,ms)=>new Promise(r=>{const t0=performance.now();(function f(){const t=performance.now()-t0;if(ok(t)||t>ms)r(Math.round(t));else T(f,30)})()});
window.__look={ready:()=>until(()=>said.includes("ready"),4000).then(()=>new Promise(r=>R(()=>R(r)))),
settle(ms,whole){host.hear&&host.hear({data:"show"});let last=performance.now();
new MutationObserver(()=>last=performance.now()).observe(document,{subtree:true,childList:true,attributes:true,characterData:true});
const drawn=whole||!!document.querySelector("canvas,video,iframe"),moving=()=>document.getAnimations().some(a=>a.playState==="running"&&a.effect.getComputedTiming().endTime<1e5);
return until(t=>moving()?false:t>=ms||t>300&&!drawn&&!due.size&&performance.now()-last>200,Math.max(ms,5000))},
info(){const e=document.documentElement,b=document.body,bg=x=>{const m=/rgba?\\((\\d+), (\\d+), (\\d+)(?:, ([\\d.]+))?/.exec(getComputedStyle(x).backgroundColor);return m&&(m[4]===undefined||+m[4]>.5)?+m[1]|m[2]<<8|m[3]<<16:null},
s=getComputedStyle(e).overflowY+getComputedStyle(b).overflowY;
return{errors:window.__ihErr,bg:bg(b)??bg(e)??16777215,tall:e.scrollHeight,wide:e.scrollWidth,cut:/hidden|clip/.test(s),text:(b.innerText||"").replace(/\\s+/g," ").trim().slice(0,240),
frames:[...document.querySelectorAll("iframe,object,embed")].length}}}})()'''


def js(value):
    return json.dumps(value, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


class Page:
    """slide: its number in the deck; box: its place on the slide (left, top, width, height in points)."""

    def __init__(self, name, slide, box, file=None, doc='', state='', settle=None):
        self.name, self.slide, self.box, self.file, self.state = name, slide, box, file, state
        self.width, self.height = round(box[2] * 4 / 3), round(box[3] * 4 / 3)
        self.settle, self.notes, self.errors = settle, [], []
        if file:
            prep = page_prep.prepare(file)
            self.doc, self.notes = prep.doc, [f'not found: {m}' for m in prep.missing]
            if prep.external:
                self.notes.append('needs the internet, and stays empty in PowerPoint for Mac: ' + ', '.join(prep.external[:5]))
        else:
            self.doc = page_prep.strip_harness(re.sub(r'<script>window\.__ihDeck=[\s\S]*?</script>', '', doc))
        title = re.search(r'<title[^>]*>([\s\S]*?)</title>', self.doc, re.I)
        self.title = ' '.join(unescape(title[1]).split()) if title else ''

    def dress(self, maker, tool):
        """The fonts go in, large pictures get the size that a slide can show."""
        self.faces = maker.embed(self.doc, self.notes) if maker else []
        small = {}

        def picture(m):
            if m[0] not in small:
                small[m[0]] = tool.shrink(base64.b64decode(m[1] + '=' * (-len(m[1]) % 4)), 2 * self.width) if len(m[1]) > 400000 else ''
            return 'data:image/webp;base64,' + small[m[0]] if small[m[0]] else m[0]
        self.doc = re.sub(r'data:image/(?:png|jpeg|bmp);base64,([A-Za-z0-9+/=]+)', picture, self.doc)

    def live(self, deck, state=False):
        """The document for PowerPoint for Windows and for the web version. deck: what the page learns about its deck."""
        start = f'<script>{page_prep.asset("page-head.js")}window.__ihDeck={js(dict(deck, n=self.slide))};</script>'
        end = f'<script>(()=>{{{page_prep.asset("keys.js")} {page_prep.asset("page-tail.js")}}})()</script>'
        doc = page_prep.finish_modern(self.doc, start, end, fonts.css(self.faces))
        if state and self.state:
            doc = doc.replace(page_prep.HEAD_CLOSE, f'{page_prep.HEAD_CLOSE}<script>window.__ihState={js(self.state)};</script>', 1)
        return doc

    def block(self, deck):
        """The document for PowerPoint for Mac; None for a page with a frame, which PowerPoint does not show there."""
        if self.frames:
            self.notes.append('has a frame (<iframe>): PowerPoint for Mac shows its picture only')
            return None
        doc = page_prep.finish_modern(self.doc, '', '')
        return block.document(page_prep.strip_harness(doc), self.width, self.height, self.box[2], f'{deck["id"]}:{self.slide}', self.faces, self.state)

    def look(self, browser, deck):
        """Loads the page once: what goes wrong in it, its first look, its finished look."""
        doc = self.live(deck, state=True).encode('utf-8', 'replace')
        with browser.tab(lambda url: ('text/html; charset=utf-8', doc) if url == ORIGIN else ('image/x-icon', b'') if url.endswith('/favicon.ico') else None) as tab:
            tab.size(self.width, self.height, 2)
            tab.call('Page.addScriptToEvaluateOnNewDocument', {'source': PROBE})
            if not tab.open(seconds=20):
                self.notes.append('did not finish loading in 20 seconds')
            tab.run('__look.ready()')
            self.first = tab.picture(quality=80)
            tab.run(f'__look.settle({self.settle or 1500},{js(bool(self.settle))})')
            self.still = tab.picture()
            info = tab.run('__look.info()')
            self.thumb = tab.picture(quality=62, clip=(self.width, self.height, 224 / self.width / 2))
            for url in dict.fromkeys(tab.asked):
                here = url.startswith(ORIGIN)
                self.notes.append(('asks for a file that is not there: ' if here else 'asks for an address: ') + (url[len(ORIGIN):] if here else url)[:200])
        self.errors, self.bg, self.text, self.frames = info['errors'], info['bg'], info['text'], info['frames']
        if info['tall'] > self.height + 2 and not info['cut']:
            self.notes.append(f'is {info["tall"]} px tall on a slide of {self.height} px: it scrolls (Space goes through it, then on)')
        if info['wide'] > self.width + 2 and not info['cut']:
            self.notes.append(f'is {info["wide"]} px wide on a slide of {self.width} px')
