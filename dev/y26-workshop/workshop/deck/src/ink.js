/* ink.js : the letters as a part of the picture.
 *
 * PowerPoint for Mac shows every slide in a browser view of its own. When such a page has anything that the browser itself must paint (a letter is enough), the browser builds a second drawing machine for it in the moment
 * in which the page comes up for the first time, and until that is done (.6 to 1.3 s) nothing at all reaches the screen. A WebGL canvas is handed on as it is. So a page there consists of its canvas alone, and the words, the
 * month and the clock are drawn into it.
 *
 * text.js speaks to a Leaf the way it speaks to an element (style.opacity, style.color, style.transform ...); a leaf that is a letter has h. put() walks through them and draws every letter as one piece of the sheet on
 * which all letters of the page stand once, in exactly the size and at exactly the fraction of a pixel at which they are seen. */
const SIDE = 1024, GAP = 3, STAY = [1, 0, 0, 1, 0, 0], ROW = 14;
export const INK = { letters: [`#version 300 es
precision highp float;layout(location=1) in vec4 a;layout(location=2) in vec2 b;layout(location=3) in vec4 s;layout(location=4) in vec4 k;uniform vec2 z;out vec2 u;flat out vec4 c;
void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1),p=a.xy+a.zw*q.x+b*q.y;u=mix(s.xy,s.zw,q)*z;c=k;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}`, `#version 300 es
precision highp float;uniform sampler2D A;in vec2 u;flat in vec4 c;out vec4 o;void main(){float k=texture(A,u).r*c.a;o=vec4(c.rgb*k,k);}`] };

/** what text.js takes for an element */
export class Leaf {
  constructor(cls = '', up = null) { this.cls = cls; this.kids = []; this.style = {}; this.textContent = ''; this.h = null; this.dark = / ln |^ln /.test(cls + ' '); if (up) up.kids.push(this); }
  appendChild(e) { if (e instanceof Leaf) this.kids.push(e); return e; }
  prepend(e) { this.kids.unshift(e); }
  setAttribute() { }
  get children() { return this.kids; }
  get firstElementChild() { return this.kids[0]; }
}

