/* Modules of a page: import ... from "./util.js", import("./page.js"). The build gives every module file a name of its own
   ("ih-file/0/util.js") and an import map that leads from the name to the text of the file (page_prep.py). Where the browser uses
   that map this only passes import() on. PowerPoint for Mac makes a plain script of every script of a page and refuses those with
   a data: address. There this loads the modules itself: each becomes a function, run as a script of the page's own text, in the
   order in which modules run. What a module imports by name is a copy, except where it can change later (export let) or where two
   files import each other: those names are looked up each time they are used (with). */
(() => {
  if (window.__ihImport) return;
  const { Map, Set } = window, doc = document, table = window.__ihMap || {}, q = JSON.stringify, inside = name => Object.hasOwn(table, name);
  const re = (s, ...v) => new RegExp(String.raw(s, ...v), "y"), W = String.raw`\w$\u0080-\uffff`, NAME = String.raw`[A-Za-z_$\u0080-\uffff][${W}]*`, END = `(?![${W}])`;
  const TAIL = String.raw`(?:\s*(?:with|assert)\s*\{[^}]*\})?(?:[ \t]*;)?`, THING = String.raw`(?:(?:async\s+)?function${END}\s*\*?|class${END})\s*`;
  const IMPORT = re`import\s*(?:(?:(${NAME})\s*,?\s*)?(?:\*\s*as\s+(${NAME})\s*|\{([^}]*)\}\s*)?from\s*)?(["'])([^"'\n]*)\4${TAIL}`;
  const DEFAULT = re`export\s+default${END}\s*`, NAMELESS = re`${THING}((?!extends${END})${NAME})?`, NAMED = re`export\s+${THING}(${NAME})`, LET = re`export\s+(?:const|let|var)${END}`, BOUND = re`\s*(?:(${NAME})|[[{])`;
  const LIST = re`export\s*\{([^}]*)\}(?:\s*from\s*(["'])([^"'\n]*)\2)?${TAIL}`, STAR = re`export\s*\*\s*(?:as\s+(\S+)\s+)?from\s*(["'])([^"'\n]*)\2${TAIL}`;
  // after these words no value has ended: a "/" starts a regular expression, a new line goes on with the statement
  const OPEN = new Set("return typeof instanceof in of new delete void throw case do else yield await const let var export default extends".split(" "));
  const JUMP = /[^\/"'`(){}[\]]*/y, REGEX = /(?:[^\\\/[\n]|\\.|\[(?:[^\]\\\n]|\\.)*\])+\/[a-z]*/iy, TEMPLATE = /[^\\`$]*(?:(?:\\[^]|\$(?!\{))[^\\`$]*)*/y;
  const TEXT = { '"': /[^"\\\n]*(?:\\(?:\r\n|[^])[^"\\\n]*)*"?/y, "'": /[^'\\\n]*(?:\\(?:\r\n|[^])[^'\\\n]*)*'?/y };

  // The text of a module -> what it uses (names of modules), what it imports (names: [local name, which module, name there]), what
  // it exports (gives: getters; own, again, stars, fixed: where each comes from and whether it stays), and its body as a function has it.
  const transform = code => {
    const n = code.length, meta = code.includes("import.meta"), open = [], shut = new Map(), plain = [], edits = [], marks = [], stops = [], fixed = new Set();
    let p = 0, from = 0, last = ";", line = false, constant = false, k = 0;
    const after = (r, at) => { r.lastIndex = at; r.exec(code); return r.lastIndex; };
    const value = () => new RegExp(`[${W}"\\])]$`).test(last) && !OPEN.has(last);
    const word = (a, b) => {            // what stands last between a and b: a word or a sign
      const t = code.slice(a, b).replace(/(?:\s|\+\+|--)+$/, ""), w = /[\w$\u0080-\uffff]*$/.exec(t)[0], before = t.at(-w.length - 1);
      if (t) last = w ? before === "." ? "x" : w : /\d\.$/.test(t) ? "0" : t.at(-1);
    };
    const template = () => { p = after(TEMPLATE, p); if (code[p] === "$") { open.push("`"); p += 2; last = "("; } else { p++; last = '"'; } };
    while (p < n) {
      const a = p, b = after(JUMP, p), part = code.slice(a, b), c = code[b];
      if (meta && part.includes("import")) for (const m of part.matchAll(/(?<![\w$.])import\.meta(?![\w$])/g)) edits.push([a + m.index, a + m.index + 11, "__ihMeta"]);
      if (!open.length) for (const m of part.matchAll(/(\n)|([\w$\u0080-\uffff]+)|\+\+|--|\S/g)) {
        const [t, end, w] = m, at = a + m.index;
        if (end) line = true;
        else if (t.length === 2 && !w || t === "*" && last === "function" || t === "." && /^\d+$/.test(last)) continue;
        else {
          if (t === "," || t === ";" || line && w && (last === "}" || value()) && w !== "in" && w !== "instanceof") { stops.push([at, t === ","]); constant &&= t === ","; }
          if (w && last !== "." && (w === "import" || w === "export")) marks.push(at);
          if (w && (last === "const" || last === "function" || last === "class" || constant && last === ",")) fixed.add(w);
          if (w === "const") constant = true;
          last = w && last === "." ? "x" : t;
          line = false;
        }
      } else if (c === "/") word(a, b);
      p = b + 1;
      if (c !== "/" || !/[\/*]/.test(code[p])) line = false;
      if (c === "/") {
        const note = code[p] === "/" ? code.indexOf("\n", p) : code[p] === "*" ? code.indexOf("*/", p + 1) + 2 : 0;
        if (code[p] === "/" || code[p] === "*") {
          p = note > 1 ? note : n;
          plain.push(code.slice(from, b), " ".repeat(p - b));
          from = p;
        } else if (!value() || last === ")" && /(?:^|[^.\w$])(?:if|while|for|with)\s*$/.test(code.slice(Math.max(0, k - 12), k))) { p = Math.max(p, after(REGEX, p)); last = '"'; }
        else last = c;
      } else if (c === '"' || c === "'") { p = after(TEXT[c], p); last = '"'; }
      else if (c === "`") template();
      else if (c === "(" || c === "[" || c === "{") { open.push(b); last = c; }
      else if (c) {
        k = open.pop();                 // k: where the bracket was opened that ends here
        if (k === "`") template(); else { if (!open.length) shut.set(k, b); last = c; }
      }
    }
    const text = plain.join("") + code.slice(from), uses = [], names = [], gives = [], stars = [], own = {}, again = {};      // text: the comments are blank
    const find = (r, at) => { r.lastIndex = at; return r.exec(text); }, bare = s => s.replace(/^["']|["']$/g, ""), use = name => uses.push(name) - 1;
    const cut = (a, b, put = "") => edits.push([a, b, put + code.slice(a, b).replace(/[^\n]/g, "")]);
    const give = (name, local) => { own[name] = local; gives.push(`${q(name)}:()=>${local}`); };
    const list = t => t.split(",").map(x => x.trim()).filter(Boolean).map(x => x.split(/\s+as\s+/)).map(([a, b = a]) => [bare(a), bare(b)]);
    const bound = p => {                // the names that const, let or var declares
      const all = [];
      for (let m; m = find(BOUND, p);) {
        const end = BOUND.lastIndex;
        if (m[1]) all.push(m[1]);
        else all.push(...text.slice(end, shut.get(end - 1)).replace(/=(?!>)[^,}\]]*/g, "").match(/(?<![\w$\u0080-\uffff"']|[^.]\.)[A-Za-z_$\u0080-\uffff][\w$\u0080-\uffff]*(?![\w$\u0080-\uffff"']|\s*:)/g) || []);
        while (stops[k]?.[0] < end) k++;
        if (!stops[k]?.[1]) break;
        p = stops[k][0] + 1;
      }
      return all;
    };
    k = 0;
    for (const a of marks) {
      let m;
      if (m = find(IMPORT, a)) {
        const i = use(m[5]);
        if (m[1]) names.push([m[1], i, "default"]);
        if (m[2]) names.push([m[2], i, "*"]);
        if (m[3]) for (const [there, here] of list(m[3])) names.push([here, i, there]);
        cut(a, IMPORT.lastIndex);
      } else if (find(DEFAULT, a)) {
        const b = DEFAULT.lastIndex, thing = find(NAMELESS, b), name = thing?.[1] || "__ihDefault";
        cut(a, b, thing ? "" : "const __ihDefault=");
        if (thing && !thing[1]) edits.push([NAMELESS.lastIndex, NAMELESS.lastIndex, " __ihDefault "]);
        give("default", name);
        fixed.add(name);
      } else if (m = find(NAMED, a)) { give(m[1], m[1]); cut(a, a + 6); }
      else if (find(LET, a)) { for (const name of bound(LET.lastIndex)) give(name, name); cut(a, a + 6); }
      else if (m = find(LIST, a)) {
        const i = m[2] ? use(m[3]) : -1;
        for (const [there, here] of list(m[1])) if (i < 0) give(here, there); else { again[here] = [i, there]; gives.push(`${q(here)}:()=>__ih${i}[${q(there)}]`); }
        cut(a, LIST.lastIndex);
      } else if (m = find(STAR, a)) {
        const i = use(m[3]);
        if (m[1]) gives.push(`${q(bare(m[1]))}:()=>__ih${i}`); else stars.push(i);
        cut(a, STAR.lastIndex);
      }
    }
    let body = "", at = 0;
    for (const [a, b, put] of edits.sort((x, y) => x[0] - y[0])) if (a >= at) { body += code.slice(at, a) + put; at = b; }
    return { uses, names, gives: gives.join(), own, again, stars, fixed, body: body + code.slice(at) };
  };

  // ---- the modules that are loaded here: name -> { ns: what importers read, ready: when it has run }
  const mods = new Map(), waits = new Map(), read = new Map(), space = () => Object.create(null, { [Symbol.toStringTag]: { value: "Module" } });
  const leads = (x, to) => { while (x && x !== to) x = waits.get(x); return !!x; };          // does x wait for "to"?
  const file = name => {
    if (!read.has(name)) {
      const [, kind, data] = /^data:([^;,]*)[^,]*,([^]*)$/.exec(table[name]), s = atob(data), a = new Uint8Array(s.length);
      for (let i = 0; i < a.length; i++) a[i] = s.charCodeAt(i);
      const text = new TextDecoder().decode(a);
      read.set(name, /javascript/.test(kind) ? transform(text) : { value: /json/.test(kind) ? JSON.parse(text) : new CSSStyleSheet() });
      if (/css/.test(kind)) read.get(name).value.replaceSync(text);
    }
    return read.get(name);
  };
  // can what a module exports under this name change later?
  const loose = (name, key, deep = 20) => {
    const t = deep && inside(name) && file(name);
    if (!t || !t.own) return false;
    const local = t.own[key], got = t.again[key] || local && t.names.find(x => x[0] === local)?.slice(1);
    if (got) return loose(t.uses[got[0]], got[1], deep - 1);
    if (!local) return t.stars.some(i => loose(t.uses[i], key, deep - 1));
    const x = local.replace(/\$/g, "\\$&");
    return !t.fixed.has(local) && new RegExp(String.raw`(?<![${W}.]|(?:let|var)\s+)${x}\s*(?:=(?![=>])|(?:[-+%&|^/*]|\*\*|<<|>>>?|&&|\|\||\?\?)=|\+\+|--)|(?:\+\+|--)\s*${x}${END}`).test(t.body);
  };
  const define = (ns, key, get) => Object.defineProperty(ns, key, { enumerable: true, configurable: true, get });
  let count = 0;
  const run = async (name, t, ns) => {
    const id = "m" + ++count, late = t.uses.map(u => leads(u, name)), live = Object.create(null);
    const take = t.names.map(([local, i, key]) => {
      if (key === "*") return `const ${local}=__ih${i};`;
      if (!late[i] && !loose(t.uses[i], key)) return `const ${local}=__ih${i}[${q(key)}];`;
      define(live, local, () => mods.get(t.uses[i]).ns[key]);
      return "";
    });
    const f = `async function(__ihX,__ihS,__ihMeta){"use strict";__ihX({${t.gives}});${t.uses.map((u, i) => `const __ih${i}=await __ihS(${i});`).join("")}${take.join("")}\n${(window.__ihCode || String)(t.body)}\n}`;
    const s = doc.createElement("script");
    s.textContent = `window.__ihMods.${id}=${take.includes("") ? `function(__ihW){with(__ihW)return ${f}}` : `()=>${f}`}`;
    doc.documentElement.append(s);
    s.remove();
    const make = window.__ihMods[id];
    if (!make) throw new Error(`[ppt-html] the module ${name} could not be read (the error before this one says where)`);
    delete window.__ihMods[id];
    await make(live)(g => { for (const key in g) define(ns, key, g[key]); }, async i => {
      const u = t.uses[i];
      if (!late[i]) waits.set(name, u);
      const other = late[i] ? mods.get(u).ns : await load(u).finally(() => waits.delete(name));
      if (t.stars.includes(i)) for (const key of Object.keys(other)) if (key !== "default" && !(key in ns)) define(ns, key, () => other[key]);
      return other;
    }, { url: full(name) });
  };
  const full = u => { try { return new URL(u, doc.baseURI).href; } catch { return u; } };
  const load = name => {
    if (!inside(name)) return import(name);
    let m = mods.get(name);
    if (!m) {
      mods.set(name, m = { ns: space() });
      m.ready = (async () => { const t = file(name); if (t.uses) await run(name, t, m.ns); else define(m.ns, "default", () => t.value); return m.ns; })();
    }
    return m.ready;
  };

  // ---- Does the browser load the files of the import map? window.__ihImport stands where the page had import("./file.js").
  const mine = window.__ihMap ? import("ih-file/ok").then(() => false, () => true) : Promise.resolve(true);
  window.__ihMods = {};
  window.__ihImport = async (name, how) => await mine && inside(name) ? load(name) : how ? window.__ihImport2(name, how) : import(name);
  window.__ihModule = transform;
  // The module scripts of the page. The build starts each with a mark, a comment with a number and "import.meta;", which is nothing
  // in a module and stops a plain script. Run here are those that were made plain, and those that import a file the place refused.
  const seen = new Set();
  let chain = mine;
  const scripts = () => {
    for (const s of doc.querySelectorAll("script:not([src])")) {
      const n = /^\s*\/\*ih-m(\d+)\*\/import\.meta;/.exec(s.textContent)?.[1], t = n && !seen.has(n) && transform(s.textContent);
      if (!t || s.type.toLowerCase() === "module" && !t.uses.some(inside)) continue;
      seen.add(n);
      chain = chain.then(() => run("#script" + n, t, space())).catch(e => {
        console.error("[ppt-html] a module script of the page did not run:", e);
        setTimeout(() => { throw e; });
      });
    }
  };
  const start = async () => {
    if (!await mine) return;
    scripts();
    new MutationObserver(news => { if (news.some(r => [...r.addedNodes].some(x => x.nodeName === "SCRIPT"))) scripts(); }).observe(doc, { childList: true, subtree: true });
  };
  if (doc.readyState === "loading" && !window.__pphtmlPlace) doc.addEventListener("DOMContentLoaded", start); else setTimeout(start);
})();
