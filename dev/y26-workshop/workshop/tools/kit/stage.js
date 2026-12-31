/* stage.js : the plumbing between slides. It draws nothing itself.
 *
 * A deck is ONE world with N scenes in ONE document. Three ways to run it (window.__boot, made by boot.js):
 *   web    index.html: the page turns the pages itself.
 *   one    PowerPoint for Windows: one page for the whole show. The slide is read from the height of the window, so a page turn loads nothing and starts no browser view.
 *   block  PowerPoint for Mac: every slide has a browser view of its own that hears nothing from the others. The page that comes in draws the picture of the page that goes out and then plays the turn itself.
 *
 * The contract: draw(s) is a function of s. s.t = seconds since this scene was entered, s.time = the shared clock, s.from = the scene we come from (0 = none), s.t0 = how long that one had been on,
 * s.dur = the length of the way in, letters included. At s.t = 0 the picture equals the one of s.from at rest; from s.t >= s.dur on it equals the one of s.scene at rest.
 *
 * What the deck may give:  init(S)  draw(S)  resize(S)
 *   (init is called again when the graphics card has been taken away: then everything on the card is made anew, on another canvas. It sets S.gl, and calls S.lost() when that context is lost)
 *   again(S, t)                 the page goes on t seconds after it was entered, although it was away: the S.t at which that is, or null: it stands there finished
 *   durOf(a, b), intro          seconds
 *   warm(S, key, turn)          a promise: everything the way "intro", "2>3" or the page "5" needs is there, textures and first pictures of the film too. Called again when a page comes back after a long rest
 *   need(n, S)                  null if the way from here to page n can begin now, or a promise to wait for
 *   leave(S)                    called just before the state changes, with the old state: the deck can keep the picture that is on the screen
 *   lighter(S)                  pictures come too late: is there something of the page's own that can be made lighter first? (true: done)
 *   more(S, pause)              a page of a Mac: what it needs besides, made after it could be shown already
 *   steps(n), others(S, ...)    a page of a Mac: which moments of the way into page n it draws once unseen; what page 1 makes for the other pages while it rests in the editing view
 *   prepare(S)                  a promise: the exact pictures of the films for this S are there (photographs only)
 *   mend(S, pause, free)        after a loss of the card (S.hurt while it is being made good: warm() then does only what the page on the screen needs): the rest, for the other pages
 *   left(S)                     a page of a Mac has been left: give back at once what costs others something (decoders)
 *   sleep(S, pause)             nobody sees the page for some time: give back what is large, one thing after the other
 *   wait(on, n)                 the web version only: a promise that is kept when the opening may begin (on: to be called if that takes a while); in the version for the net (deck.mjs hosted) whichever page n it begins with
 *   stay(S)                     PowerPoint for Windows with macros blocked: the S.t at which everything on this page has been seen once (then it may go to rest)
 *   quit(S)                     the same: give everything back, films, pictures, card and sound
 *   skip(S)                     "next" was pressed: true, if the page only goes on to its own next part (a long page may set S.t) */
export const W = 1280, H = 720;
export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const mix = (a, b, u) => a + (b - a) * u;
export const span = (t, a, b) => clamp((t - a) / (b - a || 1e-6));
export const smooth = u => { u = clamp(u); return u * u * (3 - 2 * u); };
export const smoother = u => { u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10); };
export const easeOut = (u, k = 3) => 1 - Math.pow(1 - clamp(u), k);
export const easeIn = (u, k = 3) => Math.pow(clamp(u), k);
export const easeInOut = (u, k = 3) => { u = clamp(u); return u < .5 ? .5 * Math.pow(2 * u, k) : 1 - .5 * Math.pow(2 - 2 * u, k); };
export const expoOut = u => { u = clamp(u); return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u); };
export const backOut = (u, s = 1.70158) => { u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1; };
export const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123; return x - Math.floor(x); };
/** seeded random generator (mulberry32) */
export const seeded = (a = 1) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** the moment in which a page at rest is photographed: S.t of a page that was not entered by a turn. Everything is over then */
export const REST = 1000;
const QA = /[?&]qa\b/.test(location.search);

