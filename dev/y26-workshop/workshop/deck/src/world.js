/* world.js : the compositor. One canvas; one picture is: background (plate, loop or one picture of the film) -> leaning with its depth -> the living layers of the page -> beam on the rim and flame.
 *
 * Time of a page is told by r = seconds since the page has arrived (the film into it ends at r = 0; at rest r = tail(n)). So a page looks the same at r whichever way it was entered. */
import { media, picture, films, Film, texture } from 'kit/film.js';
import { clamp, mix, span, smooth, smoother, REST } from 'kit/stage.js';
import { tools } from './gl.js';
import { FIRST, createLantern, sceneAt, route, spinning, PROGRAMS, OUT } from './lantern.js';
import { EMBER } from './ember.js';
import { INK, createInk } from './ink.js';
export const LIVE = .9, LAMP = 2.6, TAIL = 3.4, TEXT = -.55, SWEEP = 2.5;   // the living turn; the light opens (an opening without a film); letters after the arrival; the beam starts (r); how long it needs for one round
const id = n => String(n).padStart(2, '0'), TAU = Math.PI * 2, back = u => u < .5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);

/** only: the page of a Mac slide. It makes the programs of its own and of the slide before it, one after the other, no others: every one holds up the slide that is on the screen meanwhile */
export function createWorld(canvas, PAGES, MODS, only = 0, was = null) {   // was: the world before this one, whose card has been taken away
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', ...(window.__try && window.__try.gl) }); if (!gl) throw new Error('no WebGL2');
  const hangs = n => /^(hang|noon)$/.test((page(n).play || {}).how || ''); for (const o of PAGES) if (o.play) spinning(o.n, o.play.how);   // the pages with a hanging lantern
  const mine = n => !only || n === only || n === only - 1, own_ = {}; for (const m of [{ programs: PROGRAMS }, ...MODS]) for (const k in m && m.programs) { if (own_[k]) throw new Error('two programs are called ' + k); own_[k] = m.programs[k]; }
  /** the programs that page n draws with */
  const INKED = (only > 0 || /[?&]ink=1/.test(location.search)) && !(window.__try || {}).dom, tools_ = n => { const m = MODS[n]; return [...(INKED ? ['letters'] : []), 'base', 'part', 'ring', 'fire', ...(page(n).play ? [...(hangs(n) ? ['hang'] : /^(bare|stand)$/.test(page(n).play.how) ? [] : [page(n).play.quad ? 'wall' : 'pool', 'beam']), ...(page(n).play.of || page(n).play.how === 'bare' ? ['cutout'] : page(n).play.how === 'stand' ? ['stand'] : [])] : []), ...(m && m.uses || []), ...(media.like('c' + id(n) + '-').length ? ['sheet'] : []), ...Object.keys(m && m.programs || {})]; };
  const T = tools(gl, INKED ? { ...own_, ...INK } : own_, !!only), H = createLantern(T), ink = !INKED ? null : was && was.ink ? was.ink.home(T) : createInk(T); if (was) for (const m of MODS) if (m && m.forget) m.forget();
  const QA = /[?&]qa=/.test(location.search), DIM = /[?&]ember=off/.test(location.search), plates = new Map(), films_ = new Map(), used = new Set(), K = Object.create(T); let how = '', turn = media.turn, tending = 0, chores = [], hoard = only > 1 && !was && (window.__try || {}).hoard !== 0, wish = '', ghost = null, haunted = false, r0 = 0, b0 = TEXT, f0 = null, spot = null, l0 = 0;
  for (const { play: o } of PAGES) if (o && o.of) for (const k in o.of) o.of[k] = { ...o, ...o.of[k] };   // (a scene that stands somewhere else than the others)
  const page = n => PAGES[n - 1], secs = k => { const m = media.info(k); return m ? m.n / m.fps : 0; }, loopOf = n => page(n).self ? 0 : secs('l' + id(n)), begins = n => (page(n).play || {}).from ?? FIRST,
    /** r of the page at rest: its great scene is there in its last pose (rest in ember.js). Without scenes a loop stands at its first picture then */
    tail = n => { const l = loopOf(n), e = page(n).play && EMBER[n], t = page(n).tail ?? TAIL; if (e && e.rest !== undefined) return begins(n) + e.rest; return l ? Math.ceil(t / l - .001) * l : t; };
  /** which way leads here: 'film', 'live' (a circle opens) or '' (no way: the page stands there) */
  const way = S => S.intro ? (how && media.has('t01') ? 'film' : 'lamp') : !S.from ? '' : S.scene === S.from + 1 && how && media.has('t' + id(S.scene)) && !(films_.get('t' + id(S.scene)) || {}).dead ? 'film' : 'live';
  const long = w => w === 'live' ? LIVE : 0, lengthOf = (a, b) => b === a + 1 && how && media.has('t' + id(b)) ? secs('t' + id(b)) : LIVE;
  /** the opening without a film: the light opens. A loop has to stand at its first picture when the page has arrived */
  const INTRO = () => how && media.has('t01') ? secs('t01') : how && loopOf(1) ? Math.ceil(LAMP / loopOf(1)) * loopOf(1) : LAMP;
  /** the length of the way into the page that is on */
  const L = S => { const w = way(S); return S.intro ? INTRO() : w === 'film' ? secs('t' + id(S.scene)) : long(w); };
  /** the picture of the film into the page */
  const pic = (S, f) => clamp(Math.round(S.t * f.fps), 0, f.n - 1);
  const rel = S => S.t >= REST ? S.t - REST + tail(S.scene) : S.t - L(S);
  /** when (r) beam and letters begin: in the opening earlier, as soon as the light is there */
  const begin = S => S.intro && way(S) !== 'film' ? Math.min(TEXT, LAMP + .3 - L(S)) : TEXT;
  /** how far on the page we come from is: it goes on while it leaves */
  const relFrom = S => (S.t0 >= REST ? tail(S.from) : r0) + S.t;
  /** the loop of a page: it runs since the arrival; on a page that stands there from the start it begins with its first picture. After so many rounds (page.turns) it comes softly to rest at its first picture: the film
   * into the next page begins with that one. On a Mac every loop does so after a while (but page 1 is left another way: go): the next slide is another page there, and has only that picture */
  const restful = (n, r) => { const l = loopOf(n), T = l && l * (page(n).turns || (only > 0 && !(MODS[n] && MODS[n].go) ? Math.max(1, Math.round(8 / l)) : 0)), u = T ? span(r, T - 1.2, T + 1.2) : 0; return u > 0 ? T - 1.2 * (1 - u) ** 2 : r; };
  const lapsOf = S => restful(S.scene, S.t >= REST ? S.t - REST : Math.max(0, rel(S))), lapsFrom = S => restful(S.from, (S.t0 === REST ? 0 : l0) + S.t);

  /* ---------- the stock: plates and films, at hand before they are needed ---------- */
  const plate = (n, small) => { const big = 'p' + id(n), k = !small && media.has(big) ? big : media.has(big + '-s') ? big + '-s' : big; let p = plates.get(k); if (!p) { p = { k, n, pic: null }; p.ready = media.has(k) ? picture(gl, k, { turn }).then(x => { if (p.gone) gl.deleteTexture(x.tex); else { p.pic = x; p.born = T.time; } }, e => console.warn(String(e))) : Promise.resolve(); plates.set(k, p); } return p; };
  /** a page of a Mac arrives with the small plate; the fine one is made when everything is there, and comes softly */
  const finer = n => { const b = only && plates.get('p' + id(n)), s = b && b.pic && T.time - b.born < 1 && plates.get('p' + id(n) + '-s'); return s && s.pic ? [s.pic.tex, smooth(T.time - b.born)] : null; };
  const depth = n => { const k = 'p' + id(n) + '-z'; let p = plates.get(k); if (!p) { p = { k, n, pic: null }; p.ready = media.has(k) ? picture(gl, k, { turn, strip: 720, read: 160 }).then(x => { if (p.gone) gl.deleteTexture(x.tex); else p.pic = x; }, e => console.warn(String(e))) : Promise.resolve(); plates.set(k, p); } return p; };
  const film = (k, o) => { let f = films_.get(k); if (!f && media.has(k) && how) films_.set(k, f = new Film(gl, k, o)); return f || null; };
  /** a small film of a page (cNN-name): over and over, or with a beginning that is played once (page.once: { name: so many pictures }) */
  const since = (c, r) => r - ((page(+c.slice(1, 3)).late || {})[c.slice(4)] || 0);   // (page.late: { name: so many seconds after the arrival it begins })
  const small = c => { const p = page(+c.slice(1, 3)), a = (p.once || {})[c.slice(4)] || 0, m = media.info(c).n; return film(c, { loop: true, ahead: 5, route: a ? k => k < m ? k : a + (k - a) % (m - a) : null }); };
  /** the shadow plays of a page (eNN) */
  const scenes = n => page(n).play && !DIM && media.has('e' + id(n)) ? film('e' + id(n), { loop: true, ahead: 6, route: route(n) }) : null;
  /** a page on a Mac has of the scenes of the page before it only the picture that is there at rest */
  const last = n => { const k = 'e' + id(n) + '-s'; return media.has(k) ? still(k, n) : null; };
  /** other pictures that a page has: pNN-name.webp, and the small ones on the lantern of page 13 */
  const still = (k, n) => { let p = plates.get(k); if (!p) { p = { k, n, pic: null }; p.ready = media.has(k) ? picture(gl, k, { turn, mips: k.endsWith('-f') }).then(x => { if (p.gone) gl.deleteTexture(x.tex); else p.pic = x; }, e => console.warn(String(e))) : Promise.resolve(); plates.set(k, p); } return p; };
  const seen = n => { const b = plates.get('p' + id(n)), s = plates.get('p' + id(n) + '-s'); return (b && b.pic) || (s && s.pic) || null; }, deep = n => { const z = plates.get('p' + id(n) + '-z'); return z && z.pic || null; };
  /** the picture of page n at rest, r seconds after its arrival: its loop, or the plate */
  function rest(n, r) { const k = 'l' + id(n), f = r >= 0 && loopOf(n) ? films_.get(k) : null; if (f) { const s = f.at(Math.round(r * f.fps)); if (s) return s.tex; } const p = seen(n); return p ? p.tex : null; }
  const large = S => S.res * 1280 > 1720;
  /** what a page needs, in the order in which it is made; far: also for the next page and the one before */
  function list(n, S, far) {
    const l = [], one = S.page > 0, reel = f => Object.assign(f, { reel: true }); l.push(() => plate(n, !(window.__try && window.__try.big) && (!large(S) || one && !far)).ready, () => depth(n).ready); if (loopOf(n)) l.push(reel(() => film('l' + id(n), { loop: true, ahead: 5 }) && films_.get('l' + id(n)).prime())); for (const c of media.like('c' + id(n) + '-')) l.push(reel(() => small(c) && films_.get(c).prime()));
    for (const k of (page(n).stills || []).filter(media.has)) l.push(() => still(k, n).ready); if (scenes(n)) l.push(reel(() => scenes(n) && scenes(n).prime()));
    if (far && !one) { if (n < S.total) { const f = 't' + id(n + 1); l.push(() => film(f) && films_.get(f).prime(), () => plate(n + 1, !large(S)).ready, () => depth(n + 1).ready); if (loopOf(n + 1)) l.push(() => film('l' + id(n + 1), { loop: true, ahead: 5 }) && films_.get('l' + id(n + 1)).prime()); l.push(() => scenes(n + 1) && scenes(n + 1).prime()); } if (n > 1) l.push(() => plate(n - 1, true).ready, () => depth(n - 1).ready); } return l;
  }
  /** let go of what neither this page nor its neighbours need */
  function clear(S) {
    const n = S.scene, keep = new Set([n - 1, n, n + 1, S.from, S.target || 0]), r = rel(S);
    for (const [k, p] of plates) if (!keep.has(p.n)) { p.gone = true; if (p.pic) gl.deleteTexture(p.pic.tex); plates.delete(k); }
    for (const [k, f] of films_) { const m = +k.slice(1, 3), stay = k === 'santa' ? true : k[0] === 't' ? m === n && (r < .5 || !seen(n)) || m === n + 1 && !S.page : k[0] === 'x' || page(m).self ? m === n : m === n || m === n + 1 && !S.page || m === S.from && r < .1; if (!stay && !(f.dead && m === n)) { f.close(); films_.delete(k); } }   // (one that could not be played stays: way() asks for it)
  }
  /** one thing after the other, while the page stands still */
  async function tend(S) { const me = ++tending, n = S.scene; wish = n + '/' + large(S); clear(S); for (const f of list(n, S, true)) { if (me !== tending || S.scene !== n) return; await f(); await S.pause(); } }

  /* ---------- toolbox for the pages ---------- */
  Object.assign(K, {
    mix, clamp, span, smooth, smoother, media, texture, /** is a film on the way? */ filmed: S => way(S) === 'film',
    /** a small loop of this page, laid over a part of the picture: K.film('fire', [x0, y0, x1, y1], { a, soft, light, half, r: seconds, z: how near it is (0..1), it leans with the picture then }) */
    film(name, b, o = {}) { const k = 'c' + id(K.n) + '-' + name, f = films_.get(k), s = f && f.at(Math.round(Math.max(0, o.r ?? since(k, K.r)) * f.fps)), l = T.lean, z = o.z === undefined ? 0 : o.z - .4; if (s) T.sheet(s.tex, [b[0] - l[0] * z, b[1] - l[1] * z, b[2] - l[0] * z, b[3] - l[1] * z], o); return !!s; },
    /** another film of this page (page 13): opens itself; k = picture. Returns its texture or null */
    reel(name, k) { const f = own(name); if (!f) return null; f.open(); const s = f.at(k); return s && s.tex; }, exact: (name, k) => { const f = own(name); return f ? f.exact(k) : Promise.resolve(); }, prime: name => { const f = own(name); return f ? f.prime() : Promise.resolve(); }, reelInfo: name => media.info(name),
    /** the film is over: its decoder and its textures are given back */
    done(name) { const f = films_.get(name); if (f) { f.close(); films_.delete(name); } },
    /** the whole picture out of textures of your own (page 13); q: what base() was given */
    cover(tex, q, o = {}) { T.base({ a: tex, ...q, ...o }); }, plate: n => { const p = seen(n || K.n); return p && p.tex; }, still: k => { const p = plates.get(k); return p && p.pic && p.pic.tex; }, deepOf: n => { const z = deep(n); return z && z.tex; }, guest,
    /** the scene of light that is on at r (now: K.r): { name, r: seconds since it began, left } */
    sceneAt: (r = K.r) => W.sceneAt(K.n, r),
    /** how near the picture is at a place, 0..1 */
    depthAt(x, y) { const m = K.deep && K.deep.map; return m ? m.d[clamp(Math.floor(y / 720 * m.h), 0, m.h - 1) * m.w + clamp(Math.floor(x / 1280 * m.w), 0, m.w - 1)] / 255 : 0; }
  });
  const own = k => film(k, k[0] === 'l' ? { loop: true, ahead: 7 } : { ahead: 8 });
  const angle = (r, b) => { const u = (r - b) / SWEEP, q = r - TEXT - SWEEP; return (u < 0 ? 0 : u < 1 ? TAU * back(u) : TAU) + (q > 0 ? q * q / (q + 1.5) * TAU / 60 : 0); }, begun = (r, b) => smooth(span(r, b - .15, b + .15));
  /** when (r) does the beam pass this angle (0..TAU from twelve o'clock)? */
  const passes = (a, b = TEXT) => { const u = clamp(a / TAU), v = u < .5 ? Math.sqrt(u / 2) : 1 - Math.sqrt((1 - u) / 2); return b + v * SWEEP; };
  const near = n => { const m = deep(n); if (!m) return -1; if (m.rim !== undefined) return m.rim; const c = page(n).circle, l = []; for (let i = 0; i < 48; i++) { const a = i / 48 * TAU, x = c[0] + Math.sin(a) * c[2], y = c[1] - Math.cos(a) * c[2]; if (x > 0 && x < 1280 && y > 0 && y < 720) l.push(m.map.d[Math.floor(y / 720 * m.map.h) * m.map.w + Math.floor(x / 1280 * m.map.w)] / 255); } l.sort((a, b) => a - b); return m.rim = l[l.length >> 1] ?? -1; };
  /** where the picture steps back behind the words: [box, how much] (below 0: it gets lighter, for dark letters) */
  const veils = (n, a) => { const p = page(n), k = (p.shade || 0) * a * (p.ink === 'dark' ? -1 : 1); if (!k) return [null, null]; const top = p.head && !p.inside ? p.head.y : 720; return (p.shadeAt || (p.groups || []).slice(0, p.inside ? 2 : 1).map(({ area: b }) => [b[0], Math.min(top, b[1]), b[2], b[3]])).concat(null, null).slice(0, 2).map(b => b && [[b[0] - 60, b[1] - 20, b[2] + 10, b[3] + 30], k]); };
  function scene(n, r) { const p = page(n), z = deep(n); K.n = n; K.r = r; K.C = p.circle; K.F = p.flame; K.quiet = p.quiet; K.deep = z; T.z = z ? z.tex : null; T.calm = p.quiet || [0, 0, 0, 0]; T.hush = p.quiet ? p.hush ?? .8 : 0; }

  /** beam, light where the pointer is, and embers that fall from it */
  function rim(n, r, a, S, b) {
    const p = page(n), c = p.circle; if (p.ring === false || !c || a <= 0) return; const h = angle(r, b), on = begun(r, b) * a * (p.ring?.from === undefined ? 1 : smooth(span(r, p.ring.from, p.ring.from + .3))), t = S.time, turning = 1 - smooth(span(r, b + SWEEP * .8, b + SWEEP + .5));
    const mx = (S.px + 1) * 640 - c[0], my = (S.py + 1) * 360 - c[1], d = Math.abs(Math.hypot(mx, my) - c[2]), touch = S.x > -900 ? Math.exp(-d * d / 22000) : 0;
    T.ring({ c, head: h % TAU, a: on * (p.ring?.a ?? 1), tail: mix(.55, 1.25, turning), all: .55 + .45 * smooth(span(r, b + .5, b + 2.5)), look: Math.atan2(mx, -my), glint: touch, depth: near(n), dot: .62, t });
    const LIFE = 2.2, trail = Array.from({ length: 24 }, (_, i) => { const q = r - i / 23 * LIFE * 1.35, w = angle(q, b); return [c[0] + Math.sin(w) * c[2], c[1] - Math.cos(w) * c[2], q > b ? 1 : 0]; });
    if (p.sparks !== false) T.parts({ kind: 'ember', n: 26 + 90 * turning, trail, life: LIFE, v: [6, 10], g: 34, spread: 20, size: [1.6, 4.4], z: .9, near: 1, streak: .06, color: [1, .74, .4], color2: [.95, .26, .06], a: on * .95, swirl: 5, turn: .9, seed: 7, rise: .04, fall: .35, hush: T.hush * .6 });
  }
  /** the golden words of the page that is left: are they alight? Then they fly into the lantern first */
  const golden = S => { const m = S.from && S.dir > 0 && S.t < 1.2 && W.marks ? W.marks(S.from, S.t0 >= REST ? TEXT : b0) : null; return m && (S.t0 >= REST || relFrom(S) - S.t > m.lit) ? m : null; };
  /** from the lantern of one page to that of the next, in one curve */
  const T0of = S => golden(S) ? .52 : .12;
  const flight = (S, l) => { const a = S.t0 < REST && f0 || page(S.from).flameOut || page(S.from).flame, b = page(S.scene).flame || a, T0 = T0of(S), u = smoother(span(S.t, T0, Math.max(T0 + .5, l * .94))), dx = b[0] - a[0], dy = b[1] - a[1]; return [a[0] + dx * u + Math.sin(u * Math.PI) * dy * .12, a[1] + dy * u - Math.sin(u * Math.PI) * (70 + Math.hypot(dx, dy) * .22)]; };
  function flame(S, r, l) {
    const P = page(S.scene), b = P.flame, g = golden(S), T0 = T0of(S), T1 = Math.max(T0 + .5, l * .94), gone = S.from && (page(S.from).flameOut || page(S.from).flame), a = S.from ? S.t0 < REST && f0 || gone : b, u = S.from ? smoother(span(S.t, T0, T1)) : 1, t = S.time; if (!a && !b || P.self && r >= 0 && u >= 1) return;
    const A = a || b, B = b || a, dx = B[0] - A[0], dy = B[1] - A[1], lift = -(70 + Math.hypot(dx, dy) * .22), at = u => [A[0] + dx * u + Math.sin(u * Math.PI) * dy * .12, A[1] + dy * u + Math.sin(u * Math.PI) * lift], swell = g ? smooth(span(S.t, .3, .5)) * (1 - smooth(span(S.t, .56, .95))) : 0;
    const [x, y] = at(u), q = at(Math.min(1, u + .01)), sA = A[2] || 5, sB = B[2] || 5, s = mix(sA, sB, u) * (1 + .9 * Math.sin(u * Math.PI) + 1.3 * swell), born = !S.intro ? 1 : way(S) === 'lamp' ? smooth(span(S.t, .1, .7)) : smooth(span(r, -.5, .1)), zi = .8, X = x - T.lean[0] * (zi - .4), Y = y - T.lean[1] * (zi - .4), fly = Math.sin(u * Math.PI); spot = [x, y, mix(sA, sB, u)];
    if (g) T.parts({ kind: 'ember', n: g.at.length * 9, at: g.at, to: [A[0], A[1]], t: S.t - .1, life: .4, size: [2, 5.4], z: .8, near: 1, streak: .02, color: [1, .84, .5], color2: [1, .45, .12], a: .95, seed: 33, rise: .06, fall: .97, hush: 0 });
    const on = born * (a ? 1 : u) * (b ? 1 : 1 - u) * (haunted ? smooth(span(S.t, 0, .15)) : 1); // (the picture that is kept has its flame already)
    T.fire({ x: X, y: Y, s, a: on, lean: clamp((x - q[0]) * .12, -1, 1) + .1 * Math.sin(t * 1.3), t, reach: 13 });
    if (fly > .01) T.parts({ kind: 'ember', n: 70, trail: Array.from({ length: 24 }, (_, i) => { const w = smoother(span(S.t - i / 23 * 1.35 * .9, T0, T1)), p = at(w); return [p[0], p[1], w > 0 && w < 1 ? 1 : 0]; }), life: .9, v: [0, 14], g: 30, spread: 16, size: [1.4, 3.6], z: 1, near: 1, streak: .05, color: [1, .8, .45], color2: [.9, .25, .05], a: Math.min(1, fly * 3), seed: 21, rise: .03, fall: .2, hush: 0 });
  }
  /** now and then a spark rises from the golden words of the page that is there */
  function smoulder(n, r, S) { const m = W.marks && W.marks(n, begin(S)); if (m && !m.cold && r > m.lit) T.parts({ kind: 'ember', n: 7, at: m.at.map(p => [p[0], p[1] - 4, 5, 3]), life: 2.6, v: [3, -13], spread: 5, swirl: 3, size: [1, 2.3], z: .8, near: 1, color: [1, .8, .42], color2: [1, .42, .1], a: .75 * smooth(span(r, m.lit, m.lit + 1)), seed: 41, rise: .15, fall: .4, hush: 0 }); }
  /** somebody has touched the circle: S.user.taps = [[x, y, when (S.time), page]] */
  const tapOf = n => { const m = MODS[n], c = page(n).circle; return m && m.tap ? { at: m.tapAt || [Math.round(c[0] + c[2] * .1), Math.round(c[1] - c[2] * .12)], sound: m.tapSound || '' } : null; };
  function taps(n, S) { const m = MODS[n]; if (m && m.tap) for (const t of S.user.taps || []) if (t[3] === n && S.time - t[2] < 6) m.tap(K, S, t[0], t[1], S.time - t[2]); }
  /** the scene of light of page n at r; a page may begin with them later than the others */
  const on = (n, r) => { const o = page(n).play; return o ? sceneAt(n, r - begins(n) + FIRST) : null; };
  /** the shadow play of page n at r: a pool of light out of the man's lantern, and in it the scene that is on. go: seconds since the page was left: the light goes out */
  function shadows(n, r, S, go = -1) {
    if (hangs(n)) return hanging(n, r, S, go); let o = page(n).play; const s = o && r > 0 && go < OUT && on(n, r); if (!s) return; o = o.of && o.of[s.name] || o; if (o.once && (s.lap || s.left < -.6)) return; const f = scenes(n), p = f ? null : last(n); if (!f && !(p && p.pic)) return;
    if (f) f.open(); const g = f ? f.at(s.k) : { tex: p.pic.tex }; if (!g) return; const c = o.once ? { at: 0, speed: 0, roll: 0, open: smooth(span(s.r, -.42, .05)) * smooth(span(s.left, -.42, -.02)) } : H.turn(s), b = o.box, l = T.lean, t = S.time, w = s.lap || s.i || o.once ? 9 : s.r;   // (w: seconds since the light has come)
    if (o.how === 'stand') return H.stand(g.tex, { ...o, box: [b[0] - l[0] * .3, b[1] - l[1] * .3, b[2], b[3]], up: H.rise(s) * (go < 0 ? 1 : 1 - smooth(span(go, 0, .2))) });   // (a pop-up card on the ground)
    if (o.quad) return H.wall(g.tex, { flame: page(n).flame, ...o, ...c, t, seed: n, deep: K.deepOf(n), lean: go < 0 ? l : l.map(v => v * (1 - smooth(span(go, 0, .07)))), cam: go >= 0 && MODS[n].cam ? MODS[n].cam(go) : null, open: c.open * (w < 0 ? smooth(span(w, -.62, -.08)) : 1) * (go < 0 ? 1 : 1 - smooth(span(go, .03, .24))), flare: w > 1 ? 0 : Math.exp(-Math.pow((w + .25) / .28, 2)) });   // (on a wall of the picture)
    H.draw(g.tex, { flame: page(n).flame, ...o, ...c, box: [b[0] - l[0] * ((o.z ?? .8) - .4), b[1] - l[1] * ((o.z ?? .8) - .4), b[2], b[3]], t, seed: n, open: c.open * (w < 0 ? smooth(span(w, -.62, -.08)) : 1) * (go < 0 ? 1 : 1 - smooth(span(go, 0, .2))), flare: w > 1 ? 0 : Math.exp(-Math.pow((w + .25) / .28, 2)), sway: [Math.sin(t * .83) * 1.6 + Math.sin(t * 1.9) * .5, Math.cos(t * .71) * .9] });
  }
  /** the lantern that hangs from above: it comes down on its cord, a spark from the man's lantern lights it, and the plays begin. go: seconds since the page was left: it goes up again */
  const cover = (n, r) => { const o = page(n).play; return hangs(n) && o.box[0] + o.box[2] / 2 > 1080 ? smooth(span(r - begins(n) + FIRST, .24, .40)) : 0; };   // (how far it hides the clock in the corner)
  function hanging(n, r, S, go) {
    const o = page(n).play, q = r - begins(n) + FIRST; if (q <= .15 || go >= OUT) return; const s = on(n, r), f = scenes(n), p = f ? null : last(n); if (!s || !f && !(p && p.pic)) return; if (f) f.open(); const g = f ? f.at(s.k) : { tex: p.pic.tex }, c = H.spin(s), b = o.box, t = S.time, F = page(n).flame;
    const L = b[1] + b[3] / 2 + 100, x = Math.max(0, q - .15), W = 9.6, Z = .70, w = W * Math.sqrt(1 - Z * Z), down = Math.exp(-Z * W * x) * (Math.cos(w * x) + Z * W / w * Math.sin(w * x)), up = go > 0 ? Math.pow(go / OUT, 2.1) * 1.05 : 0, z = (o.z ?? 1.08) - .4, l = T.lean, X = b[0] - l[0] * z, Y = b[1] - l[1] * z, lit = smooth(span(q, .84, .98)), idle = s.web || s.then && s.left < .1 ? .46 : 0;   // (idle: while the page itself plays, the candle burns low behind bare paper)
    H.hang(g ? g.tex : null, { ...o, box: [X, Y, b[2], b[3]], t, seed: n, yaw: c.yaw, open: Math.max(c.open, idle) * lit * (go < 0 ? 1 : 1 - smooth(span(go, .02, .20))), show: c.open * lit * (go < 0 ? 1 : 1 - smooth(span(go, .02, .20))), drop: L * (down + up), flare: Math.exp(-Math.pow((q - .97) / .13, 2)) });
    if (go >= 0 || !F || q > 1.5 || q < .3) return; const A = [F[0], F[1]], B = [X, Y + b[3] * .16], dx = B[0] - A[0], dy = B[1] - A[1], at = u => [A[0] + dx * u + dy * .10 * Math.sin(u * Math.PI), A[1] + dy * u - Math.sin(u * Math.PI) * 46], T0 = .36, T1 = .92, way = k => { const u = span(k, T0, T1); return u * u * (1.6 - .6 * u); }, P = at(way(q)), a = smooth(span(q, T0, T0 + .08)) * (1 - smooth(span(q, T1 - .03, T1 + .05)));   // the spark
    T.parts({ kind: 'ember', n: 60, trail: Array.from({ length: 24 }, (_, i) => { const k = q - i / 23 * .75, e = at(way(k)); return [e[0], e[1], k > T0 && k < T1 ? 1 : 0]; }), t: q + 7, life: .55, v: [0, 12], g: 40, spread: 15, size: [1.3, 3.4], z: 1, near: 1, streak: .05, color: [1, .84, .5], color2: [.95, .30, .06], a: .95, seed: 51, rise: .03, fall: .2, hush: 0 }); if (a > .01) T.fire({ x: P[0], y: P[1], s: 3.6, a, lean: clamp(-dx * .004, -1, 1), t, reach: 13 });
  }
  /** what a page has in front of all this */
  function front(n, r, a, S) { const m = MODS[n]; if (a > .002 && m && m.front) { scene(n, r); m.front(K, S, a); } }
  function layers(n, r, a, S) { if (a <= .002) return; scene(n, r); const m = MODS[n]; if (m && m.live) { gl.enable(gl.BLEND); m.live(K, S, a); } }

  /** how much of the loop of the page that is left has run, 0..1. On the Mac every page is a document of its own: there the page before writes it down, once a second (n / when it began / how long it is) */
  let noted = -9, lap = { of: 0, u: 0, known: false };
  function note(S, n, r) { const l = only > 0 && S.active && !S.still && r > 0 && loopOf(n); if (!l || S.time - noted < 1 && S.time >= noted) return; noted = S.time; try { localStorage.setItem('lap', [n, Math.round(Date.now() - r % l * 1000), l].join('/')); } catch { } }
  function lapse(S) {
    const m = S.from, l = loopOf(m), q = lapsFrom(S) - S.t; if (l) return { of: m, u: q >= 0 ? q % l / l : 0, known: true }; if (lap.of === m && S.t > .03) return lap; lap = { of: m, u: 0, known: false };
    if (only > 0 && S.active && !S.still) try { const [k, at, long] = (localStorage.getItem('lap') || '').split('/').map(Number), age = (Date.now() - at) / 1000; if (k === m && long > 0 && age >= 0 && age < 7200) lap = { of: m, u: age % long / long, known: true }; } catch { } return lap;
  }
  /** one picture */
  function draw(S) {
    if (chores.length && S.active && !S.still) chores.shift()();
    Film.rest = !!S.rehearse;   // (stage.js draws a turn ahead, unseen: the films wait at their first picture)
    const w = way(S), l = L(S), r = rel(S), n = S.scene, m = S.from, P = page(n), t = S.time, t24 = Math.floor(t * 24) % 97, own = MODS[n] && MODS[n].base; T.time = t; note(S, n, r); T.begin(canvas.width, canvas.height); if (haunted && (!m || S.t >= (w === 'live' ? l : .3))) haunted = false;
    if (!S.still && S.active && wish !== n + '/' + large(S) && (only > 1 ? r > 2.4 : r > .3 || S.intro && S.t > .5 || w === 'live' && r > 0)) tend(S);
    const lean = [S.px * 6 + Math.sin(t * .31) * 2.2, S.py * 4 + Math.cos(t * .23) * 1.5], out = (1 - smooth(span(S.t, 0, .3))) * (S.t0 >= REST ? 1 : smooth(span(r0, .1, 1.6))), into = S.intro ? smooth(span(S.t, 0, 1.6)) : smooth(span(r, .1, 1.6)), lo = haunted ? [0, 0, 0] : [lean[0] * out, lean[1] * out, 1], li = [lean[0] * into, lean[1] * into, 1];
    const q = { vignette: mix(haunted ? 0 : m ? page(m).vignette ?? .3 : P.vignette ?? .3, P.vignette ?? .3, smooth(span(S.t, 0, l || 1))), grain: P.grain ?? .03, seed: t24, veils: [...(m && !haunted ? veils(m, 1 - smooth(span(S.t, 0, .3))) : [null, null]), ...veils(n, w === 'lamp' ? smooth(span(S.t, LAMP * .5, LAMP)) : w ? smooth(span(r, -.7, .3)) : 1)] };
    const A = m && (w === 'live' || S.t < .4) ? { tex: haunted ? ghost : rest(m, lapsFrom(S)), z: haunted ? null : deep(m), p: lo } : null; scene(n, r); T.lean = li;
    if (!(own && MODS[n].base(K, S, q))) { // (a page may paint its whole picture itself: 13)
      const B = { tex: own ? MODS[n].first && MODS[n].first(K) || null : rest(n, w === 'lamp' && loopOf(n) ? S.t : lapsOf(S)), z: deep(n), p: li, n };
      if (w === 'film') reel(S, r, l, A, B, q); else if (w === 'live') wheel(S, l, A, B, q);
      else if (w === 'lamp') { const F = P.flame || [640, 600], u = smoother(span(S.t, .1, LAMP)); one(B, { lamp: u < 1 ? [F[0], F[1], 20 + 1500 * u, 120 + 700 * u] : [0, 0, 0, 0], ...q }); } else one(B, q);
    }
    // (the page that is left is laid down in the order in which it stood: its lantern lies under its rim and under what it has in front)
    const old = m && S.t < .25 && !haunted, fade = 1 - smooth(span(S.t, .04, .22)), was = m ? relFrom(S) : 0; if (m) T.lean = lo;
    if (old) { K.away = S.t; layers(m, was, fade, S); K.away = -1; }
    if (m) shadows(m, was - S.t, S, S.t);
    if (old) { K.away = S.t; scene(m, was); rim(m, was, 1 - smooth(span(S.t, 0, .18)), S, S.t0 >= REST ? TEXT : b0); front(m, was, fade, S); } K.away = -1;
    T.lean = li; const a = w === 'lamp' ? smooth(span(S.t, LAMP * .45, LAMP)) : w ? smooth(span(r, w === 'live' ? -.4 : -.5, .45)) : 1; layers(n, r, a, S); scene(n, r); shadows(n, r, S); taps(n, S); rim(n, r, 1, S, begin(S)); front(n, r, a, S); smoulder(n, r, S); if (m && S.dir > 0 && (S.t0 >= REST || r0 > 0) && w === 'film' && MODS[m] && MODS[m].go) { T.lean = lo; MODS[m].go(K, S, lapse(S).u, S.t); T.lean = li; } flame(S, r, l || 1); if (S.user.santa !== undefined) guest(S.time - S.user.santa);
  }
  const one = (B, q) => { const z = B.z && B.z.tex, f = B.n && finer(B.n); if (f) T.base({ a: f[0], za: z, pa: B.p, b: B.tex, zb: z, pb: B.p, w: f[1], ...q }); else T.base({ a: B.tex, za: z, pa: B.p, ...q }); };
  /** the film into a page. Its first pictures are mixed with what was on the screen, its last ones with what stays there (sharper, and leaning with the pointer). Into a loop it goes in five pictures: there everything runs on, and a picture that is held would be seen twice */
  function reel(S, r, l, A, B, q) {
    if (r >= .5 && B.tex) return one(B, q); const f = film('t' + id(S.scene)); f.open(); if (f.dead && A && B.tex) return wheel(S, l, A, B, q); const s = r < .5 || !B.tex ? f.at(pic(S, f)) : null; if (!s) return S.intro && r < 0 ? T.base({ a: T.none, ...q, vignette: 0, grain: 0, veils: [null, null] }) : one(A && r < 0 ? A : B, q);   // (before the first picture of the opening it is dark)
    const w = A && A.tex && !(only > 0 && MODS[S.from] && MODS[S.from].go && lapse(S).known && !loopOf(S.from)) ? 1 - smooth(span(S.t, 0, haunted ? .24 : loopOf(S.from) ? .2 : S.page ? .11 : 4 / f.fps)) : 0, e = !B.tex ? 0 : loopOf(S.scene) ? smooth(span(r, -2.5 / f.fps, 2.5 / f.fps)) : .4 * smooth(span(r, -6 / f.fps, 0)) + .6 * smooth(span(r, 0, .35));
    if (w > 0) T.base({ a: s.tex, b: A.tex, zb: A.z && A.z.tex, pb: A.p, w, ...q }); else T.base({ a: s.tex, b: B.tex, zb: B.z && B.z.tex, pb: B.p, w: e, ...q });
  }
  /** the living turn: forward the next picture opens inside a circle that grows out of the old one; back, the old picture closes into the circle of the page before */
  function wheel(S, l, A, B, q) {
    const e = smoother(span(S.t, 0, l)), c = page(S.from).circle || [640, 360, 200], d = page(S.scene).circle || [640, 360, 200], x = mix(c[0], d[0], e), y = mix(c[1], d[1], e), far = Math.hypot(Math.max(x, 1280 - x), Math.max(y, 720 - y)) + 40, u = S.dir > 0 ? e : 1 - e, R = Math.max(.01, far * Math.pow(u, 1.5));
    if (!A || !A.tex) return one(B, q); T.base({ a: A.tex, za: A.z && A.z.tex, pa: A.p, b: B.tex, zb: B.z && B.z.tex, pb: B.p, cut: [x, y, S.dir > 0 ? R : -R, 1.6], edge: Math.sin(Math.PI * clamp(e)), ...q });
  }
  /** the guest: a film whose right half is its mask, over any page. u: seconds since it came (S.user.santa = the clock at which the key was pressed) */
  function guest(u) { const f = media.has('santa') && u >= -.6 ? film('santa') : null; if (!f || u > f.dur + .1) return; f.open(); if (u < 0) return; const s = f.at(Math.round(u * f.fps)); if (s) T.sheet(s.tex, [0, 0, 1280, 720], { half: true, soft: 0 }); }

  /* ---------- what stage.js asks for ---------- */
  const W = {
    marks: null, gl, K, T, ink, mine, tapOf, films: films_, way, L, rel, relFrom, tail, passes, begin, begun0: S => S.t0 >= REST ? TEXT : b0, INTRO, page, seen,
    /** has the film into this page no picture yet? Then the way there does not begin (stage.js waits, not for long) */
    late(S) { const f = way(S) === 'film' && film('t' + id(S.scene)); return !!f && !f.dead && !f.closed && !f.best(0); },
    lengthOf: (a, b) => lengthOf(a, b) + tail(b), introOf: () => INTRO() + tail(1),
    async init(S) { S.gl = gl; Film.wait = S.holds; Film.dark = S.page ? () => document.visibilityState === 'hidden' : null; how = await films(); for (const n in MODS) if (MODS[n] && MODS[n].init && (!S.page || +n === S.page || +n === S.page - 1)) { scene(+n, 0); await MODS[n].init(K, S); } },
    resize(S) { const w = Math.max(2, Math.round(1280 * S.res)), h = Math.max(2, Math.round(720 * S.res)); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } if (ghost) { gl.deleteTexture(ghost); ghost = null; haunted = false; } },
    async warm(S, key, pause) {
      turn = pause; const mark = S.mark || (() => 0), m = /^(\d+)>(\d+)$/.exec(key), n = m ? +m[2] : key === 'intro' ? 1 : +key; let far = null, whole = false;
      /* A page of a Mac that has been called and is not ready yet: the slide before stands there until its film begins, so now only that counts. All that is missing is asked for at once, and what the film can do without at its beginning comes while it runs */
      const rush = () => only > 0 && !S.active && !S.hurt && document.visibilityState !== 'hidden' && !(window.__boot && window.__boot.state && window.__boot.state() === 'edit'), first = async f => { while (f && !whole && !(rush() && f.best(0))) { if (rush()) f.give(); await new Promise(r => setTimeout(r, 15)); } mark('the film alone'); };
      if (m) { const f = film('t' + id(n)); far = Promise.all([plate(n - 1, S.page > 0 || !large(S)).ready, depth(n - 1).ready, (last(n - 1) || {}).ready, ...(page(n - 1).stills || []).filter(media.has).map(k => still(k, n - 1).ready), f && (f.fed > 9 || f.head > 0 ? (films_.delete('t' + id(n)), f.close(), film('t' + id(n)).prime()) : f.prime())]); }
      if (S.page && key === 'intro') { const f = film('t' + id(n)); far = f && f.prime(); }   // (the opening: its film first. Its plate and its depth have five seconds)
      if (only && far) { const all = far.then(() => { whole = true; }); far = Promise.race([all, first(films_.get('t' + id(n)))]); }
      const two = m ? [n - 1, n] : [n], back = only > 0 && two.every(k => used.has(k));   // (back: it has drawn with all of it before. Then only the film is missing, and what sleep() has given away)
      if (back) { await far; mark('back'); return; }
      if (only || S.hurt) await build(new Set(two.flatMap(tools_)), pause, undefined, rush); else { for (const t0 = performance.now(); !T.ready() && performance.now() - t0 < 7000;) await pause(); mark('programs asked for'); T.open(); } mark('programs'); await far; mark('pictures and films');
      const n1 = await touch(S, only ? pause : null, m || !only && !S.hurt ? mine : k => k === n, () => !rush()); for (const k of two) used.add(k); await pause(); mark(n1 ? 'drawn with' : 'in a hurry'); if (!S.page) await W.more(S, n, pause);
    },
    /** after a loss of the card: what only the other pages draw with (S.busy: that takes time, the pictures are not too heavy) */
    async mend(S, pause, free) { const n = S.scene; S.busy = true; try { await build(new Set(T.names), pause, free); await touch(S, null, k => k !== n && mine(k), free, true, f => new Promise(r => chores.push(() => { f(); r(); }))); } finally { S.busy = false; } },   // (a thing at a time, right before a picture is drawn over it)
    /** the rest of what page n needs */
    async more(S, n, pause, free) {
      // A page of a Mac that nobody sees is put to sleep in the middle of anything, about three seconds after its birth. If that is just when it hands a picture of a film to the card, the card waits for a word from the sleeper, for fifteen seconds, and is then taken away
      // from it (seen once in 26 turns: page 9 came without its film). So films begin only on the screen: there is time, they are needed when the turn is over
      for (const f of list(n, S, false)) { if (free && !free()) return; if (f.reel && S.page > 1 && document.visibilityState === 'hidden') continue; await f(); await pause(); }
    },
    /** the moments (S.t) of the way into page n that a page of a Mac draws once while nobody sees it. Whatever the card has to make at the first use of something it makes then: with every kind of moment at least once */
    steps(n) { const l = lengthOf(n - 1, n), b = l + begins(n); return page(n).self ? [.06, .2, .5, l * .6, l - .15, l + .35, l + 1.4] : [.06, .2, .5, l * .6, l - .15, l + .35, b + .45, b + 1.5]; },
    /** page 1 of a Mac rests in the editing view, under its still: it makes everything the other pages draw with once, too. The system remembers it and hands it out quickly to them */
    async others(S, pause, free) {
      const had = T.names.filter(T.has).length; let n1 = 0; W.ahead = [0, 0]; for (const { n } of PAGES) if (n > 1) { if (!free()) return; try { await build(new Set(tools_(n)), pause, free); n1 += await touch(S, pause, k => k === n, free, true); } catch (e) { console.warn('page ' + n + ' ahead: ' + e); } }
      W.ahead = [T.names.filter(T.has).length - had, n1, T.names.filter(k => !T.has(k) || !T.done(k)).length, gl.getError()];   // (made, drawn with, left out, errors)
    },
    need(n, S) { S.target = n; if (n === S.scene + 1 && how && media.has('t' + id(n))) return null; return seen(n) ? null : Promise.all([plate(n, true).ready, depth(n).ready]); },
    /** the picture that is on the screen stays for a moment, if we leave in the middle of something */
    leave(S) { l0 = S.t >= REST ? S.t - REST : rel(S); r0 = rel(S); b0 = begin(S); f0 = spot; haunted = false; if (MODS[S.scene] && MODS[S.scene].base || S.t < REST && r0 < .05) keep(S); },
    async prepare(S) {
      if (S.reel) clear(S);
      const n = S.scene, m = S.from, r = rel(S), f = way(S) === 'film' ? film('t' + id(n)) : null, l = (k, q) => loopOf(k) && q >= 0 && how ? film('l' + id(k), { loop: true, ahead: 5 }).exact(Math.round(q * media.info('l' + id(k)).fps)) : 0; haunted = false;
      await Promise.all([plate(n, !large(S)).ready, depth(n).ready, m && plate(m, !large(S)).ready, m && depth(m).ready, ...[n, m].flatMap(k => k ? (page(k).stills || []).filter(media.has).map(x => still(x, k).ready) : [])]); if (f && r < .5) await f.exact(pic(S, f)); if (m && S.t < .3) await l(m, lapsFrom(S)); await l(n, S.intro && way(S) !== 'film' ? S.t : lapsOf(S));
      for (const c of media.like('c' + id(n) + '-')) if (how) await small(c).exact(Math.round(Math.max(0, since(c, r)) * media.info(c).fps)); if (MODS[n] && MODS[n].prepare) { scene(n, r); await MODS[n].prepare(K, S); } if (m && S.t < LIVE && MODS[m] && MODS[m].base) { const q = Object.assign(Object.create(S), { scene: m, from: 0, t: REST, intro: false }); scene(m, tail(m)); if (MODS[m].prepare) await MODS[m].prepare(K, q); keep(q); } const s = S.user.santa; if (s !== undefined && how && media.has('santa')) { const u = S.time - s, g = film('santa'); if (u >= 0 && u < g.dur) await g.exact(Math.round(u * g.fps)); } for (const [k, q] of [[n, r], ...(m && S.t < OUT ? [[m, relFrom(S) - S.t]] : [])]) { const f = k && how && q > 0 && scenes(k), c = f && on(k, q); if (c) await f.exact(c.k); } for (let i = 0; i < 400 && !T.ready(); i++) await media.turn();
    },
    /** another world has taken the place of this one */
    quit() { tending++; ghost = null; for (const p of plates.values()) p.gone = true; plates.clear(); for (const f of films_.values()) f.close(); films_.clear(); const x = gl.isContextLost() ? null : gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); },
    /** a page of a Mac has been left: its films are given back in the same moment, decoders, pictures and all. (All pages of the show live on the same card. The rest waits until the film into the next slide is over: sleep) */
    left() { tending++; wish = ''; for (const f of films_.values()) f.close(); films_.clear(); gl.flush(); },
    async sleep(pause = () => 0) {
      tending++; wish = ''; T.z = T.none; K.deep = null; haunted = false; if (hoard && gl.getError() === gl.OUT_OF_MEMORY) hoard = false;
      /* A page of a Mac keeps one picture on the card: the page before it as it is at rest, out of which it comes when it is called again (with its depth and what lies in it). That is the first thing to go: when there was no room, and for good when the card has been taken away once */
      const stay = hoard ? [...plates].filter(([, p]) => p.n === only - 1 && p.pic) : [];
      if (window.__stage) window.__stage.S.kept = stay.map(([k]) => k).join(' ');
      const l = [...plates.values()].filter(p => !stay.some(([, q]) => q === p)).map(p => { p.gone = true; return () => p.pic && gl.deleteTexture(p.pic.tex); }).concat([...films_.values()].map(f => () => f.close())); if (ghost) { const g = ghost; ghost = null; l.push(() => gl.deleteTexture(g)); }
      plates.clear(); for (const [k, p] of stay) plates.set(k, p); films_.clear(); for (const n in MODS) if (MODS[n] && MODS[n].end) MODS[n].end(K); for (const f of l) { f(); await pause(); }
    },
    /** too slow? (stage.js takes a smaller canvas then) */
    lighter: () => false, sceneAt: on, H,
    /** how long one should look at page n to see all of its scenes once (the film of the show) */
    stay: n => { const e = page(n).play && EMBER[n], seen = {}; for (const [name, at, len] of e ? e.cuts : []) seen[name] = seen[name] || at + len; return Math.max(8, begins(n) + .7 + Math.max(0, ...Object.values(seen))); }, begins,
    call(S) { T.need('sheet'); const f = film('santa'); if (f) f.prime().then(() => { S.user.santa = S.time + .02; }); }, draw,
    info: () => ({ how, ...(W.ahead ? { others: W.ahead } : {}), plates: [...plates.values()].filter(p => p.pic).map(p => p.k), films: [...films_].map(([k, f]) => `${k} ${f.head}/${f.fed} up ${f.stat.up} late ${f.stat.late}${f.dead ? ' DEAD ' + f.dead : ''}`) })
  };
  return W;
  /** programs, one after the other */
  async function build(names, pause, free = () => true, rush = () => false) {
    const all = [...names], ask = () => { for (const k of all) T.make(k); }; if (window.__try && window.__try.batch) { ask(); for (let i = 0; i < 400 && !all.every(T.done); i++) await pause(); }
    for (const k of all) if (free()) { if (rush()) ask(); if (!T.has(k)) { T.make(k); await pause(); } const t0 = performance.now(); while (!T.done(k) && performance.now() - t0 < 600) await pause(); T.need(k); await pause(); }   // (rush: somebody waits for this page. All that is missing is asked for at once: the card makes several at a time)
  }
  /** draws S and keeps the picture: the next page grows out of it. (The canvas has its first row below, the pictures have it above) */
  function keep(S) { const still = S.still; S.still = true; draw(S); S.still = still; if (!ghost) { ghost = texture(gl); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, canvas.width, canvas.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); } haunted = true; const w = canvas.width, h = canvas.height, f = gl.createFramebuffer(); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, f); gl.framebufferTexture2D(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, ghost, 0); gl.blitFramebuffer(0, 0, w, h, 0, h, w, 0, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(f); }
  /** every program draws one point: the card makes its final code for it now and not in the middle of a turn. pause: one after the other, with a break after each (the page of a Mac slide, while the turn to the slide before it runs) */
  async function touch(S, pause, mine_ = mine, free = () => true, only_own = false, run = f => f()) {
    const some = f => [() => { gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, 2, 2); f(); gl.disable(gl.SCISSOR_TEST); }], if_ = (k, f) => T.has(k) ? some(f) : [], jobs = [some(() => T.base({ a: T.none })), some(() => { for (const kind of ['dot', 'paper', 'leaf']) T.parts({ kind, n: 2, a: .01 }); }), some(() => T.ring({ c: [640, 360, 100], a: .01 })), some(() => T.fire({ x: 0, y: 720, s: 4, a: .01 })), if_('rays', () => T.rays({ x: 0, y: 0, a: .01 })), if_('glow', () => T.glow(0, 720, 10, [1, 1, 1], .01)), if_('sheet', () => T.sheet(T.none, [0, 600, 100, 720], { a: .01 })), if_('pane', () => T.pane(T.none, [[0, 600], [100, 600], [100, 720], [0, 720]], { on: .01 }))];
    for (const { n } of PAGES) { const o = mine_(n) && (media.has('e' + id(n)) || only || last(n)) && page(n).play; if (o) jobs.push(some(() => hangs(n) ? H.hang(T.none, { ...o, box: [120, 600, 90, 60], a: .01 }) : o.quad ? H.wall(T.none, { ...o, a: .01 }) : o.how === 'stand' ? H.stand(T.none, { ...o, a: .01 }) : H.draw(T.none, { ...o, box: [40, 700, 60, 40], flame: [0, 720], a: .01 }))); }
    for (const n in MODS) { const m = MODS[n], at = f => () => { scene(+n, 3); f(); }; if (m && m.programs && mine_(+n)) jobs.push([at(() => m.warm && m.warm(K))], m.live ? some(at(() => m.live(K, S, .01))) : [], m.front ? some(at(() => m.front(K, S, .01))) : []); }
    const l = jobs.slice(only_own ? 4 : 0).flat(), one = f => { T.time = 100; T.z = T.none; T.begin(canvas.width, canvas.height); f(); }; for (const f of l) { if (!free()) return 0; await run(() => one(f)); if (pause) await pause(); } return l.length;
  }
}
