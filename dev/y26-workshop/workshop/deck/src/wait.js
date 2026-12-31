/* wait.js : a browser lets nothing sound before somebody has touched the page, and this show begins with a sound. So the web version waits for a hand, in the dark: an ember breathes there where the eye of the horse is about to
 * open. A key or a click, whichever it is, begins the show and does nothing else. In PowerPoint there is no such rule, and nobody waits.
 *
 * The version for the net (deck.mjs hosted) begins with the same ember, before its pictures and films have come: a ring of light closes around it, as far as they are here, and words below it say how far: on a slow telephone a minute can pass, and a dark screen without a word looks as if nothing came. When it is closed, the words ask for a hand. */
export const LOOK = `#wait{--u:min(calc(100vw/1280),calc(100vh/720));position:fixed;inset:0;z-index:100002;background:#000;cursor:pointer;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;touch-action:none}
#wait i{position:absolute;left:50%;top:calc(50% - 6*var(--u));width:0;height:0;animation:wait 3.8s ease-in-out infinite alternate}
#wait i::before,#wait i::after{content:"";position:absolute;border-radius:50%;transform:translate(-50%,-50%)}
#wait i::before{width:max(150px,calc(260*var(--u)));height:max(150px,calc(260*var(--u)));background:radial-gradient(closest-side,rgba(255,112,30,.2),rgba(255,80,10,.07) 45%,rgba(255,60,0,0))}
#wait i::after{width:max(13px,calc(20*var(--u)));height:max(13px,calc(20*var(--u)));background:radial-gradient(closest-side,#fff0cf 0,#ffc069 22%,rgba(255,122,32,.75) 42%,rgba(255,70,0,0))}
#wait p{position:absolute;left:0;right:0;top:calc(50% + max(44px,74*var(--u)));margin:0;text-align:center;font-family:Sans,'Malgun Gothic','Apple SD Gothic Neo',sans-serif;font-weight:500;font-size:max(17px,calc(20*var(--u)));line-height:1.3;letter-spacing:.02em;color:#e9d9c3;opacity:0;animation:words 1.4s .5s ease-out forwards}
#wait svg{position:absolute;left:50%;top:calc(50% - 6*var(--u));width:max(104px,calc(150*var(--u)));height:max(104px,calc(150*var(--u)));transform:translate(-50%,-50%) rotate(-90deg);overflow:visible;fill:none;stroke-width:1.5;transition:opacity 1.2s}
#wait svg circle{stroke:rgba(255,176,104,.15)}
#wait svg .on{stroke:#ffb870;stroke-dasharray:1 1;stroke-dashoffset:var(--open,1);transition:stroke-dashoffset .45s cubic-bezier(.3,.6,.35,1);filter:drop-shadow(0 0 3px rgba(255,120,40,.75))}
#wait svg+i+p{top:calc(50% + max(76px,104*var(--u)))}
#wait.load{cursor:default}#wait.load p{animation:none;opacity:.78}#wait.full svg{opacity:.42}
#wait.go{background:none;pointer-events:none}#wait.go i,#wait.go svg{animation:none;opacity:0;transition:opacity .3s ease-out,transform .3s ease-out}#wait.go i{transform:scale(1.8)}#wait.go svg{transform:translate(-50%,-50%) rotate(-90deg) scale(1.5)}#wait.go p{animation:none;opacity:0}#wait.slow{background:transparent;transition:background .6s ease-out}
@keyframes wait{from{opacity:.42;transform:scale(.82)}to{opacity:1;transform:scale(1.12)}}@keyframes words{to{opacity:.52}}
@media (prefers-reduced-motion:reduce){#wait i{animation:none}}`;
const START = '눌러서 시작', AGAIN = '눌러서 다시 받기', COMES = '불러오는 중', words = t => `<i></i><p>${t}</p>`;
/** what the version for the net has in its page from the first line on (deck.mjs) */
export const FIRST = `<div id="wait" class="load" role="button" aria-label="받는 중"><svg viewBox="-50 -50 100 100" aria-hidden="true"><circle r="49"/><circle class="on" r="49" pathLength="1"/></svg>${words(COMES)}</div>`;

