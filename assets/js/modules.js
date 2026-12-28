/* Module files of a page (import ... from "./util.js", import("./page.js")). The build gives every module file a
   name of its own ("ih-file/0/util.js") and writes an import map that leads from the name to the text of the file
   (cs\HtmlPrep.cs and page_prep.py, ModuleName). Where the browser uses that map nothing here does anything.
   The content block of PowerPoint for Mac does not use it: the block puts every script of the page in as a plain
   script (a module script is no module there and the import map is no import map), and a script that starts from
   a data: address is refused (measured 2026-12-08, 16.115.2), so a module script that imports a file did not run
   at all there. For such a place this code loads the modules itself: it takes the texts from window.__ihMap (the
   build writes the module files there a second time), turns every module into a function (imports become values
   that are waited for, exports become an object the importers read) and runs it as a script of the page's own
   text, which the policy lets through. window.__ihImport(name) stands where the page had import("./file.js").
   What a module turned into a function does not keep: a name that was imported keeps the value it had when the
   import was done (a module that assigns to an exported let later is seen through import * as only), and two
   module files that import each other get what the other has set up so far.
   It is put into a page only when the page has module files or module scripts, after the import map of the build.
   Block comments only: the build folds this file into one line. */
(function () {
  if (window.__ihImport) { return; }
  var dyn = window.__ihDyn, state = 0, testing = null, table = null, mods = {}, waits = {}, seq = 0, nonce = "";
  var WORD = /[A-Za-z0-9_$\u0080-\uffff]/, NAME = "[A-Za-z_$\\u0080-\\uffff][\\w$\\u0080-\\uffff]*";
  var AFTER = { "return": 1, "typeof": 1, "instanceof": 1, "in": 1, "of": 1, "new": 1, "delete": 1, "void": 1, "throw": 1, "case": 1, "do": 1, "else": 1, "yield": 1, "await": 1 };
  var R_META = /\s*\.\s*meta(?![\w$])/y, R_CALL = /\s*\(/y, R_SIDE = /\s*(["'])([^"'\n]*)\1/y;
  var R_FROM = /([\w$*{},\s\u0080-\uffff]*?)from\s*(["'])([^"'\n]*)\2/y, R_ATTR = /\s*(?:with|assert)\s*\{[^}]*\}/y, R_SEMI = /[ \t]*;/y;
  var R_DEFAULT = /\s+default(?![\w$])/y, R_DECL = new RegExp("\\s*(?:async\\s+)?(function|class)(?![\\w$])\\s*\\*?\\s*(" + NAME + ")?", "y");
  var R_VAR = /\s*(const|let|var)(?![\w$])/y, R_LIST = /\s*\{([^}]*)\}/y, R_FROM2 = /\s*from\s*(["'])([^"'\n]*)\1/y;
  var R_STAR = new RegExp("\\s*\\*\\s*(?:as\\s+(" + NAME + ")\\s*)?from\\s*([\"'])([^\"'\\n]*)\\2", "y"), R_NAME = new RegExp("^" + NAME + "$");
  try { nonce = document.currentScript ? (document.currentScript.nonce || document.currentScript.getAttribute("nonce") || "") : ""; } catch (e0) {}
  window.__ihMods = {};
  function q(s) { return JSON.stringify(String(s)); }
  function trim(s) { return String(s).replace(/^\s+|\s+$/g, ""); }
  function full(u) { try { return new URL(String(u), document.baseURI).href; } catch (e) { return String(u); } }

  /* the first place, outside brackets and quotes, of one of the characters; -1 when there is none */
  function first(t, chars, from) {
    var d = 0, x = from || 0, c;
    for (; x < t.length; x++) {
      c = t.charAt(x);
      if (c === "\"" || c === "'" || c === "`") { x = t.indexOf(c, x + 1); if (x < 0) { return -1; } continue; }
      if (c === "{" || c === "(" || c === "[") { d++; }
      else if (c === "}" || c === ")" || c === "]") { d--; }
      else if (d === 0 && chars.indexOf(c) >= 0) { return x; }
    }
    return -1;
  }
  function cut(t, ch) {
    var parts = [], a = 0, p;
    while ((p = first(t, ch, a)) >= 0) { parts.push(t.slice(a, p)); a = p + 1; }
    parts.push(t.slice(a));
    return parts;
  }
  /* "a, b as c" -> [["a", "a"], ["b", "c"]] */
  function list(t) {
    var out = [], p = t.split(","), x, it, m;
    for (x = 0; x < p.length; x++) {
      it = trim(p[x]);
      if (!it) { continue; }
      m = /^(\S+)\s+as\s+(\S+)$/.exec(it);
      out.push(m ? [m[1], m[2]] : [it, it]);
    }
    return out;
  }
  /* the names that { a, b: c, d = 1, ...e } or [a, , b] declares */
  function pattern(t, names) {
    var obj = t.charAt(0) === "{", items = cut(t.slice(1, -1), ","), x, it, p;
    for (x = 0; x < items.length; x++) {
      it = trim(items[x]);
      if (it.slice(0, 3) === "...") { it = trim(it.slice(3)); }
      p = first(it, obj ? ":=" : "=");
      if (p >= 0 && it.charAt(p) === ":") { it = trim(it.slice(p + 1)); p = first(it, "="); }
      if (p >= 0) { it = trim(it.slice(0, p)); }
      if (it.charAt(0) === "{" || it.charAt(0) === "[") { pattern(it, names); }
      else if (R_NAME.test(it)) { names.push(it); }
    }
  }

  /* a module's text -> the text of a function body: head (what is exported, then the imports), body, and the
     names of the modules it imports */
  function transform(code) {
    var n = code.length, pc = "", pw = "", heads = [], clean = null, i = 0, depth = 0, c, j, w, e, edits = {}, gets = [], pre = [], statics = [], count = 0, keys, out, last;
    function at(re, p) { if (clean === null) { clean = code; clean = blank(); } re.lastIndex = p; return re.exec(clean); }
    function blank() {
      var out = "", p = 0, e2, ch, d, keep = [pc, pw, heads];
      pc = ";"; pw = ""; heads = [];
      while (p < n) {
        ch = code.charAt(p); d = code.charAt(p + 1); e2 = step(p);
        out += ch === "/" && (d === "/" || d === "*") ? code.slice(p, e2).replace(/[^\n]/g, " ") : code.slice(p, e2);
        p = e2;
      }
      pc = keep[0]; pw = keep[1]; heads = keep[2];
      return out;
    }
    function edit(a, b, text) { edits[a] = [b, text + code.slice(a, b).replace(/[^\n]/g, "")]; }
    function get(name, value) { gets.push(q(name) + ":function(){return " + value + ";}"); }
    function imp(spec) { var v = "__ihM" + (count++); statics.push(spec); pre.push("const " + v + "=await __ihS(" + q(spec) + ");"); return v; }
    function valueLike() { return pc === "a" ? !AFTER.hasOwnProperty(pw) : (pc === "\"" || pc === "/re" || pc === ")" || pc === "]"); }
    function str(p, quote) {
      var ch;
      p++;
      while (p < n) { ch = code.charAt(p); if (ch === "\\") { p += code.charAt(p + 1) === "\r" && code.charAt(p + 2) === "\n" ? 3 : 2; continue; } if (ch === quote) { return p + 1; } if (ch === "\n") { return p; } p++; }
      return n;
    }
    function tpl(p) {
      var ch;
      p++;
      while (p < n) {
        ch = code.charAt(p);
        if (ch === "\\") { p += 2; continue; }
        if (ch === "`") { return p + 1; }
        if (ch === "$" && code.charAt(p + 1) === "{") { p = group(p + 2); continue; }
        p++;
      }
      return n;
    }
    function rx(p) {
      var ch, cls = false;
      p++;
      while (p < n) {
        ch = code.charAt(p);
        if (ch === "\\") { p += 2; continue; }
        if (ch === "\n") { return p; }
        if (ch === "[") { cls = true; } else if (ch === "]") { cls = false; }
        else if (ch === "/" && !cls) { p++; while (p < n && /[a-z]/i.test(code.charAt(p))) { p++; } return p; }
        p++;
      }
      return n;
    }
    /* the place after what starts at p: a comment, a text in quotes, a regular expression, a word, one character */
    function step(p) {
      var ch = code.charAt(p), d, e2;
      if (ch === "/") {
        d = code.charAt(p + 1);
        if (d === "/") { e2 = code.indexOf("\n", p); return e2 < 0 ? n : e2; }
        if (d === "*") { e2 = code.indexOf("*" + "/", p + 2); return e2 < 0 ? n : e2 + 2; }
        if (!valueLike()) { e2 = rx(p); pc = "/re"; pw = ""; return e2; }
        pc = "/"; pw = ""; return p + 1;
      }
      if (ch === "\"" || ch === "'") { e2 = str(p, ch); pc = "\""; pw = ""; return e2; }
      if (ch === "`") { e2 = tpl(p); pc = "\""; pw = ""; return e2; }
      if (WORD.test(ch)) {
        e2 = p + 1;
        while (e2 < n && WORD.test(code.charAt(e2))) { e2++; }
        if (pc !== "." && code.slice(p, e2) === "import" && at(R_META, e2)) { edit(p, R_META.lastIndex, "__ihMeta"); pc = "a"; pw = ""; return R_META.lastIndex; }
        pw = pc === "." ? "" : code.slice(p, e2); pc = "a";
        return e2;
      }
      if (/\s/.test(ch)) { return p + 1; }
      if ((ch === "+" || ch === "-") && code.charAt(p + 1) === ch) { if (!valueLike()) { pc = ch; pw = ""; } return p + 2; }
      if (ch === "(") { heads.push(pc === "a" && (pw === "if" || pw === "while" || pw === "for" || pw === "with")); }
      else if (ch === ")" && heads.pop()) { ch = "("; }
      pc = ch; pw = "";
      return p + 1;
    }
    /* the place after the bracket that closes the one before p */
    function group(p) {
      var d = 0, ch;
      while (p < n) {
        ch = code.charAt(p);
        if (ch === "{" || ch === "(" || ch === "[") { d++; }
        else if (ch === "}" || ch === ")" || ch === "]") { if (d === 0) { pc = ch; pw = ""; return p + 1; } d--; }
        p = step(p);
      }
      return n;
    }
    /* at a line end outside brackets: is the statement over? */
    function ends(p) {
      var ch, e2;
      if (pc === "a") { if (AFTER.hasOwnProperty(pw)) { return false; } }
      else if (pc !== "\"" && pc !== "/re" && pc !== ")" && pc !== "]" && pc !== "}") { return false; }
      while (p < n) {
        ch = code.charAt(p);
        if (/\s/.test(ch)) { p++; continue; }
        if (ch === "/" && code.charAt(p + 1) === "/") { p = code.indexOf("\n", p); if (p < 0) { return true; } continue; }
        if (ch === "/" && code.charAt(p + 1) === "*") { p = code.indexOf("*" + "/", p + 2); if (p < 0) { return true; } p += 2; continue; }
        break;
      }
      if (p >= n) { return true; }
      if ("=,+-*/%&|^<>?:.([`".indexOf(ch) >= 0) { return false; }
      if (WORD.test(ch)) { e2 = p + 1; while (e2 < n && WORD.test(code.charAt(e2))) { e2++; } ch = code.slice(p, e2); return !(ch === "in" || ch === "instanceof"); }
      return true;
    }
    /* the names that the declaration after const, let or var declares */
    function declared(p) {
      var names = [], want = true, d = 0, ch, e2;
      pc = ";"; pw = "";
      while (p < n) {
        ch = code.charAt(p);
        if (/\s/.test(ch)) { if (ch === "\n" && d === 0 && !want && ends(p)) { break; } p++; continue; }
        if (ch === "/" && (code.charAt(p + 1) === "/" || code.charAt(p + 1) === "*")) { p = step(p); continue; }
        if (want) {
          if (ch === "{" || ch === "[") { e2 = group(p + 1); if (clean === null) { clean = code; clean = blank(); } pattern(clean.slice(p, e2), names); p = e2; pc = "]"; pw = ""; want = false; continue; }
          if (!WORD.test(ch)) { break; }
          e2 = p + 1;
          while (e2 < n && WORD.test(code.charAt(e2))) { e2++; }
          names.push(code.slice(p, e2)); p = e2; pc = "a"; pw = ""; want = false;
          continue;
        }
        if (d === 0 && ch === ";") { break; }
        if (d === 0 && ch === ",") { want = true; pc = ","; pw = ""; p++; continue; }
        if (ch === "{" || ch === "(" || ch === "[") { d++; }
        else if (ch === "}" || ch === ")" || ch === "]") { if (d === 0) { break; } d--; }
        p = step(p);
      }
      return names;
    }
    function tail(p) {
      if (at(R_ATTR, p)) { p = R_ATTR.lastIndex; }
      if (at(R_SEMI, p)) { p = R_SEMI.lastIndex; }
      return p;
    }
    function doImport(a, b) {
      var m = at(R_SIDE, b), v, t, m2, end;
      if (m) { imp(m[2]); end = R_SIDE.lastIndex; }
      else {
        m = at(R_FROM, b);
        if (!m) { return -1; }
        end = R_FROM.lastIndex; v = imp(m[3]); t = m[1];
        m2 = /\{([^}]*)\}/.exec(t);
        if (m2) { list(m2[1]).forEach(function (p) { pre.push("let " + p[1] + "=__ihL(" + v + "," + q(p[0]) + "," + q(m[3]) + ",function(__ihV){" + p[1] + "=__ihV;});"); }); t = t.replace(m2[0], " "); }
        m2 = new RegExp("\\*\\s*as\\s+(" + NAME + ")").exec(t);
        if (m2) { pre.push("const " + m2[1] + "=" + v + ";"); t = t.replace(m2[0], " "); }
        m2 = new RegExp(NAME).exec(t);
        if (m2) { pre.push("let " + m2[0] + "=__ihL(" + v + ",\"default\"," + q(m[3]) + ",function(__ihV){" + m2[0] + "=__ihV;});"); }
      }
      end = tail(end);
      edit(a, end, "");
      return end;
    }
    function doExport(a, b) {
      var m = at(R_DEFAULT, b), end, d, f, v;
      if (m) {
        end = R_DEFAULT.lastIndex; d = at(R_DECL, end);
        if (d && d[2] && !(d[1] === "class" && d[2] === "extends")) { get("default", d[2]); edit(a, end, ""); return end; }
        if (d) { f = R_DECL.lastIndex - (d[2] ? d[2].length : 0); get("default", "__ihDefault"); edit(a, end, ""); edits[f] = [f, " __ihDefault "]; return end; }
        get("default", "__ihDefault"); edit(a, end, "var __ihDefault=");
        return end;
      }
      d = at(R_DECL, b);
      if (d && d[2]) { get(d[2], d[2]); edit(a, b, ""); return b; }
      d = at(R_VAR, b);
      if (d) { edit(a, b, ""); declared(R_VAR.lastIndex).forEach(function (nm) { get(nm, nm); }); return b; }
      d = at(R_LIST, b);
      if (d) {
        end = R_LIST.lastIndex; f = at(R_FROM2, end);
        if (f) { end = R_FROM2.lastIndex; v = imp(f[2]); list(d[1]).forEach(function (p) { get(p[1], v + "[" + q(p[0]) + "]"); }); }
        else { list(d[1]).forEach(function (p) { get(p[1], p[0]); }); }
        end = tail(end);
        edit(a, end, "");
        return end;
      }
      d = at(R_STAR, b);
      if (d) {
        end = R_STAR.lastIndex; v = imp(d[3]);
        if (d[1]) { get(d[1], v); } else { pre.push("__ihStar(" + v + ");"); }
        end = tail(end);
        edit(a, end, "");
        return end;
      }
      return -1;
    }
    while (i < n) {
      c = code.charAt(i);
      if (WORD.test(c) && pc !== ".") {
        j = i + 1;
        while (j < n && WORD.test(code.charAt(j))) { j++; }
        w = code.slice(i, j); e = -1;
        if (w === "import") { if (depth === 0 && !at(R_META, j) && !at(R_CALL, j)) { e = doImport(i, j); } }
        else if (w === "export" && depth === 0) { e = doExport(i, j); }
        if (e >= 0) { i = e; pc = ";"; pw = ""; continue; }
      }
      if (c === "{" || c === "(" || c === "[") { depth++; }
      else if (c === "}" || c === ")" || c === "]") { depth--; }
      i = step(i);
    }
    keys = Object.keys(edits).map(Number).sort(function (a, b) { return a - b; });
    out = ""; last = 0;
    keys.forEach(function (a) { if (a < last) { return; } out += code.slice(last, a) + edits[a][1]; last = edits[a][0]; });
    out += code.slice(last);
    return { head: "__ihX({" + gets.join(",") + "});" + pre.join(""), body: out, statics: statics };
  }

  /* the module files: name -> data: address. The build writes them a second time as window.__ihMap, because the
     content block does not keep the import map as an import map; the import map(s) are read as well */
  function sources() {
    var out = {}, all = document.querySelectorAll("script[type=\"importmap\"]"), x, j, k;
    function take(o) { for (k in o) { if (Object.prototype.hasOwnProperty.call(o, k) && k.indexOf("ih-file/") === 0 && !(k in out)) { out[k] = o[k]; } } }
    if (window.__ihMap && typeof window.__ihMap === "object") { take(window.__ihMap); }
    for (x = 0; x < all.length; x++) {
      try { j = JSON.parse(all[x].textContent).imports || {}; } catch (e) { j = {}; }
      take(j);
    }
    return out;
  }
  function read(uri) {
    var m = /^data:([^;,]*)((?:;[^;,]*)*),([\s\S]*)$/.exec(String(uri)), b, a, x;
    if (!m) { return null; }
    if (!/;base64$/i.test(m[2])) { try { return { mime: m[1], text: decodeURIComponent(m[3]) }; } catch (e) { return { mime: m[1], text: unescape(m[3]) }; } }
    b = window.atob(m[3]); a = new Uint8Array(b.length);
    for (x = 0; x < b.length; x++) { a[x] = b.charCodeAt(x); }
    return { mime: m[1], text: new window.TextDecoder("utf-8").decode(a) };
  }
  function space() {
    var ns = Object.create(null);
    try { Object.defineProperty(ns, Symbol.toStringTag, { value: "Module" }); } catch (e) {}
    return ns;
  }
  function define(ns, g) { Object.keys(g).forEach(function (k) { Object.defineProperty(ns, k, { enumerable: true, configurable: true, get: g[k] }); }); }
  function star(ns, o) {
    Object.keys(o).forEach(function (k) {
      if (k !== "default" && !Object.prototype.hasOwnProperty.call(ns, k)) { Object.defineProperty(ns, k, { enumerable: true, configurable: true, get: function () { return o[k]; } }); }
    });
  }
  function exec(name, t, ns) {
    var id = "m" + (++seq), s = document.createElement("script"), f;
    if (nonce) { s.setAttribute("nonce", nonce); }
    s.textContent = "window.__ihMods." + id + "=async function(__ihX,__ihS,__ihStar,__ihMeta,__ihL){\"use strict\";" + t.head + "\n" + (window.__ihCode ? window.__ihCode(t.body) : t.body) + "\n};";
    (document.head || document.documentElement).appendChild(s);
    if (s.parentNode) { s.parentNode.removeChild(s); }
    f = window.__ihMods[id];
    delete window.__ihMods[id];
    if (typeof f !== "function") { return Promise.reject(new Error("[ppt-html] the module " + name + " could not be read (the error before this one says where)")); }
    return f(function (g) { define(ns, g); }, function (spec) { return wait(name, spec); }, function (o) { star(ns, o); }, { url: full(name) }, function (from, key, spec, set) {
      var m = mods[spec];
      try { return from[key]; }
      catch (e) { if (!m || m.done) { throw e; } m.promise.then(function () { set(m.ns[key]); }, function () {}); return undefined; }
    });
  }
  /* an import of one module by another: while it waits, waits[] says who waits for whom, so that two files that
     import each other do not wait for each other for ever */
  function wait(from, spec) {
    waits[from] = spec;
    return load(spec, from).then(function (ns) { waits[from] = null; return ns; }, function (e) { waits[from] = null; throw e; });
  }
  function load(name, from) {
    var m = mods[name], x, guard = 0, src;
    if (m) {
      if (from && !m.done) {
        x = name;
        while (x && guard++ < 1000) {
          if (x === from) {
            if (window.console && window.console.warn) { window.console.warn("[ppt-html] " + from + " and " + name + " import each other: " + from + " gets what " + name + " has set up so far"); }
            return Promise.resolve(m.ns);
          }
          x = waits[x];
        }
      }
      return m.promise;
    }
    if (table === null) { table = sources(); }
    if (!Object.prototype.hasOwnProperty.call(table, name)) { return dyn(name); }
    m = mods[name] = { ns: space(), done: false, promise: null };
    try {
      src = read(table[name]);
      if (!src) { throw new Error("[ppt-html] the module " + name + " is not inside the page"); }
      if (/json/i.test(src.mime)) { src = JSON.parse(src.text); define(m.ns, { "default": function () { return src; } }); m.promise = Promise.resolve(); }
      else if (/javascript|ecmascript/i.test(src.mime)) { m.promise = exec(name, transform(src.text), m.ns); }
      else { throw new Error("[ppt-html] the module " + name + " is neither a script nor JSON (" + src.mime + ")"); }
    } catch (e) { m.promise = Promise.reject(e); }
    m.promise = m.promise.then(function () { m.done = true; return m.ns; });
    return m.promise;
  }
  function report(e) {
    if (window.console && window.console.error) { window.console.error("[ppt-html] a module script of the page did not run:", e); }
    setTimeout(function () { throw e; }, 0);
  }
  /* The module scripts of the page that did not run by themselves. The build starts every one of them with a
     mark, a comment with a number and "import.meta;", which is nothing in a module and an error anywhere else.
     Two kinds of places leave a module script undone:
     - the script is still a module script but imports a file of the page that the place does not load (the import
       map is not used, or scripts from data: are refused): the scripts that import such a file are run here;
     - the place has made a plain script out of it (the content block of PowerPoint puts the page's scripts in as
       text/javascript, measured 2026-12-08): the mark has stopped it as a whole, and every such script is run
       here, in the order of the page, as the modules they are. */
  var chain = Promise.resolve(), ran = 0, done = {}, MARK = /^\s*\/\*ih-m(\d+)\*\/import\.meta;/;
  function entries() {
    var all = document.querySelectorAll("script"), x;
    function one(el) {
      var code, t, local = false, y, m, mod;
      if (el.__ihRan || el.getAttribute("src")) { return; }
      code = el.textContent;
      m = MARK.exec(code);
      mod = String(el.getAttribute("type") || "").toLowerCase() === "module";
      if (!m && !mod) { return; }
      el.__ihRan = true;
      if (m && done[m[1]]) { return; }
      if (mod && code.indexOf("ih-file/") < 0) { return; }
      try { t = transform(code); } catch (e) { report(e); return; }
      if (mod) {
        for (y = 0; y < t.statics.length; y++) { if (t.statics[y].indexOf("ih-file/") === 0) { local = true; } }
        if (!local) { return; }
      }
      if (m) { done[m[1]] = true; }
      ran++;
      chain = chain.then(function () { return exec("#script" + ran, t, space()); }).then(null, report);
    }
    for (x = 0; x < all.length; x++) { one(all[x]); }
  }
  /* does the browser load a module of the import map by itself? Asked once, after the import map was read */
  function test() {
    var early = document.readyState === "loading";
    if (!testing) {
      testing = new Promise(function (answer) {
        /* a page without module files has nothing to ask for: only its marked scripts are looked at */
        if (!window.__ihMap) { answer(false); return; }
        try { dyn("ih-file/ok").then(function () { answer(true); }, function () { answer(false); }); } catch (e) { answer(false); }
      }).then(function (ok) {
        /* a "no" while the page is still being read is not the last word: an import map of the page's own may
           stand further down */
        if (!ok && early) { testing = null; return false; }
        state = ok ? 1 : 2;
        return ok;
      });
    }
    return testing;
  }
  window.__ihImport = function (spec, more) {
    var p;
    spec = String(spec);
    if (typeof dyn !== "function") { return Promise.reject(new Error("[ppt-html] this browser has no import()")); }
    if (state === 2) { return load(spec); }
    try { p = more !== undefined && typeof window.__ihDyn2 === "function" ? window.__ihDyn2(spec, more) : dyn(spec); } catch (e) { p = Promise.reject(e); }
    if (state === 1) { return p; }
    return p.then(null, function (e) { return test().then(function (ok) { if (ok) { throw e; } return load(spec); }); });
  };
  window.__ihModule = { transform: transform, state: function () { return state; }, ran: function () { return ran; } };
  if (typeof dyn !== "function") { return; }
  /* scripts that the place puts into the page later are looked at when they arrive */
  function watch() {
    var mo;
    if (!window.MutationObserver) { return; }
    try {
      mo = new window.MutationObserver(function (list) {
        var x, y, a;
        for (x = 0; x < list.length; x++) {
          a = list[x].addedNodes;
          for (y = 0; y < a.length; y++) { if (a[y].nodeType === 1 && String(a[y].nodeName).toLowerCase() === "script") { setTimeout(entries, 0); return; } }
        }
      });
      mo.observe(document.documentElement, { childList: true, subtree: true });
      setTimeout(function () { mo.disconnect(); }, 60000);
    } catch (e) {}
  }
  function start() { test().then(function (ok) { if (!ok) { entries(); setTimeout(entries, 300); setTimeout(entries, 1500); watch(); } }); }
  if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", start); } else { setTimeout(start, 0); }
})();
