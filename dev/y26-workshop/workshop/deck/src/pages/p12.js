/* p12 : November. A hand writes the sentence of the year into the box for it on the paper, stroke by stroke, in blue ballpoint. The ink lies on the ground: it leans with it, and the light of the picture falls on it. */
import { WORDS } from '../words.js';
const D = WORDS[12], BOX = [[202, 462], [515, 577], [448, 681], [108, 535]], LONG = 3.707, USED = .86, W = 1024, H = 320, SIZE = .36, STEP = .325, GAP = .17, LEFT = .13, LINES = [.285, .715];   // BOX: the inner corners of the wide box on the screen; LONG: how much wider than high it is on the paper; the last three in heights of the box
export const PEN = [.4, 3.4];   // when the hand begins to write, and for how long
/** strokes in a box of 1 x 1, in the order and direction of the hand; the same point twice is a corner */
const J = {
  ㄱ: [[[.04, .1], [.93, .06], [.93, .06], [.84, .5], [.52, 1]]], ㄴ: [[[.08, 0], [.1, .84], [.1, .84], [.5, .93], [1, .84]]], ㄷ: [[[.08, .08], [.94, .05]], [[.1, .08], [.09, .9], [.09, .9], [.52, .97], [1, .86]]],
  ㄹ: [[[.06, .08], [.9, .05], [.9, .05], [.86, .46], [.86, .46], [.1, .51], [.1, .51], [.08, .92], [.08, .92], [.5, .98], [1, .87]]], ㅂ: [[[.08, .02], [.13, .98]], [[.9, 0], [.87, .97]], [[.12, .5], [.88, .47]], [[.14, .95], [.86, .94]]],
  ㅅ: [[[.55, 0], [.42, .5], [.02, 1]], [[.48, .4], [.7, .72], [1, .98]]], ㅇ: [[[.58, .02], [.2, .12], [.02, .52], [.22, .93], [.62, .97], [.95, .66], [.9, .24], [.55, .03], [.42, .05]]], ㅌ: [[[.08, .06], [.92, .02]], [[.1, .5], [.84, .46]], [[.08, .06], [.07, .92], [.07, .92], [.5, .98], [1, .88]]],
  ㅍ: [[[.02, .08], [.98, .04]], [[.3, .1], [.35, .88]], [[.72, .08], [.66, .88]], [[0, .96], [1, .9]]], ㅎ: [[[.36, 0], [.62, .05]], [[.04, .28], [.96, .23]], [[.55, .43], [.26, .5], [.14, .74], [.32, .97], [.66, .97], [.86, .74], [.74, .48], [.5, .43]]],
  ㅏ: [[[.28, 0], [.33, .5], [.32, 1]], [[.34, .47], [1, .43]]], ㅓ: [[[0, .47], [.6, .43]], [[.64, 0], [.68, .5], [.67, 1]]], ㅣ: [[[.45, 0], [.52, .5], [.5, 1]]], ㅡ: [[[0, .55], [.5, .47], [1, .45]]], ㅗ: [[[.5, 0], [.49, .82]], [[0, .93], [.5, .87], [1, .85]]]
};
/** where they stand in the letters: [stroke set, left, top, right, bottom] of 100 x 100 */
const L = {
  끝: [['ㄱ', 12, 6, 44, 34], ['ㄱ', 50, 5, 82, 34], ['ㅡ', 4, 42, 96, 50], ['ㅌ', 20, 60, 84, 98]], 없: [['ㅇ', 6, 8, 42, 48], ['ㅓ', 46, 2, 86, 56], ['ㅂ', 10, 62, 46, 98], ['ㅅ', 52, 62, 94, 98]], 이: [['ㅇ', 8, 22, 54, 78], ['ㅣ', 70, 2, 90, 99]],
  높: [['ㄴ', 20, 4, 82, 28], ['ㅗ', 4, 22, 96, 54], ['ㅍ', 14, 62, 88, 98]], 은: [['ㅇ', 28, 2, 72, 40], ['ㅡ', 4, 50, 96, 58], ['ㄴ', 18, 66, 86, 97]], 하: [['ㅎ', 4, 10, 58, 90], ['ㅏ', 64, 2, 98, 99]], 늘: [['ㄴ', 20, 4, 82, 27], ['ㅡ', 4, 38, 96, 46], ['ㄹ', 18, 55, 84, 98]], 로: [['ㄹ', 20, 8, 80, 54], ['ㅗ', 2, 56, 98, 92]],
  한: [['ㅎ', 4, 2, 56, 60], ['ㅏ', 64, 0, 96, 62], ['ㄴ', 18, 66, 90, 97]], 넓: [['ㄴ', 6, 10, 46, 46], ['ㅓ', 44, 2, 86, 54], ['ㄹ', 6, 60, 48, 98], ['ㅂ', 56, 61, 94, 98]], 바: [['ㅂ', 6, 16, 52, 82], ['ㅏ', 64, 2, 98, 99]], 다: [['ㄷ', 6, 18, 56, 80], ['ㅏ', 64, 2, 98, 99]]
};
const HEAD = '#version 300 es\nprecision highp float;precision highp int;\n', INK = [HEAD + 'layout(location=0) in vec2 q;out vec2 v;void main(){v=vec2(312.,572.)+q*vec2(216.,122.);gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform sampler2D M,Z;uniform mat3 G;uniform vec4 s;out vec4 o;
void main(){vec2 S=vec2(1280.,720.),u=v/S,e=min(v,S-v),k=s.zw/S*smoothstep(0.,80.,min(e.x,e.y));float z=textureLod(Z,u,0.).r;z=textureLod(Z,u+k*(z-.4),0.).r;vec3 h=G*vec3((u+k*(z-.4))*S,1.);vec2 p=h.xy/h.z;p.x/=${USED};if(min(p.x,p.y)<0.||max(p.x,p.y)>1.){o=vec4(.5);return;}
vec2 t=texture(M,p).rg;float w=t.g/max(t.r,.02),on=smoothstep(w-.002,w+.006,s.y),ink=min(t.r*1.15,1.)*on*s.x,wet=exp(-max(s.y-w,0.)*34.)*on;o=vec4(mix(vec3(1.),mix(vec3(.17,.20,.44),vec3(.05,.07,.26),wet),ink*.94)*.5,1.);}`];
/* the torn edge of the hole drinks the ink, beginning at the pen; and under the name of the month the paper has no print */
const SOAK = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 box;out vec2 v;void main(){v=mix(box.xy,box.zw,q*.5+.5);gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform sampler2D P,Z;uniform vec4 L;uniform float kind;out vec4 o;
void main(){vec2 s=vec2(1280.,720.),u=v/s,k=L.xy/s;float z=textureLod(Z,u,0.).r;z=textureLod(Z,u+k*(z-.4),0.).r;vec2 b=v+L.xy*(z-.4);
if(kind<.5){float m=(1.-smoothstep(.62,1.,length((v-vec2(86.,53.))/vec2(66.,34.))))*L.w;vec2 e=u-.5;o=vec4(textureLod(P,(b+vec2(0.,45.))/s,0.).rgb*(1.-.16*smoothstep(.16,.62,dot(e,e)*1.35))*m,m);return;}   /* (the corners of the picture are darker: gl.js) */
vec2 r=b-vec2(850.,390.);float l=length(r),a=abs(atan(r.y,r.x+.001));vec3 c=textureLod(P,b/s,0.).rgb;float w=dot(c,vec3(.3,.6,.1)),m=smoothstep(183.,187.,l)*(1.-smoothstep(200.,205.,l))*smoothstep(.20,.46,w)*smoothstep(0.,1.,L.z*4.4-a)*.88*L.w;
o=vec4(mix(vec3(.030,.026,.042),vec3(.225,.185,.175),smoothstep(.45,.95,w))*m,m);}`];
let tex = null, card = null, spots = null, who = null, G = null;
/** the plane of the box: unit square to the screen, and back */
function plane([[a, b], [c, d], [e, f], [g, h]]) {
  const x1 = c - e, x2 = g - e, sx = a - c + e - g, y1 = d - f, y2 = h - f, sy = b - d + f - h, q = x1 * y2 - x2 * y1, m = (sx * y2 - x2 * sy) / q, n = (x1 * sy - sx * y1) / q, A = c - a + m * c, B = g - a + n * g, C = a, E = d - b + m * d, F = h - b + n * h, I = b;
  return { to: (u, v) => { const w = m * u + n * v + 1; return [(A * u + B * v + C) / w, (E * u + F * v + I) / w]; }, back: [F - I * n, I * m - E, E * n - F * m, C * n - B, A - C * m, B * m - A * n, B * I - C * F, C * E - A * I, A * F - B * E] };   // (column by column)
}
/** the way of the pen: every stroke a list of [x, y, when], when in units of the pen's way; `long` is the end of the last one */
export function strokes() {
  let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647 - .5, unit = H, all = [], spots = [], G = plane(BOX); let clock = 0;
  D.say.forEach((t, j) => { let x = LEFT; for (const ch of t) { if (ch === ' ') { x += GAP; clock += 40; continue; } const k = SIZE * (.96 + .1 * rnd()), y = LINES[j] - k / 2 + .022 * rnd(), turn = .05 * rnd(); spots.push([...G.to((x + STEP / 2) / LONG, LINES[j]), spots.length * .012, 11]);
    for (const [part, a, b, c, d] of L[ch]) for (const stroke of J[part]) { const P = stroke.map(([u, v]) => [a + (c - a) * u, b + (d - b) * v]); for (let i = 0; i < P.length; i++) { if (i && P[i - 1].u === stroke[i][0] && P[i - 1].v === stroke[i][1]) { P[i][0] = P[i - 1][0]; P[i][1] = P[i - 1][1]; } else { P[i][0] += 3.2 * rnd(); P[i][1] += 3.2 * rnd(); } P[i].u = stroke[i][0]; P[i].v = stroke[i][1]; }
      const Q = P.map(([u, v]) => { u -= 50; v -= 50; return [(x + (u + 50 - v * .07) / 100 * STEP * .93 - v * turn / 100 * k) * unit, (y + (v + 50 + u * turn) / 100 * k) * unit]; }), way = [], at = i => Q[Math.min(Q.length - 1, Math.max(0, i))];
      for (let i = 0; i < Q.length - 1; i++) for (let n = 0; n < 9; n++) { const f = n / 9, [p, q, r, s] = [at(i - 1), at(i), at(i + 1), at(i + 2)]; way.push([0, 1].map(c => q[c] + .5 * f * (r[c] - p[c] + f * (2 * p[c] - 5 * q[c] + 4 * r[c] - s[c] + f * (3 * (q[c] - r[c]) + s[c] - p[c]))))); } way.push(at(Q.length - 1));
      const from = clock; way.forEach((p, i) => { if (i) clock += Math.hypot(p[0] - way[i - 1][0], p[1] - way[i - 1][1]); p[2] = clock; }); all.push(way); clock += 16 + (clock - from) * .06; } x += STEP; clock += 10; } clock += 90; });
  return { all, spots, G, long: clock - 100 };
}
/** both lines, once: red: is there ink, green: ink x when it is written (0..1) */
function write(gl) {
  const w = strokes(), { all, long } = w; spots = w.spots; G = w.G;
  const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }), out = new Uint8Array(W * H * 2); c.width = W; c.height = H; g.lineCap = 'round'; g.setTransform(W / (LONG * USED * H), 0, 0, 1, 0, 0);
  for (const way of all.reverse()) for (let i = way.length - 1; i > 0; i--) { const u = i / way.length; g.strokeStyle = `rgb(${Math.round(255 * Math.min(1, way[i][2] / long))},0,0)`; g.lineWidth = 7.8 * (.86 + .3 * Math.sin(3.1 * Math.min(1, u * 1.2 + .1)) - .22 * u * u); g.beginPath(); g.moveTo(way[i - 1][0], way[i - 1][1]); g.lineTo(way[i][0], way[i][1]); g.stroke(); }
  const d = g.getImageData(0, 0, W, H).data; c.width = c.height = 0; for (let i = 0; i < W * H; i++) { const a = d[i * 4 + 3]; out[i * 2] = a; out[i * 2 + 1] = d[i * 4] * a / 255; }
  card = gl; tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, W, H, 0, gl.RG, gl.UNSIGNED_BYTE, out); gl.generateMipmap(gl.TEXTURE_2D); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); for (const [a, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, v);
}
export default {
  programs: { ink: INK, soak: SOAK }, warm(K) { if ((!tex || card !== K.gl) && !K.gl.isContextLost()) write(K.gl); }, forget() { tex = null; },
  live(K, S, a) { const { gl } = K; if (!tex || card !== gl) write(gl); const p = K.plate(12);
    if (p && K.r > .02) { const u = K.use('soak', true), l = K.lean, k = a * K.smooth(K.span(K.r, .02, .4)); K.tex(u.P, 0, p); K.tex(u.Z, 1, K.z); for (const [i, b] of [[18, 16, 154, 90], [640, 180, 1060, 600]].entries()) { gl.uniform4f(u.box, ...b); gl.uniform4f(u.L, l[0], l[1], K.smooth(K.span(K.r, .15, 1.9)), k); gl.uniform1f(u.kind, i); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); K.draws++; } }
    const u = K.use('ink', 2), l = K.lean; K.tex(u.M, 0, tex); K.tex(u.Z, 1, K.z); gl.uniformMatrix3fv(u.G, false, G.back); gl.uniform4f(u.s, K.away < 0 ? a : 1 - K.smooth(K.span(K.away, 0, .13)), K.span(K.r, PEN[0], PEN[0] + PEN[1]) * 1.02, l[0], l[1]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); },
  text(K, S, a) {
    const { line, el, LUT, S500, put, WHO } = K.words; if (!who) { who = el('div', 'who', K.dom); const u = line(K.q, who, D.who, { x: 60, y: 654, font: S500(WHO), size: WHO, lut: LUT.dark.say }); u.cue = -9; K.q.mark = { at: [], runs: [], lit: 0, cold: true }; }
    K.q.mark.at = spots || []; K.q.mark.lit = K.r > PEN[0] + PEN[1] * .5 ? 0 : 1e9; put(who, who, Math.min(a, K.gone) * K.smooth(K.span(K.r, 1, 1.6)));
  }
};
