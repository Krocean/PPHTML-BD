/* film.js : the pictures and films that sleep in the page, and a player that turns them into textures.
 *
 *   media.has(id)  media.info(id)            what the build knows about them: { n, fps, w, h, codec } of a film
 *   await media.bytes(id)                    the bytes; an element that is still on its way is waited for. It is read once and taken out of the page, its bytes stay (a Mac keeps the pages of all slides alive). Where the material
 *                                            lies in files beside the page (deck.mjs hosted), kit/host.js hands them over
 *   await picture(gl, id, {turn})            a WebP as a texture, handed over in strips: turn() gives the browser a break between two of them
 *   await films()                            'decoder' | 'video' | '' : how films can be played here. Every codec that the films of this page are made in is asked for (Mac pages: HEVC, the page for Windows: AV1, the others: H.264); a film
 *                                            whose codec is not known here is forgotten: media.has(id) says no from then on, and the page does what it does without it. For tests: ?film=video a <video> instead of the decoder,
 *                                            ?film=off none at all, ?film=h264 none but those in H.264, ?film=soft no decoder of the graphics card. ?latency=1: the decoder has to hand over every picture at once, ?latency=0: it may keep some to itself (see ASK)
 *   new Film(gl, id, {loop, route})          a film. at(k): the texture of picture k, or of the nearest one that is ready; it never waits. route(k): which picture of the file is the k-th to be shown (a loop: k % n);
 *                                            where it jumps there has to be a key picture
 *        await f.prime()                     opens it and has its first pictures lie ready as textures
 *        await f.exact(k)                    until picture k itself is there (for photographs)
 *        f.close()                           gives decoder, textures and bytes back
 *
 * A film is an MP4 with one track in H.264, HEVC or AV1, without B pictures, whose only key picture is the first (tools/media.py makes them so; the scenes of light have one at the beginning of every scene; kit/mp4.js takes it apart). The number k of a loop
 * just goes on counting: after the last picture comes the first, which is a key picture, so one decoder plays it without a seam. Every picture is made into a texture as soon as the decoder hands it over, and its VideoFrame is closed at once: a decoder
 * has only a few of them to give. If the decoder falls behind, the newest picture there is is shown and the ones in between are dropped; if it falls behind for good (more than half of forty pictures too late), every second picture is
 * shown, evenly, and only those are handed to the card (see judge). */
