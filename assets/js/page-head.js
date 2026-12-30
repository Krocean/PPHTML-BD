/* The start of every page: the way to the host, and what a page may call (window.pptHtml). keys.js stands before it. */
(() => {
  window.__ihErr = [];
  // taken before any script of the page runs: a page may have a global of its own named chrome or parent
  let host = null;
  try { host = window.chrome && window.chrome.webview || null; } catch {}
  Object.defineProperties(window, { __ihWv: { value: host }, __ihUp: { value: window.parent } });
  // On a 4K screen the page is shown at three pixels per CSS pixel. A canvas that follows that has 8 million pixels to
  // draw per frame; with two it looks the same from a seat and costs less than half.
  const ratio = Object.getOwnPropertyDescriptor(window, "devicePixelRatio");
  if (ratio && ratio.get) Object.defineProperty(window, "devicePixelRatio", { configurable: true, enumerable: true, get: () => Math.min(2, ratio.get.call(window)), set: ratio.set });
  window.onerror = (text, _, line) => {
    window.__ihErr.push(text + " (line " + line + ")");
    document.documentElement.setAttribute("data-ih-err", window.__ihErr.join(" | "));
    return true;
  };
  const say = c => window.__ihSend && window.__ihSend(c);
  window.pptHtml = {
    host: "", engine: "modern", keepKeys: false, deck: null,
    loadState() { try { return window.__ihState ? decodeURIComponent(window.__ihState) : ""; } catch { return ""; } },
    saveState() {}, addShapes() { return false; },
    next() { say("next"); }, prev() { say("prev"); }, gotoSlide(n) { n = parseInt(n, 10); if (n > 0) say("goto" + n); }
  };
  // A page that waits for its slide is still (page-tail.js lets it go): its sound and video, and until it is on screen for the first
  // time its clock (time.js), what comes in when it is seen, and its CSS animations, also in the root of an element.
  const alone = window.__ihOn = !host && window.parent === window, { play } = HTMLMediaElement.prototype, { attachShadow } = Element.prototype;
  const loose = new Set(), roots = [], parts = () => [document, ...roots.map(r => r.deref()).filter(Boolean)];
  let hold = null;
  window.__ihMedia = () => [...parts().flatMap(r => [...r.querySelectorAll("video,audio")]), ...loose];
  HTMLMediaElement.prototype.play = function () { if (!this.isConnected) loose.add(this); if (window.__ihOn) return play.call(this); this.__ihResume = true; return Promise.resolve(); };
  Element.prototype.attachShadow = function (how) { const r = attachShadow.call(this, how); roots.push(new WeakRef(r)); if (hold) r.adoptedStyleSheets = []; return r; };
  if (!alone && !window.__ihStep?.at && "adoptedStyleSheets" in document) {
    hold = new CSSStyleSheet();
    hold.replaceSync("*,*::before,*::after{animation-play-state:paused!important}");
    for (const P of [Document.prototype, ShadowRoot.prototype]) {
      const p = Object.getOwnPropertyDescriptor(P, "adoptedStyleSheets");
      Object.defineProperty(P, "adoptedStyleSheets", { ...p, set(list) { p.set.call(this, hold ? [...list, hold] : list); } });
    }
    document.adoptedStyleSheets = [];
  }
  window.__ihFree = () => { const s = hold; hold = null; if (s) for (const r of parts()) r.adoptedStyleSheets = [...r.adoptedStyleSheets].filter(x => x !== s); };
  // The web version keeps the next slide and those that have been in hidden frames, which would go on drawing and take the time of
  // the one on screen. As in PowerPoint they get no pictures.
  const { setTimeout, setInterval, clearTimeout, requestAnimationFrame, IntersectionObserver } = window;
  window.__ihOwn = { setTimeout, setInterval, clearTimeout, requestAnimationFrame };
  if (!alone) {
    let draws = false, asked = false;
    const ask = () => { if (draws && !asked && time.wants()) { asked = true; requestAnimationFrame(t => { asked = false; if (draws) time.serve(t); }); } }, time = window.__ihTime = ihTime(ask);
    Object.assign(window, { setTimeout: time.setTimeout, setInterval: time.setInterval, clearTimeout: time.clear, clearInterval: time.clear, requestAnimationFrame: time.request, cancelAnimationFrame: time.cancel });
    // A worker that has a canvas of the page draws by pictures of its own (confetti!): what it is told after it got the canvas waits for the slide.
    const { postMessage } = Worker.prototype, painters = new WeakSet();
    Worker.prototype.postMessage = function (...a) {
      const tell = () => postMessage.apply(this, a);
      if (painters.has(this)) return time.then(tell);
      if ([a[1]?.transfer || a[1]].flat().some(x => x instanceof OffscreenCanvas)) painters.add(this);
      tell();
    };
    window.IntersectionObserver = class extends IntersectionObserver { constructor(f, how) { super((...a) => time.then(() => f.apply(a[1], a)), how); } };
    window.__ihDraws = on => { draws = on; ask(); };
    if (window.__ihStep) ihStep(window.__ihStep, time);
    addEventListener("DOMContentLoaded", time.settle, { once: true, capture: true });
  }
  ihKeys(window.pptHtml, say, !!host || alone);
})();
