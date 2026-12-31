/* p01 : a year in seconds. While the hands of the great clock race a number falls from 31 536 000 to 1, slowly at first and at last like lightning. The hands stop, the 1 stays where it is and becomes a sentence. */
import { WORDS } from '../words.js';
import { span, smooth, mix } from 'kit/stage.js';
const D = WORDS[1], A = -2.35, Z = -.72, SIZE = 54,   // (r: seconds before the end of the opening film)
  Y = 86, CELL = .6, commas = n => String(n).replace(/\B(?=(\d{3})+$)/g, ','); let made = null;
/** the fire horse on its lap round the hall (scenes/l01), at 36 moments: x, y of its head, chest, belly and tail, and how high it is */
const LAP = [[985,363,918,404,839,410,776,416,267],[1104,368,1045,407,974,412,916,418,260],[1207,373,1158,411,1095,415,1044,421,251],[1291,380,1253,415,1201,419,1158,424,241],[1352,387,1326,420,1287,423,1254,427,228],[1387,396,1374,425,1350,428,1330,432,214],[1387,404,1390,431,1385,433,1381,436,199],[1339,414,1363,438,1384,439,1403,441,183],[1244,421,1289,444,1337,445,1379,447,167],[1148,425,1199,447,1253,450,1299,452,155],[1063,428,1111,450,1163,453,1205,456,147],[984,430,1029,452,1077,455,1116,458,142],[909,431,951,453,996,456,1032,459,138],[836,432,876,454,920,457,954,460,136],[765,432,804,454,846,458,879,461,134],[694,432,733,454,774,458,806,461,133],[623,432,662,454,703,458,735,462,133],[552,431,591,454,632,458,664,462,134],[480,430,519,453,561,457,593,461,135],[405,429,445,453,488,457,521,461,137],[327,427,369,451,414,456,447,460,139],[245,425,289,450,336,455,371,459,143],[158,421,205,448,254,453,292,458,148],[63,417,114,445,168,451,207,456,154],[-39,410,16,441,74,448,117,454,163],[-138,400,-82,435,-23,444,18,451,176],[-177,388,-147,428,-111,438,-86,446,194],[-138,378,-150,421,-152,431,-154,439,213],[-65,371,-105,415,-136,425,-159,433,230],[33,365,-25,410,-76,419,-114,428,245],[150,361,80,406,15,415,-34,423,256],[282,358,205,403,129,412,72,420,265],[423,356,342,401,260,409,197,417,271],[568,356,487,400,402,408,335,416,274],[713,357,635,400,549,408,481,415,274],[854,359,780,402,696,408,630,415,272]];
export default {
  /** the page is left: the horse breaks into sparks, and the clock swallows them. A moment later it bursts out of the clock (scenes/t02). u: how much of its lap it has run; t: seconds since the page is left */
  go(K, S, u, t) {
    if (t > .7) return; const i = u * 36, k = Math.floor(i) % 36, f = i - Math.floor(i), p = LAP[k].map((v, j) => mix(v, LAP[(k + 1) % 36][j], f)), h = p[8];
    const x = (p[2] + p[4]) / 2, y = (p[3] + p[5]) / 2, e = smooth(span(t, .06, .4)) ** 2; K.glow(mix(x, 527, e), mix(y, 383, e), h * mix(1.25, .55, e), [1, .58, .22], .85 * (1 - smooth(span(t, .3, .52))));
    K.parts({ kind: 'ember', n: 900, at: Array.from({ length: 24 }, (_, j) => { const x = j / 23 * 3, b = Math.min(2, Math.floor(x)), g = x - b; return [mix(p[b * 2], p[b * 2 + 2], g), mix(p[b * 2 + 1], p[b * 2 + 3], g) + (j % 3 - 1) * h * .13, (j * 7 % 24) / 24 * .07, h * .17]; }), to: [527, 383], t: t + .1, life: .5, size: [2, 7.5], z: .8, near: 1, streak: .03, color: [1, .86, .5], color2: [1, .4, .1], a: .95, seed: 91, rise: .03, fall: .97, hush: 0 });
  },
  text(K, S, a) {
    const r = K.r, { line, marks, el, H, LUT, wide } = K.words;
    if (!made) {
      const f = H(SIZE), [w0, w1, w2] = D.say.map(t => wide(t, f)), gap = wide(' ', f), x = 640 - (w0 + gap + w1 + w2) / 2 + w0 + gap, o = { y: Y, font: f, size: SIZE }, box = el('div', 'cue', K.dom), t = [line(K.q, box, D.say[0], { ...o, x: x - gap, align: 'right', lut: LUT.light.say }), line(K.q, box, D.say[1], { ...o, x, lut: LUT.light.gold }), line(K.q, box, D.say[2], { ...o, x: x + w1, lut: LUT.light.say })];
      t[0].step = -.09; t[0].cue = Z + .3 + .09; t[1].cue = -4; t[2].cue = Z + .3; t[2].step = .07; K.q.mark = marks(K.q, t); const num = el('div', 'num', box); num.style.cssText = `right:${(1280 - x - w1).toFixed(1)}px;top:${Y - SIZE * .8}px;font-size:${SIZE}px`; K.words.row(num, { font: f, size: SIZE, right: x + w1, top: Y - SIZE * .8, lh: SIZE * 1.6, color: '#ffd9a0', all: '0123456789,' });
      made = { box, one: t[1].d, num, cells: Array.from({ length: 10 }, () => el('b', '', num)), was: '', last: w1 / SIZE };
    }
    const u = span(r, A, Z), v = r >= Z ? 1 : Math.round(10 ** (Math.log10(D.from) * (1 - u ** 3))), t = commas(v).padStart(10, ' '), on = r < Z ? smooth(span(r, A - .4, A - .05)) * (S.from ? smooth(span(S.t, .04, .3)) : 1) : 0; made.box.style.opacity = a; made.num.style.opacity = on; made.one.style.opacity = r < Z ? 0 : 1;
    if (on && t !== made.was) { made.was = t; made.cells.forEach((c, i) => { c.textContent = t[i]; c.style.width = (i === 9 ? made.last : t[i] === ',' ? .28 : t[i] === ' ' ? 0 : CELL) + 'em'; }); }
  }
};
