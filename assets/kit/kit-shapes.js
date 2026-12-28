/* ppt-html design kit - the page reader. Describes the page as the browser has laid it out - every box, text,
   picture and table with its place, colours and fonts - as a list of elements that are drawn as ordinary
   PowerPoint shapes (scripts/shapes.py; references/shapes.md has the format of the list).

   The builder reads the page with it by itself; a page needs this file only to turn itself into shapes during
   the slide show (load it after kit.js):
     PH.toShapes()                  the page as shapes on a new slide right after its own
     PH.toShapes({ to: 3 })         ... on slide 3 ({ to: "here" }: on its own slide, over the live page)
     PHShapes.walk(options)         only the description (an object: { w, h, bg, items: [...] })

   What PowerPoint has a shape for becomes a shape: a box with a colour or a straight gradient, a border, round
   corners, a shadow; text with its fonts, sizes, colours and line breaks; pictures; lines; tables. What it has
   none for (a round gradient, a background picture, blur, glass, a filter, a canvas, a video) is cut out of
   the browser's own picture of the page when there is one (shapes.py takes them), so it looks the same;
   the text on top of it stays text.

   It runs in the modern engine (Edge WebView2) and in current browsers. Written without new syntax, so that
   a page that loads it still starts in the fallback engine, where it does nothing. */
