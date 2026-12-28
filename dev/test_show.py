"""The page in a slide show: keys, wheel, first and last moment. A page is built as for a deck and driven in Chrome or Edge with
real key events. In place of PowerPoint for Windows stands a host that writes down what it is told.

  python3 dev/test_show.py -v"""

import base64
import json
import struct
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.dont_write_bytecode = True
import page_prep                        # noqa: E402
from browser import ORIGIN, Browser     # noqa: E402
from pages import Page                  # noqa: E402

HOST = '''window.said=[];window.chrome={webview:{postMessage:m=>said.push(String(m)),addEventListener:(t,f)=>{if(t==="message")window.hear=c=>f({data:c})}}}'''
KEYS = {'Space': (32, ' '), 'ArrowRight': (39, ''), 'ArrowLeft': (37, ''), 'ArrowDown': (40, ''), 'ArrowUp': (38, ''), 'PageDown': (34, ''), 'PageUp': (33, ''),
        'Home': (36, ''), 'End': (35, ''), 'Enter': (13, '\r'), 'Escape': (27, ''), 'Tab': (9, ''), 'KeyA': (65, 'a')}
TALL = '<style>body{margin:0}section{height:720px}</style><section>1</section><section>2</section><section>3</section>'


SILENCE = 'data:audio/wav;base64,' + base64.b64encode(struct.pack('<4sI8sIHHIIHH4sI', b'RIFF', 8036, b'WAVEfmt ', 16, 1, 1, 8000, 8000, 1, 8, b'data', 8000) + b'\x80' * 8000).decode()


def document(body):
    page = Page.__new__(Page)
    page.doc, page.faces, page.slide, page.state = page_prep.whole(body), [], 1, ''
    return page.live({'id': 'test', 'total': 3, 'slides': []})


class Show:
    """One page in the show."""

    def __init__(self, browser, body, host=HOST, shown=True):
        data = document(body).encode()
        self.tab = browser.tab(lambda url, _: ('text/html; charset=utf-8', data) if url == ORIGIN else None)
        self.tab.size(1280, 720, 1)
        if host:
            self.tab.call('Page.addScriptToEvaluateOnNewDocument', {'source': host})
        self.tab.open()
        if shown:
            self.run('hear("show")')
        self.wait('said.includes("ready")')
        self.run('said.length=0')

    def run(self, code):
        return self.tab.run(code)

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
        return self.said()

    def click(self, x, y):
        for kind in ('mousePressed', 'mouseReleased'):
            self.tab.call('Input.dispatchMouseEvent', {'type': kind, 'x': x, 'y': y, 'button': 'left', 'clickCount': 1})

    def wheel(self, dy, x=600, y=300):
        self.tab.call('Input.dispatchMouseEvent', {'type': 'mouseWheel', 'x': x, 'y': y, 'deltaX': 0, 'deltaY': dy})
        time.sleep(.06)
        return self.said()

    def said(self):
        """What the host was told since the last time, without its heartbeat."""
        return [c for c in json.loads(self.run('JSON.stringify(said.splice(0))')) if c.split()[0] not in ('tick', 'vp', 'ready')]

    def still(self):
        """Waits until a smooth scroll has come to its end; the place."""
        last = None
        while last != (now := self.run('Math.round(scrollY)')):
            last = now
            time.sleep(.12)
        return now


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

    def test_every_key_reaches_the_show_from_a_page_that_fits(self):
        s = self.show('<h1>fits</h1>')
        for name in ('Space', 'ArrowRight', 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', 'Enter', 'Escape'):
            self.assertEqual(s.key(name), [f'key{KEYS[name][0]}'], name)
        self.assertEqual(s.key('Space', shift=True), ['key33'])         # Shift+Space goes back
        self.assertEqual(s.key('KeyA'), [])

    def test_a_page_that_is_cut_off_does_not_swallow_the_space_bar(self):
        for style in ('html,body{height:720px;overflow:hidden}', 'body{overflow:hidden}', 'html{overflow:clip}'):
            s = self.show(f'<style>{style}</style><div style="height:900px">taller than the slide</div>')
            self.assertEqual([s.key('Space'), s.key('PageDown'), s.key('ArrowDown')], [['key32'], ['key34'], ['key40']], style)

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

    def test_show_and_hide(self):
        s = self.show('<style>@keyframes a{to{opacity:.5}}p{animation:a 9s}</style><p>x</p><script>window.log=[];addEventListener("pptshow",()=>log.push("show"));'
                      'addEventListener("ppthide",()=>log.push("hide"));log.push(getComputedStyle(document.querySelector("p")).animationPlayState)</script>')
        self.assertEqual(s.run('log.join()'), 'paused,show')
        self.assertEqual(s.run('getComputedStyle(document.querySelector("p")).animationPlayState'), 'running')
        s.run('hear("hide")')
        self.assertEqual(s.run('log.join()'), 'paused,show,hide')
        s.run('hear("warm")')
        s.wait('said.includes("warm")')

    def test_sound_waits_for_its_slide(self):
        show = self.show(f'<audio id="a" autoplay loop src="{SILENCE}"></audio><audio id="b" loop src="{SILENCE}"></audio><script>b.play()</script>', shown=False)
        time.sleep(.4)
        for _ in range(2):
            self.assertEqual(show.run('[a.paused,b.paused].join()'), 'true,true')
            show.run('hear("show")')
            show.wait('!a.paused&&!b.paused')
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

    def test_errors_and_saving(self):
        s = self.show('<script>setTimeout(()=>{throw new Error("late")},50)</script>')
        s.wait('said.some(c=>c.startsWith("err")&&c.includes("late"))')
        s.said()
        s.run('pptHtml.saveState("가 나")')
        self.assertEqual(s.said(), ['save\n%EA%B0%80%20%EB%82%98'])
        s.run('pptHtml.gotoSlide(3)')
        self.assertEqual(s.said(), ['goto3'])


if __name__ == '__main__':
    unittest.main()
