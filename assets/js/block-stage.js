/* The canvas of a page in a content block: the page is laid out for W x H pixels and scaled to the block. Measured in PowerPoint
   for Mac 16.115 (references/mac-powerpoint.md). No iframe: PowerPoint replaces a block that adds one. */
((W, H, A) => {
  const doc = document, root = doc.documentElement, style = root.style, EP = Element.prototype, SCROLL = "data-pphtml-scroll", quirks = () => doc.compatMode === "BackCompat";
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
  const plain = () => S === 1 && !X, box = r => plain() || !(r.left || r.top || r.width || r.height) ? r : new DOMRect((r.left - X) / S, (r.top - Y) / S, r.width / S, r.height / S);
  for (const P of [EP, Range.prototype]) {
    call(P, "getBoundingClientRect", (m, e, a) => box(m.apply(e, a)));
    call(P, "getClientRects", (m, e, a) => { const list = m.apply(e, a); return plain() ? list : Object.assign(Array.from(list, r => box(r)), { item(i) { return this[i] || null; } }); });
  }
  const dialog = e => e && e.__pphtmlDialog || e;           // what stands for the backdrop of a dialog (below) answers as the dialog
  for (const name of ["elementFromPoint", "elementsFromPoint", "caretRangeFromPoint", "caretPositionFromPoint"])
    call(Document.prototype, name, (m, d, [x, y, ...more]) => { const r = m.call(d, x * S + X, y * S + Y, ...more); return Array.isArray(r) ? [...new Set(r.map(dialog))] : dialog(r); });
  call(SVGGraphicsElement.prototype, "getScreenCTM", (m, e, a) => { const r = m.apply(e, a); return r && !plain() ? Object.assign(r, { a: r.a / S, b: r.b / S, c: r.c / S, d: r.d / S, e: (r.e - X) / S, f: (r.f - Y) / S }) : r; });
  const view = e => e === (quirks() ? doc.body : root);     // the element that says how large the window is
  get(EP, "clientWidth", (v, e) => view(e) && Math.abs(v - width()) < 2 ? W : v);
  get(EP, "clientHeight", (v, e) => view(e) && Math.abs(v - height()) < 2 ? H : v);
  // size tests in a script; those in style sheets are written anew by the builder
  call(window, "matchMedia", (m, _, [query]) => m.call(window, String(query).replace(/\(\s*(?:(min|max)-)?(width|height|aspect-ratio|orientation)\s*:\s*([^()]*?)\s*\)/gi, (all, edge, name, value) => {
    const is = name.toLowerCase(), have = is === "width" ? W : is === "height" ? H : W / H, length = /^(-?[\d.]+)\s*(px|r?em)?$/i.exec(value), [a, b = 1] = value.split("/");
    if (is === "orientation") return edge || !/^(portrait|landscape)$/i.test(value) ? all : /^p/i.test(value) === H >= W ? "(min-width:0px)" : "(min-width:100000px)";
    const want = is === "aspect-ratio" ? parseFloat(a) / parseFloat(b) : length ? length[1] * (/em/i.test(length[2]) ? 16 : 1) : NaN;
    return !isFinite(want) ? all : (/min/i.test(edge) ? have >= want - 1e-9 : /max/i.test(edge) ? have <= want + 1e-9 : Math.abs(have - want) < 1e-9) ? "(min-width:0px)" : "(min-width:100000px)";
  })));

  // ---- A page that scrolls its document. The scale of <html> holds what is position:fixed, so a scrolled window would carry it
  // away. As soon as the page scrolls (a script, the wheel, a link), <body> scrolls instead, inside the canvas, and all that
  // tells or changes the place of the document goes to <body>. A page that never scrolls is left as it is.
  let want = "", classes = "", seen = false, tried = 0, fixedAt = 0, hash = location.hash, goal = null, goneAt = 0;
  const high = Object.getOwnPropertyDescriptor(EP, "scrollHeight").get, wide = Object.getOwnPropertyDescriptor(EP, "scrollWidth").get;
  const stage = () => sheet = sheet || [...doc.querySelectorAll("style")].find(s => s.textContent.startsWith("/* ppt-html fit stage */"));
  // what the page itself says: for a moment without the rules of the stage
  const bare = (names, read) => {
    const mine = names.filter(k => style.getPropertyPriority(k)).map(k => [k, k === "transform" ? last : style.getPropertyValue(k)]);     // which rounds
    stage().disabled = true;
    mine.forEach(([k]) => style.removeProperty(k));
    const said = read();
    mine.forEach(([k, v]) => style.setProperty(k, v, "important"));
    stage().disabled = false;
    return said;
  };
  // which ways a reader could scroll the document in a browser: " x", " y"
  const wish = () => !doc.body || !stage() ? "" : bare(["overflow", "transform"], () => {
    const free = /auto|scroll|visible/, a = getComputedStyle(root), o = a.overflowX === "visible" && a.overflowY === "visible" ? getComputedStyle(doc.body) : a;
    return (free.test(o.overflowX) && wide.call(root) > W + 1 ? " x" : "") + (free.test(o.overflowY) && high.call(root) > (quirks() ? H : Math.max(H, height())) + 1 ? " y" : "");
  });
  // has <html> no height of its own? Then a height of <body> in % is none (block-shim.js)
  window.__pphtmlAuto = () => !!(stage() && root.computedStyleMap) && bare(["height"], () => String(root.computedStyleMap().get("height"))) === "auto";
  // can the document still be scrolled that way (1 down, -1 up)? (keys.js)
  window.__pphtmlRoom = way => { const b = doc.body; return !!b && /y/.test(on() ? want : wish()) && (way < 0 ? on() && b.scrollTop > 2 : !on() || b.scrollTop + port("Height") < b.scrollHeight - 2); };
  const port = side => doc.body[(quirks() ? "offset" : "client") + side];       // in quirks mode clientHeight of <body> is that of the window
  const relay = e => { if (e.target === doc.body) doc.dispatchEvent(new Event(e.type, { bubbles: true })); };
  const home = () => jump.call(window, { left: 0, top: 0, behavior: "instant" });
  const enter = () => {
    const b = doc.body, first = !on(), x = first && scrolledX(), y = first && scrolledY();
    let rel = / rel$/.test(root.getAttribute(SCROLL));
    if (!b) return false;
    if (first) {
      const s = getComputedStyle(b), [top, bottom, left] = [s.marginTop, s.marginBottom, s.marginLeft].map(v => parseFloat(v) || 0);
      want = wish();
      style.setProperty("--pphtml-mv", top + bottom + "px");
      rel = s.position === "static" && !top && !left;       // what stands at a place on the page scrolls with it
      for (const type of ["scroll", "scrollend"]) b.addEventListener(type, relay);
    }
    root.setAttribute(SCROLL, "on" + want + (rel ? " rel" : ""));
    if (x || y) { home(); b.scrollLeft = x / S; b.scrollTop = y / S; }
    return true;
  };
  // the class of <html> or <body> can change what scrolls
  const watcher = new MutationObserver(() => watch());
  const watch = () => {
    const b = doc.body, now = root.className + "|" + (b && b.className);
    if (b && !seen) { seen = true; watcher.observe(b, { attributeFilter: ["class"] }); }
    if (now === classes) return;
    classes = now;
    if (on() && want !== (want = wish())) enter();
  };
  watcher.observe(root, { attributeFilter: ["class"] });
  setTimeout(watch);
  // The wheel over something fixed does not reach <body>. Unless the page takes it or a box there scrolls, it scrolls <body>: a
  // notch glides, several add up to one glide; the small steps of a trackpad follow the finger.
  const inner = (e, dx, dy) => {
    for (const free = /auto|scroll/; e && e.nodeType === 1 && e !== doc.body && e !== root; e = e.parentNode) {
      const s = getComputedStyle(e);
      if (dy && free.test(s.overflowY) && (dy > 0 ? e.scrollTop + e.clientHeight < e.scrollHeight - 1 : e.scrollTop > 0)) return true;
      if (dx && free.test(s.overflowX) && (dx > 0 ? e.scrollLeft + e.clientWidth < e.scrollWidth - 1 : e.scrollLeft > 0)) return true;
    }
    return false;
  };
  const wheel = e => {
    const b = doc.body, now = Date.now(), unit = [1, 16, H][e.deltaMode];
    if (!b || e.defaultPrevented || e.ctrlKey) return;
    if (!on()) {
      if (now - tried < 1000) return;
      tried = now;
      if (!wish()) return;
      enter();
    }
    const dx = /x/.test(want) ? e.deltaX * unit : 0, dy = /y/.test(want) ? e.deltaY * unit : 0, within = (v, most) => Math.max(0, Math.min(most, v));
    if (!dx && !dy || inner(e.target, dx, dy)) return;
    e.preventDefault();
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 50) { goal = null; b.scrollBy(dx, dy); return; }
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
  for (const [o, x, y] of [[window, "scrollX", "scrollY"], [EP, "scrollLeft", "scrollTop"]])
    call(o, "scrollBy", (_, e, [a, b]) => { const by = a && typeof a === "object" ? a : { left: a, top: b }; e.scrollTo({ left: e[x] + (+by.left || 0), top: e[y] + (+by.top || 0), behavior: by.behavior }); });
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
  const named = to => { try { return doc.getElementById(decodeURIComponent(to.slice(1))); } catch { return null; } };
  doc.addEventListener("click", e => { const a = !on() && e.target.closest && e.target.closest("a[href^='#']"), to = a && named(a.getAttribute("href")); if (to && needs(to)) enter(); }, true);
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
  get(Document.prototype, "scrollingElement", v => v || (on() && quirks() ? doc.body : v));
  // the window scrolled all the same (a focus, an address with #): back to its corner, and the way goes to <body>
  addEventListener("scroll", e => {
    const b = doc.body, x = scrolledX(), y = scrolledY();
    if (e.target !== doc || !b || !x && !y) return;
    if (fixed(doc.activeElement) || Date.now() - fixedAt < 1000) return home();
    const to = location.hash !== hash && named(hash = location.hash);
    if (on()) { home(); b.scrollLeft += x / S; b.scrollTop += y / S; } else enter();
    if (to) to.scrollIntoView({ behavior: getComputedStyle(root).scrollBehavior === "smooth" ? "smooth" : "auto" });
  }, true);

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
    for (const s of doc.styleSheets) if (s.ownerNode !== stage()) try { copy(s.cssRules); } catch {}
    d.setAttribute("data-pphtml-modal", "");
    const back = Object.assign(doc.createElement("pphtml-backdrop"), { __pphtmlDialog: d });
    back.setAttribute("data-pphtml-backdrop", "");
    for (const type of ["pointerdown", "pointerup", "mousedown", "mouseup", "click", "dblclick", "auxclick", "contextmenu"]) back.addEventListener(type, forward);
    d.after(back);
    open.set(d, back);
    closing.observe(d, { attributeFilter: ["open"] });
    d.show();
  });
  addEventListener("keydown", e => {
    const d = e.key === "Escape" && [...open.keys()].filter(d => d.open && d.isConnected).pop();
    if (d) setTimeout(() => { if (!e.defaultPrevented && d.open && d.dispatchEvent(new Event("cancel", { cancelable: true }))) d.close(); });
  }, true);

  // ---- The scale. PowerPoint for Mac reports a window taller than what is seen of it (967 x 742 for 1024 x 576 on the screen):
  // the width decides. In a show that fills the screen the block reaches a pixel over the slide on each side (block-shim.js).
  // !important, because a rule of the page may be; and again when a script has written the style of <html> anew. PowerPoint's own
  // style, which makes <html> and <body> as small as what is in them, goes.
  const fit = () => {
    const w = width(), h = height();
    for (const s of doc.querySelectorAll("style")) if (!s.disabled && s.textContent.includes(".parent-iframe-html-style")) s.disabled = true;
    if (!w) return;
    Y = window.__pphtmlEdge ? __pphtmlEdge() : 0;
    S = (w - 2 * Y) / W;
    if (h && h < H * S) S = h / H;
    X = (w - W * S) / 2;
    const transform = `translate(${X}px,${Y}px) scale(${S})`;
    if (transform === last && style.getPropertyPriority("transform")) return;
    last = transform;
    const rules = { width: W + "px", height: H + "px", "min-width": "0", "max-width": "none", "min-height": "0", "max-height": "none", margin: "0", overflow: "hidden", "transform-origin": "0 0", transform };
    for (const k in rules) style.setProperty(k, rules[k], "important");
  };
  fit();
  addEventListener("resize", fit);
  if (window.visualViewport) visualViewport.addEventListener("resize", fit);
  setInterval(() => { fit(); watch(); for (const d of [...open.keys()]) if (!d.open || !d.isConnected) close(d); }, 500);
})(__SIZE__,__OWN__);