import { demux } from './mp4.js';
const nap = window.setTimeout.bind(window), WAYS = /[?&]film=(\w+)/.exec(location.search) || window.__try && window.__try.film && [0, window.__try.film];
/* ---------- the sleeping elements ---------- */
const INFO = window.__media || {};
/** fifteen bits in every letter (deck.mjs: dense). A page of PowerPoint for Mac may only have so many letters. The first two tell how many bytes it was */
function thick(t) {
  const v = i => { const c = t.charCodeAt(i); return c < 0xAC00 ? c - 0x3400 : c - 0x3C00; }, n = v(0) * 32768 + v(1), a = new Uint8Array(n), end = n - n % 15; let i = 2, o = 0;
  for (; o < end; o += 15, i += 8) { const p = v(i), q = v(i + 1), r = v(i + 2), s = v(i + 3), w = v(i + 4), x = v(i + 5), y = v(i + 6), z = v(i + 7);
    a[o] = p >> 7; a[o + 1] = p << 1 | q >> 14; a[o + 2] = q >> 6; a[o + 3] = q << 2 | r >> 13; a[o + 4] = r >> 5; a[o + 5] = r << 3 | s >> 12; a[o + 6] = s >> 4; a[o + 7] = s << 4 | w >> 11; a[o + 8] = w >> 3; a[o + 9] = w << 5 | x >> 10; a[o + 10] = x >> 2; a[o + 11] = x << 6 | y >> 9; a[o + 12] = y >> 1; a[o + 13] = y << 7 | z >> 8; a[o + 14] = z; }
  for (let have = 0, bits = 0; o < n;) { if (bits < 8) { have = (have & (1 << bits) - 1) << 15 | v(i++); bits += 15; } bits -= 8; a[o++] = have >> bits; } return a;
}
async function unpack(t) {
  if (t.charCodeAt(0) >= 0x3400) return thick(t);
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t);
  const n = t.length / 4 * 3 - (t.endsWith('==') ? 2 : t.endsWith('=') ? 1 : 0), a = new Uint8Array(n), P = 1 << 19; let o = 0;
  for (let i = 0; i < t.length; i += P) { const s = atob(t.slice(i, i + P)); for (let k = 0; k < s.length; k++) a[o++] = s.charCodeAt(k); if (i + P < t.length) await media.turn(); } return a;
}
const chan = 'MessageChannel' in window ? new MessageChannel() : null, line = []; if (chan) chan.port1.onmessage = () => { const f = line.shift(); if (f) f(); };
const pack = b => { if (b.toBase64) return b.toBase64(); let s = ''; for (let i = 0; i < b.length; i += 24576) s += btoa(String.fromCharCode(...b.subarray(i, i + 24576))); return s; };
export const media = {
  /** a break. Not by a timer: those of a hidden page go off once a second */
  turn: () => new Promise(r => { if (!chan) return nap(r, 0); line.push(r); chan.port2.postMessage(0); }),
  info: id => INFO[id], has: id => id in INFO,
  /** the names that begin with this */
  like: head => Object.keys(INFO).filter(k => k.startsWith(head)),
  async element(id) { for (let i = 0; i < 1500; i++) { const e = document.getElementById('m-' + id); if (e && (e.nextSibling || document.readyState !== 'loading')) return e; if (document.readyState === 'complete') break; await new Promise(r => nap(r, 20)); } throw new Error('no such material: ' + id); },
  bytes(id) { let p = kept.get(id); if (!p) { p = window.__sent ? window.__sent(id) : media.element(id).then(async e => { const b = await unpack(e.textContent); e.remove(); return b; }); kept.set(id, p); p.catch(() => kept.delete(id)); } return p; }
};
const kept = new Map(), cuts = new Map(), clock = () => performance.now();
/** only in the test build (kit/log.js): what happened to a piece of material */
const note = (...a) => { if (window.__note) window.__note(...a); };
/** a film as its pieces. They are made out of its bytes in place: once */
async function cut(id) { let c = cuts.get(id); if (!c) { const t0 = clock(), b = await media.bytes(id), t1 = clock(); c = demux(b); cuts.set(id, c); note('film', id, `read ${Math.round(t1 - t0)} cut ${Math.round(clock() - t1)} n${c.pics.length}`); } return c; }
/* ---------- plates ---------- */
/** Safari, and PowerPoint for Mac: every ImageBitmap and every 2D canvas lies in the process that draws for all pages. When that process ends while a page still holds one, WebKit tries for ever to make it anew, and the page never
 * comes back. So a picture goes there by way of an <img> and of a canvas that is gone again before anything else can happen, and then as plain bytes */
