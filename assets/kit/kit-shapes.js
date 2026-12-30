/* ppt-html design kit - the page reader. Describes the page as the browser has laid it out - every box, text, picture and
   table with its place, colours and fonts - as a list of elements that are drawn as ordinary PowerPoint shapes
   (scripts/shapes.py; references/shapes.md has the format of the list).

   The builder reads the page with it by itself; a page needs this file only to turn itself into shapes during the slide
   show (load it after kit.js):
     PH.toShapes()                  the page as shapes on a new slide right after its own
     PH.toShapes({ to: 3 })         ... on slide 3 ({ to: "here" }: on its own slide, over the live page)
     PHShapes.walk(options)         only the description (an object: { w, h, bg, items: [...] })

   What PowerPoint has a shape for becomes a shape: a box with a colour or a straight gradient, a border, round corners, a
   shadow; text with its fonts, sizes, colours and line breaks; pictures; lines; tables. What it has none for (a round
   gradient, a background picture, blur, glass, a filter, a canvas, a video) is cut out of the browser's own picture of the
   page when there is one (shapes.py takes them), so it looks the same; the text on top of it stays text. */
(() => {
  "use strict";
  if (window.PHShapes) return;
  const { Event, Image, Map, Set } = window, S = window.PHShapes = { version: 1, last: null }, doc = document, XHTML = "http://www.w3.org/1999/xhtml", SVGNS = "http://www.w3.org/2000/svg";
  // what belongs to the slide show, not to the slide
  const UI = ".ph-dock,.ph-progress,.ph-shade,.ph-picker,.ph-editbar,.ph-pen,.ph-hint,.ph-ring,.ph-nav,[data-noshape],[data-shape=skip]";
  const words = s => new Set(s.split(" ")), SKIP = words("script style noscript template head meta link title base wbr datalist source track param map area option optgroup"),
    FIELD = words("input textarea select"), EMBED = words("canvas video iframe object embed progress meter audio"), NOPSEUDO = new Set([...FIELD, ...EMBED, "img", "br", "hr", "svg"]), REPLACED = new Set([...FIELD, ...EMBED, "img", "br", "hr", "button"]);
  let W = 0, H = 0, opts = {}, pics = {}, notes = null, c2d = null, wedge = null, installed = null, bodyBgUsed = false, styles = null, reading = null;

  // ---- small helpers. A rectangle is { x, y, w, h }.
  const { abs, atan2, ceil, cos, floor, hypot, max, min, PI, round, sin, sqrt } = Math, SIDES = ["Top", "Right", "Bottom", "Left"];
  const R = v => round(v * 100) / 100, num = v => parseFloat(v) || 0, own = v => !!v && v !== "none", last = list => list[list.length - 1];
  const note = what => { notes.skipped[what] = (notes.skipped[what] || 0) + 1; };
  const lasting = new Map(), once = (memo, key, make) => { if (!memo.has(key)) memo.set(key, make()); return memo.get(key); };
  const rect = q => ({ x: q.left, y: q.top, w: q.width, h: q.height }), at = r => ({ x: R(r.x), y: R(r.y), w: R(r.w), h: R(r.h) }), room = c => ({ x: c.x1, y: c.y1, w: c.x2 - c.x1, h: c.y2 - c.y1 });
  const dim = (it, key, o) => { if (o < 0.995) it[key] = R(o); return it; };
  const canvas = () => c2d = c2d || Object.assign(doc.createElement("canvas"), { width: 64, height: 64 }).getContext("2d", { willReadFrequently: true });
  // a colour as the browser gives it -> { c: "#rrggbb", o: opacity }, or null when nothing would be seen
  const color = str => !own(str) ? null : once(lasting, "color " + str, () => {
    const m = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)$/.exec(str);
    let [, r, g, b, a = 1] = m || [];
    if (!m) {
      const c = canvas(); c.clearRect(0, 0, 1, 1); c.fillStyle = "#0000"; c.fillStyle = str; c.fillRect(0, 0, 1, 1);
      [r, g, b, a] = c.getImageData(0, 0, 1, 1).data; a /= 255;
    }
    return a < 0.004 ? null : { c: "#" + [r, g, b].map(v => max(0, min(255, round(v))).toString(16).padStart(2, "0")).join(""), o: R(a) };
  });
  const colors = str => (str.match(/\b(?:rgba?|color|(?:ok)?l(?:ab|ch))\([^)]*\)/g) || []).map(color);
  // "a, f(b, c), d" -> ["a", "f(b, c)", "d"]
  function split(str) {
    const out = [""]; let depth = 0;
    for (const bit of str.match(/"(?:\\.|[^"\\])*"|[(),]|[^(),"]+/g) || []) {
      depth += (bit === "(") - (bit === ")");
      if (bit === "," && !depth) out.push(""); else out[out.length - 1] += bit;
    }
    return out.map(s => s.trim()).filter(Boolean);
  }
  function inter(a, b) {
    const x = max(a.x, b.x), y = max(a.y, b.y), w = min(a.x + a.w, b.x + b.w) - x, h = min(a.y + a.h, b.y + b.h) - y;
    return w > 0.3 && h > 0.3 ? { x, y, w, h } : null;
  }
  // where a rectangle lies in what the content is clipped to: 0 inside, 1 partly, 2 outside
  function clipped({ x, y, w, h }, clip) {
    if (x >= clip.x2 - 0.3 || y >= clip.y2 - 0.3 || x + w <= clip.x1 + 0.3 || y + h <= clip.y1 + 0.3) return 2;
    if (x < clip.x1 - 0.6 || y < clip.y1 - 0.6 || x + w > clip.x2 + 0.6 || y + h > clip.y2 + 0.6) return 1;
    const l = x - clip.bx1, t = y - clip.by1, r = clip.bx2 - x - w, b = clip.by2 - y - h;
    return clip.rr && [[l, t], [r, t], [r, b], [l, b]].some(([dx, dy], k) => dx < clip.rr[k] && dy < clip.rr[k] && clip.rr[k] > 0.6 && (clip.rr[k] - dx) ** 2 + (clip.rr[k] - dy) ** 2 > clip.rr[k] ** 2 + 1) ? 1 : 0;
  }

  // ---- fonts
  const GENERIC = words("serif sans-serif monospace cursive fantasy system-ui ui-sans-serif ui-serif ui-monospace ui-rounded -apple-system blinkmacsystemfont emoji math fangsong");
  const CAND = "Arial,Malgun Gothic,Segoe UI,Times New Roman,Batang,Gulim,Dotum,Consolas,Courier New,Georgia,Verdana,Tahoma,Calibri,Cambria,Gungsuh,Microsoft YaHei,Yu Gothic,Meiryo,MS Gothic,SimSun,Trebuchet MS,Impact".split(",");
  const BOTH = /^(arial|georgia|tahoma|times new roman|trebuchet ms|verdana|courier new)$/i;        // Windows and macOS have these, whatever this computer has
  const CJK = "\\u1100-\\u11ff\\u2e80-\\u9fff\\uac00-\\ud7af\\uf900-\\ufaff\\uff00-\\uffef", ONE = new RegExp(`[${CJK}]`), KINDS = new RegExp(`[${CJK}]+|[^${CJK}]+`, "g");
  // the first letter of East Asia in a text, a Korean one if there is any; "" without
  const cjkOf = s => (/[\uac00-\ud7af]/.exec(s) || ONE.exec(s) || [""])[0];
  // how a font draws a sample (another value when the drawing differs)
  const sig = (font, sample) => once(lasting, `sig ${font}|${sample}`, () => {
    const c = canvas(); c.clearRect(0, 0, 64, 64); c.font = "30px " + font; c.fillStyle = "#000"; c.textBaseline = "alphabetic"; c.fillText(sample, 2, 42);
    return c.getImageData(0, 0, 64, 64).data.reduce((h, v, i) => i % 4 === 3 && v ? h * 31 + v * 7 + i | 0 : h, 7) + ":" + round(c.measureText(sample).width * 10);
  });
  // Does the font itself draw the sample (a font of a page may have no more than the letters of the page)? Behind it stands a
  // font with one wedge for every letter.
  const has = (name, sample) => once(lasting, `has ${name}|${sample}`, () => {
    if (!wedge) {
      wedge = new FontFace("ph-wedge", Uint8Array.from(atob("d09GMgABAAAAAADsAAoAAAAAAhwAAACmAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAABmAAKAoYNgE2AiQDCAsGAAQgBSIHIBuBAfifBU5ZFv8Trih6x2biHE0RjOfrr95zu/+ygu0+oL8CtANGLD7lqYBIAhJ+sAGnWSgRLHZyDpe3xFfeOtiA44kGkMQW5HGFG4EILtjAos4j35YWcKAnCrcxfLuBaDscHMEJENzUGAgosEDQWAEWgHTWX2aagSD8/LP2T/cf/K5XlalntAKh54E8455JAACViTwjKC2gAABQLloWW1Gckv70oQE="), c => c.charCodeAt(0)));
      doc.fonts.add(wedge);
    }
    return sig(`"${name.replace(/"/g, "")}","ph-wedge"`, sample) !== sig('"ph-wedge"', sample);
  });
  // the font behind a general name ("sans-serif")
  function generic(name, cjk) {
    const sample = cjk || "Rg", serif = /serif$/.test(name) && !/sans/.test(name);
    return CAND.find(n => has(n, sample) && sig(`"${n}"`, sample) === sig(name, sample)) || (cjk ? serif ? "Batang" : "Malgun Gothic" : /mono/.test(name) ? "Courier New" : serif ? "Times New Roman" : "Arial");
  }
  // PowerPoint knows "bold" and nothing else; the other weights of a family are fonts of their own there ("Segoe UI Semibold",
  // "Pretendard ExtraBold"). The browser takes them for font-weight 600, 800 ...
  const FACES = { 100: "thin extralight ultralight light", 200: "extralight ultralight light thin", 300: "light semilight demilight", 350: "semilight demilight light",
    500: "medium", 600: "semibold demibold", 800: "extrabold ultrabold black heavy", 900: "black heavy extrabold ultrabold" };
  function face(name, w) {
    if (/((semi|demi|extra|ultra)bold|black|heavy)$/i.test(name)) return { n: name, b: false };
    const cut = installed && FACES[w] && FACES[w].split(" ").map(f => installed.get(name.toLowerCase() + " " + f)).find(Boolean);
    return cut ? { n: cut, b: false } : { n: name, b: w >= 600 };
  }
  // The fonts PowerPoint is to use for a font list of the page: f (Latin and everything else), fe (Korean, Japanese, Chinese -
  // when the text has such letters, cjk being one of them, and it is another font).
  function fontFor(list, cjk, weight) {
    const w = weight >= 325 && weight < 375 ? 350 : max(100, min(900, round(weight / 100) * 100));
    return once(reading, `${list}|${cjk}${w}`, () => {
      let f = "", fe = "", miss = "";
      for (const n of split(list).map(s => s.replace(/^"|"$/g, ""))) {
        const low = n.toLowerCase(), here = !installed || installed.has(low);
        if (GENERIC.has(low)) { f = f || generic(low, ""); fe = fe || cjk && generic(low, cjk); break; }
        if (!f && (has(n, "Rg") || BOTH.test(n))) { if (here) f = n; else miss = miss || n; }
        if (cjk && !fe && has(n, cjk)) { if (here) fe = n; else miss = miss || n; }
        if (f && (!cjk || fe)) break;
      }
      f = f || fe || "Arial";
      if (cjk && !fe) fe = has(f, cjk) ? f : "Malgun Gothic";
      if (miss) notes.missing[miss] = f;
      const a = face(f, w), e = fe ? face(fe, w) : a;
      notes.fonts[a.n] = notes.fonts[e.n] = 1;
      return { f: a.n, b: a.b, fe: e.n !== a.n ? e.n : "", be: e.b };
    });
  }
  // height of a font above and below the baseline, width of its space and of its dots (px at its size)
  function metrics(cs) {
    const font = [cs.fontStyle, cs.fontWeight, cs.fontSize, cs.fontFamily].join(" ");
    return once(lasting, "metrics " + font, () => {
      const c = canvas(); c.font = font;
      const t = c.measureText("Hg");
      return { a: t.fontBoundingBoxAscent, d: t.fontBoundingBoxDescent, sp: c.measureText(" ").width, dots: c.measureText("\u2026").width };
    });
  }
  // The browser lays fonts out in whole pixels of the screen: the height of a font above the baseline, in px of the page.
  const ascent = m => round(m.a * devicePixelRatio) / devicePixelRatio, share = m => round(m.a / (m.a + m.d) * 1000) / 1000;

  // ---- what a box shows
  // the corners of a box -> r (px on the page) [top left, top right, bottom right, bottom left]
  function radii(cs, w, h, sc) {
    const lw = w / sc, lh = h / sc, len = (v, base) => v.endsWith("%") ? parseFloat(v) / 100 * base : num(v);
    let xy = ["TopLeft", "TopRight", "BottomRight", "BottomLeft"].map(n => { const [a, b = a] = cs[`border${n}Radius`].split(" "); return [len(a, lw), len(b, lh)]; });
    const f = sc * min(1, ...[[0, 1, lw, 0], [3, 2, lw, 0], [0, 3, lh, 1], [1, 2, lh, 1]].map(([a, b, side, k]) => side / (xy[a][k] + xy[b][k] || 1e-9)));
    xy = xy.map(([x, y]) => [x * f, y * f]);
    const r = xy.map(([x, y]) => R(min(x, y))), any = r.some(v => v > 0.4);
    return { r, any, same: r.every(v => abs(v - r[0]) <= 0.6), ellipse: any && xy.every(([x, y]) => x >= w / 2 - 0.6 && y >= h / 2 - 0.6) };
  }
  function corners(it, rad) {
    if (rad.ellipse) { if (it.t === "img") it.oval = 1; } else if (rad.any) { if (rad.same) it.r = rad.r[0]; else it.rr = rad.r; }
    return it;
  }
  // "rgba(0, 0, 0, 0.3) 0px 10px 30px 0px, ... inset" -> [{ c, o, x, y, b, s, inset }]
  const shadows = str => (own(str) ? split(str) : []).flatMap(p => {
    const k = p.lastIndexOf(")") + 1, col = color(p.slice(0, k)), [x, y, b, s] = p.slice(k).match(/-?[\d.]+px/g).map(num);
    return col ? [{ ...col, x, y, b, s, inset: /inset/.test(p) }] : [];
  });
  // a gradient that reaches from one end to the other: [[colour, position, opacity], ...]
  function whole(s) {
    const a = s[0], z = last(s);
    if (a[1] > 0.004) s.unshift([a[0], 0, a[2]]);
    if (z[1] < 0.996) s.push([z[0], 1, z[2]]);
    return s;
  }
  const part = v => round(max(0, min(1, v)) * 1000) / 1000;
  // one straight gradient over the whole box -> { k: "l", a: degrees as in CSS, s: [[colour, position, opacity], ...] }
  function linear(str, w, h) {
    const m = /^linear-gradient\((.*)\)$/.exec(str), parts = m ? split(m[1].replace(/^([^,]*?)\s*\bin [^,]+/, "$1")) : [], stops = [];         // "135deg in oklab": the way between the colours is left to PowerPoint
    let a = 180;
    if (/^-?[\d.]+deg$/.test(parts[0])) a = parseFloat(parts.shift());
    else if (/^to /.test(parts[0])) {
      const to = parts.shift(), dx = /right/.test(to) - /left/.test(to), dy = /bottom/.test(to) - /top/.test(to);
      a = (dx && dy ? atan2(dx * h, -dy * w) : atan2(dx, -dy)) * 180 / PI;      // towards a corner: the line that halves the gradient runs through the two other corners
    }
    const len = abs(w * sin(a * PI / 180)) + abs(h * cos(a * PI / 180));
    for (const p of parts) {
      const k = p.lastIndexOf(")") + 1;
      if (k) for (const pos of p.slice(k).trim().split(/\s+/)) stops.push({ col: color(p.slice(0, k)), pos: /%$/.test(pos) ? parseFloat(pos) / 100 : /px$/.test(pos) && len ? parseFloat(pos) / len : null });        // without a colour: a hint between two
    }
    let seen = stops.find(s => s.col);
    if (stops.length < 2 || !seen) return null;
    stops[0].pos ??= 0; last(stops).pos ??= 1;
    stops.forEach((s, i) => {
      const from = i ? stops[i - 1].pos : 0, next = s.pos === null ? stops.findIndex((t, j) => j > i && t.pos !== null) : i;
      s.pos = max(from, from + (stops[next].pos - from) / (next - i + 1));
      seen = s.col ? s : Object.assign(s, { col: { c: seen.col.c, o: 0 } });        // a see-through stop takes the colour of its neighbour
    });
    return { k: "l", a: R(a), s: whole(stops.map(s => [s.col.c, part(s.pos), s.col.o])) };
  }
  // the four borders: { w: width, c: colour, s: style }
  const borders = cs => SIDES.map(side => {
    const c = color(cs[`border${side}Color`]), s = cs[`border${side}Style`];
    return { w: c && s !== "none" && s !== "hidden" ? num(cs[`border${side}Width`]) : 0, c, s };
  });
  // What the box of an element shows, and whether PowerPoint has a shape for it: fill, grad, img; b (borders), border, uniform; sh
  // (the shadow), ring (a shadow that is an outline); complex (no shape: it has to be cut out of the picture of the page), hold
  // (the effect covers the content as well), any.
  function look(el, cs, w, h, sc) {
    const text = cs.webkitBackgroundClip === "text" || el === doc.body && bodyBgUsed, img = !text && own(cs.backgroundImage) ? cs.backgroundImage : "", b = borders(cs), border = b.some(s => s.w),
      uniform = b.every(s => abs(s.w - b[0].w) <= 0.01 && (!s.w || s.c.c === b[0].c.c && s.c.o === b[0].c.o && s.s === b[0].s)),
      plain = /^(auto|100% 100%|cover|contain|auto auto)$/.test(cs.backgroundSize) && cs.backgroundAttachment !== "fixed" && split(img).length === 1, grad = plain ? linear(img, w, h) : null,
      hold = [cs.filter, cs.webkitMaskImage, cs.clipPath].some(own) || cs.mixBlendMode !== "normal", shown = shadows(cs.boxShadow), ring = s => s.b < 0.5 && abs(s.x) < 0.5 && abs(s.y) < 0.5 && s.s > 0.2, size = s => s.b + abs(s.x) + abs(s.y);
    const L = { fill: text ? null : color(cs.backgroundColor), grad, img, b, border, uniform, hold, ring: shown.find(ring), sh: shown.filter(s => !ring(s) && !s.inset).sort((p, q) => size(q) - size(p))[0],
      complex: hold || !!img && !grad || own(cs.backdropFilter || cs.webkitBackdropFilter) || own(cs.borderImageSource) || border && !uniform && radii(cs, w, h, sc).any };
    L.any = !!(L.fill || grad || border || L.sh || L.ring || L.complex);
    return L;
  }
  function isBoxy(el) {
    if (el.localName === "svg" || el.localName === "img" || EMBED.has(el.localName) || FIELD.has(el.localName)) return true;
    const cs = getComputedStyle(el);
    return el.namespaceURI === XHTML && cs.display !== "none" && cs.visibility === "visible" && (!!color(cs.backgroundColor) || own(cs.backgroundImage) || own(cs.boxShadow) || borders(cs).some(s => s.w));
  }

  // ---- places
  // how an element is turned and scaled: { rot: degrees, sc: scale }; odd: neither (skewed, in space); flat: nothing of it is seen
  function matrix(cs) {
    const list = [own(cs.rotate) && (/^-?[\d.]+deg$/.test(cs.rotate) ? `rotate(${cs.rotate})` : "rotateX(1deg)"), own(cs.scale) && `scale3d(${[...cs.scale.split(" "), ...cs.scale.split(" ")].slice(0, 2)},1)`, own(cs.transform) && cs.transform].filter(Boolean).join(" ");
    if (!list) return { rot: 0, sc: 1 };
    const { a, b, c, d, m13, m14, m23, m24, m31, m32, m33, m34 } = new DOMMatrix(list), s1 = hypot(a, b), s2 = hypot(c, d);
    if ([m13, m14, m23, m24, m31, m32, m34, m33 - 1].some(v => abs(v) > 0.0005)) return { odd: true };
    if (s1 < 0.0001 || s2 < 0.0001) return { flat: true };
    if (abs(b) < 0.0005 && abs(c) < 0.0005) return { rot: 0, sc: sqrt(abs(a * d)), odd: a < 0 || d < 0 };
    return { rot: atan2(b, a) * 180 / PI, sc: s1, odd: abs(a * c + b * d) > 0.02 * s1 * s2 || abs(s1 - s2) > 0.02 * max(s1, s2) || a * d - b * c < 0 };
  }
  // the box of an element as it is before it is turned (what it takes up on the page: bounds)
  function rectOf(el, ctx) {
    const b = rect(el.getBoundingClientRect());
    if (abs(ctx.rot) < 0.5) return b;
    const s = getComputedStyle(el), w = (el.offsetWidth ?? el.clientWidth + num(s.borderLeftWidth) + num(s.borderRightWidth)) * ctx.sc, h = (el.offsetHeight ?? el.clientHeight + num(s.borderTopWidth) + num(s.borderBottomWidth)) * ctx.sc;
    if (!w) return b;
    return { x: b.x + (b.w - w) / 2, y: b.y + (b.h - h) / 2, w, h, rot: R(ctx.rot), around: b };
  }
  const bounds = r => r.around || r;
  // a part of a box that is turned about its middle: PowerPoint turns every shape about its own
  function inside(r, q) {
    if (!r.rot) return at(q);
    const a = r.rot * PI / 180, dx = q.x + q.w / 2 - r.x - r.w / 2, dy = q.y + q.h / 2 - r.y - r.h / 2;
    return { ...at({ x: r.x + r.w / 2 + dx * cos(a) - dy * sin(a) - q.w / 2, y: r.y + r.h / 2 + dx * sin(a) + dy * cos(a) - q.h / 2, w: q.w, h: q.h }), rot: r.rot };
  }
  // the room for the content of an element: without its border and padding
  function inner(r, cs, sc) {
    const [t, q, b, l] = SIDES.map(s => (num(cs[`border${s}Width`]) + num(cs["padding" + s])) * sc);
    return { x: r.x + l, y: r.y + t, w: max(0, r.w - l - q), h: max(0, r.h - t - b) };
  }
  // a piece of the browser's picture of the page
  function piece(src, b, ctx, out, of) {
    const a = inter(b, { x: 0, y: 0, w: W, h: H }), q = a && inter(a, room(ctx.clip)), it = q && { t: "img", src, ...at(q), _own: of };
    if (it) { out.push(it); notes.pieces++; }
    return it;
  }

  // ---- boxes
  const shadeOf = (s, ctx) => ({ x: R(s.x * ctx.sc), y: R(s.y * ctx.sc), b: R(s.b * ctx.sc), c: s.c, o: R(s.o * ctx.op) });
  // what can be said about a background PowerPoint has no shape for, when there is no picture to cut it out of
  function roughly(L) {
    for (const layer of split(L.img)) {
      const all = colors(layer), a = all[0], z = last(all);
      if (/^radial-gradient/.test(layer) && (a || z)) { L.grad = { k: "r", a: 0, s: [[(a || z).c, 0, a ? a.o : 0], [(z || a).c, 1, z ? z.o : 0]] }; return; }
      if ((L.grad = linear(layer, 100, 100))) return;
      if (a && !L.fill) { L.fill = a; return; }
    }
  }
  // fill and border of a box; false: there is nothing to see
  function paint(it, L, ctx) {
    const [b] = L.b;
    if (L.grad) it.grad = { ...L.grad, s: L.grad.s.map(([c, p, o]) => [c, p, R(o * ctx.op)]) };
    else if (L.fill) { it.fill = L.fill.c; dim(it, "op", L.fill.o * ctx.op); }
    if (L.border && L.uniform) {
      it.line = b.c.c; it.lw = R(b.w * ctx.sc); dim(it, "lo", b.c.o * ctx.op);
      if (b.s === "dashed" || b.s === "dotted") it.dash = b.s === "dashed" ? "dash" : "dot";
    } else if (L.ring && !L.border) {
      it.line = L.ring.c; it.lw = R(L.ring.s * ctx.sc); dim(it, "lo", L.ring.o * ctx.op);
      if (!L.ring.inset) it.inside = false;
    }
    return !!(it.grad || it.fill || it.line);
  }
  // Draws the box of an element. Returns "page" when it was cut out of the picture of the page together with what is in it (its
  // content then gives text only), "peel" when only its own look was cut out, "" otherwise.
  function box(el, cs, r, ctx, out, L) {
    if (r.w < 0.5 || r.h < 0.5) return "";
    const b = bounds(r), { clip } = ctx, { sh } = L, st = clipped(b, clip), hard = st === 1 && !clip.soft, rad = radii(cs, r.w, r.h, ctx.sc),
      ext = sh ? min(120, (sh.b + max(abs(sh.x), abs(sh.y)) + max(0, sh.s)) * ctx.sc) : 0, wide = { x: b.x - ext, y: b.y - ext, w: b.w + 2 * ext, h: b.h + 2 * ext };
    if (st === 2 && (!ext || clipped(wide, clip) === 2)) return "";
    if (L.complex || hard && (rad.any || r.rot || L.grad || sh)) {
      const src = L.complex && !L.hold && pics.peel && el.hasAttribute("data-ph-peel") ? "peel" : pics.page ? "page" : "";
      // When the box is all there is to the element, the piece is the box and nothing around it, with the corners and the shadow
      // of a picture. A piece that also showed the room of the shadow would show what stands next to the element a second time,
      // and PowerPoint does not draw a picture and a shape to the same fraction of a pixel: an edge that runs from a shape into
      // such a piece would show a step.
      const alone = src && L.complex && !L.hold && !r.rot && !st && piece(src, b, ctx, out, b);
      if (alone) {
        corners(alone, rad);
        if (sh) alone.shadow = shadeOf(sh, ctx);
        return src;
      }
      if (src === "peel" && piece("peel", wide, ctx, out, b)) return "peel";
      if (pics.page) return piece("page", wide, ctx, out, b) ? "page" : "";
      if (L.complex) { note("effect"); roughly(L); }
    }
    const seen = hard && !rad.any && !r.rot ? inter(r, room(clip)) : r;
    if (!seen) return "";
    const it = corners({ t: rad.ellipse ? "ellipse" : "rect", ...inside(r, seen) }, rad);
    if (paint(it, L, ctx)) {
      if (sh) it.shadow = shadeOf(sh, ctx);
      out.push(it); notes.boxes++;
    }
    if (L.border && !L.uniform) {      // borders that differ from side to side: a thin box each (a tick is made of two)
      const [t, q, u, l] = L.b.map(s => s.w * ctx.sc);
      [[r.x, r.y, r.w, t], [r.x + r.w - q, r.y, q, r.h], [r.x, r.y + r.h - u, r.w, u], [r.x, r.y, l, r.h]].forEach(([x, y, w, h], i) => {
        if (w && h) { out.push(dim({ t: "rect", ...inside(r, { x, y, w, h }), fill: L.b[i].c.c }, "op", L.b[i].c.o * ctx.op)); notes.boxes++; }
      });
    }
    return "";
  }
  // the background and border of a piece of running text (<mark>, <code>, a badge): one box per line it is on
  function inlineBox(el, cs, ctx, out) {
    if (ctx.textOnly) return;
    for (const r of [...el.getClientRects()].map(rect)) {
      const rad = radii(cs, r.w, r.h, ctx.sc), it = { t: "rect", ...at(r) };
      if (r.w < 0.5 || r.h < 0.5 || clipped(r, ctx.clip) === 2) continue;
      if (rad.any) it.r = rad.r[0];
      if (paint(it, look(el, cs, r.w, r.h, ctx.sc), ctx)) { out.push(it); notes.boxes++; }
    }
  }

  // ---- pictures
  const pictureItem = (src, q, cs, r, ctx) => { notes.pictures++; return dim(corners({ t: "img", ...inside(r, q), src }, radii(cs, r.w, r.h, ctx.sc)), "op", ctx.op); };
  function picture(el, cs, r, ctx, out) {
    const b = bounds(r), st = clipped(b, ctx.clip), src = el.currentSrc || el.src, { naturalWidth: nw, naturalHeight: nh } = el, q = inner(r, cs, ctx.sc), fit = cs.objectFit;
    if (ctx.textOnly || r.w < 1 || r.h < 1 || st === 2) return;
    if (st === 1 && !ctx.clip.soft && pics.page) { piece("page", b, ctx, out); return; }
    const L = look(el, cs, r.w, r.h, ctx.sc);
    if (L.any && box(el, cs, r, ctx, out, L) === "page") return;
    if (!src || !el.complete || !nw || !nh || q.w < 1 || q.h < 1) { note("picture not loaded"); return; }
    if (fit === "fill" && /^data:image\/(png|jpeg|jpg|gif|bmp|svg\+xml);base64,/i.test(src) && src.length < 16000000) { out.push(pictureItem(src, q, cs, r, ctx)); return; }
    // the part of the picture that shows, and where
    const small = min(q.w / nw, q.h / nh), s = { contain: small, cover: max(q.w / nw, q.h / nh), none: ctx.sc, "scale-down": min(ctx.sc, small) }[fit], iw = s ? nw * s : q.w, ih = s ? nh * s : q.h,
      [ox, oy] = cs.objectPosition.split(" ").map((p, i) => /%$/.test(p) ? (i ? q.h - ih : q.w - iw) * parseFloat(p) / 100 : num(p) * ctx.sc),
      x = max(0, ox), y = max(0, oy), w = min(q.w, ox + iw) - x, h = min(q.h, oy + ih) - y, cw = w / iw * nw, ch = h / ih * nh, k = min(1, 2400 / max(cw, ch));
    if (w < 0.5 || h < 0.5) return;
    const cv = Object.assign(doc.createElement("canvas"), { width: max(1, round(cw * k)), height: max(1, round(ch * k)) });
    cv.getContext("2d").drawImage(el, (x - ox) / iw * nw, (y - oy) / ih * nh, cw, ch, 0, 0, cv.width, cv.height);
    try {
      const it = pictureItem(cv.toDataURL(/\.jpe?g($|[?#])|^data:image\/jpe?g/i.test(src) ? "image/jpeg" : "image/png", 0.92), { x: q.x + x, y: q.y + y, w, h }, cs, r, ctx);
      if (x > 0.5 || y > 0.5 || x + w < q.w - 0.5 || y + h < q.h - 0.5) { delete it.r; delete it.rr; delete it.oval; }
      out.push(it);
    } catch (e) {      // a picture from another site that the page may show but not read
      if (pics.page) piece("page", b, ctx, out); else note("picture from another site");
    }
  }
  const LOOKS = "fill fill-opacity fill-rule stroke stroke-width stroke-opacity stroke-linecap stroke-linejoin stroke-miterlimit stroke-dasharray stroke-dashoffset opacity visibility clip-rule paint-order clip-path marker-start marker-mid marker-end ";
  const LETTERS = LOOKS + "font-family font-size font-weight font-style text-anchor dominant-baseline letter-spacing";
  // A part of a drawing, with the look it has on the page written into its copy: what a style sheet says of its colours, its place and its
  // shape too. PowerPoint knows neither a colour that is see-through nor one of the newer kinds: #rrggbb and an opacity.
  function svgStyle(a, b) {
    const cs = getComputedStyle(a), set = {}, tag = a.localName, hidden = cs.display === "none" && !a.closest("defs,symbol,clipPath,mask,marker,pattern,linearGradient,radialGradient"), up = tag !== "svg" && a.getScreenCTM && a.parentNode.getScreenCTM?.();
    for (const p of words(tag === "stop" ? "stop-color stop-opacity" : /^t(ext|span|extPath)$/.test(tag) ? LETTERS : LOOKS.trim())) {
      const v = cs.getPropertyValue(p);
      if (v && (v !== "none" || !/^(clip-path|marker)/.test(p) || b.hasAttribute(p))) set[p] = v.replace(/url\("(#[^"]*)"\)/g, "url($1)");
    }
    for (const [p, o] of [["fill", "fill-opacity"], ["stroke", "stroke-opacity"], ["stop-color", "stop-opacity"]]) {
      if (!set[p] || /^(none|url|context)/.test(set[p])) continue;
      const c = color(set[p]), k = c || p === "stop-color" && color(set[p].replace(/[,/] *0\)$/, ")"));
      set[p] = k ? k.c : "none";
      if (k) set[o] = R(num(set[o]) * (c ? c.o : 0));
    }
    b.setAttribute("style", Object.keys(set).map(p => `${p}:${set[p]};`).join("") + (hidden ? "display:none;" : ""));
    b.removeAttribute("class");
    if (up && up.a * up.d - up.b * up.c) {
      const m = up.inverse().multiply(a.getScreenCTM()), all = [m.a, m.b, m.c, m.d, m.e, m.f].map(v => round(v * 1e5) / 1e5);
      if (all.join() === "1,0,0,1,0,0") b.removeAttribute("transform"); else b.setAttribute("transform", `matrix(${all.join(" ")})`);
    }
    if (/^(rect|circle|ellipse|image)$/.test(tag)) for (const p of ["x", "y", "width", "height", "cx", "cy", "r", "rx", "ry"]) if (a[p] && /^[-\d.e]+(px|%)$/.test(cs.getPropertyValue(p))) b.setAttribute(p, cs.getPropertyValue(p).replace("px", ""));
    if (tag === "path" && own(cs.d)) b.setAttribute("d", cs.d.slice(6, -2));
    if (tag === "circle") arc(a, b, cs);
  }
  // a part of a ring that is a circle with one long dash (the charts of the kit and of many pages): as an arc, which every program
  // draws alike and PowerPoint can turn into a shape
  function arc(a, b, cs) {
    const d = cs.strokeDasharray.split(/[ ,]+/), q = a.r.baseVal.value, cx = a.cx.baseVal.value, cy = a.cy.baseVal.value, all = 2 * PI * q, k = all / (num(a.getAttribute("pathLength")) || all),
      n = num(d[0]) * k, gap = num(d[1] || d[0]) * k, s = (-num(cs.strokeDashoffset) * k % (n + gap) + n + gap) % (n + gap), e = min(all, s + n), to = v => `${R(cx + q * cos(v / q))} ${R(cy + q * sin(v / q))}`;
    if (!(n + gap > 0) || color(cs.fill) || /%/.test(cs.strokeDasharray) || d.length > 2 || s + n > n + gap + 0.01 || n + gap < all - 1 || e - s > all - 0.1) return;
    const p = doc.createElementNS(SVGNS, "path"), turn = b.getAttribute("transform");
    p.setAttribute("d", s < e ? `M${to(s)}A${q} ${q} 0 ${e - s > all / 2 ? 1 : 0} 1 ${to(e)}` : "M0 0");
    p.setAttribute("style", b.getAttribute("style").replace(/stroke-dash[^;]*;|fill:[^;]*;/g, "") + "fill:none;");
    if (turn) p.setAttribute("transform", turn);
    b.replaceWith(p);
  }
  // a drawing (<svg>) as a picture file of its own; view: what it shows, where that is not its own viewBox
  function svgData(el, w, h, view) {
    const seen = new Set(), xml = () => new XMLSerializer().serializeToString(clone);
    const copy = from => {
      const to = from.cloneNode(true), parts = to.querySelectorAll("*");
      svgStyle(from, to);
      from.querySelectorAll("*").forEach((e, i) => svgStyle(e, parts[i]));
      to.querySelectorAll("foreignObject,script,style").forEach(e => e.remove());
      // an outline under its letters (a halo) as a part of its own: not every program knows this order
      for (const e of parts) if (e.localName !== "tspan" && /^stroke/.test(e.style.paintOrder) && own(e.style.stroke) && own(e.style.fill)) {
        const under = e.cloneNode(true);
        for (const [part, k] of [[under, "fill"], [e, "stroke"]]) for (const x of [part, ...part.querySelectorAll("*")]) x.style[k] = "none";
        e.before(under);
      }
      return to;
    }, clone = copy(el);
    clone.style.opacity = "";
    for (let turn = 0; turn < 4; turn++) {      // parts it points to that lie elsewhere on the page (symbols, gradients) come along
      for (const [, a, b] of xml().matchAll(/url\((?:&quot;|["'])?#([^"')&]+)|href="#([^"]+)"/g)) {
        const part = !seen.has(a || b) && seen.add(a || b) && !clone.querySelector(`[id="${a || b}"]`) && doc.getElementById(a || b);
        if (!part || part.namespaceURI !== SVGNS) continue;
        if (!clone.querySelector("defs")) clone.prepend(doc.createElementNS(SVGNS, "defs"));
        clone.querySelector("defs").append(copy(part));
      }
    }
    if (/href="(?!#)[^"]+#/.test(xml())) return "";        // a part in another file
    if (view) { clone.setAttribute("viewBox", view.join(" ")); clone.setAttribute("preserveAspectRatio", "none"); }
    clone.setAttribute("width", R(w)); clone.setAttribute("height", R(h));
    const text = xml();
    return text.length > 3000000 ? "" : "data:image/svg+xml;base64," + btoa(unescape(encodeURIComponent(text)));
  }
  // what a program that shows it might not know
  const odd = e => { const s = getComputedStyle(e); return /^(filter|mask|image|pattern|animate|animateTransform|animateMotion|set)$/.test(e.localName) || [s.filter, s.maskImage, s.vectorEffect].some(own) || s.mixBlendMode !== "normal" || /^(?!url)\w+\(/.test(s.clipPath); };
  function svgPicture(el, cs, r, ctx, out) {
    let b = bounds(r), view = el.getAttribute("viewBox") ? null : [0, 0, 1, 1];
    const st = clipped(b, ctx.clip), hard = st === 1 && !ctx.clip.soft, m = el.getScreenCTM(), all = [...el.querySelectorAll("*")].filter(e => !el.contains(e.closest("foreignObject")));
    if (ctx.textOnly || r.w < 1 || r.h < 1 || st === 2) return;
    const L = look(el, cs, r.w, r.h, ctx.sc);
    if (L.any && (ctx.textOnly = box(el, cs, r, ctx, out, L) === "page") || !all.some(e => e instanceof SVGGeometryElement || /^(text|use|image)$/.test(e.localName))) return;
    r = { ...r, ...inner(r, cs, ctx.sc) };
    if (view) view = [0, 0, r.w / ctx.sc, r.h / ctx.sc];
    if (!r.rot && !hard && cs.overflow === "visible" && m && m.a > 0 && m.d > 0) {        // what sticks out of its box (labels of an axis) belongs to it
      const g = el.getBBox(), x = min(r.x, m.a * g.x + m.e), y = min(r.y, m.d * g.y + m.f);
      b = r = { x, y, w: max(r.x + r.w, m.a * (g.x + g.width) + m.e) - x, h: max(r.y + r.h, m.d * (g.y + g.height) + m.f) - y };
      view = [(x - m.e) / m.a, (y - m.f) / m.d, r.w / m.a, r.h / m.d];
    }
    const src = pics.page && (hard || all.length > 2500 || all.some(odd)) ? "" : svgData(el, r.w, r.h, view);
    if (src) { out.push(dim({ t: "img", ...inside(r, r), src }, "op", ctx.op)); notes.pictures++; }
    else if (pics.page) ctx.textOnly = !!piece("page", b, ctx, out);        // the boxes of the HTML in it are in this picture too
    else note("drawing");
  }
  // HTML in a drawing (the words of a Mermaid chart, a slide of Marp) is read like any other, over the drawing
  function svgHtml(el, ctx) {
    return [...el.querySelectorAll("foreignObject")].filter(f => !el.contains(f.parentNode.closest("foreignObject")) && f.getClientRects().length).flatMap(f => {
      const m = f.getScreenCTM(), n = { ...ctx, sc: hypot(m.a, m.b), rot: atan2(m.b, m.a) * 180 / PI };
      for (let e = f; (e = e.parentNode) !== el;) n.op *= num(getComputedStyle(e).opacity);
      return context(f, getComputedStyle(f), n);
    });
  }
  // a canvas, a video, a frame: as the browser shows it right now
  function embedded(el, r, ctx, out) {
    const b = bounds(r);
    if (ctx.textOnly || r.w < 1 || r.h < 1 || clipped(b, ctx.clip) === 2) return;
    if (pics.page) { piece("page", b, ctx, out); return; }
    try { out.push({ t: "img", ...inside(r, r), src: el.toDataURL("image/png") }); notes.pictures++; } catch (e) { note(el.localName); }
  }

  // ---- text
  const decoOf = cs => (/underline/.test(cs.textDecorationLine) ? 1 : 0) | (/line-through/.test(cs.textDecorationLine) ? 2 : 0);
  function textColor(el, cs) {
    const fill = color(cs.webkitTextFillColor);
    if (fill) return fill;
    for (let e = el, k = 0; k < 4 && e.nodeType === 1; k++, e = e.parentNode) {      // letters filled with a gradient: the gradient (a straight one), or its first colour
      const c = getComputedStyle(e), all = colors(c.backgroundImage), col = c.webkitBackgroundClip === "text" && (all[0] || last(all) || color(c.backgroundColor));
      if (!col) continue;
      const b = rect(e.getBoundingClientRect()), grad = split(c.backgroundImage).length === 1 && linear(c.backgroundImage, b.w, b.h);
      if (grad) return { ...col, g: { ...b, grad } };
      if (all.length) note("gradient in letters");
      return col;
    }
    return null;
  }
  // the look of the text of an element (null: it is not seen); more: what goes into its runs as it is
  function styleOf({ el, cs, ctx, link, deco }) {
    const memo = once(styles, el, () => new Map());
    return once(memo, [link, deco, ctx.op, ctx.sc].join("|"), () => {
      const col = cs.visibility === "visible" && textColor(el, cs), z = num(cs.fontSize) * ctx.sc, va = cs.verticalAlign, sup = va === "super" || el.localName === "sup", sub = va === "sub" || el.localName === "sub", d = deco | decoOf(cs);
      if (!col || z < 0.5) return null;
      const more = { ...(/italic|oblique/.test(cs.fontStyle) && { i: 1 }), ...(d & 1 && { u: 1 }), ...(d & 2 && { k: 1 }) }, sp = R(num(cs.letterSpacing) * ctx.sc);
      dim(more, "o", R(col.o * ctx.op));
      if (sp) more.sp = sp;
      if (sup) more.sup = 1;
      if (sub) more.sub = 1;
      if (/^(https?:|mailto:)/i.test(link)) more.href = link;
      if (col.g) more._g = col.g;
      return { z: R(sup || sub ? num(getComputedStyle(el.parentNode).fontSize) * ctx.sc : z), mz: z, c: col.c, w: num(cs.fontWeight), fam: cs.fontFamily, m: metrics(cs), sc: ctx.sc, tt: cs.textTransform, more,
        ws: { preserve: "pre", "break-spaces": "pre", "preserve-breaks": "line" }[cs.whiteSpaceCollapse] || "" };
    });
  }
  // The runs of a piece of text in one look: one, or - when its Korean letters need "bold" and the others a heavier font of their
  // own (or the other way round) - one per stretch of either kind.
  function runOut(s, st) {
    const fo = fontFor(st.fam, cjkOf(s), st.w), run = (s, f, fe, b) => ({ s, f, z: st.z, c: st.c, ...(fe && { fe }), ...(b && { b: 1 }), ...st.more });
    if (!fo.fe) return [run(s, fo.f, "", fo.b)];
    if (fo.be !== fo.b) return s.match(KINDS).map(p => ONE.test(p) ? run(p, fo.fe, "", fo.be) : run(p, fo.f, "", fo.b));
    // Quotation marks, dashes, dots: PowerPoint takes them from the font for Korean when they stand in Korean text, the browser
    // from the first font that has them. As runs of their own they come from that font.
    return s.split(/([\u00b7\u2010-\u2027\u2030-\u205e]+)/).filter(Boolean).map(p => run(p, fo.f, cjkOf(p) && fo.fe, fo.b));
  }
  // A gradient in letters lies over the element that has it; PowerPoint lays it over the whole text box. So its colour stops are
  // moved to where they are in the box.
  function gradRuns(list, box) {
    for (const r of list) {
      const g = r._g;
      delete r._g;
      if (!g || !(box.w >= 1 && box.h >= 1)) continue;
      const a = g.grad.a * PI / 180, flat = abs(sin(a)) >= abs(cos(a)), on = flat ? sin(a) > 0 : cos(a) < 0, pos = p => flat ? (g.x + p * g.w - box.x) / box.w : (g.y + p * g.h - box.y) / box.h;
      r.grad = { k: "l", a: flat ? 90 : 180, s: whole(g.grad.s.map(([c, p, o]) => [c, part(pos(on ? p : 1 - p)), o]).sort((m, n) => m[1] - n[1])) };
    }
    return list;
  }
  // the runs of the characters from .. to of a text, without the white space at its end
  function slice(runs, from, to, text, keep) {
    let pos = 0;
    while (!keep && to > from && /[ \n]/.test(text[to - 1])) to--;
    return runs.flatMap(({ s, st }) => {
      const a = max(from, pos), b = min(to, pos += s.length), start = pos - s.length;
      return b > a ? runOut(s.slice(a - start, b - start), st) : [];
    });
  }
  function alignCss(cs) {
    const a = cs.textAlign, rtl = cs.direction === "rtl";
    return /center/.test(a) ? "c" : /justify/.test(a) ? "j" : /right/.test(a) || a === (rtl ? "start" : "end") ? "r" : "l";
  }
  // how a line that fills its box sits in what is around it: l, c or r
  function gaps(L, q) {
    const l = L.x1 - q.x, r = q.x + q.w - L.x2;
    return abs(l - r) <= 1.5 && l > 2 ? "c" : r <= 1.5 && l > 3 ? "r" : "l";
  }
  function lineSeen(L, { clip: c }) {
    const y = (L.y1 + L.y2) / 2;
    return L.x2 > 0 && L.x1 < W && L.y2 > 0 && L.y1 < H && y >= c.y1 - 1 && y <= c.y2 + 1 && L.x1 < c.x2 - 1 && L.x2 > c.x1 + 1;
  }
  const lineHeight = (cs, sc) => R(num(cs.lineHeight) * sc);
  // Text that is turned: one text box, turned the same way.
  function turned({ ctx, host, cs, out }, runs, text, lines) {
    const { sc } = ctx, a = ctx.rot * PI / 180, co = abs(cos(a)), si = abs(sin(a)), { m, mz } = runs[0].st, all = gradRuns(slice(runs, 0, text.length, text), {}), lh = lineHeight(cs, sc),
      x1 = min(...lines.map(L => L.x1)), y1 = min(...lines.map(L => L.y1)), x2 = max(...lines.map(L => L.x2)), y2 = max(...lines.map(L => L.y2)), cx = (x1 + x2) / 2, cy = (y1 + y2) / 2,
      cw = (host.clientWidth - num(cs.paddingLeft) - num(cs.paddingRight)) * sc, ch = (host.clientHeight - num(cs.paddingTop) - num(cs.paddingBottom)) * sc, put = (x, y, w, h, more) => { out.push({ t: "text", ...at({ x: x - w / 2, y: y - h / 2, w, h }), rot: R(ctx.rot), ...more, runs: all }); notes.texts++; };
    if (cx < 0 || cx > W || cy < 0 || cy > H) return;
    if (!host.clientHeight || ch < (lh || mz * 1.2) * 1.7) {
      const th = (m.a + m.d) * sc, tw = co > 0.35 ? (x2 - x1 - th * si) / co : (y2 - y1 - th * co) / si;
      put(cx, cy, tw > 1 ? tw : cw || x2 - x1, th, { wrap: false, al: "c", va: "m" });
    } else {
      const b = rect(host.getBoundingClientRect());
      put(b.x + b.w / 2, b.y + b.h / 2, cw, ch, { al: alignCss(cs), va: "t", ...(lh && { lh }) });
    }
  }
  // Ends a stretch of running text: reads where the browser put every line and writes it as text boxes.
  function flush(G) {
    const { ctx, host, cs, out, parts } = G, { sc } = ctx, runs = [], lines = [], rng = doc.createRange();
    let text = "", style = null, cur = null, prev = null, pend = false, word = false, stiff = false, cut = 0;
    G.parts = [];
    // Where the browser ends a line with dots (text-overflow, -webkit-line-clamp), and what it cuts off. Such a letter is left out.
    const q = inner(rect(host.getBoundingClientRect()), cs, sc), clip = ctx.clip, clamp = cs.webkitLineClamp !== "none", dots = (clamp || cs.textOverflow === "ellipsis") && cs.overflowX !== "visible" && cs.direction !== "rtl" && metrics(cs).dots * sc;
    const mid = r => (r.top + r.bottom) / 2, edge = q.x + q.w + 1, foot = host.getBoundingClientRect().bottom, all = dots ? parts.flatMap(({ n }) => n ? (rng.selectNodeContents(n), [...rng.getClientRects()]) : []) : [];
    const low = max(...all.filter(r => mid(r) < foot).map(r => r.top)), dotted = y => all.some(r => clamp ? mid(r) > foot && y > low : r.right > edge && r.top < y && r.bottom > y);
    const off = r => dots && dotted(mid(r)) ? r.right > edge - dots || mid(r) > foot : abs(ctx.rot) < 0.5 && (r.right + r.left < 2 * clip.x1 || clip.x2 < W && r.right + r.left > 2 * clip.x2);
    const append = (s, st) => {
      if (runs.length && last(runs).st === st) last(runs).s += s; else runs.push({ s, st });
      text += s; style = st;
    };
    // a letter at its place: on the line, or as the first one of the next
    const place = (q, st) => {
      const h = cur && cur.y2 - cur.y1;
      if (!cur || q.top > cur.y1 + h * 0.6 + 0.5 || q.bottom < cur.y1 + h * 0.35) lines.push(cur = { at: text.length, x1: q.left, x2: q.right, y1: q.top, y2: q.bottom, bz: 0, word: 0 });
      Object.assign(cur, { x1: min(cur.x1, q.left), x2: max(cur.x2, q.right), y1: min(cur.y1, q.top), y2: max(cur.y2, q.bottom) });
      if (st.mz > cur.bz + 0.01) Object.assign(cur, { bz: st.mz, btop: q.top, m: st.m, sc: st.sc });
    };
    // room after the last letter: that letter gets it as letter spacing
    const widen = gap => {
      const run = last(runs);
      if (!run || /\n$/.test(run.s)) return;
      const k = /[\ud800-\udbff][\udc00-\udfff]$/.test(run.s) ? 2 : 1, st = { ...run.st, more: { ...run.st.more, sp: R((run.st.more.sp || 0) + gap) } };
      if (run.s.length === k) run.st = st; else { runs.push({ s: run.s.slice(-k), st }); run.s = run.s.slice(0, -k); }
    };
    for (const p of parts) {
      if (p.br) { if (text) append("\n", style); pend = false; continue; }
      if (p.gap) { widen(p.gap); prev = null; continue; }
      const st = styleOf(p);
      rng.selectNodeContents(p.n);
      const { data } = p.n, rs = rng.getClientRects();
      if (!st || !rs.length) continue;      // not on the page (white space between boxes)
      // justified text, or text with wider word spaces: every space is as wide as the browser made it
      const wide = /justify/.test(cs.textAlign) || num(p.cs.wordSpacing) !== 0, single = rs.length === 1 && !wide && !dots && rs[0].left > clip.x1 - 1 && (rs[0].right < clip.x2 + 1 || clip.x2 >= W) && rs[0], keep = st.ws === "pre";
      if (keep) stiff = true;
      for (let j = 0; j < data.length; j++) {
        const from = j;
        let ch = data[j];
        if (/[ \t\n\r\f]/.test(ch)) {
          if (keep) { if (ch !== "\r") append(ch === "\t" ? "    " : ch === "\n" ? ch : " ", st); }
          else if (ch === "\n" && st.ws === "line") { if (text) append(ch, st); pend = false; }
          else pend = true;
          word = false;
          continue;
        }
        if (/[\u00ad\u200b\ufeff]/.test(ch)) continue;
        if (/[\ud800-\udbff]/.test(ch) && j + 1 < data.length) ch += data[++j];
        const spaced = pend && text && !/[ \n]$/.test(text);
        if (spaced) append(" ", st);
        pend = false;
        if (!single) { rng.setStart(p.n, from); rng.setEnd(p.n, j + 1); }
        const q = single || rng.getClientRects()[0];
        if (q && (q.width > 0 || q.height > 0)) {
          if (off(q)) {
            if (cur && dots && !cur.cut) { append("\u2026", style); cur.x2 = min(edge, cur.x2 + dots); }
            if (cur) cur.cut = 1;
            continue;
          }
          if (wide && spaced && prev && abs(q.top - prev.top) < prev.height * 0.5 && q.left > prev.right) {
            const extra = q.left - prev.right - (st.m.sp * st.sc + (st.more.sp || 0));
            if (extra > 0.4) { widen(extra); stiff = true; }
          }
          place(q, st);
          // the first word of the line: it did not fit into the line before
          if (cur.word >= 0) cur.word = cur.word && (spaced || cjkOf(ch) && p.cs.wordBreak !== "keep-all") ? -cur.word : q.right - cur.x1 || 0.1;
          prev = wide ? q : null;
        }
        ch = st.tt === "uppercase" || st.tt === "capitalize" && !word ? ch.toUpperCase() : st.tt === "lowercase" ? ch.toLowerCase() : ch;
        word = /[A-Za-z0-9\u00c0-\u024f\u0400-\u04ff]/.test(ch);
        append(ch, st);
      }
    }
    while (/[ \n]$/.test(text)) {
      text = text.slice(0, -1);
      last(runs).s = last(runs).s.slice(0, -1);
      if (!last(runs).s) runs.pop();
    }
    while (lines.length && last(lines).at >= text.length) lines.pop();
    const n = lines.length;
    if (!text || !n) return;
    if (abs(ctx.rot) >= 0.5) { turned(G, runs, text, lines); return; }
    lines.forEach((L, i) => Object.assign(L, { end: i + 1 < n ? lines[i + 1].at : text.length, base: L.btop + ascent(L.m) * L.sc, seen: lineSeen(L, ctx), box: { x: L.x1, y: L.y1, w: L.x2 - L.x1, h: L.y2 - L.y1 } }));
    const flexy = /flex|grid/.test(cs.display), lh = lineHeight(cs, sc), al = alignCss(cs).replace("j", "l"), foots = L => ({ base: R(L.base), bz: R(L.bz), ar: share(L.m) });        // justified: the spaces carry it
    // one line: a text box that does not wrap, at the place of the line
    const one = (L, how) => {
      const list = L.seen ? slice(runs, L.at, L.end, text) : [];
      if (list.length) { out.push({ t: "text", ...at(L.box), wrap: false, ...foots(L), runs: gradRuns(list, L.box), ...(how !== "l" && !L.cut && { al: how }), ...(lh && { lh }) }); notes.texts++; }
    };
    // text right behind something in the same row (the dot of a legend, the icon of a button) keeps its distance from that
    const before = flexy && parts[0].n?.previousElementSibling?.getBoundingClientRect(), follows = L => before && L.x1 > before.right - 1 && L.x1 - before.right < 1.5 * L.bz && L.y1 < before.bottom && L.y2 > before.top;
    const sideOf = L => flexy ? follows(L) ? "l" : gaps(L, q) : q.w > L.box.w + 3 ? al : gaps(L, inner(rect(host.parentNode.getBoundingClientRect()), getComputedStyle(host.parentNode), sc));
    // A width with which PowerPoint breaks the text where the browser did, though its letters may be a little wider or narrower:
    // more than the longest line has, less than any line has together with the first word of the next. 0: none.
    const freely = () => {
      let most = 0, least = 1e9, latin = false;
      for (const [i, L] of lines.entries()) {
        const next = lines[i + 1], before = next && text[next.at - 1];
        most = max(most, L.box.w);
        if (!next || before === "\n") continue;
        if (before !== " ") { if (!cjkOf(text.substr(next.at - 1, 2))) return 0; cut = 1; }
        if (!cjkOf(text[next.at])) latin = true;
        least = min(least, L.box.w + abs(next.word));
      }
      return cut && latin || least <= most * 1.03 ? 0 : (most + min(least, most * 1.2)) / 2;        // PowerPoint breaks inside Korean words only where it may do so in Latin ones, too
    };
    if (n === 1) { one(lines[0], sideOf(lines[0])); return; }
    // several lines: one text box that wraps as the browser wrapped, when the lines stand the way a text box puts them
    const spread = f => max(...lines.map(f)) - min(...lines.map(f)), pitch = (last(lines).base - lines[0].base) / (n - 1), left = min(...lines.map(L => L.x1)), right = max(...lines.map(L => L.x2));
    if (!lines.every((L, i) => L.seen && (!L.cut || i === n - 1) && (!i || abs(L.base - lines[i - 1].base - pitch) <= 1.5)) || pitch < 1 || (al === "c" ? spread(L => (L.x1 + L.x2) / 2) > 2.5 : spread(L => al === "r" ? L.x2 : L.x1) > 2)) { lines.forEach(L => one(L, al)); return; }
    let list = slice(runs, 0, text.length, text);
    const any = list.some(r => r._g), wide = any || stiff ? 0 : freely(), tight = flexy || left < q.x - 1.5 || right > q.x + q.w + 1.5 || al === "l" && left > q.x + 1.5;
    if (any) list = lines.flatMap((L, i) => gradRuns(slice(runs, L.at, L.end, text, i < n - 1), L.box));
    out.push({ t: "text", x: R(wide ? al === "c" ? (left + right - wide) / 2 : al === "r" ? right - wide : left : tight ? left : q.x), y: R(lines[0].y1), w: R(wide || (tight ? right - left : q.w)), h: R(last(lines).y2 - lines[0].y1),
      lh: R(pitch), ...foots(lines[0]), runs: list, ...(al !== "l" && { al }), ...(wide ? { cut } : { brk: lines.slice(1).map(L => L.at) }) });
    notes.texts++;
  }

  // ---- lists, fields, tables
  function roman(n) {
    const v = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1], s = "m cm d cd c xc l xl x ix v iv i".split(" ");
    return n < 1 || n > 3999 ? String(n) : v.reduce((out, k, i) => { while (n >= k) { out += s[i]; n -= k; } return out; }, "");
  }
  const alpha = n => { let out = n < 1 ? String(n) : ""; for (; n > 0; n = floor(n / 26)) out = String.fromCharCode(97 + --n % 26) + out; return out; };
  function counterText(n, kind) {
    const text = /alpha|latin/.test(kind) ? alpha(n) : /roman/.test(kind) ? roman(n) : (kind === "decimal-leading-zero" && n >= 0 && n < 10 ? "0" : "") + n;
    return /upper/.test(kind) ? text.toUpperCase() : text;
  }
  function firstChar(el) {
    const tw = doc.createTreeWalker(el, 4), rng = doc.createRange();
    for (let n; (n = tw.nextNode());) {
      const i = n.data.search(/\S/);
      if (i < 0) continue;
      rng.setStart(n, i); rng.setEnd(n, i + 1);
      const q = rng.getClientRects()[0];
      if (q && q.height > 0) return { q, cs: getComputedStyle(n.parentNode) };
    }
    return null;
  }
  // the bullet or number of a list item
  function marker(el, cs, r, ctx, out) {
    const type = cs.listStyleType, first = own(type) && abs(ctx.rot) < 0.5 && firstChar(el), ms = getComputedStyle(el, "::marker"), z = num(ms.fontSize) * ctx.sc, col = color(ms.color);
    if (!first || !col || z < 0.5) return;        // (also over a picture of the page: that one has no text, and so no bullets)
    const list = el.parentNode, m = metrics(first.cs), base = first.q.top + ascent(m) * ctx.sc, within = cs.listStylePosition === "inside", left = r.x + (num(cs.borderLeftWidth) + num(cs.paddingLeft)) * ctx.sc;
    if (/^(disc|circle|square)$/.test(type) && ms.content === "normal") {
      // The browser paints these itself, in pixels of the screen (zr of them to a px of the page): (2/3 of the height of the font
      // + 1) / 2 wide, 2/3 of that height + 7 pixels before the text.
      const zr = devicePixelRatio, asc = round(metrics(ms).a * zr), off = floor(asc * 2 / 3), d = floor((off + 1) / 2) / zr, w = d * ctx.sc,
        x = within ? first.q.left - (0.5 * num(ms.fontSize) + d + 1 / zr) * ctx.sc : left - (off + 7) / zr * ctx.sc, y = base + (floor(3 * (asc - off) / 2) - asc) / zr * ctx.sc, it = { t: type === "square" ? "rect" : "ellipse", ...at({ x, y, w, h: w }) };
      if (type === "circle") { it.line = col.c; it.lw = R(ctx.sc); } else it.fill = col.c;
      if (lineSeen({ x1: x, x2: x + w, y1: y, y2: y + w }, ctx)) { out.push(dim(it, type === "circle" ? "lo" : "op", col.o * ctx.op)); notes.boxes++; }
      return;
    }
    let k = list.localName === "ol" && list.hasAttribute("start") ? list.start : 1;
    for (const e of list.children) {
      if (e.localName === "li" && e.hasAttribute("value")) k = e.value;
      if (e === el) break;
      if (e.localName === "li") k++;
    }
    const text = /^["']/.test(type) ? type.slice(1, -1) : /^(decimal|(lower|upper)-(alpha|latin|roman))/.test(type) ? counterText(k, type) + "." : "\u2022", fo = fontFor(ms.fontFamily, "", num(ms.fontWeight)),
      right = within ? first.q.left - 0.3 * z : left - (text.length === 1 && text > "\u2000" ? 0.5 : 0.28) * z, run = dim({ s: text, f: fo.f, z: R(z), c: col.c }, "o", col.o * ctx.op);
    if (fo.b) run.b = 1;
    if (text && lineSeen({ x1: right - z, x2: right, y1: first.q.top, y2: first.q.bottom }, ctx)) {
      out.push({ t: "text", ...at({ x: right - 4 * z, y: first.q.top, w: 4 * z, h: first.q.height }), wrap: false, al: "r", base: R(base), bz: R(num(first.cs.fontSize) * ctx.sc), ar: share(m), runs: [run] });
      notes.texts++;
    }
  }
  // an input field, a text area, a choice: its box and what is written in it
  function field(el, cs, r, ctx, out) {
    const tag = el.localName, area = tag === "textarea", b = bounds(r), q = inner(r, cs, ctx.sc);
    if (r.w < 1 || r.h < 1 || clipped(b, ctx.clip) === 2) return;
    if (tag === "input" && !/^(text|search|email|url|tel|number|password|date|time|datetime-local|month|week)$/.test(el.type) || tag === "select" && el.multiple) {
      if (ctx.textOnly) return;
      if (pics.page) piece("page", b, ctx, out); else note("form control");
      return;
    }
    const L = look(el, cs, r.w, r.h, ctx.sc);
    if (!ctx.textOnly && L.any) box(el, cs, r, ctx, out, L);
    let col = textColor(el, cs), text = tag === "select" ? el.selectedIndex < 0 ? "" : el.options[el.selectedIndex].text : el.type === "password" ? "\u2022".repeat(el.value.length) : el.value;
    if (tag === "select" && col && !r.rot && cs.appearance !== "none" && r.w > 24 * ctx.sc) {      // the arrow the browser draws at its right end
      const x = r.x + r.w - (num(cs.borderRightWidth) + 4) * ctx.sc, y = r.y + r.h / 2, s = 2 * ctx.sc;
      for (const [x1, y1, x2, y2] of [[x - 4 * s, y - s, x - 2 * s, y + s], [x - 2 * s, y + s, x, y - s]]) out.push({ t: "line", x1: R(x1), y1: R(y1), x2: R(x2), y2: R(y2), line: col.c, lw: R(ctx.sc) });
    }
    if (!text) { text = el.getAttribute("placeholder"); col = color(getComputedStyle(el, "::placeholder").color) || col; }
    if (!text || !col || cs.visibility !== "visible") return;
    const fo = fontFor(cs.fontFamily, cjkOf(text), num(cs.fontWeight)), al = alignCss(cs), run = dim({ s: area ? text : text.replace(/\s+/g, " "), f: fo.f, z: R(num(cs.fontSize) * ctx.sc), c: col.c, ...(fo.fe && { fe: fo.fe }) }, "o", col.o * ctx.op);
    if (fo.b || fo.be) run.b = 1;
    out.push({ t: "text", ...inside(r, q), wrap: area, va: area ? "t" : "m", runs: [run], ...(al !== "l" && { al }) }); notes.texts++;
  }
  // the running text of a table cell, without places
  function cellRuns(cell, ctx) {
    const runs = [];
    let text = "", pend = false;
    (function gather(el, cs, link, deco) {
      const st = styleOf({ el, cs, ctx, link, deco });
      for (const node of el.childNodes) {
        if (node.nodeType === 3 && st) {
          for (let ch of node.data) {
            if (/[ \t\n\r\f]/.test(ch)) { pend = true; continue; }
            ch = st.tt === "uppercase" ? ch.toUpperCase() : st.tt === "lowercase" ? ch.toLowerCase() : ch;
            if (pend && text && !/[ \n]$/.test(text)) ch = " " + ch;
            pend = false;
            if (runs.length && last(runs).st === st) last(runs).s += ch; else runs.push({ s: ch, st });
            text += ch;
          }
        } else if (node.localName === "br") {
          if (text && !/\n$/.test(text)) { last(runs).s += "\n"; text += "\n"; }
          pend = false;
        } else if (node.nodeType === 1 && !SKIP.has(node.localName)) {
          const c = getComputedStyle(node);
          if (c.display !== "none") gather(node, c, node.localName === "a" && node.href || link, deco | decoOf(c));
        }
      }
    })(cell, getComputedStyle(cell), "", 0);
    return gradRuns(slice(runs, 0, text.length, text), {});
  }
  // a table whose cells hold plain text, all of it seen: a PowerPoint table. false: it is drawn box by box instead
  function table(el, cs, r, ctx, out) {
    const rows = [...el.rows], nr = rows.length, taken = rows.map(() => []), cells = [], xs = [], ys = [], rising = (list, n) => { for (let i = 0; i <= n; i++) if (!(list[i] > (i ? list[i - 1] : -1e9))) return false; return true; };
    if (!nr || nr > 60 || ctx.textOnly || cs.borderCollapse !== "collapse" && num(cs.borderSpacing) > 0.5 || el.querySelector("table,img,svg,canvas,video,input,button,select,textarea,ul,ol") || clipped(r, ctx.clip)) return false;
    for (const [i, row] of rows.entries()) {
      let c = 0;
      for (const cell of row.cells) {
        while (taken[i][c]) c++;
        const rs = min(cell.rowSpan || 1, nr - i), n = cell.colSpan, q = cell.getBoundingClientRect();
        if (cell.scrollWidth > cell.clientWidth + 1 || [...cell.querySelectorAll("*")].some(e => e.localName !== "br" && !/^(inline|none|contents)$/.test(getComputedStyle(e).display))) return false;
        for (let a = i; a < i + rs; a++) taken[a].fill(true, taken[a].length = max(taken[a].length, c + n)) && taken[a].fill(true, c, c + n);
        cells.push({ cell, i, c, rs, n });
        xs[c] ??= q.left; xs[c + n] ??= q.right; ys[i] ??= q.top; ys[i + rs] ??= q.bottom;
        c += n;
      }
    }
    const nc = xs.length - 1, L = look(el, cs, r.w, r.h, ctx.sc);
    if (nc < 1 || nc > 40 || !rising(xs, nc) || !rising(ys, nr)) return false;
    if (L.any) box(el, cs, r, ctx, out, L);
    const grid = rows.map(() => Array(nc).fill(null)), steps = list => list.slice(1).map((v, i) => R(v - list[i]));
    for (const { cell, i, c, rs, n } of cells) {
      const s = getComputedStyle(cell), o = grid[i][c] = {}, runs = cellRuns(cell, ctx), al = alignCss(s), lh = lineHeight(s, ctx.sc);
      let bg = null;
      for (let e = cell; e !== el && !bg; e = e.parentNode) bg = color(getComputedStyle(e).backgroundColor);
      if (runs.length) o.runs = runs;
      if (bg) { o.fill = bg.c; dim(o, "op", bg.o * ctx.op); }
      borders(s).forEach((b, k) => { if (b.w) o["b" + "trbl"[k]] = [b.c.c, R(b.w * ctx.sc)]; });
      o.pad = SIDES.map(side => R(num(s["padding" + side]) * ctx.sc));
      o.va = { middle: "m", bottom: "b" }[s.verticalAlign] || "t";
      if (al !== "l") o.al = al;
      if (lh) o.lh = lh;
      if (rs > 1 || n > 1) o.span = [rs, n];
    }
    out.push({ t: "table", x: R(xs[0]), y: R(ys[0]), w: R(xs[nc] - xs[0]), h: R(ys[nr] - ys[0]), cols: steps(xs), rows: steps(ys), cells: grid });
    notes.tables++;
    return true;
  }

  // ---- the walk
  const isLayer = (cs, pcs) => cs.position !== "static" || num(cs.opacity) < 1 || [cs.transform, cs.rotate, cs.scale, cs.filter].some(own) || cs.mixBlendMode !== "normal" || cs.isolation === "isolate" || cs.zIndex !== "auto" && /flex|grid/.test(pcs.display);
  // Enters an element: draws its own box (or the whole of it, when it is a picture, a field, a table). Returns what holds for its
  // content, or null when there is nothing more to read in it.
  function enter(el, cs, ctx, out) {
    const tag = el.localName, html = tag === "foreignObject", n = { ...ctx, op: ctx.op * num(cs.opacity) }, m = html ? { rot: 0, sc: 1 } : matrix(cs), seen = cs.visibility === "visible", as = why => { if (seen && pics.full) piece("full", rect(el.getBoundingClientRect()), n, out); else if (seen) note(why); return null; };
    const [top, right, bottom, left] = /absolute|fixed/.test(cs.position) && cs.clip.match(/-?[\d.]+(?=px)/g) || [];
    if (num(cs.opacity) < 0.01 || m.flat || right - left < 2 || bottom - top < 2) return null;        // clip: rect(...): words for screen readers only
    if (m.odd) return as("transform");        // skewed or turned in space: PowerPoint has nothing like it - the picture of it, as it is
    n.rot += m.rot; n.sc *= m.sc;
    if (abs(n.rot) > 180) n.rot -= 360 * Math.sign(n.rot);
    const r = rectOf(el, n), b = bounds(r);
    if (el.namespaceURI === SVGNS && !html) {
      if (tag !== "svg") return null;
      if (seen) svgPicture(el, cs, r, n, out);
      out.push(...svgHtml(el, n));
      return null;
    }
    if (el.getAttribute("data-shape") === "picture" || !/^horizontal/.test(cs.writingMode)) return as("picture of an element");        // asked for as a picture, or text that runs from top to bottom
    if (tag === "a" && el.href) n.link = el.href;
    if (seen) {
      if (tag === "img") { picture(el, cs, r, n, out); return null; }
      if (EMBED.has(tag)) { embedded(el, r, n, out); return null; }
      if (FIELD.has(tag)) { field(el, cs, r, n, out); return null; }
      if (tag === "table" && el.getAttribute("data-shape") !== "boxes" && abs(n.rot) < 0.5 && table(el, cs, r, n, out)) return null;
      const L = n.textOnly ? {} : look(el, cs, r.w, r.h, n.sc);
      if (L.any && box(el, cs, r, n, out, L) === "page") n.textOnly = true;
      if (cs.display === "list-item") marker(el, cs, r, n, out);
    }
    if ((cs.overflowX !== "visible" || cs.overflowY !== "visible") && el !== doc.body && abs(n.rot) < 0.5) {      // what its content is clipped to
      const c = ctx.clip, rad = radii(cs, b.w, b.h, n.sc), [t, q, u, l] = SIDES.map(s => num(cs[`border${s}Width`]) * n.sc), x1 = b.x + l, y1 = b.y + t, x2 = b.x + b.w - q, y2 = b.y + b.h - u;
      n.clip = { ...c, soft: false, ...(rad.any && { rr: rad.r, bx1: x1, by1: y1, bx2: x2, by2: y2 }),
        ...(cs.overflowX !== "visible" && { x1: max(x1, c.x1), x2: min(x2, c.x2) }), ...(cs.overflowY !== "visible" && { y1: max(y1, c.y1), y2: min(y2, c.y2) }) };
    }
    return n;
  }
  function inlineWalk(parent, pcs, ctx, out, layers, G, link, deco) {
    const gap = (cs, side) => { const v = (num(cs["margin" + side]) + num(cs[`border${side}Width`]) + num(cs["padding" + side])) * ctx.sc; if (v > 0.3) G.parts.push({ gap: v }); };
    for (const node of parent.childNodes) {
      const tag = node.localName;
      if (node.nodeType === 3 && node.data) G.parts.push({ n: node, el: parent, cs: pcs, link, deco, ctx });
      if (node.nodeType !== 1 || SKIP.has(tag)) continue;
      if (tag === "br") { G.parts.push({ br: true }); continue; }
      const cs = getComputedStyle(node), d = cs.display;
      if (d === "none" || node.matches(UI)) continue;
      if (isLayer(cs, pcs)) { flush(G); layers.push({ z: parseInt(cs.zIndex, 10) || 0, el: node, cs, ctx }); }
      else if (d === "contents") inlineWalk(node, cs, ctx, out, layers, G, link, deco);
      else if (d === "inline" && !REPLACED.has(tag) && node.namespaceURI === XHTML) {
        if (cs.visibility === "visible") inlineBox(node, cs, ctx, out);
        gap(cs, "Left");
        inlineWalk(node, cs, ctx, out, layers, G, tag === "a" && node.href || link, deco | decoOf(cs));
        gap(cs, "Right");
      } else {
        flush(G);
        const sub = enter(node, cs, ctx, out);
        if (sub) children(node, cs, sub, out, layers);
      }
    }
  }
  function children(el, cs, ctx, out, layers) {
    const G = { parts: [], host: el, cs, ctx, out };
    inlineWalk(el, cs, ctx, out, layers, G, ctx.link, 0);
    flush(G);
  }
  // An element that is painted as a layer of its own: itself, what lies under its content, its content, what lies over it - the
  // order in which the browser paints.
  function context(el, cs, ctx) {
    const head = [], body = [], layers = [], sub = enter(el, cs, ctx, head), paint = under => layers.filter(l => l.z < 0 === under).sort((a, b) => a.z - b.z).flatMap(l => context(l.el, l.cs, l.ctx));
    if (sub) children(el, cs, sub, body, layers);
    return [...head, ...paint(true), ...body, ...paint(false)];
  }

  // ---- ::before and ::after. The page reader reads elements. What a style sheet adds before or after the content of an element is
  // no element, so for the time of the reading each one is put into the page as a real element that looks the same.
  let made = [];
  // the text of a "content" value; counters are looked up in vals
  function contentText(str, el, vals = {}) {
    let text = "", url = "";
    for (const [all, s, attr, name, sep, kind, quote, link] of str.matchAll(/"((?:\\[\s\S]|[^"\\])*)"|attr\(\s*([^)\s,]+)[^)]*\)|counters?\(\s*([\w-]+)\s*(?:,\s*"([^"]*)"\s*)?(?:,\s*([\w-]+)\s*)?\)|((?:no-)?(?:open|close)-quote)|url\("([^"]*)"\)|\//g)) {
      if (all === "/") break;
      if (s) text += s.replace(/\\(?:([\da-f]{1,6})\s?|([\s\S]))/gi, (_, hex, ch) => hex ? String.fromCodePoint(parseInt(hex, 16)) : ch);
      if (attr) text += el.getAttribute(attr) || "";
      if (name) text += (vals[name] || [0]).slice(sep === undefined ? -1 : 0).map(v => counterText(v, kind || "decimal")).join(sep);
      if (quote) text += { "open-quote": "\u201c", "close-quote": "\u201d" }[quote] || "";
      if (link) url = link;
    }
    return { text, url };
  }
  // the values of the counters at every ::before / ::after that shows one
  function countAll(list) {
    const stack = {}, each = (str, on) => { const p = own(str) ? str.split(" ") : []; for (let i = 0; i < p.length; i += 2) on(stack[p[i]] = stack[p[i]] || [], +p[i + 1]); };
    const apply = (cs, parent) => {
      const there = st => { if (!st.length) st.push({ parent, v: 0 }); return last(st); };
      each(cs.counterReset, (st, v) => { if (st.length && last(st).parent === parent) st.pop(); st.push({ parent, v }); });
      each(cs.counterIncrement, (st, v) => { there(st).v += v; });
      each(cs.counterSet, (st, v) => { there(st).v = v; });
    };
    const pseudo = (el, which) => {
      const cs = getComputedStyle(el, "::" + which), one = list.find(o => o.el === el && o.which === which);
      if (!own(cs.content) || cs.content === "normal") return;
      apply(cs, el);
      if (one) one.vals = Object.fromEntries(Object.entries(stack).map(([k, st]) => [k, st.map(s => s.v)]));
    };
    (function visit(el) {
      const cs = getComputedStyle(el);
      if (cs.display === "none") return;
      apply(cs, el.parentNode);
      pseudo(el, "before");
      for (const e of el.children) if (e.namespaceURI === XHTML) visit(e);
      pseudo(el, "after");
      for (const st of Object.values(stack)) while (st.length && last(st).parent === el) st.pop();
    })(doc.body);
  }
  function materialise() {
    const list = [];
    // <use>: a copy of the part it shows, which takes its colours from there
    for (let turn = 0; turn < 4; turn++) for (const el of doc.body.querySelectorAll("svg use:not(defs *,symbol *)")) {
      const of = el.href.baseVal, from = of[0] === "#" && doc.getElementById(of.slice(1)), node = doc.createElementNS(SVGNS, "g"), [x, y, w, h] = [el.x, el.y, el.width, el.height].map(v => v.baseVal.value);
      if (!from || from.contains(el)) continue;
      const own = /^(symbol|svg)$/.test(from.localName), to = doc.createElementNS(SVGNS, own ? "svg" : "g"), copy = from.cloneNode(true);
      if (own) for (const { name, value } of from.attributes) to.setAttribute(name, value);
      for (const [name, value] of Object.entries(own ? { x, y, width: w || "100%", height: h || "100%" } : { transform: `translate(${x} ${y})` })) to.setAttribute(name, value);
      to.append(...own ? copy.childNodes : [copy]);
      svgStyle(el, node);
      node.style.color = getComputedStyle(el).color;
      node.append(to);
      el.replaceWith(node);
      made.push({ el, node });
    }
    for (const el of doc.body.querySelectorAll("*")) {
      if (el.namespaceURI !== XHTML || NOPSEUDO.has(el.localName) || SKIP.has(el.localName)) continue;
      for (const which of ["before", "after"]) {
        const cs = getComputedStyle(el, "::" + which), { content } = cs;
        if (!own(content) || content === "normal" || cs.display === "none") continue;
        list.push({ el, which, content, css: [...cs].filter(p => !/^(content$|counter-|animation|transition)/.test(p) && cs.getPropertyValue(p)).map(p => `${p}:${cs.getPropertyValue(p)} !important;`).join("") + "animation:none !important;transition:none !important;" });
      }
    }
    if (!list.length) return;
    if (list.some(o => /counters?\(/.test(o.content))) countAll(list);
    for (const o of list) {
      const { text, url } = contentText(o.content, o.el, o.vals);
      o.node = doc.createElement("span");
      o.node.setAttribute("data-ph-pseudo", o.which);
      o.node.setAttribute("style", o.css);
      if (url) o.node.append(Object.assign(new Image(), { src: url })); else o.node.append(text);
    }
    const css = doc.head.appendChild(doc.createElement("style"));
    css.textContent = "[data-ph-nb]::before{content:none !important;display:none !important}[data-ph-na]::after{content:none !important;display:none !important}";
    for (const { el, which, node } of list) { el.setAttribute("data-ph-n" + which[0], ""); el[which === "after" ? "append" : "prepend"](node); }
    made.push(...list, { el: css, which: "", node: css });
  }
  function dematerialise() {
    for (const { el, which, node } of made.reverse()) if (which === undefined) node.replaceWith(el); else { node.remove(); el.removeAttribute("data-ph-n" + which[0]); }
    made = [];
  }

  // ---- the page for its pictures
  function finish() {
    for (const a of doc.getAnimations()) try { if (a.playState !== "finished" && isFinite(a.effect.getComputedTiming().endTime)) a.finish(); } catch (e) { /* one that cannot end */ }
  }
  let frozen = [], bareStyle = null;
  // Prepares the page for a picture the host takes of it: 1 without its text (text boxes come on top of pieces of this picture),
  // 2 only its background, 3 without its text and without the content of the elements marked by plan(), 0 as it was. Colours that
  // follow the text colour (borders, drawings) are kept as they are first.
  S.bare = mode => {
    const root = doc.documentElement;
    if (mode && !bareStyle) {
      finish();
      const keep = [];
      for (const el of doc.body.querySelectorAll("*")) {
        const cs = getComputedStyle(el), set = {};
        if (cs.display === "none") continue;
        if (el.namespaceURI === SVGNS) Object.assign(set, { fill: cs.fill, stroke: cs.stroke });
        else {
          if (SIDES.some(s => num(cs[`border${s}Width`]))) for (const s of SIDES) set[`border-${s.toLowerCase()}-color`] = cs[`border${s}Color`];
          if (own(cs.boxShadow)) set["box-shadow"] = cs.boxShadow;
          if (color(cs.backgroundColor)) set["background-color"] = cs.backgroundColor;
          if (num(cs.outlineWidth) > 0 && cs.outlineStyle !== "none") set["outline-color"] = cs.outlineColor;
          if (cs.webkitBackgroundClip === "text") set["background-image"] = "none";
        }
        if (Object.keys(set).length) keep.push([el, set]);
      }
      for (const [el, set] of keep) {
        frozen.push([el, el.getAttribute("style")]);
        for (const p in set) el.style.setProperty(p, set[p], "important");
      }
      bareStyle = doc.head.appendChild(doc.createElement("style"));
      bareStyle.textContent = "html.ph-bare *,html.ph-bare *::before,html.ph-bare *::after{color:transparent !important;-webkit-text-fill-color:transparent !important;-webkit-text-stroke-color:transparent !important;" +
        "text-shadow:none !important;text-decoration-color:transparent !important;caret-color:transparent !important;transition:none !important}" +
        "html.ph-bare *::marker{color:transparent !important}html.ph-bare *::placeholder{color:transparent !important;-webkit-text-fill-color:transparent !important}" +
        `html.ph-bare :is(${UI}),html.ph-ground body *,html.ph-ground body::before,html.ph-ground body::after,html.ph-peelview [data-ph-peel] *,html.ph-peelview [data-ph-peel]::before,html.ph-peelview [data-ph-peel]::after{visibility:hidden !important}`;
    }
    for (const [name, on] of [["ph-bare", mode], ["ph-ground", mode === 2], ["ph-peelview", mode === 3]]) root.classList.toggle(name, !!on);
    if (!mode && bareStyle) {
      for (const [el, css] of frozen) if (css === null) el.removeAttribute("style"); else el.setAttribute("style", css);
      frozen = [];
      bareStyle.remove(); bareStyle = null;
    }
  };
  function begin(o = {}) {
    const names = o.installed || S.installed || [];
    opts = o; pics = o.pictures || {};
    W = doc.documentElement.clientWidth; H = doc.documentElement.clientHeight;        // the page without its scroll bars
    notes = { texts: 0, boxes: 0, pictures: 0, pieces: 0, tables: 0, skipped: {}, fonts: {}, missing: {} };
    installed = names.length ? new Map(names.map(n => [n.toLowerCase(), n])) : null;
    reading = new Map(); styles = new Map(); bodyBgUsed = false;
    finish();
  }
  // the background of the page: of <html>, or of <body> when <html> has none
  function ground() {
    const L = look(doc.documentElement, getComputedStyle(doc.documentElement), W, H, 1);
    if (L.fill || L.grad || L.complex) return L;
    const body = look(doc.body, getComputedStyle(doc.body), W, H, 1);
    bodyBgUsed = true;
    return body;
  }
  // Which pictures of the page the reading would use: { ground: the background of the page has no shape, peel: elements whose own
  // look has no shape while what is in them has (they are marked) }.
  S.plan = o => {
    begin(o);
    for (const el of doc.body.querySelectorAll("[data-ph-peel]")) el.removeAttribute("data-ph-peel");
    const g = ground();
    let peel = 0;
    bodyBgUsed = false;
    for (const el of doc.body.querySelectorAll("*")) {
      if (el.namespaceURI !== XHTML || REPLACED.has(el.localName) || SKIP.has(el.localName) || !el.firstElementChild || el.closest("[data-ph-peel]") || el.matches(UI)) continue;
      const cs = getComputedStyle(el), b = el.getBoundingClientRect();
      if (cs.display === "none" || cs.visibility !== "visible" || b.width < 2 || b.height < 2 || b.right <= 0 || b.bottom <= 0 || b.left >= W || b.top >= H) continue;
      const L = look(el, cs, b.width, b.height, 1);
      if (L.complex && !L.hold && [...el.querySelectorAll("*")].slice(0, 600).some(isBoxy)) { el.setAttribute("data-ph-peel", ""); peel++; }
    }
    return { ground: g.complex, peel, w: W, h: H };
  };

  // ---- the description
  // Reads the page. options: pictures { page, ground, peel, full } (which pictures of the page the host has), backdrop (the whole
  // page as one picture, with its text on top), installed (the fonts of the PC), strict (nothing may reach beyond the page), max
  // (elements).
  S.walk = o => {
    begin(o);
    const spec = { v: 1, w: W, h: H, bg: "#ffffff" }, ctx = { op: 1, rot: 0, sc: 1, clip: { x1: 0, y1: 0, x2: W, y2: H, soft: !opts.strict, rr: null }, textOnly: false, link: "" }, most = opts.max || 3000;
    let items = [];
    try {
      materialise();
      const g = ground(), whole = { root: 1, x: 0, y: 0, w: W, h: H }, src = opts.backdrop && pics.page ? "page" : g.complex && pics.ground ? "ground" : "", cs = getComputedStyle(doc.body);
      if (g.fill) spec.bg = g.fill.c;
      if (innerWidth > W + 0.5 || innerHeight > H + 0.5) Object.assign(spec, { vw: innerWidth, vh: innerHeight });        // what the pictures of the page show
      if (src) { items.push({ t: "img", src, ...whole }); notes.pieces++; ctx.textOnly = src === "page"; }
      else {
        if (g.complex) { note("background of the page"); roughly(g); }
        if (g.grad && !g.fill) spec.bg = g.grad.s[0][0];
        items.push({ t: "rect", ...whole, ...(g.grad ? { grad: g.grad } : { fill: g.fill ? g.fill.c : "#ffffff" }) });
      }
      if (cs.display !== "none") items.push(...context(doc.body, cs, ctx));
    } finally {
      dematerialise();
      for (const el of doc.body.querySelectorAll("[data-ph-peel]")) el.removeAttribute("data-ph-peel");
    }
    // A piece of the picture of the page has no text in it and would cover text that was drawn before it. Text around the element
    // the piece shows (in the room of its shadow) goes on top; text behind the element itself stays behind it, as on the page.
    const done = [];
    for (const p of items) {
      const o = p._own;
      delete p._own;
      if (p.t !== "img" || p.root || p.src !== "page" && p.src !== "peel") { done.push(p); continue; }
      const over = done.filter(k => {
        const x = k.x + k.w / 2, y = k.y + k.h / 2;
        return k.t === "text" && k.x < p.x + p.w && k.x + k.w > p.x && k.y < p.y + p.h && k.y + k.h > p.y && !(o && x > o.x && x < o.x + o.w && y > o.y && y < o.y + o.h);
      });
      done.splice(0, done.length, ...done.filter(k => !over.includes(k)), p, ...over);
    }
    if (done.length > most) { notes.skipped[`more than ${most} elements`] = done.length - most; done.length = most; }
    notes.fonts = Object.keys(notes.fonts);
    return S.last = Object.assign(spec, { items: done, notes }, opts.name && { name: String(opts.name) });
  };
  // a page that is taller than the screen: how many screens it has, and going to the next of them (from where on it is new is the answer)
  function scroller() {
    const se = doc.scrollingElement, flows = el => getComputedStyle(el).overflowY;
    if (se.scrollHeight > se.clientHeight + 4 && flows(doc.body) !== "hidden" && flows(doc.documentElement) !== "hidden") return se;
    let best = null, area = 0.4 * innerWidth * innerHeight;       // null: nothing scrolls, what is cut off stays so
    for (const el of doc.body.querySelectorAll("*")) {
      const b = el.getBoundingClientRect();
      if (el.scrollHeight > el.clientHeight + 4 && el.clientHeight >= 40 && b.width * b.height > area && /auto|scroll/.test(flows(el))) { area = b.width * b.height; best = el; }
    }
    return best;
  }
  S.screens = () => { const se = scroller(); return se ? max(1, min(20, ceil((se.scrollHeight - 4) / se.clientHeight))) : 1; };
  S.scroll = i => {
    const se = scroller() || doc.scrollingElement, was = se.scrollTop;
    se.scrollTo({ top: i * se.clientHeight, behavior: "instant" });
    return (se === doc.scrollingElement ? 0 : se.getBoundingClientRect().top) + se.clientHeight - se.scrollTop + was;
  };
  // A slide has no scroll bars: takes them away. The page gets their room and hears of it as a change of its size.
  S.bars = () => {
    const root = doc.documentElement, w = root.clientWidth, h = root.clientHeight, css = doc.head.appendChild(doc.createElement("style"));
    css.textContent = "html,html *{scrollbar-width:none !important}html::-webkit-scrollbar,html *::-webkit-scrollbar{display:none !important}";
    if (root.clientWidth !== w || root.clientHeight !== h) dispatchEvent(new Event("resize"));
  };
  // During the slide show: the page as shapes on a new slide right after its own ({ to: 3 }: on slide 3; { to: "here" }: on its own
  // slide, where they lie over the live page from then on). The host has no pictures of the page to cut pieces out of, so what
  // PowerPoint has no shape for is left out (notes.skipped) or drawn roughly. The answer comes as the event "pptshapes" on window
  // (detail: { ok, text }).
  S.send = (o = {}) => !!(window.pptHtml && window.pptHtml.addShapes) && window.pptHtml.addShapes(S.walk(o), o.to ?? "new");
  if (window.PH) window.PH.toShapes = S.send;
})();
