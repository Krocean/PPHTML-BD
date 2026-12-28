/* The keys and the wheel of a slide show, in a page that has the keyboard. Space, PageDown and the down arrow go through
   a page that scrolls and at its end on to the next slide. send(command) reaches the show: "key<code>", "next", "prev" (false: it did not). */
function ihKeys(api, send, wheel) {
  const root = document.documentElement, page = () => document.scrollingElement || root;
  const typed = el => el.isContentEditable || /^(textarea|select)$/i.test(el.tagName) ||
    el.tagName === "INPUT" && !/^(button|checkbox|radio|range|submit|reset|image|file|color)$/.test(el.type);
  // what an element can still scroll that way (1 down, -1 up); a page whose overflow is hidden only looks taller
  const moves = (el, dir) => {
    if (el === page() && window.__pphtmlRoom) return window.__pphtmlRoom(dir);      // block-stage.js
    let flow = getComputedStyle(el).overflowY;
    if (el === page()) { if (flow === "visible" && document.body) flow = getComputedStyle(document.body).overflowY; if (/hidden|clip/.test(flow)) return false; }
    else if (!/auto|scroll/.test(flow)) return false;
    return dir > 0 ? el.scrollTop + el.clientHeight < el.scrollHeight - 2 : el.scrollTop > 2;
  };
  const up = function* (el) { for (; el && el.nodeType === 1 && el !== document.body && el !== root; el = el.parentElement) yield el; yield page(); };
  const mover = (el, dir) => [...up(el)].find(x => moves(x, dir));
  // a button that got the focus from the mouse does not keep Space and Enter for itself; one reached with Tab does
  let tabbed = false, sent = 0, turned = 0;
  const held = new Map();
  // the last listener of all: what the page uses itself (preventDefault) stays with the page
  const last = (type, f) => {
    const on = () => { removeEventListener(type, f); addEventListener(type, f, { passive: false }); };
    on();
    addEventListener(type, on, { capture: true, passive: true });
  };
  addEventListener("focusin", e => { try { tabbed = e.target.matches(":focus-visible"); } catch { tabbed = false; } }, true);
  last("keydown", e => {
    const k = e.keyCode, el = e.target.nodeType === 1 ? e.target : root, go = k === 32 || k === 13;
    if (api.keepKeys || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey) return;
    if (typed(el) && !(go && !tabbed && el.tagName === "SELECT")) { if (k === 27) el.blur(); return; }
    if (go && (/^(video|audio)$/i.test(el.tagName) || tabbed && el.matches("button,a[href],summary,input,select,[role]"))) return;
    const dir = k === 32 ? (e.shiftKey ? -1 : 1) : k === 34 || k === 40 || k === 13 ? 1 : k === 33 || k === 38 ? -1 : 0;
    const box = k === 13 ? null : dir ? mover(el, dir) : (k === 35 || k === 36) && (mover(el, 1) || mover(el, -1));
    if (box) {
      // the browser scrolls by itself, but not for Space on a button, and not in the canvas of a content block
      const whole = box === page();
      if (k === 32 && el !== document.body || whole && window.__pphtmlRoom) {
        const far = k === 36 ? -1e7 : k === 35 ? 1e7 : dir * (k === 38 || k === 40 ? 80 : box.clientHeight * .875);
        (whole ? window : box).scrollBy({ top: far, behavior: "smooth" });
        e.preventDefault();
      }
    } else if (dir || k === 27 || k >= 35 && k <= 39 || api.host === "web" && (k === 70 || k === 71 || k === 78)) {
      if (send("key" + (k === 32 && dir < 0 ? 33 : k)) !== false) return e.preventDefault();
      // The show gets what nobody used here. At the end of a page the browser itself may find a fraction of a pixel to
      // scroll and use the key up: nothing scrolls for this moment.
      for (const x of [...up(el), document.body, root]) if (!held.has(x) && x.scrollHeight > x.clientHeight) {
        held.set(x, x.style.cssText);
        x.style.setProperty("overflow", "hidden", "important");
      }
      setTimeout(() => { held.forEach((was, x) => { x.style.cssText = was; }); held.clear(); });
    }
  });
  if (wheel) last("wheel", e => {
    if (e.ctrlKey) return e.preventDefault();
    const now = Date.now(), fresh = now - turned > 500, dir = Math.sign(e.deltaY), boxes = [...up(e.target)];
    turned = now;
    if (api.keepKeys || e.defaultPrevented || Math.abs(e.deltaY) < 8 || boxes.some(x => moves(x, 1) || moves(x, -1)) &&
      (!fresh || boxes.some(x => moves(x, dir)) || boxes.slice(0, -1).some(x => moves(x, -dir))) || now - sent < 350) return;
    sent = now;
    send(dir > 0 ? "next" : "prev");
  });
}