const APPLE = /Apple/.test(navigator.vendor) || (window.__wow || {}).mode === 'block';
async function pixels(raw) {
  const i = new Image(); await new Promise((r, no) => { i.onload = r; i.onerror = () => no(new Error('not a picture')); i.src = 'data:image/webp;base64,' + pack(raw); }); if (i.decode) await Promise.race([i.decode().catch(() => 0), new Promise(r => nap(r, 900))]);   // (taken apart elsewhere, as far as there is time)
  const w = i.naturalWidth, h = i.naturalHeight, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, w, h).data; c.width = c.height = 0; return { w, h, d };
}
export async function picture(gl, id, { turn = media.turn, strip = 240, read = 0, mips = false } = {}) {
  if (/-s$/.test(id)) strip = 9999;   // (the small ones in one piece: cutting them up takes longer)
  const t0 = clock(); let step = 'read', b = null; try {
    if (APPLE) {
      const raw = await media.bytes(id), t1 = clock(); step = 'unpack'; const { w, h, d } = await pixels(raw), t2 = clock(), tex = texture(gl), out = { tex, w, h, id }; step = 'hand over'; await turn(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, mips ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, gl.RGBA8, w, h);
      for (let y = 0; y < h; y += strip) { await turn(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, w, Math.min(strip, h - y), gl.RGBA, gl.UNSIGNED_BYTE, d, y * w * 4); } if (mips) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
      if (read) { const cw = read, ch = Math.round(read * h / w), m = new Uint8Array(cw * ch); for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { const x0 = Math.floor(x * w / cw), x1 = Math.max(x0 + 1, Math.floor((x + 1) * w / cw)), y0 = Math.floor(y * h / ch), y1 = Math.max(y0 + 1, Math.floor((y + 1) * h / ch)); let s = 0; for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) s += d[(j * w + i) * 4]; m[y * cw + x] = Math.round(s / (x1 - x0) / (y1 - y0)); } out.map = { w: cw, h: ch, d: m }; }
      note('pic', id, `${w}x${h} read ${Math.round(t1 - t0)} unpack ${Math.round(t2 - t1)} up ${Math.round(clock() - t2)}`, out); return out;
    }
    const raw = await media.bytes(id), t1 = clock(); step = 'unpack'; b = await createImageBitmap(new Blob([raw], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); const t2 = clock(), { width: w, height: h } = b, tex = texture(gl), out = { tex, w, h, id };
    step = 'hand over'; await turn(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, mips ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, gl.RGBA8, w, h);
    for (let y = 0; y < h; y += strip) { const k = Math.min(strip, h - y), s = k === h ? b : await createImageBitmap(b, 0, y, w, k); await turn(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, gl.RGBA, gl.UNSIGNED_BYTE, s); if (s !== b) s.close(); }
    if (mips) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
    if (read) { const c = document.createElement('canvas'); c.width = read; c.height = Math.round(read * h / w); const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(b, 0, 0, c.width, c.height); const d = g.getImageData(0, 0, c.width, c.height).data, [cw, ch] = [c.width, c.height]; c.width = c.height = 0; out.map = { w: cw, h: ch, d: Uint8Array.from({ length: d.length / 4 }, (_, i) => d[i * 4]) }; }
    note('pic', id, `${w}x${h} read ${Math.round(t1 - t0)} unpack ${Math.round(t2 - t1)} up ${Math.round(clock() - t2)}`, out); return out;
  } catch (e) { note('pic', id, `ERROR (${step}) ${e}`); throw e; } finally { if (b) b.close(); }   // (no picture stays open, whatever happens: see ink.js, the sheet)
}
export function texture(gl) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; }

/* ---------- films ---------- */
const FORCE = WAYS && WAYS[1], kind = id => { const c = INFO[id].codec; return !c || /^avc1/.test(c) ? 'avc1.640028' : c; }, asked = new Map(); let way = null;
/** has the decoder to hand over every picture at once? Without it one that is a program takes several at a time and is up to twice as fast (measured in Edge on Windows); it then keeps two or three to itself, and eight lie ready. The Mac was measured
 * with it, and those of telephones may keep more than we give them */
const ASK = /[?&]latency=(\d)/.exec(location.search), ONCE = ASK ? ASK[1] === '1' : APPLE || /Android|Mobile/.test(navigator.userAgent || ''), setting = (codec, w, h) => ({ codec, codedWidth: w, codedHeight: h, optimizeForLatency: ONCE, ...(FORCE === 'soft' ? { hardwareAcceleration: 'prefer-software' } : {}) });
/** how films of one codec can be played here */
function plays(codec) {
  let p = asked.get(codec); if (!p) asked.set(codec, p = (async () => { if (FORCE === 'off' || FORCE === 'h264' && !/^avc1/.test(codec)) return '';
    if (FORCE !== 'video' && window.VideoDecoder) try { if ((await VideoDecoder.isConfigSupported(setting(codec, 1600, 900))).supported) return 'decoder'; } catch { }
    return document.createElement('video').canPlayType(`video/mp4; codecs="${codec}"`) ? 'video' : ''; })().then(w => { note('film', codec, w || 'CANNOT BE PLAYED HERE'); return w; })); return p;
}
export function films() {
  return way = way || (async () => { const all = Object.keys(INFO).filter(k => INFO[k].fps), a = await Promise.all(all.map(k => plays(kind(k)))), best = ['decoder', 'video'].find(w => a.includes(w)) || '';
    if (best) all.forEach((k, i) => { if (!a[i]) { console.info('film ' + k + ': no ' + kind(k) + ' here'); delete INFO[k]; } }); return best; })();
}
/** PowerPoint for Mac (world.js sets Film.dark): nobody sees this page. It is put to sleep in the middle of anything, about three seconds after its birth. If that is just when it hands a picture of a film to the card, the card waits for a word from
 * the sleeper, for fifteen seconds, and is then taken away from it. So nothing goes there: what the decoder has given waits in its hand, and goes with the first picture that is drawn on the screen */
