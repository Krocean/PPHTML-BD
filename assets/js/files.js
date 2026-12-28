/* Files a page loads while it runs (fetch("data.json"), img.src = "img/a.png", new Audio("beep.wav"), innerHTML with
   an <img>, a style with url(...)). In a presentation the page has no folder next to it, so the build puts those
   files inside the page (window.__ihFiles: address as the page writes it -> data URI; cs\HtmlPrep.cs, RuntimeFiles)
   and this code hands them out wherever the page asks for one of those addresses. It is put into a page only when
   the page has such files, right before the first script of the page, and it travels with the page to every place
   the page runs (the slide show, the web version, PowerPoint for Mac).
   Block comments only: the build folds this file into one line. */
(function () {
  var F = window.__ihFiles, L = {}, k0;
  if (!F || window.__ihFilesOn) { return; }
  window.__ihFilesOn = true;
  for (k0 in F) { if (Object.prototype.hasOwnProperty.call(F, k0)) { L[k0.toLowerCase()] = k0; } }
  function clean(p) {
    var out = [], parts = p.split("/"), i;
    for (i = 0; i < parts.length; i++) {
      if (parts[i] === "..") { if (out.length && out[out.length - 1] !== "..") { out.pop(); } else { out.push(".."); } }
      else if (parts[i] !== "." && parts[i] !== "") { out.push(parts[i]); }
    }
    return out.join("/");
  }
  function here() {
    try { return decodeURIComponent(new URL(".", document.baseURI).href); } catch (e) { return ""; }
  }
  /* the address a page asks for -> the name of a file that is inside the page, or null */
  function key(u) {
    var k, base, root;
    if (u === null || u === undefined) { return null; }
    u = String(u);
    if (!u || u.length > 2000 || /^\s*(data:|blob:|javascript:|about:|mailto:|tel:|#)/i.test(u)) { return null; }
    /* an address of the internet that was fetched when the deck was made */
    try { k = new URL(u, document.baseURI).href.replace(/#.*$/, ""); if (Object.prototype.hasOwnProperty.call(F, k)) { return k; } } catch (e0) {}
    u = u.replace(/^\s+|\s+$/g, "").replace(/[?#].*$/, "");
    try { u = decodeURIComponent(u); } catch (e) {}
    u = u.replace(/\\/g, "/");
    if (/^[a-z][a-z0-9+.-]*:/i.test(u) || u.indexOf("//") === 0) {
      /* a full address: only one below the place of the page itself can be one of its files */
      base = here();
      if (base && u.indexOf(base) === 0) { u = u.slice(base.length); }
      else {
        try { root = decodeURIComponent(new URL("/", document.baseURI).href); } catch (e2) { root = ""; }
        if (root && root.length > 8 && u.indexOf(root) === 0) { u = u.slice(root.length); } else { return null; }
      }
    }
    k = clean(u);
    if (Object.prototype.hasOwnProperty.call(F, k)) { return k; }
    k = L[k.toLowerCase()];
    return k === undefined ? null : k;
  }
  function map(u) { var k = key(u); return k === null ? u : F[k]; }
  function css(t) {
    if (typeof t !== "string" || t.indexOf("url(") < 0) { return t; }
    return t.replace(/url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"']*))\s*\)/gi, function (m, a, b, c) {
      var k = key(a !== undefined ? a : (b !== undefined ? b : c));
      return k === null ? m : "url(\"" + F[k] + "\")";
    });
  }
  function srcset(t) {
    if (typeof t !== "string" || /data:/i.test(t)) { return t; }
    return t.split(",").map(function (p) { var f = p.replace(/^\s+|\s+$/g, "").split(/\s+/); f[0] = map(f[0]); return f.join(" "); }).join(", ");
  }
  window.__ihFile = map;

  /* The place a page runs in may have a policy of its own. The content block of PowerPoint for Mac has one (a meta
     element of its document, measured 2026-12-08 with 16.115.2): requests, scripts and workers that start from a
     data: or blob: address are refused there, which is how the files were handed out. So where the policy refuses
     them the file is handed out without an address: an answer made from the bytes, a request that answers by
     itself, a script that gets the text of the file, a worker that runs in the page. Elsewhere nothing changes. */
  var nonce = "";
  try { nonce = document.currentScript ? (document.currentScript.nonce || document.currentScript.getAttribute("nonce") || "") : ""; } catch (e0) {}
  function refuses(names, token) {
    var list, i, j, p, d, w, has;
    try { list = document.querySelectorAll("meta[http-equiv]"); } catch (e) { return false; }
    for (i = 0; i < list.length; i++) {
      if (String(list[i].getAttribute("http-equiv")).toLowerCase() !== "content-security-policy") { continue; }
      p = String(list[i].getAttribute("content") || "").toLowerCase().split(";"); d = {};
      for (j = 0; j < p.length; j++) { w = p[j].replace(/^\s+|\s+$/g, "").split(/\s+/); if (w[0] && !(w[0] in d)) { d[w[0]] = " " + w.slice(1).join(" ") + " "; } }
      for (j = 0, has = false; j < names.length && !has; j++) { if (names[j] in d) { has = true; if (d[names[j]].indexOf(" " + token + " ") < 0) { return true; } } }
    }
    return false;
  }
  function bytes(k) {
    var m = /^data:([^;,]*)((?:;[^;,]*)*),([\s\S]*)$/.exec(F[k]), b, a, n, i;
    if (/;base64$/i.test(m[2])) { b = window.atob(m[3]); }
    else { b = unescape(m[3]); }
    n = b.length; a = new Uint8Array(n);
    for (i = 0; i < n; i++) { a[i] = b.charCodeAt(i); }
    return { a: a, mime: m[1] || "application/octet-stream", type: (m[1] || "application/octet-stream") + m[2].replace(/;base64$/i, "") };
  }
  function utf8(a) {
    var s = "", i;
    if (window.TextDecoder) { return new window.TextDecoder("utf-8").decode(a); }
    for (i = 0; i < a.length; i++) { s += String.fromCharCode(a[i]); }
    try { return decodeURIComponent(escape(s)); } catch (e) { return s; }
  }
  function full(u) { try { return new URL(String(u), document.baseURI).href; } catch (e) { return String(u); } }
  /* a script of the page's own text, run where it is made: the policies that refuse data: still let these run */
  function runText(code) {
    var s = document.createElement("script");
    if (nonce) { s.setAttribute("nonce", nonce); }
    s.textContent = window.__ihCode ? window.__ihCode(code) : code;
    (document.head || document.documentElement).appendChild(s);
    if (s.parentNode) { s.parentNode.removeChild(s); }
  }

  /* fetch: a file of the page is answered at once, from its bytes (the same in every place the page runs) */
  var f0 = window.fetch, XP, xo, xs, xa, asked = null;
  if (typeof f0 === "function") {
    window.fetch = function (input, init) {
      var k = null, d, r, u = "";
      try {
        if (typeof input === "string" || (window.URL && input instanceof window.URL)) { u = String(input); k = key(u); }
        else if (input && typeof input.url === "string") { u = input.url; k = key(u); }
      } catch (e) {}
      if (k === null) { return f0.call(window, input, init); }
      try {
        if (init && init.signal && init.signal.aborted) { return Promise.reject(new window.DOMException("The operation was aborted.", "AbortError")); }
        d = bytes(k);
        r = new window.Response(d.a, { status: 200, statusText: "OK", headers: { "Content-Type": d.type, "Content-Length": String(d.a.length) } });
        try { Object.defineProperty(r, "url", { configurable: true, value: full(u) }); } catch (e1) {}
        return Promise.resolve(r);
      } catch (e2) { return f0.call(window, F[k], init); }
    };
    /* does this place let a request go to a data: address? Asked once, for XMLHttpRequest below */
    try { f0.call(window, "data:text/plain,1").then(function () { asked = true; }, function () { asked = false; }); } catch (e5) {}
  }
  /* XMLHttpRequest: the address of the file where requests of data: are let through; where they are not, the
     request answers by itself with the bytes of the file (state, status, the answer in the kind that was asked
     for, the events in their order) */
  if (window.XMLHttpRequest) {
    XP = window.XMLHttpRequest.prototype; xo = XP.open; xs = XP.send; xa = XP.abort;
    var OWN = ["readyState", "status", "statusText", "response", "responseText", "responseXML", "responseURL", "getResponseHeader", "getAllResponseHeaders"];
    XP.open = function () {
      var a = Array.prototype.slice.call(arguments), k = null, i;
      try {
        if (this.__ihOwn) { for (i = 0; i < OWN.length; i++) { delete this[OWN[i]]; } this.__ihOwn = false; }
        this.__ihK = null; this.__ihSent = false; this.__ihRun = (this.__ihRun || 0) + 1;
        if (a.length > 1) { k = key(a[1]); if (k !== null) { this.__ihK = k; this.__ihU = full(a[1]); this.__ihSync = a.length > 2 && !a[2]; a[1] = F[k]; } }
      } catch (e) {}
      return xo.apply(this, a);
    };
    XP.abort = function () {
      var i;
      try { this.__ihRun = (this.__ihRun || 0) + 1; if (this.__ihOwn) { for (i = 0; i < OWN.length; i++) { delete this[OWN[i]]; } this.__ihOwn = false; } } catch (e) {}
      xa.apply(this, arguments);
      /* a request that was sent and then given up is back at the start, as the browser's own */
      try {
        if (this.__ihSent) {
          this.__ihSent = false; this.__ihOwn = true;
          Object.defineProperty(this, "readyState", { configurable: true, enumerable: true, get: function () { return 0; } });
          if (this.__ihBusy) { this.__ihBusy = false; i = this.__ihRun; this.dispatchEvent(new window.ProgressEvent("abort")); if (this.__ihRun === i) { this.dispatchEvent(new window.ProgressEvent("loadend")); } }
        }
      } catch (e2) {}
    };
    XP.send = function () {
      var x = this, k = x.__ihK, run = x.__ihRun, d, kind = "", text = null, state = 1, parsed, has = false, xml, hasXml = false;
      if (k === null || k === undefined || !(asked === false || (asked === null && refuses(["connect-src", "default-src"], "data:")))) { return xs.apply(x, arguments); }
      d = bytes(k); x.__ihSent = true; x.__ihBusy = true;
      function txt() { if (text === null) { text = utf8(d.a); } return text; }
      function put(name, get) { try { Object.defineProperty(x, name, { configurable: true, enumerable: true, get: get }); } catch (e) {} }
      function ev(type, plain) {
        var e;
        try { e = plain ? new window.Event(type) : new window.ProgressEvent(type, { lengthComputable: true, loaded: d.a.length, total: d.a.length }); }
        catch (e2) { e = document.createEvent("Event"); e.initEvent(type, false, false); }
        x.dispatchEvent(e);
      }
      function doc() {
        if (!hasXml) { hasXml = true; xml = null; try { if (/xml|html/i.test(d.mime) || kind === "document") { xml = new window.DOMParser().parseFromString(txt(), /html/i.test(d.mime) ? "text/html" : "application/xml"); } } catch (e) {} }
        return xml;
      }
      function finish() {
        if (x.__ihRun !== run) { return; }
        try { kind = x.responseType || ""; } catch (e) {}
        x.__ihOwn = true;
        put("readyState", function () { return state; });
        put("status", function () { return state > 1 ? 200 : 0; });
        put("statusText", function () { return state > 1 ? "OK" : ""; });
        put("responseURL", function () { return x.__ihU; });
        put("getResponseHeader", function () { return function (n) { n = String(n).toLowerCase(); return n === "content-type" ? d.type : (n === "content-length" ? String(d.a.length) : null); }; });
        put("getAllResponseHeaders", function () { return function () { return "content-length: " + d.a.length + "\r\ncontent-type: " + d.type + "\r\n"; }; });
        if (kind === "" || kind === "text") { put("responseText", function () { return state > 2 ? txt() : ""; }); }
        put("responseXML", function () { return state === 4 && (kind === "" || kind === "document") ? doc() : null; });
        put("response", function () {
          if (state !== 4) { return kind === "" || kind === "text" ? "" : null; }
          if (!has) {
            has = true;
            if (kind === "" || kind === "text") { parsed = txt(); }
            else if (kind === "json") { try { parsed = JSON.parse(txt()); } catch (e) { parsed = null; } }
            else if (kind === "arraybuffer") { parsed = d.a.buffer; }
            else if (kind === "blob") { parsed = new window.Blob([d.a], { type: d.type }); }
            else if (kind === "document") { parsed = doc(); }
            else { parsed = null; }
          }
          return parsed;
        });
        state = 2; ev("readystatechange", true);
        if (x.__ihRun !== run) { return; }
        state = 3; ev("readystatechange", true); ev("progress");
        if (x.__ihRun !== run) { return; }
        state = 4; ev("readystatechange", true);
        if (x.__ihRun !== run) { return; }
        x.__ihBusy = false;
        ev("load"); ev("loadend");
      }
      if (x.__ihSync) { finish(); return; }
      ev("loadstart");
      setTimeout(finish, 0);
    };
  }

  /* addresses that a script gives to an element */
  var URLS = { src: 1, href: 1, poster: 1, data: 1, "xlink:href": 1 };
  var TAGS = { img: 1, source: 1, video: 1, audio: 1, script: 1, link: 1, embed: 1, object: 1, track: 1, input: 1, image: 1, iframe: 1 };
  function tagOf(el) { return el && el.nodeType === 1 ? String(el.localName || el.tagName || "").toLowerCase() : ""; }
  function prop(ctor, name, fix) {
    var proto = ctor && ctor.prototype, d;
    if (!proto) { return; }
    d = Object.getOwnPropertyDescriptor(proto, name);
    if (!d || !d.set || !d.configurable) { return; }
    Object.defineProperty(proto, name, { configurable: true, enumerable: d.enumerable, get: d.get, set: function (v) { try { v = fix.call(this, v); } catch (e) {} if (v !== HOLD) { d.set.call(this, v); } } });
  }
  /* a script element that is given the address of a file of the page, where scripts of data: are refused: the
     element takes the text of the file instead, a moment after it is in the page (a script in the page whose text
     arrives runs then), and gets its "load" event afterwards (loaded() below) */
  var HOLD = {};
  function inline(el, v) {
    var k;
    if (tagOf(el) !== "script" || String(el.type || "").toLowerCase() === "module") { return false; }
    k = key(v);
    if (k === null) { return false; }
    /* the policy that can be read lets data: through: the element gets the data: address, and the file's name is
       kept in case the place refuses it all the same (the listener for "error" below) */
    if (!refuses(["script-src-elem", "script-src", "default-src"], "data:")) { el.__ihSrc = k; return false; }
    el.__ihLoad = 1; el.__ihText = k;
    if (el.parentNode) { loaded(el); }
    return true;
  }
  function loaded(el) {
    if (el.__ihLoad !== 1) { return; }
    el.__ihLoad = 2;
    setTimeout(function () {
      try { el.textContent = utf8(bytes(el.__ihText).a); } catch (e0) {}
      try { el.dispatchEvent(new window.Event("load")); } catch (e) {}
    }, 0);
  }
  /* A place may refuse a script from data: without saying so in a policy that can be read (the content block of
     PowerPoint for Mac: its meta policy lists data:, the script is refused all the same). The element then gets an
     "error" event. It is caught here before the page hears it: the text of the file runs as a script of the page's
     own text and the element hears "load" instead. */
  window.addEventListener("error", function (e) {
    var el = e.target, k;
    if (!el || el === window || tagOf(el) !== "script" || !el.__ihSrc) { return; }
    k = el.__ihSrc; el.__ihSrc = null;
    e.stopImmediatePropagation();
    try { runText(utf8(bytes(k).a)); } catch (x) {}
    setTimeout(function () { try { el.dispatchEvent(new window.Event("load")); } catch (x2) {} }, 0);
  }, true);
  prop(window.HTMLImageElement, "src", map); prop(window.HTMLImageElement, "srcset", srcset);
  prop(window.HTMLMediaElement, "src", map); prop(window.HTMLSourceElement, "src", map); prop(window.HTMLSourceElement, "srcset", srcset);
  prop(window.HTMLScriptElement, "src", function (v) { return inline(this, v) ? HOLD : map(v); }); prop(window.HTMLLinkElement, "href", map); prop(window.HTMLEmbedElement, "src", map);
  prop(window.HTMLObjectElement, "data", map); prop(window.HTMLTrackElement, "src", map); prop(window.HTMLVideoElement, "poster", map);
  prop(window.HTMLInputElement, "src", map); prop(window.HTMLIFrameElement, "src", map);
  var sa = Element.prototype.setAttribute, sn = Element.prototype.setAttributeNS;
  function attr(el, n, v) {
    var t;
    n = String(n).toLowerCase();
    if (n === "style") { return css(v); }
    t = tagOf(el);
    if (n === "srcset" && (t === "img" || t === "source")) { return srcset(v); }
    if (URLS[n] && TAGS[t]) { return map(v); }
    return v;
  }
  Element.prototype.setAttribute = function (n, v) { try { if (String(n).toLowerCase() === "src" && inline(this, v)) { return; } v = attr(this, n, v); } catch (e) {} return sa.call(this, n, v); };
  Element.prototype.setAttributeNS = function (ns, n, v) { try { v = attr(this, String(n).replace(/^xlink:/, "xlink:"), v); } catch (e) {} return sn.call(this, ns, n, v); };
  /* markup that a script writes into the page: its addresses are changed before the browser asks for them */
  function html(t) {
    if (typeof t !== "string" || t.indexOf("<") < 0) { return t; }
    t = t.replace(/(\s(?:src|href|poster|data|xlink:href)\s*=\s*)(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))/gi, function (m, a, b, c, d) {
      var k = key(b !== undefined ? b : (c !== undefined ? c : d));
      return k === null ? m : a + "\"" + F[k] + "\"";
    });
    return css(t);
  }
  prop(window.Element, "innerHTML", html); prop(window.Element, "outerHTML", html);
  var ia = Element.prototype.insertAdjacentHTML;
  if (ia) { Element.prototype.insertAdjacentHTML = function (w, t) { try { t = html(t); } catch (e) {} return ia.call(this, w, t); }; }
  if (window.Audio) {
    var A0 = window.Audio, A1 = function (u) { return arguments.length ? new A0(map(u)) : new A0(); };
    A1.prototype = A0.prototype; window.Audio = A1;
  }
  if (window.Worker && window.Blob && window.URL && window.URL.createObjectURL) {
    var W0 = window.Worker, wn = 0, wOk = true, wp, W1;
    /* A place with a policy of its own may refuse a worker from a blob, and not every one says so when the worker
       is made (the content block of PowerPoint for Mac does, with an error at once; others send an "error" event
       later). So where the document has a policy a worker is tried once, at the start; until it has answered, and
       when it could not start, the files of workers run in the page (standIn below). */
    try { wp = document.querySelectorAll("meta[http-equiv]"); } catch (e7) { wp = []; }
    for (k0 = 0; k0 < wp.length; k0++) { if (String(wp[k0].getAttribute("http-equiv")).toLowerCase() === "content-security-policy") { wOk = null; } }
    try {
      if (wOk === null) {
        wp = new W0(window.URL.createObjectURL(new window.Blob(["postMessage(1)"], { type: "text/javascript" })));
        wp.onmessage = function () { wOk = true; try { wp.terminate(); } catch (e) {} };
        wp.onerror = function (e) { wOk = false; try { e.preventDefault(); } catch (e2) {} };
      }
    } catch (e6) { wOk = false; }
    W1 = function (u, o) {
      var k = null, d = null, plain;
      try { k = key(u); } catch (e) {}
      if (k === null) { return o === undefined ? new W0(u) : new W0(u, o); }
      try { d = bytes(k); } catch (e3) {}
      plain = d !== null && !(o && o.type === "module");
      if (plain && (wOk !== true || refuses(["worker-src", "child-src", "script-src", "default-src"], "blob:"))) { return standIn(d, o); }
      /* a worker starts from an address of the page's own place: a blob made from the file */
      try {
        if (d !== null) { u = window.URL.createObjectURL(new window.Blob([d.a], { type: /javascript|ecmascript/i.test(d.mime) ? d.mime : "text/javascript" })); }
        return o === undefined ? new W0(u) : new W0(u, o);
      } catch (e4) {
        if (!plain) { throw e4; }
        return standIn(d, o);
      }
    };
    /* Where a worker may not start from a blob (PowerPoint for Mac: "The operation is insecure"), the file runs
       in the page instead, behind the same two ends: the page posts to it and hears "message" from it, the file
       sees self, postMessage, onmessage, importScripts and close, and no window or document. Its work then takes
       its turns on the page's own thread. */
    function standIn(d, o) {
      var w = Object.create(W0.prototype), out = target(), inn = target(), alive = true, timers = [], scope = {}, seen = scope, id;
      function target() { try { return new window.EventTarget(); } catch (e) { return document.createElement("span"); } }
      function wire(obj, t, names) {
        var h = {};
        obj.addEventListener = function (a, b, c) { t.addEventListener(a, b, c); };
        obj.removeEventListener = function (a, b, c) { t.removeEventListener(a, b, c); };
        obj.dispatchEvent = function (e) { return t.dispatchEvent(e); };
        names.forEach(function (nm) {
          Object.defineProperty(obj, "on" + nm, { configurable: true, enumerable: true,
            get: function () { return h[nm] ? h[nm].f : null; },
            set: function (f) {
              if (h[nm]) { t.removeEventListener(nm, h[nm].g); h[nm] = null; }
              if (typeof f === "function") { h[nm] = { f: f, g: function (e) { return f.call(obj, e); } }; t.addEventListener(nm, h[nm].g); }
            } });
        });
      }
      function send(t, v) {
        try { if (typeof window.structuredClone === "function") { v = window.structuredClone(v); } } catch (e) {}
        setTimeout(function () {
          var e;
          if (!alive) { return; }
          try { e = new window.MessageEvent("message", { data: v }); } catch (x) { e = document.createEvent("MessageEvent"); e.initMessageEvent("message", false, false, v, "", "", null); }
          t.dispatchEvent(e);
        }, 0);
      }
      function fail(err) {
        var e;
        try { e = new window.ErrorEvent("error", { message: String((err && err.message) || err), error: err }); } catch (x) { e = document.createEvent("Event"); e.initEvent("error", false, false); }
        out.dispatchEvent(e);
        if (window.console && window.console.error) { window.console.error("[ppt-html] a worker file failed:", err); }
      }
      function stop() { var i; alive = false; for (i = 0; i < timers.length; i++) { window.clearTimeout(timers[i]); } timers = []; }
      function run(code) {
        id = "__ihW" + (++wn);
        window[id] = { s: seen, f: fail };
        try { runText("(function(self){try{with(self){" + code + "\n}}catch(e){window." + id + ".f(e);}}).call(window." + id + ".s,window." + id + ".s);"); }
        finally { try { delete window[id]; } catch (e) { window[id] = undefined; } }
      }
      wire(w, out, ["message", "messageerror", "error"]);
      wire(scope, inn, ["message", "messageerror", "error"]);
      /* self.performance, self.fetch, self.crypto ...: what the stand-in does not have itself is the page's */
      if (typeof window.Proxy === "function") {
        try {
          seen = new window.Proxy(scope, {
            has: function (t, k) { return k in t; },
            get: function (t, k) {
              var v;
              if (k in t) { return t[k]; }
              if (typeof k !== "string") { return undefined; }
              v = window[k];
              return typeof v === "function" && !("prototype" in v) ? v.bind(window) : v;
            }
          });
        } catch (e9) { seen = scope; }
      }
      w.postMessage = function (v) { send(inn, v); };
      w.terminate = stop;
      scope.self = seen; scope.globalThis = seen; scope.window = undefined; scope.document = undefined;
      scope.name = (o && o.name) || ""; scope.location = window.location; scope.navigator = window.navigator;
      scope.postMessage = function (v) { send(out, v); };
      scope.close = stop;
      scope.importScripts = function () {
        var i, k;
        for (i = 0; i < arguments.length; i++) {
          k = key(arguments[i]);
          if (k === null) { throw new Error("[ppt-html] importScripts: " + arguments[i] + " is not a file of this page"); }
          run(utf8(bytes(k).a));
        }
      };
      scope.setTimeout = function () { var t = window.setTimeout.apply(window, arguments); timers.push(t); return t; };
      scope.setInterval = function () { var t = window.setInterval.apply(window, arguments); timers.push(t); return t; };
      scope.clearTimeout = function (t) { window.clearTimeout(t); };
      scope.clearInterval = function (t) { window.clearInterval(t); };
      setTimeout(function () { if (alive) { run(utf8(d.a)); } }, 0);
      return w;
    }
    W1.prototype = W0.prototype; window.Worker = W1;
  }

  /* styles set by script */
  var SD = window.CSSStyleDeclaration && window.CSSStyleDeclaration.prototype, sp, ir, names, i0;
  if (SD) {
    sp = SD.setProperty;
    SD.setProperty = function (n, v, p) { try { v = css(v); } catch (e) {} return p === undefined ? sp.call(this, n, v) : sp.call(this, n, v, p); };
    names = ["cssText", "background", "backgroundImage", "borderImage", "borderImageSource", "listStyle", "listStyleImage", "mask", "maskImage", "webkitMask", "webkitMaskImage", "content", "cursor"];
    for (i0 = 0; i0 < names.length; i0++) { prop(window.CSSStyleDeclaration, names[i0], css); }
  }
  if (window.CSSStyleSheet && window.CSSStyleSheet.prototype.insertRule) {
    ir = window.CSSStyleSheet.prototype.insertRule;
    window.CSSStyleSheet.prototype.insertRule = function (t, n) { try { t = css(t); } catch (e) {} return n === undefined ? ir.call(this, t) : ir.call(this, t, n); };
  }

  /* markup that a script writes into the page (innerHTML, templates, cloned nodes) */
  function fix(el) {
    var t = tagOf(el), n, v, w;
    if (!t) { return; }
    if (el.__ihLoad === 1) { loaded(el); }
    if (TAGS[t]) {
      for (n in URLS) { v = el.getAttribute(n); if (v) { w = map(v); if (w !== v) { sa.call(el, n, w); } } }
      if (t === "img" || t === "source") { v = el.getAttribute("srcset"); if (v) { w = srcset(v); if (w !== v) { sa.call(el, "srcset", w); } } }
    }
    v = el.getAttribute("style");
    if (v && v.indexOf("url(") >= 0) { w = css(v); if (w !== v) { sa.call(el, "style", w); } }
    if (t === "style" && el.textContent && el.textContent.indexOf("url(") >= 0) { w = css(el.textContent); if (w !== el.textContent) { el.textContent = w; } }
  }
  function walk(node) {
    var all, i;
    if (!node || node.nodeType !== 1) { return; }
    fix(node);
    if (node.firstElementChild) { all = node.querySelectorAll("img,source,video,audio,script,link,embed,object,track,input,image,iframe,style,[style*='url(']"); for (i = 0; i < all.length; i++) { fix(all[i]); } }
  }
  /* el.style.backgroundImage = "url(img/a.png)": the browser offers no place to change that value on its way in, so
     the style attribute is watched and put right afterwards; only in a page that has pictures among its files */
  var watch = ["src", "href", "poster", "data", "srcset", "xlink:href"];
  for (k0 in F) { if (Object.prototype.hasOwnProperty.call(F, k0) && /^data:image\//.test(F[k0])) { watch.push("style"); break; } }
  if (window.MutationObserver) {
    try {
      new window.MutationObserver(function (list) {
        var i, j, r;
        for (i = 0; i < list.length; i++) {
          r = list[i];
          if (r.type === "attributes") { fix(r.target); }
          else { for (j = 0; j < r.addedNodes.length; j++) { walk(r.addedNodes[j]); } }
        }
      }).observe(document, { childList: true, subtree: true, attributes: true, attributeFilter: watch });
    } catch (e4) {}
  }
})();
