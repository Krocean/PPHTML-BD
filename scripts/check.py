"""What this computer can do (pptm.py --doctor), what a page does when somebody uses it ("testClicks" of a job file, with
--check), and how smoothly it moves (--smooth)."""

import plistlib
import platform
import sys
from pathlib import Path

import browser
import pages
from page_prep import js

EDGE = r'SOFTWARE\{}Microsoft\EdgeUpdate\Clients\{{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}}'
OFFICE = r'SOFTWARE\Microsoft\Office\ClickToRun\Configuration'
SECURITY = r'Software\{}Microsoft\Office\16.0\PowerPoint\Security'
MACROS = {1: 'run without asking', 2: 'run after a click on [Enable Content]', 3: 'run only when signed: the slides stay pictures on this PC, use the web version (--web)',
          4: 'are switched off: the slides stay pictures on this PC, use the web version (--web)'}


def registry(key, name=''):
    import winreg
    for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(root, key) as k:
                return winreg.QueryValueEx(k, name)[0]
        except OSError:
            pass
    return None


def computer():
    """[(fine, text)]: what the build needs, and what PowerPoint here needs to show the pages live."""
    found = browser.find()
    rows = [(sys.version_info >= (3, 9), f'Python {platform.python_version()} on {platform.platform(terse=True)}' + ('' if sys.version_info >= (3, 9) else ': 3.9 or newer is needed')),
            (bool(found), f'Browser for the build: {found}' if found else 'No Chrome or Edge: install one, or name one in the environment variable PPTHTML_BROWSER')]
    if found:
        try:
            with browser.Browser() as b, b.tab() as tab:
                rows.append((True, 'It answers: ' + b.call('Browser.getVersion')['product'] + (', and can hand out installed fonts' if tab.run('"queryLocalFonts" in window || !isSecureContext') else '')))
        except browser.BrowserError as error:
            rows.append((False, f'It cannot be used: {error}'))
    if sys.platform == 'win32':
        exe = registry(r'SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe')
        if not exe:
            return rows + [(None, 'No PowerPoint here: decks are built all the same, and play on another computer or as web version (--web)')]
        rows.append((True, f'PowerPoint {registry(OFFICE, "VersionToReport") or ""} {exe}'))
        engine = registry(EDGE.format('WOW6432Node\\'), 'pv') or registry(EDGE.format(''), 'pv')
        loader = Path(exe.strip('"')).with_name('WebView2Loader.dll').is_file()
        rows.append((bool(engine and loader), f'Edge WebView2 {engine}: pages run live' if engine and loader else 'No Edge WebView2 ' + ('that this PowerPoint can use (update Office)' if engine else '(it comes with Edge and Windows 11)') + ': the slides stay pictures on this PC'))
        rule = registry(SECURITY.format('Policies\\'), 'VBAWarnings') or registry(SECURITY.format(''), 'VBAWarnings') or 2
        rows.append((rule < 3, 'Macros ' + MACROS.get(rule, f'have the unknown setting {rule}')))
        if registry(SECURITY.format('Policies\\'), 'blockcontentexecutionfrominternet') == 1:
            rows.append((None, 'A policy blocks macros of files from the internet and from mail: use [Unblock] in the properties of such a file first'))
    elif sys.platform == 'darwin':
        app = next((a for a in (Path('/Applications/Microsoft PowerPoint.app'), Path.home() / 'Applications/Microsoft PowerPoint.app') if a.is_dir()), None)
        rows.append((True, 'PowerPoint ' + plistlib.loads((app / 'Contents/Info.plist').read_bytes()).get('CFBundleShortVersionString', '') + ' (tried with 16.115; an old one shows pictures: update it)') if app
                    else (None, 'No PowerPoint here: decks are built all the same, and play on another computer or as web version (--web)'))
    return rows


