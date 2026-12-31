/* p06 : May. The girl shouts, and the shout springs out of her mouth: big, then smaller, then smaller still, and the propeller sends it back in rings. Then the word stays where it is. */
import { WORDS } from '../words.js';
import { cue } from '../lantern.js';
const D = WORDS[6], ECHO = [[0, 1], [.62, .62], [1.24, .36]];   // when a call into the propeller comes back, and how loud
const SHOUT = cue(6, 'yaho', 'yaho', 1.62), MOUTH = [285, 172], BIG = 96, SMALL = 72, PLACE = [56, 495], FAR = [[.36, 60, 640, 420, .85], [.74, 30, 752, 392, .7]], RINGS = [322, 415, 525, 655];   // SHOUT: seconds in the scene; FAR: only the end of the shout comes back: when, how large, where, how bright
const HEAD = '#version 300 es\nprecision highp float;\n', WAVE = [HEAD + 'layout(location=0) in vec2 q;out vec2 v;void main(){v=vec2(q.x+1.,q.y+1.)*vec2(310.,360.);gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform vec4 C,R,s;out vec4 o;void main(){float d=length(v-C.xy),l=0.;for(int i=0;i<4;i++){float u=(s.x-.16-.2*float(i))/1.5;if(u>0.&&u<1.){float x=d-R[i]-26.*u;l+=smoothstep(0.,.1,u)*pow(1.-u,1.6)*(1.-.2*float(i))*(exp(-x*x/3.2)+.30*max(0.,exp(-abs(x)/11.)-.02));}}
o=vec4(vec3(1.,.78,.42)*l*s.y*(1.-smoothstep(470.,620.,v.x))*smoothstep(0.,90.,v.y)*(1.-smoothstep(350.,425.,v.y)),0.);}`];
/** seconds since the last shout; below 0: not yet. again: she is about to shout once more */
const since = K => { const s = K.sceneAt(); if (!s) return { t: K.r - 2.2, again: 1 }; if (s.name === 'yaho') return { t: s.r < SHOUT && (s.lap || s.i) ? 9 : s.r - SHOUT, again: s.lap || s.i ? K.smooth(K.span(s.r, SHOUT, SHOUT - .16)) : 1 }; return { t: 9, again: 1 }; };
let words = null;
export default {
  uses: ['glow'], programs: { wave: WAVE },
  live(K, S, a) { const { t } = since(K); if (t < 0 || t > 2.4) return; const { gl } = K, u = K.use('wave', true); gl.uniform4f(u.C, K.C[0], K.C[1], 0, 0); gl.uniform4f(u.R, ...RINGS); gl.uniform4f(u.s, t, .85 * a, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); },
  text(K, S, a, away) {
    const { line, marks, el, LUT, H, S500, wide, WHO } = K.words, r = K.r, lut = LUT.light;
    if (!words) {
      const one = (t, size, x, y) => { const box = el('div', 'cue', K.dom), u = line(K.q, box, t, { x, y, font: H(size), size, align: 'center', lut: lut.say }); u.cue = -9; box.style.transformOrigin = `${x}px ${y}px`; return { box, u, x, y, was: '' }; }, w = wide(D.say[0], H(BIG)), main = one(D.say[0], BIG, PLACE[0] + w / 2, PLACE[1]);
      const c = el('div', 'who', K.dom), n = line(K.q, c, D.who, { x: PLACE[0] + 3, y: PLACE[1] + 60, font: S500(WHO), size: WHO, lut: lut.quiet }); n.cue = -9; words = { main, w, far: FAR.map(([, size, x, y]) => one(D.echo, size, x, y)), who: c, k: SMALL / BIG };
      const m = main.u, x0 = PLACE[0]; K.q.mark = { ...marks(K.q, [m]), lit: 0 }; K.q.mark.at.forEach(p => { p[0] = x0 + (p[0] - m.x) * words.k; p[3] *= words.k; });
    }
    const { t, again } = since(K), { main, far, k, w } = words, pop = 1 - Math.pow(1 - K.span(t, 0, .26), 3), over = 1 + .12 * Math.sin(3.1416 * K.span(t, .12, .42)), rest = K.smooth(K.span(t, 1.15, 1.65)), size = K.mix(K.mix(.12, 1, pop) * over, k, rest), x = K.mix(K.mix(MOUTH[0], main.x + 30, pop), PLACE[0] + w * k / 2, rest), y = K.mix(MOUTH[1], main.y, pop);
    const set = (o, op, tr) => { const key = op.toFixed(3) + tr; if (o.was !== key) { o.was = key; o.box.style.opacity = op; o.box.style.transform = tr; } }; K.q.mark.lit = t >= 1.65 ? 0 : 1e9; const gone = away >= 0 && t < 1.65 ? a : 1;
    set(main, t < 0 ? 0 : K.span(t, 0, .05) * again * gone * (away >= 0 && !(S.dir > 0) ? a : 1), `translate(${(x - main.x).toFixed(1)}px,${(y - main.y).toFixed(1)}px) scale(${size.toFixed(4)})`);
    far.forEach((o, i) => { const q = t - FAR[i][0], u = K.span(q, 0, .3); set(o, q < 0 || q > .95 ? 0 : FAR[i][4] * K.span(q, 0, .06) * (1 - K.smooth(K.span(q, .35, .95))) * a, `translate(${((1 - u) * (1 - u) * -64 + q * 20).toFixed(1)}px,${((1 - u) * (1 - u) * 18 - q * 6).toFixed(1)}px) scale(${(1.12 - .24 * K.span(q, 0, .95)).toFixed(4)})`); });
    const seen = K.smooth(K.span(t, 1.45, 1.7)) * again * Math.min(a, K.gone); if (words.o !== seen) { words.o = seen; words.who.style.opacity = seen; }
  },
  tapSound: 's-yaho',
  /** a call into the propeller comes back three times: rings that run out of its hub, each one softer */
  tap(K, S, x, y, t) {
    const [cx, cy, r] = K.C; K.glow(x, y, 90, [1, .86, .55], .8 * Math.exp(-t * 6));
    for (const [d, k] of ECHO) { const u = (t - d) / 1.9; if (u <= 0 || u >= 1) continue; const e = 1 - (1 - u) ** 2.2, a = k * (1 - u) ** 1.4 * Math.min(1, u * 14);
      K.ring({ c: [cx, cy, 30 + (r + 620) * e], a: 1.5 * a, all: 2.4, dot: 0, tail: .01, soft: 1.5, color: [1, .84, .52] }); K.ring({ c: [cx, cy, 10 + (r + 590) * e], a: .7 * a, all: 1.6, dot: 0, tail: .01, soft: 2.2, color: [1, .55, .2] });
      K.glow(cx, cy, 380, [1, .7, .35], .22 * k * Math.exp(-(t - d) * 4)); K.parts({ kind: 'dust', n: 120, at: Array.from({ length: 16 }, (_, i) => { const w = i / 16 * 6.283, q = 30 + (r + 610) * e; return [cx + Math.sin(w) * q, cy - Math.cos(w) * q, 60, 60]; }), burst: true, t: t - d, life: 1.9, v: [0, -6], spread: 20, size: [1, 3], color: '#ffd9a0', a: .5 * a, seed: 75, hush: 0 }); }
  }
};
