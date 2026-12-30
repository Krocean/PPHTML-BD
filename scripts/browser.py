"""One headless Chrome or Edge for a whole build, driven over the DevTools protocol. Standard library only.

Every page is loaded once, several at a time, at the address the slide show gives it. That one load tells what is
wrong with the page, which fonts it is set in, and gives both pictures of the slide: the first look (its animations
have not started) and the finished one."""

import base64
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time

HOST = 'ppt-html.example'         # made up: what a page asks for there is answered here
ORIGIN = f'https://{HOST}/'
ARGS = ['--headless=new', '--remote-debugging-port=0', '--no-first-run', '--no-default-browser-check',
        '--disable-extensions', '--disable-sync', '--disable-background-networking', '--disable-component-update',
        '--disable-default-apps', '--disable-features=Translate,OptimizationHints,MediaRouter', '--hide-scrollbars',
        '--mute-audio', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows',
        '--disable-background-timer-throttling', '--autoplay-policy=no-user-gesture-required', '--force-device-scale-factor=1', '--window-size=1280,720',
        f'--host-resolver-rules=MAP {HOST} ~NOTFOUND']


def find():
    """Edge or Chrome on this computer (PPTHTML_BROWSER names another one), or None."""
    env = os.environ.get
    places = [env('PPTHTML_BROWSER')]
    for root in (env('PROGRAMFILES(X86)'), env('PROGRAMFILES'), env('LOCALAPPDATA')):
        if root:
            places += [Path(root) / 'Microsoft/Edge/Application/msedge.exe', Path(root) / 'Google/Chrome/Application/chrome.exe']
    for root in ('/Applications', str(Path.home() / 'Applications')):
        places += [f'{root}/{n}.app/Contents/MacOS/{n}' for n in ('Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser')]
    places += [shutil.which(n) for n in ('google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge', 'brave-browser')]
    return next((str(p) for p in places if p and Path(p).is_file()), None)


