/* Files a page asks for while it runs: fetch("data.json"), img.src = "img/a.png", new Audio("beep.wav"), new Worker("w.js"),
   markup and styles that a script writes. In a presentation the page has no folder next to it, so the build puts those files
   inside the page (window.__ihFiles: address as the page writes it -> data: address; page_prep.py), and this hands them out. It
   stands before the first script of a page that has such files and does the same everywhere the page runs. PowerPoint for Mac
   opens a data: address only for pictures and a blob: address for nothing (also where the policy that can be read there allows
   it), so requests, fonts, scripts, style sheets and workers get the bytes or the text itself. */
(() => {
  const { Event, Map, Set } = window, F = window.__ihFiles, doc = document, EP = Element.prototype;
  if (!F || window.__ihFilesOn) return;
  window.__ihFilesOn = true;

  const has = k => Object.hasOwn(F, k), small = new Map(Object.keys(F).map(k => [k.toLowerCase(), k]));
  const full = u => { for (const base of [doc.baseURI, "https://ppt-html.example/"]) try { return new URL(u, base).href; } catch {} return String(u); };
  const plain = u => { try { return decodeURIComponent(u); } catch { return u; } };
  // the address a page asks for -> the name of a file inside the page, or null
  const key = u => {
    u = String(u ?? "").trim();
    if (!u || u.length > 2000 || /^(data|blob|javascript|about|mailto|tel):|^#/i.test(u)) return null;
    const web = full(u).replace(/#.*$/, "");               // of the internet, fetched when the deck was made
    if (has(web)) return web;
    u = plain(u.replace(/[?#].*$/, "")).replaceAll("\\", "/");
    if (/^([a-z][a-z0-9+.-]*:|\/\/)/i.test(u)) {            // written in full: only one below the place of the page is a file of it
      const at = [".", "/"].map(p => plain(full(p))).find(p => p.length > 8 && u.startsWith(p));
      if (!at) return null;
      u = u.slice(at.length);
    }
    const parts = [];
    for (const p of u.split("/")) if (p === ".." && parts.length && parts.at(-1) !== "..") parts.pop(); else if (p && p !== ".") parts.push(p);
    u = parts.join("/").normalize();
    return has(u) ? u : small.get(u.toLowerCase()) ?? null;
  };
  const bytes = k => {              // k: a name, or a data: address
    const [, mime, more, data] = /^data:([^;,]*)([^,]*),([\s\S]*)$/i.exec(F[k] ?? k), raw = unescape(data.replace(/[^\0-~]+/g, encodeURIComponent)), s = /;base64$/i.test(more) ? atob(raw) : raw, a = new Uint8Array(s.length);
    for (let i = 0; i < a.length; i++) a[i] = s.charCodeAt(i);
    return { a, mime, type: mime + more.replace(/;base64$/i, "") };
  };
  const text = (a, set = "utf-8") => new TextDecoder(set).decode(a), code = k => (window.__ihCode || String)(text(bytes(k).a));

  // Only in PowerPoint for Mac the document has a policy (the build takes out that of the page). There what an address of
  // URL.createObjectURL stands for is kept, and handed out in the same ways.
  const strict = () => doc.querySelector("meta[http-equiv='content-security-policy' i]"), blobs = new Map(), { createObjectURL, revokeObjectURL } = URL;
  const file = u => key(u) ?? (/^\s*data:/i.test(u) && strict() ? String(u).trim() : null);          // it refuses to ask for a data: address, too
  URL.createObjectURL = b => { const u = createObjectURL.call(URL, b); if (b instanceof Blob && strict()) blobs.set(u, b); return u; };
  URL.revokeObjectURL = u => { blobs.delete(String(u)); revokeObjectURL.call(URL, u); };

  const request = window.fetch;
  window.fetch = async (what, how) => {
    const u = String(what?.url ?? what), k = file(u);
    if (blobs.has(u)) return new Response(blobs.get(u));
    if (k === null) return request.call(window, what, how);
    (how?.signal || what.signal)?.throwIfAborted();
    const { a, type } = bytes(k);
    return Object.defineProperty(new Response(a, { statusText: "OK", headers: { "Content-Type": type, "Content-Length": a.length } }), "url", { value: full(u) });
  };

  // XMLHttpRequest: one for a file answers by itself; own: what it knows about its file
  const XP = XMLHttpRequest.prototype, own = new WeakMap(), { open, send, abort, overrideMimeType, getResponseHeader, getAllResponseHeaders } = XP;
  const say = (x, o, type, E = ProgressEvent) => x.dispatchEvent(new E(type, { lengthComputable: true, loaded: o.a.length, total: o.a.length }));
  const words = (o, x) => o.text ??= text(o.a, /charset="?([^;"\s]+)/i.exec(x.__ihType || o.type)?.[1]);
  const tree = (o, x) => o.tree ??= new DOMParser().parseFromString(words(o, x), /html/i.test(o.mime) ? "text/html" : "application/xml");
  const KINDS = { json: (o, x) => { try { return JSON.parse(words(o, x)); } catch { return null; } }, arraybuffer: o => o.a.buffer, blob: o => new Blob([o.a], { type: o.type }), document: tree };
  const ok = (o, state = 2) => o.state >= state && !o.gone, heads = o => ({ "content-length": String(o.a.length), "content-type": o.type });
  XP.open = function (how, u, wait = true, ...more) {
    const k = file(u);
    own.delete(this);
    if (k !== null) own.set(this, { ...bytes(k), url: full(u), wait, state: 1 });
    return open.call(this, how, k === null ? u : "data:,", wait, ...more);
  };
  XP.send = function (...a) {
    const o = own.get(this), on = () => own.get(this) === o && o.busy;
    if (!o) return send.apply(this, a);
    const answer = () => {
      for (const state of [2, 3, 4]) {
        if (!on()) return;
        o.state = state;
        say(this, o, "readystatechange", Event);
        if (state === 3 && on()) say(this, o, "progress");
      }
      if (!on()) return;
      o.busy = false;
      say(this, o, "load");
      say(this, o, "loadend");
    };
    o.busy = true;
    if (!o.wait) return answer();
    this.dispatchEvent(new ProgressEvent("loadstart"));
    setTimeout(answer);
  };
  XP.abort = function () {
    const o = own.get(this);
    if (!o) return abort.call(this);
    if (o.busy) {
      Object.assign(o, { busy: false, gone: true, state: 4 });
      say(this, o, "readystatechange", Event);
      say(this, o, "abort");
      say(this, o, "loadend");
    }
    if (o.state === 4) o.state = 0;
  };
  XP.overrideMimeType = function (type) { this.__ihType = type; return overrideMimeType.call(this, type); };
  XP.getResponseHeader = function (name) { const o = own.get(this); return o ? ok(o) && heads(o)[String(name).toLowerCase()] || null : getResponseHeader.call(this, name); };
  XP.getAllResponseHeaders = function () { const o = own.get(this); return o ? ok(o) ? Object.entries(heads(o)).map(h => h.join(": ") + "\r\n").join("") : "" : getAllResponseHeaders.call(this); };
  for (const [name, f] of Object.entries({
    readyState: o => o.state, status: o => ok(o) ? 200 : 0, statusText: o => ok(o) ? "OK" : "", responseURL: o => ok(o) ? o.url : "", responseText: (o, x) => ok(o, 3) ? words(o, x) : "",
    responseXML: (o, x) => ok(o, 4) && /xml|html/i.test(o.mime) ? tree(o, x) : null, response: (o, x) => KINDS[x.responseType] ? ok(o, 4) ? o.answer ??= KINDS[x.responseType](o, x) : null : ok(o, 3) ? words(o, x) : ""
  })) {
    const p = Object.getOwnPropertyDescriptor(XP, name);
    Object.defineProperty(XP, name, { ...p, get() { const v = p.get.call(this), o = own.get(this); return o ? f(o, this) : v; } });       // the browser's first: it throws where it has to
  }

  // ---- addresses that a script gives to an element, in markup or in a style
  const HOLD = {}, URLS = ["src", "href", "poster", "data", "xlink:href"], TAGS = /^(img|source|video|audio|script|link|embed|object|track|input|image|iframe|use)$/;
  const tag = e => e.nodeType === 1 ? e.localName.toLowerCase() : "", map = u => { const k = key(u); return k === null ? u : F[k]; };
  const swap = (t, where) => t.replace(where, (all, before, q = "", quoted, bare) => { const u = quoted ?? bare, k = key(u); return k === null || /\.svg#/i.test(u) ? all : before + q + F[k] + q; });
  const css = t => typeof t === "string" && t.includes("url(") ? swap(t, /(url\(\s*)(?!["']?data:)(?:(["'])(.*?)\2|([^)"'\s]+))(?=\s*\))/gi) : t;
  const html = t => typeof t === "string" && t.includes("<") ? css(swap(t, /(\s(?:src|href|poster|data|xlink:href)\s*=\s*)(?!["']?data:)(?:(["'])(.*?)\2|([^\s"'>]+))/gi)) : t;
  const srcset = t => /data:/i.test(t) ? t : String(t).split(",").map(p => { const [u, ...size] = p.trim().split(/\s+/); return [map(u), ...size].join(" "); }).join(", ");
  const { setAttribute, attachShadow } = EP;
  // A script element with a file gets the text of it once it is in the page: it runs then, and hears "load" afterwards. (What
  // it says as its address is that of the file.) One of a module gets the address.
  const start = e => {
    const k = e.__ihFile;
    if (!k || !e.isConnected) return;
    e.__ihFile = "";
    if (e.type.toLowerCase() === "module") return setAttribute.call(e, "src", F[k]);
    setTimeout(() => { e.textContent = code(k); e.dispatchEvent(new Event("load")); });
  };
  const script = (e, u) => {
    e.__ihFile = key(u);
    if (e.__ihFile === null) return u;
    Object.defineProperty(e, "src", { configurable: true, get: () => full(u), set(v) { delete e.src; e.src = v; } });
    start(e);
    return HOLD;
  };
  const give = (e, name, u) => {        // a blob has its address when it is read
    const b = blobs.get(String(u)), r = e.__ihRead = b && new FileReader();
    if (!b) return map(u);
    r.onload = () => e.__ihRead === r && setAttribute.call(e, name, r.result);
    r.readAsDataURL(b);
    return HOLD;
  };
  const sprites = new Set(), use = u => {         // browsers follow <use> into no data: address: the file goes into the page once
    const k = key(u), at = String(u).split("#")[1];
    if (k === null || !at) return u;
    if (!sprites.has(k)) {
      const place = doc.documentElement.appendChild(doc.createElement("div"));
      sprites.add(k);
      place.setAttribute("data-noshape", "");
      place.style.cssText = "position:absolute;width:0;height:0;overflow:hidden";
      place.innerHTML = text(bytes(k).a).replace(/^[^]*?(?=<svg)/i, "");
    }
    return "#" + at;
  };
  const attr = (e, name, v) => name === "style" ? css(v) : !TAGS.test(tag(e)) ? v : tag(e) === "use" ? /href$/.test(name) ? use(v) : v : name === "srcset" ? srcset(v) : !URLS.includes(name) ? v : name === "src" && tag(e) === "script" ? script(e, v) : give(e, name, v);

  const prop = (P, name, f) => { const p = Object.getOwnPropertyDescriptor(P, name); if (p) Object.defineProperty(P, name, { ...p, set(v) { v = f(v, this); if (v !== HOLD) p.set.call(this, v); } }); };
  const call = (P, name, i, f) => { const m = P[name]; P[name] = function (...a) { if (i < a.length) a[i] = f(a[i], this, a); return a[i] === HOLD ? undefined : m.apply(this, a); }; };
  for (const [name, tags] of Object.entries({ src: "Image Media Source Script Embed Track Input IFrame", srcset: "Image Source", href: "Link", data: "Object", poster: "Video" }))
    for (const t of tags.split(" ")) prop(window[`HTML${t}Element`].prototype, name, (v, e) => attr(e, name, v));
  for (const P of [EP, ShadowRoot.prototype]) for (const name of ["innerHTML", "outerHTML"]) prop(P, name, html);
  // el.style.backgroundImage = ...: Chromium shows no accessor for it, but uses one that is put there
  const SP = (window.CSSStyleProperties || window.CSS2Properties || CSSStyleDeclaration).prototype, camel = s => s.replace(/-(\w)/g, (_, c) => c.toUpperCase());
  for (const name of "background background-image border-image border-image-source mask mask-image -webkit-mask -webkit-mask-image list-style list-style-image cursor content".split(" "))
    for (const k of new Set([name, camel(name), camel(name.replace(/^-/, ""))]))
      if (Object.hasOwn(SP, k)) prop(SP, k, css); else Object.defineProperty(SP, k, { configurable: true, enumerable: true, get() { return this.getPropertyValue(name); }, set(v) { this.setProperty(name, v); } });
  prop(CSSStyleDeclaration.prototype, "cssText", css);
  call(CSSStyleDeclaration.prototype, "setProperty", 1, css);
  for (const name of ["insertRule", "replace", "replaceSync"]) call(CSSStyleSheet.prototype, name, 0, css);
  call(EP, "insertAdjacentHTML", 1, html);
  call(EP, "setAttribute", 1, (v, e, [name]) => attr(e, String(name).toLowerCase(), v));
  call(EP, "setAttributeNS", 2, (v, e, [, name]) => attr(e, String(name).toLowerCase(), v));
  window.Audio = new Proxy(Audio, { construct: (A, a) => new A(...a.map(map)) });
  window.FontFace = new Proxy(FontFace, { construct: (T, [name, from, how]) => new T(name, css(from), how) });

  // What came in another way (templates, cloned nodes, a parsed document) is put right once it is in the page.
  const watched = ["src", "href", "poster", "data", "srcset"];
  const mend = (e, name) => { const v = e.getAttribute(name), w = v && tag(e) !== "script" ? attr(e, name, v) : v; if (w !== v && w !== HOLD) setAttribute.call(e, name, w); };
  const fix = e => {
    start(e);
    for (const name of [...watched, "xlink:href", "style"]) mend(e, name);
    if (tag(e) === "style") { const w = css(e.textContent); if (w !== e.textContent) e.textContent = w; }
  };
  const watcher = new MutationObserver(news => {
    for (const { target, attributeName, addedNodes, removedNodes } of news) {
      for (const n of removedNodes) n.__ihBy?.remove();
      if (attributeName) { mend(target, attributeName); if (attributeName === "href") mend(target, "xlink:href"); }
      else if (tag(target) === "style") fix(target);
      else for (const n of addedNodes) if (n.nodeType === 1) for (const e of [n, ...n.querySelectorAll("img,source,video,audio,script,link,embed,object,track,input,image,iframe,use,style,[style*='url(']")]) fix(e);
    }
  });
  // Refused in PowerPoint for Mac: a late style sheet, and a script whose address went past the doors above (some functions are
  // PowerPoint's own there). An element beside it gets the text of the file. A picture may have asked for its file by the name
  // before the watcher saw it: that comes in a moment, and is no error for the page.
  const failed = e => {
    const old = e.target, sheet = tag(old) === "link", u = old.getAttribute?.(sheet ? "href" : "src");
    if (tag(old) === "img") { fix(old); if (!old.complete || old.naturalWidth) e.stopImmediatePropagation(); }
    if (sheet ? !/^data:text\/css/.test(u) : tag(old) !== "script" || old.type === "module" || key(u) === null) return;
    e.stopImmediatePropagation();
    const by = doc.createElement(sheet ? "style" : "script");
    if (sheet) { by.media = old.media; by.textContent = text(bytes(u).a); } else { by.type = old.type; by.src = u; }
    by.onload = () => old.dispatchEvent(new Event("load"));
    old.__ihBy?.remove();
    old.after(old.__ihBy = by);
  };
  const watch = where => { watcher.observe(where, { childList: true, subtree: true, attributeFilter: watched }); where.addEventListener("error", failed, true); };
  watch(doc);
  const { createElement } = doc;
  doc.createElement = function (...a) { const e = createElement.apply(doc, a); if (tag(e) === "img") watch(e); return e; };     // it loads outside of the page too
  EP.attachShadow = function (how) { const inside = attachShadow.call(this, how); watch(inside); return inside; };

  // ---- A worker starts from a blob of its file. In PowerPoint for Mac the file runs in the page, behind the same two ends: it
  // sees self, postMessage, onmessage and close, and no window or document. Its work then takes its turns on the thread of the page.
  let count = 0;
  const standIn = (code, name = "") => {
    const page = Object.setPrototypeOf(new EventTarget(), Worker.prototype), self = new EventTarget(), timers = [], id = "__ihWorker" + ++count;
    let works = true, heard = true;         // close() ends its work, terminate() also what it has said before
    const stop = () => { works = false; timers.forEach(clearTimeout); };
    const post = (to, on) => (data, how) => { data = structuredClone(data, Array.isArray(how) ? { transfer: how } : how); begun.then(() => setTimeout(() => on() && to.dispatchEvent(new MessageEvent("message", { data })))); };
    const fail = error => { page.dispatchEvent(new ErrorEvent("error", { message: String(error?.message || error), error })); console.error("[ppt-html] a worker file failed:", error); };
    for (const end of [page, self]) for (const type of ["message", "messageerror", "error"]) {
      let f = null;
      end.addEventListener(type, e => { try { f?.call(end, e); } catch (x) { if (end === page) throw x; fail(x); } });
      Object.defineProperty(end, "on" + type, { get: () => f, set: v => { f = typeof v === "function" ? v : null; } });
    }
    // self.fetch, self.crypto ...: what the stand-in does not have itself is the page's (a function needs its owner, a class does not)
    const scope = new Proxy(self, { get(t, name) { const from = name in t ? t : window, v = from[name]; return typeof v === "function" && !Object.hasOwn(t, name) && name[0] > "Z" ? v.bind(from) : v; } });
    Object.assign(self, { self: scope, globalThis: scope, window: undefined, document: undefined, name, close: stop, postMessage: post(page, () => heard) });
    for (const name of ["setTimeout", "setInterval", "setIhTimeout", "setIhInterval"]) self[name] = (...a) => { timers.push(window[name](...a)); return timers.at(-1); };
    const begun = new Promise(done => setTimeout(async () => {
      code = (window.__ihCode || String)(await code);          // its pictures, too, wait for the slide
      const s = doc.createElement("script");
      window[id] = [scope, fail];
      s.textContent = `(function(self){try{with(self){${code}\n}}catch(e){${id}[1](e)}}).call(${id}[0],${id}[0])`;
      if (works) doc.documentElement.append(s);
      s.remove();
      delete window[id];
      done();
    }));
    return Object.assign(page, { postMessage: post(self, () => works), terminate() { stop(); heard = false; } });
  };
  window.Worker = new Proxy(Worker, { construct(W, [u, how]) {
    const k = key(u), b = blobs.get(String(u));
    if (b || k !== null && how?.type !== "module" && strict()) return standIn(b ? b.text() : code(k), how?.name);
    return new W(k === null ? u : URL.createObjectURL(new Blob([bytes(k).a], { type: "text/javascript" })), how);
  } });
})();