const w = typeof window === 'undefined' ? null : window, H = w && w.__host || null, TOOL = w && navigator.webdriver && !/[?&]wait\b/.test(location.search);
/** whatever else the page does with a key, a click or a finger, it does not do it now. on(e): it may count as the hand that is waited for */
const ALL = ['keydown', 'keyup', 'pointerdown', 'pointerup', 'mousedown', 'mouseup', 'click', 'dblclick', 'contextmenu', 'touchstart', 'touchend', 'wheel'];
function guard(on) {
  const take = e => {
    const key = e.type === 'keydown'; if (key && (e.ctrlKey || e.metaKey || e.altKey || /^(Shift|Control|Alt|Meta|CapsLock|NumLock|ScrollLock|ContextMenu|Escape|PrintScreen|F\d+|Dead|Unidentified)$/.test(e.key))) return;
    e.stopImmediatePropagation(); if (key) e.preventDefault(); if (key || /^(pointerdown|mousedown|touchend|click)$/.test(e.type)) on(e);
  };
  for (const k of ALL) w.addEventListener(k, take, { capture: true, passive: false }); return () => { for (const k of ALL) w.removeEventListener(k, take, true); };
}
/** it lies in the page already: the ring follows what has come, and nothing else moves */
let box = H && document.getElementById('wait'), hands = null, free = null;
const ring = u => { if (box) box.style.setProperty('--open', (1 - u).toFixed(4)); }, say = t => { box.querySelector('p').textContent = t; box.setAttribute('aria-label', t); };
if (box) { free = guard(e => { if (hands) hands(e); else if (H.waits() && e.type !== 'pointerdown' && e.type !== 'mousedown') { box.className = 'load'; H.again(); } }); H.on = u => { ring(u * .95); if (!hands && box.className === 'load') box.querySelector('p').textContent = `${COMES} ${Math.min(99, Math.floor(u * 100))}%`; }; H.on(H.part()); H.lost = () => { if (!hands) { say(AGAIN); box.className = ''; } }; if (H.waits()) H.lost(); }

/** N: the sound. n: the page with which it all begins. Fulfilled when the show may begin; at once where it may sound already, where there is nothing to be heard, and for the tools that photograph the deck (?wait: they wait, too).
 * The version for the net always waits: for the rest of its material, and for a hand (a finger also opens the whole screen for it) */
export async function hand(N, on, n = 1) {
  if (!H && (TOOL || !N || await N.may(250))) return; on(); let css = null;
  if (H) { await H.all; ring(1); if (TOOL) { free(); box.remove(); return; } await new Promise(r => setTimeout(r, 520)); say(START); box.className = 'full'; }
  else { box = document.createElement('div'); css = document.createElement('style'); css.textContent = LOOK; box.id = 'wait'; box.setAttribute('role', 'button'); box.innerHTML = words(START); box.setAttribute('aria-label', START); document.head.appendChild(css); document.body.appendChild(box); free = guard(e => { if (hands) hands(e); }); }
  await new Promise(done => {
    let gone = false; const go = () => { if (gone) return; gone = true; box.className = n === 1 ? 'go' : 'go slow'; done(); setTimeout(() => { free(); box.remove(); if (css) css.remove(); }, n === 1 ? 420 : 700); };
    hands = e => {
      if (gone || H && e.type === 'pointerdown' && e.pointerType === 'touch') return; if (H && e.type === 'touchend') whole(); if (N) N.wake().then(() => N.may(0)).then(ok => { if (ok) go(); });
      if (e.type !== 'pointerdown' && e.type !== 'mousedown') setTimeout(go, 350);   // (a finger counts when it is lifted: only then the browser lets the sound out. And if there is no sound at all, the show begins all the same. N is missing where nothing can be drawn: then only the finished pictures are shown)
    };
  });
}
/** a telephone: without the bars of the browser, where it allows that */
function whole() { const d = document.documentElement, f = d.requestFullscreen || d.webkitRequestFullscreen; if (f && !document.fullscreenElement) try { const p = f.call(d, { navigationUI: 'hide' }); if (p && p.catch) p.catch(() => 0); } catch { } }