class Socket:
    """The part of a WebSocket client that DevTools needs (RFC 6455, text messages, this computer only)."""

    def __init__(self, port, path):
        self.sock = socket.create_connection(('127.0.0.1', port), 10)
        self.sock.sendall((f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                           f'Sec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        self.sock.settimeout(None)
        self.file, self.lock = self.sock.makefile('rb'), threading.Lock()
        if b' 101 ' not in self.file.readline():
            raise OSError('the browser refused the connection')
        while self.file.readline().strip():
            pass

    def send(self, text):
        data = text.encode('utf-8', 'surrogatepass')
        size = len(data)
        head = b'\x81' + (bytes([128 | size]) if size < 126 else b'\xfe' + struct.pack('>H', size) if size < 65536
                          else b'\xff' + struct.pack('>Q', size))
        with self.lock:
            self.sock.sendall(head + b'\0\0\0\0' + data)       # the mask is zero: the bytes stay as they are

    def receive(self):
        """The next message, or None when the connection is closed."""
        parts = []
        while True:
            head = self.file.read(2)
            if len(head) < 2:
                return None
            size = head[1] & 127
            if size > 125:
                size = int.from_bytes(self.file.read(2 if size == 126 else 8), 'big')
            data = self.file.read(size)
            kind = head[0] & 15
            if kind == 8:
                return None
            if kind < 3:
                parts.append(data)
                if head[0] & 128:
                    return b''.join(parts)


class BrowserError(RuntimeError):
    pass


class Browser:
    """with Browser() as b: ... b.tab(). Raises BrowserError when there is no usable browser."""

    def __init__(self, path=None):
        self.path = path or find()
        if not self.path:
            raise BrowserError('no Chrome or Edge was found on this computer')
        self.home = tempfile.mkdtemp(prefix='pphtml-')
        self.waiting, self.tabs, self.number, self.lock, self.closed = {}, {}, 0, threading.Lock(), False
        root = ['--no-sandbox'] if hasattr(os, 'geteuid') and os.geteuid() == 0 else []
        env = {**os.environ, **{k: f'{os.environ.get(k, "")},{HOST}' for k in ('no_proxy', 'NO_PROXY')}}
        if len(env.get('TMPDIR', '')) > 60:         # Chrome makes a socket there, whose name may have about 100 letters
            env['TMPDIR'] = '/tmp'
        try:
            self.process = subprocess.Popen([self.path, *ARGS, *root, '--user-data-dir=' + self.home, 'about:blank'],
                                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
            self.socket = self._connect()
        except OSError as error:
            self.close()
            raise BrowserError(f'{self.path}: {error}') from None
        threading.Thread(target=self._listen, daemon=True).start()

    def _connect(self, seconds=30):
        note, end = Path(self.home) / 'DevToolsActivePort', time.time() + seconds
        while time.time() < end:
            if note.is_file():
                lines = note.read_text().split()
                if len(lines) == 2:
                    return Socket(int(lines[0]), lines[1])
            if self.process.poll() not in (None, 0):
                break
            time.sleep(.02)
        raise OSError('it did not start (a policy of this computer may forbid the DevTools connection)')

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        if hasattr(self, 'socket'):
            try:
                self.call('Browser.close', timeout=3)
            except BrowserError:
                pass
        if hasattr(self, 'process'):
            try:
                self.process.wait(5)
            except subprocess.TimeoutExpired:
                self.process.kill()
        for _ in range(20):         # a helper process can hold a file of the profile for a moment (Windows)
            shutil.rmtree(self.home, ignore_errors=True)
            if not os.path.isdir(self.home):
                break
            time.sleep(.1)

    def _listen(self):
        try:
            while True:
                raw = self.socket.receive()
                if raw is None:
                    break
                message = json.loads(raw)
                if 'id' in message:
                    slot = self.waiting.pop(message['id'], None)
                    if slot:
                        slot['answer'] = message
                        slot['done'].set()
                else:
                    tab = self.tabs.get(message.get('sessionId'))
                    if tab:
                        tab.event(message['method'], message.get('params', {}))
        except (OSError, ValueError):
            pass
        self.closed = True
        self.socket.file.close()
        self.socket.sock.close()
        for slot in list(self.waiting.values()):
            slot['done'].set()

    def send(self, method, params=None, session=None, slot=None):
        with self.lock:
            self.number += 1
            number = self.number
        if slot is not None:
            self.waiting[number] = slot
        message = {'id': number, 'method': method, 'params': params or {}}
        if session:
            message['sessionId'] = session
        try:
            self.socket.send(json.dumps(message))
        except OSError:
            self.closed = True
        return number

    def call(self, method, params=None, session=None, timeout=30):
        slot = {'done': threading.Event(), 'answer': None}
        number = self.send(method, params, session, slot)
        if self.closed or not slot['done'].wait(timeout) or slot['answer'] is None:
            self.waiting.pop(number, None)
            raise BrowserError('the browser went away' if self.closed else f'no answer from the browser in {timeout} seconds. Does a script of the page run for ever? ({method})')
        if 'error' in slot['answer']:
            raise BrowserError(f'{method}: {slot["answer"]["error"].get("message")}')
        return slot['answer']['result']

    def tab(self, serve=None):
        """A tab of its own (own storage). serve(url, what for) -> (type, bytes) answers what its page asks for; None: a file
        that is not there, or an address that the browser may ask itself."""
        return Tab(self, serve)


class Tab:
    """A tab of the browser. problems: script errors; asked: addresses that the page asked for and did not get."""

    def __init__(self, browser, serve):
        self.browser, self.serve, self.problems, self.asked, self.loaded = browser, serve, [], [], threading.Event()
        self.context = browser.call('Target.createBrowserContext', {'disposeOnDetach': True})['browserContextId']
        target = browser.call('Target.createTarget', {'url': 'about:blank', 'browserContextId': self.context, 'newWindow': True})
        self.session = browser.call('Target.attachToTarget', {'targetId': target['targetId'], 'flatten': True})['sessionId']
        browser.tabs[self.session] = self
        self.call('Page.enable')
        self.call('Runtime.enable')
        self.call('Emulation.setFocusEmulationEnabled', {'enabled': True})
        if serve:
            self.call('Fetch.enable', {'patterns': [{'urlPattern': 'http*'}, {'urlPattern': 'file*'}]})

    def call(self, method, params=None, timeout=30):
        return self.browser.call(method, params, self.session, timeout)

    def close(self):
        self.browser.tabs.pop(self.session, None)
        try:
            self.browser.call('Target.disposeBrowserContext', {'browserContextId': self.context}, timeout=5)
        except BrowserError:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def event(self, method, params):
        """Called on the listener's thread: answers are sent without waiting for theirs."""
        if method == 'Page.loadEventFired':
            self.loaded.set()
        elif method == 'Runtime.exceptionThrown':
            d = params['exceptionDetails']
            text = (d.get('exception') or {}).get('description') or d.get('text', '')
            self.problems.append(' '.join(text.split('\n    at ')[0].split())[:240] + f' (line {d.get("lineNumber", 0) + 1})')
        elif method == 'Page.javascriptDialogOpening':
            self.browser.send('Page.handleJavaScriptDialog', {'accept': True}, self.session)
        elif method == 'Fetch.requestPaused':
            if params['request']['url'].startswith(ORIGIN):
                self._answer(params)
            else:
                threading.Thread(target=self._answer, args=(params,), daemon=True).start()

    def _answer(self, params):
        url, request = params['request']['url'], {'requestId': params['requestId']}
        if self.loaded.is_set() and params.get('resourceType') == 'Document' and url.split('?')[0] == ORIGIN:
            self.browser.send('Fetch.fulfillRequest', {**request, 'responseCode': 204}, self.session)        # a page that loads itself again stays as it is
            return
        try:
            found = self.serve(url, params.get('resourceType'))
        except Exception as error:      # noqa: BLE001 (the page has to get an answer)
            found = None
            self.problems.append(f'{url}: {error}')
        if found:
            self.browser.send('Fetch.fulfillRequest', {
                **request, 'responseCode': 200, 'body': base64.b64encode(found[1]).decode('ascii'),
                'responseHeaders': [{'name': k, 'value': v} for k, v in (('Content-Type', found[0]), ('Access-Control-Allow-Origin', '*'), ('Cache-Control', 'no-store'))]}, self.session)
            return
        self.asked.append(url)
        if url.startswith(ORIGIN):
            self.browser.send('Fetch.failRequest', {**request, 'errorReason': 'InternetDisconnected'}, self.session)
        else:
            self.browser.send('Fetch.continueRequest', request, self.session)

    def size(self, width, height, scale):
        self.call('Emulation.setDeviceMetricsOverride', {'width': width, 'height': height, 'deviceScaleFactor': scale, 'mobile': False})

    def open(self, url=ORIGIN, seconds=30):
        """Loads an address; False when its load event did not come in time."""
        self.loaded.clear()
        self.call('Page.navigate', {'url': url}, seconds)
        return self.loaded.wait(seconds)

    def run(self, code, timeout=60):
        """The value of a JavaScript expression (a promise is waited for)."""
        r = self.call('Runtime.evaluate', {'expression': code, 'returnByValue': True, 'awaitPromise': True, 'userGesture': True}, timeout)
        if 'exceptionDetails' in r:
            d = r['exceptionDetails']
            raise BrowserError(((d.get('exception') or {}).get('description') or d.get('text', 'script error')).split('\n    at ')[0])
        return r['result'].get('value')

    def picture(self, quality=88, clip=None, kind='jpeg'):
        """A picture of the page; clip: (width, height, scale) for a small one."""
        part = {'clip': dict(zip(('width', 'height', 'scale'), clip), x=0, y=0)} if clip else {}
        return base64.b64decode(self.call('Page.captureScreenshot', {'format': kind, 'quality': quality, **part}, 60)['data'])


class Tool(Tab):
    """The tab that works on files for the build: cuts fonts down (HarfBuzz) and makes pictures smaller."""
    PAGE = '''<!DOCTYPE html><script src="fonttool.js"></script><script>
function b64(bytes){let s="";for(let i=0;i<bytes.length;i+=32768)s+=String.fromCharCode.apply(null,bytes.subarray(i,i+32768));return btoa(s)}
async function file(n){return new Uint8Array(await(await fetch(n)).arrayBuffer())}
async function cut(n,index,text){await IHFont.init();if(!IHFont.has(n))IHFont.addBytes(n,await file(n));
const f=IHFont.subsetBytes(n,text,{keepAxes:true,index}),d=new DataView(f.buffer),u16=i=>d.getUint16(i),u32=i=>d.getUint32(i),
entry=t=>{for(let i=12;i<12+16*u16(4);i+=16)if(u32(i)===t)return i},at=t=>u32(entry(t)+8),HEAD=0x68656164,OS2=0x4f532f32,HMTX=0x686d7478,CMAP=0x636d6170,GSUB=0x47535542,DFLT=0x44464c54,KOR=0x4b4f5220,
add=(t,o,v)=>{const i=entry(t)+4,p=at(t)+o;d.setUint32(i,u32(i)+v*(o%4?1:65536));d.setUint16(p,u16(p)+v)},
face=await new FontFace("f"+n,f,{weight:"1 1000"}).load(),x=document.createElement("span"),wide=(s,lang)=>{x.lang=lang;x.textContent=s;return Math.round(x.getBoundingClientRect().width)};
document.fonts.add(face);x.style=`position:absolute;white-space:pre;font:${u16(at(HEAD)+18)}px f${n}`;document.documentElement.append(x);
add(OS2,2,wide("x","")-u16(at(OS2)+2));
if(/[\\uac00-\\ud7a3]/.test(text)&&entry(GSUB)){const more=wide(" ","ko")-wide(" ",""),g=at(GSUB),list=g+u16(g+4),scripts=Array.from({length:u16(list)},(_,i)=>list+6+6*i),
kor=s=>{for(let i=0;i<u16(s+2);i++)if(u32(s+4+6*i)===KOR)return u16(s+8+6*i)},own=scripts.filter(r=>kor(list+u16(r)));
if(more){let s=0;for(let i=at(CMAP);u16(s)!==4;i+=8)s=at(CMAP)+u32(i+8);const n=u16(s+6),r=s+16+3*n;add(HMTX,4*(u16(r)?u16(r+u16(r)):32+u16(r-n)&65535),more)}
for(const r of own){const s=list+u16(r);add(GSUB,s-g,kor(s)-u16(s))}
if(own[0])for(const r of scripts)if(u32(r-4)===DFLT)add(GSUB,r-g,u16(own[0])-u16(r))}
x.remove();document.fonts.delete(face);return b64(IHFont.toWoff(f))}
/* WebKit takes the size that an EXIF tells only when 72 / resolution x pixels, in its 32 bit numbers, is exactly that */
async function shrink(n,side,kind,quality){const p=await createImageBitmap(new Blob([await file(n)]),{imageOrientation:"from-image"}),{width:W,height:H}=p,
draw=k=>{const f=Math.fround,c=new OffscreenCanvas(...[W,H].map(all=>{let n=Math.round(all*k);while(n>1&&f(72*n/f(72*n/all))!==all)n--;return n})),x=c.getContext("2d");x.imageSmoothingQuality="high";x.drawImage(p,0,0,c.width,c.height);return c},
k=Math.min(1,side/Math.max(W,H));let c=draw(k),size=[];
if(!kind){if(k<1&&new Uint32Array(c.getContext("2d").getImageData(0,0,c.width,c.height).data.buffer).every(v=>v>>>24===255)){kind="jpeg";size=[c.width,c.height,W,H]}else{kind="webp";c=draw(1)}}
return[b64(new Uint8Array(await(await c.convertToBlob({type:"image/"+kind,quality})).arrayBuffer())),...size]}
async function ground(n){const p=await createImageBitmap(new Blob([await file(n)])),x=new OffscreenCanvas(16,9).getContext("2d");x.drawImage(p,0,0,16,9);
const d=[...x.getImageData(0,0,16,9).data];return"#"+[0,1,2].map(k=>d.filter((_,i)=>i%4===k).sort((a,b)=>a-b)[72].toString(16).padStart(2,0)).join("")}
async function png(n,type,w,h){const p=new Image();p.src=URL.createObjectURL(new Blob([await file(n)],{type}));await p.decode();
const k=type==="image/svg+xml"?Math.min(3,2400/Math.max(w,h)):Math.min(1,2400/Math.max(p.naturalWidth,p.naturalHeight)),c=new OffscreenCanvas(...(type==="image/svg+xml"?[w,h]:[p.naturalWidth,p.naturalHeight]).map(v=>Math.max(1,Math.round(v*k))));
c.getContext("2d").drawImage(p,0,0,c.width,c.height);return b64(new Uint8Array(await(await c.convertToBlob()).arrayBuffer()))}
</script>'''

    def __init__(self, browser):
        self.files = {}
        super().__init__(browser, self._give)
        self.open()

    def _give(self, url, _):
        name = url[len(ORIGIN):]
        if name == 'fonttool.js':
            return 'text/javascript', (Path(__file__).resolve().parents[1] / 'assets/tools/fonttool.js').read_bytes()
        return ('text/html', self.PAGE.encode()) if not name else ('application/octet-stream', self.files[name]) if name in self.files else None

    def hand(self, data):
        """The name under which the tab finds these bytes."""
        name = str(id(data))
        self.files[name] = data
        return name

    def cut(self, face, text):
        """The font with no more than these characters (WOFF, base64), with the same widths in both engines: WebKit takes that of a text
        field and of a space from the tables, so what Chromium sees stands there (the "x" as the mean, the Korean space), and Chromium does
        not see that the dot between two Korean words is Korean, so in a page with Hangul the rules for Korean are those for everything."""
        return self.run(f'cut("{self.hand(face["data"])}",{face["index"]},{json.dumps(text)})')

    def _on(self, work, data, *more):
        name = self.hand(data)
        try:
            return self.run(f'{work}({",".join(map(json.dumps, (name, *more)))})')
        finally:
            del self.files[name]

    def shrink(self, data, side, quality=.88):
        """The picture as WebP of at most side px, base64."""
        return self._on('shrink', data, side, 'webp', quality)[0]

    def ground(self, data):
        """The colour that most of a picture has."""
        return self._on('ground', data)

    def lighter(self, data, side):
        """A large picture made smaller, (kind, base64). One of more than side px gets that size, and its EXIF tells how large it was: a page
        lays it out as before. One that lets see through keeps its size, as only a JPEG can tell that."""
        small, *size = self._on('shrink', data, side, '', .85)
        if not size:
            return 'webp', small
        w, h, *was = size
        data, row = base64.b64decode(small), lambda tag, kind, value: struct.pack('>HHII', tag, kind, 1, value)
        note = (b'Exif\0\0MM\0*\0\0\0\x08\0\4' + row(0x11A, 5, 62) + row(0x11B, 5, 70) + row(0x128, 3, 2 << 16) + row(0x8769, 4, 78) + bytes(4)
                + struct.pack('>4I', w * 72, was[0], h * 72, was[1]) + b'\0\2' + row(0xA002, 4, was[0]) + row(0xA003, 4, was[1]) + bytes(4))
        return 'jpeg', base64.b64encode(data[:2] + b'\xff\xe1' + struct.pack('>H', len(note) + 2) + note + data[4 + data[5]:]).decode()          # in the place of the JFIF header and in this order of bytes a Mac reads it, too

    def jpeg(self, data):
        """Any picture as JPEG; b'' when it is none that a browser can show."""
        try:
            return base64.b64decode(self._on('shrink', data, 2560, 'jpeg', .88)[0])
        except BrowserError:
            return b''

    def png(self, data, kind, width, height):
        """Any picture a browser can show as PNG; a drawing (SVG) at three times the size it has on the page."""
        return base64.b64decode(self._on('png', data, 'image/' + {'svg': 'svg+xml'}.get(kind, kind), width, height))

    def allow(self, what):
        self.browser.call('Browser.grantPermissions', {'permissions': [what], 'browserContextId': self.context})
