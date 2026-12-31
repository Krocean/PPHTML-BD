/* text.js : the few words of the deck. A page has one line that somebody said in its month, who said it, the month and the clock. The letters begin as embers and cool down; before the page is left they become
 * embers again and fly into the lantern. Only colours and opacities move: no filter, no layout. What a letter looks like is a function of r (seconds since the page arrived) alone.
 * A page with a way of its own to say it (a sign, an echo, cards) draws it in text(K, S, a) of its module and puts the places of its letters into K.q.mark.
 * In PowerPoint for Mac nothing of this is in the document: el() gives a Leaf of ink.js there, and the letters are drawn into the picture. */
import { clamp, span, smooth, mix, REST } from 'kit/stage.js';
import { TEXT } from './world.js';
import { WORDS } from './words.js';
/** how large the names are (who said it, and when) */
export const WHO = 25;
const COOL = .9, STEPS = 24, element = (tag, cls, to) => { const e = document.createElement(tag); if (cls) e.className = cls; if (to) to.appendChild(e); return e; };
/** the colours of a letter from dark to cold: [time, r, g, b, opacity] */
const HEAT = { light: [[0, 255, 72, 12, 0], [.12, 255, 112, 30, .95], [.3, 255, 178, 92, 1], [.5, 255, 206, 146, 1], [1, 245, 238, 225, 1]], dark: [[0, 214, 70, 10, 0], [.12, 232, 90, 12, .95], [.4, 190, 66, 12, 1], [1, 33, 27, 23, 1]] };
const cooled = (list, last) => Array.from({ length: STEPS + 1 }, (_, i) => { const u = i / STEPS, l = [...list.slice(0, -1), last || list[list.length - 1]]; let k = 0; while (k < l.length - 2 && l[k + 1][0] < u) k++; const a = l[k], b = l[k + 1], v = span(u, a[0], b[0]); return `rgba(${[1, 2, 3].map(j => Math.round(mix(a[j], b[j], v))).join()},${mix(a[4], b[4], v).toFixed(3)})`; });
const inks = (h, say, quiet) => ({ ink: cooled(h), say: cooled(h, [1, ...say, 1]), quiet: cooled(h, [1, ...quiet, 1]), warm: cooled(h, [1, 255, 226, 180, 1]), gold: cooled(h, [1, 255, 196, 92, 1]) });
/** light: on the night; bright: on a sky by day; dark: ink on paper; cocoa: on a sky at dawn */
export const LUT = { light: inks(HEAT.light, [255, 236, 206], [212, 198, 176]), bright: inks(HEAT.light, [255, 250, 240], [246, 240, 228]), dark: inks(HEAT.dark, [33, 27, 23], [58, 44, 32]), cocoa: inks(HEAT.dark, [58, 28, 12], [84, 48, 26]) };
/** clock, month: the colour and how strong it is */
const COLD = { light: [241, 230, 210, .82], bright: [255, 250, 240, .95], dark: [44, 32, 22, 1], cocoa: [58, 28, 12, 1] };

