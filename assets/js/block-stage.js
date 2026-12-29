/* The canvas of a page in a content block: the page is laid out for W x H pixels and scaled to the block. Measured in PowerPoint
   for Mac 16.115 (references/mac-powerpoint.md). No iframe: PowerPoint replaces a block that adds one. */
((W, H, A) => {
  const { screen, Event, Map, Set } = window, doc = document, root = doc.documentElement, style = root.style, EP = Element.prototype, SCROLL = "data-pphtml-scroll", quirks = () => doc.compatMode === "BackCompat";
  let S = 1, X = 0, Y = 0, last = "", sheet;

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
    seen(["movementX", "movementY"], v => v / S);
  }
  const plain = () => S === 1 && !X, even = v => Math.round(v / S * 1e4) / 1e4;         // 1280, not 1280.00000002: scripts round up
  const box = r => plain() || !(r.left || r.top || r.width || r.height) ? r : new DOMRect(even(r.left - X), even(r.top - Y), even(r.width), even(r.height));
  const page = e => e === root || e === doc.body;
  for (const P of [EP, Range.prototype]) {
    call(P, "getBoundingClientRect", (m, e, a) => { const r = box(m.apply(e, a)), b = doc.body; return page(e) && on() ? new DOMRect(r.left - b.scrollLeft, r.top - b.scrollTop, r.width, b.scrollHeight) : r; });
    call(P, "getClientRects", (m, e, a) => { const list = m.apply(e, a); return plain() ? list : Object.assign(Array.from(list, r => box(r)), { item(i) { return this[i] || null; } }); });
  }
  const dialog = e => e && e.__pphtmlDialog || e;           // what stands for the backdrop of a dialog (below) answers as the dialog
  for (const name of ["elementFromPoint", "elementsFromPoint", "caretRangeFromPoint", "caretPositionFromPoint"])
    call(Document.prototype, name, (m, d, [x, y, ...more]) => { const r = m.call(d, x * S + X, y * S + Y, ...more); return Array.isArray(r) ? [...new Set(r.map(dialog))] : dialog(r); });
  call(SVGGraphicsElement.prototype, "getScreenCTM", (m, e, a) => { const r = m.apply(e, a); return r && !plain() ? Object.assign(r, { a: r.a / S, b: r.b / S, c: r.c / S, d: r.d / S, e: (r.e - X) / S, f: (r.f - Y) / S }) : r; });
  // <html> says how large the window is, <body> how large the page: PowerPoint's document has it the other way round
  const tall = Object.getOwnPropertyDescriptor(HTMLElement.prototype, "offsetHeight").get;
  get(HTMLElement.prototype, "offsetHeight", (v, e) => e === root ? e.scrollHeight : e === doc.body && on() ? e.scrollHeight : v);
  get(EP, "clientWidth", (v, e) => e === root ? W : e === doc.body && quirks() ? e.offsetWidth : v);
  get(EP, "clientHeight", (v, e) => e === root ? H : e === doc.body && quirks() ? e.offsetHeight : v);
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
  let timed = false;            // an animation goes with the scroll of the document: <body> scrolls from the start (below)
  const written = text => typeof text !== "string" || !/\d[sld]?v[whibm]|@media|-timeline/i.test(text) ? text
    : text.replace(/\/\*[^]*?\*\/|(?:url\(\s*)?(?:"[^"\\]*(?:\\[^][^"\\]*)*"|'[^'\\]*(?:\\[^][^'\\]*)*')|url\([^)]*\)|(?<![\w.#-]|\\.)(-?(?:\d+\.?\d*|\.\d+))[sld]?v([whib]|min|max)\b|@media[^{;]*|animation-timeline\b|\bscroll\([^()]*\broot\b[^()]*\)/gi,
      (all, n, of) => of ? +(n * unit[of.toLowerCase()] / 100).toFixed(4) + "px" : /^@/.test(all) ? asked(all) : /^s/i.test(all) ? /\b(x|inline)\b/i.test(all) ? "--pphtml-x" : "--pphtml-y" : /^a/i.test(all) ? (timed = true, all) : all);
  for (const name of ["ScrollTimeline", "ViewTimeline"]) { const T = window[name]; if (T) window[name] = class extends T { constructor(o = {}) { super(name[0] === "S" && (!o.source || o.source === root) ? { ...o, source: doc.body } : o); timed = true; } }; }
  window.__pphtmlWritten = e => {
    const css = /^style$/i.test(e.nodeName) && e.textContent, change = (name, f) => { const was = e.getAttribute(name), now = was && f(was); if (now !== was) if (name === "style") e.style.cssText = now; else e.setAttribute(name, now); };
    if (css && css !== e.__pphtmlSaid) { e.__pphtmlSaid = written(css); if (css !== e.__pphtmlSaid) e.textContent = e.__pphtmlSaid; }
    change("style", written);
    change("media", asked);
    if (e instanceof SVGSVGElement) for (const name of ["width", "height"]) change(name, written);
  };
  call(window, "matchMedia", (m, _, [query]) => m.call(window, asked(query)));
  for (const name of ["insertRule", "replace", "replaceSync"]) call(CSSStyleSheet.prototype, name, (m, s, [text, ...more]) => m.call(s, written(text), ...more));
  const rules = CSSStyleDeclaration.prototype, whole = Object.getOwnPropertyDescriptor(rules, "cssText");
  call(rules, "setProperty", (m, s, [name, v, ...more]) => m.call(s, name, written(v), ...more));
  Object.defineProperty(rules, "cssText", { ...whole, set(v) { whole.set.call(this, written(v)); } });
  for (const name in style) if (typeof style[name] === "string" && !/^\d|^cssText$/.test(name)) {
    const css = name === "cssFloat" ? "float" : name.replace(/^webkit(?=[A-Z])|[A-Z]/g, c => "-" + c.toLowerCase());
    Object.defineProperty(Object.getPrototypeOf(style), name, { configurable: true, enumerable: true, get() { return this.getPropertyValue(css); }, set(v) { this.setProperty(css, v); } });
  }
  // the style sheets of the page are the first ones
  get(Document.prototype, "styleSheets", v => Object.assign([...v].filter(s => s.ownerNode !== stage() && !(s.ownerNode && s.ownerNode.__pphtml)), { item(i) { return this[i] || null; } }));

  // ---- A page that scrolls its document. The scale of <html> holds what is position:fixed, so a scrolled window would carry it
  // away. As soon as the page scrolls (a script, the wheel, a link), <body> scrolls instead, inside the canvas, and all that
  // tells or changes the place of the document goes to <body>. A page that never scrolls is left as it is.
  let want = "", classes = "", seen = false, tried = 0, fixedAt = 0, hash = location.hash, goal = null, goneAt = 0, ground = "";
  const high = Object.getOwnPropertyDescriptor(EP, "scrollHeight").get, wide = Object.getOwnPropertyDescriptor(EP, "scrollWidth").get;
  const stage = () => sheet = sheet || [...doc.querySelectorAll("style")].find(s => s.textContent.startsWith("/* ppt-html fit stage */"));
  // what the page itself says: for a moment without the rules of the stage
  const bare = (names, read) => {
    const mine = names.filter(k => style.getPropertyPriority(k)).map(k => [k, k === "transform" ? last : style.getPropertyValue(k)]), b = doc.body, x = b.scrollLeft, y = b.scrollTop;     // which rounds
    stage().disabled = true;
    mine.forEach(([k]) => style.removeProperty(k));
    const said = read();
    mine.forEach(([k, v]) => style.setProperty(k, v, "important"));
    stage().disabled = false;
    if (on() && (b.scrollTop !== y || b.scrollLeft !== x)) b.scrollTo({ left: x, top: y, behavior: "instant" });
    return said;
  };
  // which ways a reader could scroll the document in a browser: " x", " y"
  const wish = () => !doc.body || !stage() ? "" : bare(["overflow", "transform"], () => {
    const free = /auto|scroll|visible/, a = getComputedStyle(root), o = a.overflowX === "visible" && a.overflowY === "visible" ? getComputedStyle(doc.body) : a;
    return (free.test(o.overflowX) && wide.call(root) > W + 1 ? " x" : "") + (free.test(o.overflowY) && (high.call(root) > (quirks() ? H : Math.max(H, height())) + 1 || high.call(doc.body) > Math.max(H, height()) + 1) ? " y" : "");
  });
  // has <html> no height of its own? Then a height of <body> in % is none (block-shim.js)
  window.__pphtmlAuto = () => !!(stage() && root.computedStyleMap) && bare(["height"], () => String(root.computedStyleMap().get("height"))) === "auto";
  // can the document still be scrolled that way (1 down, -1 up)? (keys.js)
  window.__pphtmlRoom = way => { const b = doc.body; return !!b && /y/.test(on() ? want : wish()) && (way < 0 ? on() && b.scrollTop > 2 : !on() || b.scrollTop + port("Height") < b.scrollHeight - 2); };
  const port = side => side === "Width" ? doc.body.offsetWidth : tall.call(doc.body);
  const relay = e => { if (e.target === doc.body) doc.dispatchEvent(new Event(e.type, { bubbles: true })); };
  const home = () => jump.call(window, { left: 0, top: 0, behavior: "instant" });
  const enter = () => {
    const b = doc.body, first = !on(), x = first && scrolledX(), y = first && scrolledY();
    let more = (/( rel| col)+$/.exec(root.getAttribute(SCROLL)) || [""])[0], after;
    if (!b) return false;
    if (x || y) home();
    if (first) {
      want = wish();
      [more, after] = still(b);
      for (const type of ["scroll", "scrollend"]) b.addEventListener(type, relay);
    }
    root.setAttribute(SCROLL, "on" + want + more);
    if (after) after();
    if (x || y) { b.scrollLeft = x / S; b.scrollTop = y / S; }
    return true;
  };
  // A box that scrolls lays out what is in it by other rules than <body> did. So that nothing moves: its margins become padding
  // (borders, where parts stand at places in it), and what is above and beside it scrolls too, but not where it is a sheet of its
  // own on the ground of <html>; what was centred in it begins at the top, and a part that is taller than the window stays so.
  const still = b => {
    const css = getComputedStyle, s = css(b), n = v => parseFloat(v) || 0, set = (e, name, v) => e.style.setProperty(name, v, "important"), r = b.getBoundingClientRect();
    const blank = e => { const c = css(e); return c.backgroundImage === "none" && /^transparent$|, 0\)$/.test(c.backgroundColor); }, flows = [...b.children].filter(e => e.offsetHeight && !/absolute|fixed/.test(css(e).position));
    const loose = s.position === "static", whole = (blank(root) || blank(b)) && !n(s.borderTopWidth) && !n(s.borderLeftWidth) && s.boxShadow === "none", [top, bottom] = [n(s.marginTop), n(s.marginBottom)];
    const flex = /flex/.test(s.display) && s.flexDirection, at = flows[0] && flows[0].getBoundingClientRect().top, side = loose ? "padding" : "border";
    const rows = /^row/.test(flex) && flows.some(e => e.offsetHeight > H) ? flows.map(e => [e, css(e).height, e.getBoundingClientRect().top - r.top - n(s.paddingTop)]) : [];
    for (const [e, height, from] of rows) for (const [name, v] of [["align-self", "flex-start"], ["min-height", height], ["margin-top", from + "px"]]) set(e, name, v);
    if (flex) { if (!rows.length && /^col/.test(flex)) set(b, "justify-content", flex === "column" ? "flex-start" : "flex-end"); } else if (/grid/.test(s.display)) set(b, "align-content", "start");
    if (Math.abs(r.left) + Math.abs(W - r.right) > .1 || loose && (top || bottom)) {
      const wide = whole ? [r.left, W - r.right].map((v, i) => [["left", "right"][i], v]) : [];
      for (const [name, v] of wide) set(b, side + "-" + name, loose ? v + n(s["padding-" + name]) + "px" : v + "px solid transparent");
      for (const [name, v] of [["max-width", "none"], ["min-width", "0"], ["width", whole ? W + "px" : r.width + "px"], ["margin-left", whole ? 0 : r.left + "px"], ["margin-right", 0]]) set(b, name, v);
      if (whole && loose) { set(b, "margin-top", 0); set(b, "margin-bottom", 0); set(b, "padding-top", r.top + n(s.paddingTop) + "px"); set(b, "padding-bottom", bottom + n(s.paddingBottom) + "px"); }
    }
    style.setProperty("--pphtml-mv", (whole && loose ? 0 : top + bottom) + "px");
    return [(loose && (whole || !top && !r.left) ? " rel" : "") + (/^col/.test(flex) ? " col" : ""), () => {
      const e = flows[0], left = e ? n(s.paddingTop) - e.getBoundingClientRect().top + at : n(s.paddingTop);        // margins that went through <body> are inside now
      if (Math.abs(left - n(s.paddingTop)) > .5) set(b, "padding-top", Math.max(0, left) + "px");
      if (left < -.5) set(e, "margin-top", n(css(e).marginTop) + left + "px");
    }];
  };
  // The ground of a page that scrolls is as high as the page and goes with it, if it is a picture: the boxes behind <body> that
  // show it (block-shim.js) are only as large as the window.
  window.__pphtmlGround = () => {
    const b = doc.body, now = () => [timed, on(), high.call(root), high.call(b), tall.call(b)].join();
    if (!b || ground === now()) return;           // to ask the page (wish) lays it out twice
    if ((timed || getComputedStyle(root).scrollSnapType !== "none") && !on() && wish()) enter();
    const boxes = b.shadowRoot ? [...b.shadowRoot.querySelectorAll("i")] : [], s = boxes[0] && getComputedStyle(boxes[boxes.length - 1]);
    const size = v => boxes.forEach(box => { const by = parseFloat(box.style.top); for (const [name, value] of [["position", "absolute"], ["bottom", "auto"], ["height", v - 2 * by + "px"]]) box.style.setProperty(name, value, "important"); });
    if (s && s.backgroundImage !== "none" && !/fixed/.test(s.backgroundAttachment) && /y/.test(on() ? want : wish())) { size(6); size(Math.max(H, on() ? b.scrollHeight : high.call(root))); }
    ground = now();
  };
  // A class of <html> or <body> can change what scrolls, and a style of <body>. Only one that says so in a rule counts: to ask the
  // page (bare) ends a smooth scroll. Not at once: keys.js holds the page for a moment.
  const locks = new Map(), lock = name => {
    const rule = new RegExp("\\." + name.replace(/[^\w-]/g, "\\\\?\\$&") + "(?![\\w-])[^{}]*\\{[^}]*overflow");
    if (!locks.has(name)) locks.set(name, [...doc.querySelectorAll("style")].some(s => rule.test(s.textContent)));
    return locks.get(name);
  };
  const watcher = new MutationObserver(() => setTimeout(watch));
  const watch = () => {
    const b = doc.body, now = [root, b].map(e => e && [...e.classList].filter(lock)) + "|" + (b && b.style.overflow + b.style.overflowY);
    if (b && !seen) { seen = true; watcher.observe(b, { attributeFilter: ["class", "style"] }); }
    if (now === classes) return;
    classes = now;
    if (on() && want !== (want = wish())) enter();
  };
  watcher.observe(root, { attributeFilter: ["class"] });
  setTimeout(watch);
  // The wheel: the browser scrolls <body> by itself, but not over something fixed, and not in the turn that <body> began to scroll with.
  // Unless the page takes it or a box there scrolls, it scrolls <body> here: a notch glides, several add up to one glide; the
  // small steps of a trackpad follow the finger.
  const inner = (e, dx, dy) => {
    for (const free = /auto|scroll/; e && e !== doc.body && e !== root; e = e.parentNode || e.host) {
      if (e.nodeType !== 1) continue;
      const s = getComputedStyle(e);
      if (dy && free.test(s.overflowY) && (dy > 0 ? e.scrollTop + e.clientHeight < e.scrollHeight - 1 : e.scrollTop > 0)) return true;
      if (dx && free.test(s.overflowX) && (dx > 0 ? e.scrollLeft + e.clientWidth < e.scrollWidth - 1 : e.scrollLeft > 0)) return true;
    }
    return false;
  };
  let ours = 0;
  const wheel = e => {
    const b = doc.body, now = Date.now(), unit = [1, 16, H][e.deltaMode];
    if (!b || e.defaultPrevented || e.ctrlKey) return;
    if (!on()) {
      if (now - tried < 1000) return;
      tried = now;
      if (!wish()) return;
      enter();
      ours = now;
    }
    if (now - ours > 200 && e.target !== root && !fixed(e.target)) return;
    const dx = /x/.test(want) ? e.deltaX * unit : 0, dy = /y/.test(want) ? e.deltaY * unit : 0, within = (v, most) => Math.max(0, Math.min(most, v));
    if (!dx && !dy || inner(e.composedPath()[0], dx, dy)) return;
    e.preventDefault();
    ours = now;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 50) { goal = null; b.scrollBy({ left: dx, top: dy, behavior: "instant" }); return; }
    if (!goal || now - goneAt > 450) goal = { left: b.scrollLeft, top: b.scrollTop };
    goneAt = now;
    goal = { left: within(goal.left + dx, b.scrollWidth - port("Width")), top: within(goal.top + dy, b.scrollHeight - port("Height")) };
    b.scrollTo({ ...goal, behavior: "smooth" });
  };
  const add = window.addEventListener, listen = () => add.call(window, "wheel", wheel, { passive: false });
  listen();
  window.addEventListener = function (type, f) {            // ours comes after those of the page, also after later ones
    add.apply(window, arguments);
    if (type === "wheel" && f !== wheel) { window.removeEventListener("wheel", wheel); listen(); }
  };
  const far = (x, y) => x && typeof x === "object" ? !!(+x.top || +x.left) : !!(+x || +y);
  const pass = (o, name, is) => call(o, name, (m, e, a) => doc.body && is(e) && (on() || far(...a) && enter()) ? doc.body[name](...a) : m.apply(e, a));
  for (const name of ["scrollTo", "scroll"]) {
    pass(window, name, () => true);
    pass(EP, name, e => e === root || e === doc.body && quirks() && !on());
  }
  // WebKit moves by less than it is told where PowerPoint zooms the block (595 px for 630): from place to place instead
  for (const [o, x, y, go] of [[window, "scrollX", "scrollY", scrollTo], [EP, "scrollLeft", "scrollTop", EP.scrollTo]])
    call(o, "scrollBy", (_, e, [a, b]) => { const by = a && typeof a === "object" ? a : { left: a, top: b }; go.call(e, { left: e[x] + (+by.left || 0), top: e[y] + (+by.top || 0), behavior: by.behavior }); });
  for (const [name, of] of [["scrollX", "scrollLeft"], ["pageXOffset", "scrollLeft"], ["scrollY", "scrollTop"], ["pageYOffset", "scrollTop"]]) { const was = real(name); give(name, () => doc.body && on() ? doc.body[of] : was() / S); }
  for (const name of ["scrollTop", "scrollLeft"]) {
    const p = Object.getOwnPropertyDescriptor(EP, name), b = e => doc.body && e === root && on() ? doc.body : e;
    Object.defineProperty(EP, name, { ...p, get() { return p.get.call(b(this)); }, set(v) { if (doc.body && !on() && +v && (this === root || this === doc.body && quirks())) enter(); p.set.call(b(this), v); } });
  }
  // An element out of the canvas that only the document can bring in: <body> scrolls. For one in a fixed box it does not.
  const fixed = e => { for (; e && e.nodeType === 1 && e !== doc.body; e = e.parentNode) if (getComputedStyle(e).position === "fixed") return true; return false; };
  const needs = e => {
    const r = e.getBoundingClientRect();
    if (r.top >= -1 && r.bottom <= H + 1 && r.left >= -1 && r.right <= W + 1 || fixed(e)) return false;
    for (let p = e.parentNode; p && p.nodeType === 1 && p !== doc.body; p = p.parentNode) { const s = getComputedStyle(p); if (s.overflowX !== "visible" || s.overflowY !== "visible") return false; }
    return true;
  };
  call(EP, "scrollIntoView", (m, e, a) => { if (fixed(e)) fixedAt = Date.now(); else if (!on() && doc.body && needs(e)) enter(); return m.apply(e, a); });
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
    if (!b || !top && !(e === b && quirks() && !on())) return v;
    if (on() || top && quirks()) return Math.max(canvas, on() ? b[name] : v);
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

  // ---- <dialog>.showModal(). What a browser puts on top of everything is drawn outside the scale of <html>, in another size.
  // So the dialog opens in the canvas, with an element after it for its ::backdrop; the rules of the page for :modal and
  // ::backdrop are copied for the two. A click beside it goes to the dialog, Esc closes it, as in a browser.
  const open = new Map(), kind = /::?backdrop\b|:modal\b/i;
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
  const close = d => { d.removeAttribute("data-pphtml-modal"); if (open.has(d)) open.get(d).remove(); open.delete(d); };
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
    for (const s of doc.styleSheets) try { copy(s.cssRules); } catch {}
    d.setAttribute("data-pphtml-modal", "");
    const back = Object.assign(doc.createElement("pphtml-backdrop"), { __pphtmlDialog: d });
    back.setAttribute("data-pphtml-backdrop", "");
    for (const type of ["pointerdown", "pointerup", "mousedown", "mouseup", "click", "dblclick", "auxclick", "contextmenu"]) back.addEventListener(type, forward);
    d.after(back);
    open.set(d, back);
    closing.observe(d, { attributeFilter: ["open"] });
    d.show();
  });
  window.__pphtmlEsc = () => {              // keys.js
    const d = [...open.keys()].filter(d => d.open && d.isConnected).pop();
    if (d && d.dispatchEvent(new Event("cancel", { cancelable: true }))) d.close();
    return d;
  };

  // ---- The scale (block-shim.js). PowerPoint for Mac reports a window taller than what is seen of it (967 x 742 for 1024 x 576 on
  // the screen): the width decides, unless the window is too low for the page. !important, because a rule of the page may be; and
  // again when a script has written the style of <html> anew. PowerPoint's own style, which makes <html> and <body> as small as
  // what is in them, goes.
  const fit = () => {
    const h = height();
    for (const s of doc.querySelectorAll("style")) if (!s.disabled && s.textContent.includes(".parent-iframe-html-style")) s.disabled = s.__pphtml = true;
    if (!width()) return;
    [X, Y, S] = __pphtmlPlace(W, H);
    if (h && h < H * S - 1) [X, S] = [X + (W * S - W * h / H) / 2, h / H];
    const transform = `translate(${X}px,${Y}px) scale(${S})`;
    if (transform === last && style.getPropertyPriority("transform")) return;
    last = transform;
    const rules = { width: W + "px", height: H + "px", "min-width": "0", "max-width": "none", "min-height": "0", "max-height": "none", margin: "0", overflow: "hidden", "transform-origin": "0 0", transform };
    for (const k in rules) style.setProperty(k, rules[k], "important");
  };
  fit();
  addEventListener("resize", fit);
  if (window.visualViewport) visualViewport.addEventListener("resize", fit);
  setInterval(() => { fit(); watch(); __pphtmlGround(); for (const d of [...open.keys()]) if (!d.open || !d.isConnected) close(d); }, 500);
})(__SIZE__,__OWN__);