const dark = () => !!Film.dark && Film.dark();
let slow = { on: false, calm: 0, twice: false };   // has this computer been too slow for a film; how many films in a row it had time enough for every second picture; has it been too slow a second time
export class Film {
  /** ahead: how many pictures lie ready before they are needed */
  constructor(gl, id, { loop = false, ahead = 8, route = null } = {}) { const m = media.info(id); Object.assign(this, { gl, id, loop, ahead, route: route || (loop ? k => k % m.n : k => k), keys: [true], n: m.n, fps: m.fps, w: m.w, h: m.h, dur: m.n / m.fps, slots: [], held: [], waits: [], late: null, head: 0, fed: 0, dec: null, pics: null, dead: '', shown: -1, got: 0, was: 0, pair: -1, last: null, quick: !loop && m.fps > 40, half: false, stat: { up: 0, late: 0, ms: 0 } }); if (this.quick && slow.on && (slow.calm < 3 || slow.twice)) this.half = this.whole = true; }
  open() { return this.opening = this.opening || (async () => { if (window.__note) (window.__films = window.__films || []).push(this); try { const how = await films() && await plays(kind(this.id)); if (how === 'video') return this.element(); if (!how) throw new Error('no decoder'); const { codec, pics, keys } = await cut(this.id); if (this.closed) return; this.codec = codec; this.pics = pics; this.keys = keys; this.start(0); } catch (e) { this.fail(e); } })(); }
  fail(e) { if (!this.closed && !this.dead) { this.dead = String(e && e.message || e); console.warn('film ' + this.id + ': ' + this.dead); note('film', this.id, 'ERROR ' + this.dead); } this.waits.splice(0).forEach(w => w[1]()); }
  /** a decoder that begins with picture k (a key picture) */
  start(k) {
    this.drop(); const me = this.dec = new VideoDecoder({ output: f => { if (this.dec === me) this.take(f); else f.close(); }, error: e => { if (this.dec !== me) return; this.dec = null; if (this.tries = (this.tries || 0) + 1, this.tries < 3) this.start(this.key(this.head)); else this.fail(e); } });
    this.t0 = this.t0 || clock(); me.configure(setting(this.codec, this.w, this.h)); this.fed = k; this.feed();
  }
  drop() { const d = this.dec; this.dec = null; if (d && d.state !== 'closed') try { d.close(); } catch { } this.held.splice(0).forEach(f => f.close()); if (this.late) this.late.close(); this.late = null; }
  key(k) { while (k > 0 && !this.keys[this.route(k)]) k--; return Math.max(0, k); }
  feed() {
    const d = this.dec, end = this.head + this.ahead; if (!d || d.state !== 'configured') return;
    while (this.fed < end && (this.loop || this.fed < this.n)) { const i = this.route(this.fed); d.decode(new EncodedVideoChunk({ type: this.keys[i] ? 'key' : 'delta', timestamp: Math.round(this.fed * 1e6 / this.fps), data: this.pics[i] })); this.fed++; if (!this.loop && this.fed === this.n) d.flush().catch(() => 0); }
  }
  /** Is the decoder too slow for this film? Then a new picture comes with every second one only, always the newest there is, and what lies in between never goes to the card: that looks even, and the time is left to the decoder. The next films
   * begin like this, too. When three of them had time enough a film is tried in full once more: if that is too much again, it stays so */
  judge() { if (!this.quick || this.half || ++this.got % 40) return; const l = this.stat.late - this.was; this.was = this.stat.late; if (l > 20) { this.half = true; slow.twice = slow.on; slow.on = true; slow.calm = 0; } }
  take(f) { // a picture comes out of the decoder
    const k = Math.round(f.timestamp * this.fps / 1e6); f.k = k; if (!this.stat.first) this.stat.first = clock() - this.t0; const asked = this.waits.some(w => w[0] === k);
    if (k < this.head && !asked) { if (this.late) this.late.close(); this.late = f; this.stat.late++; this.judge(); return; } this.judge(); if (this.half && k & 1 && k < this.n - 1 && !asked) { f.close(); return; }
    this.held.push(f); if (dark() && this.waits.length) this.waits = this.waits.filter(w => w[0] !== k || w[1]()); this.give();
  }
  /** what the decoder gave becomes textures, as far as there are free ones; what is too late already is skipped */
  store(most = 99) { const h = this.held; while (h.length) { if (h.length > 1 && h[1].k <= this.head && !this.waits.some(w => w[0] === h[0].k)) { h.shift().close(); this.stat.late++; } else if (most-- > 0 && this.put(h[0])) h.shift(); else break; } }
  /** the same, if the card may be asked for something now (Film.wait: says whether not). What waits goes in with the next pictures, two at a time */
  give() { if (!dark() && (!Film.wait || !Film.wait())) this.store(); }
  /** into a texture that is not needed any more. The oldest one: the graphics card may still be busy with the last */
  put(f) {
    let s = null; if (this.slots.length <= this.ahead) this.slots.push(s = { tex: texture(this.gl), k: -1 }); else for (const x of this.slots) if ((x.k < 0 || x.k < this.shown) && (!s || x.k < s.k)) s = x;
    if (!s) return false; const { gl } = this, t = performance.now(); gl.bindTexture(gl.TEXTURE_2D, s.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, f); s.k = f.k; f.close(); this.stat.up++; this.stat.ms += performance.now() - t;
    if (this.waits.length) this.waits = this.waits.filter(w => w[0] !== s.k || w[1]()); return true;
  }
  best(k) { let b = null, a = null; for (const s of this.slots) if (s.k >= 0) { if (s.k <= k ? !b || s.k > b.k : false) b = s; if (!a || s.k < a.k) a = s; } return b || a; }
  /** the texture for picture k: { tex, k } or null as long as there is none. To be called with every picture */
  at(k) {
    if (Film.rest || dark()) return this.best(k); if (this.video) return this.videoAt(k); if (!this.pics || this.dead) return this.best(k); k = Math.max(0, this.loop ? k : Math.min(k, this.n - 1));
    if (k < this.head - 1 && !this.slots.some(s => s.k === k)) { this.slots.forEach(s => { s.k = -1; }); this.shown = -1; this.head = k; this.start(this.key(k)); } this.head = k; if (k >= this.fed && this.dec) this.fed = Math.max(this.fed, this.key(k));   // (what lies before a key picture is not needed after a pause)
    if (this.half && this.last && this.last.k >= 0 && k >> 1 === this.pair) { this.feed(); return this.last; } this.pair = k >> 1;
    let b = this.best(k); if (b) this.shown = Math.max(b.k, b.k > k ? -1 : b.k); this.store(2); b = this.best(k);
    if (this.late && (!b || b.k > k || b.k < this.late.k)) { const f = this.late; this.late = null; if (!this.put(f)) f.close(); b = this.best(k); } else if (this.late && b.k >= this.late.k) { this.late.close(); this.late = null; }
    if (b) this.shown = b.k; this.last = b; this.feed(); return b;
  }
  async prime(ms = 4000) { await this.open(); if (this.video || this.dead) return; const n = this.loop ? this.ahead : Math.min(this.ahead, this.n), t = performance.now(); let had = 0, since = t; this.feed();
    for (;;) { const c = this.slots.filter(s => s.k >= 0).length + (dark() ? this.held.length : 0), now = performance.now(); if (this.dead || this.closed || c >= Math.min(n, 4) || now - t >= ms) return; if (c > had) { had = c; since = now; } else if ((!ONCE || dark()) && had && now - since > 500) return;   // (a decoder that keeps more to itself: what is there is enough to begin with)
      await new Promise(r => { this.waits.push([3, r]); nap(r, 30); }); this.give(); } }
  async exact(k) { this.half = this.quick = false; await this.open(); if (this.dead || this.closed) return; if (this.video) return this.videoExact(k); k = this.loop ? k : Math.min(k, this.n - 1); if (this.slots.some(s => s.k === k)) { this.at(k); return; } const again = k < this.fed; this.head = k; if (again) { this.slots.forEach(s => { s.k = -1; }); this.shown = -1; this.start(this.key(k)); } const p = new Promise(r => { this.waits.push([k, r]); nap(r, 20000); }); this.slots.forEach(s => { if (s.k < k) s.k = -1; }); this.held = this.held.filter(f => f.k >= k || f.close()); this.store(); this.feed(); await p; this.at(k); }
  close() { if (this.quick && !this.closed && this.head > this.n * .7 && slow.on) { if (this.whole) slow.calm = this.stat.late > 8 ? 0 : slow.calm + 1; else if (!this.half) slow = { on: false, calm: 0, twice: false }; } this.closed = true; this.drop(); this.slots.forEach(s => this.gl.deleteTexture(s.tex)); this.slots = []; this.pics = null; if (this.video) { this.video.removeAttribute('src'); this.video.load(); this.video.remove(); this.video = null; } this.waits.splice(0).forEach(w => w[1]()); }

