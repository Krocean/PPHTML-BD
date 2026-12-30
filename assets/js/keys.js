/* The keys, the wheel and the links of a slide show, in a page that has the keyboard, from its first moment on. Space, PageDown
   and the down arrow go through a page that scrolls and at its end on to the next slide. send(command) reaches the show:
   "key<code>", "next", "prev" (false: it did not). A link never takes a page off its slide: to a page of the deck it turns
   there, to another address it opens a window. One slide of a file that holds a whole deck (step.js) hears nothing of the keys and the
   wheel, which would turn it once more, and its own buttons for that turn the show, as a click does where it turned the deck. Returns
   what a script calls in place of setting the address (block-shim.js). */
function ihKeys(api, send, wheel) {
  const { Map, open, __ihStep: step } = window, root = document.documentElement, page = () => document.scrollingElement || root;
  let field = null;              // where somebody types: one in a closed root says no more than that
  const typed = el => el === field || el.isContentEditable || /^(textarea|select)$/i.test(el.tagName) ||
    el.tagName === "INPUT" && !/^(button|checkbox|radio|range|submit|reset|image|file|color)$/.test(el.type);
  // what an element can still scroll that way (1 down, -1 up); a page whose overflow is hidden only looks taller
  const moves = (el, dir) => {
    if (el === page() && window.__pphtmlRoom) return window.__pphtmlRoom(dir);      // block-stage.js
    let flow = getComputedStyle(el).overflowY;
    if (el === page()) { if (flow === "visible" && document.body) flow = getComputedStyle(document.body).overflowY; if (/hidden|clip/.test(flow)) return false; }
    else if (!/auto|scroll/.test(flow)) return false;
    return dir > 0 ? el.scrollTop + el.clientHeight < el.scrollHeight - 2 : el.scrollTop > 2;
  };
  // <body> is a box like others where <html> says what the window does (in a content block: block-stage.js)
  const up = function* (el) { for (; el && el.nodeType === 1 && el !== root; el = el.parentElement || el.getRootNode().host) if (el !== document.body || !window.__pphtmlRoom && getComputedStyle(root).overflowY !== "visible") yield el; yield page(); };
  // Where only space is left below, without a line or a picture that is cut off or may lie under a bar, there is nothing to go down to
  const empty = x => {
    const whole = x === page(), box = whole ? document.body : x, { left, right, bottom } = whole ? { left: 0, right: innerWidth, bottom: innerHeight } : x.getBoundingClientRect(), range = document.createRange(), below = n => n.getBoundingClientRect().bottom - bottom;
    return x.scrollHeight - x.clientHeight - x.scrollTop < 100 && ![...up(document.elementFromPoint((left + right) / 2, bottom - 3))].some(e => e.offsetHeight < innerHeight / 2 && /fixed|sticky/.test(getComputedStyle(e).position) && !e.contains(x)) &&
      ![box, ...box.querySelectorAll("*")].some(e => (e === box || below(e) > 1) && (/-|^(img|svg|canvas|video|iframe|button|input|select|textarea)$/i.test(e.nodeName) && below(e) > 24 ||
        [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim() && (range.selectNode(n), below(range) > 1))));
  };
  const goes = (x, dir) => moves(x, dir) && !(dir > 0 && empty(x));
  // a box that fills the page scrolls as if it were the page, also where nothing has the keyboard
  const fills = x => x.clientWidth > innerWidth / 2 && x.clientHeight > innerHeight / 2;
  const mover = (el, dir) => [...up(el)].find(x => goes(x, dir)) || el === document.body && [...up(document.elementFromPoint(innerWidth / 2, innerHeight / 2))].find(x => fills(x) && goes(x, dir));
  const more = () => window.PH && PH.beforeNext && PH.beforeNext();       // parts of the page that come one after another (kit-deck.js)
  // a button that got the focus from the mouse does not keep Space and Enter for itself, nor one that gets it back when something
  // closes; one reached with Tab does
  let tabbed = false, sent = 0, turned = 0, key = 0;
  const held = new Map();
  // the last listener of all: what the page uses itself (preventDefault) stays with the page
  const last = (type, f) => {
    if (step && /^(key|wheel)/.test(type)) return addEventListener(type, e => { if (e.isTrusted) { if (!typed(e.composedPath()[0])) e.stopImmediatePropagation(); f(e); } }, { capture: true, passive: false });
    const on = () => { removeEventListener(type, f); addEventListener(type, f, { passive: false }); };
    on();
    addEventListener(type, on, { capture: true, passive: true });
  };
  addEventListener("beforeinput", e => { field = e.target; }, true);
  addEventListener("keydown", e => { key = e.keyCode; }, true);
  addEventListener("focusin", e => { try { tabbed = ![13, 27, 32].includes(key) && e.target.matches(":focus-visible"); } catch { tabbed = false; } }, true);
  last("keydown", e => {
    const k = e.keyCode, at = e.composedPath()[0], el = at.nodeType === 1 ? at : root, go = k === 32 || k === 13;
    if (k === 27 && !e.defaultPrevented) {      // what is open on the page takes it
      const over = [...document.querySelectorAll(":is(:popover-open):not([popover=manual])")].pop();
      if (over) over.hidePopover();
      if (over || window.__pphtmlEsc && __pphtmlEsc()) return e.preventDefault();
      if (document.querySelector("dialog:modal")) return;
    }
    if (api.keepKeys || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey) return;
    if (typed(el) && !(go && !tabbed && el.tagName === "SELECT")) { if (k === 27) el.blur(); return; }
    if (go ? /^(video|audio)$/i.test(el.tagName) || (tabbed || el.closest("dialog[open],[role$=dialog]")) && el.matches("button,a[href],summary,input,select,[role]") : tabbed && k > 32 && k < 41 && /^(range|radio)$/.test(el.type)) return;
    const dir = k === 32 ? (e.shiftKey ? -1 : 1) : k === 34 || k === 40 || k === 13 ? 1 : k === 33 || k === 38 ? -1 : 0;
    const box = k === 13 ? null : dir ? mover(el, dir) : (k === 35 || k === 36) && (mover(el, 1) || mover(el, -1));
    if (box) {
      // the browser scrolls by itself, but not for Space on a button, not a box without the keyboard, and not in the canvas of a content block
      const whole = box === page();
      if (k === 32 && el !== document.body || (whole ? window.__pphtmlRoom : el === document.body)) {
        const line = (k === 38 || k === 40) && !/mandatory/.test(getComputedStyle(whole ? root : box).scrollSnapType);
        const far = k === 36 ? -1e7 : k === 35 ? 1e7 : dir * (line ? 80 : box.clientHeight * .875);
        (whole ? window : box).scrollBy({ top: far, behavior: "smooth" });
        e.preventDefault();
      }
    } else if (dir || k === 27 || k >= 35 && k <= 39 || api.host === "web" && (k === 70 || k === 71 || k === 78)) {
      if ((dir > 0 || k === 39) && more() || send("key" + (k === 32 && dir < 0 ? 33 : k)) !== false) return e.preventDefault();
      // The show gets what nobody used here. At the end of a page the browser itself may find a fraction of a pixel to
      // scroll and use the key up: nothing scrolls for this moment.
      for (const x of [...up(el), document.body, root]) if (!held.has(x) && (x === document.body || x.scrollHeight > x.clientHeight)) {
        held.set(x, x.style.cssText);
        x.style.setProperty("overflow", "hidden", "important");
      }
      setTimeout(() => { held.forEach((was, x) => { x.style.cssText = was; }); held.clear(); });
    }
  });
  if (wheel || step) last("wheel", e => {
    if (!wheel) return;
    if (e.ctrlKey) return e.preventDefault();
    const now = Date.now(), fresh = now - turned > 500, dir = Math.sign(e.deltaY), boxes = [...up(e.target)];
    turned = now;
    if (api.keepKeys || e.defaultPrevented || Math.abs(e.deltaY) < 8 || Math.abs(e.deltaX) > Math.abs(e.deltaY) || boxes.some(x => moves(x, 1) || moves(x, -1)) &&
      (!fresh || boxes.some(x => moves(x, dir)) || boxes.some(x => !fills(x) && moves(x, -dir))) || now - sent < (fresh ? 350 : 1500)) return;
    sent = now;
    if (dir < 0 || !more()) send(dir > 0 ? "next" : "prev");
  });
  if (step) {
    last("keyup", () => {});
    addEventListener("click", e => {
      if (!e.isTrusted) return;
      const to = e.target.closest?.('a[href^="#"]')?.hash.slice(1);
      if (to && window.__ihGo.turn(document.getElementById(decodeURIComponent(to)))) { e.stopImmediatePropagation(); return e.preventDefault(); }
      const b = e.target.closest?.(step.own), text = b && [b.id, b.className, b.ariaLabel, b.title, b.getAttribute("onclick"), b.textContent.trim()].join("|");
      const way = !b ? step.click && (step.click > 1 && e.clientX < innerWidth / 3 ? "prev" : "next") : /next(?!\.js|\w*sibling)|(\||^)(다음|[→›»▶❯])$/i.test(text) ? "next" : /prev(?!iew|ent|\w*sibling)|(\||^)(이전|[←‹«◀❮])$/i.test(text) && "prev";
      if (way) { e.stopImmediatePropagation(); e.preventDefault(); api[way](); }
    }, true);
  }
  const again = () => window.__ihAgain ? __ihAgain() : location.reload();         // a content block cannot (block-shim.js)
  const follow = (to, e, link) => {
    // where the page lives: https://ppt-html.example/, file:, and osf: in a content block
    const { host, deck } = api, home = /^http/.test(location.protocol) ? location.origin + "/" : location.protocol;
    if (/^(?!https?:|file:|about:)[a-z][\w+.-]*:/i.test(to) && !to.startsWith(home)) return;        // mailto:, blob:, javascript: stay where they are
    const bare = x => x.split(/[?#]/)[0], at = bare(to), spot = to.split("#")[1], own = !/^(\w+:|\/\/)/.test(at) || at.startsWith(home);
    // a page of the deck: the one in that folder, else the first of that name
    const pages = deck?.slides || [], leaf = x => (x || "").split("/").pop(), name = x => decodeURIComponent(x).normalize();
    let file = "", path = "";
    try { file = name(leaf(at)); path = name(new URL(at, "https://x/" + (pages.find(s => s.n === deck.n)?.file || "")).pathname.slice(1)); } catch {}
    const n = own && file && (pages.find(s => s.file === path) || pages.find(s => leaf(s.file) === file))?.n, here = !at || at === bare(location.href) || at === bare(document.baseURI) || n && n === deck.n;
    if (here && spot !== undefined) {
      if (!at && /^p/.test(host)) return;       // a browser goes there by itself, a content block does not
      try { location.hash = spot; } catch {}
      window.__pphtmlSpot?.();
    } else if (here) { if (e.type !== "submit" && !to.includes("?") && navigator.userActivation?.isActive) again(); }       // once more from the beginning
    else if (n || own && /\.html?$/i.test(file) && host === "native") api.gotoSlide(n);
    else if (host === "web" || !own) { if (link && host !== "native") { link.target = "_blank"; return; } if (navigator.userActivation?.isActive && document.hasFocus()) open(to, "_blank"); }
    e.preventDefault();
  };
  for (const [type, what, where] of [["click", "a[*|href],area[href]", "href"], ["submit", "form:not([method=dialog i])", "action"]]) last(type, e => {
    const link = !e.defaultPrevented && !/^dialog$/i.test(e.submitter?.getAttribute("formmethod")) && e.composedPath().find(x => x.matches?.(what));
    if (link && /^(_|$)/.test(link.getAttribute("target") || "")) follow(link.getAttribute(where) || link.getAttribute("xlink:" + where) || "", e, link);        // another target: a frame of the page
  });
  // A page in a frame or a content block cannot change its address: its history goes on without one.
  for (const k of ["pushState", "replaceState"]) { const was = history[k]; history[k] = function (state, title, url) { try { was.call(this, state, title, url); } catch { was.call(this, state, title); } }; }
  // "back" where the page began is the slide before
  const { go } = history, place = () => window.navigation?.currentEntry?.key || history.length, first = place();
  history.go = n => !n ? again() : n < 0 && place() === first ? api.prev() : go.call(history, n);
  history.back = () => history.go(-1);
  // a script that sets the address; one that does so by itself stays where it is
  window.navigation?.addEventListener("navigate", e => { if (e.cancelable && /push|replace/.test(e.navigationType) && !e.destination.sameDocument && !e.downloadRequest) follow(e.destination.url, e); });
  return to => follow(String(to), { preventDefault() {} });
}
