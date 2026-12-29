/* The end of every page: talks to its host, which is the VBA module modInline in PowerPoint for Windows (WebView2
   messages) or the viewer around the page in the web version. */
(() => {
  const { Event, CustomEvent, __ihTime: time, __ihGo: step } = window, { setTimeout, setInterval, clearTimeout, requestAnimationFrame } = window.__ihOwn, wv = window.__ihWv, up = window.__ihUp, web = !wv && up !== window, api = window.pptHtml, root = document.documentElement;
  document.currentScript?.remove();             // the last element of the page is one of its own
  const send = window.__ihSend = (c, more) => {
    try { if (wv) wv.postMessage(more === undefined ? c : c + "\n" + more); else if (web) up.postMessage({ ppthtml: 1, cmd: c }, "*"); } catch {}
  };
  api.host = wv ? "powerpoint" : web ? "web" : "preview";
  api.deck = window.__ihDeck || null;
  const deck = api.deck || {}, key = "ppthtml:" + (deck.id || document.title) + ":" + (deck.n || 0), inFile = api.loadState;
  if (wv) api.saveState = x => send("save", encodeURIComponent(x || ""));
  else {
    api.loadState = () => { let v = null; try { v = localStorage.getItem(key); } catch {} return v === null ? inFile() : v === "-" ? "" : v; };
    api.saveState = x => { try { if (x || window.__ihState) localStorage.setItem(key, x || "-"); else localStorage.removeItem(key); } catch {} };
  }
  // Elements as PowerPoint shapes: on the slide of this page ("here", the default), on a new slide after it ("new") or on
  // slide n. The answer comes as the event "pptshapes" (detail: { ok, text }).
  api.addShapes = (d, to) => {
    try {
      let o = typeof d === "string" ? JSON.parse(d) : d;
      if (!wv || !o || typeof o !== "object") return false;
      o = Array.isArray(o) ? { items: o } : { ...o };
      if (to != null) o.to = String(to);
      send("shapes", JSON.stringify(o));
      return true;
    } catch { return false; }
  };
  // PowerPoint shapes above this page on its slide: the host hands over one picture of them ("file|left|top|width|height",
  // in percent of the page). It lies over the page; the pointer goes through it.
  const over = v => {
    const p = String(v || "").split("|");
    document.getElementById("ihOver")?.remove();
    if (p.length < 5) return;
    const box = document.createElement("div"), img = document.createElement("img"), flat = "margin:0;padding:0;border:0;pointer-events:none;";
    box.id = "ihOver"; box.setAttribute("data-noshape", ""); box.setAttribute("aria-hidden", "true"); img.alt = "";
    box.style.cssText = flat + "position:fixed;left:0;top:0;width:100vw;height:100vh;overflow:hidden;z-index:2147483600;background:none;transform:none;opacity:1;visibility:visible";
    img.style.cssText = flat + "position:absolute;left:" + parseFloat(p[1]) + "%;top:" + parseFloat(p[2]) + "%;width:" + parseFloat(p[3]) + "%;height:" + parseFloat(p[4]) + "%;max-width:none;max-height:none;min-width:0;min-height:0";
    img.src = p[0];
    box.appendChild(img); root.appendChild(box);
  };
  over(window.__ihOver);
  // frames per second, for the show test: __ihFps(true) starts, __ihFps() gives "fps|longest frame|slow frames|frames"
  let run = null;
  const count = t => {
    if (!run) return;
    if (run.n) { const d = t - run.last; run.max = Math.max(run.max, d); if (d > 34) run.slow++; } else run.from = t;
    run.last = t; run.n++;
    requestAnimationFrame(count);
  };
  window.__ihFps = start => {
    if (start) { run = { n: 0, from: 0, last: 0, max: 0, slow: 0 }; requestAnimationFrame(count); return "started"; }
    const r = run; run = null;
    return !r || r.n < 3 ? "0|0|0|0" : Math.round((r.n - 1) * 1000 / (r.last - r.from)) + "|" + Math.round(r.max) + "|" + r.slow + "|" + r.n;
  };
  const tellErr = () => send("err", window.__ihErr.join(" | ").slice(0, 600));
  addEventListener("error", () => setTimeout(tellErr, 0), true);
  addEventListener("unhandledrejection", e => {
    window.__ihErr.push("promise: " + (e.reason && e.reason.message || e.reason));
    root.setAttribute("data-ih-err", window.__ihErr.join(" | "));
    tellErr();
  });
  // the browser's own shortcuts are off in the slide show: reload, find, print, zoom, history
  if (!web) addEventListener("keydown", e => {
    const k = e.keyCode;
    if ([114, 116, 118, 123].includes(k) || e.ctrlKey && [48, 70, 71, 72, 74, 79, 80, 82, 83, 85, 107, 109, 187, 189].includes(k) || e.altKey && (k === 37 || k === 39)) e.preventDefault();
  }, true);
  const fire = (hook, name) => { try { if (typeof window[hook] === "function") window[hook](); } catch {} window.dispatchEvent(new Event(name)); };
  const { __ihFree: free, __ihMedia: media, __ihDraws: draws = () => {} } = window, drawn = then => { let n = 0; (function f() { if (++n > 3) then(); else requestAnimationFrame(f); })(); };
  const quiet = () => { window.__ihOn = false; for (const m of media()) if (!m.paused || m.autoplay) { m.__ihResume = true; m.autoplay = false; m.pause(); } };
  let first = null;
  const onShow = () => {
    first?.focus(); first = null;
    free();
    window.__ihOn = true;
    time?.begin();
    draws(true);
    step?.begin();
    for (const m of media()) if (m.__ihResume) { m.__ihResume = false; m.play()?.catch(() => {}); }
    fire("pptHtmlOnShow", "pptshow");
  };
  const onHide = () => { fire("pptHtmlOnHide", "ppthide"); quiet(); draws(false); };        // what the page stops itself it starts itself
  if (!window.__ihOn) quiet();
  window.__ihReplay = () => fire("pptHtmlOnShow", "pptshow");
  let shown = false;
  const hear = c => {
    if (/^(show|hide)$/.test(c)) { shown = c === "show"; if (!step) shown ? onShow() : onHide(); else there.then(() => { if (window.__ihOn !== shown) shown ? onShow() : onHide(); }); }
    else if (typeof c !== "string") return;
    else if (c.startsWith("over:")) over(c.slice(5));
    else if (c.startsWith("shapes:")) window.dispatchEvent(new CustomEvent("pptshapes", { detail: { ok: c.startsWith("shapes:ok"), text: c.slice(7) } }));
    else if (c === "warm") drawn(() => send("warm"));       // the view was just made visible beside the slide: it says so once it has drawn
  };
  if (wv) {
    wv.addEventListener("message", e => hear(e.data));
    const vp = () => send("vp", innerWidth + "x" + innerHeight + "|" + (window.visualViewport ? visualViewport.width : innerWidth));
    addEventListener("resize", vp);
    setInterval(() => send("tick"), 400);
    vp();
  } else if (web) {
    addEventListener("message", e => { if (e.data && e.data.ppthtml === 1) hear(e.data.cmd); });
    // a page that waits does not take the keyboard from the slide on screen: the viewer gives it back
    const mine = () => { if (!window.__ihOn && document.hasFocus()) { first = document.activeElement; send("focus"); } };
    addEventListener("focusin", mine, true);
    mine();
  }
  document.body.setAttribute("data-ih-ready", "1");
  if (window.__ihErr.length) tellErr();
  // The fonts in the page are read before it says that it is ready: a view that is not on screen lays nothing out, so
  // they would not load by themselves.
  let late = 0;
  const ready = () => {
    if (!late) return;
    clearTimeout(late); late = 0; send("ready");
    // a page that loads itself again on its slide (a button "once more") gets no second "show" from PowerPoint
    if (wv && !time.hidden() && performance.getEntriesByType("navigation")[0]?.type === "reload") onShow();
  };
  late = setTimeout(ready, step ? 9000 : 900);
  const read = Promise.all([...document.fonts || []].map(f => f.load().catch(() => {})));
  // one slide of a whole deck goes there first (step.js)
  const there = !step ? read : new Promise(done => addEventListener("load", () => read.then(() => setTimeout(() => step.walk().then(done)))));
  there.then(ready);
  if (time) addEventListener("load", () => there.then(() => setTimeout(time.ready)));
})();
