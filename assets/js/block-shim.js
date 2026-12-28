/* The start of a page in a content block of PowerPoint: what the Windows host does for a page is done here by the page
   itself. All of it was measured in PowerPoint for Mac 16.115 (references/mac-powerpoint.md).
   B: { key (saved state), width (of the area in points), aware (the page listens to pptshow), fonts } */
(B => {
  if (window.pptHtml) return;
  const doc = document, native = window.requestAnimationFrame.bind(window), hidden = () => doc.visibilityState === "hidden";
  const office = !!(window.chrome && chrome.webview) && /\.resources\.office\.net$/i.test(location.hostname);
  const wide = Object.getOwnPropertyDescriptor(window, "innerWidth") || Object.getOwnPropertyDescriptor(Window.prototype, "innerWidth");
  const width = () => { const w = wide.get.call(window), v = window.visualViewport; return v && Math.abs(v.scale - 1) < .001 && Math.abs(v.width - w) < 1.5 ? v.width : w; };

  // The policy of the block refuses every font with an address, also one inside the page. A font made of its bytes has none.
  for (const [family, data, how] of B.fonts) try {
    const text = atob(data), bytes = new Uint8Array(text.length);
    for (let i = text.length; i--;) bytes[i] = text.charCodeAt(i);
    const font = new FontFace(family, bytes, how);
    doc.fonts.add(font); font.load().catch(() => {});
  } catch (e) { console.error("font " + family + ": " + e); }

  // ---- Where the block is. In the editing view (a picture of the slide lies over it there) its page rests: it is as wide
  // as its area in points, to the digit; in the show it is a little wider. PowerPoint for Windows tells it by the window.
  // The page of the next slide is loaded unseen during a show, and sees a screen without menu bar and dock.
  let state = "", started = false;
  const ahead = hidden() && !screen.availTop && screen.availHeight === screen.height;
  const inShow = () => office ? outerWidth >= .8 * screen.width || outerHeight >= .8 * screen.height : ahead || Math.abs(width() - B.width) > .3;
  const hold = doc.createElement("style");
  hold.textContent = "*,*::before,*::after{animation-play-state:paused!important}";
  let held = [];
  const rest = () => {
    (doc.head || doc.documentElement).appendChild(hold);
    held = [...held, ...doc.getAnimations().filter(a => a.playState === "running")];
    held.forEach(a => a.pause());
    doc.querySelectorAll("video,audio").forEach(m => { if (!m.paused) { m.pause(); held.push(m); } });
  };
  const wake = () => { hold.remove(); held.splice(0).forEach(x => { try { x.play()?.catch?.(() => {}); } catch {} }); };

  // A page that is busy in the moment it first comes to the screen may never get a picture: WebKit drops the first signal
  // of the screen while the page has not been idle. So one request always waits while nobody sees the page, and nothing
  // that takes time runs before the first picture.
  let fresh = true;
  const line = [], awake = () => { if (fresh) { fresh = false; line.splice(0).forEach(f => f()); } };
  const quiet = f => { if (!fresh) return f(); line.push(f); native(awake); setTimeout(awake, 700); };
  const ask = () => native(() => { if (hidden()) ask(); });
  if (hidden()) ask();

  // ---- requestAnimationFrame. A block nobody has clicked gets every second picture only; a ResizeObserver is served with
  // every one, so an element out of sight changes its width each time. Should that ever stop, the slow way goes on.
  let list = new Map(), id = 0, last = 0, even = 0, step = 16.7, spot = null, seen = 0, next = 0, beating = false;
  const port = new MessageChannel();
  // the clock of a page there counts whole milliseconds: the pictures come at even steps all the same
  const stamp = t => {
    const d = t - last;
    last = t;
    if (d > 4 && d < 40) step += (d - step) * .1;
    const off = t - even - step;
    return even = Math.abs(off) > step * .6 ? Math.max(even, t) : even + step + off * .1;
  };
  const serve = () => {
    if (state !== "show") return;
    const t = stamp(performance.now()), all = list;
    list = new Map();
    all.forEach(f => { try { f(t); } catch (e) { setTimeout(() => { throw e; }); } });
  };
  const run = () => {
    if (!list.size || state !== "show") return;
    port.port2.postMessage(0);
    if (!beating) { beating = true; native(() => { beating = false; if (performance.now() - last > 60) serve(); run(); }); }
  };
  port.port1.onmessage = () => {
    if (!spot) {
      spot = doc.createElement("i");
      spot.style.cssText = "position:fixed;left:-60px;top:0;width:10px;height:4px;visibility:hidden;pointer-events:none";
      doc.documentElement.appendChild(spot);
      new ResizeObserver(() => { seen = next; serve(); run(); }).observe(spot);
    }
    next = seen ^ 1;                    // always another width than the one that was seen last
    spot.style.width = 10 + next + "px";
  };
  if (!office) {
    window.requestAnimationFrame = f => { list.set(++id, f); if (list.size === 1) run(); return id; };
    window.cancelAnimationFrame = n => { list.delete(n); };
  }

  const fire = (hook, name) => { try { if (typeof window[hook] === "function") window[hook](); } catch (e) { console.error(e); } window.dispatchEvent(new Event(name)); };
  const enter = () => {
    if (state === "show") return;
    state = "show";
    quiet(() => {
      if (state !== "show") return;
      wake();
      loaded();
      started = true;
      fire("pptHtmlOnShow", "pptshow");
      run();
    });
  };
  const leave = to => {
    const was = state;
    if (was === to) return;
    state = to;
    if (was === "show" || office) fire("pptHtmlOnHide", "ppthide");
    rest();
  };
  const look = () => { if (hidden()) leave("gone"); else if (width() < 40 && !office) setTimeout(look, 60); else if (inShow()) enter(); else leave("edit"); };

  // ---- PowerPoint for Mac writes the page in after its own document has loaded: no DOMContentLoaded and no load event
  // comes any more. The page's own handlers of the two are called once: at once when the page has a pptshow handler for
  // what the audience is to see, otherwise when its slide comes up.
  const late = doc.readyState === "complete", early = window.onload, wait = [], add = EventTarget.prototype.addEventListener, drop = EventTarget.prototype.removeEventListener;
  let done = !late, doneAt = 0;
  const call = ([target, type, f]) => {
    const e = new Event(type);
    Object.defineProperty(e, "target", { value: target }); Object.defineProperty(e, "currentTarget", { value: target });
    try { if (typeof f === "function") f.call(target, e); else f.handleEvent(e); } catch (x) { setTimeout(() => { throw x; }); }
  };
  function loaded() {
    if (done) return;
    done = true; doneAt = Date.now();
    for (const type of ["DOMContentLoaded", "load"]) wait.filter(x => x[1] === type).forEach(call);
    // <body onload> counts too, also when it was there before this script (block-stage.js says so)
    if (typeof window.onload === "function" && (window.onload !== early || window.__pphtmlOnload)) call([window, "load", window.onload]);
  }
  for (const target of [doc, window]) {
    target.addEventListener = (type, f, how) => {
      add.call(target, type, f, how);
      if (!f) return;
      if (late && (type === "DOMContentLoaded" || type === "load" && target === window)) { if (!done) wait.push([target, type, f]); else if (Date.now() - doneAt < 2000) setTimeout(call, 0, [target, type, f]); }
      if (type === "pptshow" && target === window && started && state === "show") setTimeout(call, 0, [target, type, f]);
    };
    target.removeEventListener = (type, f, how) => { drop.call(target, type, f, how); const i = wait.findIndex(x => x[0] === target && x[1] === type && x[2] === f); if (i >= 0) wait.splice(i, 1); };
  }
  let onShow = window.pptHtmlOnShow;
  Object.defineProperty(window, "pptHtmlOnShow", { configurable: true, get: () => onShow, set: f => { onShow = f; if (started && state === "show" && typeof f === "function") setTimeout(f, 0); } });

  // ---- what a page may call
  let state0 = null, tipBox = null, tipTime = 0;
  const store = () => { try { return window.localStorage; } catch { return null; } }, key = "ppthtml:" + B.key;
  // A block cannot change the slide. A key or a button of the page that wants to says how it is done instead.
  const tip = () => {
    if (!tipBox) {
      tipBox = doc.createElement("div");
      tipBox.setAttribute("data-pphtml-tip", "");
      tipBox.style.cssText = "position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:2147483647;padding:10px 18px;border-radius:10px;background:rgba(17,24,39,.92);color:#fff;font:600 17px/1.35 -apple-system,system-ui,sans-serif;text-align:center;pointer-events:none;transition:opacity .25s;opacity:0";
      tipBox.innerHTML = "Esc를 누른 뒤 →로 넘기세요<br><span style=\"font-weight:500;font-size:14px;opacity:.8\">Press Esc, then → to change slides</span>";
      doc.documentElement.appendChild(tipBox);
    }
    tipBox.style.opacity = 1;
    clearTimeout(tipTime);
    tipTime = setTimeout(() => { tipBox.style.opacity = 0; }, 2600);
  };
  window.pptHtml = {
    host: "native", engine: "modern", keepKeys: false, deck: null, next: tip, prev: tip, gotoSlide: tip, addShapes: () => false,
    saveState(x) { state0 = String(x || ""); try { store().setItem(key, state0 || "-"); } catch {} },
    loadState() {
      if (state0 === null) { try { state0 = store().getItem(key); } catch {} if (state0 === "-") state0 = ""; else if (state0 === null) try { state0 = decodeURIComponent(window.__ihState || ""); } catch { state0 = ""; } }
      return state0;
    }
  };
  // PowerPoint takes the keys back on Esc, but not from a control that holds them
  add.call(doc, "keydown", e => { const a = doc.activeElement; if (e.key === "Escape" && a && a !== doc.body) a.blur(); }, true);
  add.call(doc, "pointerup", e => { const t = e.target; if (t.tagName === "INPUT" && /^(range|checkbox|radio|color)$/.test(t.type)) setTimeout(() => t.blur(), 0); }, true);

  rest();
  for (const type of ["pointerdown", "keydown", "wheel"]) add.call(window, type, () => { if (state === "edit") enter(); }, true);
  add.call(doc, "visibilitychange", look);
  add.call(window, "resize", look);
  if (office) setInterval(look, 500);
  // after the page's own scripts
  setTimeout(() => {
    ihKeys(window.pptHtml, c => { if (c !== "key27") tip(); return false; }, false);
    if (B.aware) loaded();
    look();
  }, 0);
})(__BLOCK__);
