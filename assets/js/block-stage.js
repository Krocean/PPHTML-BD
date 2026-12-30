/* The canvas of a page in a content block: the page is laid out for W x H pixels and scaled to the block. Measured in PowerPoint
   for Mac 16.115 (references/mac-powerpoint.md). No iframe: PowerPoint replaces a block that adds one. */
((W, H, A) => {
  const { screen, Event, Map, Set } = window, doc = document, root = doc.documentElement, style = root.style, EP = Element.prototype, SCROLL = "data-pphtml-scroll", LONG = "data-pphtml-long", ASKED = "data-pphtml-asked", quirks = doc.compatMode === "BackCompat";
  let S = 1, X = 0, Y = 0, Z = 1, V = 1, flat = false, last = "", gap = "", windowSize = "", sheet;
  // what the browser draws on top of everything has no scale but a zoom (below)
  const TOP = ":is(dialog:modal,:popover-open)", within = x => { const n = x.commonAncestorContainer || x; return n.closest ? n : n.parentElement; }, aloft = x => !!within(x)?.closest(TOP);

  // PowerPoint writes the page into a document of its own: attributes of <html> and <body> that are there already are kept, so
  // the page's own are put back. Classes and styles are added to those there.
  const own = (e, list) => {
    if (!e || !list || e.__pphtmlOwn) return;
    e.__pphtmlOwn = true;
    for (const [name, value] of list) try {
      if (name === "class") e.classList.add(...value.split(/\s+/).filter(Boolean));
      else if (name === "style") { if (e.getAttribute(name) !== value) e.style.cssText += ";" + value; } else if (e.getAttribute(name) !== value) e.setAttribute(name, value);
    } catch {}
  };
  own(root, A.html);
  own(doc.body, A.body);
  if (!doc.body) new MutationObserver((_, me) => { if (doc.body) { own(doc.body, A.body); me.disconnect(); } }).observe(root, { childList: true });
  if (A.body && A.body.some(([name]) => name === "onload")) window.__pphtmlOnload = 1;      // block-shim.js calls it

  // ---- The page lives in its canvas: sizes of the window, places of the pointer and of elements are pixels of the canvas.
  const real = name => { const p = Object.getOwnPropertyDescriptor(window, name) || Object.getOwnPropertyDescriptor(Window.prototype, name); return () => p && p.get ? p.get.call(window) : 0; };
  const give = (name, get) => { try { Object.defineProperty(window, name, { configurable: true, get }); } catch {} };
  const width = real("innerWidth"), height = real("innerHeight"), ratio = real("devicePixelRatio"), scrolledX = real("scrollX"), scrolledY = real("scrollY"), jump = window.scrollTo;
  give("innerWidth", () => W);
  give("innerHeight", () => H);
  const sight = window.visualViewport, view = sight && new Proxy(sight, { set: (o, k, v) => { o[k] = v; return true; },
    get: (o, k) => { const v = { width: W, height: H, pageLeft: window.scrollX, pageTop: window.scrollY }[k] ?? o[k]; return typeof v === "function" ? v.bind(o) : v; } });
  if (view) give("visualViewport", () => view);
  // PowerPoint zooms the block to the screen, which the ratio of the browser does not tell (page-head.js)
  give("devicePixelRatio", () => Math.max(1, Math.min(2, ratio() * Math.max(S, Math.min(screen.width / 1280, screen.height / 720)))));

  // get: what a property says goes through f; WebKit has some on a prototype further up. call: f stands in for a function
  const get = (o, name, f) => {
    let p, at = o;
    while (at && !(p = Object.getOwnPropertyDescriptor(at, name))) at = Object.getPrototypeOf(at);
    if (p && p.get && p.configurable) Object.defineProperty(o, name, { configurable: true, enumerable: p.enumerable, get() { return f(p.get.call(this), this); } });
  };
  const call = (o, name, f) => { const m = o[name]; if (typeof m === "function") o[name] = function (...a) { return f(m, this, a); }; };
  const on = () => root.hasAttribute(SCROLL), scrolled = name => doc.body && on() ? doc.body[name] : 0;
  for (const P of [MouseEvent, window.Touch]) if (P) {
    const seen = (names, f) => names.forEach(name => get(P.prototype, name, (v, e) => e.isTrusted === false ? v : f(v)));       // one that a script has made says canvas px already
    seen(["clientX", "x"], v => (v - X) / S);
    seen(["clientY", "y"], v => (v - Y) / S);
    seen(["pageX"], v => (v - X) / S + scrolled("scrollLeft"));
    seen(["pageY"], v => (v - Y) / S + scrolled("scrollTop"));
    seen(["movementX", "movementY"], v => v / S / Z);
  }
  for (const [k, by] of [["X", () => X], ["Y", () => Y]]) {
    get(MouseEvent.prototype, "offset" + k, (v, e) => e.isTrusted && e.target?.nodeType && aloft(e.target) ? v / S : v);
    get(MouseEvent.prototype, "layer" + k, (v, e) => { const at = e["client" + k]; return e.isTrusted ? at - (at * S + by() - v) / Z : v; });
  }
  const plain = () => S === 1 && !X, even = v => Math.round(v / S * 1e3) / 1e3;         // 1280, not 1280.0001: scripts round up
  const box = (r, z = 1) => plain() && z === 1 || !(r.left || r.top || r.width || r.height) ? r : new DOMRect(even(r.left / z - X), even(r.top / z - Y), even(r.width / z), even(r.height / z));
  // One that says its place in units of its own zoom (up to macOS 15 every one, always an IntersectionObserver): in a drawing it has none (block.py)
  const zoomed = (r, x) => within(x)?.parentElement?.closest("svg") ? box(r, V) : aloft(x) ? r : box(r);
  const page = e => e === root || e === doc.body, place = (r, e) => unframed(flat ? zoomed(r, e) : box(r), e);
  for (const P of [EP, Range.prototype]) {
    call(P, "getBoundingClientRect", (m, e, a) => { const at = place(m.apply(e, a), e), b = doc.body; return page(e) && on() ? new DOMRect(at.left - b.scrollLeft, at.top - b.scrollTop, at.width, b.scrollHeight) : at; });
    call(P, "getClientRects", (m, e, a) => { const list = m.apply(e, a); return plain() && !flat ? list : Object.assign(Array.from(list, r => place(r, e)), { item(i) { return this[i] || null; } }); });
  }
  for (const name of ["boundingClientRect", "intersectionRect"]) get(IntersectionObserverEntry.prototype, name, (r, e) => zoomed(r, e.target));
  const dialog = e => e && e.__pphtmlDialog || e;           // what stands for the backdrop of a dialog (below) answers as the dialog
  for (const name of ["elementFromPoint", "elementsFromPoint", "caretRangeFromPoint", "caretPositionFromPoint"])
    call(Document.prototype, name, (m, d, [x, y, ...more]) => { const r = m.call(d, x * S + X, y * S + Y, ...more); return Array.isArray(r) ? [...new Set(r.map(dialog))] : dialog(r); });
  // WebKit scales the place of the outermost <svg> in it, but nothing else: what d3 and others take for the pointer in a chart
  const outer = e => { while (e.ownerSVGElement) e = e.ownerSVGElement; return e; };
  call(SVGGraphicsElement.prototype, "getScreenCTM", (m, e, a) => {
    const r = m.apply(e, a);
    if (!r || plain() || aloft(e)) return r;
    const o = outer(e), p = m.call(o), c = o.getCTM(), k = c && Math.abs(p.a - c.a) + Math.abs(p.b - c.b) < 1e-6 ? 1 : S;
    return Object.assign(r, { a: r.a / k, b: r.b / k, c: r.c / k, d: r.d / k, e: (r.e - p.e) / k + (p.e - X) / S, f: (r.f - p.f) / k + (p.f - Y) / S });
  });
  // <html> says how large the window is, <body> how large the page: PowerPoint's document has it the other way round
  const tall = Object.getOwnPropertyDescriptor(HTMLElement.prototype, "offsetHeight").get;
  get(HTMLElement.prototype, "offsetHeight", (v, e) => e === root ? e.scrollHeight : e === doc.body && on() ? e.scrollHeight : v);
  get(EP, "clientWidth", (v, e) => e === root ? W : e === doc.body && quirks ? e.offsetWidth : v);
  get(EP, "clientHeight", (v, e) => e === root ? H : e === doc.body && quirks ? e.offsetHeight : v);
  get(Document.prototype, "scrollingElement", () => root);
  // ---- Lengths of the window (vw, vh ...) and size tests are answered for the canvas: in the styles of the page (block-shim.js
  // hands over each) and in what a script writes into styles.
  const unit = { w: W, i: W, h: H, b: H, min: Math.min(W, H), max: Math.max(W, H) }, answer = is => is ? "(min-width:0px)" : "(min-width:100000px)";
  const px = v => { const m = /^(-?[\d.]+)\s*(px|r?em)?$/i.exec(v), [a, b] = v.split("/"); return b ? a / b : m ? m[1] * (/em/i.test(m[2]) ? 16 : 1) : NaN; };
  const holds = (a, op, b) => Math.abs(a - b) < 1e-9 ? /=|:/.test(op) : /</.test(op) ? a < b : />/.test(op) && a > b;
  const asked = text => String(text).replace(/\(\s*(?:([^()<>=:]+?)\s*(<=?|>=?|=)\s*)?(?:(min|max)-)?(width|height|aspect-ratio|orientation)\s*(?:(<=?|>=?|=|:)\s*([^()<>=:]+?)\s*)?\)/gi, (all, low, op, edge, name, how, value) => {
    const is = name.toLowerCase(), have = is === "width" ? W : is === "height" ? H : W / H;
    if (is === "orientation") return edge || !/^(portrait|landscape)$/i.test(value) ? all : answer(/^p/i.test(value) === H >= W);
    const tests = [low && [px(low), op, have], value && [have, how === ":" ? /min/i.test(edge) ? ">=" : /max/i.test(edge) ? "<=" : "=" : how, px(value)]].filter(Boolean);
    return !tests.length || tests.some(t => isNaN(t[0] + t[2])) ? all : answer(tests.every(t => holds(...t)));
  });
  // not in a comment, a string or an address, and not in a name: .h-\[60vh\]
  let timed = false;            // an animation goes with the scroll of the document
  // What this WebKit has under another name, or (up to macOS 15) only in parts: a text-decoration with a colour, a style or a width was none.
  // And the lines of a drawing take the pixels of its <svg> times PowerPoint's zoom, which the drawing has already: twice as thick at 1920 x 1080. A plain
  // number stays what it is. An attribute there is made of pixels too, so it is said again in a rule that is weaker than those of the page, as it is itself.
  const line = text => /var\(|\d(?!px\b)[a-z%]/i.test(text) ? text : text.replace(/px\b/gi, "");
  const known = text => text.replace(/(?<![\w-])stroke-(?:width|dash\w+)\s*:[^;{}"']*/gi, line).replace(/(?<![\w-])((?:user-select|box-decoration-break|initial-letter)\s*:[^;{}()"']*)(?=[;}]|$)/gi, "-webkit-$1;$1").replace(/(?<!\\):open\b(?=[^;{}]*\{)/gi, "[open]")
    .replace(/(?<![\w-])text-decoration\s*:((?:[^;{}()!"']|\((?:[^()]|\([^()]*\))*\))+)(![^;}]*)?(?=[;}]|$)/gi, (all, v, rank = "") => {
      const parts = v.match(/(?:[^\s()]|\((?:[^()]|\([^()]*\))*\))+/g) || [], find = (is, or) => { const some = parts.filter(p => is.test(p)); parts.splice(0, 9, ...parts.filter(p => !is.test(p))); return some.join(" ") || or; };
      return parts.length < 2 || CSS.supports("text-decoration", "underline 1px red") ? all : Object.entries({ "": find(/^(?:underline|overline|line-through)$/i, "none"), "-style": find(/^(?:solid|double|dotted|dashed|wavy)$/i, "solid"),
        "-thickness": find(/^(?:[\d.]+[a-z%]|(?:from-font|auto|calc|min|max|clamp)\b)/i, parts.findLast(p => /^var/i.test(p)) || "auto"), "-color": parts[0] || "currentcolor" }).map(([of, is]) => `text-decoration${of}:${is}${rank}`).join(";");
    });
  // WebKit keeps the pixels of a gradient at the zoom that PowerPoint had when the page was loaded, unless one of them goes with the font. Up to macOS 15 only what
  // may hold a percentage goes with the zoom in a calc(): the radius of a circle may not, those of the same ellipse may (but not in Chromium, which needs none of this).
  const soft = (kind, to, first, circle = "", ends) => {
    first = written(first);
    if (!CSS.supports("background-image", "radial-gradient(calc(1px + 0em + 0%) 1px,red,red)")) return kind + to + first + circle;
    const size = /^r/i.test(kind) && !/,|\bat\b/i.test(to), part = to.includes("("), l = `calc(${first} + 0em${size && part ? "" : " + 0%"})`;
    return kind + (size && !part && ends ? `${to.replace(/circle/i, "")}${l} ${first}` : to + l + circle);
  };
  const written = text => typeof text !== "string" || !/\d[sld]?v[whibm]|@media|-timeline|-gradient\(|::marker|decoration|user-select|initial-letter|:open|stroke-[wd]/i.test(text) ? text
    : known(text).replace(/(::marker\s*\{[^{}]*?)(?<![\w-])content\s*:/gi, "$1--pphtml-mark:").replace(/\/\*[^]*?\*\/|(?:url\(\s*)?(?:"[^"\\]*(?:\\[^][^"\\]*)*"|'[^'\\]*(?:\\[^][^'\\]*)*')|url\([^)]*\)|((?:(?<!-webkit-)radial)?-gradient\()((?:(?!url\()[^;{}"'])*?)(?<![\w.#-])(-?(?:\d+\.?\d*|\.\d+)(?:p[xtc]|in|[cm]m|q|[sld]?v(?:[whib]|min|max))\b)(\s+circle)?(?=(\s*(?:,|(?:at|in)\b))?)|(?<![\w.#-]|\\.)(-?(?:\d+\.?\d*|\.\d+))[sld]?v([whib]|min|max)\b|@media[^{;]*|animation-timeline\b(?!\s*:\s*(?:auto|none|initial|unset))|\bscroll\([^()]*\broot\b[^()]*\)/gi,
      (all, kind, to, first, circle, ends, n, of) => kind ? soft(kind, to, first, circle, ends) : of ? +(n * unit[of.toLowerCase()] / 100).toFixed(4) + "px" : /^@/.test(all) ? asked(all) : /^s/i.test(all) ? /\b(x|inline)\b/i.test(all) ? "--pphtml-x" : "--pphtml-y" : /^a/i.test(all) ? (timed = true, all) : all);
  const sheets = text => written(text).replace(/(?<![\w-])display\s*:\s*((?:inline-)?block|inline)(?=\s*[;}!])/gi, "display:var(--pphtml-b,$1)");           // or a list item: there block-shim.js wants one
  const Scroll = window.ScrollTimeline, lines = new Set();
  let pen;
  for (const name of ["ScrollTimeline", "ViewTimeline"]) { const T = window[name]; if (T) window[name] = class extends T { constructor(o = {}) { super(name[0] === "S" && (!o.source || o.source === root) ? { ...o, source: doc.body } : o); timed = true; } }; }
  window.__pphtmlWritten = e => {
    const css = /^style$/i.test(e.nodeName) && !e.__pphtml && e.textContent, change = (name, f) => { const was = e.getAttribute(name), now = was && f(was); if (now !== was) if (name === "style") e.style.cssText = now; else e.setAttribute(name, now); };
    if (css && css !== e.__pphtmlSaid) { stale = true; e.__pphtmlSaid = sheets(css); if (css !== e.__pphtmlSaid) e.textContent = e.__pphtmlSaid; }
    change("style", written);
    change("media", asked);
    if (!(e instanceof SVGSVGElement)) return;
    for (const name of ["width", "height"]) change(name, written);
    for (const name of ["stroke-width", "stroke-dasharray", "stroke-dashoffset"]) {
      const v = e.getAttribute(name), rule = `@layer pphtml{svg[${name}="${v}"]{${name}:${v && line(v)}}}`;
      if (!v || lines.has(rule) || lines.size > 99) continue;
      lines.add(rule);
      (pen ||= doc.head.appendChild(Object.assign(doc.createElement("style"), { __pphtml: true }))).append(rule);
    }
  };
  call(window, "matchMedia", (m, _, [query]) => m.call(window, asked(query)));
  const deep = v => typeof v === "string" ? written(v) : Array.isArray(v) ? v.map(deep) : v && v.constructor === Object ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, deep(x)])) : v;
  call(EP, "animate", (m, e, [frames, ...more]) => m.call(e, deep(frames), ...more));
  for (const name of ["insertRule", "replace", "replaceSync"]) call(CSSStyleSheet.prototype, name, (m, s, [text, ...more]) => { stale = true; return m.call(s, sheets(text), ...more); });
  const rules = CSSStyleDeclaration.prototype, whole = Object.getOwnPropertyDescriptor(rules, "cssText");
  call(rules, "setProperty", (m, s, [name, v, ...more]) => {
    const is = name + ":" + v, as = known(is), set = (n, x) => m.call(s, n, written(x), ...more);
    if (as === is) set(name, v); else as.split(";").forEach(d => set(...d.split(":")));
  });
  Object.defineProperty(rules, "cssText", { ...whole, set(v) { whole.set.call(this, written(v)); } });
  const says = (name, css) => Object.defineProperty(Object.getPrototypeOf(style), name, { configurable: true, enumerable: true, get() { return this.getPropertyValue(css); }, set(v) { this.setProperty(css, v); } });
  for (const name in style) if (typeof style[name] === "string" && !/^\d|^cssText$/.test(name)) says(name, name === "cssFloat" ? "float" : name.replace(/^webkit(?=[A-Z])|[A-Z]/g, c => "-" + c.toLowerCase()));
  says("userSelect", "-webkit-user-select");
  // what is a list item only for the height of its lines (block-shim.js) says that it is a block
  const whose = new WeakMap();
  call(window, "getComputedStyle", (m, _, [e, part]) => { const s = m.call(window, e, part); if (!part) whose.set(s, e); return s; });
  call(rules, "getPropertyValue", (m, s, [name]) => { const v = m.call(s, name); return v === "list-item" && whose.get(s)?.hasAttribute("data-pphtml-item") ? "block" : v; });
  // the style sheets of the page are the first ones
  get(Document.prototype, "styleSheets", v => Object.assign([...v].filter(s => s.ownerNode !== stage() && !(s.ownerNode && s.ownerNode.__pphtml)), { item(i) { return this[i] || null; } }));

  // ---- A page that is longer than its window. The scale of <html> holds what is position:fixed, so a scrolled window would carry it
  // away, and PowerPoint for Mac hands the wheel only to a box that scrolls. So <body> scrolls instead, inside the canvas, and all that
  // tells or changes the place of the document goes to <body>. A page that fits is left as it is.
  let want = "", classes = "", seen = false, fixedAt = 0, hash = location.hash, goal = null, goneAt = 0, ground = "", rolledAt = 0;
  let changed = [], tender = false, stale = false, young = Date.now(), natural = 0, reach = 0, broad = 0, grown = 0, fits = false, handed = false;
  const high = Object.getOwnPropertyDescriptor(EP, "scrollHeight").get, wide = Object.getOwnPropertyDescriptor(EP, "scrollWidth").get;
  const stage = () => sheet = sheet || [...doc.querySelectorAll("style")].find(s => s.textContent.startsWith("/* ppt-html fit stage */"));
  // while the page is asked and changed here, nothing begins to glide, as with "* { transition: all .3s }" (block.py): what the page has set
  // going has begun by then, because getAnimations is also a look, and goes on
  const ask = f => {
    const first = !root.hasAttribute(ASKED);
    if (first) doc.getAnimations();
    root.setAttribute(ASKED, "");
    const said = first ? __pphtmlMend(f) : f();
    if (first) root.toggleAttribute(ASKED, !doc.getAnimations());
    return said;
  };
  // what the page itself says: for a moment without what holds it in the canvas
  const bare = (names, read) => ask(() => {
    const mine = names.filter(k => style.getPropertyPriority(k)).map(k => [k, k === "transform" ? last : style.getPropertyValue(k)]), b = doc.body, x = b.scrollLeft, y = b.scrollTop, was = root.getAttribute(SCROLL);     // which rounds
    [SCROLL, "data-pphtml-handed"].forEach(k => root.removeAttribute(k));
    mine.forEach(([k]) => style.removeProperty(k));
    const said = read();
    mine.forEach(([k, v]) => style.setProperty(k, v, "important"));
    if (was !== null) root.setAttribute(SCROLL, was);
    root.toggleAttribute("data-pphtml-handed", handed);
    if (on() && (b.scrollTop !== y || b.scrollLeft !== x)) b.scrollTo({ left: x, top: y, behavior: "instant" });
    return said;
  });
  // which ways a reader could scroll the document in a browser: " x", " y". One screen of several stays where it is (step.js).
  const wish = () => !doc.body || !stage() || window.__ihStep?.still ? "" : bare(["overflow", "transform", "height", "min-height"], () => {
    const free = /auto|scroll|visible/, [a, b] = [root, doc.body].map(e => getComputedStyle(e)), most = Math.max(H, height()) + 1;
    handed = a.overflowX === "visible" && a.overflowY === "visible";           // what <body> says about it is then said of the window: margins still go through <body>
    const { overflowX: across, overflowY: down } = handed ? b : a;
    // how high <html> is in a browser, where its window is the canvas: that of PowerPoint is higher, and <html> would fill it
    for (const [k, auto] of [["height", "fit-content"], ["min-height", 0]]) style.setProperty(k, String(root.computedStyleMap().get(k)).replace("auto", auto).replace(/([\d.]+)%/g, (_, n) => n * H / 100 + "px"));
    root.removeAttribute(LONG);
    const ends = () => [tall, high].map(f => f.call(root)), edge = quirks ? H + 1 : most;
    let size = ends();
    // <body> is as high as its contents (block.py) and keeps their last margin in itself so. With "auto" that goes on below it, as in a browser, but
    // in WebKit also where a "min-height" has made <body> higher: the lower page of the two is right. "auto" would fill the window of PowerPoint,
    // too, which is much higher for a moment as a show begins: not where as much stands above it.
    if (Math.max(...size) > H + 1) {
      style.setProperty("margin-top", height() + "px", "important");
      root.setAttribute(LONG, "");
      const auto = ends();
      if (Math.max(...auto) < Math.max(...size)) { size = auto; grown = tall.call(doc.body); } else root.removeAttribute(LONG);
      style.setProperty("margin-top", 0, "important");
    }
    const over = size[1], beside = (broad = wide.call(root)) > W + 1, below = (natural = size[0]) > H + 1 || over > edge, own = high.call(doc.body) > most;
    const to = (beside && free.test(across) ? " x" : "") + (free.test(down) && (below || own && free.test(b.overflowY)) ? " y" : "");
    reach = Math.max(natural, over > edge ? over : H);
    fits = !beside && !below && !own;
    for (const k of ["height", "min-height"]) style.removeProperty(k);
    if (!/y/.test(to)) root.removeAttribute(LONG);
    return to;
  });
  // the heights of <html> and <body> as the page says them (block-shim.js)
  window.__pphtmlSays = () => stage() && root.computedStyleMap ? bare(["height"], () => [root, doc.body].map(e => String(e.computedStyleMap().get("height")).replace("fit-content", "auto"))) : [];
  // can the document still be scrolled that way (1 down, -1 up)? (keys.js)
  window.__pphtmlRoom = way => { const b = doc.body; return !!b && /y/.test(on() ? want : wish()) && (way < 0 ? on() && b.scrollTop > 2 : !on() || b.scrollTop + port("Height") < b.scrollHeight - 2); };
  const port = side => side === "Width" ? doc.body.offsetWidth : tall.call(doc.body);
  const relay = e => { rolledAt = Date.now(); if (e.target === doc.body) doc.dispatchEvent(new Event(e.type, { bubbles: true })); };
  const home = () => jump.call(window, { left: 0, top: 0, behavior: "instant" });
  const enter = () => ask(() => {
    const b = doc.body, x = scrolledX(), y = scrolledY();
    if (!b) return false;
    if (x || y) home();
    if (!on()) {
      want = wish();
      if (fits) return false;           // and a script that scrolls it does nothing
      const [more, after] = still(b);
      for (const type of ["scroll", "scrollend"]) b.addEventListener(type, relay);
      root.setAttribute(SCROLL, "on" + want + more);
      after();
      classes = said();
    }
    if (x || y) { b.scrollLeft = x / S; b.scrollTop = y / S; }
    return true;
  });
  // Styles that come later, a class, another height: what was changed for the scroll is taken back, and the page laid out anew.
  const back = list => { for (const [e, name, mine, was, how] of list.reverse()) if (e.style.getPropertyValue(name) === mine) e.style.setProperty(name, was, how); };
  const again = () => ask(() => {
    const b = doc.body, { scrollLeft: left, scrollTop: top } = b;
    b.scrollTo({ left: 0, top: 0, behavior: "instant" });          // Chrome keeps the place of a box that scrolls no more
    back(changed.splice(0));
    root.removeAttribute(SCROLL);
    enter();
    b.scrollTo({ left, top, behavior: "instant" });
  });
  // A box that scrolls lays out what is in it by other rules than <body> did. So that nothing moves: its margins become padding
  // and what is above and beside it scrolls too, but not where it is a sheet of its
  // own on the ground of <html>; what was centred in it begins at the top, and a part that is taller than the window stays so.
  const still = b => {
    const css = getComputedStyle, s = css(b), n = v => parseFloat(v) || 0, at = e => e.getBoundingClientRect(), r = at(b), say = (name, v) => b.style.setProperty(name, v + "px");
    const set = (e, all) => { for (const [k, v] of Object.entries(all)) { const was = [e.style.getPropertyValue(k), e.style.getPropertyPriority(k)]; e.style.setProperty(k, v, "important"); changed.push([e, k, e.style.getPropertyValue(k), ...was]); } };
    const hung = e => e.offsetParent === b && css(e).position === "absolute", loose = s.position === "static", rim = k => n(s["border" + k + "Width"]), whole = (blank(root) || blank(b)) && !rim("Top") && !rim("Left") && s.boxShadow === "none", around = css(root), [top, bottom] = ["Top", "Bottom"].map(k => n(s["margin" + k]) + n(around["padding" + k]));
    const flex = /flex/.test(s.display) && s.flexDirection, tracks = /grid/.test(s.display) && s.gridTemplateRows, col = /^col/.test(flex), wraps = col && s.flexWrap !== "nowrap", outside = whole ? 0 : top + bottom;
    // <body> becomes as high as the window, and not wider than it: by so much it was higher and wider
    const first = r.top - (whole ? 0 : top), higher = (root.hasAttribute(LONG) ? grown : tall.call(b)) - H + outside, wider = Math.max(0, r.right - W, s.direction === "rtl" ? -r.left : 0), over = [];
    for (const e of b.children) if (css(e).position === "sticky") set(e, { position: "static" });
    const stuck = changed.splice(0);
    const were = [...b.children].filter(e => at(e).height && !/absolute|fixed/.test(css(e).position)).sort((p, q) => css(p).order - css(q).order).map(e => [e, at(e), css(e).width, css(e).height]);
    // (not by "width": WebKit does not ask for the width of a text then, and after PowerPoint's zoom has changed it goes on with the old one)
    const firm = width => ({ "min-width": width, "max-width": width });
    if (wider > 1) { for (const [e, , width] of were) set(e, { ...firm(width), flex: "none" }); if (tracks) set(b, { "grid-template-columns": s.gridTemplateColumns }); }
    // What hangs in <body> counts from its box from now on, and not from that of the window (or of <html>, where that has a position) or from the
    // end of a higher one: by so much that box was further down and to the right, higher and wider
    const long = around.position === "static" ? 0 : natural - H;
    const [dy, dh, dx, dw] = !loose ? [first, higher, whole ? r.left : 0, whole ? r.width - W : wider] : whole ? [0, long, 0, 0] : [-top - rim("Top"), outside + rim("Top") + rim("Bottom") + long, -r.left - rim("Left"), W - r.width + wider + rim("Left") + rim("Right")];
    tender = false;
    if (Math.abs(dy) + Math.abs(dh) + Math.abs(dx) + Math.abs(dw) > 1) {
      if (!loose) for (const p of ["before", "after"]) { const c = css(b, "::" + p); if (c.content !== "none" && c.position === "absolute" && c.top === "0px" && c.bottom === "0px") over.push(" ::" + p); }
      for (const e of b.querySelectorAll("*")) if (hung(e) && e.computedStyleMap) for (const [k, by, from] of [["top", dh, dy], ["bottom", dh, -dh - dy], ["height", dh], ["min-height", dh], ["max-height", dh], ["left", dw, dx], ["right", dw, -dw - dx], ["width", dw], ["min-width", dw], ["max-width", dw]]) {
        const v = String(e.computedStyleMap().get(k)), to = (/(-?[\d.]+)%/.exec(v) || [0, 0])[1] / 100 * by + (v !== "auto" && from || 0);
        if (to) { tender = true; set(e, { [k]: `calc(${v} + ${to}px)` }); }
      }
    }
    say("--pphtml-more", higher + first);
    if (/rev/.test(col && flex)) were.reverse().forEach(([e], order) => set(e, { order }));
    if (col) set(b, { "flex-flow": "column", "justify-content": "flex-start" }); else if (tracks) set(b, { "align-content": "start" });
    if (Math.abs(r.left) + Math.abs(W - r.right) > .1 || top || bottom) {
      set(root, { padding: whole ? 0 : `${around.paddingTop} 0 ${around.paddingBottom}` });
      if (whole) for (const [k, v] of [["top", r.top], ["bottom", bottom], ["left", Math.max(0, r.left)], ["right", Math.max(0, W - r.right)]]) set(b, { ["margin-" + k]: 0, ["padding-" + k]: v + n(s["padding-" + k]) + "px" });
      set(b, { "max-width": "none", "min-width": 0, width: (whole ? W : r.width - wider) + "px", "margin-left": whole ? 0 : r.left + "px", "margin-right": 0 });
    }
    style.setProperty("--pphtml-mv", outside + "px");
    // <body> scrolls exactly as far as the page does in a browser
    const end = reach - outside - rim("Top") - rim("Bottom");
    return [(loose ? " rel" : "") + (col ? " col" : "") + over.join(""), () => {
      const off = v => Math.abs(v) > .5 && (tender = true), lost = ([e, was]) => off(at(e).height - was.height), up = ([e, was]) => was.top - at(e).top;
      // Parts whose height or place came from the height of <body>: all begin at the start of their line, a column that wraps stands in one
      // (it would wrap sooner now), and each goes to its place by its margins. In a column all that follows moves along.
      if ((flex || tracks) && (wraps || off(Math.max(0, b.scrollHeight - end)) || were.some(one => lost(one) || off(up(one))))) {
        set(b, { "padding-bottom": 0 });
        if (tracks) set(b, { "grid-template-rows": tracks.replace(/[\d.]+px/g, "minmax($&,auto)") });
        for (const [e, , width] of were) set(e, { "margin-top": 0, "margin-bottom": 0, ...!col && { "align-self": "start" }, ...wraps && { "align-self": "flex-start", ...firm(width), "margin-left": 0, "margin-right": 0 } });
      }
      for (const one of were) for (const v of ["auto", one[3]]) if (lost(one)) set(one[0], { height: flex ? "auto" : v, "min-height": flex ? v : 0, "max-height": "none", ...col && { flex: "none" } });
      for (const one of were) {
        const [e, was] = one, y = up(one), x = was.left - at(e).left, { marginTop, marginBottom, marginLeft, marginRight } = css(e);
        if ((flex || tracks) && off(y)) set(e, { "margin-top": n(marginTop) + y + "px", ...!col && { "margin-bottom": n(marginBottom) - y + "px" } });
        if ((wider > 1 || wraps) && off(x)) set(e, { "margin-left": n(marginLeft) + x + "px", "margin-right": n(marginRight) - x + "px" });
      }
      // margins that went through <body> are inside now
      const floats = were.filter(([e]) => css(e).float !== "none"), flow = were.find(one => !floats.includes(one)), pad = n(s.paddingTop), left = pad + (flow ? up(flow) : 0), lift = (e, y) => set(e, { "margin-top": n(css(e).marginTop) + y + "px" });
      if (Math.abs(left - pad) > .5) set(b, { "padding-top": Math.max(0, left) + "px" });
      if (left < -.5) lift(flow[0], left);
      for (const one of floats) if (off(up(one))) lift(one[0], up(one));
      // the padding and the last margin do not count behind parts that hang out of it, and a height that <body> or <html> has of its own is that
      // of a box in the shadow of <body>
      const beyond = b.scrollHeight - end, ends = (flex || tracks ? were.slice(-1) : were).map(([e]) => [e, at(e), at(e).bottom + n(css(e).marginBottom)]), low = Math.max(...ends.map(x => x[2])) - beyond, deep = Math.max(...ends.map(x => x[1].top));
      if (off(beyond / 2)) if (beyond > 0) { for (const [e, { bottom }, to] of ends) if (bottom > deep && to > low) set(e, { "margin-bottom": low - bottom + "px" }); } else { shade(); set(b, { "--pphtml-own": end + "px" }); }
      const side = broad - W + b.offsetWidth - rim("Left") - rim("Right");
      if (/x/.test(want) && side > wide.call(b) + 1) { shade(); set(b, { "--pphtml-wide": side + "px" }); }
      back(stuck);
      // what sticks (block-shim.js) counts from where the border and the padding end, and not from the edge of the window
      for (const k of ["Top", "Right", "Bottom", "Left"]) set(b, { ["--pphtml-" + k.toLowerCase()]: n(s["padding" + k]) + rim(k) + "px" });
    }];
  };
  // The ground of the page is that of <html>, or else of <body>. WebKit paints it as wide as the window of the block and not as the page, which
  // is scaled: a quarter was left white. Boxes behind everything show it whole, over a blank one as in a browser: the slide is not to shine through,
  // and half a colour not to count twice. A picture can end a pixel before its box: there is a larger one below. They stand beside <body> and look as
  // it does. Only where a picture goes with a page that scrolls they are in the shadow of <body>, which no selector and no script of the page
  // finds; there is also what gives a page a height of its own. With a shadow WebKit builds all of <body> anew for each element that comes into it.
  const pictured = e => e.computedStyleMap().getAll("background-image").some(v => v.value !== "none"), blank = e => !pictured(e) && /^transparent$|[,/] 0\)$/.test(getComputedStyle(e).backgroundColor);
  const LOOK = ["color", "position", "size", "repeat", "blend-mode", "image"].map(k => "background-" + k), grounds = [-3, 2, 0].map(() => doc.createElement("pphtml-i"));
  let look = [], mark = "", spread = "", follows = false;
  const shade = () => {
    const b = doc.body;
    if (!b.shadowRoot) b.attachShadow({ mode: "open" }).innerHTML = '<slot></slot><b style="all:unset;position:absolute;top:0;left:0;width:var(--pphtml-wide,1px);height:var(--pphtml-own,1px);visibility:hidden;pointer-events:none"></b>';
    return b.shadowRoot;
  };
  const dye = () => {
    const b = doc.body, from = blank(root) ? b : root, s = getComputedStyle(from), picture = pictured(from), stays = /fixed/.test(s.backgroundAttachment), goes = picture && !stays && on() && /y/.test(want);
    // it takes 40 ms to ask for a photograph: only when a class or a style of the page may have brought another one
    const news = [root, b].map(e => e.className + /url\([^]*/.exec(e.getAttribute("style"))) + (from === b), same = picture && news === mark && look[5].length > 1e5;
    let was = look;
    look = LOOK.map((k, n) => n === 5 && same ? was[5] : s.getPropertyValue(k));
    mark = news;
    const photo = /url\(/.test(look[5]), way = [picture, photo, goes, stays, natural].join();
    if (way !== spread) {
      spread = way;
      was = [];
      grounds.forEach(i => { i.style.cssText = "display:none"; });
      (goes ? shade() : root).append(...grounds);
      const all = goes ? Math.max(H, b.scrollHeight) : H, high = picture && !stays ? natural : all;
      grounds.forEach((i, n) => {
        const by = photo && [-3, 2, 0][n];
        if (n || photo) i.style.cssText = `all:unset;position:${goes ? "absolute" : "fixed"};top:${+by}px;left:${+by}px;width:${W - 2 * by}px;height:${high - 2 * by}px;padding-bottom:${Math.max(0, all - high)}px;z-index:-2147483648;pointer-events:none;background:canvas;background:light-dark(#fff,#121212) content-box border-box`;
      });
    }
    look.forEach((v, n) => { if (v !== was[n]) for (const i of [0, 2]) grounds[i].style.setProperty(LOOK[n], v); });
    if (!follows && from.getAnimations().some(a => a.playState === "running")) { follows = true; requestAnimationFrame(() => { follows = false; dye(); }); }
  };
  window.__pphtmlGround = () => {
    const b = doc.body, now = () => [timed, on(), high.call(root), high.call(b), Math.max(H, tall.call(b)), b.style.height + b.style.minHeight, tender && [...b.children].reduce((n, e) => n + (e.offsetHeight || 0), 0)].join();
    // the nearest scroller of something fixed is the window, which does not scroll here
    if (!b) return;
    if (timed && Scroll && on()) for (const a of doc.getAnimations()) if (a.timeline instanceof Scroll && a.timeline.source !== b && page(a.timeline.source || root) && fixed(a.effect?.target)) a.timeline = new Scroll({ source: b, axis: a.timeline.axis });
    const due = on() && (stale || tender || changed[0] && (Date.now() - young < 3000 || b.scrollHeight <= port("Height")));
    if (!stale && ground === now() || due && rolling()) return dye();           // to ask the page lays it out twice
    if (due) again(); else if (!on() && wish()) enter();
    if (stale) mark = "";
    spread = "";
    dye();
    stale = false;
    ground = now();
  };
  // A class of <html> or <body> can change what scrolls and where the page stands, their styles, and a dialog that opens. Only a class that
  // says so in a rule counts: to ask the page (bare) ends a smooth scroll. Not at once: keys.js holds the page for a moment.
  const rolling = () => Date.now() - Math.max(rolledAt, goneAt) < 200;
  const locks = new Map(), lock = name => {
    const rule = new RegExp("\\." + name.replace(/[^\w-]/g, "\\\\?\\$&") + "(?![\\w-])(?:[^{}]*\\{[^}]*overflow|[^\\s>+~{},]*\\s*(?:,[^{}]*)?\\{[^}]*(?:margin|padding|width|height|display|position|flex|grid|align|justify))");
    if (!locks.has(name)) locks.set(name, [...doc.querySelectorAll("style")].some(s => rule.test(s.textContent)));
    return locks.get(name);
  };
  const said = () => [root, doc.body].map(e => e && [...e.classList].filter(lock)) + "|" + (doc.body && doc.body.style.overflow + doc.body.style.overflowY) + "|" + (style.getPropertyPriority("overflow") ? "" : style.overflow + style.overflowY) + open.size;
  const watcher = new MutationObserver(list => setTimeout(() => { if (list.some(x => x.attributeName === "dir")) fit(); watch(); if (doc.body) dye(); }));
  const watch = () => {
    const b = doc.body;
    if (b && !seen) { seen = true; watcher.observe(b, { attributeFilter: ["class", "style", "dir"] }); }
    if (on() && said() !== classes && (!rolling() || /hidden/.test(b.style.overflow))) again();
  };
  watcher.observe(root, { attributeFilter: ["class", "style", "dir"] });
  setTimeout(watch);
  addEventListener("change", () => { mark = ""; setTimeout(dye); }, true);          // a page that is dark by :has(:checked)
  // The wheel: the browser scrolls <body> by itself, but not over something fixed. Unless the page takes it or a box there scrolls, it
  // scrolls <body> here: a notch glides, several add up to one glide; the small steps of a trackpad follow the finger.
  const inner = (e, dx, dy) => {
    for (const free = /auto|scroll/; e && e !== doc.body && e !== root; e = e.parentNode || e.host) {
      if (e.nodeType !== 1) continue;
      const s = getComputedStyle(e);
      if (dy && free.test(s.overflowY) && (dy > 0 ? e.scrollTop + e.clientHeight < e.scrollHeight - 1 : e.scrollTop > 0)) return true;
      if (dx && free.test(s.overflowX) && (dx > 0 ? e.scrollLeft + e.clientWidth < e.scrollWidth - 1 : e.scrollLeft > 0)) return true;
    }
    return false;
  };
  const wheel = e => {
    const b = doc.body, now = Date.now(), unit = [1, 16, H][e.deltaMode];
    if (!b || !on() || !e.isTrusted || e.defaultPrevented || e.ctrlKey || e.target !== root && !fixed(e.target)) return;
    const dx = /x/.test(want) ? e.deltaX * unit / Z : 0, dy = /y/.test(want) ? e.deltaY * unit / Z : 0, clip = (v, most) => Math.max(0, Math.min(most, v));
    if (!dx && !dy || inner(e.composedPath()[0], dx, dy)) return;
    e.preventDefault();
    if (Math.max(Math.abs(dx), Math.abs(dy)) * Z < 50) { goal = null; b.scrollBy({ left: dx, top: dy, behavior: "instant" }); return; }
    if (!goal || now - goneAt > 450) goal = { left: b.scrollLeft, top: b.scrollTop };
    goneAt = now;
    goal = { left: clip(goal.left + dx, b.scrollWidth - port("Width")), top: clip(goal.top + dy, b.scrollHeight - port("Height")) };
    b.scrollTo({ ...goal, behavior: "smooth" });
  };
  const add = window.addEventListener, listen = () => add.call(window, "wheel", wheel, { passive: false });
  listen();
  window.addEventListener = function (type, f) {            // ours comes after those of the page, also after later ones
    add.apply(window, arguments);
    if (type === "wheel" && f !== wheel) { window.removeEventListener("wheel", wheel); listen(); }
  };
  const far = (x, y) => x && typeof x === "object" ? !!(+x.top || +x.left) : !!(+x || +y);
  const pass = (o, name, is) => call(o, name, (m, e, a) => doc.body && is(e) && (on() || far(...a) && enter()) ? (rolledAt = Date.now(), doc.body[name](...a)) : m.apply(e, a));
  for (const name of ["scrollTo", "scroll"]) {
    pass(window, name, () => true);
    pass(EP, name, e => e === root || e === doc.body && quirks && !on());
  }
  // WebKit moves by less than it is told where PowerPoint zooms the block (595 px for 630): from place to place instead
  for (const [o, x, y, go] of [[window, "scrollX", "scrollY", scrollTo], [EP, "scrollLeft", "scrollTop", EP.scrollTo]])
    call(o, "scrollBy", (_, e, [a, b]) => { const by = a && typeof a === "object" ? a : { left: a, top: b }; go.call(e, { left: e[x] + (+by.left || 0), top: e[y] + (+by.top || 0), behavior: by.behavior }); });
  for (const [name, of] of [["scrollX", "scrollLeft"], ["pageXOffset", "scrollLeft"], ["scrollY", "scrollTop"], ["pageYOffset", "scrollTop"]]) { const was = real(name); give(name, () => doc.body && on() ? doc.body[of] : was() / S); }
  for (const name of ["scrollTop", "scrollLeft"]) {
    const p = Object.getOwnPropertyDescriptor(EP, name), b = e => doc.body && e === root && on() ? doc.body : e;
    Object.defineProperty(EP, name, { ...p, get() { return p.get.call(b(this)); }, set(v) { if (doc.body && !on() && +v && (this === root || this === doc.body && quirks)) enter(); p.set.call(b(this), v); } });
  }
  // An element out of the canvas that only the document can bring in: <body> scrolls. For one in a fixed box it does not.
  const fixed = e => { for (; e && e.nodeType === 1 && e !== doc.body; e = e.parentNode) if (getComputedStyle(e).position === "fixed") return true; return false; };
  const needs = e => {
    const r = e.getBoundingClientRect();
    if (r.top >= -1 && r.bottom <= H + 1 && r.left >= -1 && r.right <= W + 1 || fixed(e)) return false;
    for (let p = e.parentNode; p && p.nodeType === 1 && p !== doc.body; p = p.parentNode) { const s = getComputedStyle(p); if (s.overflowX !== "visible" || s.overflowY !== "visible") return false; }
    return true;
  };
  call(EP, "scrollIntoView", (m, e, a) => {
    if (fixed(e)) fixedAt = Date.now(); else if (!on() && doc.body && needs(e)) enter();
    rolledAt = Date.now();
    if (!(e instanceof SVGElement)) return m.apply(e, a);
    // a drawing counts for smaller than it is by PowerPoint's zoom: a box in its place
    const i = doc.createElement("pphtml-i"), r = e.getBoundingClientRect();
    i.style.cssText = `all:unset;display:block;position:relative;width:${r.width}px;height:${r.height}px;margin:0 ${-r.width}px ${-r.height}px 0;scroll-margin:${getComputedStyle(e).scrollMargin}`;
    outer(e).before(i);
    const { left, top } = i.getBoundingClientRect();
    i.style.translate = `${r.left - left}px ${r.top - top}px`;
    m.apply(i, a);
    i.remove();
  });
  // What gets the keyboard comes into sight in the page; the browser would bring it into the window of the block, which is another one.
  const clipped = e => {
    const r = e.getBoundingClientRect(), out = q => r.top < q.top - 1 || r.bottom > q.bottom + 1 || r.left < q.left - 1 || r.right > q.right + 1;
    for (let p = e.parentElement; p && p !== doc.body; p = p.parentElement) { const s = getComputedStyle(p); if (s.overflowX + s.overflowY !== "visiblevisible" && out(p.getBoundingClientRect())) return true; }
    return out({ top: 0, bottom: H, left: 0, right: W });
  };
  call(HTMLElement.prototype, "focus", (m, e, [how]) => { m.call(e, { ...how, preventScroll: true }); if (!how?.preventScroll && clipped(e)) e.scrollIntoView({ block: "center", inline: "nearest" }); });
  // to the spot of the page that its address names (keys.js too)
  window.__pphtmlSpot = () => {
    const how = { behavior: getComputedStyle(root).scrollBehavior === "smooth" ? "smooth" : "auto" };
    let to = null;
    hash = location.hash;
    try { const name = decodeURIComponent(hash.slice(1)); to = doc.getElementById(name) || doc.getElementsByName(name)[0]; } catch {}
    if (to) to.scrollIntoView(how); else if (/^(#top)?$/i.test(hash)) window.scrollTo({ left: 0, top: 0, ...how });
  };
  // The size of what scrolls, as a browser says it. In quirks mode that of <html> is in canvas px; that of the window is in px
  // of the block and at least as large as it, so a short page is measured by its <body>.
  const size = (name, canvas, edge) => get(EP, name, (v, e) => {
    const b = doc.body, top = e === root;
    if (!b || !top && !(e === b && quirks && !on())) return v;
    if (on() || top && quirks) return Math.max(canvas, on() ? Math.round(b[name] + (edge === "bottom" && parseFloat(style.getPropertyValue("--pphtml-mv")) || 0)) : v);
    return edge === "bottom" && v > height() + 1 ? Math.round(v / S) : Math.max(canvas, Math.ceil(b.getBoundingClientRect()[edge] - 1e-6));
  });
  size("scrollHeight", H, "bottom");
  size("scrollWidth", W, "right");
  // the window scrolled all the same (a focus, an address with #): back to its corner, and the way goes to <body>, if it is more
  // than the edge that a block has around its page
  addEventListener("scroll", e => {
    const b = doc.body, x = scrolledX(), y = scrolledY();
    if (e.target !== doc || !b || !x && !y) return;
    if (x + y < 3 || fixed(doc.activeElement) || Date.now() - fixedAt < 1000) return home();
    if (on()) { home(); b.scrollLeft += x / S; b.scrollTop += y / S; } else enter();
    if (location.hash !== hash) __pphtmlSpot();
  }, true);
  // PowerPoint for Mac only writes the address
  addEventListener("hashchange", () => setTimeout(() => { if (location.hash !== hash) __pphtmlSpot(); }, 50));

  // ---- What a browser puts on top of everything, a popover or a <dialog> by showModal(), is drawn outside the scale of <html>. It
  // gets that as a zoom (block.py), with the lengths of its text, which it would inherit without one. An anchor is looked for where it
  // would be without the scale: something stands in for it there, and looks as if it were in its place.
  const anchors = new Map(), laid = new Map(), opens = e => e.popoverTargetElement || e.commandForElement;
  let pressed = null;
  const lift = e => { const css = e.computedStyleMap?.(); if (css) for (const k of ["line-height", "letter-spacing", "word-spacing", "text-indent"]) e.style.setProperty(k, String(css.get(k))); };
  const moor = () => anchors.forEach((i, by) => {
    const r = by.getBoundingClientRect(), x = r.left * S + X, y = r.top * S + Y;
    if (!by.isConnected) i.remove();
    i.style.cssText = `all:unset;position:fixed;pointer-events:none;anchor-name:${i.names};left:${x}px;top:${y}px;width:${r.width * S}px;height:${r.height * S}px;transform-origin:0 0;transform:translate(${r.left - x}px,${r.top - y}px) scale(${1 / S})`;
  });
  // They stand in the window, which PowerPoint for Mac makes higher than what is seen of it: what counts from its lower end, or in
  // per cent of its height, is to count from the canvas. An animation without a duration adds the difference: that leaves the style
  // and the transitions of the page as they are. One that hangs on an anchor turns over or moves up where it would end below.
  const free = e => { laid.get(e)?.forEach(a => a.cancel()); laid.delete(e); };
  const lay = e => {
    window.__pphtmlSeen();
    free(e);
    const more = (height() - Y) / S - H, css = more > 2 && e.matches(TOP) && e.computedStyleMap?.(), low = () => e.getBoundingClientRect().bottom - H, was = low(), mine = [];
    if (!css) return;
    laid.set(e, mine);
    const shift = (k, v, composite = "add") => mine.push(e.animate({ [k]: v }, { duration: 0, fill: "both", composite }));
    const turn = (bottom = "", alignSelf = "") => Object.assign(e.style, { bottom, alignSelf });
    anchors.forEach(i => { i.style.marginTop = "9px"; });
    const hangs = low() !== was;
    moor();
    if (hangs && was > 1 && /flip-block/.test(getComputedStyle(e).positionTryFallbacks)) {
      turn(more + "px", "start");
      if (low() > 1) turn(); else mine.push({ cancel: turn });
    }
    if (hangs) return low() > 1 && shift("translate", `0 ${-low()}px`);
    for (const [k, key = k] of [["top"], ["bottom"], ["height"], ["min-height", "minHeight"], ["max-height", "maxHeight"]]) {
      const is = e.getAnimations().map(a => a.effect.getKeyframes().at(-1)?.[key]).find(Boolean) || String(css.get(k));      // where a transition ends
      let share = k === "bottom" && is !== "auto" ? 1 : 0;
      const px = is.replace(/(-?[\d.]+)%/g, (_, n) => (share -= n / 100, n * H / 100 + "px"));
      if (/height/.test(k)) px !== is && shift(key, px, "replace"); else if (share) shift(k, share * more + "px");
    }
  };
  for (const k of ["showPopover", "togglePopover"]) call(HTMLElement.prototype, k, (m, e, a) => { const r = m.apply(e, a); lay(e); return r; });
  add.call(window, "scroll", moor, true);
  add.call(window, "click", e => { pressed = e.composedPath().find(opens); }, true);
  add.call(window, "beforetoggle", e => {
    const p = e.target, s = getComputedStyle(p), by = pressed && opens(pressed) === p && pressed;
    if (e.newState !== "open" || !p.popover) return;
    requestAnimationFrame(() => lay(p));        // a button opens it by itself
    lift(p);
    if (s.positionAnchor) for (const x of doc.querySelectorAll("body *")) {
      const names = getComputedStyle(x).anchorName, i = anchors.get(x) || doc.createElement("pphtml-i");
      if (names === "none" && x !== by) continue;
      i.own ||= "--pphtml" + anchors.size;
      i.names = i.own + (names === "none" ? "" : "," + names);
      anchors.set(x, i);
      root.append(i);
      if (x === by && (/^(auto|--pphtml.*)$/.test(s.positionAnchor) || s.positionArea !== "none" && s.positionAnchor === "normal")) p.style.positionAnchor = i.own;
    }
    moor();
  }, true);
  // A dialog opens in the canvas instead, where everything is as in a browser: with an element after it for its ::backdrop; the
  // rules of the page for :modal and ::backdrop are copied for the two. A click beside it goes to the dialog, Esc closes it. While
  // it is open nothing that it stands in lies under something else, or holds it by a transform that moves nothing. Only if it is
  // held all the same, by another transform or an entrance, it goes on top.
  const open = new Map(), kind = /::?backdrop\b|:modal\b/i, UNDER = "data-pphtml-under";
  const twin = text => (text.match(/(?:[^,([]|\((?:[^()]|\([^()]*\))*\)|\[[^\]]*\])+/g) || []).filter(s => kind.test(s))
    .map(s => s.trim().replace(/(^|[\s>+~(,])(::?backdrop\b)/gi, "$1*$2").replace(/:modal\b/gi, "[data-pphtml-modal]").replace(/::?backdrop\b/gi, "+[data-pphtml-backdrop]")).join();
  const copy = list => {
    for (let i = 0; i < list.length; i++) try {
      const r = list[i];
      if (r.styleSheet || r.cssRules && !r.selectorText) copy((r.styleSheet || r).cssRules);
      else if (!r.__pphtml && kind.test(r.selectorText)) {
        r.__pphtml = true;
        (r.parentRule || r.parentStyleSheet).insertRule(`${twin(r.selectorText)}{${r.style.cssText}}`, i + 1);
        i++;
      }
    } catch {}
  };
  const close = d => { free(d); d.removeAttribute("data-pphtml-modal"); if (open.has(d)) open.get(d).forEach(e => e.nodeName === "PPHTML-BACKDROP" ? e.remove() : e.removeAttribute(UNDER)); open.delete(d); setTimeout(watch); };
  const closing = new MutationObserver(news => news.forEach(({ target }) => target.open || close(target)));
  const forward = e => {
    const d = e.currentTarget.__pphtmlDialog, how = {};
    if (!e.isTrusted) return;
    e.stopPropagation();
    if (!d.open || !d.isConnected) return close(d);
    for (const k in e) how[k] = e[k];
    if (!d.dispatchEvent(new e.constructor(e.type, how))) e.preventDefault();
  };
  call(HTMLDialogElement.prototype, "showModal", (m, d) => {
    if (!d.isConnected || d.open && !open.has(d)) return m.call(d);
    if (d.open) return;
    close(d);
    const above = () => { lift(d); m.call(d); lay(d); };
    if (doc.querySelector("dialog:modal")) return above();
    const r = d.getRootNode(), under = [];
    if (r !== doc && !r.__pphtml) { r.__pphtml = new CSSStyleSheet(); r.__pphtml.replaceSync(stage().textContent); r.adoptedStyleSheets = [...r.adoptedStyleSheets, r.__pphtml]; }
    for (const s of [...doc.styleSheets, ...r === doc ? [] : [...r.styleSheets, ...r.adoptedStyleSheets]]) if (s !== r.__pphtml) try { copy(s.cssRules); } catch {}
    for (let e = d.parentNode; e && e !== doc.body && e !== doc; e = e.host || e.parentNode) if (e.nodeType === 1) {
      const s = getComputedStyle(e), still = s.transform === "matrix(1, 0, 0, 1, 0, 0)" || /transform/.test(s.willChange);
      if (still || s.zIndex !== "auto" || s.opacity < 1 || s.isolation === "isolate" || s.transform !== "none" || s.filter !== "none") { e.setAttribute(UNDER, (s.position === "static" ? "rel" : "") + (still ? " still" : "")); under.push(e); }
    }
    const back = Object.assign(doc.createElement("pphtml-backdrop"), { __pphtmlDialog: d });
    back.setAttribute("data-pphtml-backdrop", "");
    for (const type of ["pointerdown", "pointerup", "mousedown", "mouseup", "click", "dblclick", "auxclick", "contextmenu"]) back.addEventListener(type, forward);
    d.after(back);
    open.set(d, [back, ...under]);
    const b = back.getBoundingClientRect();
    if (Math.abs(b.left) + Math.abs(b.top) + Math.abs(b.width - W) + Math.abs(b.height - H) > 2) { close(d); return above(); }
    d.setAttribute("data-pphtml-modal", "");
    closing.observe(d, { attributeFilter: ["open"] });
    d.show();
  });
  // <button command="show-modal" commandfor="...">: the browser would open it by itself
  addEventListener("command", e => { if (e.command === "show-modal" && e.target instanceof HTMLDialogElement) { e.preventDefault(); e.target.showModal(); } }, true);
  window.__pphtmlEsc = () => {              // keys.js
    const d = [...open.keys()].filter(d => d.open && d.isConnected).pop() || [...doc.querySelectorAll("dialog:modal")].pop();
    if (d && d.dispatchEvent(new Event("cancel", { cancelable: true }))) d.close();
    return d;
  };

  // ---- HTML in a drawing, <foreignObject>: a slide of Marp, the legend of ApexCharts 3. What gets a layer of its own there, by a place, an
  // opacity, a movement, is painted by WebKit without the scales of the drawing and of PowerPoint: it gets them as a scale of its own.
  const framed = new Map(), frames = doc.getElementsByTagName("foreignObject");
  let lost = false, rest = 0;
  const LAYER = ["position", "opacity", "transform", "filter", "backdropFilter", "webkitBackdropFilter", "clipPath", "maskImage", "perspective", "mixBlendMode", "isolation", "willChange", "overflowX", "overflowY"];
  const layers = e => {                    // null: it cannot be moved by itself (in a line, or moved already), so what holds it is
    const s = getComputedStyle(e), own = !framed.has(e) && [s.translate, s.rotate, s.scale].some(v => v && v !== "none");
    if (s.display === "none") return [];
    const all = own || LAYER.some(k => !/^(static|1|none|auto|normal|visible|hidden|clip|)$/.test(s[k] ?? "")) || /auto/.test(s.overflowX + s.overflowY) ? [null] : e instanceof SVGElement ? [] : [...e.children].map(layers);
    return !all.includes(null) ? all.flat() : own || /^(inline|contents)$/.test(s.display) ? null : [e];
  };
  window.__pphtmlFrames = soon => {        // soon: when there is time, 1 for new elements, 2 with a frame of the page
    const began = Date.now();
    if (!frames.length || soon && began < rest || soon > 1 && !framed.size) return;
    const now = lost ? [...frames].flatMap(f => [...f.children].flatMap(e => layers(e) || [])) : [], n = v => parseFloat(v) || 0;
    const set = (e, to) => {
      const was = e.style.transition;
      e.style.setProperty("transition", "none", "important");
      Object.assign(e.style, to);
      getComputedStyle(e).scale;
      e.style.transition = was;
    };
    for (const e of framed.keys()) if (!now.includes(e)) { framed.delete(e); set(e, { translate: "", rotate: "", scale: "" }); }
    for (const e of now) {
      const f = e.closest("foreignObject"), svg = outer(f), s = getComputedStyle(e), o = getComputedStyle(svg), base = svg.getScreenCTM(), out = /absolute|fixed/.test(s.position);
      if (!e.getClientRects().length || !base || !(base.a * base.d - base.b * base.c)) continue;
      if (out && o.position === "static") svg.style.position = "relative";                  // or it counts from what is further out
      let x = 0, y = 0, z = Z;
      for (let p = svg; p; p = p.parentElement) z *= n(getComputedStyle(p).zoom) || 1;
      for (let p = e; p && p !== f; p = p.offsetParent) { x += p.offsetLeft + (p !== e && p.clientLeft); y += p.offsetTop + (p !== e && p.clientTop); }
      const m = svg.getCTM().multiply(base.inverse()).multiply(f.getScreenCTM()), [left, top] = [f.x, f.y].map(v => v.baseVal.value), [px, py] = [left + x, top + y], [ox, oy] = s.transformOrigin.split(" ").map(n);
      // where its corner is to be, and where it is
      const tx = z * (m.a * px + m.c * py + m.e + n(o.borderLeftWidth) + n(o.paddingLeft)) - (out ? x : (flat ? Math.round(left) : left) + x), ty = z * (m.b * px + m.d * py + m.f + n(o.borderTopWidth) + n(o.paddingTop)) - (out ? y : (flat ? Math.round(top) : top) + y);
      const kx = z * Math.hypot(m.a, m.b), ky = z * z * (m.a * m.d - m.b * m.c) / kx, to = {
        translate: `${tx + z * (m.a * ox + m.c * oy) - ox}px ${ty + z * (m.b * ox + m.d * oy) - oy}px`, rotate: Math.atan2(m.b, m.a) + "rad", scale: `${kx} ${ky}` }, key = Object.values(to).join();
      if (framed.get(e)?.key !== key || !e.style.scale) set(e, to);
      framed.set(e, { key, px, py, tx, ty, kx, ky });
    }
    rest = 6 * Date.now() - 5 * began;
  };
  // the place of what is in one of them, as it would be without that
  const unframed = (r, x) => {
    const at = framed.size && within(x), e = at && [...framed.keys()].find(e => e.contains(at));
    if (!e) return r;
    const { px, py, tx, ty, kx, ky } = framed.get(e), m = e.closest("foreignObject").getScreenCTM(), left = m.a * px + m.c * py + m.e, top = m.b * px + m.d * py + m.f;
    return new DOMRect(left + (r.x - left - m.a * tx - m.c * ty) / kx, top + (r.y - top - m.b * tx - m.d * ty) / ky, r.width / kx, r.height / ky);
  };

  // PowerPoint's own zoom of the block, by which it is as large as its place on the screen: a box is wide by whole 1/64 of a pixel after it.
  // Up to now it counts twice in what CSS says in pixels inside a drawing (V): what is in an <svg> gets that much less zoom (block.py).
  const zoom = () => {
    const i = root.appendChild(doc.createElement("pphtml-i")), is = (width, more = "") => { i.style.cssText = `all:unset;position:fixed;font-size:16px;width:${width}px;${more}`; return parseFloat(getComputedStyle(i).width); };
    const one = is(1), step = Math.min(...[.004, .008, .016, .032].map(v => is(v)).filter(Boolean));
    Z = !window.chrome?.webview && Math.round(Math.round(one / step) / one / 64 * 1e4) / 1e4 || 1;
    i.innerHTML = '<svg><g style="zoom:1!important;transform:translate(1em)"/></svg>';
    const m = i.firstChild.firstChild.getCTM();
    V = !m || Math.abs(m.e - 16) < .1 ? 1 : Z;
    is(20, "zoom:.5");
    flat = i.getBoundingClientRect().width > 15;
    is(40, "left:0;top:0;height:40px;z-index:2147483647");
    i.innerHTML = '<svg width="40" height="40" viewBox="0 0 1 1" style="all:unset;display:block;width:40px;height:40px"><foreignObject width="1" height="1"><pphtml-i style="display:block;position:relative;width:1px;height:1px"/></foreignObject></svg>';
    const at = i.getBoundingClientRect(), hit = doc.elementFromPoint(at.x + 30, at.y + 30);
    lost = hit ? hit.nodeName !== "PPHTML-I" : /Apple/.test(navigator.vendor);
    i.remove();
  };
  // WebKit lets everything with a transition grow from PowerPoint's old zoom to its new one: from 640px to 640px. That is over at once, as is what the
  // change itself sets going, and what follows in the parts inside. And what moves goes on in pixels of the old zoom: they are said again.
  const calm = change => {
    const was = new Set();
    for (const a of change ? doc.getAnimations() : []) {
      const keys = a.transitionProperty && a.effect.getKeyframes(), [from, to] = keys || [];
      if (keys && Object.keys(from).every(k => /offset|easing/i.test(k) || from[k] === to[k])) continue;
      was.add(a);
      if (keys) a.effect.setKeyframes(keys);
    }
    change?.();
    for (let n = 99, list; n-- && (list = doc.getAnimations().filter(a => a.transitionProperty && !was.has(a)))[0];) list.forEach(a => a.cancel());
  };
  // ---- The scale (block-shim.js). PowerPoint for Mac reports a window taller than what is seen of it (967 x 742 for 1024 x 576 on
  // the screen): the width decides, unless the window is too low for the page. !important, because a rule of the page may be; and
  // again when a script has written the style of <html> anew. PowerPoint's own style, which makes <html> and <body> as small as
  // what is in them, goes.
  const fit = resized => {
    const w = width(), h = height(), size = w + " " + h;
    for (const s of doc.querySelectorAll("style")) if (!s.disabled && s.textContent.includes(".parent-iframe-html-style")) s.disabled = s.__pphtml = true;
    if (resized || size !== windowSize) zoom();
    [X, Y, S] = __pphtmlPlace(W, H, Z);
    if (w && h && h < H * S - 1) [X, S] = [X + (W * S - W * h / H) / 2, h / H];
    // a page that is written from right to left begins at the right edge of the window, which is less wide than the page
    const back = [root, doc.body].some(e => e && /rtl|-rl/.test(getComputedStyle(e).direction + getComputedStyle(e).writingMode));
    const transform = `translate(${X}px,${Y}px) scale(${S})`, margin = `0 ${back ? w - W : 0}px 0 0`;
    if (transform === last && margin === gap && size === windowSize && +style.getPropertyValue("--pphtml-v") === V && style.getPropertyPriority("transform")) return;
    [last, gap, windowSize] = [transform, margin, size];
    const rules = { width: W + "px", height: H + "px", "min-width": "0", "max-width": "none", "min-height": "0", "max-height": "none", margin, "box-sizing": "border-box", overflow: "hidden", "transform-origin": "0 0", transform, "--pphtml-s": S, "--pphtml-v": V, "--pphtml-i": flat ? V : 1 };
    calm(() => { for (const k in rules) style.setProperty(k, rules[k], "important"); });
    doc.querySelectorAll(TOP).forEach(lay);
    __pphtmlFrames();
    window.__ihGo?.stay();
  };
  fit();
  // the styles of the page count now, before its scripts run: without a change, what glides from PowerPoint's own styles to those
  window.__pphtmlCalm = () => { fit(); calm(); };
  addEventListener("resize", fit, true);
  if (window.visualViewport) visualViewport.addEventListener("resize", fit);
  // PowerPoint keeps the page of every slide that has been shown: there this rests.
  const check = seen => { if (doc.hidden) return; fit(seen); watch(); moor(); __pphtmlGround(); __pphtmlFrames(); for (const d of [...open.keys()]) if (!d.open || !d.isConnected) close(d); };
  setInterval(check, 500);
  addEventListener("visibilitychange", check, true);
})(__SIZE__,__OWN__);