export function createInk(T) {
  const root = new Leaf(), cells = new Map(), inks = new Map(), metrics = new Map(), ruler = document.createElement('canvas').getContext('2d');   // (it only measures: nothing is ever painted on it)
  let gl = T.gl, sheet = null, high = 0, todo = [], scale = 0, x0 = 0, y0 = 0, tall = 0, tex = null, there = 0, va = null, vb = null, data = new Float32Array(256 * ROW), n = 0;
  const wide = (s, font) => { ruler.font = font; return ruler.measureText(s).width; };
  /** from the upper edge of a line of this height (px) to the foot of its letters, as a browser has it */
  const foot = (font, lh) => { let m = metrics.get(font); if (!m) { ruler.font = font; const x = ruler.measureText('가'), s = parseFloat(/([\d.]+)px/.exec(font)[1]); metrics.set(font, m = [Math.round(x.fontBoundingBoxAscent ?? s * 1.15), Math.round(x.fontBoundingBoxDescent ?? s * .29)]); } return Math.floor((lh - m[0] - m[1]) / 2) + m[0]; };
  const colour = s => { let c = inks.get(s); if (!c) { if (inks.size > 3000) inks.clear(); c = s[0] === '#' ? [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16) / 255).concat(1) : s.match(/[\d.]+/g).map((v, i) => i < 3 ? v / 255 : +v); if (c.length < 4) c.push(1); inks.set(s, c); } return c; };

  /* ---------- the sheet ----------
   * It is kept as plain bytes. The canvas on which new letters are written is gone again at once: when the process that draws for all pages of the program ends, a page of PowerPoint for Mac that still has a 2D canvas may never
   * find out of the attempt to make it anew. */
  /** the place of a letter on the sheet: [x, y, width, height, from its origin to the left edge, from its foot to the upper edge] in px of the sheet; ph: the fraction of a pixel at which it begins */
  function cell(font, text, ph) {
    const key = font + '|' + ph + '|' + text; let g = cells.get(key); if (g !== undefined) return g; if (!sheet) sheet = new Uint8Array(SIDE * (high = 512));
    const f = font.replace(/([\d.]+)px/, (_, s) => (s * scale).toFixed(3) + 'px'); ruler.font = f; const m = ruler.measureText(text), l = Math.floor(-(m.actualBoundingBoxLeft ?? 2)) - 1, r = Math.ceil((m.actualBoundingBoxRight ?? m.width) + ph) + 1, t = Math.ceil(m.actualBoundingBoxAscent ?? scale * 40) + 1, b = Math.ceil(m.actualBoundingBoxDescent ?? scale * 12) + 1, w = r - l, h = t + b;
    if (!text.trim() || w < 3 || h < 3) { cells.set(key, null); return null; }
    if (x0 + w + 2 * GAP > SIDE) { x0 = 0; y0 += tall; tall = 0; } while (y0 + h + 2 * GAP > high && high < 4096) { const old = sheet; sheet = new Uint8Array(SIDE * (high *= 2)); sheet.set(old); } if (y0 + h + 2 * GAP > high) { console.warn('the sheet of letters is full'); cells.set(key, null); return null; }
    g = [x0 + GAP, y0 + GAP, w, h, l, t]; todo.push([f, text, ph, ...g]); x0 += w + 2 * GAP; tall = Math.max(tall, h + 2 * GAP); cells.set(key, g); return g;
  }
  const fresh = k => { scale = k; cells.clear(); todo = []; x0 = y0 = tall = 0; there = 0; if (sheet) sheet.fill(0); };
  /** the new letters are written, and the sheet goes to the card */
  function up() {
    if (!sheet || !todo.length && tex && there === high) return; let lo = high, hi = 0; for (const [, , , , y, , h] of todo) { lo = Math.min(lo, y); hi = Math.max(hi, y + h); }
    if (hi > lo) {
      const c = document.createElement('canvas'); c.width = SIDE; c.height = hi - lo; const p = c.getContext('2d', { alpha: false, willReadFrequently: true }); p.fillStyle = '#000'; p.fillRect(0, 0, SIDE, hi - lo); p.fillStyle = '#fff'; p.textBaseline = 'alphabetic'; if ('fontKerning' in p) p.fontKerning = 'none';
      let f = ''; for (const [font, text, ph, x, y, , , l, t] of todo) { if (font !== f) p.font = f = font; p.fillText(text, x - l + ph, y - lo + t); }
      const d = p.getImageData(0, 0, SIDE, hi - lo).data; c.width = c.height = 0; for (const [, , , x, y, w, h] of todo) for (let j = y; j < y + h; j++) for (let i = j * SIDE + x, k = ((j - lo) * SIDE + x) * 4, e = i + w; i < e; i++, k += 4) sheet[i] = d[k];
    }
    todo = []; if (!tex) { tex = gl.createTexture(); there = 0; } gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    if (there !== high) { there = high; gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, SIDE, high, 0, gl.RED, gl.UNSIGNED_BYTE, sheet); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MAX_LEVEL, 3]]) gl.texParameteri(gl.TEXTURE_2D, k, v); }
    else if (hi > lo) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, lo, SIDE, hi - lo, gl.RED, gl.UNSIGNED_BYTE, sheet.subarray(lo * SIDE, hi * SIDE)); gl.generateMipmap(gl.TEXTURE_2D); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
  }

  /* ---------- boxes with a style ---------- */
  const times = (A, B) => Object.assign([A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]], { free: A.free || B.free });   // (free: it is turned or grows, now or at another time)
  function matrix(e, t, r) {
    const key = t + '|' + r; if (e.was_ === key) return e.m_; e.was_ = key; const o = (e.style.transformOrigin || '640 360').match(/-?[\d.]+/g).map(Number); let M = [1, 0, 0, 1, o[0], o[1]];
    const turn = d => { const a = d / 57.29578, c = Math.cos(a), s = Math.sin(a); M = times(M, [c, s, -s, c, 0, 0]); }; if (r) turn(parseFloat(r));
    for (const [, f, v] of (t || '').matchAll(/(\w+)\(([^)]*)\)/g)) { const [x, y] = v.split(',').map(parseFloat); if (f === 'translate') M = times(M, [1, 0, 0, 1, x, y || 0]); else if (f === 'translateX') M = times(M, [1, 0, 0, 1, x, 0]); else if (f === 'translateY') M = times(M, [1, 0, 0, 1, 0, x]); else if (f === 'scale') M = times(M, [x, 0, 0, y ?? x, 0, 0]); else if (f === 'rotate') turn(x); }
    M = times(M, [1, 0, 0, 1, -o[0], -o[1]]); M.free = !!r || /scale|rotate/.test(t); return e.m_ = M;
  }
  /** one piece of the sheet into the picture. x, y: the origin of the letter; up, down: what lies above or below these lines is cut off */
  function stamp(font, text, x, y, M, a, c, still, up_, down) {
    const flat = !M.free; let X = (x + M[4]) * scale, Y = (y + M[5]) * scale, ph = 0;
    if (flat) { if (still) { ph = Math.round((X - Math.floor(X)) * 4) / 4; X = Math.floor(X); if (ph === 1) { ph = 0; X++; } } else X = Math.round(X); if (M[5] === 0 && up_ === undefined) Y = Math.round(Y); }
    const g = cell(font, text, ph); if (!g || !c) return; const k = 1 / scale; let [gx, gy, w, h, l, t] = g; if ((n + 1) * ROW > data.length) { const d = new Float32Array(data.length * 2); d.set(data); data = d; } let i = n * ROW;
    if (flat) {
      let top = Y - t; if (up_ !== undefined) { const lo = Math.max(0, up_ * scale - top), hi = Math.min(h, down * scale - top); if (hi <= lo) return; gy += lo; top += lo; h = hi - lo; }
      data[i] = (X + l) * k; data[i + 1] = top * k; data[i + 2] = w * k; data[i + 3] = 0; data[i + 4] = 0; data[i + 5] = h * k;
    } else { const u = x + l * k, v = y - t * k; data[i] = M[0] * u + M[2] * v + M[4]; data[i + 1] = M[1] * u + M[3] * v + M[5]; data[i + 2] = M[0] * w * k; data[i + 3] = M[1] * w * k; data[i + 4] = M[2] * h * k; data[i + 5] = M[3] * h * k; }
    data[i + 6] = gx; data[i + 7] = gy; data[i + 8] = gx + w; data[i + 9] = gy + h; data[i + 10] = c[0]; data[i + 11] = c[1]; data[i + 12] = c[2]; data[i + 13] = c[3] * a; n++;
  }
  /** all: every letter that could ever be seen gets its place on the sheet, nothing is drawn */
  function walk(e, M, a, c, all) {
    const s = e.style; if (!all && s.display === 'none') return; if (s.opacity !== undefined && s.opacity !== '') a *= s.opacity; if (!all && a <= .003) return; if (e.dark) c = null; if (s.color) c = colour(s.color);
    const h = e.h, moves = s.transform && s.transform !== 'none';
    if (h && h.lines) {   // a strip of lines behind a window that is one line high: it turns by its transform, told in em (one line = 1.5 em)
      const u = moves ? -parseFloat(/-?[\d.]+/.exec(s.transform)[0]) / 1.5 : 0, k0 = Math.floor(u + 1e-4), k1 = u - k0 < 1e-3 ? k0 : k0 + 1; for (let k = all ? 0 : k0; k <= (all ? h.lines.length - 1 : k1); k++) if (h.lines[k]) stamp(h.font, h.lines[k], h.x[k], h.y + (k - (all ? k : u)) * h.lh, M, a, all ? null : c, false, u === k0 || all ? undefined : h.top, h.top + h.lh); return;
    }
    if (moves || s.rotate) M = times(M, matrix(e, moves ? s.transform : '', s.rotate));
    if (h && h.cells) {   // a row of figures that ends at a place on the right: every one stands in the middle of its own width
      if (all) { for (const d of h.all) stamp(h.font, d, 0, 0, STAY, 0, null, false); return; } let x = h.right; const c2 = colour(h.color); for (let i = e.kids.length; i--;) { const b = e.kids[i], w = parseFloat(b.style.width || 0) * h.size, t = b.textContent; x -= w; if (t && t !== ' ') stamp(h.font, t, x + (w - wide(t, h.font)) / 2, h.y, M, a, c2, false); } return;
    }
    if (h && (all || c)) stamp(h.font, e.textContent, h.x, h.y, M, a, all ? null : c, h.still);
    for (const k of e.kids) walk(k, M, a, c, all);
  }
  return {
    root, Leaf, wide,
    /** this leaf is a letter (or a short text that stays together): x = its left end, or with align .5 its middle, 1 its right end; top, lh: the line it stands in */
    letter(e, { font, x, top, lh, align = 0, still = true }) { e.h = { font, x: align ? x - wide(e.textContent, font) * align : x, y: top + foot(font, lh), still }; return e; },
    strip(e, { font, lines, x, top, lh, align = 0 }) { e.h = { font, lines: lines.map(l => l.trim()), x: lines.map(l => align ? x - wide(l.trim(), font) * align : x), y: top + foot(font, lh), top, lh }; return e; },
    row(e, { font, size, right, top, lh, color, all }) { e.h = { font, size, right, y: top + foot(font, lh), color, cells: true, all }; return e; },
    /** all letters that have been told so far, before anybody sees the page */
    learn(k) { if (k !== scale) fresh(k); walk(root, STAY, 1, null, true); up(); },
    /** into the picture. k: px of the canvas to one of the 1280x720 picture; rest: is there time to write the letters anew in another size? */
    put(k, rest) {
      if (!scale || k !== scale && rest) this.learn(k); n = 0; walk(root, STAY, 1, null, false); if (!n) return; up();
      const u = T.use('letters', true); if (!va) { va = gl.createVertexArray(); vb = gl.createBuffer(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, vb); [[1, 4, 0], [2, 2, 16], [3, 4, 24], [4, 4, 40]].forEach(([i, s, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, s, gl.FLOAT, false, ROW * 4, o); gl.vertexAttribDivisor(i, 1); }); }
      gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, data.subarray(0, n * ROW), gl.DYNAMIC_DRAW); T.tex(u.A, 0, tex); gl.uniform2f(u.z, 1 / SIDE, 1 / high); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); T.draws++; gl.bindVertexArray(T.quad);
    },
    /** the card is another one now: the letters and their sheet stay */
    home(tools) { T = tools; gl = T.gl; tex = va = vb = null; there = 0; return this; },
    info: () => ({ letters: cells.size, drawn: n, sheet: sheet ? [SIDE, high, y0 + tall] : null, scale })
  };
}
