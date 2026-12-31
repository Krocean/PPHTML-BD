/* p13 : December, midnight, and the first morning. This page runs by itself for a minute; what is seen is a function of r (seconds since the page has arrived) alone.
 *
 * a star - the guest - the last hundredths of the year as wide as the picture, the bell, six zeros that are the circles of the year (midnight.js) - they fall into one spark, the flame of the lantern (film x13-turn) - the lantern turns, one leaf
 * with every beat, and reads the golden words of the year (loop l13: 30 degrees) - it goes out - the sea (film x13-dawn) */
import { WORDS } from '../words.js';
import { PAGES } from '../pages.js';
import { PANELS } from './panels.js';
import { PROGRAMS as MID, T0, held, midnight } from './midnight.js';
import { clamp, mix, span, smooth, smoother } from 'kit/stage.js';
const D = WORDS[13], C = [392, 352, 186], BEAT = 1.6, FIRST = 19.6, AT = { guest: 1.15, swirl: 2, bell: 5.16, fill: 6.0, again: 7.3, fold: 12.6, turn: 13.5, sign: 37.2, out: 41.8, dark: 43.1, ash: 43.4, dawn: 50.6, yes: 59.4, foot: 66.6 };
const PARTS = [T0 + .6, AT.fill - .1, AT.turn, AT.out, AT.dawn], TURN = 'x13-turn', DAWN = 'x13-dawn', LAMP = 'l13', SUN = [640, 290, 86], SEA = [640, 520, 86], HORIZON = 404, WICK = PANELS.flame;
/** 응, the letter of the titles, around the sun, along the land and around the sun in the water: a round hole (HOLE), the strokes thick at the sides and thin above and below (RIM: half axes of the outer edge); BAR: the outline of the stroke between them */
const HOLE = 89, RIM = [114, 96.5], LOW = 510, BAR = [-238, -5, -200, -5.5, 0, -5, 160, -5.5, 188, -12, 204, -19, 216, -15, 238, 3, 231, 7, 150, 6, 60, 5.5, -50, 5.5, -140, 6, -205, 7, -232, 8, -241, 2];
const HEAD = '#version 300 es\nprecision highp float;\n', YES = [HEAD + 'layout(location=0) in vec2 q;out vec2 v;void main(){v=vec2(640.,400.)+q*vec2(380.,320.);gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform vec4 s,c;uniform vec2 K[16];out vec4 o;
float ell(vec2 p,vec2 r){float k=length(p/r);return k*(k-1.)/max(length(p/(r*r)),1e-6);}
/* how far it is to what has been drawn of a ring so far (u, from its top, against the clock); below 0: inside the stroke */
float ring(vec2 p,float u){if(u<=0.)return 1e3;vec2 R=vec2(${RIM.map(x => x.toFixed(1)).join()});float w=fract(atan(-p.x,-p.y)/6.28318),a=6.28318*u;if(w<u)return max(ell(p,R),${HOLE.toFixed(1)}-length(p));vec2 e=-vec2(sin(a),cos(a));float q=1./length(e/R);return min(length(p-e*(q+${HOLE.toFixed(1)})*.5)-(q-${HOLE.toFixed(1)})*.5,length(p+vec2(0.,(R.y+${HOLE.toFixed(1)})*.5))-(R.y-${HOLE.toFixed(1)})*.5);}
float bar(vec2 p,float u){if(u<=0.)return 1e3;float d=dot(p-K[0],p-K[0]),g=1.;for(int i=0,j=15;i<16;j=i,i++){vec2 e=K[j]-K[i],w=p-K[i],b=w-e*clamp(dot(w,e)/dot(e,e),0.,1.);d=min(d,dot(b,b));bvec3 t=bvec3(p.y>=K[i].y,p.y<K[j].y,e.x*w.y>e.y*w.x);if(all(t)||all(not(t)))g=-g;}float f=g*sqrt(d)-1.4,x=mix(K[0].x,K[7].x,u);return u<1.?max(f,length(vec2(max(p.x-x,0.),max(abs(p.y)-7.,0.)))*step(x,p.x)):f;}
void main(){vec2 A=v-vec2(640.,290.),B=v-vec2(640.,${LOW}.);B.x+=sin(v.y*.155+c.w*1.7)*sin(v.y*.047-c.w*.9)*2.*smoothstep(-90.,60.,B.y);
float D=min(ring(A,s.x),min(bar(v-vec2(640.,403.),s.y),ring(B,s.z))),l=smoothstep(.7,-.7,D),f=max(D,0.),in_=clamp(-D/6.,0.,1.);
vec3 G=vec3(1.,.55,.22)*(exp(-f/6.)*.42+exp(-f/40.)*.20)*(1.-l)*s.w*smoothstep(0.,60.,min(min(v.x-262.,1018.-v.x),min(v.y-80.,720.-v.y)));
o=vec4(mix(vec3(1.,.86,.58),vec3(1.,.975,.90),in_)*min(s.w,1.12)*l+G,l)*c.z;}`];
/** the light of every month on the snow and on the gloves */
const LIGHT = [[1, .62, .28], [.55, .75, 1], [1, .30, .16], [.80, .86, 1], [1, .55, .20], [.45, .95, .35], [1, .85, .50], [.62, .60, 1], [1, .50, .16], [.35, .62, 1], [.92, .84, .70], [1, .18, .14]];
/** how many leaves the lantern has turned; whole numbers: a leaf looks straight at us. Month i + 1 does so at FIRST + BEAT i; between two beats it goes faster */
const pulse = u => u - .55 * Math.sin(2 * Math.PI * u) / (2 * Math.PI), turned = r => { if (r < AT.turn + 4.45) return -2; if (r < FIRST) return -2 + 2 * smoother(span(r, AT.turn + 4.45, FIRST)); const u = (r - FIRST) / BEAT; if (u < 12) return Math.floor(u) + pulse(u - Math.floor(u)); return 12 + smoother(span(r, FIRST + BEAT * 12, AT.out - .3)); };
const lit = (i, r) => smooth(span(r, FIRST + BEAT * i - .25, FIRST + BEAT * i + .55)), beat = r => { const u = (r - FIRST) / BEAT, i = Math.floor(u); return i < 0 || i > 11 ? [0, 0] : [i, Math.exp(-(u - i) * BEAT * 1.1) * smooth((u - i) * 9)]; };
const pic = (K, name, s) => { const m = K.reelInfo(name); return m ? Math.min(m.n - 1, Math.max(0, Math.round(s * m.fps))) : 0; }, long = (K, name) => { const m = K.reelInfo(name); return m ? m.n / m.fps : 0; };
const leaf = K => { const m = K.reelInfo(LAMP); return m ? m.n : 66; }, count = (K, r) => Math.round((turned(r) + 2) * leaf(K));

/* ---------- the words ---------- */
/** the rows of the letter: a month each, on its beat; a long sentence has two */
const ROW = 43, ROWS = D.letter.flatMap((L, i) => L.map((t, j) => ({ at: FIRST + BEAT * i + j * .78, took: L.length > 1 ? .72 : 1.05, i, t }))).map((o, k) => ({ ...o, k, y: 100 + k * ROW }));
const CUES = [
  { at: AT.again + 1.0, to: AT.fold - .25, size: 40, y: 332, lines: [D.turn[0]], step: .07 }, { at: AT.again + 1.75, to: AT.fold - .25, size: 40, y: 391, lines: [D.turn[1]], step: .06 },
  ...ROWS.map(o => ({ at: o.at, to: AT.out, size: 35, x: 694, y: o.y, lines: [o.t], step: Math.min(.075, o.took / o.t.length), letter: true, row: o, i: o.k, lut: 'warm' })),
  { at: AT.sign, to: AT.out, size: 38, x: 1236, y: 672, align: 'right', lines: [D.sign], lut: 'gold', step: .11, letter: true },
  { at: AT.dark, to: AT.dark + 5.6, size: 32, y: 332, lines: D.still, pause: .75, step: .05 },
  { at: AT.dawn + 1.2, to: AT.dawn + 3.9, size: 50, y: 108, lines: [D.bye], step: .08 }, { at: AT.dawn + 5, size: 50, y: 106, lines: [D.hello], step: .08 },
  { at: AT.foot, size: 17, x: 1236, y: 693, align: 'right', lines: [D.foot], sans: true, lut: 'say', step: .008 }
];
const out = (c, r) => c.to === undefined ? 0 : c.letter ? smooth(span(r, c.to + (c.i || 0) * .02, c.to + .5 + (c.i || 0) * .02)) : smooth(span(r, c.to, c.to + .4));
let made = null, boxes = []; const asked = new Set(), ask = (K, k) => { if (!asked.has(k)) { asked.add(k); K.prime(k); } }, done = (K, k) => { asked.delete(k); K.done(k); };

export default {
  uses: ['glow', 'pane', 'sheet'], programs: { yes: YES, ...MID }, tapSound: '',
  /** santa.mp4 and the leaves m01 .. m12 are shown here */
  /** black, until the star is alone */
  first: K => K.none,
  /** "next" was pressed while the page runs: on to its next part */
  skip: r => PARTS.find(x => x > r + .25) || (r < AT.dawn + 8 ? AT.dawn + 8.4 : 0),
  /** from midnight on it runs; while the horse brings the sun it runs through the whole night; then it is 07:26 at the end of the land in the east */
  dawn: r => smooth(span(r, AT.dawn + 6.4, AT.dawn + 7.3)),
  /** the month: December, and from midnight on January */
  month: r => smooth(span(r, AT.bell, AT.bell + .5)),
  /** [the clock, the month] are not there: while the clock stands in the middle of the picture, and in the dark */
  off: r => { const d = smooth(span(r, AT.dark - .4, AT.dark + .2)) * (1 - smooth(span(r, AT.dawn + .5, AT.dawn + 1.5))); return [Math.max(d, smooth(span(r, T0 - .04, T0 + .03)) * (1 - smooth(span(r, AT.turn + .7, AT.turn + 1.6)))), d]; },
  clock: (K, S, r) => { if (r < AT.bell) return r < T0 + .2 ? 96 : 99; if (r > AT.dawn + .3) return mix(3700, 2676100, smoother(span(r, AT.dawn + .3, AT.dawn + 6.6))) + 20500 * smooth(span(r, AT.dawn + 6.6, AT.dawn + 8.7)) + 100 * Math.max(0, r - AT.dawn - 8.7); const s = Math.min(r, AT.dawn) - AT.bell, n = Math.floor(s), f = s - n; return s < .5 ? 99 + smooth(s * 2) : 100 + n * 100 + (f > .86 ? 99 + smooth((f - .86) / .14) : 0); },
  /** the pictures of this page have to be ready before they are due */
  ahead(K, r) { if (r < .05) asked.clear(); if (r < AT.guest) ask(K, 'santa'); if (r > AT.fill && r < AT.turn) ask(K, TURN); if (r > AT.turn && r < AT.out) ask(K, LAMP); if (r > AT.out - 6 && r < AT.dawn) ask(K, DAWN); if (r > AT.guest + 2 && r < AT.turn) done(K, 'santa'); if (r > AT.turn + 6) done(K, TURN); if (r > AT.dark + .5) done(K, LAMP); if (r > AT.dawn + 9.5) done(K, DAWN); },
  end() { asked.clear(); }, forget() { asked.clear(); },
  async prepare(K) {
    const r = K.r; if (r < 0) return; const u = r - AT.guest, g = K.reelInfo('santa'); if (g && u >= 0 && u < g.n / g.fps) await K.exact('santa', Math.round(u * g.fps)); const t = long(K, TURN), d = long(K, DAWN); if (r >= AT.turn && r < AT.turn + t + .3) await K.exact(TURN, pic(K, TURN, r - AT.turn)); if (r >= AT.turn + t && r < AT.dark) await K.exact(LAMP, count(K, r)); if (r >= AT.dawn && r < AT.dawn + d + .4) await K.exact(DAWN, pic(K, DAWN, r - AT.dawn));
  },
  base(K, S, q) {
    const r = K.r; if (r < 0) return false; if (!S.still) this.ahead(K, r); q = { ...q, vignette: .2, veils: [] }; const t = long(K, TURN), d = long(K, DAWN), Q = { ...q, vignette: 0 };
    if (r < AT.turn) K.cover(K.none, Q);
    else if (r < AT.turn + t) { const s = K.reel(TURN, pic(K, TURN, r - AT.turn)); K.cover(s || K.still('p13-dark') || K.none, Q, { light: s ? smooth(span(r, AT.turn, AT.turn + .25)) : smooth(span(r, AT.turn + .4, AT.turn + t)) }); } // (a computer that shows no films: the scene grows out of the dark)
    else if (r < AT.ash) { const a = r < AT.out + .3 ? K.reel(LAMP, count(K, r)) : null, w = smooth(span(r, AT.turn + t, AT.turn + t + .22)), off = smooth(span(r, AT.out, AT.out + .24)), low = 1 - smooth(span(r, AT.ash - .4, AT.ash)), near = 1700 * Math.pow(70 / 1700, span(r, AT.out + .1, AT.ash - .15)); if (w < 1 && a) K.cover(K.reel(TURN, 9999) || a, Q, { b: a, w }); else if (off > 0) K.cover(a || K.still('p13-dark'), Q, { b: K.still('p13-dark'), w: a ? off : 1, light: low, lamp: [WICK[0], WICK[1], near, near * .92] }); else K.cover(a || K.still('p13-dark') || K.none, Q); }
    else if (r < AT.dawn) K.cover(K.none, Q);
    else { const p = K.plate(13), s = r < AT.dawn + d + .4 ? K.reel(DAWN, pic(K, DAWN, r - AT.dawn)) : null, w = smooth(span(r, AT.dawn + d - .1, AT.dawn + d + .35)); if (s && w < 1) K.cover(s, Q, { b: p, w, light: smooth(span(r, AT.dawn - .05, AT.dawn + 1.5)) }); else K.cover(p, Q, { za: K.deepOf(13), pa: [K.lean[0], K.lean[1], 1], light: s ? 1 : smooth(span(r, AT.dawn, AT.dawn + 5)) }); }
    return true;
  },
  live(K, S, a) {
    const r = K.r, t = S.time, [i, hit] = beat(r); if (r < -.4) return;
    // the star, and very thin snow
    if (r < AT.turn + .5) {
      const all = smooth(span(r, -.35, .05)) * (1 - smooth(span(r, AT.turn, AT.turn + .5))), on = all * (1 - smooth(span(r, T0 - .1, T0 + .35)) + smooth(span(r, AT.fold + .60, AT.fold + .80))), w = Math.exp(-(((r - 2.25) / .35) ** 2)), x = 640 + 9 * w * Math.sin(r * 34), y = 360 + 5 * w * Math.cos(r * 29), b = on * (.78 + .22 * Math.sin(r * 2.4) + .5 * w * Math.sin(r * 47));
      const come = smooth(span(r, AT.fold + .6, AT.turn - .02)) * (1 - smooth(span(r, AT.turn + .1, AT.turn + .6))); K.glow(x, y, 7, [1, .97, .9], 1.2 * b); K.glow(x, y, 30 + 60 * come, [1, .74, .36], 1.1 * come); K.glow(x, y, 46, [1, .8, .5], .34 * b); K.glow(x, y, 190, [.9, .55, .3], .06 * b); K.line(x - 40, y, x + 40, y, 1.1, [1, .9, .7], .5 * b); K.line(x, y - 40, x, y + 40, 1.1, [1, .9, .7], .5 * b);
      const s = smooth(span(r, 1.7, 2.3)) * (1 - smooth(span(r, 2.6, 3.8))); K.parts({ kind: 'snow', n: 70, v: [6, 26], swirl: 10 + 120 * s, curl: .006, turn: .4 + .5 * s, size: [1, 3.4], z: [.3, 1], color: '#cfd8e6', color2: '#8b98ad', a: .55 * all, seed: 61, t: held(r, AT.bell) + 40 });
      if (r > T0 - .06) midnight(K, r, AT, a);
    }
    // the guest: from below on the left over the star and away, a trail of light behind
    if (r > AT.guest - .1 && r < AT.guest + 3) { const u = r - AT.guest, { way, took, from } = PAGES[12].trail, v0 = from - AT.guest, at = q => { const x = clamp(q / took) * 14.999, k = Math.floor(x), f = x - k; return [0, 1].map(j => mix(way[k * 4 + j], way[k * 4 + 4 + j], f)); }; K.guest(u); K.parts({ kind: 'star', n: 420, trail: Array.from({ length: 24 }, (_, i) => { const q = u - v0 - i / 23 * 1.9, p = at(q); return [p[0], p[1], q > 0 && q < took ? 1 : 0]; }), life: 1.4, v: [30, 6], g: 46, spread: 46, swirl: 6, size: [2, 7], z: .9, near: 1, color: '#ffe6a8', color2: '#ff9d4a', a: 1, rise: .02, fall: .3, seed: 62, t: r + 40 }); }
    // the lantern: its leaves, its light on the snow
    if (r > AT.turn + long(K, TURN) - .05 && r < AT.dark) {
      const T = turned(r), f = Math.floor(T + 1e-6), k = count(K, r) % leaf(K), q = PANELS.px[Math.min(PANELS.px.length - 1, Math.floor(k / leaf(K) * PANELS.px.length))], off = 1 - smooth(span(r, AT.out, AT.out + .7)), M = LIGHT[i];
      q.forEach((p, j) => { const m = ((f + j - 2) % 12 + 12) % 12, on = lit(m, r); if (p && on * off > 0) K.pane(K.still('m' + String(m + 1).padStart(2, '0')), p, { on, a: off, gain: 1.06 + .5 * (m === i ? hit : 0), seed: m }); });
      const all = smooth(span(r, AT.turn + 3.8, AT.turn + 5.8)) * off; K.glow(C[0], C[1], 430, [1, .6, .3], .06 * all); if (r > FIRST - .3) { K.glow(C[0], C[1] + 40, 520, M, (.05 + .13 * hit) * off); K.ring({ c: [C[0], C[1], 190 + 420 * (1 - hit)], a: .32 * hit * off, all: 1, dot: 0, tail: .01, soft: 1.6, color: M }); }
      K.parts({ kind: 'snow', n: 230, v: [-9, 30], swirl: 12, curl: .008, turn: .4, size: [1.2, 5], z: [.25, 1], blur: 1.2, color: [mix(.8, M[0], .55), mix(.86, M[1], .55), mix(.95, M[2], .55)], color2: '#7f8ba0', a: .6 * all, seed: 63, t: r + 40, hush: .75, calm: [650, 60, 1250, 660] });
      if (off === 1) for (const [x0, y, x1, , at, took] of boxes) { const u = r - at; if (u < 0 || u > took + 1.2) continue; const w = clamp(u / took); K.parts({ kind: 'ember', n: 46, trail: Array.from({ length: 24 }, (_, h) => { const v = (u - h / 23 * 1.2) / took; return [mix(x0, x1, clamp(v)), y + 6, v > 0 && v < 1 ? 1 : 0]; }), life: .9, v: [4, -24], g: 20, spread: 14, swirl: 4, size: [1.2, 3.4], z: .8, near: 1, color: [1, .82, .45], color2: [1, .4, .1], a: .95, seed: 64, hush: 0, t: r + 40 }); if (w < 1) K.glow(mix(x0, x1, w), y, 34, [1, .62, .25], .3); }
    }
    // midnight: a ring of light runs out of the six zeros
    if (r > AT.bell && r < AT.bell + 2.6) { const u = (r - AT.bell) / 2.4; K.glow(640, 306, 760, [1, .66, .34], .30 * (1 - clamp(u)) ** 2 * smooth(u * 20), 420); }
    // the lantern goes out and the words go up as sparks
    if (r > AT.out && r < AT.out + 2.4 && boxes.length) K.parts({ kind: 'ember', n: 520, at: boxes.map(b => [(b[0] + b[2]) / 2, b[1], (b[2] - b[0]) / 2, 9]), burst: true, t: r - AT.out - .05, life: 1.9, v: [16, -78], g: -26, spread: 26, swirl: 16, curl: .012, size: [1.2, 4], z: .8, near: 1, streak: .03, color: [1, .82, .46], color2: [1, .34, .08], a: .95, rise: .04, fall: .35, seed: 65, hush: 0 });
    if (r > AT.dark - .4 && r < AT.dawn + .6) { const e = smooth(span(r, AT.dark - .4, AT.dark + .6)) * (1 - smooth(span(r, AT.dawn - .4, AT.dawn + .5))), u = r - AT.dark; K.glow(640 + 26 * Math.sin(u * .9) + u * 7, 250 + u * 26 + 8 * Math.sin(u * 2.1), 2.6, [.75, .72, .68], .75 * e); }
    // the word of this morning: the rim of the sun, the horizon, the sun in the water
    if (r > AT.dawn + 8.3) {
      const s = smooth(span(r, AT.dawn + 8.3, AT.dawn + 9.6)); K.parts({ kind: 'star', n: 150, box: [430, HORIZON + 6, 850, 700], size: [1.4, 5], z: .6, near: 1, color: '#ffe2b0', color2: '#ff9a5a', a: .7 * s, turn: 1.4, fade: 60, seed: 66 });
      const go = (k, l) => smoother(span(r, AT.yes + k * .72, AT.yes + k * .72 + l)), one = go(0, .5), line = go(1, .34), two = go(2, .46), done = smooth(span(r, AT.yes + 1.9, AT.yes + 3.4));
      if (one > 0) { const u = K.use('yes', true), hit = [0, .72, 1.44].reduce((m, d) => m + Math.exp(-Math.max(0, r - AT.yes - d - .3) * 3.2) * (r > AT.yes + d ? 1 : 0), 0); K.gl.uniform2fv(u.K, BAR); K.gl.uniform4f(u.s, one, line, two, 1 + .5 * hit * (1 - done) + .10 * Math.sin(t * 1.1)); K.gl.uniform4f(u.c, 0, 0, a, t); K.gl.drawArrays(K.gl.TRIANGLE_STRIP, 0, 4);
        const pen = (v, y) => { const w = 6.2832 * v, x = Math.sin(w), z = Math.cos(w), q = (1 / Math.hypot(x / RIM[0], z / RIM[1]) + HOLE) / 2; return [v, 640 - x * q, y - z * q]; };
        for (const [v, x, y] of [pen(one, 290), [line, mix(402, 876, line), 402], pen(two, LOW)]) if (v > 0 && v < 1) { K.glow(x, y, 18, [1, .95, .8], 1.6); K.glow(x, y, 80, [1, .62, .26], .8); } }
    }
  },
  text(K, S, a) {
    const r = K.r, { line, el, put, LUT } = K.words; if (!made) { made = CUES.map(c => { const box = el('div', 'cue' + (c.sans ? ' sans' : ''), K.dom), font = c.sans ? K.words.S500(c.size) : K.words.H(c.size); let at = c.at; const runs = c.lines.map((t, i) => { const u = line(K.q, box, t, { x: c.x ?? 640, y: c.y + i * (c.gap || c.size * 1.5), align: c.align || (c.x && c.x !== 640 ? 'left' : 'center'), font, size: c.size, lut: LUT.light[c.lut || 'ink'] }); u.cue = at; u.step = c.step || .035; at += u.c.length * u.step + (c.pause || 0); return u; }); return { c, box, runs, was: '' }; }); boxes = made.filter(m => m.c.row).map(m => { const u = m.runs[0], o = m.c.row; return [u.x, u.y, u.x + u.w, u.y, o.at, o.took]; }); }
    for (const m of made) { const u = out(m.c, r), on = r >= m.c.at - .05 && u < 1; put(m, m.box, on ? (1 - u) * a : 0, m.c.letter ? -26 * u : -6 * u); }
  }
};
