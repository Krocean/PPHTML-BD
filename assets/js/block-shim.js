/* The start of a page in a content block of PowerPoint: what the Windows host does for a page is done here by the page
   itself. All of it was measured in PowerPoint for Mac 16.115 (references/mac-powerpoint.md).
   B: { deck (id, n, total), area (left, top, width, height) and slide (width, height) in points, fonts } */
(B => {
  if (window.pptHtml) return;
  const { screen, performance, parent, Event, Map, Set } = window, clock = performance.now.bind(performance), doc = document, root = doc.documentElement, native = window.requestAnimationFrame.bind(window), hidden = Object.getOwnPropertyDescriptor(Document.prototype, "hidden").get.bind(doc);
  const quirks = doc.compatMode === "BackCompat", office = !!(window.chrome && chrome.webview) && /\.resources\.office\.net$/i.test(location.hostname);
  const wide = Object.getOwnPropertyDescriptor(window, "innerWidth") || Object.getOwnPropertyDescriptor(Window.prototype, "innerWidth");
  const v = window.visualViewport, width = () => { const w = wide.get.call(window); return v && Math.abs(v.scale - 1) < .001 && Math.abs(v.width - w) < 1.5 ? v.width : w; };

  // The policy of the block refuses every font with an address, also one inside the page. A font made of its bytes has none:
  // those the builder has found, one that a script makes, and those in a style that comes later.
  const raw = data => { const text = atob(data), bytes = new Uint8Array(text.length); for (let i = text.length; i--;) bytes[i] = text.charCodeAt(i); return bytes; };
  window.FontFace = new Proxy(FontFace, { construct(T, [family, from, how]) { const m = /url\(["']?data:[^,]*;base64,([\w+/=]+)/i.exec(from); return new T(family, m ? raw(m[1]) : from, how); } });
  const face = (...a) => { try { const font = new FontFace(...a); doc.fonts.add(font); font.load().catch(() => {}); } catch (e) { console.error("font " + a[0] + ": " + e); } };
  B.fonts.forEach(([family, data, how]) => face(family, raw(data), how));
  const had = new Set(), faces = sheet => {
    for (const { type, style } of sheet.sheet?.cssRules || []) if (type === 5) {
      const [family, src, weight, slant, range] = ["font-family", "src", "font-weight", "font-style", "unicode-range"].map(k => style.getPropertyValue(k)), id = [family, weight, slant, range, src.length, src.slice(-60)].join();
      if (!had.has(id)) face(family.replace(/^["']|["']$/g, ""), src, { weight: weight || "normal", style: slant || "normal", unicodeRange: range || "U+0-10FFFF" });
      had.add(id);
    }
  };

  // ---- Where the block is. "gone": nobody sees it. "show": it has its whole part of the screen (covers; PowerPoint for Windows tells it by
  // the window). "edit": the editing view, in which the page waits, so its entrance is there for the audience. "window": a click has woken it
  // there, or the show is a smaller one: there a page has been ready long before it is seen, or gets another size than it had at first.
  let state = "gone", begun = 0, started = false, woken = false, idle = 0, held = [], covers = 0, first = 0, since = 0, full = false;
  const live = () => state === "show" || state === "window";
  const where = () => {
    if (hidden()) return "gone";
    if (office ? outerWidth >= .8 * screen.width || outerHeight >= .8 * screen.height : covers > .9) { full = true; woken = false; return "show"; }
    since ||= clock();
    if (clock() - since < 1000) first = covers;
    if (!office && !full && (begun && since - begun > 500 || Math.abs(covers - first) > .02)) woken = true;
    return woken ? "window" : "edit";
  };
  // Something lies over the page until it has begun, from the first moment on (LID in block.py): once a page has been drawn, nothing
  // behind it is seen. A page that waits (the editing view, the next slide beside the notes) has the picture of the finished one there. Who
  // turns to a page before it is there sees that, too (B.look), or the colour of its ground: an entrance must not begin with its end.
  let lid;
  const cover = (on, seen) => {
    const first = !lid && doc.querySelector("[data-pphtml-lid]");
    if (first) {
      lid = doc.createElement("pphtml-i");
      lid.style.cssText = first.style.cssText;
      lid.attachShadow({ mode: "closed" }).append(first.firstChild);           // no picture for the scripts of the page
      first.remove();
    }
    if (lid) { lid.style.setProperty("--pphtml-seen", seen ? "visible" : "hidden"); on ? lid.parentNode || root.append(lid) : lid.remove(); }
  };
  const sheet = (text, place = doc.head || root) => place.appendChild(Object.assign(doc.createElement("style"), { textContent: "*,*::before,*::after{" + text + "!important}", __pphtml: true }));
  let hold = null;
  const rest = () => {
    hold = hold || sheet("animation-play-state:paused");
    held = [...held, ...time.moving().filter(a => a.playState === "running")];
    held.forEach(a => a.pause());
    doc.querySelectorAll("video,audio").forEach(m => { if (!m.paused || m.autoplay) { m.autoplay = false; m.pause(); held.push(m); } });
  };
  // (play() would begin once more what has come to its end meanwhile)
  const wake = () => { hold?.remove(); hold = null; held.splice(0).forEach(x => { try { if (x.currentTime >= x.effect?.getComputedTiming().endTime) x.finish(); else if (x.playState !== "idle") x.play()?.catch?.(() => {}); } catch {} }); };
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { if (live()) return play.call(this); if (!held.includes(this)) held.push(this); return Promise.resolve(); };

  // Where a page of W x H px stands in its block: [left, top, scale]. In a show that fills the screen (z: pixels per point) the block
  // reaches over its area: each edge goes out to a whole pixel and by one more, in units of PowerPoint's zoom. Where the sum is
  // another, what the block has more than its area is on both sides alike. WebKit cuts a box to whole (Retina: half) pixels
  // before it scales it, 720 px at a zoom of 1.06 to 763: that still has to reach the edge.
  window.__pphtmlPlace = (W, H, zoom) => {
    const [left, top, wide, high] = B.area, [sw, sh] = B.slide, z = Math.min(screen.width / sw, screen.height / sh);
    const x = (screen.width - sw * z) / 2 + left * z, y = (screen.height - sh * z) / 2 + top * z, over = v => v - Math.floor(v + 1e-6) + 1;
    if (!width()) return [0, 0, wide / W];          // the page of the next slide waits in a window without a width, and has the scale of its show already
    covers = width() * zoom / wide / z;
    queueMicrotask(look);
    const more = width() * zoom - wide * z, exact = Math.abs(more - over(x) - over(-x - wide * z)) < .05;
    const cut = v => Math.floor(2 * v * zoom + 1e-6) / 2;
    return office || more < .5 || more > 5 ? [0, 0, width() / W] : [(exact ? over(x) : more / 2) / zoom, (exact ? over(y) : more / 2) / zoom, Math.max(wide * z / cut(W), high * z / cut(H))];
  };

  // A page that is busy in the moment it first comes to the screen may never get a picture: WebKit drops the first signal
  // of the screen while the page has not been idle. So one request always waits while nobody sees the page, and nothing
  // that takes time runs before the first picture.
  let fresh = true;
  const line = [], awake = () => { if (fresh) { fresh = false; line.splice(0).forEach(f => f()); } };
  const quiet = f => { if (!fresh) return f(); line.push(f); native(awake); setTimeout(awake, 700); };
  const ask = () => native(() => { if (hidden()) ask(); });
  if (hidden()) ask();

  // ---- The clock of the page (time.js). PowerPoint has nailed down these functions in its document: the scripts of the page call others
  // instead (scripts/block.py and __ihCode write Ih into their names, and __ihAt(location) where they set the address).
  // A block nobody has clicked gets every second picture only; a ResizeObserver is served with every one, so an element out of
  // sight changes its width each time. Should that ever stop, the slow way goes on.
  let last = 0, even = 0, step = 16.7, watched = false, seen = 0, next = 0, beating = false;
  const time = ihTime(() => run()), inner = window.__ihStep && ihStep(window.__ihStep, time);
  // the timers of the page that are still to come: with one it goes on by itself
  const due = new Set(), timer = (start, once) => (f, ...a) => { const n = start(typeof f === "function" ? (...x) => { if (once) due.delete(n); f(...x); } : f, ...a); due.add(n); return n; }, clear = n => { due.delete(+n); time.clear(n); };
  Object.assign(window, { IntersectionIhObserver: time.Observer, requestIhAnimationFrame: time.request, cancelIhAnimationFrame: time.cancel, setIhTimeout: timer(time.setTimeout, true), setIhInterval: timer(time.setInterval), clearIhTimeout: clear, clearIhInterval: clear });
  const port = new MessageChannel(), spot = root.appendChild(doc.createElement("pphtml-i"));
  spot.setAttribute("data-pphtml-spot", "");
  window.__ihCode = (text, bare) => text.replace(/__NAMES__/g, (all, verb, of, set) => verb ? verb + "Ih" : of === undefined || set && !of && !bare ? all : `__ihAt(${all})${set ? ".href" : ""}`);
  for (const { constructor: make } of [() => {}, async () => {}]) try {                    // also in code that a script makes of a text (Alpine)
    const names = a => a.map((x, i) => i < a.length - 1 ? x : __ihCode(String(x)));
    const value = make.prototype.constructor = new Proxy(make, { construct: (T, a, by) => Reflect.construct(T, names(a), by), apply: (T, _, a) => T(...names(a)) });
    if (make === Function) window.Function = value; else Object.defineProperty(make.prototype, "constructor", { value });
  } catch {}
  window.requestIdleCallback ||= f => setTimeout(f, 1, { didTimeout: false, timeRemaining: () => 8 });          // Safari has none
  window.cancelIdleCallback ||= clearTimeout;
  // the clock of a page there counts whole milliseconds: the pictures come at even steps all the same
  const stamp = t => {
    const d = t - last;
    last = t;
    if (d > 4 && d < 40) step += (d - step) * .1;
    const off = t - even - step;
    return even = Math.abs(off) > step * .6 ? Math.max(even, t) : even + step + off * .1;
  };
  const serve = () => { if (live()) { open(); time.serve(stamp(clock())); __pphtmlFrames(2); } };
  const run = () => {
    if (!time.wants() || !live()) return;
    if (!office) port.port2.postMessage(0);
    if (!beating) { beating = true; native(() => { beating = false; if (office || clock() - last > 60) serve(); run(); }); }
  };
  port.port1.onmessage = () => {
    if (!watched) { watched = true; new ResizeObserver(() => { seen = next; serve(); run(); }).observe(spot); }
    next = seen ^ 1;                    // always another width than the one that was seen last
    spot.style.width = 10 + next + "px";
  };

  const fire = (hook, name) => { try { if (typeof window[hook] === "function") window[hook](); } catch (e) { console.error(e); } window.dispatchEvent(new Event(name)); };
  // PowerPoint keeps the page for the next show; on Windows it is loaded anew. So after a while its entrance stands at the beginning again:
  // what the style sheets move, charts and drawings (time.js), what has moved once in its first seconds, and what a script has written again
  // and again then, numbers, letters, the styles of GSAP. That is played as a film, and where nothing else has moved also what has changed
  // a few times only, such as lines that come one by one. (The kit does all this itself.)
  let came = 0, enters = 0, from = 0, beat = 0, over = 0, size = 0, back = false, busy = false, copies = [], roll = [], boxes = [], home = null, reel = 0;
  const moves = new Map(), film = new Map(), OFF = "data-pphtml-off";
  // A place of the film: an attribute (none that loads or empties something), the letters of a text, the children of an element. The empty
  // letters that this script puts into lines are no part of the page.
  const plays = (n, k) => !/^data-pphtml/.test(k) && ("ownerSVGElement" in n || /^(class|style|hidden|value|placeholder|(data|aria)-.*)$/.test(k));
  const clean = s => s && s.replace(/[\u200b\ufeff]/g, ""), real = x => x.nodeType !== 3 || !x.data || clean(x.data);
  const told = (n, k) => k ? n.getAttribute(k) : n.nodeType === 1 ? [...n.childNodes].filter(real) : n.data;
  const same = (a, b) => Array.isArray(a) ? a.length === b.length && a.every((x, i) => x === b[i] || x.isEqualNode(b[i])) : clean(a) === clean(b);
  // An element that is there in the end stays where the scripts of the page have put it and look for it, only out of sight.
  const tell = (x, j) => {
    const [n, k, looks, i] = x, v = looks[x[3] = j][1], end = looks.at(-1)[1];
    if (k) return v === null ? n.removeAttribute(k) : n.setAttribute(k, v);
    if (n.nodeType !== 1) return n.data = v;
    for (const e of looks[i][1]) if (!v.includes(e)) e.nodeType === 1 && end.includes(e) ? e.setAttribute(OFF, "") : e.remove();
    let next = null;
    for (const e of [...v].reverse()) {
      e.removeAttribute?.(OFF);
      if (e.parentNode !== n || next && e.compareDocumentPosition(next) & 2) n.insertBefore(e, next);
      next = e;
    }
  };
  const note = list => {
    const t = clock() - from, was = new Map();
    if (over || t > 8000) return tape.disconnect();
    if (/^(pointer|mouse)/.test(window.event?.type)) return;          // a tip that follows the pointer
    for (const { target: n, type, attributeName, oldValue, addedNodes, removedNodes, previousSibling: left, nextSibling: right } of list.reverse()) {
      const k = attributeName || "", places = !k || plays(n, k) ? was.get(n) || was.set(n, {}).get(n) : {};
      if (type !== "childList") { places[k] = oldValue; continue; }
      const [put, out] = [addedNodes, removedNodes].map(x => [...x].filter(real)), v = places[k] ||= told(n, k);
      v.splice(put[0] ? v.indexOf(put[0]) : Math.max(v.indexOf(left) + 1, v.indexOf(right)), put.length, ...out);
      put.forEach(x => { size += x.getElementsByTagName?.("*").length || 0; });
    }
    for (const [n, places] of was) for (const k in places) {
      const v = told(n, k), all = film.get(n) || film.set(n, {}).get(n), looks = all[k] ||= [[-1, places[k]]];
      size += Array.isArray(v) ? v.length + 1 : 1;
      if (t < 50) { looks[0][1] = v; continue; }          // there with the first picture
      if (looks.at(-1)[0] === t) looks.pop();
      if (!same(looks.at(-1)[1], v)) looks.push([t, v]);
    }
    if (size > 6e4) { film.clear(); tape.disconnect(); }
  };
  const tape = new MutationObserver(note);
  // From the first touch on, or when it is left, a page is no more in its entrance; there it stands again before the next show. (What
  // stands at its end is there at every zoom, where its lines are some pixels higher.)
  const at = e => ({ left: e.scrollLeft, top: e.scrollTop && e.scrollTop + e.clientHeight > e.scrollHeight * .98 - 2 ? 1e9 : e.scrollTop, behavior: "instant" }), touched = () => { over ||= clock() - from; home ||= at(root); };
  // Where somebody has changed what an entrance had led to, a panel that was closed, it does not come in again.
  const led = a => { const { target: n, pseudoElement } = a.effect || {}, s = n?.isConnected && css(n, pseudoElement); return s ? Object.keys(a.effect.getKeyframes()[0] || {}).map(k => s[k]).join(" ").split(/(-?[\d.]+)/) : []; };
  const compare = hand => {
    if ([...copies, ...echo].some(a => a.playState === "running")) return;
    for (const [a, m] of moves) if (hand) m[1] ||= a.playState === "running" ? [] : led(a); else if (m[1]?.[0] !== undefined && !led(a).every((v, i) => i % 2 ? Math.abs(v - m[1][i]) < (Math.abs(v) > 2 ? 2 : .1) : v === m[1][i])) moves.delete(a);
  };
  // What still changes after five seconds has no end; and a page that was left or clicked in the midst of its entrance has no film. A few
  // changes are a state of the page: they stay when it goes on by itself, with a timer, or has gone on.
  const load = () => {
    const last = Math.min(over - 300, 5000), many = x => x[3] > 3, late = x => x[2].at(-1)[0] > last, off = x => late(x) || !same(x[2].at(-1)[1], x[4]);
    const all = [...film].flatMap(([n, places]) => Object.entries(places).map(([k, looks]) => [n, k, looks, looks.length - 1, told(n, k)])).filter(x => x[3]);
    const stays = busy || due.size || all.some(x => !many(x) && off(x));
    if (over < 2500 && all.some(late)) return [];
    return all.filter(x => !off(x) && (many(x) || !stays)).map(x => { x[2].at(-1)[1] = x[4]; return x; });
  };
  // Where somebody else has written meanwhile, that stays: with a class or a style what the film had still to do, too.
  const check = () => {
    roll = roll.filter(([n, k, looks, j, was]) => {
      const end = looks.at(-1)[1], now = told(n, k), by = { class: " ", style: ";" }[k];
      if (!k && n.nodeType === 1) {
        const there = [...looks[j][1], ...end.filter(e => e.nodeType === 1)];
        return there.every(e => e.parentNode === n) || there.forEach(e => { if (end.includes(e)) e.removeAttribute?.(OFF); else e.remove(); });
      }
      if (clean(was) === clean(now)) return true;
      if (!by) return false;
      const [a, b, c] = [was, now, end].map(v => (v || "").split(by));
      n.setAttribute(k, [...c.filter(x => b.includes(x) || !a.includes(x)), ...b.filter(x => !a.includes(x) && !c.includes(x))].join(by));
    });
  };
  // The style sheets move again what the film sets, and so did what comes in anew: the scripts of the page have heard of that (below).
  const echo = new Set(), heard = new WeakMap(), made = f => { const old = time.moving(); f(); return time.moving().filter(a => (a.animationName || a.transitionProperty) && !old.includes(a)); };
  // the picture of the film at a time, the first one before the show
  const turn = t => {
    check();
    const news = roll.map(x => [x, x[2].findLastIndex(l => l[0] <= t)]).filter(([x, j]) => j !== x[3]);
    if (news[0]) made(() => news.forEach(x => tell(...x))).forEach(a => echo.add(a));
    if (roll.length) boxes.forEach(([e, to]) => e.scrollTo(to));
    roll.forEach(x => { x[4] = told(x[0], x[1]); });
    roll = roll.filter(x => x[2][x[3] + 1]);
  };
  // what this script mends in the page is none of it
  const own = window.__pphtmlMend = f => {
    note(tape.takeRecords());
    check();
    const said = f();
    for (const { target: n, attributeName: k } of tape.takeRecords()) { const looks = film.get(n)?.[k || ""]; if (looks) looks.at(-1)[1] = told(n, k || ""); }
    roll.forEach(x => { x[4] = told(x[0], x[1]); });
    return said;
  };
  // (Where the screen has stood still meanwhile, it goes on from there, if nothing moves beside it that does not wait.)
  const project = () => {
    const t = clock();
    if (t - beat > 100 && !copies.length && !echo.size) from += t - beat - 17;
    beat = t;
    time.cancel(reel);
    turn(t - from);
    if (roll.length) reel = time.request(project);
  };
  const open = () => { if (from === 1e9) { came = doc.timeline.currentTime; from = clock(); } };          // the first picture of the first show
  const gather = n => {
    if (over) return;
    for (const a of time.moving()) if (a.timeline === doc.timeline && a.startTime !== null && !moves.has(a) && a.effect.getComputedTiming().endTime < 1e5) moves.set(a, [a.startTime]);
    for (const [a, [t]] of moves) if (a.playState === "idle" && doc.timeline.currentTime < t + a.effect.getComputedTiming().endTime - 50) moves.delete(a);          // broken off
    if (n) setTimeout(gather, 100, n - 1);
  };
  const hush = f => made(f).forEach(a => a.transitionProperty && a.cancel()), rewind = () => {
    roll = load();
    boxes = roll.length ? [...doc.body.querySelectorAll("*")].filter(e => e.scrollTop || e.scrollLeft).map(e => [e, at(e)]) : [];
    hush(() => turn(0));
  };
  const again = () => {
    if (back) return;
    const off = time.roots(doc).map(r => sheet("animation:none", r === doc ? undefined : r)), nodes = [], id = ({ target, pseudoElement }) => (nodes.includes(target) || nodes.push(target), nodes.indexOf(target) + "," + pseudoElement + ",");
    root.getBoundingClientRect();
    off.forEach(s => s.remove());
    copies.splice(0).forEach(a => a.cancel());
    echo.clear();
    const late = (a, { delay, fill }, t) => a.effect.updateTiming({ delay: delay + Math.max(0, t - came), fill: !a.animationName || /^(none|backwards)$/.test(fill) ? "backwards" : "both" }), name = a => id(a.effect) + a.animationName;
    // the animations of the style sheets that are still in force have just begun anew: each in its time, as with a class that a script gives
    const on = new Map(time.moving().map(a => [name(a), a])), all = [...moves].filter(([a, [t]]) => {
      const now = a.effect?.target && a.animationName && on.get(name(a));
      if (now && t - came > 50) late(now, now.effect.getTiming(), t);
      return !now && a.effect?.target;          // it may be out of the page by now: the film brings it back
    });
    on.forEach(a => a.animationName && echo.add(a));
    const names = all.map(([a]) => Object.keys(a.effect.getKeyframes()[0] || {}).filter(k => !/^(offset|computedOffset|easing|composite)$/.test(k)).map(k => id(a.effect) + k)), list = names.flat();
    all.forEach(([a, [t]], i) => {
      if (names[i].some(n => list.indexOf(n) !== list.lastIndexOf(n))) return;
      const copy = new Animation(new KeyframeEffect(a.effect), doc.timeline);
      copy.effect.setKeyframes(a.effect.getKeyframes());          // those of a transition do not outlive a change of the zoom in WebKit
      late(copy, a.effect.getTiming(), t);
      copy.pause();
      copies.push(copy);
      held.push(copy);
    });
    rewind();          // already now: the page is seen before its scripts hear of it
    back = true;
    root.scrollTo(home);
    time.stand();
    rest();
  };
  const look = () => {
    if (!hidden() && width() < 40 && !office) return void (begun || cover(true));          // it gets its size next, and then __pphtmlPlace asks
    const was = live(), to = where(), waits = to === "edit" || to === "gone" && !started && covers < .9;
    // as a show begins PowerPoint moves the page from one window to another: it may be gone for a moment, or small again
    if (was && /edit|gone/.test(to) && clock() - enters < 500) return void setTimeout(look, 100);
    cover(waits || !begun, B.look || waits && (covers || hidden()));
    if (!begun || to === state) return;                 // the scripts and styles of the page come first (below)
    state = to;
    clearTimeout(idle);
    if (was) { touched(); busy ||= due.size > 0; turn(1e9); time.moving().forEach(a => a.transitionProperty && a.playState === "running" && a.finish()); compare(); fire("pptHtmlOnHide", "ppthide"); rest(); }
    if (!live()) return void (idle = started && setTimeout(again, to === "edit" ? 0 : 20000));
    if (was) again();
    if (to === "show") getSelection()?.removeAllRanges();              // a double click in the editing view has marked a word
    enters = clock();
    time.keep();
    quiet(() => {
      if (!live()) return;
      wake();
      time.begin();
      from = beat = clock();
      if (!started && !window.PH) { from = 1e9; native(open); gather(50); tape.observe(root, { attributeFilter: ["class"], attributeOldValue: true }); tape.observe(doc.body, { subtree: true, childList: true, attributes: true, attributeOldValue: true, characterData: true, characterDataOldValue: true }); }
      run();
      inner?.begin();
      started = true;
      const by = back && (shows.size || onShow);          // a page that begins anew by itself finds what it had come to: a number, its end
      if (by) hush(() => turn(1e9));
      fire("pptHtmlOnShow", "pptshow");
      if (by) rewind();
      if (back) { back = false; project(); }
      __pphtmlGround();
    });
  };

  // ---- The scripts of the page run when the document has loaded (below; PowerPoint for Mac writes the page into one that
  // had): no DOMContentLoaded and no load event comes any more. The page's own handlers are called once, after them.
  const early = window.onload, wait = [], add = EventTarget.prototype.addEventListener, drop = EventTarget.prototype.removeEventListener;
  const shows = new Set();
  let done = false, doneAt = 0, pictures = [], phase = "loading";
  const call = ([target, type, f]) => {
    const e = new Event(type);
    Object.defineProperty(e, "target", { value: target }); Object.defineProperty(e, "currentTarget", { value: target });
    try { if (typeof f === "function") f.call(target, e); else f.handleEvent(e); } catch (x) { setTimeout(() => { throw x; }); }
  };
  function loaded() {
    if (done) return;
    done = true; doneAt = Date.now();
    for (const [type, now = phase] of [["readystatechange", "interactive"], ["DOMContentLoaded"], ["readystatechange", "complete"], ["load"]]) {
      phase = now;
      if (type === "load") pictures.forEach(i => i.dispatchEvent(new Event(type)));       // which had come before the page could wait for them
      [...wait, [doc, "readystatechange", doc.onreadystatechange]].filter(x => x[1] === type && x[2]).forEach(call);
    }
    // <body onload> counts too, also when it was there before this script (block-stage.js says so)
    if (typeof window.onload === "function" && (window.onload !== early || window.__pphtmlOnload)) call([window, "load", window.onload]);
  }
  for (const target of [doc, window]) {
    target.addEventListener = (type, f, how) => {
      add.call(target, type, f, how);
      if (!f) return;
      if (/^(DOMContentLoaded|readystatechange)$/.test(type) || type === "load" && target === window) { if (!done) wait.push([target, type, f]); else if (Date.now() - doneAt < 2000) setTimeout(call, 0, [target, type, f]); }
      // the show has begun meanwhile; what takes the place of another then, at each step of React, is none that waits for it
      if (type === "pptshow" && target === window) { const text = String(f); if (!started) shows.add(text); else if (live() && Date.now() - doneAt < 2000 && !shows.has(text)) setTimeout(() => { shows.add(text); call([target, type, f]); }, 0); }
    };
    target.removeEventListener = (type, f, how) => { drop.call(target, type, f, how); const i = wait.findIndex(x => x[0] === target && x[1] === type && x[2] === f); if (i >= 0) wait.splice(i, 1); };
  }
  let onShow = window.pptHtmlOnShow;
  Object.defineProperty(window, "pptHtmlOnShow", { configurable: true, get: () => onShow, set: f => { onShow = f; if (started && live() && typeof f === "function") setTimeout(f, 0); } });

  // ---- what a page may call
  let state0 = null, sayBox = null, sayTime = 0;
  const store = () => { try { return window.localStorage; } catch { return null; } }, key = "ppthtml:" + B.deck.id + ":" + B.deck.n;
  const say = (text, small = "") => {
    if (!sayBox) {
      sayBox = root.appendChild(doc.createElement("div"));
      sayBox.setAttribute("data-pphtml-tip", "");
      sayBox.style.cssText = "position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:2147483647;max-width:80%;padding:10px 18px;border-radius:10px;background:rgba(17,24,39,.92);color:#fff;font:600 17px/1.35 -apple-system,system-ui,sans-serif;text-align:center;white-space:pre-line;pointer-events:none;transition:opacity .25s;opacity:0";
      sayBox.append("", Object.assign(doc.createElement("div"), { style: "font-weight:500;font-size:14px;opacity:.8" }));
    }
    sayBox.firstChild.data = text;
    sayBox.lastChild.textContent = small;
    sayBox.style.opacity = 1;
    clearTimeout(sayTime);
    sayTime = setTimeout(() => { sayBox.style.opacity = 0; }, 2000 + 50 * (text + small).length);
  };
  // A block cannot change the slide, nor load itself again (it stays empty): a note says so. No window comes there: alert is a
  // note, confirm is answered with yes, and of what would open the address is shown.
  const tip = () => say("스페이스바나 → 키로 넘기세요", "Press Space or → to change slides");
  window.__ihAgain = () => say("PowerPoint for Mac 에서는 이 페이지를 다시 시작할 수 없습니다", "This page cannot start again in PowerPoint for Mac");
  if (!office) { window.alert = text => say(String(text ?? "")); window.confirm = () => true; window.open = to => { say(String(to)); return null; }; }
  window.pptHtml = {
    host: "native", engine: "modern", keepKeys: false, deck: B.deck, next: tip, prev: tip, gotoSlide: tip, addShapes: () => false,
    saveState(x) { state0 = String(x || ""); try { store().setItem(key, state0 || "-"); } catch {} },
    loadState() {
      if (state0 === null) { try { state0 = store().getItem(key); } catch {} if (state0 === "-") state0 = ""; else if (state0 === null) try { state0 = decodeURIComponent(window.__ihState || ""); } catch { state0 = ""; } }
      return state0;
    }
  };
  add.call(doc, "keydown", e => { const a = doc.activeElement; if (e.key === "Escape" && a && a !== doc.body) a.blur(); }, true);
  add.call(doc, "pointerup", e => { const t = e.target; if (t.tagName === "INPUT" && /^(range|checkbox|radio|color)$/.test(t.type)) setTimeout(() => t.blur(), 0); }, true);

  // ---- PowerPoint for Mac has the page in the old mode of the browser (quirks). Four rules of that mode move things, and are
  // undone here (what is only a matter of style: block.py). A line that has no text of its box itself, as in
  // <div><b>x</b></div>, is only as high as what is in it, unless its box is a list item, or inline with an edge: a block becomes
  // a list item without a sign, an inline element gets an edge that nobody sees, and in other boxes (in Chromium in all) an
  // empty letter, or one with an edge (block.py), gives the first and the last line their height again. A height in % in a box
  // without a height counts from the next one that has one: such a box gets the height it has anyway in other words than "auto".
  // Where that is not enough, the height becomes one in pixels: for pictures, and up to macOS 15 in a box that a row stretches.
  // The height of a cell counts without its padding, and a column forgets the width in pixels that one of its cells has, such as
  // its head, when another one is longer: all of them get it. (In any mode WebKit leaves out flex-basis when it asks how wide a
  // row is that is as wide as its contents, or how high the rows of a grid may become: it becomes the width, or the height. And
  // PowerPoint's zoom counts twice in the width in pixels of a <col> since macOS 26, and in lengths in em for the text of a
  // drawing: the cells of the column get it, and the text the pixels.)
  const rim = ["paddingTop", "paddingBottom", "borderTopWidth", "borderBottomWidth"], side = ["paddingLeft", "paddingRight", "borderLeftWidth", "borderRightWidth"], under = ["paddingBottom", "borderBottomWidth"], sum = (style, names) => names.reduce((n, k) => n + (parseFloat(style[k]) || 0), 0);
  const undo = new Map(), kin = new Map(), tall = box => { const s = getComputedStyle(box); return box.nodeName === "TABLE" ? box.offsetWidth : parseFloat(s.height) - (s.boxSizing === "border-box" ? sum(s, rim) : 0); };
  const heed = (box, e) => { kin.set(box, [tall(box), new Set([e, ...(kin.get(box) || [0, []])[1]])]); grown.observe(box); };      // e is mended again when box gets another height
  const grown = new ResizeObserver(list => {
    const all = list.map(x => x.target).filter(box => tall(box) !== kin.get(box)[0]), tables = all.filter(box => box.nodeName === "TABLE" && kin.get(box)[0]);
    soon(tables);
    own(() => mend(all.filter(box => !tables.includes(box)).flatMap(box => [...kin.get(box)[1]].filter(e => e.isConnected))));
  });
  let slow = new Set(), slowly = 0;                          // tables whose numbers run or that slide open: once that is over
  const soon = tables => { if (!tables.length) return; tables.forEach(e => slow.add(e)); clearTimeout(slowly); slowly = setTimeout(() => { const now = [...slow]; slow = new Set(); own(() => mend(now.filter(e => e.isConnected))); }, 80); };
  let older = false, lower = false, lined = false, leaky = false, sticky = false, rootless = false, bodyless = false;     // <html>, <body> without a height of their own: one in % in them is none
  // With "word-break: keep-all" WebKit breaks a line only at blanks, every other browser also beside a sign that follows a
  // Korean letter or stands before one: a blank without a width goes there, but only in a text whose lines it changes (what
  // a script reads of a label stays as it is).
  const signs = /[\p{sc=Hang}\p{sc=Hani}\p{sc=Hira}\p{sc=Kana}](?=(?![-‐-–!%,./:;?|"'°‰℃‥…、。〜・！％，．：；？｡､･\p{Pe}\p{Pf}]|\p{Pi}\w)[\p{P}\p{S}])|(?![+\\"'±−\p{Ps}\p{Pi}\p{Pf}\p{Sc}])[\p{P}\p{S}]\ufe0f?(?=[\p{sc=Hang}\p{sc=Hani}\p{sc=Hira}\p{sc=Kana}])|[\p{sc=Hang}\p{sc=Hani}]\p{Pf}(?=[\p{sc=Hang}\p{sc=Hani}])|[\p{L}\d](?=[—「『《〈【（／㎡㈜\p{Emoji_Presentation}])|[—…」』》〉】）、。・〜／：！，．？?㎡㈜\p{Emoji_Presentation}](?=[\p{L}\d])|[a-z\d][-–](?=[a-z\d])|[\p{sc=Hang}\p{sc=Hani}](?:-(?=[a-z])|–(?=[a-z\d]))/giu;
  const css = window.getComputedStyle, off = /absolute|fixed/, range = doc.createRange();
  const inline = (e, name, value) => { const now = () => e.style.getPropertyValue(name), was = now(); e.style.setProperty(name, value); value = now(); return () => now() === value && e.style.setProperty(name, was); };
  const mark = (e, name, value) => { e.setAttribute(name, value); return () => e.removeAttribute(name); };
  const upright = new Set(), shown = new WeakMap(), unseen = new Set(), named = new Set(), flat = /^(inline|ruby)/;
  // a box in an inline element (or in its shadow) parts its line
  const parted = e => e instanceof HTMLElement && /^(inline|contents)$/.test(css(e).display) && [...(e.shadowRoot || e).children, ...e.assignedElements?.() || []].some(c => { const s = css(c); return s.display !== "none" && s.float === "none" && !off.test(s.position) && (!/^(inline|ruby|contents)/.test(s.display) || parted(c)); });
  // The sign of a list item is drawn as other browsers draw it, in the ::before of the box with its first line. WebKit has another space
  // around it, in which PowerPoint's zoom counts twice since macOS 26: a number stood 20 pixels too far to the left, and the text too.
  const sorts = [], signed = new WeakSet(), bare = e => /^(none|normal)$/.test(css(e, "::before").content), ink = /[^ \t\n\f\r]/;
  let pen, drawn;
  const strut = f => {
    pen = pen || doc.createElement("canvas").getContext("2d");
    pen.font = `${f.fontStyle} ${f.fontWeight} ${f.fontSize} ${f.fontFamily}`;
    const t = pen.measureText("x"), [a, d] = [t.fontBoundingBoxAscent, t.fontBoundingBoxDescent].map(Math.round);
    return [a, a + d, (parseFloat(f.lineHeight) - a - d) / 2 || 0];
  };
  const aside = (n, s, pre) => s ? s.display === "none" || s.float !== "none" || off.test(s.position) : n.nodeType !== 3 || !pre && !ink.test(n.data);
  const opening = (e, item) => {
    for (const n of e.childNodes) {
      const s = n.nodeType === 1 && css(n);
      if (aside(n, s)) continue;
      if (!s || flat.test(s.display)) return /flex|grid/.test(css(e).display) ? null : e;
      const box = /^(block|flow-root|flex|grid)$/.test(s.display) && !/^[UO]L$/.test(n.nodeName) ? opening(n) : null;
      if (box !== undefined) return box;
    }
    if (item) return e;
  };
  const drawing = (e, s) => {
    const { listStyleType: type, listStyleImage: image } = s, m = css(e, "::marker"), own = m.getPropertyValue("--pphtml-mark").trim(), inside = s.listStylePosition === "inside", picture = !own && image !== "none";
    const shape = !own && !picture && /^(disc|circle|square|disclosure-(open|closed))$/.test(type), text = own || (picture ? image : /^["']/.test(type) ? type : /^(decimal|lower|upper|hangul|korean)/.test(type) && `counter(list-item,${type})"${type[0] === "k" ? "," : "."} "`);
    const box = (shape || text) && s.direction === "ltr" && s.writingMode === "horizontal-tb" && (inside ? e : opening(e, 1));       // inside: has a line of its own above a block
    if (!box || !bare(box)) return;
    const b = css(box), afar = !inside && /center|right|end/.test(b.textAlign), size = parseFloat(m.fontSize), px = n => +n.toFixed(3) + "px";
    const from = (box === e ? 0 : box.getBoundingClientRect().left - e.getBoundingClientRect().left) + sum(b, ["borderLeftWidth", "paddingLeft", ...afar ? [] : ["textIndent"]]);
    const [up, high, lead] = strut(m), under = ([a, h, l]) => h - a + Math.ceil(l), deep = inside || m.fontSize === b.fontSize && m.lineHeight === b.lineHeight ? 0 : under(strut(b)) - under([up, high, lead]), two = up * 2 / 3 | 0, fold = shape && /-/.test(type), ring = type === "circle" ? 1 : 0, wide = fold ? .66 * size : two + 1 >> 1, full = wide + ring + (/c/.test(type) && !fold ? .5 : 0);      // with a soft edge
    const top = (fold ? up - wide : 3 * (up - two) >> 1) - high / 2 + Math.floor(lead) - lead, y = n => `calc(50% + ${px(top + n * wide)})`, at = n => 100 * n / full + "%", corners = (...p) => `polygon(${p.map(([x, n]) => x + "% " + y(n))})`;
    const left = (shape ? (wide - full) / 2 : 0) - (inside ? 0 : from + (picture ? 7 : fold ? wide + 8 : shape ? two + 7 : 0));
    return [box, ["all:unset", "display:inline-flex", "justify-content:flex-end", "white-space:pre", "text-indent:0", "text-transform:none", `font:${m.fontStyle} ${m.fontWeight} ${m.fontSize}/${m.lineHeight} ${m.fontFamily}`, "font-variant-numeric:tabular-nums",
      "color:" + (m.color === b.color ? "inherit" : m.color), ...afar ? ["float:left"] : [], "margin-bottom:" + px(deep), "margin-left:" + px(left), ...shape
        ? ['content:"\\FEFF"', "width:" + px(full), "margin-right:" + px((inside ? wide + (fold ? .4 * size : size + 1) : 0) - full - left), ...fold ? ["background:currentcolor", "clip-path:" + corners(.../n$/.test(type) ? [[0, .07], [100, .07], [50, .93]] : [[0, 0], [86, .5], [0, 1]])]
          : [`background:${type === "square" ? "linear-gradient(currentcolor,currentcolor)" : `radial-gradient(closest-side,${ring ? `#0000 ${at(wide - 1.5)},currentcolor ${at(wide - .5)}` : "currentcolor"} ${at(wide + ring - .5)},#0000)`} 0 ${y(.5)}/${px(full)} ${px(full)} no-repeat`]]
        : ["content:" + text, "margin-right:" + px((inside && picture ? 7 : 0) - left), ...inside ? [] : ["width:0"]]].join("!important;") + "!important"];
  };
  const sign = (e, box, text) => {
    let n = sorts.indexOf(text);
    if (n < 0) {
      n = sorts.push(text) - 1;
      drawn = drawn || doc.head.appendChild(Object.assign(doc.createElement("style"), { __pphtml: true }));
      drawn.append(`[data-pphtml-sign="${n}"]::before{${text}}`);
    }
    signed.add(box);
    const back = [inline(e, "list-style-type", "none"), inline(e, "list-style-image", "none"), mark(box, "data-pphtml-sign", n)];
    return () => { signed.delete(box); back.forEach(f => f()); };
  };
  // The columns of a table as wide as in other browsers. WebKit shares out the room by the longest text of each column alone, and not by its
  // longest word too, as soon as a text breaks into lines; and one in pixels, which its cells or its <col> may say, gets the room for a long word.
  const flesh = (s, names) => s.boxSizing === "border-box" ? 0 : sum(s, names.slice(0, 2)) + sum(s, names.slice(2)) / (s.borderCollapse === "collapse" ? 2 : 1);
  const said = (e, name = "width") => String(e.computedStyleMap().get(name)), up = e => { do e = e.parentElement; while (e && css(e).display === "contents"); return e; };
  // Is the height of a box one that what is in it may take a share of? As the standard says, and not as WebKit does without a doctype.
  const free = e => e.hasAttribute("data-pphtml-auto") || said(e, "height") === "auto", stretched = (e, o) => /^(normal|stretch)$/.test(css(e).alignSelf === "auto" ? o.alignItems : css(e).alignSelf) && !/auto/.test(said(e, "margin-top") + said(e, "margin-bottom"));
  const firm = e => {
    if (e === root || e === doc.body) return !(e === root ? rootless : bodyless);
    const s = css(e), placed = off.test(s.position), box = up(e), o = css(box), grid = /grid/.test(o.display);
    if (!free(e) && !/content/.test(said(e, "height"))) return placed || grid || !/%/.test(said(e, "height")) || firm(box);
    if (placed) return said(e, "top") !== "auto" && said(e, "bottom") !== "auto";
    return /\d/.test(s.aspectRatio) || free(e) && (grid || /flex/.test(o.display) && /^row/.test(o.flexDirection) ? stretched(e, o) : /flex/.test(o.display) && firm(box));
  };
  const columns = table => {
    if (!table.offsetWidth || css(table).tableLayout === "fixed" && said(table) !== "auto") return [];
    const place = c => Math.round(c.getBoundingClientRect().left - c.parentNode.getBoundingClientRect().left), all = [...table.rows].flatMap(r => [...r.cells]).filter(c => c.offsetWidth && css(c).display === "table-cell").map(c => [c, place(c)]);
    const places = [...new Set(all.map(([, x]) => x))].sort((a, b) => a - b), cols = places.map(() => ({ px: 0, now: 0, min: 0, max: 0 })), cells = all.filter(([c]) => c.colSpan === 1).map(([c, x]) => [c, cols[places.indexOf(x)], flesh(css(c), side)]);
    const own = [...table.querySelectorAll(":scope>colgroup>col,:scope>colgroup:not(:has(col))")].flatMap(c => Array(c.span).fill(c)).map((c, i) => [c, cols[i] || {}, 0]);
    for (const [c, col, more] of [...cells, ...own]) if (/%$/.test(said(c))) col.share = true; else if (/^[\d.]+px$/.test(said(c))) col.px = Math.max(col.px, parseFloat(said(c)) + more);
    const size = key => cells.forEach(([c, col, more]) => { col[key] = Math.max(col[key], parseFloat(css(c).width) + more); }), total = (list, key) => list.reduce((n, col) => n + col[key], 0);
    const fixed = cols.filter(col => col.px && !col.share), free = cols.filter(col => !col.px && !col.share), broken = c => { range.selectNodeContents(c); const r = range.getClientRects(); return r.length > 1 && range.getBoundingClientRect().height > 1.8 * r[0].height; };
    size("now");
    if (total(cols, "now") > table.offsetWidth + 1) { upright.add(table); return []; }       // in a column of a grid that is too narrow for it
    fixed.forEach(col => { col.to = col.px; });
    if (fixed.some(col => col.now > col.px + .1) || free.length > 1 && cells.some(([c, col]) => free.includes(col) && broken(c))) {
      const back = [...cells, ...own].filter(([c]) => /%$/.test(said(c))).map(([c]) => inline(c, "width", "auto")), was = table.style.cssText;
      for (const [key, width] of [["min", "1px"], ["max", "max-content"]]) { table.style.cssText = `${was};width:${width}!important;min-width:0!important;max-width:none!important;flex:none!important`; size(key); }
      table.style.cssText = was;
      back.forEach(f => f());
      fixed.forEach(col => { if (col.min > col.px) col.to = col.min + .05; });
      const least = total(free, "min"), room = total(fixed, "now") + total(free, "now") - total(fixed, "to") - least, more = total(free, "max") - least;
      if (room > .5 && room < more - .5 && free.every(col => col.now)) free.forEach(col => { col.to = col.min + room * (col.max - col.min) / more; });
    }
    return [...cells.filter(([c, col, more]) => col.to && !(Math.abs(col.to - more - parseFloat(said(c))) < .01)).map(([c, col, more]) => [c, col.to - more + "px"]), ...own.filter(([c]) => /px$/.test(said(c))).map(([c]) => [c, "auto"])];
  };
  const tail = e => [...e.children].reverse().find(n => !aside(n, css(n)));
  const leaks = (e, s = css(e)) => free(e) && /^(block|list-item)$/.test(s.display) && !sum(s, under);        // a margin goes through its lower edge
  const text = n => n && n.nodeType === 3 && n, dot = e => ["::before", "::after"].some(at => /^inline-/.test(css(e, at).display) && !/^(none|normal)$/.test(css(e, at).content));
  const mend = (list, calm) => {
    const plan = [], ratios = [], pictures = [], texts = [], pieces = [], least = [], flexes = new Set(), tables = [...new Set(list.map(e => e.closest("table")).filter(e => e))];
    if (calm) soon(tables.splice(0));
    list = [...new Set([...list, ...tables])];
    const attribute = (e, name, value) => { const was = e.getAttribute(name), were = e.__pphtmlWas ||= {}; e.setAttribute(name, value); were[name] = [value, was]; return () => { delete were[name]; if (e.getAttribute(name) === value) e.setAttribute(name, was); }; };
    const letter = (e, n, sign = "\uFEFF") => { const t = doc.createTextNode(sign); n ? n.after(t) : e.prepend(t); return () => { t.data = t.data.replace(sign, ""); t.data || t.remove(); }; };
    const act = ([e, f, ...more]) => undo.set(e, [f(e, ...more), ...undo.get(e) || []]);
    const lines = text => { range.selectNodeContents(text); return [...range.getClientRects()].map(b => Math.round(b.width)).join(); };
    list.forEach(e => { (undo.get(e) || []).forEach(f => f()); undo.delete(e); });
    for (const e of list) {
      const s = css(e);
      if (e.style?.display || shown.has(e)) shown.set(e, e.style.display);
      // an element that a script has yet to define gets a root of its own then, and its lines are others
      const name = e.localName;
      if (/-/.test(name) && !named.has(name) && e.matches(":not(:defined)")) { named.add(name); customElements.whenDefined(name).then(() => changed([...doc.getElementsByTagName(name)].map(target => ({ type: "attributes", target, addedNodes: [] }))), () => {}); }
      // code that a script of the page shows has got the names that its functions have here (block.py)
      if (!/^(SCRIPT|STYLE)$/.test(e.nodeName)) for (const n of e.childNodes) if (n.nodeType === 3 && /Ih[TIAO]|__ihAt/.test(n.data)) n.data = n.data.replace(/\b(set|clear|request|cancel|Intersection)Ih(?=Timeout|Interval|AnimationFrame|Observer)|__ihAt\(([\w.]+)\)/g, "$1$2");
      if (s.display === "none" && !/^(SCRIPT|STYLE|TEMPLATE|OPTION)$/.test(e.nodeName)) unseen.add(e);
      // up to macOS 15 the spaces between letters that a drawing takes over count twice with PowerPoint's zoom
      if (e instanceof SVGSVGElement && !e.ownerSVGElement) for (const k of ["letter-spacing", "word-spacing"]) if (parseFloat(s.getPropertyValue(k))) plan.push([e, inline, k, `calc(${s.getPropertyValue(k)}/var(--pphtml-i,1))`]);
      if (e instanceof SVGElement && !(e instanceof SVGSVGElement)) {
        for (const k of ["x", "y", "dx", "dy"]) if (/\dem\b/.test(e.getAttribute(k))) plan.push([e, attribute, k, e.getAttribute(k).replace(/(-?[\d.]+)em\b/g, (_, n) => n * parseFloat(s.fontSize))]);
        continue;
      }
      if (s.wordBreak === "keep-all" && !/^(SCRIPT|STYLE|TEXTAREA|OPTION)$/.test(e.nodeName) && !e.isContentEditable) texts.push(...[...e.childNodes].filter(n => n.nodeType === 3 && n.data.search(signs) >= 0));
      const item = s.display === "list-item" && drawing(e, s), outer = css(e.parentNode);
      if (s.writingMode !== outer.writingMode && /flex$/.test(outer.display)) { upright.add(e); flexes.add(e.parentNode); } else if (upright.has(e)) flexes.add(e);
      if (item) { signed.add(item[0]); plan.push([e, sign, ...item]); }
      // a piece that may not break stood over the end of its line, if by no more than its first blank
      if (s.whiteSpace === "nowrap" && s.display === "inline" && /^[^ \t\n]+( [^ \t\n]+)+$/.test(e.textContent) && outer.whiteSpace !== "nowrap") plan.push([e, inline, "white-space", "pre"]);
      if (e.nodeName === "SUMMARY" && (item || s.display !== "list-item" || /^(none|"")$/.test(s.listStyleType))) plan.push([e, mark, "data-pphtml-bare", ""]);       // up to macOS 15 its triangle is there all the same
      if (e instanceof HTMLElement && /^(inline|block|inline-block|table-cell|table-caption|flow-root)$/.test(s.display) && !e.shadowRoot && (e.firstElementChild || dot(e))) {
        const runs = [[]], pre = /^(pre|break)/.test(s.whiteSpace);
        let whole = s.display === "block" && !e.style.display && !/^(BODY|BUTTON|FIELDSET|LEGEND|SUMMARY)$/.test(e.nodeName);
        for (const n of e.childNodes) {
          const c = n.nodeType === 1 && css(n), run = runs[runs.length - 1];
          if (aside(n, c, pre)) { run.blank = run.blank || text(n); run.beside = run.beside || c && c.float !== "none" && !run.length; }
          else if (c && (n.nodeName === "BR" || !flat.test(c.display) || parted(n))) { runs.push([]); whole = whole && n.nodeName === "BR"; }
          else if (n.offsetWidth !== 0) run.blank = !run.push(n);
        }
        const edge = s.display === "inline" && (sum(s, side) || !e.firstChild || runs[0][0] ? "padding-left" : runs[runs.length - 1][0] && "padding-right");      // where it is parted it would have one more line there
        if (!e.firstElementChild || runs.some(run => !run.every(text))) {
          if (lined && whole) plan.push([e, mark, "data-pphtml-item", ""]);
          else if (lined && edge) sum(s, side) || plan.push([e, inline, edge, ".02px"]);
          else if (edge && !e.firstChild) plan.push([e, letter]);       // an icon
          else pieces.push([e, s, runs]);
        }
      }
      const says = e.computedStyleMap && e.computedStyleMap(), keys = ["height", "min-height", "max-height"].filter(k => says && /%/.test(says.get(k))), picture = /^(img|video|canvas|svg|object)$/i.test(e.nodeName);
      if (says && s.position === "sticky") {
        // WebKit takes the window of a box that scrolls as high and as wide as it looks on the slide: a bar at its lower edge stood in the middle.
        // And in <body> it counts from inside the padding, which was none of the window (block-stage.js).
        let box = up(e);
        while (box && box !== doc.body && !/auto|scroll|hidden/.test(css(box).overflow)) box = up(box);
        for (const k of ["top", "right", "bottom", "left"]) if (String(says.get(k)) !== "auto")
          plan.push([e, inline, k, `calc(${sticky ? String(says.get(k)).replace(/(-?[\d.]+)%/g, "($&/var(--pphtml-s))") + (/^[br]/.test(k) ? " + 100% - 100%/var(--pphtml-s)" : "") : says.get(k)} - ${box === doc.body ? `var(--pphtml-${k},0px)` : "0px"})`]);
      }
      if (off.test(s.position)) {
        // up to macOS 15 a picture in a box that hangs by its sides was only as high as the padding of that box leaves: a photograph did not fill its slide
        let box = lower && picture && keys.length && up(e);
        while (box && box !== root && css(box).position === "static" && css(box).transform === "none") box = up(box);
        const more = box && free(box) && off.test(css(box).position) && firm(box) && sum(css(box), ["paddingTop", "paddingBottom"]);
        if (more) keys.forEach(k => plan.push([e, inline, k, `calc(${String(says.get(k)).replace(/([\d.]+)%/g, (_, n) => `(${n}% + ${n * more / 100}px)`)})`]));
        continue;
      }
      if (leaky && parseFloat(s.minHeight) && leaks(e, s)) least.push([e, tail(e)]);
      if (says && /^T[DH]$/.test(e.nodeName) && s.boxSizing !== "border-box" && /^[\d.]+px$/.test(says.get("height"))) plan.push([e, inline, "height", parseFloat(says.get("height")) + flesh(s, rim) + "px"]);
      if (says && parseFloat(s.flexBasis) && /px$/.test(s.flexBasis)) {
        const k = /^column/.test(css(up(e)).flexDirection) ? "height" : "width";
        if (Math.abs(parseFloat(s.flexBasis) - parseFloat(s[k])) < .5 && String(says.get(k)) === "auto") plan.push([e, inline, k, s.flexBasis]);
      }
      if (e === doc.body && rootless) keys.forEach(k => plan.push([e, inline, k, k === "max-height" ? "none" : "fit-content"]));
      if (!keys.length || e === doc.body) continue;
      let box = up(e);
      while (css(box).display === "inline") box = up(box);
      const none = () => keys.forEach(k => plan.push([e, inline, k, k === "max-height" ? "none" : "auto"]));
      const b = css(box), o = css(up(box)), full = stretched(box, o), grid = /grid/.test(o.display), row = full && /flex/.test(o.display) && /^row/.test(o.flexDirection), share = firm(box);
      if (!share && (picture || box === doc.body) && !/table|grid/.test(b.display)) {
        none();
        if (keys.includes("height") && /flex/.test(b.display) && /^row/.test(b.flexDirection) && stretched(e, b)) plan.push([e, inline, "align-self", "flex-start"]);         // "auto" would be stretched
      }
      if (box === doc.body || !free(box) || off.test(b.position) || !/^(block|inline-block|list-item|flow-root)$/.test(b.display) || !older && row) continue;
      const border = b.boxSizing === "border-box", ratio = /\d/.test(b.aspectRatio) && b.aspectRatio.match(/[\d.]+/g), end = tail(box);
      // the margin of what is last in it goes on below a box only as long as its height is "auto"
      if (!share && end && parseFloat(css(end).marginBottom) && b.display === "block" && b.float === "none" && b.overflowY === "visible" && !/flex|grid/.test(o.display) && !sum(b, under)) { none(); continue; }
      if (!row && (!box.hasAttribute("data-pphtml-auto") || undo.get(box) === undefined)) {
        plan.push([box, mark, "data-pphtml-auto", ""]);
        if (ratio) ratios.push([box, b, (ratio[1] || 1) / ratio[0]]);
        else plan.push([box, inline, "--pphtml-tall", grid && full ? `calc(100% - ${sum(b, ["marginTop", "marginBottom", ...border ? [] : rim])}px)` : "fit-content"]);
        undo.set(box, []);
      }
      if (!share || !row && !picture) continue;
      none();
      pictures.push([e, box, keys.map(k => [k, String(says.get(k))])]);
    }
    plan.splice(0).forEach(act);
    // an upright text in a flex container and a table that stands out of its column keep the size that they were first measured with,
    // whatever the zoom, until they are built anew
    const flex = [...flexes].map(e => [e, e.style.cssText]);
    flex.forEach(([e]) => e.style.setProperty("display", "block", "important"));
    if (flex.length) doc.body.offsetWidth;
    flex.forEach(([e, was]) => { e.style.cssText = was; });
    // what is higher than the ratio of its box says makes that box higher
    ratios.flatMap(([box, b, r]) => [[box, inline, "--pphtml-tall", parseFloat(b.width) * r + "px"], .../^(auto|0px)$/.test(said(box, "min-height")) && b.overflowY === "visible" ? [[box, inline, "min-height", "fit-content"], [box, inline, "aspect-ratio", "auto"]] : []]).forEach(act);
    let filled = [];
    const fill = () => {
      filled.forEach(f => f());
      filled = [];
      const was = new Map(pictures.map(([, box]) => [box, tall(box)])), set = (e, ...more) => { act([e, inline, ...more]); filled.unshift(undo.get(e)[0]); };
      for (const [e, box, keys] of pictures) for (const [k, v] of keys) set(e, k, v.replace(/([\d.]+)%/g, (_, n) => n * was.get(box) / 100 + "px"));
      // it may stand out of its box, but not make the box higher
      for (const [box, high] of was) if (tall(box) > high + .5 && !/\d/.test(css(box).aspectRatio)) set(box, free(box) && box.hasAttribute("data-pphtml-auto") ? "--pphtml-tall" : "height", high + (css(box).boxSizing === "border-box" ? sum(css(box), rim) : 0) + "px");
    };
    fill();
    // the margin of what is last in a box goes on below it also where "min-height" has made the box higher: a stripe between two screens, and a page
    // that needs no scrolling would scroll by it. (Not by the rectangles: what comes in from below stands elsewhere now.)
    least.map(([e, n]) => [e, n, n ? (n.offsetParent === e ? e.clientHeight : e.offsetTop + e.offsetHeight) - n.offsetTop - n.offsetHeight - 1 : 0]).forEach(([e, n, room]) => {
      for (const c of e.children) heed(c, e);
      if (room > 0) for (act([e, inline, "padding-bottom", ".02px"]); n; n = leaks(n) && tail(n)) if (parseFloat(css(n).marginBottom) > room) { const last = n; act([e, () => inline(last, "margin-bottom", room + "px")]); }
    });
    for (const [e, s, runs] of pieces) if (s.display !== "list-item" || !lined) {
      const at = [], room = parseFloat(s.width) - (s.boxSizing === "border-box" ? sum(s, side) : 0) + .1, last = runs.length - 1;
      // what follows each other without a break of the page's own may still stand in several lines
      const part = (n, end) => { if (text(n)) range.selectNodeContents(n); return [...(text(n) ? range : n).getClientRects()].at(end ? -1 : 0) || {}; };
      const rows = runs.map(run => run.reduce((all, n, j) => (j && part(n).left < part(run[j - 1], true).right - 1 ? all.push([n]) : all[all.length - 1].push(n), all), [[]]));
      rows.forEach((lines, i) => lines.forEach((run, k) => {
        if (!run[0] || lines[1] && run.some(text)) return;
        const a = run[0], z = run[run.length - 1], one = !(part(z, true).top > part(a).bottom - 1), c = !text(a) && css(a);
        // smaller letters over several lines: as high as both together, and in the same place
        if (!one && a === z && c.display === "inline" && c.position === "static" && c.verticalAlign === "baseline") {
          const [up, all, lead] = strut(s), [u, l, own] = strut(c), over = Math.max(up + lead, u + own), high = over + Math.max(all - up + lead, l - u + own);
          if (high > l + 2 * own + .1) return plan.push([a, inline, "line-height", high + "px"], [a, inline, "position", "relative"], [a, inline, "top", over - u - (high - l) / 2 + "px"]);
        }
        // Its first and its last line get a letter. An ::after that follows a blank may stand in a line of its own, and so does a letter beside a box that is too wide.
        const wide = !/^(nowrap|pre)$/.test(s.whiteSpace) && run.some(n => !text(n) && n.getBoundingClientRect().width > room), put = n => plan.push([e, letter, n, k < lines.length - 1 ? "\u200b" : "\uFEFF"]);
        let open = !text(a), shut = !text(z);
        if (open && !i && !k && !(runs[0].beside && shut && one) && (signed.has(e) || bare(e))) { signed.has(e) || at.push("before"); open = false; shut = shut && !one; }
        else if (open && !(shut && one) && !wide) put(a.previousSibling);
        if (shut && !wide) i === last && !k && !lines[1] && (!runs[i].blank || s.display === "inline") && /^(none|normal)$/.test(css(e, "::after").content) ? at.push("after") : put(z);
      }));
      if (at.length) plan.push([e, mark, "data-pphtml-line", at.join(" ")]);
    }
    plan.forEach(act);
    if (plan.length) fill();
    pictures.forEach(([e, box]) => heed(box, e));
    const were = texts.map(n => [n, n.data, lines(n)]);
    texts.forEach(n => { n.data = n.data.replace(signs, "$&\u200b"); });
    tables.forEach(table => {
      columns(table).forEach(([c, width]) => act([table, () => inline(c, "width", width)]));
      kin.set(table, [tall(table), new Set([table])]);
      grown.observe(table);
    });
    were.filter(([n, , was]) => lines(n) === was).forEach(([n, data]) => { n.data = data; });
    watch.takeRecords();
  };
  const asks = e => { for (const k of ["onclick", "onchange"]) if (/\blocation\b|Timeout|Interval/.test(e.getAttribute(k))) e.setAttribute(k, __ihCode(e.getAttribute(k), true)); };
  const all = e => [e, ...e.querySelectorAll("*")].filter(e => !(e instanceof SVGElement) || e instanceof SVGSVGElement || /^(text|tspan)$/.test(e.nodeName));
  const read = Element.prototype.getAttribute;              // a script that breaks a label into lines reads its dy
  Element.prototype.getAttribute = function (name) { const v = read.call(this, name), was = this.__pphtmlWas?.[name]; return was && was[0] === v ? was[1] : v; };
  const parts = { subtree: true, childList: true, characterData: true, attributeFilter: ["class", "hidden", "open", "style", "stroke-width", OFF] };
  // what an element says of the window, and what is in a root of its own
  const tend = e => {
    __pphtmlWritten(e);
    asks(e);
    if (e.nodeName === "STYLE") faces(e);
    if (e.shadowRoot && e !== doc.body) { watch.observe(e.shadowRoot, parts); e.shadowRoot.querySelectorAll("*").forEach(tend); }
  };
  // a page that changes hundreds of classes or numbers with every picture is not measured each time
  let news = [], took = 0, tookAt = 0, later = 0;
  const changed = more => {
    // of a style only the display, of lines only those of a whole drawing
    more = more.filter(({ attributeName: a, target: e }) => a === "style" ? (shown.get(e) || "") !== e.style.display : !a || /^(class|hidden|open)$/.test(a) || !(e instanceof SVGElement) || e instanceof SVGSVGElement);
    if (!more.length) return;
    __pphtmlFrames(1);
    news = news.concat(more);
    if (took < 4 || performance.now() - tookAt > 200 || more.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && n.nodeName !== "STYLE"))) mended(); else later = later || setTimeout(mended, 150);
  };
  const mended = () => {
    const from = performance.now(), now = news, come = [...unseen].filter(e => css(e).display !== "none"), calm = !come.length && now.every(m => m.type !== "attributes" && ![...m.addedNodes].some(n => n.nodeType === 1));
    const due = new Set(now.some(m => [m.target, ...m.addedNodes, ...m.removedNodes || []].some(n => n === root || n.nodeName === "STYLE" && !n.__pphtml)) ? all(doc.body) : []);
    clearTimeout(later);
    later = 0; news = [];
    for (const m of now) {
      const e = m.target.nodeType === 1 ? m.target : m.target.parentElement, own = m.type === "attributes", up = own && e !== doc.body && e.parentElement;
      for (const x of [e, up, ...m.addedNodes]) if (x && x !== root && x.nodeType === 1 && x.isConnected) (x === up || x === e && !own ? [x] : all(x)).forEach(x => due.add(x));
    }
    come.forEach(e => { unseen.delete(e); if (e.isConnected) [e.parentElement, ...all(e)].forEach(x => due.add(x)); });
    own(() => { due.forEach(tend); mend([...due].filter(e => doc.contains(e)), calm); });
    tookAt = performance.now();
    took = tookAt - from;
  };
  const watch = new MutationObserver(changed);
  // what comes into sight without a change of the document: a tab by :checked, a tip by :hover, a popover (block-stage.js)
  window.__pphtmlSeen = () => { if ([...unseen].some(e => css(e).display !== "none")) mended(); };
  for (const type of ["change", "input", "hashchange"]) add.call(window, type, __pphtmlSeen);
  const mending = () => {
    if (!quirks) return;
    const i = (style, more = "") => `<pphtml-i style="all:unset;display:block;${style}">${more}</pphtml-i>`, test = root.appendChild(doc.createElement("pphtml-i"));
    test.innerHTML = i("position:fixed;display:flex", i("", i("height:50%", i("height:20px")))) + i("position:fixed;display:list-item;width:0;font-size:40px;line-height:40px", i("display:inline;font-size:1px", "x x")) + i("position:fixed;top:0;bottom:0;padding:9px", '<canvas style="all:unset;position:absolute;height:100%"></canvas>') + i("position:fixed;transform:scale(.5);height:90px;overflow:hidden", i("height:80px") + i("position:sticky;bottom:0;height:9px")) + i("position:fixed", i("min-height:9px", i("height:1px;margin-bottom:9px")));
    older = test.firstChild.firstChild.firstChild.offsetHeight > 10;
    lined = test.children[1].offsetHeight > 100;            // in every line, and not only in the first
    lower = test.children[2].firstChild.offsetHeight < test.children[2].clientHeight;
    leaky = test.lastChild.offsetHeight > 9;
    sticky = test.children[3].lastChild.offsetTop < 80;
    test.remove();
    const [high, low] = __pphtmlSays();
    rootless = high === "auto";
    bodyless = low === "auto" || rootless && /%/.test(low);
    mend(all(doc.body));
    doc.querySelectorAll("*").forEach(e => { if (e.nodeName === "STYLE" || e.shadowRoot) tend(e); });
    const says = [...doc.querySelectorAll("style")].map(s => s.textContent).join();
    // a tip of the page that comes with the pointer or the keyboard needs the place of such a letter
    const tips = /:(?:hover|focus)[^{}]*:(?:before|after)\b/.test(says);
    if (tips || /:(?:hover|focus)[^{}]*\{[^}]*\bdisplay\b/.test(says)) for (const type of ["pointerover", "pointerout", "focusin", "focusout"])
      add.call(doc.body, type, e => tips ? changed([...watch.takeRecords(), ...e.composedPath().filter(x => x.firstElementChild && doc.body.contains(x)).map(target => ({ target, addedNodes: [] }))]) : __pphtmlSeen());
    parts.attributeFilter.push(...new Set(Array.from(says.matchAll(/\[\s*((?!data-pphtml)[\w-]+)/g), m => m[1])));
    watch.observe(root, { attributeFilter: ["class"] });
    watch.observe(doc.head, { subtree: true, childList: true });
    watch.observe(doc.body, parts);
  };

  if (!window.__ihStep?.at) rest();
  for (const type of ["animationstart", "animationend", "transitionrun", "transitionstart", "transitionend"]) add.call(window, type, e => {
    const name = e.animationName || e.propertyName, key = type + name + e.pseudoElement, known = heard.get(e.target) || heard.set(e.target, new Set()).get(e.target);
    const a = [...echo].find(({ effect, playState, animationName, transitionProperty }) => playState !== "idle" && effect?.target === e.target && (animationName || transitionProperty) === name && (effect.pseudoElement || "") === e.pseudoElement);
    if (/end$/.test(type) && a?.playState !== "running") echo.delete(a);            // (WebKit says it at a new beginning, too)
    if (a && known.has(key)) e.stopImmediatePropagation(); else known.add(key);
  }, true);
  for (const type of ["pointerdown", "keydown"]) add.call(window, type, e => { if (live()) { if (!e.isTrusted) return; touched(); compare(true); } turn(1e9); if (state === "edit") { woken = true; look(); } }, true);       // (step.js turns a deck with a key of its own)
  add.call(window, "wheel", () => { if (live()) home ||= at(root); boxes = []; }, { capture: true, passive: true });
  // A link that somebody presses before the page has begun (keys.js does not hear it yet) would leave the block empty.
  for (const type of ["click", "submit"]) add.call(window, type, e => { if (!begun && (type === "submit" || e.target.closest?.("a,area"))) e.preventDefault(); }, true);
  add.call(doc, "visibilitychange", look, true);
  look();
  // ---- The scripts of the page. PowerPoint writes each one behind the page, as a plain script without its attributes (a
  // module, a block of data, a shader became one too), and runs it before any style of the page counts: colours were black,
  // sizes wrong. So the builder writes __ihRun(number, attributes, text) for each, and a mark where it stands: there it gets
  // its own element back, as soon as the styles are there.
  const sized = () => doc.querySelectorAll("style,[style],[media],svg").forEach(__pphtmlWritten);
  const scripts = [], put = (stub, n, about, text) => {
    const s = doc.createElement("script"), at = doc.querySelector(`[data-pphtml-at="${n}"]`), all = doc.createElement("template");
    let said = "", there = [];
    doc.write = doc.writeln = (...a) => { there.forEach(n => n.remove()); all.innerHTML = said += a.join(""); s.after(...there = [...all.content.childNodes]); };
    for (const [name, value] of about) s.setAttribute(name, value);
    s.async = false;
    s.textContent = text;
    (at || stub).replaceWith(s);
    if (at) stub.remove();
    sized();
  };
  window.__ihRun = (...a) => scripts.push([doc.currentScript, ...a]);
  // The page is not in PowerPoint's <body> but in an element there, beside others: a grid or a flex box on <body> had another
  // first item, "body > .x" was none, "height: 100%" no height. A mark at the beginning of its body (block.py) tells where. Its
  // content comes out, what stands before the mark goes to <head>, and what is PowerPoint's goes behind the page: its scripts,
  // which have run, and its elements, of which the empty one is as large as the page, because the block becomes as high as that.
  const unpack = () => {
    const mark = doc.querySelector("[data-pphtml-body]"), body = doc.body;
    if (!mark) return;
    if (mark.parentNode !== body) {
      const theirs = [...body.children], all = [...mark.parentNode.childNodes], at = all.indexOf(mark);
      const hide = e => { e.style.cssText = "all:unset!important;position:fixed!important;inset:0!important;visibility:hidden!important"; };
      for (let e = mark.parentNode; e !== body; e = e.parentNode) hide(e);
      body.prepend(...all.slice(at));
      doc.head.append(...all.slice(0, at), ...theirs.filter(e => e.nodeName === "SCRIPT" && !scripts.some(([stub]) => stub === e)));
      for (const e of theirs) if (e.nodeName !== "SCRIPT") { hide(e); root.appendChild(e); }
      // the bare name of an element: that of the page
      for (const n of ["editor", "root", "container"]) Object.defineProperty(window, n, { configurable: true, get: () => body.querySelector("#" + n) || undefined, set: value => Object.defineProperty(window, n, { value, writable: true, configurable: true }) });
    }
    mark.remove();
  };
  const come = () => { begun ||= clock(); look(); };
  const start = left => { try { begin(left); } catch (e) { come(); throw e; } };         // whatever happens: it is seen
  const begin = left => {
    const there = doc.readyState === "complete";        // PowerPoint for Windows loads the page as any other
    if (!there || left > 0 && getComputedStyle(spot).position !== "fixed") return void setTimeout(start, 5, left - there);
    if (left >= 0) return void setTimeout(start, 5, -1);        // the first style counts: so do the others by then
    look();
    Object.defineProperty(doc, "readyState", { configurable: true, get: () => phase });
    Object.defineProperty(doc, "compatMode", { configurable: true, value: "CSS1Compat" });          // mending() sees to it; KaTeX draws nothing in the other mode
    sized();
    const probe = doc.querySelector("[data-pphtml-body] a"), links = new WeakSet(doc.querySelectorAll("a[href],area[href]"));
    unpack();
    for (const t of doc.querySelectorAll("template[shadowrootmode]")) { t.parentNode.attachShadow({ mode: t.getAttribute("shadowrootmode") }).append(t.content); t.remove(); }
    // PowerPoint has a listener on the links of the markup. To a spot of the page it goes itself and leaves the address as it was: no
    // hashchange, no :target. So there its preventDefault, the first on the link, does not count, and keys.js goes. For an address
    // outside it does nothing: the address is shown, if the page did not use the click. (A link of the builder's tells whether
    // there is that listener.) And up to macOS 15 a box of the page that keeps a click for itself (stopPropagation) would let the
    // browser follow a link to another page: nothing would be left in the block.
    let theirs = 0;
    if (probe) add.call(probe, "click", e => { theirs = +e.defaultPrevented; e.preventDefault(); });
    add.call(window, "click", e => {
      const link = e.composedPath().find(x => x.matches?.("a[*|href],area[href]")), { preventDefault } = e;
      if (!link) return;
      const to = link.getAttribute("data-pphtml-to") || link.getAttribute("href") || link.getAttribute("xlink:href") || "", spot = /^#/.test(to), out = /^(https?|mailto|tel):([^?]*)/i.exec(to);
      let used = theirs = 0, kept = false;
      if (probe && links.has(link) && (out || /^#./.test(to))) probe.dispatchEvent(new Event("click", { cancelable: true }));
      const first = theirs;
      e.preventDefault = () => { if (used++ || !first || !spot || e.currentTarget !== link) preventDefault.call(e); };
      if (!spot && !/^(?!https?:|file:|osf:)[a-z][\w+.-]*:/i.test(to)) for (const k of ["stopPropagation", "stopImmediatePropagation"]) { const stop = e[k]; e[k] = () => { stop.call(e); preventDefault.call(e); kept = true; }; }
      setTimeout(() => { if (used > first || !kept && !(first && out)) return; if (out) say(/^h/i.test(to) ? to : out[2]); else go(to); });
    }, true);
    // PowerPoint hands the wheel only to a page with a layer or a box that scrolls: one that listens to it (a map, a chart) gets a layer
    if (scripts.some(x => /wheel/i.test(x[3]))) root.insertAdjacentHTML("beforeend", '<b style="all:unset;position:absolute;top:0;left:0;width:1px;height:1px;visibility:hidden;will-change:transform"></b>');
    time.stand();
    pictures = [...doc.images].filter(i => i.complete && i.naturalWidth);
    // What the page does not use goes on to PowerPoint, which turns the slide for Space and Enter. The keyboard follows
    // them: a page that still has it when its slide leaves keeps the arrow keys from everybody. (Not at once: a key whose
    // frame loses the keyboard while it is handled counts as used.)
    const go = ihKeys(window.pptHtml, key => { if (/^key(13|32)$/.test(key)) setTimeout(() => parent.focus()); return false; }, false);
    // A script that sets the address would take the page out of the block, and up to macOS 15 nothing could stop it.
    const place = { get href() { return location.href; }, set href(to) { go(to); }, assign: go, replace: go, reload: window.__ihAgain };
    window.__ihAt = x => [location, doc.location, parent.location, top.location].includes(x) ? place : x;
    HTMLFormElement.prototype.submit = HTMLFormElement.prototype.requestSubmit;
    // The canvas always has its size: the page is told nothing of the window, which gets its own when the slide comes, or every chart would be drawn anew then.
    add.call(window, "resize", e => { if (upright.size) changed([...upright].map(target => ({ target, addedNodes: [] }))); if (e.isTrusted) e.stopImmediatePropagation(); }, true);
    __pphtmlCalm();
    scripts.forEach(x => put(...x));
    doc.querySelectorAll("[onclick],[onchange]").forEach(asks);
    time.settle();
    phase = "interactive";
    window.__ihRun = (...a) => put(doc.currentScript, ...a);       // one that a script of the page brings in later
    mending();
    __pphtmlGround();
    __pphtmlFrames();
    loaded();
    if (!inner) { doc.fonts.ready.then(() => setTimeout(time.ready)); return come(); }
    inner.walk(doc.fonts.ready, () => !/gone|edit/.test(where())).then(() => { time.ready(); come(); });
  };
  setTimeout(start, 0, 300);
})(__BLOCK__);
