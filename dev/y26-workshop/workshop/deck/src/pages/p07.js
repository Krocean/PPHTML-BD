/* p07 : June. When the ball is in the net a wave runs through the stand: everybody lifts a red card. Then some of them are turned over, one after the other, and it is a sentence. */
import { WORDS } from '../words.js';
import { cue } from '../lantern.js';
const D = WORDS[7], C = 4, COLS = 138, ROWS = 25, X = 694, Y = 458, GOAL = cue(7, 'goal', 'cheer', 1.55), HEAD = '#version 300 es\nprecision highp float;precision highp int;\n';   // a card is 4 px of the picture; GOAL: seconds in the scene
const CARDS = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 B,L;out vec2 v;void main(){v=vec2((q.x*.5+.5)*B.z,(q.y*.5+.5)*(B.w+16.)-16.);vec2 p=B.xy+v-L.xy;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform sampler2D M;uniform vec4 s;out vec4 o;float h(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
void main(){float past=s.y-v.x/${COLS * C}.*.44;vec2 g=(v+vec2(0.,13.*sin(3.14159*clamp(past/.4,0.,1.))))/${C}.,c=floor(g),f=fract(g)-.5,n=vec2(${COLS}.,${ROWS}.);if(min(c.x,c.y)<0.||c.x>=n.x||c.y>=n.y){o=vec4(0.);return;}float a=h(c),b=h(c+77.),on=texelFetch(M,ivec2(c),0).r;vec2 e=min(c,n-1.-c);float have=step(a,clamp((min(e.x*.45,e.y)+.6)/3.2,0.,1.)),up=clamp((past-b*.07-.05*(1.-c.y/n.y))/.15,0.,1.)*(1.-clamp((s.w-c.x/n.x*.25-b*.06)/.2,0.,1.));have*=step(.02,up);
float late=.3+c.x/n.x*.55+b*.14+abs(c.y-n.y*.5)*.004,u=clamp((s.y-late)/.24,0.,1.),k=on*u,face=step(.5,k),open=max(abs(cos(3.14159*k)),.07)*up,stir=.5+.5*sin(s.z*(1.5+3.*a)+b*40.);
float m=smoothstep(.47,.36,abs(f.x))*smoothstep(open*.45+.06,open*.45-.05,abs(f.y+.04*stir));vec3 red=vec3(.64,.02,.04)*(.55+.6*b)*(.85+.3*stir),white=vec3(1.,.97,.93)*(.84+.2*a);vec3 k3=mix(red,white,face)*(.6+.4*open)+vec3(.5)*(1.-open)*step(.01,k)*step(k,.99);
k3*=.82+.26*(1.-c.y/n.y);float A=have*mix(.42*up,1.,m)*s.x;o=vec4(k3*m*have*s.x,A);}`];
/** seconds since the ball is in the net, and since the cards are put down again (below 0: they are not) */
const when = K => { const s = K.sceneAt(); if (!s) return [K.r - 2.4, -1]; if (s.name !== 'goal') return s.lap || s.i ? [9, -1] : [s.r - GOAL, -1]; return s.r >= GOAL ? [s.r - GOAL, -1] : s.lap || s.i ? [9, s.r - .1] : [-1, -1]; };
let tex = null, card = null, spots = null, who = null;
function letters(gl) {
  const k = 4, c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }), t = D.say.join(' '); c.width = COLS * k; c.height = ROWS * k; g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#fff'; g.font = `700 ${15 * k}px Sans`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, c.width / 2, c.height / 2 + k * .5);
  const d = g.getImageData(0, 0, c.width, c.height).data, out = new Uint8Array(COLS * ROWS); for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) { let s = 0; for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) s += d[((y * k + b) * c.width + x * k + a) * 4]; out[y * COLS + x] = s / k / k > 116 ? 255 : 0; }
  const w = s => g.measureText(s).width / k * C, x0 = X + COLS * C / 2 - w(t) / 2; spots = [...t].map((ch, i) => ch === ' ' ? null : [x0 + w(t.slice(0, i)) + w(ch) / 2, Y + ROWS * C / 2, i / t.length * .1, 13]).filter(Boolean); c.width = c.height = 0;
  card = gl; tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, COLS, ROWS, 0, gl.RED, gl.UNSIGNED_BYTE, out); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); for (const [a, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, v);
}
export default {
  programs: { cards: CARDS }, warm(K) { if ((!tex || card !== K.gl) && !K.gl.isContextLost()) letters(K.gl); }, forget() { tex = null; },
  live(K, S, a) { const { gl } = K; if (!tex || card !== gl) letters(gl); const u = K.use('cards', true), [t, turn] = when(K), back = K.away < 0 ? turn : K.away * 3.4, l = K.lean; K.tex(u.M, 0, tex); gl.uniform4f(u.B, X, Y, COLS * C, ROWS * C); gl.uniform4f(u.L, -l[0] * .12, -l[1] * .12, 0, 0); gl.uniform4f(u.s, a * K.smooth(K.span(K.r, -.2, .5)), t, S.time, back); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); },
  text(K, S, a) {
    const { line, el, LUT, S500, put, WHO } = K.words, [t] = when(K); if (!who) { who = el('div', 'who', K.dom); const u = line(K.q, who, D.who, { x: 1236, y: Y + ROWS * C + 21, align: 'right', font: S500(WHO), size: WHO, lut: LUT.light.quiet }); u.cue = -9; K.q.mark = { at: [], runs: [], lit: 1e9, cold: true }; }
    K.q.mark.at = spots || []; K.q.mark.lit = t > 1.4 ? 0 : 1e9; put(who, who, Math.min(a, K.gone) * K.smooth(K.span(t, 1.2, 1.6)));
  }
};
