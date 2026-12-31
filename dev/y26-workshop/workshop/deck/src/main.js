import { createStage } from 'kit/stage.js';
import { createWorld } from './world.js';
import { createText } from './text.js';
import { createSound } from './sound.js';
import { PAGES } from './pages.js';
import { hand } from './wait.js';
import p01 from './pages/p01.js'; import p02 from './pages/p02.js'; import p03 from './pages/p03.js'; import p04 from './pages/p04.js'; import p05 from './pages/p05.js'; import p06 from './pages/p06.js'; import p07 from './pages/p07.js';
import p08 from './pages/p08.js'; import p09 from './pages/p09.js'; import p10 from './pages/p10.js'; import p11 from './pages/p11.js'; import p12 from './pages/p12.js'; import p13 from './pages/p13.js';
const MODS = [null, p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12, p13], mute = document.getElementById('mute');
let W = null, X = null, N = null, ahead = 0, worlds = 0; const foot = () => { const f = document.getElementById('foot'); f.style.display = 'flex'; if (W && W.ink) f.firstElementChild.style.opacity = 0; return f; };   // (on a Mac nothing of it is there until somebody asks for it)
/** the world that is there now */
const now = new Proxy({}, { get: (_, k) => W ? W[k] : undefined, set: (_, k, v) => { W[k] = v; return true; } });
/** The canvas, and all that lies on the graphics card. It is made anew when the card has been taken away (stage.js): on another canvas, at once. (The old one could be given back by the browser, some time or never: nobody asks for
 * it.) The words and the sounds stay */
async function world(S) {
  let c = document.getElementById('world'); if (worlds++) { const n = c.cloneNode(false); c.replaceWith(n); c = n; }
  const w = createWorld(c, PAGES, MODS, S.page, W); c.addEventListener('webglcontextlost', () => { if (S.gl === w.gl) S.lost(); }); await w.init(S); const old = W; W = window.__world = w; if (old) old.quit(); if (X) W.marks = X.mark;
}
const S = createStage({
  slug: 'y26', total: PAGES.length, res: 1.5, user: {}, durOf: (a, b) => W ? W.lengthOf(a, b) : 5, intro: () => W ? W.introOf() : 6,
  async init(S) {
    await world(S); if (N) return; X = window.__text = createText(document.getElementById('words'), PAGES, now, MODS); W.marks = X.mark;   // (called again after a loss of the card)
    let told = 0; N = createSound(PAGES, now, on => { mute.textContent = on ? '소리 켬 (M)' : '소리 끔 (M)'; if (!N) return; foot(); mute.style.opacity = 1; clearTimeout(told); told = setTimeout(() => { mute.style.opacity = 0; }, 1600); }); window.__sound = N; // (M: the word is there for a moment, then it goes)
    window.addEventListener('keydown', e => { if (e.code === 'KeyK' && !e.ctrlKey && !e.metaKey && !e.altKey) { W.call(S); N.hit('s-santa'); } });
    // a touch of the circle: the page answers in its own way (tap() of the page). The slide show does not take a click on the page for a step to the next slide
    // (in the version for the net a click beside it goes on, and so does a finger wherever it is: stage.js)
    window.addEventListener('click', e => { const n = S.scene, p = PAGES[n - 1], c = p.circle, net = !!window.__host; if (net && performance.now() - (S.finger || -1e9) < 900) return; if (!S.active || !MODS[n].tap || Math.hypot(S.x - c[0], S.y - c[1]) > c[2] * 1.12 || W.rel(S) < -.3) { if (net && S.active && !e.target.closest('button')) S.next(); return; } S.user.taps = [...(S.user.taps || []).filter(t => t[3] === n && S.time - t[2] < 6), [S.x, S.y, S.time, n]].slice(-6); N.hit(MODS[n].tapSound); });
    // PowerPoint for Mac: after a click the keys go to the page and not to the slide show, until Esc is pressed
    if (S.page) window.addEventListener('keydown', e => { if (/^(Arrow|Page| )/.test(e.key)) { const f = foot().firstElementChild; f.textContent = 'Esc 를 누른 뒤 → 로 넘깁니다'; f.style.opacity = 1; } });
  },
  draw(S) {
    W.draw(S); X.draw(S); N.update(S);
    if (!S.still && S.active && !S.page && ahead !== S.scene && W.rel(S) > 1.2) { ahead = S.scene; if (S.scene < S.total) X.ahead(S.scene + 1, S); }
  },
  wait: (on, n) => hand(N, on, n),
  skip: S => { const m = MODS[S.scene], r = m && m.skip ? m.skip(W.rel(S)) : 0; if (!r) return false; S.t = W.L(S) + r; return true; },
  resize: S => W && W.resize(S), async warm(S, key, pause) { const n = +key.split('>').pop() || 1; const w = S.page === 1 && N.turn(n); if (S.page) N.ready(n, true); await W.warm(S, key, pause); X.ahead(n, S); if (S.page) S.mark('words'); await (S.page ? w && Promise.race([w, new Promise(r => { const f = () => document.visibilityState === 'hidden' ? setTimeout(f, 60) : r(); f(); })]) : N.ready(n)); await pause(); }, more: (S, pause, free) => W.more(S, S.page, pause, free), steps: n => W.steps(n), others: (S, pause, free) => W.others(S, pause, free), need: (n, S) => W && W.need(n, S), leave: S => { if (!W) return; W.leave(S); ahead = 0; if (!S.page) setTimeout(() => N.ready(S.scene), 2500); },
  late: S => W && W.late(S), lighter: S => W && W.lighter(S), mend: (S, pause, free) => W.mend(S, pause, free), prepare: S => W.prepare(S), /** after a loss of the card: only the last page has a story that goes on, from its arrival at the earliest */ again: (S, t) => PAGES[S.scene - 1].self ? Math.max(t, W.L(S)) : null, left: S => W && S.gl && !S.gl.isContextLost() && W.left(), sleep: (S, pause) => W && W.sleep(pause), hush: () => { if (N) N.hush(); }, quit: () => { if (N) N.close(); if (W) W.quit(); }, stay: S => { const n = S.scene; return W.L(S) + (PAGES[n - 1].self ? W.tail(n) + 2 : n === 1 ? Math.max(5, W.tail(1)) : W.stay(n)); }, info: () => W ? { ...W.info(), sound: N ? N.state() : '' } : {}
});