export function createText(root, PAGES, W, MODS) {
  const G = W.ink, el = G ? (tag, cls, to) => new G.Leaf(cls, to) : element; if (G) root = G.root;
  const pen = document.createElement('canvas').getContext('2d'), book = {}, one = new Map(), wide = (s, font) => { let w = 0; for (const c of s) { const k = c + font; let x = one.get(k); if (x === undefined) { pen.font = font; one.set(k, x = c === ' ' && /Title/.test(font) ? .31 * parseFloat(/([\d.]+)px/.exec(font)[1]) : pen.measureText(c).width); } w += x; } return w; },   // (the blank of the title font is wider between two letters than alone)
    H = s => `900 ${s}px Title`, S500 = s => `500 ${s}px Sans`;
  /** one line of letters. x: its left or right end or its middle, y = middle */
  function line(q, box, text, { x, y, align, font, size, cls = '', lut }) {
    const d = el('div', 'ln ' + cls, box), run = { d, c: [], cue: 0, step: .024, lut, was: -2, text, font }; d.style.cssText = `top:${(y - size * .8).toFixed(1)}px;height:${(size * 1.6).toFixed(1)}px;line-height:${(size * 1.6).toFixed(1)}px;font-size:${size}px;` + (align === 'right' ? `right:${(1280 - x).toFixed(1)}px;text-align:right` : align === 'center' ? `left:${(x - 600).toFixed(1)}px;width:1200px;text-align:center` : `left:${x.toFixed(1)}px`);
    run.w = wide(text, font); run.x = align === 'right' ? x - run.w : align === 'center' ? x - run.w / 2 : x; run.y = y; run.h = size * 1.2;
    [...text].forEach((c, k) => { if (c === ' ') return G ? 0 : d.appendChild(document.createTextNode(' ')); const i = el('i', '', d); i.textContent = c; i.at = k; if (G) G.letter(i, { font, x: run.x + wide(text.slice(0, k), font), top: y - size * .8, lh: size * 1.6 }); run.c.push(i); }); d.setAttribute('aria-label', text); q.runs.push(run); return run;
  }
  /** the words that fly: runs of letters, and when (r) they are all alight. turn: they stand on a slope (degrees, round x, y) */
  function marks(q, runs, spread = .28, turn = null) {
    const at = [], t = turn && turn[0] / 57.2958; let lit = 0, j = 0; const n = runs.reduce((k, u) => k + u.c.length, 0);
    for (const u of runs) u.c.forEach((i, k) => { let x = u.x + wide(u.text.slice(0, i.at), u.font) + wide(u.text[i.at], u.font) / 2, y = u.y; if (t) { const a = x - turn[1], b = y - turn[2]; x = turn[1] + a * Math.cos(t) - b * Math.sin(t); y = turn[2] + a * Math.sin(t) + b * Math.cos(t); } at.push([x, y, j++ / n * .1, u.h / 1.2 * spread]); lit = Math.max(lit, u.cue + k * u.step + COOL); });
    return { at, runs, lit };
  }
  function make(n) {
    const p = PAGES[n - 1], ink = p.ink || 'light', lut = LUT[ink], s = el('section', 'pg ' + ink, root), q = book[n] = { n, p, s, lut, runs: [], say: null, who: null, mark: null, shown: false }, o = p.say; if (G) s.style.display = 'none'; else s.dataset.n = n;
    if (p.tag) { const t = p.tag, z = t.size || 20; q.tag = el('div', 'who', s); t.text.forEach((c, i) => { const u = line(q, q.tag, c, { x: t.x, y: t.y - (t.text.length - 1 - i) * z * 1.35, align: t.align, font: S500(z), size: z, lut: lut.quiet }); u.cue = (t.at || 1.5) + i * .25; u.step = .02; }); }   // (what the large picture is, where the picture alone does not say it)
    if (!o || !o.lines) return q;
    const b = q.say = el('div', 'say', s), size = o.size || 56, gap = o.gap || size * 1.25, runs = o.lines.map((t, i) => { const u = line(q, b, t, { x: o.x, y: o.y + i * gap, align: o.align, font: H(size), size, lut: lut.say }); u.cue = (o.at || [.45, .95])[i]; u.step = Math.min(.07, .6 / t.length); return u; }), last = runs[runs.length - 1]; if (o.turn) { b.style.transformOrigin = `${o.x}px ${o.y}px`; b.style.transform = `rotate(${o.turn}deg)`; }
    if (o.who) { const c = q.who = el('div', 'who', s), [x, y] = o.whoAt || [o.align === 'right' ? o.x - 2 : o.align === 'center' ? o.x : o.x + 3, last.y + size * .5 + 27], u = line(q, c, o.who, { x, y, align: o.align, font: S500(WHO), size: WHO, lut: lut.quiet }); u.cue = last.cue + last.step * last.c.length + .15; u.step = .02; if (o.turn) { c.style.transformOrigin = b.style.transformOrigin; c.style.rotate = `${o.turn}deg`; } }
    q.mark = marks(q, runs, .28, o.turn && [o.turn, o.x, o.y]); return q;
  }
  const of = n => book[n] || (PAGES[n - 1] ? make(n) : null), start = (u, i) => u.cue + i * u.step;
  function paint(q, r) {
    for (const u of q.runs) { const n = u.c.length; if (!n) continue; const a = start(u, 0), z = start(u, n - 1), first = Math.min(a, z), end = (r - Math.max(a, z)) / COOL; if (end >= 1 ? u.was === STEPS : r < first && u.was === -1) continue;
      for (let i = 0; i < n; i++) { const k = clamp(Math.floor((r - start(u, i)) / COOL * STEPS), -1, STEPS), e = u.c[i]; if (e.k !== k) { e.k = k; e.style.color = k < 0 ? '' : u.lut[k]; } } u.was = end >= 1 ? STEPS : r < first ? -1 : 0; }
  }
  const put = (o, e, op, y = 0) => { const k = op.toFixed(3) + '/' + y.toFixed(1); if (o.was === k) return; o.was = k; e.style.opacity = op; e.style.transform = y ? `translateY(${y.toFixed(1)}px)` : 'none'; };
  /** the letters turn into embers one after the other */
  function burn(q, away) { q.burnt = true; let j = 0; for (const u of q.mark.runs) for (const i of u.c) { const s = .1 + j++ / q.mark.at.length * .1; i.style.opacity = 1 - smooth(span(away, s, s + .1)); if (away > s - .07) i.style.color = '#ffe9b8'; } }
  const mend = q => { q.burnt = false; for (const u of q.mark.runs) { for (const i of u.c) { i.style.opacity = ''; i.k = undefined; } u.was = -2; } };
  const tools = { WHO, line, marks, wide, el, put, LUT, H, S500, row: G ? G.row : () => { } };
  /** away: seconds since it began to leave, below 0: it does not */
  function show(n, r, S, away) {
    const q = of(n); if (!q) return; if (!q.shown) { q.shown = true; q.s.style.display = 'block'; } if (q.dim) { q.dim = false; q.s.style.opacity = 1; } const m = MODS[n], K = W.K, fly = away >= 0 && S.dir > 0 && q.mark && (S.t0 >= REST || r - away > q.mark.lit), u = away < 0 || fly ? 0 : smooth(span(away, 0, .17));
    if (m && m.text) { K.n = n; K.r = r; K.dom = q.s; K.q = q; K.words = tools; K.gone = away < 0 ? 1 : 1 - smooth(span(away, 0, .17));   /* (what does not become embers fades: a page's own small line) */
      m.text(K, S, 1 - u, away); } if (q.burnt && !fly) mend(q); paint(q, r); if (fly && q.mark.runs) burn(q, away);
    if (q.tag) put(q.tag, q.tag, away < 0 ? 1 : 1 - smooth(span(away, 0, .17)));
    if (q.say) { q.say.style.opacity = 1 - u; if (q.who) put(q.who, q.who, away < 0 ? 1 : 1 - smooth(span(away, 0, .17))); }
  }
  const hide = q => { if (q.shown) { q.shown = false; q.s.style.display = 'none'; } };

  /* ---------- the clock: hundredths of the last second of the year; and the month, which turns with it ---------- */
  const part = k => G ? el('div', '', root) : document.getElementById(k), clock = part('clock'), foot = part('foot'), moon = part('month'), wheels = [], BASE = [3, 4, 6, 10, 6, 10, 10, 10], strip = b => { const w = el('b', '', clock), s = el('u', '', w); s.textContent = [...(b === 4 ? '01230123456789' : '0123456789'.slice(0, b) + 0)].join('\n'); wheels.push({ s, was: NaN }); }; [...'hh:mm:ss.cc'].forEach(c => { if (/[a-z]/.test(c)) strip(BASE[wheels.length]); else el('em', '', clock).textContent = c; }); // (the hour goes from 23 over 0 into the morning)
  const months = el('u', '', moon), kids = [...clock.children], day = el('span', 'day'), place = el('span', 'place', clock), cents = kids.slice(-3), seconds = kids.slice(-6, -3); months.textContent = [...PAGES.map((p, i) => (WORDS[i + 1] || {}).month || ' '), WORDS[13].next].join('\n'); day.textContent = '2027.01.01'; place.textContent = WORDS[13].place; clock.prepend(day);
  if (G) {   // the same places as in style.css
    const b7 = '700 21px Sans', o = { font: b7, top: 34, lh: 31.5, align: .5, still: false }; let x = 1236 - 6.02 * 21; const D = .01 * 21, wd = c => (c === '.' ? .283 : .655) * 21 + D; let dx = x - .55 * 21 - [...day.textContent].reduce((s, c) => s + wd(c), 0); for (const c of day.textContent) { const e = el('i', '', day); e.textContent = c; G.letter(e, { ...o, x: dx + (wd(c) - D) / 2 }); dx += wd(c); } G.letter(place, { ...o, x: 1236 - 1.01 * 21, align: 1 });
    let i = 0; for (const e of kids) { const w = e.kids.length ? .64 * 21 : .3 * 21; if (e.kids.length) { const s = e.kids[0]; G.strip(s, { ...o, x: x + w / 2, lines: s.textContent.split('\n') }); i++; } else G.letter(e, { ...o, x: x + w / 2 }); x += w; }
    G.strip(months, { font: H(32), lines: months.textContent.split('\n'), x: 56, top: 28, lh: 48 }); const next = el('span', '', foot); next.textContent = WORDS[1].next; G.letter(next, { font: S500(18), x: 56, top: 668.8, lh: 25.2, still: false });
    document.documentElement.classList.add('drawn'); const s = document.getElementById('stage'); s.setAttribute('role', 'img'); s.setAttribute('aria-label', PAGES.map((p, i) => W.mine(i + 1) && WORDS[i + 1].say ? WORDS[i + 1].say.join(' ') : '').filter(Boolean).pop() || '');
  }
  const secs = n => PAGES[n - 1].clock ?? Math.floor((n - 1) / 12 * 100 + 1e-6);
  function time(v) { // v in hundredths since 23:59:59.00
    const c = ((v + 8639900) % 8640000 + 8640000) % 8640000, h = Math.floor(c / 36e4 + 1e-9), next = clamp(c % 36e4 - 36e4 + 1);
    [36e5, 36e4, 6e4, 6e3, 1e3, 100, 10, 1].forEach((u, i) => { let x; if (i < 2) x = i ? (h === 23 ? 3 : h < 10 ? 4 + h : h % 10) + next : (h / 10 | 0) + (h === 23 ? next : 0); else { const q = c / u, low = u > 1 ? c % u : 0; x = Math.floor(q + 1e-7) % BASE[i] + Math.max(0, u === 1 ? q - Math.floor(q + 1e-7) : clamp(low - u + 1)); } const w = wheels[i], k = x.toFixed(2); if (w.was !== k) { w.was = k; w.s.style.transform = `translateY(${(-x * 1.5).toFixed(3)}em)`; } });
  }
  let cv = '', shade = '', fresh = '', month = '';
  return {
    of, book, mark: n => { const q = of(n); return q && q.mark && q.mark.at.length ? q.mark : null; },
    /** the words of a page are laid out and painted once before they are needed */
    ahead(n, S) {
      if (!G) { const q = of(n); if (q && !q.shown) { q.shown = true; q.dim = 2; q.s.style.opacity = .001; q.s.style.display = 'block'; } return; }
      for (const k of [n - 1, n]) { const q = k > 0 && of(k); if (q && !q.shown) { show(k, REST, S, -1); hide(q); } } G.learn(W.gl.canvas.width / 1280);   // (every letter is written on the sheet)
    },
    draw(S) {
      const n = S.scene, m = S.from, L = W.L(S), r = W.rel(S), away = m && S.t < .45 ? S.t : -1; if (away >= 0) show(m, W.relFrom(S), S, away);
      for (const k in book) if (+k !== n && !(away >= 0 && +k === m) && book[k].dim !== 2) hide(book[k]); show(n, r, S, -1);
      const own = MODS[n] && MODS[n].clock, u = m ? smooth(span(S.t, .1, Math.max(.8, L))) : 1, v1 = own ? own(W.K, S, r) : secs(n), was = m && MODS[m] && MODS[m].clock, v0 = m ? (was ? was(W.K, S, W.relFrom(S)) : secs(m)) : v1, v = u < 1 || own ? v0 + (v1 - v0) * u : v1; time(v);
      // after midnight: the date, and no hundredths any more; in the morning also no seconds, but where this is
      const f0 = +clamp(v - 99).toFixed(3), f1 = +(MODS[n] && MODS[n].dawn ? MODS[n].dawn(r) : m && MODS[m].dawn ? MODS[m].dawn(W.relFrom(S)) * (1 - smooth(span(S.t, 0, .3))) : 0).toFixed(3), f = f0 + '/' + f1; if (f !== fresh) { fresh = f; day.style.opacity = f0; for (const e of cents) e.style.opacity = 1 - f0; for (const e of seconds) e.style.opacity = 1 - f1; place.style.opacity = f1; clock.style.transform = f0 ? `translateX(${(33.2 * f0 - 12 * f1).toFixed(1)}px)` : 'none'; }
      const on = (k, x) => MODS[k] && MODS[k].month ? MODS[k].month(x) : 0, mo = (m ? mix(m + on(m, W.relFrom(S)), n + on(n, r), u) : n + on(n, r)) - 1, mx = k => PAGES[k - 1].monthX || 0, mk = mo.toFixed(2); if (mk !== month) { month = mk; months.style.transform = `translateY(${(-mo * 1.5).toFixed(3)}em)`; moon.style.transform = `translateX(${(m ? mix(mx(m), mx(n), u) : mx(n)).toFixed(1)}px)`; }
      const ink = k => COLD[PAGES[k - 1].ink || 'light'], c0 = smooth(span(S.t, 0, .3)), c1 = smooth(span(r, -.6, -.2)), mixed = ink(n).map((v, i) => m ? mix(mix(ink(m)[i], COLD.light[i], c0), v, c1) : v), wakes = S.intro ? smooth(span(S.t, 1.1, 2)) : 1, away_ = MODS[n] && MODS[n].off ? MODS[n].off(r) : [0, 0], key = mixed.map(v => v.toFixed(2)).join() + wakes.toFixed(2) + away_.map(v => v.toFixed(2)); if (key !== shade) { shade = key; for (const e of [clock, moon, foot]) { e.style.color = `rgb(${mixed.slice(0, 3).map(Math.round).join()})`; e.style.opacity = mixed[3] * wakes * (1 - (e === clock ? away_[0] : e === moon ? away_[1] : 0)); } }
      const g = Math.round(20 * (n === 1 ? smooth(span(r, 1.4, 2)) : m === 1 ? 1 - smooth(span(S.t, 0, .3)) : 0)) / 20; if (cv !== g) { cv = g; foot.firstElementChild.style.opacity = g; }
      if (G) G.put(W.gl.canvas.width / 1280, !S.active || r > 2.5 && !S.still);
    },
    /** lines that lie over each other or outside the picture; and the place of the scenes keeps clear of month, clock, words and lantern */
    check() {
      const out = [], hit = (a, b, x = 3, y = 5) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > x && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > y;
      for (let n = 1; n <= PAGES.length; n++) {
        const q = of(n), p = PAGES[n - 1], b = q.runs.filter(u => u.c.length).map(u => [u.x, u.y - u.h / 2, u.x + u.w, u.y + u.h / 2, u.text]), mx = 56 + (p.monthX || 0), m = (WORDS[n] || {}).month, fixed = [...(m ? [[mx, 32, mx + wide(m, H(32)), 72, m]] : []), [1104, 34, 1240, 68, 'the clock']];
        b.forEach((x, i) => { if (x[0] < 36 || x[1] < 24 || x[2] > 1250 || x[3] > 706) out.push(`${n}: outside: ${x[4]}`); if (n < 13 && !p.say?.own) for (const y of [...b.slice(i + 1), ...fixed]) if (hit(x, y)) out.push(`${n}: "${x[4]}" over "${y[4]}"`); });
        if (p.play) { const [x, y, w, h] = p.play.box, B = [x - w * .47, y - h * .47, x + w * .47, y + h * .47], f = p.flame; for (const c of [...fixed, ...(n < 13 ? b : [])]) if (hit(B, c, 0, 0)) out.push(`${n}: the scenes lie over "${c[4]}"`); if (n !== 9 && hit(B, [f[0] - 18, f[1] - 40, f[0] + 18, f[1] + 60])) out.push(`${n}: the scenes lie over the lantern`); }
      } return out;
    }
  };
}