  /* ---------- the second way: a video element (PowerPoint for Mac lets it read a data: address, no other) ---------- */
  async element() {
    const v = this.video = document.createElement('video'); v.muted = v.playsInline = true; v.preload = 'auto'; v.loop = this.loop; v.style.cssText = 'position:fixed;left:0;top:0;width:2px;height:2px;opacity:.01;pointer-events:none'; document.body.appendChild(v); this.slots = [{ tex: texture(this.gl), k: -1 }];
    await new Promise(r => { v.addEventListener('loadeddata', r, { once: true }); v.addEventListener('error', () => { this.fail(v.error && v.error.message || 'video'); r(); }, { once: true }); nap(r, 6000); media.bytes(this.id).then(b => { v.src = 'data:video/mp4;base64,' + pack(b); }, e => this.fail(e)); }); note('film', this.id, 'video element, state ' + v.readyState + (v.error ? ' ERROR ' + v.error.message : '')); this.grab();
  }
  grab() { const { video: v, gl } = this, s = this.slots[0]; if (!v || v.readyState < 2) return s && s.k >= 0 ? s : null; const k = Math.min(this.n - 1, Math.floor(v.currentTime * this.fps + .01)); if (k !== s.k) { gl.bindTexture(gl.TEXTURE_2D, s.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, v); s.k = k; } return s; }
  videoAt(k) { const v = this.video, t = (this.route(k) + .5) / this.fps; if (k > 0 && k < this.n || this.loop) { if (v.paused) v.play().catch(() => 0); const d = t - v.currentTime; if (Math.abs(d) > .2 && Math.abs(d) < this.dur - .3 && !v.seeking) v.currentTime = t; else v.playbackRate = Math.abs(d) > .04 && Math.abs(d) < .3 ? 1 + d * 2 : 1; } else if (!v.paused) v.pause(); return this.grab(); }
  async videoExact(k) { const v = this.video; v.pause(); await new Promise(r => { v.addEventListener('seeked', r, { once: true }); nap(r, 3000); v.currentTime = (this.route(k) + .5) / this.fps; }); this.grab(); }
}

if (window.__note) window.__kit = { media, texture, pack, unpack, demux, cut, plays };
