/* host.js : the web version in several files (deck.mjs hosted). The page itself carries only the program; pictures, films and sounds come after it, in bundles that lie beside it.
 *
 * A bundle is a text file: eight letters of its sum, a line end, and then base64 of what is in it, one behind the other. window.__bundles tells what that is: [{ f, h, n, l: [[id, bytes], ...] }], n = letters of the file; a piece
 * that lies in two bundles stands in both of them: [id, bytes, from which byte on, bytes of the whole]. It is put together while it is on its way: no long text ever lies in the memory of a telephone, and a piece can be used as soon
 * as its last letter is there.
 *
 *   window.__sent(id)     a promise of the bytes of a piece (kit/film.js asks here instead of looking for an element of the page)
 *   __host.all            kept when everything is there          __host.part()   0..1, how much has come
 *   __host.on = f         f(part) with every step                __host.lost = f(again)   a bundle does not come, also not when it is asked for again: again() begins anew
 */
(function () {
  var L = window.__bundles, V = new Int16Array(256).fill(-1), A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/', i, total = 0, had = L.map(function () { return 0; }), top = 0, keep = {}, piece = {}, made = {}, ended = 0, whole, H = window.__host = { on: null, lost: null };
  for (i = 0; i < 64; i++) V[A.charCodeAt(i)] = i;
  L.forEach(function (b) { total += b.n; b.l.forEach(function (x) { if (!piece[x[0]]) piece[x[0]] = new Promise(function (r) { keep[x[0]] = r; }); }); });
  H.all = new Promise(function (r) { whole = r; }); window.__sent = function (id) { return piece[id] || Promise.reject(new Error('no such material: ' + id)); };
  H.part = function () { return top; };
  var say = function () { var s = 0; for (i = 0; i < had.length; i++) s += had[i]; top = Math.max(top, Math.min(1, s / total)); if (H.on) H.on(top); };   // (what has to come twice does not turn it back)
  var nap = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  /** where a part of a piece belongs. When the last part of it is in its place, it is handed over; the stills of the pages go to the boot script, they are pictures for an <img> */
  var place = function (x) { var all = x[3] || x[1], m = made[x[0]] = made[x[0]] || { a: new Uint8Array(all), left: all }; return m.a.subarray(x[2] || 0, (x[2] || 0) + x[1]); };
  var give = function (x) { var id = x[0], m = made[id]; if (x.in) return; x.in = true; if (m.left -= x[1]) return; keep[id](m.a); if (/^still-/.test(id)) (window.__stills = window.__stills || {})[id.slice(6)] = URL.createObjectURL(new Blob([m.a], { type: 'image/jpeg' })); };
  /** four letters are three bytes: most of it goes this way. Says how many letters it was */
  var quick = function (d, i, end, a, o) { var k = i, v; for (; k < end; k += 4, o += 3) { v = V[d[k]] << 18 | V[d[k + 1]] << 12 | V[d[k + 2]] << 6 | V[d[k + 3]]; if (v < 0) break; a[o] = v >> 16; a[o + 1] = v >> 8; a[o + 2] = v; } return k - i; };
  /** one bundle. fresh: past everything a browser may have kept, the file may be the one of an older version */
  async function read(k, fresh) {
    var b = L[k], stop = new AbortController(), alive = 0, watch = 0, r; had[k] = 0;
    // nothing at all for a long while: the line is dead, although nobody says so
    var life = function () { clearTimeout(watch); watch = setTimeout(function () { stop.abort(); }, 25000); };
    try {
      life(); r = await fetch(b.f, { cache: fresh ? 'reload' : 'default', signal: stop.signal }); if (!r.ok) throw new Error(b.f + ': ' + r.status);
      var from = r.body.getReader(), head = '', p = -1, o = 0, cur = null, a = 0, n = 0, x, v, d, i, m, z;
      var next = function () { if (cur) give(b.l[p]); p++; o = 0; cur = p < b.l.length ? place(b.l[p]) : null; };
      var put = function (y) { if (!cur) throw new Error(b.f + ': too long'); cur[o++] = y; if (o === cur.length) next(); };
      next();
      for (;;) {
        x = await from.read(); if (x.done) break; life(); d = x.value; i = 0; m = d.length; had[k] += m; alive += m;
        while (head.length < 9 && i < m) head += String.fromCharCode(d[i++]); if (head.length < 9) continue; if (head !== b.h + '\n') throw Object.assign(new Error(b.f + ': another version'), { old: true });
        while (i < m) {
          if (!n && cur) { z = Math.min(m - 3, i + Math.floor((cur.length - o) / 3) * 4); x = quick(d, i, z, cur, o); i += x; o += x / 4 * 3; if (o === cur.length) next(); if (i >= m) break; }
          v = V[d[i++]]; if (v < 0) continue; a = (a & 0xffff) << 6 | v; n += 6; if (n >= 8) { n -= 8; put(a >> n & 255); }
        }
        say();
      }
      if (cur || alive !== b.n) throw new Error(b.f + ': ' + alive + ' of ' + b.n + ' letters');
      ended++; say(); if (ended === L.length) { top = 1; whole(); if (H.on) H.on(1); }
    } finally { clearTimeout(watch); }
  }
  async function fetch_(k) {
    for (var q = 0, fresh = false; ; q++) try { return await read(k, fresh); } catch (e) { had[k] = 0; console.warn(String(e)); fresh = !!e.old || q > 1; if (q > 3) { q = -1; await new Promise(function (r) { late.push(r); if (H.lost) H.lost(again); }); } else await nap(e.old ? 200 : [400, 1200, 3000, 6000][q]); }
  }
  var late = [], again = function () { late.splice(0).forEach(function (r) { r(); }); };
  H.waits = function () { return late.length > 0; }; H.again = again;
  // the first bundle is the first page: it alone, then three at a time
  var line = L.map(function (_, k) { return k; }), work = async function () { while (line.length) await fetch_(line.shift()); }; work(); setTimeout(function () { work(); work(); }, 350);
})();