def use(page, chrome, deck, steps):
    """Does in the page what a person would do: clicks, drags, turns the wheel, types. What "eval" answers becomes a note of
    the page, a script error one of its errors; page.used: [(number of the step, how the page looks after it)]."""
    with page.tab(chrome, deck) as tab:
        tab.run('__look.settle(1500)')

        def mouse(kind, x, y, **more):
            tab.call('Input.dispatchMouseEvent', {'type': kind, 'x': x, 'y': y, **more})
        for n, step in enumerate(steps, 1):
            if 'click' in step:
                spot = tab.run(f'(e=>{{if(!e)return null;e.scrollIntoView({{block:"nearest"}});const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}})(document.querySelector({js(step["click"])}))')
                if not spot:
                    page.errors.append(f'testClicks: nothing in the page is {step["click"]}')
                    break
                step = dict(step, x=spot[0], y=spot[1])
            if 'x' in step:
                x, y, button = step['x'], step['y'], {'button': 'left', 'buttons': 1, 'clickCount': 1}
                mouse('mouseMoved', x, y)
                if 'wheel' in step:
                    mouse('mouseWheel', x, y, deltaX=0, deltaY=step['wheel'])
                else:
                    mouse('mousePressed', x, y, **button)
                    tab.run(f'new Promise(r=>setTimeout(r,{step.get("hold", 30)}))')
                    to = step.get('to', [x, y])
                    for k in range(1, 9 if 'to' in step else 1):
                        mouse('mouseMoved', x + (to[0] - x) * k / 8, y + (to[1] - y) * k / 8, button='left', buttons=1)
                    mouse('mouseReleased', *to, **dict(button, buttons=0))
            if 'text' in step:
                tab.call('Input.insertText', {'text': step['text']})
            if 'eval' in step:
                page.notes.append(f'step {n}: {step["eval"][:50]} => {js(tab.run(step["eval"]))}')
            tab.run(f'new Promise(r=>setTimeout(r,{step.get("wait", 0 if "eval" in step else 600)}))')
            if 'eval' not in step:
                page.used.append((n, tab.picture()))
        page.errors += [e for e in tab.run('__ihErr') if e not in page.errors]


# Frames of a page at rest, under a moving pointer and while it scrolls: [pictures per second, longest wait in ms, waits over 25 ms]
FRAMES = '''(async()=>{const W=innerWidth,H=innerHeight,out={},run=(name,ms,each)=>new Promise(done=>{const d=[];let t0=0,last=0,k=0;requestAnimationFrame(function f(t){t0=t0||t;if(k++>2)d.push(t-last);last=t;
const u=(t-t0)/ms;if(u<1){each&&each(u);return requestAnimationFrame(f)}out[name]=[Math.round(1000*d.length/d.reduce((a,b)=>a+b,1e-9)),Math.round(Math.max(0,...d)),d.filter(v=>v>25).length];done()})});
const tell=(e,types,x,y)=>types.forEach(t=>e.dispatchEvent(new(t[0]==="p"?PointerEvent:MouseEvent)(t,{bubbles:true,cancelable:true,composed:true,clientX:x,clientY:y,view:window,pointerId:1,pointerType:"mouse",isPrimary:true})));
__look.show();await run("appearing",1700);await run("at rest",1000);let under=null;
await run("under the pointer",2000,u=>{const x=W*(.5+.44*Math.sin(u*9.42)),y=H*(.5+.4*Math.sin(u*15.7+1)),e=document.elementFromPoint(x,y)||document.body;
if(e!==under){under&&tell(under,["pointerout","mouseout"],x,y);tell(e,["pointerover","mouseover"],x,y);under=e}tell(e,["pointermove","mousemove"],x,y)});
const room=e=>e.scrollHeight-e.clientHeight,box=[document.scrollingElement,...document.querySelectorAll("*")].filter(e=>e&&room(e)>200&&e.clientHeight>300&&(e===document.scrollingElement||/auto|scroll/.test(getComputedStyle(e).overflowY))).sort((a,b)=>room(b)-room(a))[0];
if(box)await run("scrolling",2000,u=>box.scrollTop=Math.min(room(box),6000)*(u<.5?u*2:2-u*2));
if(document.documentElement.classList.contains("ph-lite"))out.lite=1;return out})()'''


def smooth(page, chrome, deck):
    """A line on how smoothly the page moves on a 4K screen, and whether it does."""
    doc = page.live(deck, state=True).encode('utf-8', 'replace')
    with chrome.tab(lambda url, _: ('text/html; charset=utf-8', doc) if url == browser.ORIGIN else None) as tab:
        tab.size(page.width, page.height, 1.5 * page.sharp)
        tab.call('Page.addScriptToEvaluateOnNewDocument', {'source': pages.PROBE})
        tab.open(seconds=20)
        tab.run('__look.ready()')
        found = tab.run(FRAMES)
    lite = found.pop('lite', 0)
    slow = [f'{name} {fps}/s, longest wait {longest} ms' for name, (fps, longest, late) in found.items() if fps < 57 or longest > 50 or late > 2]
    return ('SLOW ' + '; '.join(slow) if slow else f'smooth, {min(v[0] for v in found.values())} pictures/s') + (' (the kit had to switch the motion off)' if lite else ''), not slow and not lite