(function (window, document) {
  "use strict";
  if (window.PHShapes && window.PHShapes.version) { return; }
  var S = window.PHShapes = { version: 1, last: null };
  var XHTML = "http://www.w3.org/1999/xhtml", SVGNS = "http://www.w3.org/2000/svg";
  /* what belongs to the slide show, not to the slide */
  var UI = ".ph-dock,.ph-progress,.ph-shade,.ph-picker,.ph-editbar,.ph-pen,.ph-hint,.ph-ring,.ph-nav,[data-noshape],[data-shape=skip]";
  var SKIP = { script: 1, style: 1, noscript: 1, template: 1, head: 1, meta: 1, link: 1, title: 1, base: 1, wbr: 1, datalist: 1, source: 1, track: 1, param: 1, map: 1, area: 1, option: 1, optgroup: 1 };
  var EMBED = { canvas: 1, video: 1, iframe: 1, object: 1, embed: 1, progress: 1, meter: 1, audio: 1 };
  var REPLACED = { img: 1, canvas: 1, video: 1, iframe: 1, object: 1, embed: 1, input: 1, textarea: 1, select: 1, button: 1, progress: 1, meter: 1, audio: 1, br: 1, hr: 1 };
  var NOPSEUDO = { img: 1, canvas: 1, video: 1, iframe: 1, object: 1, embed: 1, input: 1, textarea: 1, select: 1, br: 1, hr: 1, progress: 1, meter: 1, audio: 1, svg: 1 };
  var W = 0, H = 0, opts = {}, pics = {}, notes = null, c2d = null, installed = null, bodyBgUsed = false, styleMemo = null;
  var colorMemo = {}, sigMemo = {}, fontMemo = {}, metricMemo = {}, hasMemo = {}, wedge;

  /* ---------------------------------------------------------------- small helpers */
  function R(v) { return Math.round(v * 100) / 100; }
  function num(v) { var n = parseFloat(v); return isNaN(n) ? 0 : n; }
  function note(k) { notes.skipped[k] = (notes.skipped[k] || 0) + 1; }
  function ctx2d() {
    if (!c2d) { var cv = document.createElement("canvas"); cv.width = 64; cv.height = 64; c2d = cv.getContext("2d", { willReadFrequently: true }); }
    return c2d;
  }
  function hex2(n) { n = Math.max(0, Math.min(255, Math.round(n))); return (n < 16 ? "0" : "") + n.toString(16); }
  /* a colour as the browser gives it -> { c: "#rrggbb", o: opacity }, or null when nothing would be seen */
  function color(str) {
    var hit, m, r, g, b, a = 1, c, d;
    if (!str || str === "transparent" || str === "none") { return null; }
    hit = colorMemo[str];
    if (hit !== undefined) { return hit; }
    m = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,\/]\s*([\d.]+%?))?\s*\)$/.exec(str);
    if (m) {
      r = +m[1]; g = +m[2]; b = +m[3];
      if (m[4]) { a = m[4].charAt(m[4].length - 1) === "%" ? parseFloat(m[4]) / 100 : +m[4]; }
    } else {
      c = ctx2d(); c.clearRect(0, 0, 1, 1); c.fillStyle = "rgba(0,0,0,0)"; c.fillStyle = str; c.fillRect(0, 0, 1, 1);
      d = c.getImageData(0, 0, 1, 1).data; r = d[0]; g = d[1]; b = d[2]; a = d[3] / 255;
    }
    hit = a < 0.004 ? null : { c: "#" + hex2(r) + hex2(g) + hex2(b), o: R(a) };
    colorMemo[str] = hit;
    return hit;
  }
  /* "a, f(b, c), d" -> ["a", "f(b, c)", "d"] */
  function splitTop(str, sep) {
    var out = [], depth = 0, q = "", cur = "", i, ch;
    sep = sep || ",";
    for (i = 0; i < str.length; i++) {
      ch = str.charAt(i);
      if (q) { cur += ch; if (ch === q && str.charAt(i - 1) !== "\\") { q = ""; } continue; }
      if (ch === '"' || ch === "'") { q = ch; cur += ch; continue; }
      if (ch === "(") { depth++; } else if (ch === ")") { depth--; }
      if (ch === sep && depth === 0) { out.push(cur.replace(/^\s+|\s+$/g, "")); cur = ""; } else { cur += ch; }
    }
    cur = cur.replace(/^\s+|\s+$/g, "");
    if (cur) { out.push(cur); }
    return out;
  }
  function inter(a, b) {
    var x1 = Math.max(a.x, b.x), y1 = Math.max(a.y, b.y), x2 = Math.min(a.x + a.w, b.x + b.w), y2 = Math.min(a.y + a.h, b.y + b.h);
    return x2 - x1 > 0.3 && y2 - y1 > 0.3 ? { x: x1, y: y1, w: x2 - x1, h: y2 - y1 } : null;
  }
  /* where a rectangle lies in what the content is clipped to: 0 inside, 1 partly, 2 outside */
  function clipState(x, y, w, h, clip) {
    var r, dx, dy, k, cx = [0, 0, 0, 0], cy = [0, 0, 0, 0];
    if (!clip) { return 0; }
    if (x >= clip.x2 - 0.3 || y >= clip.y2 - 0.3 || x + w <= clip.x1 + 0.3 || y + h <= clip.y1 + 0.3) { return 2; }
    if (x < clip.x1 - 0.6 || y < clip.y1 - 0.6 || x + w > clip.x2 + 0.6 || y + h > clip.y2 + 0.6) { return 1; }
    if (clip.rr) {
      cx = [x - clip.bx1, clip.bx2 - (x + w), clip.bx2 - (x + w), x - clip.bx1];
      cy = [y - clip.by1, y - clip.by1, clip.by2 - (y + h), clip.by2 - (y + h)];
      for (k = 0; k < 4; k++) {
        r = clip.rr[k]; dx = cx[k]; dy = cy[k];
        if (r > 0.6 && dx < r && dy < r && (r - dx) * (r - dx) + (r - dy) * (r - dy) > r * r + 1) { return 1; }
      }
    }
    return 0;
  }

  /* ---------------------------------------------------------------- fonts */
  var GENERIC = { "serif": 1, "sans-serif": 1, "monospace": 1, "cursive": 1, "fantasy": 1, "system-ui": 1, "ui-sans-serif": 1, "ui-serif": 1, "ui-monospace": 1, "ui-rounded": 1, "-apple-system": 1, "blinkmacsystemfont": 1, "emoji": 1, "math": 1, "fangsong": 1 };
  var CAND = ["Arial", "Malgun Gothic", "Segoe UI", "Times New Roman", "Batang", "Gulim", "Dotum", "Consolas", "Courier New", "Georgia", "Verdana", "Tahoma", "Calibri", "Cambria", "Gungsuh", "Microsoft YaHei", "Yu Gothic", "Meiryo", "MS Gothic", "SimSun", "Trebuchet MS", "Impact"];
  var BOTH = /^(arial|georgia|tahoma|times new roman|trebuchet ms|verdana|courier new)$/i;     // Windows and macOS have these, whatever this computer has
  function families(list) {
    var p = splitTop(list || ""), i, out = [];
    for (i = 0; i < p.length; i++) { p[i] = p[i].replace(/^["']|["']$/g, ""); if (p[i]) { out.push(p[i]); } }
    return out;
  }
  /* how a font draws a sample (a number that differs when the drawing differs) */
  function sig(font, sample) {
    var key = font + "|" + sample, v = sigMemo[key], c, d, i, h = 7;
    if (v !== undefined) { return v; }
    c = ctx2d(); c.clearRect(0, 0, 64, 64); c.font = "30px " + font; c.fillStyle = "#000"; c.textBaseline = "alphabetic"; c.fillText(sample, 2, 42);
    d = c.getImageData(0, 0, 64, 64).data;
    for (i = 3; i < d.length; i += 4) { if (d[i]) { h = (h * 31 + d[i] * 7 + i) | 0; } }
    v = sigMemo[key] = h + ":" + Math.round(c.measureText(sample).width * 10);
    return v;
  }
  /* Does the font itself draw the sample (a font of a page may have no more than the letters of the page)? Behind it
     stands a font with one wedge for every letter. */
  function has(name, sample) {
    var key = name + "|" + sample;
    if (!wedge) {
      wedge = new FontFace("ph-wedge", Uint8Array.from(atob("d09GMgABAAAAAADsAAoAAAAAAhwAAACmAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAABmAAKAoYNgE2AiQDCAsGAAQgBSIHIBuBAfifBU5ZFv8Trih6x2biHE0RjOfrr95zu/+ygu0+oL8CtANGLD7lqYBIAhJ+sAGnWSgRLHZyDpe3xFfeOtiA44kGkMQW5HGFG4EILtjAos4j35YWcKAnCrcxfLuBaDscHMEJENzUGAgosEDQWAEWgHTWX2aagSD8/LP2T/cf/K5XlalntAKh54E8455JAACViTwjKC2gAABQLloWW1Gckv70oQE="), function (c) { return c.charCodeAt(0); }));
      document.fonts.add(wedge);
    }
    if (hasMemo[key] === undefined) { hasMemo[key] = sig('"' + name.replace(/"/g, "") + '","ph-wedge"', sample) !== sig('"ph-wedge"', sample); }
    return hasMemo[key];
  }
  /* the font behind a general name ("sans-serif") */
  function generic(name, cjk) {
    var sample = cjk || "Rg", want = sig(name, sample), i;
    for (i = 0; i < CAND.length; i++) { if (has(CAND[i], sample) && sig('"' + CAND[i] + '"', sample) === want) { return CAND[i]; } }
    return cjk ? (/serif$/.test(name) && !/sans/.test(name) ? "Batang" : "Malgun Gothic") : /mono/.test(name) ? "Courier New" : /serif$/.test(name) && !/sans/.test(name) ? "Times New Roman" : "Arial";
  }
  function onPc(name) { return !installed || !!installed[name.toLowerCase()]; }
  /* PowerPoint knows "bold" and nothing else; the other weights of a family are fonts of their own there
     ("Segoe UI Semibold", "Pretendard ExtraBold"). The browser takes them for font-weight 600, 800 ... */
  var FACES = { 100: ["thin", "extralight", "ultralight", "light"], 200: ["extralight", "ultralight", "light", "thin"], 300: ["light", "semilight", "demilight"], 350: ["semilight", "demilight", "light"],
    500: ["medium"], 600: ["semibold", "demibold"], 800: ["extrabold", "ultrabold", "black", "heavy"], 900: ["black", "heavy", "extrabold", "ultrabold"] };
  function weightClass(w) { return w < 150 ? 100 : (w < 250 ? 200 : (w < 325 ? 300 : (w < 375 ? 350 : (w < 450 ? 400 : (w < 550 ? 500 : (w < 650 ? 600 : (w < 750 ? 700 : (w < 850 ? 800 : 900)))))))); }
  function face(name, w) {
    var list = FACES[w], i, low = name.toLowerCase(), hit;
    if (/(semibold|demibold|extrabold|ultrabold|black|heavy)$/i.test(name)) { return { n: name, b: false }; }
    if (installed && list) { for (i = 0; i < list.length; i++) { hit = installed[low + " " + list[i]]; if (hit) { return { n: typeof hit === "string" ? hit : name + " " + list[i], b: false }; } } }
    return { n: name, b: w >= 600 };
  }
  /* the fonts PowerPoint is to use for a font list of the page: f (Latin and everything else), fe (Korean,
     Japanese, Chinese - when the text has such letters, cjk being one of them, and it is another font) */
  function fontFor(list, cjk, weight) {
    var wc = weightClass(weight || 400), key = list + "|" + cjk + wc, v = fontMemo[key], fams, i, n, low, f = "", fe = "", miss = "", a, e;
    if (v) { return v; }
    fams = families(list);
    for (i = 0; i < fams.length; i++) {
      n = fams[i]; low = n.toLowerCase();
      if (GENERIC[low]) {
        if (!f) { f = generic(low, ""); }
        if (cjk && !fe) { fe = generic(low, cjk); }
        break;
      }
      if (!f && (has(n, "Rg") || BOTH.test(n))) { if (onPc(n)) { f = n; } else if (!miss) { miss = n; } }
      if (cjk && !fe && has(n, cjk)) { if (onPc(n)) { fe = n; } else if (!miss) { miss = n; } }
      if (f && (!cjk || fe)) { break; }
    }
    if (!f) { f = fe || "Arial"; }
    if (cjk && !fe) { fe = has(f, cjk) ? f : "Malgun Gothic"; }
    if (miss) { notes.missing[miss] = f; }
    a = face(f, wc); e = fe ? face(fe, wc) : null;
    notes.fonts[a.n] = 1;
    if (e) { notes.fonts[e.n] = 1; }
    v = fontMemo[key] = { f: a.n, b: a.b, fe: e && e.n !== a.n ? e.n : "", be: e ? e.b : a.b };
    return v;
  }
  /* height of a font above and below the baseline (px at its size) */
  function metrics(cs) {
    var key = cs.fontStyle + " " + cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily, m = metricMemo[key], c, t, z;
    if (!m) {
      c = ctx2d(); c.font = key; t = c.measureText("Hg"); z = num(cs.fontSize);
      m = metricMemo[key] = { a: t.fontBoundingBoxAscent || z * 0.9, d: t.fontBoundingBoxDescent || z * 0.22, sp: c.measureText(" ").width };
    }
    return m;
  }
  /* Pixels of the screen to a px of the page. (The reader sizes no canvas by it: it only rounds as the browser does.) */
  function screenPx() { return window.devicePixelRatio || 1; }
  /* The browser lays fonts out in whole pixels of the screen: the height of a font above the baseline, in px of the page. */
  function ascent(m) { var z = screenPx(); return Math.round(m.a * z) / z; }
  /* the first letter of East Asia in a text, a Korean one if there is any; "" without */
  function hasCjk(s) { return (/[\uac00-\ud7af]/.exec(s) || /[\u1100-\u11ff\u2e80-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef]/.exec(s) || [""])[0]; }

  /* ---------------------------------------------------------------- what a box shows */
  /* corner radii -> px on the page: r [top left, top right, bottom right, bottom left] */
  function radii(cs, w, h, sc) {
    var names = ["borderTopLeftRadius", "borderTopRightRadius", "borderBottomRightRadius", "borderBottomLeftRadius"], x = [], y = [], i, p, f = 1, out = { r: [0, 0, 0, 0], any: false, ellipse: false, same: true }, lw = w / sc, lh = h / sc, all = true;
    function len(tok, base) { return /%$/.test(tok) ? parseFloat(tok) / 100 * base : num(tok); }
    for (i = 0; i < 4; i++) {
      p = String(cs[names[i]] || "0").split(" ");
      x[i] = len(p[0], lw); y[i] = p.length > 1 ? len(p[1], lh) : len(p[0], /%$/.test(p[0]) ? lh : 1e9);
      if (p.length < 2 && !/%$/.test(p[0])) { y[i] = x[i]; }
    }
    function fit(a, b, side) { if (a + b > side && a + b > 0) { f = Math.min(f, side / (a + b)); } }
    fit(x[0], x[1], lw); fit(x[3], x[2], lw); fit(y[0], y[3], lh); fit(y[1], y[2], lh);
    for (i = 0; i < 4; i++) {
      x[i] *= f * sc; y[i] *= f * sc;
      out.r[i] = R(Math.min(x[i], y[i]));
      if (out.r[i] > 0.4) { out.any = true; }
      if (Math.abs(out.r[i] - out.r[0]) > 0.6) { out.same = false; }
      if (x[i] < w / 2 - 0.6 || y[i] < h / 2 - 0.6) { all = false; }
    }
    out.ellipse = all && out.any;
    return out;
  }
  /* "rgba(0, 0, 0, 0.3) 0px 10px 30px 0px, ... inset" -> [ { c, o, x, y, b, s, inset } ] */
  function shadows(str) {
    var out = [], parts, i, p, k, col, nums, m;
    if (!str || str === "none") { return out; }
    parts = splitTop(str);
    for (i = 0; i < parts.length; i++) {
      p = parts[i]; k = p.lastIndexOf(")");
      col = k >= 0 ? color(p.slice(0, k + 1)) : null;
      nums = []; m = (k >= 0 ? p.slice(k + 1) : p).match(/-?[\d.]+px/g) || [];
      for (k = 0; k < m.length; k++) { nums.push(num(m[k])); }
      if (col && nums.length >= 2) { out.push({ c: col.c, o: col.o, x: nums[0], y: nums[1], b: nums[2] || 0, s: nums[3] || 0, inset: /inset/.test(p) }); }
    }
    return out;
  }
  function toDeg(tok) {
    var v = parseFloat(tok);
    if (/rad$/.test(tok)) { return v * 180 / Math.PI; }
    if (/turn$/.test(tok)) { return v * 360; }
    if (/grad$/.test(tok)) { return v * 0.9; }
    return v;
  }
  /* one straight gradient over the whole box -> { k: "l", a: degrees as in CSS, s: [[colour, position, opacity], ...] } */
  function linear(str, w, h) {
    var m = /^linear-gradient\((.*)\)$/.exec(str), parts, first, a = 180, stops = [], i, p, k, col, rest, pos, len, j, n, lo, hi, out = [], dx = 0, dy = 0;
    if (!m) { return null; }
    parts = splitTop(m[1]);
    first = parts[0];
    if (/^-?[\d.]+(deg|rad|turn|grad)$/.test(first)) { a = toDeg(first); parts.shift(); }
    else if (/^to /.test(first)) {
      if (/left/.test(first)) { dx = -1; } else if (/right/.test(first)) { dx = 1; }
      if (/top/.test(first)) { dy = -1; } else if (/bottom/.test(first)) { dy = 1; }
      /* towards a corner: the line that halves the gradient runs through the two other corners */
      if (dx && dy) { a = Math.atan2(dx * h, -dy * w) * 180 / Math.PI; } else { a = Math.atan2(dx, -dy) * 180 / Math.PI; }
      parts.shift();
    }
    len = Math.abs(w * Math.sin(a * Math.PI / 180)) + Math.abs(h * Math.cos(a * Math.PI / 180));
    for (i = 0; i < parts.length; i++) {
      p = parts[i]; k = p.lastIndexOf(")");
      if (k >= 0) { col = p.slice(0, k + 1); rest = p.slice(k + 1); } else { k = p.indexOf(" "); col = k < 0 ? p : p.slice(0, k); rest = k < 0 ? "" : p.slice(k); }
      if (/^[\d.]+(%|px)?$/.test(p)) { continue; }                 /* a hint between two colours */
      rest = rest.replace(/^\s+|\s+$/g, "").split(/\s+/);
      for (j = 0; j < Math.max(1, rest.length); j++) {
        pos = null;
        if (rest[j]) { if (/%$/.test(rest[j])) { pos = parseFloat(rest[j]) / 100; } else if (/px$/.test(rest[j]) && len > 0) { pos = parseFloat(rest[j]) / len; } }
        stops.push({ col: color(col), raw: col, pos: pos });
      }
    }
    n = stops.length;
    if (n < 2) { return null; }
    if (stops[0].pos === null) { stops[0].pos = 0; }
    if (stops[n - 1].pos === null) { stops[n - 1].pos = 1; }
    for (i = 1; i < n; i++) {
      if (stops[i].pos === null) {
        lo = i - 1; hi = i; while (stops[hi].pos === null) { hi++; }
        for (j = lo + 1; j < hi; j++) { stops[j].pos = stops[lo].pos + (stops[hi].pos - stops[lo].pos) * (j - lo) / (hi - lo); }
      }
      if (stops[i].pos < stops[i - 1].pos) { stops[i].pos = stops[i - 1].pos; }
    }
    /* a see-through stop takes the colour of its neighbour */
    for (i = 0; i < n; i++) {
      if (!stops[i].col) { j = i > 0 && stops[i - 1].col ? i - 1 : i + 1; while (j < n && !stops[j].col) { j++; } if (j >= n || !stops[j].col) { return null; } stops[i].col = { c: stops[j].col.c, o: 0 }; }
    }
    if (stops[0].pos > 0.004) { out.push([stops[0].col.c, 0, stops[0].col.o]); }
    for (i = 0; i < n; i++) { out.push([stops[i].col.c, Math.round(Math.max(0, Math.min(1, stops[i].pos)) * 1000) / 1000, stops[i].col.o]); }
    if (stops[n - 1].pos < 0.996) { out.push([stops[n - 1].col.c, 1, stops[n - 1].col.o]); }
    return { k: "l", a: R(a), s: out };
  }
  /* What the box of an element shows, and whether PowerPoint has a shape for it.
     fill, grad, b / bc / bs (borders: widths, colours, styles), uniform, sh (the shadow), ring (a shadow that is an
     outline), complex (no shape: it has to be cut out of the picture of the page), hold (the effect covers the
     content as well), any */
  function look(el, cs, w, h, sc) {
    var L = { fill: color(cs.backgroundColor), grad: null, complex: false, hold: false, any: false, b: [0, 0, 0, 0], bc: [], bs: [], uniform: true, border: false, sh: null, ring: null },
      img = cs.backgroundImage, clipText = (cs.webkitBackgroundClip || cs.backgroundClip) === "text", i, sides = ["Top", "Right", "Bottom", "Left"], list, s, best = -1, sz, rad;
    if (el === document.body && bodyBgUsed) { L.fill = null; img = "none"; }
    for (i = 0; i < 4; i++) {
      L.b[i] = num(cs["border" + sides[i] + "Width"]); L.bc[i] = color(cs["border" + sides[i] + "Color"]); L.bs[i] = cs["border" + sides[i] + "Style"];
      if (L.bs[i] === "none" || L.bs[i] === "hidden" || !L.bc[i]) { L.b[i] = 0; }
      if (L.b[i] > 0) { L.border = true; }
    }
    for (i = 1; i < 4; i++) { if (Math.abs(L.b[i] - L.b[0]) > 0.01 || (L.b[i] > 0 && (L.bc[i].c !== L.bc[0].c || L.bc[i].o !== L.bc[0].o || L.bs[i] !== L.bs[0]))) { L.uniform = false; } }
    if (clipText) { L.fill = null; }
    else if (img && img !== "none") {
      sz = cs.backgroundSize;
      if (splitTop(img).length === 1 && (sz === "auto" || sz === "100% 100%" || sz === "cover" || sz === "contain" || sz === "auto auto") && cs.backgroundAttachment !== "fixed") { L.grad = linear(img, w, h); }
      if (!L.grad) { L.complex = true; L.img = img; }
    }
    if ((cs.backdropFilter && cs.backdropFilter !== "none") || (cs.webkitBackdropFilter && cs.webkitBackdropFilter !== "none")) { L.complex = true; }
    if (cs.filter && cs.filter !== "none") { L.complex = true; L.hold = true; }
    if (cs.mixBlendMode && cs.mixBlendMode !== "normal") { L.complex = true; L.hold = true; }
    if ((cs.maskImage && cs.maskImage !== "none") || (cs.webkitMaskImage && cs.webkitMaskImage !== "none") || (cs.clipPath && cs.clipPath !== "none")) { L.complex = true; L.hold = true; }
    if (cs.borderImageSource && cs.borderImageSource !== "none") { L.complex = true; }
    if (L.border && !L.uniform) { rad = radii(cs, w, h, sc); if (rad.any) { L.complex = true; } }
    list = shadows(cs.boxShadow);
    for (i = 0; i < list.length; i++) {
      s = list[i];
      if (s.b < 0.5 && Math.abs(s.x) < 0.5 && Math.abs(s.y) < 0.5 && s.s > 0.2) { if (!L.ring) { L.ring = s; } continue; }
      if (s.inset) { continue; }
      if (s.b + Math.abs(s.y) + Math.abs(s.x) > best) { best = s.b + Math.abs(s.y) + Math.abs(s.x); L.sh = s; }
    }
    L.any = !!(L.fill || L.grad || L.border || L.sh || L.ring || L.complex);
    return L;
  }
  function isBoxy(el) {
    var cs, tag = el.localName;
    if (tag === "img" || tag === "svg" || EMBED[tag] || tag === "input" || tag === "textarea" || tag === "select") { return true; }
    if (el.namespaceURI !== XHTML) { return false; }
    cs = window.getComputedStyle(el);
    if (cs.display === "none" || cs.visibility !== "visible") { return false; }
    return !!(color(cs.backgroundColor) || (cs.backgroundImage && cs.backgroundImage !== "none") || (cs.boxShadow && cs.boxShadow !== "none") ||
      (num(cs.borderTopWidth) + num(cs.borderRightWidth) + num(cs.borderBottomWidth) + num(cs.borderLeftWidth) > 0 && cs.borderTopStyle + cs.borderRightStyle + cs.borderBottomStyle + cs.borderLeftStyle !== "nonenonenonenone"));
  }

  /* ---------------------------------------------------------------- transforms */
  /* "matrix(a, b, c, d, e, f)" -> { rot: degrees, sc: scale, odd: true when it is neither (skewed, in space) } */
  function matrix(str) {
    var m = /^matrix\(([^)]*)\)$/.exec(str), v, a, b, c, d, s1, s2;
    if (m) { v = m[1].split(","); a = +v[0]; b = +v[1]; c = +v[2]; d = +v[3]; }
    else {
      m = /^matrix3d\(([^)]*)\)$/.exec(str);
      if (!m) { return null; }
      v = m[1].split(",");
      if (Math.abs(+v[2]) + Math.abs(+v[6]) + Math.abs(+v[8]) + Math.abs(+v[9]) + Math.abs(+v[3]) + Math.abs(+v[7]) + Math.abs(+v[11]) > 0.0005 || Math.abs(+v[10] - 1) > 0.0005) { return { rot: 0, sc: 1, odd: true }; }
      a = +v[0]; b = +v[1]; c = +v[4]; d = +v[5];
    }
    s1 = Math.sqrt(a * a + b * b); s2 = Math.sqrt(c * c + d * d);
    if (s1 < 0.0001 || s2 < 0.0001) { return { rot: 0, sc: 0.0001, odd: false, flat: true }; }
    if (Math.abs(a * c + b * d) > 0.02 * s1 * s2) { return { rot: 0, sc: 1, odd: true }; }       /* skewed */
    if (Math.abs(b) < 0.0005 && Math.abs(c) < 0.0005) { return { rot: 0, sc: Math.sqrt(Math.abs(a * d)), odd: a < 0 || d < 0 }; }
    if (Math.abs(s1 - s2) > 0.02 * Math.max(s1, s2) || a * d - b * c < 0) { return { rot: 0, sc: 1, odd: true }; }
    return { rot: Math.atan2(b, a) * 180 / Math.PI, sc: s1, odd: false };
  }
  function rectOf(el, ctx) {
    var b = el.getBoundingClientRect(), w, h;
    if (Math.abs(ctx.rot) < 0.5 || !el.offsetWidth) { return { x: b.left, y: b.top, w: b.width, h: b.height }; }
    w = el.offsetWidth * ctx.sc; h = el.offsetHeight * ctx.sc;
    return { x: b.left + b.width / 2 - w / 2, y: b.top + b.height / 2 - h / 2, w: w, h: h, rot: R(ctx.rot), bx: b.left, by: b.top, bw: b.width, bh: b.height };
  }
  function bounds(r) { return r.bx !== undefined ? { x: r.bx, y: r.by, w: r.bw, h: r.bh } : r; }

  /* ---------------------------------------------------------------- pieces of the browser's picture of the page */
  function piece(src, x, y, w, h, ctx, out, root, own) {
    var a = inter({ x: x, y: y, w: w, h: h }, { x: 0, y: 0, w: W, h: H }), it;
    if (a && ctx.clip) { a = inter(a, { x: ctx.clip.x1, y: ctx.clip.y1, w: ctx.clip.x2 - ctx.clip.x1, h: ctx.clip.y2 - ctx.clip.y1 }); }
    if (!a) { return false; }
    it = { t: "img", src: src, x: R(a.x), y: R(a.y), w: R(a.w), h: R(a.h) };
    if (root) { it.root = 1; }
    if (own) { it._own = own; }
    out.push(it);
    notes.pieces++;
    return true;
  }

  /* ---------------------------------------------------------------- boxes */
  function shadeOf(s, ctx) { return { x: R(s.x * ctx.sc), y: R(s.y * ctx.sc), b: R(s.b * ctx.sc), c: s.c, o: R(s.o * ctx.op) }; }
  function gradOf(g, op) {
    var s = [], i;
    for (i = 0; i < g.s.length; i++) { s.push([g.s[i][0], g.s[i][1], R(g.s[i][2] * op)]); }
    return { k: g.k, a: g.a, s: s };
  }
  /* what can be said about a background PowerPoint has no shape for, when there is no picture to cut it out of */
  function roughly(L) {
    var layers = splitTop(L.img || ""), i, m, c1, c2;
    for (i = 0; i < layers.length; i++) {
      m = layers[i].match(/rgba?\([^)]*\)/g);
      if (!m || !m.length) { continue; }
      c1 = color(m[0]); c2 = color(m[m.length - 1]);
      if (/^radial-gradient/.test(layers[i]) && (c1 || c2)) { c1 = c1 || { c: c2.c, o: 0 }; c2 = c2 || { c: c1.c, o: 0 }; L.grad = { k: "r", a: 0, s: [[c1.c, 0, c1.o], [c2.c, 1, c2.o]] }; return; }
      if (/^linear-gradient/.test(layers[i])) { L.grad = linear(layers[i], 100, 100); if (L.grad) { return; } }
      if (c1 && !L.fill) { L.fill = c1; return; }
    }
  }
  /* Draws the box of an element. Returns "page" when it was cut out of the picture of the page together with
     what is in it (its content then gives text only), "peel" when only its own look was cut out, "" otherwise. */
  function box(el, cs, r, ctx, out, L) {
    var b = bounds(r), sh = L.sh, ext = 0, st, hard, it, rad, c, i, cut, side, bw, any = false, src;
    /* the element alone, out of a picture of the page: its box with its corners, its shadow as the shadow of the picture */
    function alone(from) {
      var n = out.length, p;
      if (!piece(from, b.x, b.y, b.w, b.h, ctx, out, false, b)) { return false; }
      p = out[n];
      if (rad.ellipse) { p.oval = 1; } else if (rad.any) { if (rad.same) { p.r = rad.r[0]; } else { p.rr = rad.r; } }
      if (sh) { p.shadow = shadeOf(sh, ctx); }
      return true;
    }
    if (r.w < 0.5 || r.h < 0.5) { return ""; }
    if (sh) { ext = Math.min(120, (sh.b + Math.max(Math.abs(sh.x), Math.abs(sh.y)) + Math.max(0, sh.s)) * ctx.sc); }
    st = clipState(b.x, b.y, b.w, b.h, ctx.clip);
    if (st === 2 && (!ext || clipState(b.x - ext, b.y - ext, b.w + 2 * ext, b.h + 2 * ext, ctx.clip) === 2)) { return ""; }
    hard = st === 1 && ctx.clip && !ctx.clip.soft;
    rad = radii(cs, r.w, r.h, ctx.sc);
    if (L.complex || (hard && (rad.any || r.rot || L.grad || sh))) {
      src = L.complex && !L.hold && pics.peel && el.hasAttribute("data-ph-peel") ? "peel" : (pics.page ? "page" : "");
      /* When the box is all there is to the element, the piece is the box and nothing around it. A piece that
         also showed the room of the shadow would show what stands next to the element a second time, and
         PowerPoint does not draw a picture and a shape to the same fraction of a pixel: an edge that runs from
         a shape into such a piece would show a step. */
      if (src && L.complex && !L.hold && !r.rot && st === 0 && alone(src)) { return src; }
      if (src === "peel") { if (piece("peel", b.x - ext, b.y - ext, b.w + 2 * ext, b.h + 2 * ext, ctx, out, false, b)) { return "peel"; } }
      if (pics.page) { return piece("page", b.x - ext, b.y - ext, b.w + 2 * ext, b.h + 2 * ext, ctx, out, false, b) ? "page" : ""; }
      if (L.complex) { note("effect"); roughly(L); }
    }
    it = { t: rad.ellipse ? "ellipse" : "rect", x: R(r.x), y: R(r.y), w: R(r.w), h: R(r.h) };
    if (hard && !rad.any && !r.rot) {
      cut = inter(r, { x: ctx.clip.x1, y: ctx.clip.y1, w: ctx.clip.x2 - ctx.clip.x1, h: ctx.clip.y2 - ctx.clip.y1 });
      if (!cut) { return ""; }
      it.x = R(cut.x); it.y = R(cut.y); it.w = R(cut.w); it.h = R(cut.h);
    }
    if (r.rot) { it.rot = r.rot; }
    if (!rad.ellipse && rad.any) { if (rad.same) { it.r = rad.r[0]; } else { it.rr = rad.r; } }
    if (L.grad) { it.grad = gradOf(L.grad, ctx.op); any = true; }
    else if (L.fill) { it.fill = L.fill.c; if (L.fill.o * ctx.op < 0.995) { it.op = R(L.fill.o * ctx.op); } any = true; }
    if (L.border && L.uniform) {
      c = L.bc[0]; bw = L.b[0]; side = L.bs[0];
      it.line = c.c; it.lw = R(bw * ctx.sc);
      if (c.o * ctx.op < 0.995) { it.lo = R(c.o * ctx.op); }
      if (side === "dashed") { it.dash = "dash"; } else if (side === "dotted") { it.dash = "dot"; }
      any = true;
    } else if (L.ring && !L.border) {
      it.line = L.ring.c; it.lw = R(L.ring.s * ctx.sc);
      if (L.ring.o * ctx.op < 0.995) { it.lo = R(L.ring.o * ctx.op); }
      if (!L.ring.inset) { it.inside = false; }
      any = true;
    }
    if (sh && (any || L.border)) { it.shadow = shadeOf(sh, ctx); }
    if (any) { out.push(it); notes.boxes++; }
    if (L.border && !L.uniform) {
      /* borders that differ from side to side: a thin box each (a tick is made of two), turned about the middle of the element */
      cut = [[r.x, r.y, r.w, L.b[0] * ctx.sc], [r.x + r.w - L.b[1] * ctx.sc, r.y, L.b[1] * ctx.sc, r.h], [r.x, r.y + r.h - L.b[2] * ctx.sc, r.w, L.b[2] * ctx.sc], [r.x, r.y, L.b[3] * ctx.sc, r.h]];
      for (i = 0; i < 4; i++) {
        if (L.b[i] > 0) {
          c = (r.rot || 0) * Math.PI / 180;
          bw = cut[i][0] + cut[i][2] / 2 - r.x - r.w / 2; side = cut[i][1] + cut[i][3] / 2 - r.y - r.h / 2;
          it = { t: "rect", x: R(r.x + r.w / 2 + bw * Math.cos(c) - side * Math.sin(c) - cut[i][2] / 2), y: R(r.y + r.h / 2 + bw * Math.sin(c) + side * Math.cos(c) - cut[i][3] / 2), w: R(cut[i][2]), h: R(cut[i][3]), fill: L.bc[i].c };
          if (r.rot) { it.rot = r.rot; }
          if (L.bc[i].o * ctx.op < 0.995) { it.op = R(L.bc[i].o * ctx.op); }
          out.push(it); notes.boxes++;
        }
      }
    }
    return "";
  }
  /* the background and border of a piece of running text (<mark>, <code>, a badge): one box per line it is on */
  function inlineBox(el, cs, ctx, out) {
    var L = look(el, cs, 10, 10, ctx.sc), rs, i, q, it, rad;
    if (!(L.fill || (L.border && L.uniform)) || ctx.textOnly) { return; }
    rs = el.getClientRects();
    for (i = 0; i < rs.length; i++) {
      q = rs[i];
      if (q.width < 0.5 || q.height < 0.5 || clipState(q.left, q.top, q.width, q.height, ctx.clip) === 2) { continue; }
      rad = radii(cs, q.width, q.height, ctx.sc);
      it = { t: "rect", x: R(q.left), y: R(q.top), w: R(q.width), h: R(q.height) };
      if (rad.any) { it.r = rad.r[0]; }
      if (L.fill) { it.fill = L.fill.c; if (L.fill.o * ctx.op < 0.995) { it.op = R(L.fill.o * ctx.op); } }
      if (L.border && L.uniform) { it.line = L.bc[0].c; it.lw = R(L.b[0] * ctx.sc); if (L.bc[0].o * ctx.op < 0.995) { it.lo = R(L.bc[0].o * ctx.op); } }
      out.push(it); notes.boxes++;
    }
  }

  /* ---------------------------------------------------------------- pictures */
  function inner(r, cs, sc) {
    var l = (num(cs.borderLeftWidth) + num(cs.paddingLeft)) * sc, t = (num(cs.borderTopWidth) + num(cs.paddingTop)) * sc,
      rr = (num(cs.borderRightWidth) + num(cs.paddingRight)) * sc, b = (num(cs.borderBottomWidth) + num(cs.paddingBottom)) * sc;
    return { x: r.x + l, y: r.y + t, w: Math.max(0, r.w - l - rr), h: Math.max(0, r.h - t - b), rot: r.rot };
  }
  function pictureItem(src, q, cs, r, ctx) {
    var it = { t: "img", x: R(q.x), y: R(q.y), w: R(q.w), h: R(q.h), src: src }, rad = radii(cs, r.w, r.h, ctx.sc);
    if (rad.ellipse) { it.oval = 1; } else if (rad.any) { if (rad.same) { it.r = rad.r[0]; } else { it.rr = rad.r; } }
    if (ctx.op < 0.995) { it.op = R(ctx.op); }
    if (r.rot) { it.rot = r.rot; }
    return it;
  }
  function picture(el, cs, r, ctx, out) {
    var b = bounds(r), st, L, done, q, src, nw, nh, fit, s, iw, ih, pos, ox, oy, vx1, vy1, vx2, vy2, cv, c, cw, chh, k, url, jpg, alt;
    if (ctx.textOnly || r.w < 1 || r.h < 1) { return; }
    st = clipState(b.x, b.y, b.w, b.h, ctx.clip);
    if (st === 2) { return; }
    if (st === 1 && ctx.clip && !ctx.clip.soft && pics.page) { piece("page", b.x, b.y, b.w, b.h, ctx, out); return; }
    L = look(el, cs, r.w, r.h, ctx.sc);
    if (L.any) { done = box(el, cs, r, ctx, out, L); if (done === "page") { return; } }
    q = inner(r, cs, ctx.sc);
    src = el.currentSrc || el.src || "";
    nw = el.naturalWidth; nh = el.naturalHeight;
    if (!src || !el.complete || q.w < 1 || q.h < 1) { note("picture not loaded"); return; }
    fit = cs.objectFit || "fill";
    try {
      if (fit === "fill" && /^data:image\/(png|jpeg|jpg|gif|bmp|svg\+xml);base64,/i.test(src) && src.length < 16000000) {
        out.push(pictureItem(src, q, cs, r, ctx)); notes.pictures++; return;
      }
      if (!nw || !nh) { nw = Math.round(q.w * 2); nh = Math.round(q.h * 2); fit = "fill"; }
      /* the part of the picture that shows, and where */
      if (fit === "fill") { iw = q.w; ih = q.h; }
      else {
        if (fit === "contain") { s = Math.min(q.w / nw, q.h / nh); } else if (fit === "cover") { s = Math.max(q.w / nw, q.h / nh); } else if (fit === "none") { s = ctx.sc; } else { s = Math.min(ctx.sc, q.w / nw, q.h / nh); }
        iw = nw * s; ih = nh * s;
      }
      pos = String(cs.objectPosition || "50% 50%").split(" ");
      ox = /%$/.test(pos[0]) ? (q.w - iw) * parseFloat(pos[0]) / 100 : num(pos[0]) * ctx.sc;
      oy = /%$/.test(pos[1] || "50%") ? (q.h - ih) * parseFloat(pos[1] || "50%") / 100 : num(pos[1]) * ctx.sc;
      vx1 = Math.max(0, ox); vy1 = Math.max(0, oy); vx2 = Math.min(q.w, ox + iw); vy2 = Math.min(q.h, oy + ih);
      if (vx2 - vx1 < 0.5 || vy2 - vy1 < 0.5) { return; }
      cw = (vx2 - vx1) / iw * nw; chh = (vy2 - vy1) / ih * nh;
      k = Math.min(1, 2400 / Math.max(cw, chh), Math.max(1, 3 * (vx2 - vx1) / cw));
      cv = document.createElement("canvas"); cv.width = Math.max(1, Math.round(cw * k)); cv.height = Math.max(1, Math.round(chh * k));
      c = cv.getContext("2d");
      c.drawImage(el, (vx1 - ox) / iw * nw, (vy1 - oy) / ih * nh, cw, chh, 0, 0, cv.width, cv.height);
      jpg = /\.jpe?g($|[?#])/i.test(src) || /^data:image\/jpe?g/i.test(src);
      url = jpg ? cv.toDataURL("image/jpeg", 0.92) : cv.toDataURL("image/png");
      alt = pictureItem(url, { x: q.x + vx1, y: q.y + vy1, w: vx2 - vx1, h: vy2 - vy1 }, cs, r, ctx);
      if (vx1 > 0.5 || vy1 > 0.5 || vx2 < q.w - 0.5 || vy2 < q.h - 0.5) { delete alt.r; delete alt.rr; delete alt.oval; }
      if (r.rot && (vx1 > 0.5 || vy1 > 0.5 || vx2 < q.w - 0.5 || vy2 < q.h - 0.5)) { alt.x = R(q.x); alt.y = R(q.y); alt.w = R(q.w); alt.h = R(q.h); }
      out.push(alt); notes.pictures++;
    } catch (e) {
      /* a picture from another site that the page may show but not read */
      if (pics.page) { piece("page", b.x, b.y, b.w, b.h, ctx, out); } else { note("picture from another site"); }
    }
  }
  var SVGPROPS = ["fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-opacity", "stroke-linecap", "stroke-linejoin", "stroke-miterlimit", "stroke-dasharray", "stroke-dashoffset", "opacity", "visibility", "color", "stop-color", "stop-opacity", "font-family", "font-size", "font-weight", "font-style", "text-anchor", "dominant-baseline", "letter-spacing", "clip-rule", "paint-order"];
  function svgStyle(a, b) {
    var cs = window.getComputedStyle(a), st = "", k, v;
    for (k = 0; k < SVGPROPS.length; k++) { v = cs.getPropertyValue(SVGPROPS[k]); if (v) { st += SVGPROPS[k] + ":" + v + ";"; } }
    if (cs.display === "none" && !(a.closest && a.closest("defs,symbol,clipPath,mask,marker,pattern,linearGradient,radialGradient"))) { st += "display:none;"; }
    b.setAttribute("style", st);
    b.removeAttribute("class");
  }
  /* a part of a ring that is a circle with one long dash (the charts of the kit and of many pages): as an arc, which every program
     draws alike and PowerPoint can turn into a shape */
  function arc(a, b) {
    var cs = window.getComputedStyle(a), d = cs.strokeDasharray.split(/[ ,]+/), q = a.r.baseVal.value, cx = a.cx.baseVal.value, cy = a.cy.baseVal.value, all = 2 * Math.PI * q,
      k = all / (num(a.getAttribute("pathLength")) || all), n = num(d[0]) * k, gap = num(d[1] || d[0]) * k, s = (-num(cs.strokeDashoffset) * k % (n + gap) + n + gap) % (n + gap), e = Math.min(all, s + n), p;
    function at(v) { return R(cx + q * Math.cos(v / q)) + " " + R(cy + q * Math.sin(v / q)); }
    if (!(n + gap > 0) || color(cs.fill) || /%/.test(cs.strokeDasharray) || d.length > 2 || s + n > n + gap + 0.01 || n + gap < all - 1 || e - s > all - 0.1) { return; }
    p = document.createElementNS(SVGNS, "path");
    p.setAttribute("d", s < e ? "M" + at(s) + "A" + q + " " + q + " 0 " + (e - s > all / 2 ? 1 : 0) + " 1 " + at(e) : "M0 0");
    p.setAttribute("style", b.getAttribute("style").replace(/stroke-dash[^;]*;|fill:[^;]*;/g, "") + "fill:none;");
    if (b.getAttribute("transform")) { p.setAttribute("transform", b.getAttribute("transform")); }
    b.parentNode.replaceChild(p, b);
  }
  /* a drawing (<svg>) as a picture file of its own: with the look its parts have on the page written into them */
  function svgData(el, w, h, view) {
    var clone = el.cloneNode(true), a = el.querySelectorAll("*"), b = clone.querySelectorAll("*"), i, round, ids, m, re = /url\(["']?#([^"')]+)["']?\)|href="#([^"]+)"/g, xml, id, src, copy, defs, a2, b2, j, seen = {};
    if (a.length !== b.length) { return ""; }
    svgStyle(el, clone);
    for (i = 0; i < a.length; i++) { svgStyle(a[i], b[i]); if (a[i].localName === "circle") { arc(a[i], b[i]); } }
    /* parts it points to that lie elsewhere on the page (symbols, gradients) come along */
    for (round = 0; round < 4; round++) {
      xml = new XMLSerializer().serializeToString(clone); ids = [];
      while ((m = re.exec(xml))) { id = m[1] || m[2]; if (!seen[id]) { seen[id] = 1; ids.push(id); } }
      if (!ids.length) { break; }
      for (i = 0; i < ids.length; i++) {
        if (clone.querySelector('[id="' + ids[i].replace(/"/g, "") + '"]')) { continue; }
        src = document.getElementById(ids[i]);
        if (!src || src.namespaceURI !== SVGNS) { continue; }
        copy = src.cloneNode(true);
        a2 = src.querySelectorAll("*"); b2 = copy.querySelectorAll("*");
        svgStyle(src, copy);
        for (j = 0; j < a2.length && j < b2.length; j++) { svgStyle(a2[j], b2[j]); }
        defs = clone.querySelector("defs");
        if (!defs) { defs = document.createElementNS(SVGNS, "defs"); clone.insertBefore(defs, clone.firstChild); }
        defs.appendChild(copy);
      }
    }
    if (/href="(?!#)[^"]+#/.test(new XMLSerializer().serializeToString(clone).replace(/xmlns(:\w+)?="[^"]*"/g, ""))) { return ""; }     /* a part in another file */
    clone.setAttribute("xmlns", SVGNS);
    clone.setAttribute("xmlns:xlink", "http://www.w3.org/1999/xlink");
    if (view) { clone.setAttribute("viewBox", view.join(" ")); clone.setAttribute("preserveAspectRatio", "none"); }
    else if (!clone.getAttribute("viewBox")) { clone.setAttribute("viewBox", "0 0 " + (num(el.getAttribute("width")) || el.clientWidth || w) + " " + (num(el.getAttribute("height")) || el.clientHeight || h)); }
    clone.setAttribute("width", String(R(w)));
    clone.setAttribute("height", String(R(h)));
    xml = new XMLSerializer().serializeToString(clone);
    if (xml.length > 3000000) { return ""; }
    return "data:image/svg+xml;base64," + window.btoa(unescape(encodeURIComponent(xml)));
  }
  function svgPicture(el, cs, r, ctx, out) {
    var b = bounds(r), st, hard, data = "", it, g, m, view;
    if (ctx.textOnly || r.w < 1 || r.h < 1) { return; }
    st = clipState(b.x, b.y, b.w, b.h, ctx.clip);
    if (st === 2) { return; }
    hard = st === 1 && ctx.clip && !ctx.clip.soft;
    if (!r.rot && !hard && cs.overflow === "visible" && (m = el.getScreenCTM()) && m.a > 0 && m.d > 0) {     /* what sticks out of its box (labels of an axis) belongs to it */
      g = el.getBBox();
      b = { x: Math.min(r.x, m.a * g.x + m.e), y: Math.min(r.y, m.d * g.y + m.f) };
      r = { x: b.x, y: b.y, w: Math.max(r.x + r.w, m.a * (g.x + g.width) + m.e) - b.x, h: Math.max(r.y + r.h, m.d * (g.y + g.height) + m.f) - b.y };
      view = [(r.x - m.e) / m.a, (r.y - m.f) / m.d, r.w / m.a, r.h / m.d]; b = r;
    }
    if (!(pics.page && (hard || el.querySelector("foreignObject,filter,mask,image,pattern,animate,animateTransform,animateMotion,set") || el.getElementsByTagName("*").length > 2500))) {
      try { data = svgData(el, r.w, r.h, view); } catch (e) { data = ""; }
    }
    if (data) {
      it = { t: "img", x: R(r.x), y: R(r.y), w: R(r.w), h: R(r.h), src: data };
      if (ctx.op < 0.995) { it.op = R(ctx.op); }
      if (r.rot) { it.rot = r.rot; }
      out.push(it); notes.pictures++;
    } else if (pics.page) { piece("page", b.x, b.y, b.w, b.h, ctx, out); } else { note("drawing"); }
  }
  /* a canvas, a video, a frame: as the browser shows it right now */
  function embedded(el, cs, r, ctx, out) {
    var b = bounds(r), url = "", it;
    if (ctx.textOnly || r.w < 1 || r.h < 1 || clipState(b.x, b.y, b.w, b.h, ctx.clip) === 2) { return; }
    if (pics.page) { piece("page", b.x, b.y, b.w, b.h, ctx, out); return; }
    if (el.localName === "canvas") { try { url = el.toDataURL("image/png"); } catch (e) { url = ""; } }
    if (url) { it = { t: "img", x: R(r.x), y: R(r.y), w: R(r.w), h: R(r.h), src: url }; if (r.rot) { it.rot = r.rot; } out.push(it); notes.pictures++; } else { note(el.localName); }
  }

  /* ---------------------------------------------------------------- text */
  function decoOf(cs) {
    var d = cs.textDecorationLine || cs.textDecoration || "";
    return (/underline/.test(d) ? 1 : 0) | (/line-through/.test(d) ? 2 : 0);
  }
  function textColor(el, cs) {
    var fillc = cs.webkitTextFillColor, col = color(fillc && fillc !== cs.color ? fillc : cs.color), e = el, k, bcs, m, b, g;
    if (col) { return col; }
    /* letters filled with a gradient: the gradient (a straight one), or its first colour */
    for (k = 0; k < 4 && e && e.nodeType === 1; k++) {
      bcs = k ? window.getComputedStyle(e) : cs;
      if ((bcs.webkitBackgroundClip || bcs.backgroundClip) === "text") {
        m = (bcs.backgroundImage || "").match(/rgba?\([^)]*\)/g);
        if (m) { col = color(m[0]) || color(m[m.length - 1]); }
        if (!col) { col = color(bcs.backgroundColor); }
        if (col) {
          b = e.getBoundingClientRect();
          g = splitTop(bcs.backgroundImage || "").length === 1 ? linear(bcs.backgroundImage, b.width, b.height) : null;
          if (g) { return { c: col.c, o: col.o, g: { grad: g, x: b.left, y: b.top, w: b.width, h: b.height } }; }
          note("gradient in letters");
          return col;
        }
      }
      e = e.parentNode;
    }
    return null;
  }
  /* the look of the text of an element (null: it is not seen) */
  function styleOf(p) {
    var el = p.el, cs = p.cs, ctx = p.ctx, key = (p.link || "") + "|" + p.deco + "|" + ctx.op + "|" + ctx.sc, memo = styleMemo.get(el), st, col, z, va;
    if (!memo) { memo = {}; styleMemo.set(el, memo); }
    if (memo[key] !== undefined) { return memo[key]; }
    st = null;
    col = cs.visibility === "visible" ? textColor(el, cs) : null;
    z = num(cs.fontSize) * ctx.sc;
    if (col && z >= 0.5) {
      st = { z: R(z), mz: z, c: col.c, o: R(col.o * ctx.op), w: parseInt(cs.fontWeight, 10) || 400, i: /italic|oblique/.test(cs.fontStyle), fam: cs.fontFamily, m: metrics(cs), sc: ctx.sc, g: col.g || null };
      st.u = !!((p.deco | decoOf(cs)) & 1); st.k = !!((p.deco | decoOf(cs)) & 2);
      st.sp = cs.letterSpacing === "normal" ? 0 : R(num(cs.letterSpacing) * ctx.sc);
      st.tt = cs.textTransform; st.ws = cs.whiteSpace || "normal";
      if (cs.whiteSpaceCollapse === "preserve" || cs.whiteSpaceCollapse === "break-spaces") { st.ws = "pre-wrap"; } else if (cs.whiteSpaceCollapse === "preserve-breaks") { st.ws = "pre-line"; }
      va = cs.verticalAlign;
      st.sup = va === "super" || el.localName === "sup"; st.sub = va === "sub" || el.localName === "sub";
      if ((st.sup || st.sub) && el.parentNode && el.parentNode.nodeType === 1) { st.z = R(num(window.getComputedStyle(el.parentNode).fontSize) * ctx.sc); }
      st.href = /^(https?:|mailto:)/i.test(p.link || "") ? p.link : "";
    }
    memo[key] = st;
    return st;
  }
  function oneRun(s, st, f, fe, b) {
    var o = { s: s, f: f, z: st.z, c: st.c };
    if (fe) { o.fe = fe; }
    if (b) { o.b = 1; }
    if (st.i) { o.i = 1; }
    if (st.u) { o.u = 1; }
    if (st.k) { o.k = 1; }
    if (st.o < 0.995) { o.o = st.o; }
    if (st.sp) { o.sp = st.sp; }
    if (st.sup) { o.sup = 1; }
    if (st.sub) { o.sub = 1; }
    if (st.href) { o.href = st.href; }
    if (st.g) { o._g = st.g; }
    return o;
  }
  /* the runs of a piece of text in one look: one, or - when its Korean letters need "bold" and the others a
     heavier font of their own (or the other way round) - one per stretch of either kind */
  function runOut(s, st) {
    var fo = fontFor(st.fam, hasCjk(s), st.w), out = [], i, cur = "", kind = -1, k, ch, parts;
    if (fo.fe && fo.be === fo.b && /[\u00b7\u2010-\u2027\u2030-\u205e]/.test(s)) {
      /* Quotation marks, dashes, dots: PowerPoint takes them from the font for Korean when they stand in Korean
         text, the browser from the first font that has them. As runs of their own they come from that font. */
      parts = s.split(/([\u00b7\u2010-\u2027\u2030-\u205e]+)/);
      for (i = 0; i < parts.length; i++) { if (parts[i]) { out.push(i % 2 ? oneRun(parts[i], st, fo.f, "", fo.b) : oneRun(parts[i], st, fo.f, hasCjk(parts[i]) ? fo.fe : "", fo.b)); } }
      return out;
    }
    if (!fo.fe || fo.be === fo.b) { return [oneRun(s, st, fo.f, fo.fe, fo.b)]; }
    for (i = 0; i < s.length; i++) {
      ch = s.charAt(i);
      k = hasCjk(ch) ? 1 : 0;
      if (k !== kind && cur) { out.push(oneRun(cur, st, kind ? fo.fe : fo.f, "", kind ? fo.be : fo.b)); cur = ""; }
      kind = k; cur += ch;
    }
    if (cur) { out.push(oneRun(cur, st, kind ? fo.fe : fo.f, "", kind ? fo.be : fo.b)); }
    return out;
  }
  /* A gradient in letters lies over the element that has it; PowerPoint lays it over the whole text box. So its
     colour stops are moved to where they are in the box. */
  function gradRuns(list, bx, by, bw, bh) {
    var i, g, a, horiz, pts, j, p, px, out, lo;
    for (i = 0; i < list.length; i++) {
      g = list[i]._g;
      if (!g) { continue; }
      delete list[i]._g;
      if (bw < 1 || bh < 1) { continue; }
      a = g.grad.a * Math.PI / 180;
      horiz = Math.abs(Math.sin(a)) >= Math.abs(Math.cos(a));
      pts = [];
      for (j = 0; j < g.grad.s.length; j++) {
        p = g.grad.s[j][1];
        if (horiz) { px = Math.sin(a) > 0 ? g.x + p * g.w : g.x + (1 - p) * g.w; px = (px - bx) / bw; }
        else { px = Math.cos(a) < 0 ? g.y + p * g.h : g.y + (1 - p) * g.h; px = (px - by) / bh; }
        pts.push([g.grad.s[j][0], Math.round(Math.max(0, Math.min(1, px)) * 1000) / 1000, g.grad.s[j][2]]);
      }
      pts.sort(function (m, n) { return m[1] - n[1]; });
      out = [];
      if (pts[0][1] > 0.004) { out.push([pts[0][0], 0, pts[0][2]]); }
      for (j = 0; j < pts.length; j++) { out.push(pts[j]); }
      lo = pts[pts.length - 1];
      if (lo[1] < 0.996) { out.push([lo[0], 1, lo[2]]); }
      list[i].grad = { k: "l", a: horiz ? 90 : 180, s: out };
    }
    return list;
  }
  /* the runs of the characters a .. b of a text, without the white space at its end */
  function slice(runs, a, b, text, keep) {
    var out = [], pos = 0, i, s, e, t;
    while (!keep && b > a && /[ \n]/.test(text.charAt(b - 1))) { b--; }
    for (i = 0; i < runs.length; i++) {
      s = Math.max(a, pos); e = Math.min(b, pos + runs[i].s.length);
      if (e > s) { t = runs[i].s.slice(s - pos, e - pos); out = out.concat(runOut(t, runs[i].st)); }
      pos += runs[i].s.length;
    }
    return out;
  }
  function alignCss(cs) {
    var a = cs.textAlign, rtl = cs.direction === "rtl";
    if (/center/.test(a)) { return "c"; }
    if (/justify/.test(a)) { return "j"; }
    if (/right/.test(a) || (a === "end" && !rtl) || (a === "start" && rtl)) { return "r"; }
    return "l";
  }
  /* how a line that fills its box sits in what is around it: l, c or r */
  function gaps(x1, x2, a1, a2) {
    var gl = x1 - a1, gr = a2 - x2;
    if (Math.abs(gl - gr) <= 1.5 && gl > 2) { return "c"; }
    if (gr <= 1.5 && gl > 3) { return "r"; }
    return "l";
  }
  function contentBox(el, cs, sc) {
    var b = el.getBoundingClientRect();
    return { x1: b.left + (num(cs.borderLeftWidth) + num(cs.paddingLeft)) * sc, x2: b.right - (num(cs.borderRightWidth) + num(cs.paddingRight)) * sc,
      y1: b.top + (num(cs.borderTopWidth) + num(cs.paddingTop)) * sc, y2: b.bottom - (num(cs.borderBottomWidth) + num(cs.paddingBottom)) * sc };
  }
  function lineSeen(L, ctx) {
    var cy = (L.y1 + L.y2) / 2, c = ctx.clip;
    if (L.x2 <= 0 || L.x1 >= W || L.y2 <= 0 || L.y1 >= H) { return false; }
    return !c || (cy >= c.y1 - 1 && cy <= c.y2 + 1 && L.x1 < c.x2 - 1 && L.x2 > c.x1 + 1);
  }
  function lineHeight(cs, sc) { return cs.lineHeight === "normal" || !num(cs.lineHeight) ? 0 : R(num(cs.lineHeight) * sc); }
  /* Text that is turned: one text box, turned the same way. */
  function turned(G, runs, text, lines) {
    var ctx = G.ctx, host = G.host, hcs = G.cs, sc = ctx.sc, rad = ctx.rot * Math.PI / 180, co = Math.abs(Math.cos(rad)), si = Math.abs(Math.sin(rad)),
      x1 = 1e9, y1 = 1e9, x2 = -1e9, y2 = -1e9, i, st = runs[0].st, th, tw, cw, chh, lh, hb, it, all = slice(runs, 0, text.length, text);
    if (!all.length) { return; }
    for (i = 0; i < lines.length; i++) { x1 = Math.min(x1, lines[i].x1); y1 = Math.min(y1, lines[i].y1); x2 = Math.max(x2, lines[i].x2); y2 = Math.max(y2, lines[i].y2); }
    if ((x1 + x2) / 2 < 0 || (x1 + x2) / 2 > W || (y1 + y2) / 2 < 0 || (y1 + y2) / 2 > H) { return; }
    cw = (host.clientWidth - num(hcs.paddingLeft) - num(hcs.paddingRight)) * sc; chh = (host.clientHeight - num(hcs.paddingTop) - num(hcs.paddingBottom)) * sc;
    lh = lineHeight(hcs, sc) || st.mz * 1.2;
    if (!host.clientHeight || chh < lh * 1.7) {
      th = (st.m.a + st.m.d) * sc;
      tw = co > 0.35 ? ((x2 - x1) - th * si) / co : ((y2 - y1) - th * co) / si;
      if (!(tw > 1)) { tw = cw || (x2 - x1); }
      it = { t: "text", x: R((x1 + x2) / 2 - tw / 2), y: R((y1 + y2) / 2 - th / 2), w: R(tw), h: R(th), rot: R(ctx.rot), wrap: false, al: "c", va: "m", runs: gradRuns(all, 0, 0, 0, 0) };
    } else {
      hb = host.getBoundingClientRect();
      it = { t: "text", x: R(hb.left + hb.width / 2 - cw / 2), y: R(hb.top + hb.height / 2 - chh / 2), w: R(cw), h: R(chh), rot: R(ctx.rot), al: alignCss(hcs), va: "t", runs: gradRuns(all, 0, 0, 0, 0) };
      if (lineHeight(hcs, sc)) { it.lh = lineHeight(hcs, sc); }
    }
    G.out.push(it); notes.texts++;
  }
  /* Ends a stretch of running text: reads where the browser put every line and writes it as text boxes. */
  function flush(G) {
    var parts = G.parts, ctx = G.ctx, i, j, p, st, data, code, ch, rng, rs, single, rect, keep, preLine, pend = false, text = "", runs = [], lines = [], cur = null, lastSt = null, word = false,
      n, L, hcs = G.cs, cb, al, flexy, reg, pitch, dev, mn, mx, bx1, bx2, it, allSeen = true, lh, x1s, x2s, mids, just = /justify/.test(hcs.textAlign || ""), wide, spaced, prev = null, extra, cut = 0, stiff = false, all, any;
    G.parts = [];
    if (!parts.length) { return; }
    function append(s, style) {
      if (runs.length && runs[runs.length - 1].st === style) { runs[runs.length - 1].s += s; } else { runs.push({ s: s, st: style }); }
      text += s; lastSt = style;
    }
    function place(q, style) {
      var hgt;
      if (cur) { hgt = cur.y2 - cur.y1; }
      if (!cur || q.top > cur.y1 + hgt * 0.6 + 0.5 || q.bottom < cur.y1 + hgt * 0.35) {
        cur = { at: text.length, x1: q.left, x2: q.right, y1: q.top, y2: q.bottom, bz: style.mz, btop: q.top, m: style.m, sc: style.sc, word: 0 };
        lines.push(cur);
      } else {
        if (q.left < cur.x1) { cur.x1 = q.left; }
        if (q.right > cur.x2) { cur.x2 = q.right; }
        if (q.top < cur.y1) { cur.y1 = q.top; }
        if (q.bottom > cur.y2) { cur.y2 = q.bottom; }
        if (style.mz > cur.bz + 0.01) { cur.bz = style.mz; cur.btop = q.top; cur.m = style.m; cur.sc = style.sc; }
      }
    }
    /* room after the last letter: that letter gets it as letter spacing */
    function widen(g) {
      var last = runs.length ? runs[runs.length - 1] : null, len, k = 1, st2, key;
      if (!last || !last.s.length || /\n$/.test(last.s)) { return; }
      len = last.s.length;
      if (len >= 2 && last.s.charCodeAt(len - 1) >= 0xDC00 && last.s.charCodeAt(len - 1) <= 0xDFFF) { k = 2; }
      st2 = {};
      for (key in last.st) { if (last.st.hasOwnProperty(key)) { st2[key] = last.st[key]; } }
      st2.sp = R((last.st.sp || 0) + g);
      if (len === k) { last.st = st2; } else { runs.push({ s: last.s.slice(len - k), st: st2 }); last.s = last.s.slice(0, len - k); }
    }
    rng = document.createRange();
    for (i = 0; i < parts.length; i++) {
      p = parts[i];
      if (p.br) { if (text.length && lastSt) { append("\n", lastSt); } pend = false; continue; }
      if (p.gap) { widen(p.gap); prev = null; continue; }
      st = styleOf(p);
      if (!st) { continue; }
      data = p.n.data;
      rng.selectNodeContents(p.n);
      rs = rng.getClientRects();
      if (!rs.length) { continue; }                                /* not on the page (white space between boxes) */
      /* justified text, or text with wider word spaces: every space is as wide as the browser made it */
      wide = just || (p.cs.wordSpacing && num(p.cs.wordSpacing) !== 0);
      single = rs.length === 1 && !wide ? rs[0] : null;
      keep = st.ws === "pre" || st.ws === "pre-wrap" || st.ws === "break-spaces"; preLine = st.ws === "pre-line";
      if (keep) { stiff = true; }
      for (j = 0; j < data.length; j++) {
        code = data.charCodeAt(j); ch = data.charAt(j);
        if (code === 32 || code === 9 || code === 10 || code === 13 || code === 12) {
          if (keep) { if (code === 10) { append("\n", st); } else if (code !== 13) { append(code === 9 ? "    " : " ", st); } }
          else if (preLine && code === 10) { if (text.length) { append("\n", st); } pend = false; }
          else { pend = true; }
          word = false;
          continue;
        }
        if (code === 0xAD || code === 0x200B || code === 0xFEFF) { continue; }
        if (code >= 0xD800 && code <= 0xDBFF && j + 1 < data.length) { ch = data.substr(j, 2); }
        spaced = pend && text.length && !/[ \n]$/.test(text);
        if (spaced) { append(" ", st); }
        pend = false;
        if (single) { rect = single; }
        else { rng.setStart(p.n, j); rng.setEnd(p.n, j + ch.length); rect = rng.getClientRects()[0]; }
        if (rect && (rect.width > 0 || rect.height > 0)) {
          if (wide && spaced && prev && Math.abs(rect.top - prev.top) < prev.height * 0.5 && rect.left > prev.right) {
            extra = rect.left - prev.right - (st.m.sp * st.sc + (st.sp || 0));
            if (extra > 0.4) { widen(extra); stiff = true; }
          }
          place(rect, st);
          /* the first word of the line: it did not fit into the line before */
          if (cur.word >= 0) { if (cur.word && (spaced || hasCjk(ch) && p.cs.wordBreak !== "keep-all")) { cur.word = -cur.word; } else { cur.word = rect.right - cur.x1 || 0.1; } }
          prev = wide ? rect : null;
        }
        if (st.tt === "uppercase") { ch = ch.toUpperCase(); } else if (st.tt === "lowercase") { ch = ch.toLowerCase(); } else if (st.tt === "capitalize" && !word) { ch = ch.toUpperCase(); }
        word = /[A-Za-z0-9\u00c0-\u024f\u0400-\u04ff]/.test(ch);
        append(ch, st);
        if (ch.length === 2) { j++; }
      }
    }
    while (text.length && /[ \n]$/.test(text)) {
      text = text.slice(0, -1);
      runs[runs.length - 1].s = runs[runs.length - 1].s.slice(0, -1);
      if (!runs[runs.length - 1].s) { runs.pop(); }
    }
    while (lines.length && lines[lines.length - 1].at >= text.length) { lines.pop(); }
    n = lines.length;
    if (!text.length || !n || !runs.length) { return; }
    if (Math.abs(ctx.rot) >= 0.5) { turned(G, runs, text, lines); return; }
    for (i = 0; i < n; i++) {
      L = lines[i];
      L.end = i + 1 < n ? lines[i + 1].at : text.length;
      L.base = L.btop + ascent(L.m) * L.sc;
      L.ar = Math.round(L.m.a / (L.m.a + L.m.d) * 1000) / 1000;
      L.seen = lineSeen(L, ctx);
      if (!L.seen) { allSeen = false; }
    }
    cb = contentBox(G.host, hcs, ctx.sc);
    al = alignCss(hcs);
    if (al === "j") { al = "l"; }                                  /* the spaces carry it */
    flexy = /flex|grid/.test(hcs.display);
    lh = lineHeight(hcs, ctx.sc);
    /* one line: a text box that does not wrap, at the place of the line */
    function one(L, how) {
      var rr = slice(runs, L.at, L.end, text), o;
      if (!rr.length || !L.seen) { return; }
      o = { t: "text", x: R(L.x1), y: R(L.y1), w: R(L.x2 - L.x1), h: R(L.y2 - L.y1), wrap: false, base: R(L.base), bz: R(L.bz), ar: L.ar, runs: gradRuns(rr, L.x1, L.y1, L.x2 - L.x1, L.y2 - L.y1) };
      if (how !== "l") { o.al = how; }
      if (lh) { o.lh = lh; }
      G.out.push(o); notes.texts++;
    }
    function sideOf(L) {
      var par, pcs, pb;
      if (!flexy && cb.x2 - cb.x1 > L.x2 - L.x1 + 3) { return al === "j" ? "l" : al; }
      if (flexy) { return gaps(L.x1, L.x2, cb.x1, cb.x2); }
      par = G.host.parentNode;
      if (!par || par.nodeType !== 1) { return "l"; }
      pcs = window.getComputedStyle(par); pb = contentBox(par, pcs, ctx.sc);
      return gaps(L.x1, L.x2, pb.x1, pb.x2);
    }
    /* A width with which PowerPoint breaks the text where the browser did, though its letters may be a little wider or
       narrower: more than the longest line has, less than any line has together with the first word of the next. 0: none. */
    function freely() {
      var i, at, most = 0, least = 1e9, latin = false;
      for (i = 0; i < n; i++) {
        most = Math.max(most, lines[i].x2 - lines[i].x1);
        at = i + 1 < n ? lines[i + 1].at : 0;
        if (!at || text.charAt(at - 1) === "\n") { continue; }
        if (text.charAt(at - 1) !== " ") { if (!hasCjk(text.substr(at - 1, 2))) { return 0; } cut = 1; }
        if (!hasCjk(text.charAt(at))) { latin = true; }
        least = Math.min(least, lines[i].x2 - lines[i].x1 + Math.abs(lines[i + 1].word));
      }
      if (cut && latin) { return 0; }      /* PowerPoint breaks inside Korean words only where it may do so in Latin ones, too */
      return least > most * 1.03 ? (most + Math.min(least, most * 1.2)) / 2 : 0;
    }
    if (n === 1) { one(lines[0], sideOf(lines[0])); return; }
    /* several lines: one text box that wraps as the browser wrapped, when the lines stand the way a text box puts them */
    x1s = []; x2s = []; mids = [];
    for (i = 0; i < n; i++) { x1s.push(lines[i].x1); x2s.push(lines[i].x2); mids.push((lines[i].x1 + lines[i].x2) / 2); }
    function spread(a) { return Math.max.apply(null, a) - Math.min.apply(null, a); }
    reg = allSeen && (al === "c" ? spread(mids) <= 2.5 : (al === "r" ? spread(x2s) <= 2 : spread(x1s) <= 2));
    pitch = (lines[n - 1].base - lines[0].base) / (n - 1);
    dev = 0;
    for (i = 1; i < n; i++) { dev = Math.max(dev, Math.abs((lines[i].base - lines[i - 1].base) - pitch)); }
    if (dev > 1.5 || pitch < 1) { reg = false; }
    if (reg) {
      mn = Math.min.apply(null, x1s); mx = Math.max.apply(null, x2s);
      if (flexy || mn < cb.x1 - 1.5 || mx > cb.x2 + 1.5 || (al !== "c" && al !== "r" && mn > cb.x1 + 1.5)) { bx1 = mn; bx2 = mx; }
      else { bx1 = cb.x1; bx2 = cb.x2; }
      all = slice(runs, 0, text.length, text);
      for (i = 0, any = false; i < all.length; i++) { if (all[i]._g) { any = true; } }
      if (any) {
        all = [];
        for (i = 0; i < n; i++) { all = all.concat(gradRuns(slice(runs, lines[i].at, lines[i].end, text, i < n - 1), lines[i].x1, lines[i].y1, lines[i].x2 - lines[i].x1, lines[i].y2 - lines[i].y1)); }
      }
      it = { t: "text", x: R(bx1), y: R(lines[0].y1), w: R(bx2 - bx1), h: R(lines[n - 1].y2 - lines[0].y1), lh: R(pitch), base: R(lines[0].base), bz: R(lines[0].bz), ar: lines[0].ar, runs: all };
      if (al !== "l") { it.al = al; }
      wide = any || stiff ? 0 : freely();
      if (wide) {
        it.x = R(al === "c" ? (mn + mx - wide) / 2 : al === "r" ? mx - wide : mn); it.w = R(wide); it.cut = cut;
      } else {
        it.brk = [];
        for (i = 1; i < n; i++) { it.brk.push(lines[i].at); }
      }
      G.out.push(it); notes.texts++;
      return;
    }
    for (i = 0; i < n; i++) { one(lines[i], al === "c" || al === "r" ? al : "l"); }
  }

  /* ---------------------------------------------------------------- lists, fields, tables */
  function roman(n) {
    var v = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1], s = ["m", "cm", "d", "cd", "c", "xc", "l", "xl", "x", "ix", "v", "iv", "i"], out = "", i;
    if (n < 1 || n > 3999) { return String(n); }
    for (i = 0; i < v.length; i++) { while (n >= v[i]) { out += s[i]; n -= v[i]; } }
    return out;
  }
  function alpha(n) { var out = ""; if (n < 1) { return String(n); } while (n > 0) { n--; out = String.fromCharCode(97 + n % 26) + out; n = Math.floor(n / 26); } return out; }
  function counterText(n, kind) {
    if (kind === "decimal-leading-zero") { return (n >= 0 && n < 10 ? "0" : "") + n; }
    if (kind === "lower-alpha" || kind === "lower-latin") { return alpha(n); }
    if (kind === "upper-alpha" || kind === "upper-latin") { return alpha(n).toUpperCase(); }
    if (kind === "lower-roman") { return roman(n); }
    if (kind === "upper-roman") { return roman(n).toUpperCase(); }
    return String(n);
  }
  function firstChar(el) {
    var tw = document.createTreeWalker(el, 4, null), n, rng = document.createRange(), i, q;
    while ((n = tw.nextNode())) {
      for (i = 0; i < n.data.length; i++) {
        if (/\s/.test(n.data.charAt(i))) { continue; }
        rng.setStart(n, i); rng.setEnd(n, i + 1); q = rng.getClientRects()[0];
        if (q && q.height > 0) { return { rect: q, el: n.parentNode }; }
        break;
      }
    }
    return null;
  }
  /* the bullet or number of a list item */
  function marker(el, cs, r, ctx, out) {
    var type = cs.listStyleType, txt, k = 1, p, e, first, ms, mcs, z, col, fo, fcs, m, x2, base, it, bullet, asc, off, d, bx, by, zr;
    if (!type || type === "none" || Math.abs(ctx.rot) >= 0.5) { return; }      /* (also over a picture of the page: that one has no text, and so no bullets) */
    if (type === "disc") { txt = "\u2022"; } else if (type === "circle") { txt = "\u25e6"; } else if (type === "square") { txt = "\u25aa"; }
    else if (/^(decimal|decimal-leading-zero|lower-alpha|lower-latin|upper-alpha|upper-latin|lower-roman|upper-roman)$/.test(type)) {
      p = el.parentNode;
      if (p && p.nodeType === 1) {
        k = p.localName === "ol" && p.hasAttribute("start") ? parseInt(p.getAttribute("start"), 10) || 1 : 1;
        for (e = p.firstElementChild; e && e !== el; e = e.nextElementSibling) { if (e.localName === "li") { k = e.hasAttribute("value") ? (parseInt(e.getAttribute("value"), 10) || k) + 1 : k + 1; } }
        if (el.hasAttribute("value")) { k = parseInt(el.getAttribute("value"), 10) || k; }
      }
      txt = counterText(k, type) + ".";
    } else if (/^["']/.test(type)) { txt = type.replace(/^["']|["']$/g, ""); } else { txt = "\u2022"; }
    bullet = txt.length === 1 && txt.charCodeAt(0) > 0x2000;
    first = firstChar(el);
    if (!first || !txt) { return; }
    ms = window.getComputedStyle(el, "::marker");
    fcs = window.getComputedStyle(first.el.nodeType === 1 ? first.el : el);
    z = (num(ms.fontSize) || num(cs.fontSize)) * ctx.sc;
    col = color(ms.color) || color(cs.color);
    if (!col || z < 0.5) { return; }
    fo = fontFor(ms.fontFamily || cs.fontFamily, "", parseInt(ms.fontWeight, 10) || 400);
    m = metrics(fcs);
    base = first.rect.top + ascent(m) * ctx.sc;
    if ((type === "disc" || type === "circle" || type === "square") && (!ms.content || ms.content === "normal")) {
      /* The browser paints these itself, in pixels of the screen (zr of them to a px of the page): (2/3 of the
         height of the font + 1) / 2 wide, 2/3 of that height + 7 pixels before the text. */
      zr = screenPx();
      asc = Math.round(metrics(ms.fontSize ? ms : cs).a * zr); off = Math.floor(asc * 2 / 3); d = Math.floor((off + 1) / 2) / zr;
      if (cs.listStylePosition === "inside") { bx = first.rect.left - (0.5 * num(ms.fontSize || cs.fontSize) + d + 1 / zr) * ctx.sc; }
      else { bx = r.x + (num(cs.borderLeftWidth) + num(cs.paddingLeft) - (off + 7) / zr) * ctx.sc; }
      by = base + (Math.floor(3 * (asc - off) / 2) - asc) / zr * ctx.sc;
      it = { t: type === "square" ? "rect" : "ellipse", x: R(bx), y: R(by), w: R(d * ctx.sc), h: R(d * ctx.sc) };
      if (type === "circle") { it.line = col.c; it.lw = R(ctx.sc); if (col.o * ctx.op < 0.995) { it.lo = R(col.o * ctx.op); } }
      else { it.fill = col.c; if (col.o * ctx.op < 0.995) { it.op = R(col.o * ctx.op); } }
      if (lineSeen({ x1: bx, x2: bx + d * ctx.sc, y1: by, y2: by + d * ctx.sc }, ctx)) { out.push(it); notes.boxes++; }
      return;
    }
    x2 = r.x + (num(cs.borderLeftWidth) + num(cs.paddingLeft)) * ctx.sc - (bullet ? 0.5 : 0.28) * z;
    if (cs.listStylePosition === "inside") { x2 = first.rect.left - 0.3 * z; }
    it = { t: "text", x: R(x2 - 4 * z), y: R(first.rect.top), w: R(4 * z), h: R(first.rect.height), wrap: false, al: "r", base: R(base), bz: R(num(fcs.fontSize) * ctx.sc), ar: Math.round(m.a / (m.a + m.d) * 1000) / 1000,
      runs: [{ s: txt, f: fo.f, z: R(z), c: col.c }] };
    if (col.o * ctx.op < 0.995) { it.runs[0].o = R(col.o * ctx.op); }
    if (fo.b) { it.runs[0].b = 1; }
    if (lineSeen({ x1: x2 - z, x2: x2, y1: first.rect.top, y2: first.rect.bottom }, ctx)) { out.push(it); notes.texts++; }
  }
  /* an input field, a text area, a choice: its box and what is written in it */
  function field(el, cs, r, ctx, out) {
    var tag = el.localName, type = String(el.type || "").toLowerCase(), b = bounds(r), L, val, col, ph = false, q, fo, it, run, ax, ay;
    if (r.w < 1 || r.h < 1 || clipState(b.x, b.y, b.w, b.h, ctx.clip) === 2) { return; }
    if ((tag === "input" && !/^(text|search|email|url|tel|number|password|date|time|datetime-local|month|week|)$/.test(type)) || (tag === "select" && el.multiple)) {
      if (!ctx.textOnly) { if (pics.page) { piece("page", b.x, b.y, b.w, b.h, ctx, out); } else { note("form control"); } }
      return;
    }
    if (!ctx.textOnly) { L = look(el, cs, r.w, r.h, ctx.sc); if (L.any) { box(el, cs, r, ctx, out, L); } }
    if (tag === "select") {
      val = el.selectedIndex >= 0 && el.options[el.selectedIndex] ? el.options[el.selectedIndex].text : "";
      col = textColor(el, cs);
      if (col && !r.rot && (cs.appearance || cs.webkitAppearance) !== "none" && r.w > 24 * ctx.sc) {
        /* the arrow the browser draws at its right end */
        ax = r.x + r.w - (num(cs.borderRightWidth) + 4) * ctx.sc; ay = r.y + r.h / 2;
        out.push({ t: "line", x1: R(ax - 8 * ctx.sc), y1: R(ay - 2 * ctx.sc), x2: R(ax - 4 * ctx.sc), y2: R(ay + 2 * ctx.sc), line: col.c, lw: R(ctx.sc) });
        out.push({ t: "line", x1: R(ax - 4 * ctx.sc), y1: R(ay + 2 * ctx.sc), x2: R(ax), y2: R(ay - 2 * ctx.sc), line: col.c, lw: R(ctx.sc) });
      }
    }
    else { val = el.value || ""; if (type === "password") { val = val.replace(/[\s\S]/g, "\u2022"); } }
    col = textColor(el, cs);
    if (!val) { val = el.getAttribute("placeholder") || ""; ph = true; col = color(window.getComputedStyle(el, "::placeholder").color) || col; }
    if (!val || !col || cs.visibility !== "visible") { return; }
    q = inner(r, cs, ctx.sc);
    fo = fontFor(cs.fontFamily, hasCjk(val), parseInt(cs.fontWeight, 10) || 400);
    run = { s: tag === "textarea" ? val : val.replace(/\s+/g, " "), f: fo.f, z: R(num(cs.fontSize) * ctx.sc), c: col.c };
    if (fo.fe) { run.fe = fo.fe; }
    if (col.o * ctx.op < 0.995) { run.o = R(col.o * ctx.op); }
    if (fo.b || fo.be) { run.b = 1; }
    it = { t: "text", x: R(q.x), y: R(q.y), w: R(q.w), h: R(q.h), wrap: tag === "textarea", va: tag === "textarea" ? "t" : "m", runs: [run] };
    if (alignCss(cs) !== "l") { it.al = alignCss(cs); }
    if (r.rot) { it.rot = r.rot; }
    out.push(it); notes.texts++;
  }
  /* the running text of a table cell, without places */
  function cellRuns(cell, ctx) {
    var parts = [], runs = [], text = "", pend = false, i, j, p, st, data, code, ch, out = [];
    function gather(parent, pcs, link, deco) {
      var node, cs;
      for (node = parent.firstChild; node; node = node.nextSibling) {
        if (node.nodeType === 3) { parts.push({ n: node, el: parent, cs: pcs, link: link, deco: deco, ctx: ctx }); continue; }
        if (node.nodeType !== 1 || SKIP[node.localName]) { continue; }
        if (node.localName === "br") { parts.push({ br: true }); continue; }
        cs = window.getComputedStyle(node);
        if (cs.display === "none") { continue; }
        gather(node, cs, node.localName === "a" && node.href ? node.href : link, deco | decoOf(cs));
        if (cs.display !== "inline" && cs.display !== "contents") { parts.push({ br: true }); }
      }
    }
    gather(cell, window.getComputedStyle(cell), "", 0);
    for (i = 0; i < parts.length; i++) {
      p = parts[i];
      if (p.br) { if (text.length && !/\n$/.test(text)) { runs[runs.length - 1].s += "\n"; text += "\n"; } pend = false; continue; }
      if (p.gap) { continue; }
      st = styleOf(p);
      if (!st) { continue; }
      data = p.n.data;
      for (j = 0; j < data.length; j++) {
        code = data.charCodeAt(j); ch = data.charAt(j);
        if (code === 32 || code === 9 || code === 10 || code === 13 || code === 12) { pend = true; continue; }
        if (pend) { if (text.length && !/[ \n]$/.test(text)) { ch = " " + ch; } pend = false; }
        if (st.tt === "uppercase") { ch = ch.toUpperCase(); } else if (st.tt === "lowercase") { ch = ch.toLowerCase(); }
        if (runs.length && runs[runs.length - 1].st === st) { runs[runs.length - 1].s += ch; } else { runs.push({ s: ch, st: st }); }
        text += ch;
      }
    }
    return gradRuns(slice(runs, 0, text.length, text), 0, 0, 0, 0);
  }
  function simpleCell(cell) {
    var all = cell.querySelectorAll("*"), i, d;
    for (i = 0; i < all.length; i++) {
      if (all[i].localName === "br") { continue; }
      d = window.getComputedStyle(all[i]).display;
      if (d !== "inline" && d !== "none" && d !== "contents") { return false; }
    }
    return true;
  }
  /* a table whose cells hold plain text: a PowerPoint table. false: it is drawn box by box instead */
  function table(el, cs, r, ctx, out) {
    var rows = el.rows, nr = rows ? rows.length : 0, occ = [], info = [], ncol = 0, i, j, a, b, c, cell, rs, csn, xs = [], ys = [], q, grid = [], o, ccs, bg, e, sides, k, L, pad, va, col;
    if (!nr || nr > 60 || ctx.textOnly) { return false; }
    if (cs.borderCollapse !== "collapse" && num(String(cs.borderSpacing).split(" ")[0]) > 0.5) { return false; }
    if (el.querySelector("table,img,svg,canvas,video,input,button,select,textarea,ul,ol")) { return false; }
    if (clipState(r.x, r.y, r.w, r.h, ctx.clip) !== 0) { return false; }
    for (i = 0; i < nr; i++) {
      c = 0; occ[i] = occ[i] || [];
      for (j = 0; j < rows[i].cells.length; j++) {
        cell = rows[i].cells[j];
        while (occ[i][c]) { c++; }
        rs = Math.min(cell.rowSpan || 1, nr - i); csn = cell.colSpan || 1;
        for (a = 0; a < rs; a++) { occ[i + a] = occ[i + a] || []; for (b = 0; b < csn; b++) { occ[i + a][c + b] = true; } }
        info.push({ cell: cell, r: i, c: c, rs: rs, cs: csn });
        c += csn;
        if (c > ncol) { ncol = c; }
      }
    }
    if (!ncol || ncol > 40) { return false; }
    for (i = 0; i < info.length; i++) {
      if (!simpleCell(info[i].cell)) { return false; }
      q = info[i].cell.getBoundingClientRect();
      if (xs[info[i].c] === undefined) { xs[info[i].c] = q.left; }
      if (xs[info[i].c + info[i].cs] === undefined) { xs[info[i].c + info[i].cs] = q.right; }
      if (ys[info[i].r] === undefined) { ys[info[i].r] = q.top; }
      if (ys[info[i].r + info[i].rs] === undefined) { ys[info[i].r + info[i].rs] = q.bottom; }
    }
    for (i = 0; i <= ncol; i++) { if (xs[i] === undefined || (i && xs[i] <= xs[i - 1])) { return false; } }
    for (i = 0; i <= nr; i++) { if (ys[i] === undefined || (i && ys[i] <= ys[i - 1])) { return false; } }
    L = look(el, cs, r.w, r.h, ctx.sc);
    if (L.any) { box(el, cs, r, ctx, out, L); }
    for (i = 0; i < nr; i++) { grid[i] = []; for (j = 0; j < ncol; j++) { grid[i][j] = null; } }
    sides = [["bt", "Top"], ["br", "Right"], ["bb", "Bottom"], ["bl", "Left"]];
    for (i = 0; i < info.length; i++) {
      cell = info[i].cell; ccs = window.getComputedStyle(cell);
      o = { runs: cellRuns(cell, ctx) };
      if (!o.runs.length) { delete o.runs; }
      bg = null;
      for (e = cell; e && e !== el && !bg; e = e.parentNode) { bg = color(window.getComputedStyle(e).backgroundColor); }
      if (bg) { o.fill = bg.c; if (bg.o * ctx.op < 0.995) { o.op = R(bg.o * ctx.op); } }
      for (k = 0; k < 4; k++) {
        col = color(ccs["border" + sides[k][1] + "Color"]);
        if (col && num(ccs["border" + sides[k][1] + "Width"]) > 0 && !/none|hidden/.test(ccs["border" + sides[k][1] + "Style"])) { o[sides[k][0]] = [col.c, R(num(ccs["border" + sides[k][1] + "Width"]) * ctx.sc)]; }
      }
      pad = [R(num(ccs.paddingTop) * ctx.sc), R(num(ccs.paddingRight) * ctx.sc), R(num(ccs.paddingBottom) * ctx.sc), R(num(ccs.paddingLeft) * ctx.sc)];
      o.pad = pad;
      va = ccs.verticalAlign;
      o.va = va === "middle" ? "m" : (va === "bottom" ? "b" : "t");
      if (alignCss(ccs) !== "l") { o.al = alignCss(ccs); }
      if (lineHeight(ccs, ctx.sc)) { o.lh = lineHeight(ccs, ctx.sc); }
      if (info[i].rs > 1 || info[i].cs > 1) { o.span = [info[i].rs, info[i].cs]; }
      grid[info[i].r][info[i].c] = o;
    }
    o = { t: "table", x: R(xs[0]), y: R(ys[0]), w: R(xs[ncol] - xs[0]), h: R(ys[nr] - ys[0]), cols: [], rows: [], cells: grid };
    for (i = 0; i < ncol; i++) { o.cols.push(R(xs[i + 1] - xs[i])); }
    for (i = 0; i < nr; i++) { o.rows.push(R(ys[i + 1] - ys[i])); }
    out.push(o); notes.tables++;
    return true;
  }

  /* ---------------------------------------------------------------- the walk */
  function isLayer(cs, pcs) {
    if (cs.position !== "static") { return true; }
    if (num(cs.opacity) < 1 && cs.opacity !== "") { return true; }
    if ((cs.transform && cs.transform !== "none") || (cs.filter && cs.filter !== "none") || (cs.mixBlendMode && cs.mixBlendMode !== "normal") || cs.isolation === "isolate") { return true; }
    return cs.zIndex !== "auto" && !!pcs && /flex|grid/.test(pcs.display);
  }
  function zOf(cs) { return cs.zIndex === "auto" ? 0 : parseInt(cs.zIndex, 10) || 0; }
  /* Enters an element: draws its own box (or the whole of it, when it is a picture, a field, a table). Returns
     what holds for its content, or null when there is nothing more to read in it. */
  function enter(el, cs, ctx, out) {
    var tag = el.localName, op = cs.opacity === "" ? 1 : num(cs.opacity), m, n, r, b, L, seen, done, c, rad, q, x1, y1, x2, y2;
    if (op < 0.01) { return null; }
    n = { op: ctx.op * op, rot: ctx.rot, sc: ctx.sc, clip: ctx.clip, textOnly: ctx.textOnly, link: ctx.link };
    if (cs.transform && cs.transform !== "none") {
      m = matrix(cs.transform);
      if (m && m.flat) { return null; }
      if (m && m.odd) {
        /* skewed or turned in space: PowerPoint has nothing like it - the picture of it, as it is */
        b = el.getBoundingClientRect();
        if (cs.visibility === "visible") { if (pics.full) { piece("full", b.left, b.top, b.width, b.height, n, out); } else { note("transform"); } }
        return null;
      }
      if (m) { n.rot += m.rot; n.sc *= m.sc; }
    }
    if (n.rot > 180) { n.rot -= 360; } else if (n.rot <= -180) { n.rot += 360; }
    seen = cs.visibility === "visible";
    r = rectOf(el, n);
    b = bounds(r);
    if (el.namespaceURI === SVGNS) { if (tag === "svg" && seen) { svgPicture(el, cs, r, n, out); } return null; }
    /* asked for as a picture, or text that runs from top to bottom */
    if (el.getAttribute("data-shape") === "picture" || !/^horizontal/.test(cs.writingMode || "horizontal")) { if (seen) { if (pics.full) { piece("full", b.x, b.y, b.w, b.h, n, out); } else { note("picture of an element"); } } return null; }
    if (tag === "a" && el.href) { n.link = el.href; }
    if (seen) {
      if (tag === "img") { picture(el, cs, r, n, out); return null; }
      if (EMBED[tag]) { embedded(el, cs, r, n, out); return null; }
      if (tag === "input" || tag === "textarea" || tag === "select") { field(el, cs, r, n, out); return null; }
      if (tag === "table" && el.getAttribute("data-shape") !== "boxes" && Math.abs(n.rot) < 0.5 && table(el, cs, r, n, out)) { return null; }
      if (!n.textOnly) {
        L = look(el, cs, r.w, r.h, n.sc);
        if (L.any) { done = box(el, cs, r, n, out, L); if (done === "page") { n.textOnly = true; } }
      }
      if (cs.display === "list-item") { marker(el, cs, r, n, out); }
    }
    /* what its content is clipped to */
    if ((cs.overflowX !== "visible" || cs.overflowY !== "visible") && el !== document.body && Math.abs(n.rot) < 0.5) {
      x1 = b.x + num(cs.borderLeftWidth) * n.sc; y1 = b.y + num(cs.borderTopWidth) * n.sc; x2 = b.x + b.w - num(cs.borderRightWidth) * n.sc; y2 = b.y + b.h - num(cs.borderBottomWidth) * n.sc;
      c = ctx.clip; rad = radii(cs, b.w, b.h, n.sc);
      q = { x1: x1, y1: y1, x2: x2, y2: y2, soft: false, rr: c ? c.rr : null, bx1: c ? c.bx1 : 0, by1: c ? c.by1 : 0, bx2: c ? c.bx2 : 0, by2: c ? c.by2 : 0 };
      if (cs.overflowX === "visible") { q.x1 = -1e6; q.x2 = 1e6; }
      if (cs.overflowY === "visible") { q.y1 = -1e6; q.y2 = 1e6; }
      if (c) { q.x1 = Math.max(q.x1, c.x1); q.y1 = Math.max(q.y1, c.y1); q.x2 = Math.min(q.x2, c.x2); q.y2 = Math.min(q.y2, c.y2); }
      if (rad.any) { q.rr = rad.r; q.bx1 = x1; q.by1 = y1; q.bx2 = x2; q.by2 = y2; }
      n.clip = q;
    }
    return n;
  }
  function inlineWalk(parent, pcs, ctx, out, layers, G, link, deco) {
    var node, tag, cs, d, sub, gap;
    for (node = parent.firstChild; node; node = node.nextSibling) {
      if (node.nodeType === 3) { if (node.data) { G.parts.push({ n: node, el: parent, cs: pcs, link: link, deco: deco, ctx: ctx }); } continue; }
      if (node.nodeType !== 1) { continue; }
      tag = node.localName;
      if (SKIP[tag]) { continue; }
      if (tag === "br") { G.parts.push({ br: true }); continue; }
      cs = window.getComputedStyle(node);
      d = cs.display;
      if (d === "none") { continue; }
      if (node.matches && node.matches(UI)) { continue; }
      if (isLayer(cs, pcs)) { flush(G); layers.push({ z: zOf(cs), n: layers.length, el: node, cs: cs, ctx: ctx }); continue; }
      if (d === "contents") { inlineWalk(node, cs, ctx, out, layers, G, link, deco); continue; }
      if (d === "inline" && !REPLACED[tag] && node.namespaceURI === XHTML) {
        if (cs.visibility === "visible") { inlineBox(node, cs, ctx, out); }
        gap = (num(cs.marginLeft) + num(cs.borderLeftWidth) + num(cs.paddingLeft)) * ctx.sc;
        if (gap > 0.3) { G.parts.push({ gap: gap }); }
        inlineWalk(node, cs, ctx, out, layers, G, tag === "a" && node.href ? node.href : link, deco | decoOf(cs));
        gap = (num(cs.marginRight) + num(cs.borderRightWidth) + num(cs.paddingRight)) * ctx.sc;
        if (gap > 0.3) { G.parts.push({ gap: gap }); }
        continue;
      }
      flush(G);
      sub = enter(node, cs, ctx, out);
      if (sub) { children(node, cs, sub, out, layers); }
    }
  }
  function children(el, cs, ctx, out, layers) {
    var G = { parts: [], host: el, cs: cs, ctx: ctx, out: out };
    inlineWalk(el, cs, ctx, out, layers, G, ctx.link || "", 0);
    flush(G);
  }
  /* An element that is painted as a layer of its own: itself, what lies under its content, its content, what
     lies over it - the order in which the browser paints. */
  function context(el, cs, ctx) {
    var head = [], body = [], layers = [], sub, out, i;
    sub = enter(el, cs, ctx, head);
    if (sub) { children(el, cs, sub, body, layers); }
    layers.sort(function (a, b) { return (a.z - b.z) || (a.n - b.n); });
    out = head;
    for (i = 0; i < layers.length; i++) { if (layers[i].z < 0) { out = out.concat(context(layers[i].el, layers[i].cs, layers[i].ctx)); } }
    out = out.concat(body);
    for (i = 0; i < layers.length; i++) { if (layers[i].z >= 0) { out = out.concat(context(layers[i].el, layers[i].cs, layers[i].ctx)); } }
    return out;
  }

  /* ---------------------------------------------------------------- ::before and ::after */
  /* The page reader reads elements. What a style sheet adds before or after the content of an element is no
     element, so for the time of the reading each one is put into the page as a real element that looks the same. */
  var made = [], madeStyle = null;
  function cssString(str, i) {
    var q = str.charAt(i), j = i + 1, s = "", m;
    while (j < str.length && str.charAt(j) !== q) {
      if (str.charAt(j) === "\\") {
        m = /^[0-9a-fA-F]{1,6}/.exec(str.slice(j + 1, j + 7));
        if (m) { s += String.fromCodePoint ? String.fromCodePoint(parseInt(m[0], 16)) : String.fromCharCode(parseInt(m[0], 16)); j += 1 + m[0].length; if (str.charAt(j) === " ") { j++; } continue; }
        j++;
        if (str.charAt(j) !== "\n") { s += str.charAt(j); }
        j++;
        continue;
      }
      s += str.charAt(j); j++;
    }
    return { s: s, end: j + 1 };
  }
  /* the text of a "content" value; counters are looked up in vals */
  function contentText(str, el, vals) {
    var out = "", i = 0, c, r, m, rest, url = "", v;
    while (i < str.length) {
      c = str.charAt(i);
      if (c === '"' || c === "'") { r = cssString(str, i); out += r.s; i = r.end; continue; }
      rest = str.slice(i);
      if ((m = /^attr\(\s*([^)\s,]+)[^)]*\)/.exec(rest))) { out += el.getAttribute(m[1]) || ""; i += m[0].length; continue; }
      if ((m = /^counter\(\s*([\w-]+)\s*(?:,\s*([\w-]+))?\s*\)/.exec(rest)) || (m = /^counters\(\s*([\w-]+)\s*,\s*(?:"[^"]*"|'[^']*')\s*(?:,\s*([\w-]+))?\s*\)/.exec(rest))) {
        v = vals && vals[m[1]] !== undefined ? vals[m[1]] : 0;
        out += counterText(v, m[2] || "decimal"); i += m[0].length; continue;
      }
      if ((m = /^(open-quote|close-quote|no-open-quote|no-close-quote)/.exec(rest))) { out += m[1] === "open-quote" ? "\u201c" : (m[1] === "close-quote" ? "\u201d" : ""); i += m[0].length; continue; }
      if ((m = /^url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*))\s*\)/.exec(rest))) { url = m[1] || m[2] || m[3] || ""; i += m[0].length; continue; }
      if (c === "/") { break; }
      i++;
    }
    return { text: out, url: url };
  }
  function counterList(str) {
    var out = {}, p, i;
    if (!str || str === "none") { return null; }
    p = str.split(/\s+/);
    for (i = 0; i < p.length; i++) { if (/^-?\d+$/.test(p[i + 1] || "")) { out[p[i]] = parseInt(p[i + 1], 10); i++; } else if (p[i]) { out[p[i]] = null; } }
    return out;
  }
  /* the values of the counters at every ::before / ::after that shows one */
  function countAll(wanted) {
    var stack = {};
    function apply(cs, parent) {
      var re = counterList(cs.counterReset), se = counterList(cs.counterSet), inc = counterList(cs.counterIncrement), k, st;
      for (k in re) { if (re.hasOwnProperty(k)) { st = stack[k] = stack[k] || []; if (st.length && st[st.length - 1].parent === parent) { st.pop(); } st.push({ parent: parent, v: re[k] === null ? 0 : re[k] }); } }
      for (k in inc) { if (inc.hasOwnProperty(k)) { st = stack[k] = stack[k] || []; if (!st.length) { st.push({ parent: parent, v: 0 }); } st[st.length - 1].v += inc[k] === null ? 1 : inc[k]; } }
      for (k in se) { if (se.hasOwnProperty(k)) { st = stack[k] = stack[k] || []; if (!st.length) { st.push({ parent: parent, v: 0 }); } st[st.length - 1].v = se[k] === null ? 0 : se[k]; } }
    }
    function snap() { var o = {}, k; for (k in stack) { if (stack.hasOwnProperty(k) && stack[k].length) { o[k] = stack[k][stack[k].length - 1].v; } } return o; }
    function leave(el) { var k, st; for (k in stack) { if (stack.hasOwnProperty(k)) { st = stack[k]; while (st.length && st[st.length - 1].parent === el) { st.pop(); } } } }
    function visit(el) {
      var cs = window.getComputedStyle(el), ps, e, w = wanted.get(el);
      if (cs.display === "none") { return; }
      apply(cs, el.parentNode);
      ps = window.getComputedStyle(el, "::before");
      if (ps.content && ps.content !== "none" && ps.content !== "normal") { apply(ps, el); if (w && w.before) { w.before.vals = snap(); } }
      for (e = el.firstElementChild; e; e = e.nextElementSibling) { if (e.namespaceURI === XHTML) { visit(e); } }
      ps = window.getComputedStyle(el, "::after");
      if (ps.content && ps.content !== "none" && ps.content !== "normal") { apply(ps, el); if (w && w.after) { w.after.vals = snap(); } }
      leave(el);
    }
    visit(document.body);
  }
  function materialise() {
    var all = document.body.querySelectorAll("*"), list = [], i, k, el, cs, content, j, p, v, decl, one, counted = false, wanted = new Map(), w, node, t, img;
    for (i = 0; i < all.length; i++) {
      el = all[i];
      if (el.namespaceURI !== XHTML || NOPSEUDO[el.localName] || SKIP[el.localName]) { continue; }
      for (k = 0; k < 2; k++) {
        cs = window.getComputedStyle(el, k ? "::after" : "::before");
        content = cs.content;
        if (!content || content === "none" || content === "normal" || cs.display === "none") { continue; }
        decl = "";
        for (j = 0; j < cs.length; j++) {
          p = cs[j];
          if (p === "content" || /^counter-/.test(p) || /^(animation|transition)/.test(p)) { continue; }
          v = cs.getPropertyValue(p);
          if (v) { decl += p + ":" + v + " !important;"; }
        }
        one = { el: el, after: !!k, css: decl + "animation:none !important;transition:none !important;", content: content, vals: null };
        list.push(one);
        if (/counters?\(/.test(content)) { counted = true; w = wanted.get(el) || {}; w[k ? "after" : "before"] = one; wanted.set(el, w); }
      }
    }
    if (!list.length) { return; }
    if (counted) { try { countAll(wanted); } catch (e) { note("counter"); } }
    for (i = 0; i < list.length; i++) {
      one = list[i];
      t = contentText(one.content, one.el, one.vals);
      node = document.createElement("span");
      node.setAttribute("data-ph-pseudo", one.after ? "after" : "before");
      node.setAttribute("style", one.css);
      if (t.url) { img = document.createElement("img"); img.src = t.url; node.appendChild(img); } else if (t.text) { node.textContent = t.text; }
      one.node = node;
    }
    madeStyle = document.createElement("style");
    madeStyle.textContent = "[data-ph-nb]::before{content:none !important;display:none !important}[data-ph-na]::after{content:none !important;display:none !important}";
    document.head.appendChild(madeStyle);
    for (i = 0; i < list.length; i++) {
      one = list[i];
      if (one.after) { one.el.appendChild(one.node); one.el.setAttribute("data-ph-na", ""); } else { one.el.insertBefore(one.node, one.el.firstChild); one.el.setAttribute("data-ph-nb", ""); }
      made.push(one);
    }
  }
  function dematerialise() {
    var i, one;
    for (i = 0; i < made.length; i++) {
      one = made[i];
      try { if (one.node.parentNode) { one.node.parentNode.removeChild(one.node); } one.el.removeAttribute(one.after ? "data-ph-na" : "data-ph-nb"); } catch (e) {}
    }
    made = [];
    if (madeStyle && madeStyle.parentNode) { madeStyle.parentNode.removeChild(madeStyle); }
    madeStyle = null;
  }

  /* ---------------------------------------------------------------- the page for its pictures */
  function finish() {
    var list, i, t;
    try {
      list = document.getAnimations ? document.getAnimations() : [];
      for (i = 0; i < list.length; i++) {
        try { t = list[i].effect && list[i].effect.getComputedTiming ? list[i].effect.getComputedTiming() : null; if (t && isFinite(t.endTime) && list[i].playState !== "finished") { list[i].finish(); } } catch (e) {}
      }
    } catch (e2) {}
  }
  var frozen = [], bareStyle = null;
  /* Prepares the page for a picture the host takes of it:
       1  without its text (text boxes come on top of pieces of this picture)
       2  only its background
       3  without its text and without the content of the elements marked by plan()
       0  as it was
     Colours that follow the text colour (borders, drawings) are kept as they are first. */
  S.bare = function (mode) {
    var root = document.documentElement, all, i, el, cs, keep, set;
    function fix(prop, value) { if (value) { el.style.setProperty(prop, value, "important"); } }
    if (mode && !bareStyle) {
      finish();
      all = document.body.querySelectorAll("*");
      set = [];
      for (i = 0; i < all.length; i++) {
        el = all[i]; cs = window.getComputedStyle(el);
        if (cs.display === "none") { continue; }
        keep = null;
        if (el.namespaceURI === SVGNS) { keep = [["fill", cs.fill], ["stroke", cs.stroke]]; }
        else if (el.namespaceURI === XHTML) {
          keep = [];
          if (num(cs.borderTopWidth) + num(cs.borderRightWidth) + num(cs.borderBottomWidth) + num(cs.borderLeftWidth) > 0) {
            keep.push(["border-top-color", cs.borderTopColor], ["border-right-color", cs.borderRightColor], ["border-bottom-color", cs.borderBottomColor], ["border-left-color", cs.borderLeftColor]);
          }
          if (cs.boxShadow && cs.boxShadow !== "none") { keep.push(["box-shadow", cs.boxShadow]); }
          if (color(cs.backgroundColor)) { keep.push(["background-color", cs.backgroundColor]); }
          if (num(cs.outlineWidth) > 0 && cs.outlineStyle !== "none") { keep.push(["outline-color", cs.outlineColor]); }
          if ((cs.webkitBackgroundClip || cs.backgroundClip) === "text") { keep.push(["@cliptext", "1"]); }
        }
        if (keep && keep.length) { set.push([el, keep]); }
      }
      for (i = 0; i < set.length; i++) {
        el = set[i][0];
        frozen.push([el, el.getAttribute("style"), false]);
        for (all = set[i][1], cs = 0; cs < all.length; cs++) {
          if (all[cs][0] === "@cliptext") { el.setAttribute("data-ph-cliptext", ""); frozen[frozen.length - 1][2] = true; } else { fix(all[cs][0], all[cs][1]); }
        }
      }
      bareStyle = document.createElement("style");
      bareStyle.textContent =
        "html.ph-bare *,html.ph-bare *::before,html.ph-bare *::after{color:transparent !important;-webkit-text-fill-color:transparent !important;-webkit-text-stroke-color:transparent !important;text-shadow:none !important;text-decoration-color:transparent !important;caret-color:transparent !important;transition:none !important}" +
        "html.ph-bare *::marker{color:transparent !important}html.ph-bare *::placeholder{color:transparent !important;-webkit-text-fill-color:transparent !important}" +
        "html.ph-bare [data-ph-cliptext]{background-image:none !important}" +
        "html.ph-bare " + UI.split(",").join(",html.ph-bare ") + "{visibility:hidden !important}" +
        "html.ph-ground body *,html.ph-ground body::before,html.ph-ground body::after{visibility:hidden !important}" +
        "html.ph-peelview [data-ph-peel] *,html.ph-peelview [data-ph-peel]::before,html.ph-peelview [data-ph-peel]::after{visibility:hidden !important}";
      document.head.appendChild(bareStyle);
    }
    root.classList.remove("ph-bare"); root.classList.remove("ph-ground"); root.classList.remove("ph-peelview");
    if (mode) {
      root.classList.add("ph-bare");
      if (mode === 2) { root.classList.add("ph-ground"); }
      if (mode === 3) { root.classList.add("ph-peelview"); }
    } else {
      for (i = 0; i < frozen.length; i++) {
        el = frozen[i][0];
        if (frozen[i][1] === null) { el.removeAttribute("style"); } else { el.setAttribute("style", frozen[i][1]); }
        if (frozen[i][2]) { el.removeAttribute("data-ph-cliptext"); }
      }
      frozen = [];
      if (bareStyle && bareStyle.parentNode) { bareStyle.parentNode.removeChild(bareStyle); }
      bareStyle = null;
    }
    return mode || 0;
  };
  function begin(o) {
    var i, inst;
    opts = o || {};
    pics = opts.pictures || {};
    /* the page without its scroll bars */
    W = document.documentElement.clientWidth || window.innerWidth; H = document.documentElement.clientHeight || window.innerHeight;
    notes = { texts: 0, boxes: 0, pictures: 0, pieces: 0, tables: 0, skipped: {}, fonts: {}, missing: {} };
    installed = null;
    inst = opts.installed && opts.installed.length ? opts.installed : S.installed;
    if (inst && inst.length) { installed = {}; for (i = 0; i < inst.length; i++) { installed[String(inst[i]).toLowerCase()] = String(inst[i]); } }
    fontMemo = {};
    styleMemo = new Map();
    bodyBgUsed = false;
  }
  /* the background of the page: of <html>, or of <body> when <html> has none */
  function ground() {
    var html = document.documentElement, hcs = window.getComputedStyle(html), L = look(html, hcs, W, H, 1);
    if (!(L.fill || L.grad || L.complex)) { L = look(document.body, window.getComputedStyle(document.body), W, H, 1); bodyBgUsed = true; }
    return L;
  }
  /* Which pictures of the page the reading would use: { ground: the background of the page has no shape,
     peel: elements whose own look has no shape while what is in them has (they are marked) }. */
  S.plan = function (o) {
    var all, i, el, cs, b, L, n = 0, g, inside, j, boxy;
    begin(o);
    finish();
    all = document.body.querySelectorAll("[data-ph-peel]");
    for (i = 0; i < all.length; i++) { all[i].removeAttribute("data-ph-peel"); }
    g = ground();
    bodyBgUsed = false;
    all = document.body.querySelectorAll("*");
    for (i = 0; i < all.length; i++) {
      el = all[i];
      if (el.namespaceURI !== XHTML || REPLACED[el.localName] || SKIP[el.localName] || !el.firstElementChild) { continue; }
      if (el.closest("[data-ph-peel]") || (el.matches && el.matches(UI))) { continue; }
      cs = window.getComputedStyle(el);
      if (cs.display === "none" || cs.visibility !== "visible") { continue; }
      b = el.getBoundingClientRect();
      if (b.width < 2 || b.height < 2 || b.right <= 0 || b.bottom <= 0 || b.left >= W || b.top >= H) { continue; }
      L = look(el, cs, b.width, b.height, 1);
      if (!L.complex || L.hold) { continue; }
      inside = el.querySelectorAll("*"); boxy = false;
      for (j = 0; j < inside.length && j < 600 && !boxy; j++) { boxy = isBoxy(inside[j]); }
      if (boxy) { el.setAttribute("data-ph-peel", ""); n++; }
    }
    return { ground: !!g.complex, peel: n, w: W, h: H };
  };

  /* ---------------------------------------------------------------- the description */
  /* Reads the page. options: pictures { page, ground, peel, full } (which pictures of the page the host has),
     backdrop (the whole page as one picture, with its text on top), tables ("boxes": no PowerPoint tables),
     installed (the fonts of the PC, lower case), strict (nothing may reach beyond the page), max (elements). */
  S.walk = function (o) {
    var items = [], g, it, bcs, ctx, i, j, p, moved, k, spec, max, names, peeled, own, cx, cy;
    begin(o);
    finish();
    try {
      materialise();
      g = ground();
      ctx = { op: 1, rot: 0, sc: 1, clip: { x1: 0, y1: 0, x2: W, y2: H, soft: !opts.strict, rr: null }, textOnly: false, link: "" };
      spec = { v: 1, w: W, h: H, bg: g.fill ? g.fill.c : "#ffffff" };
      if (window.innerWidth > W + 0.5 || window.innerHeight > H + 0.5) { spec.vw = window.innerWidth; spec.vh = window.innerHeight; }      /* what the pictures of the page show */
      if (opts.backdrop && pics.page) {
        items.push({ t: "img", root: 1, src: "page", x: 0, y: 0, w: W, h: H }); notes.pieces++;
        ctx.textOnly = true;
      } else if (g.complex && pics.ground) {
        items.push({ t: "img", root: 1, src: "ground", x: 0, y: 0, w: W, h: H }); notes.pieces++;
      } else {
        if (g.complex) { note("background of the page"); roughly(g); }
        it = { t: "rect", root: 1, x: 0, y: 0, w: W, h: H };
        if (g.grad) { it.grad = g.grad; if (!g.fill) { spec.bg = g.grad.s[0][0]; } } else { it.fill = g.fill ? g.fill.c : "#ffffff"; }
        items.push(it);
      }
      bcs = window.getComputedStyle(document.body);
      if (bcs.display !== "none") { items = items.concat(context(document.body, bcs, ctx)); }
    } finally {
      dematerialise();
      peeled = document.body.querySelectorAll("[data-ph-peel]");
      for (i = 0; i < peeled.length; i++) { peeled[i].removeAttribute("data-ph-peel"); }
    }
    /* A piece of the picture of the page has no text in it and would cover text that was drawn before it. Text
       around the element the piece shows (in the room of its shadow) goes on top; text behind the element itself
       stays behind it, as on the page. */
    for (i = 1; i < items.length; i++) {
      p = items[i];
      if (p.t !== "img" || (p.src !== "page" && p.src !== "peel") || p.root) { continue; }
      moved = []; own = p._own;
      for (j = i - 1; j >= 0; j--) {
        k = items[j];
        if (k.t !== "text" || !(k.x < p.x + p.w && k.x + k.w > p.x && k.y < p.y + p.h && k.y + k.h > p.y)) { continue; }
        cx = k.x + k.w / 2; cy = k.y + k.h / 2;
        if (own && cx > own.x && cx < own.x + own.w && cy > own.y && cy < own.y + own.h) { continue; }
        moved.unshift(k); items.splice(j, 1); i--;
      }
      if (moved.length) { Array.prototype.splice.apply(items, [i + 1, 0].concat(moved)); }
    }
    for (i = 0; i < items.length; i++) { if (items[i]._own) { delete items[i]._own; } }
    max = opts.max || 3000;
    if (items.length > max) { notes.skipped["more than " + max + " elements"] = items.length - max; items.length = max; }
    names = []; for (k in notes.fonts) { if (notes.fonts.hasOwnProperty(k)) { names.push(k); } }
    notes.fonts = names;
    spec.items = items;
    spec.notes = notes;
    if (opts.name) { spec.name = String(opts.name); }
    S.last = spec;
    return spec;
  };
  /* a page that is taller than the screen: how many screens it has, and going to one of them */
  function scroller() {
    var se = document.scrollingElement || document.documentElement, all, i, el, cs, b, best = null, area = 0, a;
    if (se.scrollHeight > se.clientHeight + 4 && window.getComputedStyle(document.body).overflowY !== "hidden" && window.getComputedStyle(document.documentElement).overflowY !== "hidden") { return se; }
    all = document.body.querySelectorAll("*");
    for (i = 0; i < all.length; i++) {
      el = all[i];
      if (el.scrollHeight <= el.clientHeight + 4 || el.clientHeight < 40) { continue; }
      cs = window.getComputedStyle(el);
      if (cs.overflowY !== "auto" && cs.overflowY !== "scroll") { continue; }
      b = el.getBoundingClientRect(); a = b.width * b.height;
      if (a > area && a >= 0.4 * window.innerWidth * window.innerHeight) { area = a; best = el; }
    }
    return best || se;
  }
  S.screens = function () { var se = scroller(); return Math.max(1, Math.min(20, Math.ceil((se.scrollHeight - 4) / (se.clientHeight || 1)))); };
  S.scroll = function (i) {
    var se = scroller(), old = se.style.scrollBehavior;
    se.style.scrollBehavior = "auto";
    se.scrollTop = Math.max(0, Math.min(i * se.clientHeight, se.scrollHeight - se.clientHeight));
    se.style.scrollBehavior = old;
    return se.scrollTop;
  };
  /* Scroll bars: a slide has none. bars(false) takes them away for the time a page is turned into shapes - the page
     gets their room and hears of it as a change of its size (the host of a slide show then gives the page its own
     width again); bars(true) puts them back. Returns whether the room of the page changed. */
  S.bars = function (on) {
    var root = document.documentElement, st = document.getElementById("ph-nobars"), w = root.clientWidth, h = root.clientHeight, ev;
    if (!on && !st) {
      st = document.createElement("style"); st.id = "ph-nobars";
      st.textContent = "html,html *{scrollbar-width:none !important}html::-webkit-scrollbar,html *::-webkit-scrollbar{display:none !important}";
      document.head.appendChild(st);
    } else if (on && st) { st.parentNode.removeChild(st); }
    if (root.clientWidth === w && root.clientHeight === h) { return false; }
    try { ev = document.createEvent("Event"); ev.initEvent("resize", false, false); window.dispatchEvent(ev); } catch (e) {}
    return true;
  };
  /* During the slide show: the page as shapes on a new slide right after its own ({ to: 3 }: on slide 3; { to: "here" }:
     on its own slide, where they lie over the live page from then on). The host has no pictures of the page to cut
     pieces out of, so what PowerPoint has no shape for is left out (notes.skipped) or drawn roughly. The answer comes
     as the event "pptshapes" on window (detail: { ok, text }). */
  S.send = function (o) {
    var spec;
    if (!(window.pptHtml && window.pptHtml.addShapes)) { return false; }
    spec = S.walk(o || {});
    return window.pptHtml.addShapes(spec, o && o.to !== undefined ? o.to : "new");
  };
  if (window.PH) { window.PH.toShapes = S.send; }
})(window, document);
