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
  // a page in the web version cannot change its address: its history goes on without one
  for (const k of ["pushState", "replaceState"]) { const was = history[k]; history[k] = function (state, title, url) { try { was.call(this, state, title, url); } catch { was.call(this, state, title); } }; }
  // sound and video of a page that waits for its slide wait with it
  const play = HTMLMediaElement.prototype.play, loose = window.__ihLoose = new Set();
  window.__ihOn = !host && window.parent === window;
  HTMLMediaElement.prototype.play = function () { if (!this.isConnected) loose.add(this); if (window.__ihOn) return play.call(this); this.__ihResume = true; return Promise.resolve(); };
  // in the slide show the CSS animations of a page wait until its slide is on screen for the first time
  if (host) {
    const hold = new CSSStyleSheet(), free = window.__ihFree = () => { document.adoptedStyleSheets = [...document.adoptedStyleSheets].filter(s => s !== hold); };
    hold.replaceSync("*,*::before,*::after{animation-play-state:paused!important}");
    document.adoptedStyleSheets = [hold];
    setTimeout(free, 20000);
  }
  ihKeys(window.pptHtml, say, !!host || window.parent === window);
})();