export function createStage(o) {
  const BOOT = QA ? null : window.__boot || null, MODE = BOOT ? BOOT.mode : 'web', K = MODE === 'block' ? BOOT.page : 0, pinned = MODE !== 'web', OFFICE = !!(window.chrome && window.chrome.webview), MAC = K > 0 && !OFFICE, HOST = MODE === 'web' && !!window.__host;   // (HOST: the version for the net, kit/host.js)
  const qs = new URLSearchParams(location.search), tick = () => performance.now(), root = document.getElementById('stage'), introOf = () => typeof o.intro === 'function' ? o.intro() : o.intro ?? 6, durOf = (a, b) => o.durOf ? o.durOf(a, b) : 1.8;
  const S = {                                           // page: the slide of a Mac this page is for, 0: it plays all of them
    W, H, total: o.total, page: QA ? +qs.get('as') || 0 : K, scene: K || QA && +qs.get('as') || 1, from: 0, dir: 1, t: 0, t0: REST, dur: 0, p: 1, time: 100, dt: 0,
    intro: false, settled: true, still: false, active: false, user: JSON.parse(JSON.stringify(o.user || {})),
    x: 640, y: 360, down: false, px: 0, py: 0,          // pointer in stage px, and -1..1 smoothed (0,0 = centre)
    scale: 1, res: 1, host: MODE === 'one' ? 'powerpoint' : MODE === 'block' ? 'mac' : 'web', next: () => go(goal() + 1), prev: () => go(goal() - 1), go: n => go(n), touch: () => { touched = tick(); }
  };
  const stat = { n: 0, worst: 0, long: 0, init: 0, ready: 0, cost: [] };
  let last = 0, ready = false, target = 0, landing = 0, hold = 0, tx = 0, ty = 0, touched = 0, bad = 0, failed = null, asleep = false, bare = false, visit = 0, start = 0, rest = 0;
  const goal = () => target || S.scene, hidden = () => document.visibilityState === 'hidden';

  /* ---------- size and quality ---------- */
  const caps = +qs.get('res') || o.res || 2, STEPS = [2, 1.5, 1.25, 1, .8, .64], AIM = 11;   // ms a picture may take
  let level = 0, wide = 0, small = false, full = 2, shape = '', edge = 0, laid = ''; // full: as fine as this screen can show it; edge: where the slide begins in the view of a Mac, in CSS px
  /** how wide PowerPoint for Mac makes a block in the show: 960 z + 2 points, drawn z times as large, z cut after two digits (see boot.js). A page made ahead has no size of its own before it is called */
  const coming = () => { const z = Math.min(screen.width / 960, screen.height / 540); return z > 0 ? (960 * z + 2) / (Math.floor(z * 100 + 1e-6) / 100) : W; };
  /** gentle: only if something is another size than before (the call to the screen should cost nothing) */
  function measure(gentle) {
    let w = window.innerWidth, h = window.innerHeight; wide = w; if (K && w < 2 && hidden()) { w = coming(); h = w * H / W; } const was = small; small = false;
    // (a page of a Mac has nothing on its stage but the canvas: that gets its size and its place directly, and every point of it is one point of the screen)
    if (MAC) { const p = BOOT.place(); if (p.w >= 2) { S.scale = p.w / W; edge = p.x; const l = [p.x, p.w, p.w * H / W].map(v => v.toFixed(4) + 'px'); if (laid !== l.join()) { laid = l.join(); const q = root.style; q.left = q.top = l[0]; q.width = l[1]; q.height = l[2]; } } }
    else if (w >= 2 && h >= 2) { S.scale = pinned ? w / W : Math.min(w / W, h / H); const x = pinned ? 0 : (w - W * S.scale) / 2, y = pinned ? 0 : (h - H * S.scale) / 2; root.style.transformOrigin = '0 0'; root.style.transform = Math.abs(S.scale - 1) < 1e-4 && !x && !y ? 'none' : `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) scale(${S.scale.toFixed(5)})`; }
    // PowerPoint for Mac lays a block out small and enlarges it: there the size of the screen counts, not that of the page
    const d = (window.devicePixelRatio || 1) * (MODE === 'block' ? Math.max(S.scale, Math.min(screen.width / W, screen.height / H)) : S.scale);
    full = Math.min(Math.max(d, .5), caps); S.res = QA ? caps : Math.min(full, STEPS[level]); const now = S.scale.toFixed(3) + ' ' + S.res.toFixed(3); if (gentle && !was && now === shape) return; shape = now; if (o.resize) o.resize(S);
  }
  /** a page that has gone takes little room: PowerPoint for Mac keeps every page of the deck alive */
  /* PowerPoint for Windows with macros blocked keeps every page it has drawn until the file is closed: after ten slides that was more memory than there is. So a page whose slide has gone gives everything back, films, pictures, card and
   * sound; its finished still is what stays (boot.js: past). Whoever touches it gets it anew, as after a loss of the card */
  let buried = false; if (BOOT) BOOT.buried = () => buried; function bury() { if (!ready || fell || buried) return; buried = asleep = small = true; fell = tick(); stop(); if (o.quit) o.quit(S); stat.buried = Math.round(fell); }
  function shrink() { if (asleep || down()) return; asleep = small = true; const r = S.res; S.res = .1; o.resize(S); S.res = r; if (o.sleep) o.sleep(S, pause); }
  function softer() { const r = S.res; while (level < STEPS.length - 1 && STEPS[level] > r - .01) level++; if (STEPS[level] > r - .01) return false; measure(); return true; }
  let beat = 1 / 60, fN = 0, fT = 0, fP = 0, fWait = 40; // beat: seconds between two pictures of this screen
  function governor(dt) {                               // pictures too late for a while: draw WebGL at a lower resolution
    if (fWait > 0) { fWait--; return; } if (dt > .15) fP++; else { fN++; fT += dt; } // a single long pause comes from elsewhere (the program loads its next page), and fewer points would not make it shorter
    if (fN + fP >= 12) { const b = clock.slow() ? 1 / 30 : beat, avg = fP > 3 ? 1 : fT / fN; fN = fT = fP = 0; if (avg > Math.max(b * 1.45, b + .008, .021) && (o.lighter && o.lighter(S) || softer())) { if (ups) least = level; fWait = 20; S.dt = 0; draw(); } }  // new targets are empty: the same picture once more, or the page would be blank for a moment
  }
  /* ... and finer again, once what made it slow is over. While a page rests, one picture is drawn and waited for: if there is room enough, the next step is taken. What turned out too slow after that is not tried again. */
  let ups = 0, least = 0, upAt = 0;
  function sharper() {
    upAt = tick(); if (level <= least || S.res > full - .01 || ups > 7) return; const next = Math.min(full, STEPS[level - 1]), dt = S.dt; S.dt = 0; sync(); const t0 = tick(); draw(); const js = tick() - t0; sync(); const ms = js + (tick() - t0 - js) * (next / S.res) ** 2;
    if (ms < 8 && !failed) { level--; if (next > S.res + .01) ups++; measure(); draw(); fWait = 20; fN = fT = fP = 0; } S.dt = dt;
  }

  /* ---------- state ---------- */
  function setState(scene, from, t, intro) { S.scene = scene; S.from = from; S.intro = !!intro; S.t = t; S.dir = from ? Math.sign(scene - from) || 1 : 1; S.dur = intro ? introOf() : from ? durOf(from, scene) : 0; S.settled = S.t >= S.dur; S.p = S.dur ? clamp(S.t / S.dur) : 1; }
  function draw() { if (down()) return; try { o.draw(S); bad = 0; if (S.after) S.after(); } catch (e) { if (!QA && gone()) S.lost(); else if (QA || ++bad > 2) fail(e); else console.error(e); } }
  /** no WebGL, or an error that stays: the still pictures take over, the keys keep working. After a second it is tried once more, and again whenever somebody comes to look */
  function fail(e) {
    if (!QA && S.gl && S.gl.isContextLost()) return S.lost(); if (failed) return; failed = String(e && e.stack || e); console.error(e); if (BOOT && ready && !hidden()) { BOOT.cover(S.scene, 250); }
    if (!QA && ++fails < 4) nap(() => { if (failed) S.lost(true); }, 1000 * fails);
  }
  S.fail = fail;

  /* ---------- when the graphics card is taken away ----------
   * One process draws for all pages of a browser, and in PowerPoint for Mac for all slides of the show. When it ends, every page loses what it had there, in the same moment. Then the finished still comes over the canvas, everything on
   * the card is made anew on another canvas, and the page goes on where it would be by now. That may happen at any time and as often as it likes: while the page gets ready, in the middle of a turn, while nobody sees it. */
  let fell = 0, lift = 0, fails = 0, shown = false, tried = false, wake = null, was = null, dueBy = 2300; const LATER = [30, 250, 700, 1500, 3000, 5000], pauseOf = k => Math.min(LATER[Math.min(k, 5)], K && !hidden() ? 2000 : 5000);   // since when there is no card (0: it is there); the number of the attempt; has this page of a Mac been on the screen; has it been tried again since it is; what wakes a sleeping attempt; where the page was
  const gone = () => !!S.gl && S.gl.isContextLost(), down = () => !!(failed || fell);
  S.lost = again => {
    if (QA || fell || !again && failed) return; fell = tick(); was = { t: S.t, time: S.time, at: fell }; if (!again) (stat.lost = stat.lost || []).push(Math.round(fell)); stop(); visit++; clearTimeout(start); clearTimeout(rest); hold = lost = 0;
    if (BOOT) { if (S.active && !hidden()) BOOT.cover(S.scene, 0); if (K) BOOT.isReady = false; } raise();
  };
  const knock = () => { if (wake && (!hidden() || called())) { const f = wake; wake = null; f(); } };
  async function raise() {
    const me = ++lift, mine = () => me === lift, mark = S.mark = w => stat.steps_.push(w + ' ' + Math.round(tick() - was.at)); let slips = 0, k = 0; stat.steps_ = [];
    for (let i = 0; i < (S.gl ? 90 : 5); i++, k++) {   // (k: how long the next pause is. When somebody comes to look it begins with short ones again)
      // a page of a Mac that has been on the screen already is made anew when it is called again: all of them at once would be too much for the card that has just come back
      if (K && shown && hidden() && !called()) await new Promise(r => { wake = () => { k = 0; r(); }; }); else { const t = tick(), ms = pauseOf(k); await Promise.race([new Promise(r => { wake = () => { k = 0; r(); }; }), hidden() && ms < 400 ? until(() => false, ms) : new Promise(r => nap(r, ms))]); wake = null; if (tick() - t < 8) await pause(); } if (!mine()) return; await pause(); if (!mine()) return;
      try {
        S.still = S.rehearse = false; S.hurt = true; S.busy = false; bad = 0; spare = 700; dueBy = tick() + 2300; mark('try'); await o.init(S); if (!mine()) return; mark(gone() ? 'gone' : 'init'); if (K) BOOT.hurt(gone()); if (gone()) continue; failed = null; small = asleep = false; shape = ''; measure();
        if (await taken(mine) || !mine()) { if (mine()) { fails = 0; S.hurt = false; (stat.back = stat.back || []).push(Math.round(tick() - was.at)); if (!K && o.mend) o.mend(S, pause, () => mine() && !down()).catch(e => console.warn(e)); } return; }
      } catch (e) { S.still = S.rehearse = false; mark('error'); if (!mine()) return; if (K) BOOT.hurt(true); if (S.gl && !gone()) { console.error(e); if (++slips > 1) { fell = 0; failed = null; fails = Math.max(fails, 1); fail(e); if (K) { ready = true; BOOT.ready(); } return; } } }
    }
    if (mine()) { fell = 0; failed = failed || 'no graphics card'; if (K) { ready = true; BOOT.ready(); } }   // (somebody who comes to look later starts it all again)
  }
  /** the card is there again. false: and gone once more */
  async function taken(mine) {
    const lives = () => S.active && (!K || BOOT.state() === 'show'); if (!ready) { const n = first(); await warmUp(n, true); if (!mine()) return true; if (gone()) return false; fell = 0; S.still = true; if (K > 1) pose(K, K - 1, 0); else pose(n, 0, n === 1 ? 0 : REST, n === 1); S.still = false; if (down()) return !fell; putBack(JSON.parse(user0)); open(n); return true; }
    let n = 0; S.still = true; while (n !== S.scene || !n) { n = S.scene; await warm(!K || lives() ? String(n) : wayIn()); stat.steps_.push('warm ' + Math.round(tick() - was.at)); if (K && lives() && o.more && mine()) await o.more(S, pause, () => mine() && !gone()); if (!mine()) return true; if (gone()) return false; } S.still = false;
    if (lives()) {                                       // somebody looks at it: it goes on where it would be by now, if its way in is over by then
      const away = (tick() - was.at) / 1000, t = was.t + away, own = o.again ? o.again(S, t) : null; if (own === null || own === undefined) setState(S.scene, 0, t >= REST ? t : REST + Math.max(0, t - S.dur)); else { S.t = own; S.settled = S.t >= S.dur; S.p = S.dur ? clamp(S.t / S.dur) : 1; } S.time = was.time + away; S.dt = 0; fell = 0; draw(); if (down()) return !fell;
      run(); if (BOOT) { if (K) BOOT.isReady = true; BOOT.uncover(260); } return true;
    }
    fell = 0; if (K && shown && hidden()) { BOOT.isReady = true; shrink(); return true; }
    if (K) { pose(K, K > 1 ? K - 1 : 0, 0, K === 1); await drawn(); if (!mine()) return true; BOOT.ready(); if (K > 1 && !shown) ahead().catch(e => console.warn(e)); } else { S.still = true; draw(); S.still = false; if (BOOT && played) BOOT.uncover(0); } return true;
  }
  const user0 = JSON.stringify(S.user), px = new Uint8Array(4);
  const putBack = user => { for (const k of Object.keys(S.user)) if (!(k in user)) delete S.user[k]; Object.assign(S.user, user); };
  /** wait until the graphics card has drawn */
  function sync() { const g = S.gl; if (!g || g.isContextLost()) return; const f = g.getParameter(g.READ_FRAMEBUFFER_BINDING); if (f) g.bindFramebuffer(g.READ_FRAMEBUFFER, null); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); if (f) g.bindFramebuffer(g.READ_FRAMEBUFFER, f); }

  /* ---------- getting ready ----------
   * A page of a Mac that nobody sees yet: the system gives it less than a second of full speed, then a slow one, and three seconds after its load it is put to rest until it is called. Its timers go off once a
   * second and its pictures never come. So it works in small pieces that wait for nothing but messages, and it never stands in the way when PowerPoint calls it to the screen. */
  let piece = tick();                                   // when the piece of work that runs now began
  const nap = window.setTimeout.bind(window), paint = window.requestAnimationFrame.bind(window), chan = 'MessageChannel' in window ? new MessageChannel() : null, queue = [];
  /** f, but never in the first moment of a page on the screen (boot.js: B.quiet) */
  const quiet = f => { if (BOOT && BOOT.quiet) BOOT.quiet(f); else f(); };
  if (chan) chan.port1.onmessage = () => { const f = queue.shift(); if (f) f(); };
  /** at once, but after what is waiting. The timers of a hidden page go off once a second, this does not wait for them */
  const soon = f => { if (!chan) { nap(f, 0); return; } queue.push(f); chan.port2.postMessage(0); };
  /** the moment in which PowerPoint takes the page of a Mac slide to the screen: it has to answer at once */
  const called = () => K > 1 && hidden() && BOOT.due && tick() - BOOT.due < 900;   // (it is on the screen .1 to .2 s after it got its size, on a busy Mac later)
  /* All pages of the program share one line to the graphics card: what a page asks for there holds up the slide on the screen. So a page that nobody sees yet does one small thing at a time, waits until the card has
   * done it, and then leaves the line to the others for as long as that took. (No timer: see above. It looks at the clock with every message.) When little is left of its three seconds it only waits for the card, and as soon as it
   * is called for nothing any more. (Too much at once is dangerous: after three seconds without an answer the system ends the process that draws, and with it the pictures of all pages.) spare: how long it may rest in all, in ms */
  let lane = Promise.resolve(), spare = 700; const hurry = () => !hidden() || called() || (!ready || fell) && tick() > dueBy, until = (ok, ms) => new Promise(r => { const t = tick(); let q = 0; const w = () => { const n = tick(); if (n - t >= ms) return r(); if (n - q >= 2) { q = n; if (ok()) return r(); } soon(w); }; w(); });
  const signal = g => { const f = g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE, 0); g.flush(); return f; }, there = (g, f) => !f || g.isContextLost() || g.getSyncParameter(f, g.SYNC_STATUS) === g.SIGNALED;
  const aside = () => lane = lane.then(async () => { await new Promise(soon); if (!hidden() || called()) return; const g = S.gl, t = tick(); if (g && !g.isContextLost()) { const f = signal(g); await until(() => !hidden() || called() || there(g, f), 400); if (f) g.deleteSync(f); } const ms = tick() - t; if (window.__note) (stat.aside = stat.aside || []).push(Math.round(ms)); if (hurry()) return; const off = Math.min(clamp(ms, 3, 90), spare); spare -= off; await until(hurry, off); });
  /* The other way, without a clock: the page asks the card one question (it stands still until everything before that has been taken in) and then really sleeps for about as long: an answer from elsewhere wakes it up. */
  const TRY = window.__try || {}, WAY = TRY.way || 'spin+', CUT = TRY.cut || 1e9, air = new Blob(['.']);
  const breathe = async () => { const g = S.gl, t = tick(); if (g && !g.isContextLost()) { const e = g.getError(); if (e) stat.err = e; } const ms = tick() - t, off = Math.min(clamp(ms, 2, 60), spare), e = tick() + off; spare -= off; do await air.arrayBuffer(); while (tick() < e && hidden() && !called()); if (window.__note) (stat.aside = stat.aside || []).push(Math.round(ms)); };
  /** let the browser do its own work: until the next picture, or at once where nothing is shown (or only a still, while everything is made anew) */
  const pause = () => fell && !hidden() && !(BOOT && BOOT.fresh && BOOT.fresh()) ? new Promise(r => soon(() => { piece = tick(); r(); })) : K > 1 && hidden() && S.gl && !called() && WAY !== 'msg' ? WAY === 'spin' ? aside().then(() => { piece = tick(); }) : (WAY === 'spin+' ? aside() : breathe()).then(calm) : calm();
  /** the same; and a page that has just been called, or stands on the screen for the first time, goes on only when its first picture has come */
  const calm = () => new Promise(r => { let d = false; const p0 = tick() - piece; if (p0 > stat.long) stat.long = p0; const f = () => { if (!d) { d = true; piece = tick(); r(); } }, w = () => { if (called()) soon(() => nap(w, 5)); else quiet(f); }; if (hidden() || K > 1 && !S.active && !(BOOT.state && BOOT.state() === 'edit')) return soon(w); if (BOOT && BOOT.fresh && BOOT.fresh()) return quiet(f); paint(f); nap(f, 60); });
  const wait = ms => new Promise(r => soon(() => nap(() => { piece = tick(); quiet(r); }, ms)));
  /** until the graphics card has drawn what was asked for. Nobody stands still for it: all pages of the program share one line to the card, a call that waits there holds up the slide on the screen */
  async function drawn(ms = 1000) { const g = S.gl; if (!g || !g.fenceSync || g.isContextLost()) return pause(); if (K > 1 && hidden()) return pause(); const f = signal(g), t = tick(); do await wait(3); while (tick() - t < ms && !there(g, f)); if (f) g.deleteSync(f); }
  S.pause = pause; const mark0 = w => { if ((stat.marks = stat.marks || []).length < 30) stat.marks.push(w + ' ' + Math.round(tick())); }; if (K) S.mark = mark0;   // (how far the start is, and when: kit/log.js)
  /** from the call to the first picture nobody asks the graphics card for anything (film.js: Film.wait) */
  S.holds = () => called() || !!(BOOT && BOOT.fresh && BOOT.fresh());
  const wayIn = () => K > 1 ? `${K - 1}>${K}` : 'intro', warm = async key => { if (o.warm && !failed) await o.warm(S, key, pause); asleep = bare = false; };
  const pose = (n, a, t, i) => { S.t0 = REST; setState(n, a, t, i); S.dt = 0; draw(); };
  /** how long does a picture take? Too long: fewer points. free(): may we go on */
  async function fit(free, look, back) {
    for (let tries = 0; tries < 5 && free(); tries++) { let ms = 1e3, js = 0; for (let i = 0; i < 3 && free() && ms > AIM; i++) { look(); await drawn(); if (!free()) break; sync(); const t0 = tick(); draw(); js = tick() - t0; sync(); ms = Math.min(ms, tick() - t0 - js * .5); back(); await wait(6); } if (ms === 1e3) return; stat.cost = [+ms.toFixed(1), +js.toFixed(1), S.res]; if (ms <= AIM || !softer()) return; back(); }
  }
  /** a page of a Mac that is ready and not called yet: it makes the rest of what it needs, and then draws its turn once, unseen, some pictures of it: whatever the graphics card makes at the first use of something it makes now (without that
   * the page stood still for a second when it came up). The films rest meanwhile. It may be called at any moment: between two pictures the state is always that of the beginning */
  async function ahead() {
    const free = () => hidden() && !called() && !S.active && !down() && !small && tick() < CUT, at = t => { S.still = true; S.rehearse = t > 0; pose(K, K - 1, t); S.still = S.rehearse = false; S.t = 0; stat.steps = (stat.steps || 0) + 1; return drawn(); };
    if (o.more) await o.more(S, pause, free); for (const t of o.steps ? o.steps(K).slice(0, TRY.steps ?? 99) : []) { if (!free()) break; await at(t); } if (free()) { putBack(JSON.parse(user0)); await at(0); } stat.ahead = tick();
  }
  async function warmUp(first, bare) {
    S.still = true; await warm(K ? wayIn() : first === 1 ? 'intro' : String(first)); if (down() || bare) { S.still = false; return; } if (K) mark0('warm');
    if (K > 1) { measure(); pose(K, K - 1, 0); await drawn(); }
    else { const home = () => first === 1 ? pose(1, 0, 0, true) : pose(first, 0, REST); await fit(() => !(K && !hidden() && BOOT.state() === 'show'), () => pose(first, 0, REST), home); if (MODE !== 'block') { const flip = () => new Promise(r => { paint(r); nap(r, 150, 0); }), l = []; let a = hidden() ? 0 : await flip(); for (let i = 0, b; a && i < 6 && (b = await flip()); i++) { l.push(b - a); a = b; } if (l.length > 4) beat = clamp(l.sort((x, y) => x - y)[2] / 1000, 1 / 240, 1 / 24); } }
    S.still = false; putBack(JSON.parse(user0)); if (K) mark0('drawn');
  }
  /** a page of the Mac that waits for its call: when the slide on the screen has come to rest, find out how fine it can be drawn */
  async function better() { const free = () => hidden() && !BOOT.due && !S.active && !down() && !small, home = () => { S.still = true; pose(K, K - 1, 0); S.still = false; }; while (free() && tick() < BOOT.easy) await wait(60); await fit(free, () => { S.rehearse = true; pose(K, 0, REST); S.rehearse = false; }, home); if (free()) home(); }

  function begin(scene, from, intro) {
    target = 0; tardy = 0; if (o.leave && S.active && !down()) o.leave(S); S.t0 = S.t;
    if (from) setState(scene, from, 0, false); else if (intro) setState(scene, 0, 0, true); else setState(scene, 0, REST, false);
    document.documentElement.setAttribute('data-scene', scene); if (MODE === 'web') { try { history.replaceState(null, '', '#' + scene); } catch { } } if (down() && BOOT) BOOT.cover(scene, 300); if (fell) was = { t: S.t, time: S.time, at: tick() };
  }
  /** go to a scene from the state we are in, also in the middle of a turn */
  function travel(scene) {
    touched = tick(); if (scene === goal()) return; if (scene === S.scene) { target = 0; return; } if (down()) return begin(scene, 0, false);
    const not = o.need ? o.need(scene, S) : null; if (!not) return begin(scene, S.scene, false);
    target = scene; const me = ++landing, on = () => { if (me !== landing || target !== scene) return; begin(scene, S.scene, false); }; Promise.race([not, new Promise(r => nap(r, 1500))]).then(on, on);
  }
  function go(n) {
    n = Math.round(n); if (!pinned && n === goal() + 1 && !target && S.active && o.skip && o.skip(S)) return; if (n < 1 || n > o.total || n === goal()) return; const p = window.pptHtml;
    if (pinned && p) { if (n === goal() + 1) p.next(); else if (n === goal() - 1) p.prev(); else p.gotoSlide(n); return; } // PowerPoint turns the slides
    travel(n);
  }

  /* ---------- the loop ---------- */
  /* PowerPoint for Mac hands a page that nobody has clicked only every second picture (WebKit holds requestAnimationFrame back in the frames of another origin). A ResizeObserver is served with every picture there:
   * something out of sight changes its width every time. Elsewhere requestAnimationFrame it is. */
  const clock = (() => {
    let f = null, id = 0, el = null, w = 0, was = 0, even = 0, at = 0, seen = 0, lame = false, times = 0; const own = MODE === 'block' && !OFFICE && 'ResizeObserver' in window;
    const flip = () => { w = was ^ 1; el.style.width = 10 + w + 'px'; }; // always another width than the one that was seen last
    // the next width is set in a task of its own: set in the callback itself, the browser would report an error with every picture ("ResizeObserver loop ...")
    const line = own && 'MessageChannel' in window ? new MessageChannel() : null, turn = () => { if (line) line.port2.postMessage(0); else flip(); }; if (line) line.port1.onmessage = () => { if (f) flip(); };
    // the clock of a page there counts whole milliseconds: the pictures come at even steps all the same
    const beatOf = t => { const d = t - even, b = beat * 1000; even = d > b * 1.6 || d < b * .3 ? t : even + b + (d - b) * .12; return even; };
    const step = t => { id = paint(step); if (!own) return f(t); seen++; if (lame) f(tick()); };
    return {
      start(g) {
        f = g; cancelAnimationFrame(id); id = paint(step); if (!own) return; even = at = tick(); seen = 0; if (el) return flip();
        el = document.createElement('i'); el.style.cssText = 'position:fixed;left:-60px;top:0;width:10px;height:4px;visibility:hidden;pointer-events:none'; document.body.appendChild(el);
        new ResizeObserver(() => { was = w; if (!f) return; lame = false; seen = 0; turn(); at = tick(); f(beatOf(at)); }).observe(el);
        // It must never stand still. Where pictures do come and this does not, the other clock takes over until it does; a pause in which no picture comes at all (the program is busy with the next page) says nothing about it
        setInterval(() => { if (!f || hidden() || tick() - at < 400) return; if (seen > 11 && !lame) { lame = true; times++; } was = w; flip(); }, 200);
      },
      stop() { cancelAnimationFrame(id); id = 0; f = null; }, slow: () => lame, info: () => (own && !lame ? 'ro' : 'raf') + ' lame ' + ((lame ? 4 : 0) + Math.min(3, times))
    };
  })();
  /* A page of a Mac comes up while the program makes the next one, and its first pictures come unevenly. The film sets out with the first of them all the same (nobody waits for it), in small steps that cannot be seen as
   * jumps, and is together with its sound again a moment later. */
  let speed = 1, came = 0; const SOFT = { s: .12, step: 1 / 40 };
  let pace = 0;   // PowerPoint for Windows with macros blocked, a slow computer: where only a few pictures a second come, for a while already, the film and the story keep to the clock on the wall and leave pictures out. Else every page would need minutes to come to its end, and all of them would run at once
  let lost = 0, tardy = 0;   // seconds the film is behind its sound, because pictures came late: it goes on from where it stood, a third faster, until they are together again (the long ones have time to make up for more); how long the first picture of a film has been waited for
  /* ... and where the pictures are made without a graphics card, the processor makes them, all of it: PowerPoint did not even see the keys any more. Once the turn is over such a page draws sixteen pictures a second and no more; the next one gets ready in the time between */
  let weak = null; const soft = () => { if (weak === null) try { const g = S.gl, e = g.getExtension('WEBGL_debug_renderer_info'), r = g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER); if (r) weak = /basic render|swiftshader|llvmpipe|software/i.test(r); } catch (e) { } return !!weak; };
  function loop(ms) {
    if (K && OFFICE && S.active && S.settled && ms - last < 55 && soft()) return;
    const real = Math.max(0, (ms - last) / 1000), dt = Math.min(real, K && OFFICE && (pace += (Math.min(real, .5) - pace) * .2) > .075 ? pace > .2 ? 1.2 : .3 : 1 / 20); last = ms; if (!S.active) return; if (!failed && gone()) return S.lost();
    S.dt = dt; S.time += dt; const k = 1 - Math.exp(-dt * 5); S.px += (tx - S.px) * k; S.py += (ty - S.py) * k;
    if (hold > 0) hold -= dt; else if (S.t < .02 && tardy < .8 && o.late && o.late(S)) tardy += real; else { const soft = S.t < SOFT.s && S.t < S.dur, d = soft ? Math.min(dt, SOFT.step) : dt; lost = S.t < S.dur ? Math.min(S.dur > 5 ? 1.4 : .6, lost + real - d) : 0; const more = soft ? 0 : Math.min(lost, dt * .35); S.lag = lost -= more; S.t += (d + more) * speed; if (came) { stat.began = Math.round(tick() - came); came = 0; } } S.settled = S.t >= S.dur; S.p = S.dur ? clamp(S.t / S.dur) : 1;
    const j0 = tick(); draw(); const js = tick() - j0; stat.js = Math.max(stat.js || 0, js); stat.sum = (stat.sum || 0) + js; stat.n++; if (real > stat.worst) stat.worst = real; if (!S.still && !S.busy && !(K && tick() - upAt < 300)) governor(real);
    if (level > least && S.settled && !target && !S.down && tick() - touched > 1500 && tick() - upAt > 3200) sharper(); if (K && OFFICE && BOOT.rest) enough();
  }
  /* ... and nobody tells such a page that its slide has gone. It hears the bell of the next one (boot.js: SEAT), if that lives in the same process. If not, it goes to rest once it has shown everything: soon where the pictures come slowly, for then
   * others need the room, late where there is enough of it */
  let since = 0, rateAt = 0, rateN = 0, rate = 60;
  function enough() {
    const t = tick(), d = t - rateAt; if (d < 2000) return; rate = (stat.n - rateN) / d * 1000; rateAt = t; rateN = stat.n; if (!S.settled || S.down || t - touched < 8000) return;
    const over = S.t < REST ? S.t - (o.stay ? o.stay(S) : S.dur + 12) : (t - since) / 1000 - 20; if (over > (rate < Math.min(40, .66 / beat) ? 1.5 : BOOT.bell() ? 60 : 12)) { stat.slept = Math.round(t); BOOT.rest(); }
  }
  const run = () => { if (fell) return; last = upAt = rateAt = tick(); rateN = stat.n; fWait = 30; fN = fT = fP = 0; clock.start(loop); }, stop = () => clock.stop();
  /** the show arrives at scene k with nothing before it: the opening plays, or the page stands there finished. The still picture goes when the live one is behind it. */
  function play(k) { const intro = k === 1; S.time = intro ? 100 - introOf() : 100; begin(k, 0, intro); S.active = true; hold = 0; draw(); run(); if (BOOT && !down()) BOOT.uncover(intro ? 60 : 240); }

  /* ---------- PowerPoint for Windows: one page for the whole show ---------- */
  let seen = 0, played = false;
  function look() { if (window.innerWidth !== wide) measure(); const n = BOOT.slide(); if (!n) return 0; seen = n; if (ready && S.active) { if (n !== goal()) travel(n); } else if (!ready && BOOT.covered() >= 0) BOOT.cover(n === 1 ? 0 : n, 0); return n; } // which slide is on the screen now?
  const showOne = () => { clearTimeout(rest); const n = look() || seen || 1; if (!ready || S.active) return; if (played) { S.active = true; if (n !== goal()) travel(n); run(); } else { played = true; play(n); } };
  if (MODE === 'one') {
    BOOT.alive = true; window.addEventListener('pptshow', showOne); window.addEventListener('ppthide', () => { S.active = false; S.down = false; stop(); if (o.hush) o.hush(S); });
    window.addEventListener('resize', look); if (window.visualViewport) window.visualViewport.addEventListener('resize', look); setInterval(look, 200);
  } else window.addEventListener('resize', () => { if (!K || !small) measure(!!K); });
  // (a telephone that is turned tells its new size late)
  if (HOST) window.addEventListener('orientationchange', () => { for (const ms of [120, 400, 900]) nap(() => measure(true), ms); });

  /* ---------- PowerPoint for Mac: boot.js says when this page is in the show ----------
   * Every time it comes up it takes over the picture of the slide before and plays the way from there; slide 1 plays the opening. */
  if (K) { BOOT.alive = true;
    BOOT.on = async (what, ms) => {
      clearTimeout(start); clearTimeout(rest); const me = ++visit;
      if (what === 'hide') { S.active = false; S.down = false; stop(); if (o.hush) o.hush(S); if (o.left) { bare = true; o.left(S); } spare = 700; tried = false; rest = nap(BOOT.state && BOOT.state() === 'past' ? bury : shrink, 2600); return; } // (giving back so much room holds up the graphics card for a moment: not while the film of the next slide runs. Some seconds later the system puts the page to rest)
      shown = true; since = tick(); if (buried) { buried = false; fell = 0; S.lost(true); return; } if (failed && !fell) { if (!tried) { tried = true; S.lost(true); } return; } if (!ready || fell) return; if (gone()) return S.lost(); S.still = false; if (small) measure(); if (asleep || bare || S.scene !== K || S.t > .5) try { await warm(wayIn()); } catch (e) { if (me === visit) fail(e); return; } if (me !== visit) return; // back after a long time: the still of the slide before stands there until everything is in place again
      const late = what === 'late' || !!(BOOT.tooLate && BOOT.tooLate()), intro = K === 1 && !late; S.px = S.py = tx = ty = 0; putBack(JSON.parse(user0));
      S.time = intro ? 100 - introOf() : 100; S.active = false; S.t = REST; begin(K, late || intro ? 0 : K - 1, intro); S.active = true; hold = 0; came = tick(); draw(); if (down()) return;
      const off = () => { run(); BOOT.uncover(late ? 260 : intro ? 60 : 90); }; if (ms) start = nap(off, ms + 20); else off();
      // what it did not get done before it was called, one thing with every picture as soon as the film runs
      if (o.more) { while (me === visit && S.active && S.t < Math.min(.2, S.dur)) await new Promise(r => nap(r, 50)); await o.more(S, pause, () => me === visit && S.active).catch(e => console.warn(e)); }
    };
  }

  window.addEventListener('resize', knock); document.addEventListener('visibilitychange', () => { knock(); if (!K && !hidden() && failed && !fell) S.lost(true); if (MODE === 'web' && hidden() && o.hush) o.hush(S); });   // (it would go on sounding behind another tab, or in a pocket)

  /* ---------- input ---------- */
  const toStage = e => { const w = window.innerWidth, h = window.innerHeight; S.x = (e.clientX - (pinned ? edge : (w - W * S.scale) / 2)) / S.scale; S.y = (e.clientY - (pinned ? edge : (h - H * S.scale) / 2)) / S.scale; tx = clamp(S.x / W * 2 - 1, -1, 1); ty = clamp(S.y / H * 2 - 1, -1, 1); touched = tick(); };
  window.addEventListener('pointermove', toStage, { passive: true }); window.addEventListener('pointerdown', e => { toStage(e); S.down = true; }, { passive: true });
  for (const k of ['pointerup', 'pointercancel']) window.addEventListener(k, () => { S.down = false; }, { passive: true });
  if (MODE === 'web') {                                  // the web version turns the pages itself
    window.addEventListener('keydown', e => {
      if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName || '')) return; const k = e.key;
      if (k === 'ArrowRight' || k === 'PageDown' || k === 'ArrowDown' || (k === ' ' && e.target.tagName !== 'BUTTON')) go(goal() + 1); else if (k === 'ArrowLeft' || k === 'PageUp' || k === 'ArrowUp') go(goal() - 1); else if (k === 'Home') go(1); else if (k === 'End') go(o.total);
      else if (k === 'f' || k === 'F') { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen && document.documentElement.requestFullscreen(); }
      else if (k === 'r' || k === 'R') { S.scene === 1 ? begin(1, 0, true) : begin(S.scene, S.scene - 1, false); } else return; e.preventDefault();
    });
    let wheelAt = 0, x0 = 0, y0 = 0; window.addEventListener('wheel', e => { if (e.ctrlKey || e.defaultPrevented) return; const n = Date.now(); if (n - wheelAt < 900 || Math.abs(e.deltaY) < 8) return; wheelAt = n; go(goal() + (e.deltaY > 0 ? 1 : -1)); }, { passive: true });
    // one finger: to the left is on, to the right is back, and in the version for the net a mere touch is on, too, wherever it is
    let t0 = 0, one = false; window.addEventListener('touchstart', e => { one = e.touches.length === 1; x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; t0 = tick(); }, { passive: true });
    window.addEventListener('touchend', e => {
      S.finger = tick(); if (!one || e.touches.length) return; one = false; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0, far = Math.hypot(dx, dy);
      if (Math.abs(dx) > 36 && Math.abs(dx) > 1.4 * Math.abs(dy)) go(goal() + (dx < 0 ? 1 : -1)); else if (HOST && far < 16 && tick() - t0 < 700 && !(e.target.closest && e.target.closest('button'))) go(goal() + 1);
    }, { passive: true });
  }

  /* ---------- for the build and the checks ---------- */
  const frames = n => new Promise(r => { const f = () => (n-- <= 0 ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }); let readyDone; const readyP = new Promise(r => { readyDone = r; });
  /** Draw one moment and hold it. q: { scene, from = 0, t = settled, intro = false, time = 100, user, px, py } */
  async function seek(q) {
    await readyP; stop(); S.active = false; S.still = true; target = 0; hold = 0; putBack(JSON.parse(user0)); if (q.user) Object.assign(S.user, q.user); S.px = tx = q.px || 0; S.py = ty = q.py || 0; if (q.x !== undefined) { S.x = q.x; S.y = q.y; } else S.x = S.y = -999;
    const T = q.t ?? REST; S.t0 = REST; setState(q.scene, q.from || 0, T, q.intro); S.dt = 1 / 60; S.time = (q.time ?? 100) + (T < REST ? T : 0); if (o.prepare) await o.prepare(S); draw(); await frames(2); return info();
  }
  /** A film of the show, taken picture by picture (deck.mjs movie). Not a leap like seek(): the clocks go on by dt seconds, as if the page were running. to: the page that is called before that; look: false = nothing is drawn (S.reel tells the deck) */
  async function pass(dt, to = 0, look = true) {
    stop(); S.active = false; S.still = S.reel = true; if (to) { if (o.leave) o.leave(S); S.t0 = S.t; setState(to, S.scene, 0, false); } S.dt = dt; S.time += dt; S.t += dt; S.settled = S.t >= S.dur; S.p = S.dur ? clamp(S.t / S.dur) : 1;
    if (look) { if (o.prepare) await o.prepare(S); draw(); await frames(1); }
  }
  const info = () => ({ slug: o.slug, mode: MODE, page: K, scene: S.scene, from: S.from, t: +S.t.toFixed(3), dur: S.dur, intro: S.intro, settled: S.settled, active: S.active, time: +S.time.toFixed(2), res: S.res, host: S.host, failed, ready, asleep, ...(stat.lost || stat.back ? { lost: (stat.lost || []).length, back: stat.back || [] } : {}), target, beat: +beat.toFixed(4), ...(o.info ? o.info(S) : {}) });
  const sharp = r => { S.res = r; if (o.resize) o.resize(S); draw(); };
  window.__stage = { S, stat, total: o.total, get introDur() { return introOf(); }, durOf, ready: readyP, seek, pass, info, go, draw, sharp, shrink, down, hurry: x => { speed = x; }, resume() { S.still = false; S.active = true; run(); }, tick: clock.info };

  /** the page with which it all begins */
  const first = () => clamp(parseInt((location.hash || '').slice(1), 10) || (MODE === 'one' && BOOT.slide()) || 1, 1, o.total);
  /** everything is there: now it can begin */
  function open(n) {
    stat.ready = tick(); ready = true; root.style.visibility = ''; readyDone(true); if (MODE === 'web') { if ((n === 1 || HOST) && o.wait) o.wait(() => { if (BOOT) BOOT.progress(1); }, n).catch(e => console.warn(e)).then(() => { if (!S.active) play(n); }); else play(n); } else if (MODE === 'one') { if (BOOT.shown || !window.__ihWv) showOne(); }
    else { BOOT.ready(); if (K > 1) ahead().catch(e => console.error(e)); else (async () => { const idle = () => !S.active && !hidden() && BOOT.state() === 'edit' && !down(); if (o.more) await o.more(S, pause, idle); if (o.others && TRY.others !== 0) await o.others(S, pause, idle); })().catch(e => console.warn(e)); }
  }
  (async () => {
    const me = lift; measure(); if (QA) root.style.visibility = 'hidden';
    try { await Promise.all([...document.fonts].map(f => f.load().catch(() => 0))); } catch { }
    // the timers of a hidden page go off once a second and its pictures never come: a deck that rests between two steps of its start does not wait for them
    const own = [window.setTimeout, window.requestAnimationFrame];
    if (K) { window.setTimeout = (f, ms, ...a) => typeof f !== 'function' ? nap(f, ms, ...a) : hidden() && !(ms > 40) ? (soon(() => quiet(() => f(...a))), 0) : nap(() => quiet(() => f(...a)), ms); window.requestAnimationFrame = f => hidden() ? (soon(() => quiet(() => f(tick()))), 0) : paint(f); }
    const i0 = tick(); try { if (o.init) await o.init(S); } catch (e) { if (me === lift) fail(e); } stat.init = tick() - i0; piece = tick(); if (K) [window.setTimeout, window.requestAnimationFrame] = own; if (BOOT) { BOOT.progress(.45); } if (me !== lift) return;   // (the card has gone meanwhile: raise() does the rest)
    const n = first(); measure(); if (!QA && !down()) try { await warmUp(n); } catch (e) { if (me === lift) fail(e); } if (me !== lift) return;
    if (QA) { stat.ready = tick(); ready = true; root.style.visibility = ''; readyDone(true); await seek({ scene: n }); return; } open(n);
  })();
  return S;
}
