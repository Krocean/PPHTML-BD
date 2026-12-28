/* The start of every page: the way to the host, and what a page may call (window.pptHtml). */
window.__ihErr = [];
(() => {
  // taken before any script of the page runs: a page may have a global of its own named chrome
  let host = null;
  try { host = window.chrome && window.chrome.webview || null; } catch {}
  Object.defineProperty(window, "__ihWv", { value: host });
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
  // sound and video of a page that waits for its slide wait with it
  const play = HTMLMediaElement.prototype.play;
  window.__ihOn = !host && window.parent === window;
  HTMLMediaElement.prototype.play = function () { if (window.__ihOn) return play.call(this); this.__ihResume = true; return Promise.resolve(); };
  // in the slide show the CSS animations of a page wait until its slide is on screen for the first time
  if (host) {
    const hold = document.createElement("style");
    hold.id = "ihHold";
    hold.textContent = "*,*::before,*::after{animation-play-state:paused!important}";
    document.head.appendChild(hold);
    setTimeout(() => hold.remove(), 20000);
  }
})();
