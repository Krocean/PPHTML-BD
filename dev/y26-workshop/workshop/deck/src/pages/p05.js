/* p05 : April. The road sign calls the wolf home, and when he sleeps it thanks him. Once in every round a light leaves the earth, flies behind the moon, is silent there for a second, and comes back. */
import { WORDS } from '../words.js';
import { cue } from '../lantern.js';
const D = WORDS[5], P = 3, COLS = 152, ROWS = 22, X = 706, Y = 446, EDGE = 6, X1 = X + COLS * P + 2 * EDGE, Y1 = Y + ROWS * P + 2 * EDGE, POSTS = [[770, 612], [1110, 582]], HEAD = '#version 300 es\nprecision highp float;precision highp int;\n';   // a dot of the sign is 3 px of the picture
const SIGN = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 box;out vec2 v;void main(){v=box.xy+(q*.5+.5)*box.zw;vec2 p=v+vec2(0.);gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform sampler2D M;uniform vec4 B,s,L;uniform vec4 post[2];uniform float off;out vec4 o;float h(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
void main(){vec2 p=v+L.xy;vec4 c=vec4(0.);for(int i=0;i<2;i++){float x=(p.x-post[i].x)/3.2,y=p.y;if(abs(x)<1.&&y>B.w-4.&&y<post[i].y){float a=smoothstep(1.,.7,abs(x))*smoothstep(post[i].y,post[i].y-7.,y);c=vec4(vec3(.03,.032,.04)+vec3(.42,.46,.54)*pow(max(-x,0.),2.)*.6,1.)*a;}}
vec2 e=min(p-B.xy,B.zw-p);float d=min(e.x,e.y),on=0.;vec2 g=(p-B.xy-${EDGE}.)/${P}.;vec3 amber=vec3(1.,.56,.09);
if(d>0.){vec3 k;if(d<${EDGE}.){float l=smoothstep(0.,2.,p.x-B.x)*0.;k=vec3(.05,.055,.065)+vec3(.30,.33,.40)*(smoothstep(3.,0.,p.x-B.x)+.7*smoothstep(2.5,0.,p.y-B.y))+vec3(.02)*step(${EDGE}.-1.5,d);k*=1.-.6*step(d,.8)*l;}
else{ivec2 i=ivec2(floor(g));vec2 f=fract(g)-.5;vec2 t=texelFetch(M,i,0).rg;float x=float(i.x)/${COLS}.+.05*h(vec2(i)),w=step(x,s.y),head=smoothstep(.05,0.,abs(x-s.y))*step(.001,s.y)*step(s.y,.999);on=mix(t.r,t.g,w)*(1.-step(x,s.w))*(.9+.1*h(vec2(i)+floor(s.z*20.)));on=max(on,head*.55);if(off>0.){float y=abs(g.y-${(ROWS / 2).toFixed(1)});on*=step(y,(1.-off*1.6)*${(ROWS / 2).toFixed(1)});on=max(on,smoothstep(1.3,.3,y)*1.5*smoothstep(.1,.5,off)*step(abs(g.x/${COLS}.-.5),.5*(1.-smoothstep(.55,1.,off))));}
float r=length(f),m=smoothstep(.50,.30,r);k=vec3(.007,.0075,.009)+m*(vec3(.040,.030,.018)+amber*on*1.35)+vec3(1.,.85,.5)*on*smoothstep(.30,.02,r)*.75;vec2 u=(g)/vec2(${COLS}.,${ROWS}.);vec2 b=textureLod(M,u,2.).rg;k+=amber*mix(b.r,b.g,w)*(1.-s.w)*.16;}
c=vec4(k,1.);}
else{vec2 q=max(max(B.xy-p,p-B.zw),0.);c.rgb+=amber*exp(-length(q)/30.)*.10*(1.-s.w)*(1.-c.a*.5);}
o=c*s.x;}`];
/* the wire fence he has come through: p05-f.webp, right in front of the camera, so it moves more than anything else. The film ends with the camera going through the hole in it: there it comes in, 7 times as large, and settles.
 * The colours of the picture are multiplied by its alpha already. The film into the next page has the fence in it */
const NET = [0, 222, 632, 720], HOLE = [306, 452], CAME = .47;
const FENCE = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 box;out vec2 v;void main(){v=box.xy+(q*.5+.5)*box.zw;gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform sampler2D F;uniform vec4 T,L;out vec4 o;
void main(){vec2 c=vec2(${HOLE}),p=c+(v-c)/T.x+L.xy;p=(p-vec2(${NET[0]}.,${NET[1]}.))/vec2(${NET[2] - NET[0]}.,${NET[3] - NET[1]}.);if(p.y<0.||p.x>1.){o=vec4(0.);return;}
vec4 k=texture(F,clamp(p,vec2(.0005,0.),vec2(1.,.9995)),T.z);o=vec4(min(k.rgb,k.a),k.a)*T.y;}`];
function net(K, S, a) {
  const t = K.still('p05-f'); if (!t) return; const r = K.r, here = S.scene === 5, e = K.smooth(K.span(r, -CAME, 0)), s = 1 / (.14 + .86 * e), k = here ? K.span(r, -CAME, .12 - CAME) : K.filmed(S) ? 1 - K.span(S.t, 0, .05) : a, l = K.lean, X = x => HOLE[0] + (x - HOLE[0]) * s, Y_ = y => HOLE[1] + (y - HOLE[1]) * s, x0 = Math.max(-1, X(NET[0] - 30)), x1 = Math.min(1281, X(NET[2] + 24)), y0 = Math.max(-1, Y_(NET[1] - 24)), y1 = Math.min(721, Y_(NET[3] + 30)); if (k <= .002) return;
  const u = K.use('fence', true); K.tex(u.F, 0, t); K.gl.uniform4f(u.box, x0, y0, x1 - x0, y1 - y0); K.gl.uniform4f(u.T, s, k, Math.log2(1 + 32 * (1 - e)), 0); K.gl.uniform4f(u.L, l[0] * 1.5, l[1] * 1.5, 0, 0); K.gl.drawArrays(K.gl.TRIANGLE_STRIP, 0, 4);
}
/* the little ship itself: a cone, a drum, four wings of sun cells spread like an X. c: where, its size in px and how much of it; d: the way it looks, how lit */
const SHIP = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 c,d;out vec2 v;void main(){v=q*30.;vec2 p=c.xy+vec2(v.x*d.x-v.y*d.y,v.x*d.y+v.y*d.x)*c.z;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}', HEAD + `in vec2 v;uniform vec4 c,d;out vec4 o;
float box(vec2 p,vec2 b){vec2 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,q.y),0.);}
void main(){float w=max(fwidth(v.x),.02),y=v.y,ay=abs(y);vec2 lamp=normalize(vec2(-.72*d.x-.69*d.y,.72*d.y-.69*d.x));float side=clamp(.62+.55*lamp.y*y/6.,.12,1.25);vec4 k=vec4(0.);
float bell=max(abs(v.x+13.)-2.4,ay-(2.6+.36*(-11.-v.x)));k=mix(k,vec4(vec3(.16,.17,.20)*side,1.),clamp(.5-bell/w,0.,1.));
for(int i=0;i<2;i++){float s=i==0?1.:-1.;vec2 p=vec2(v.x+6.,(y*s)-16.);p=vec2(p.x+p.y*.30,p.y);float b=box(p,vec2(3.3,10.2)),cell=smoothstep(.0,.55,abs(fract(p.y/3.4)-.5)*3.4-.25)*smoothstep(0.,.5,abs(p.x)-.12),sun=.75+.45*s*lamp.y;k=mix(k,vec4(mix(vec3(.75,.80,.95),vec3(.07,.13,.36),cell)*sun*1.25,1.),clamp(.5-b/w,0.,1.));float arm=box(vec2(v.x+5.6,y*s-5.2),vec2(.7,1.6));k=mix(k,vec4(vec3(.6,.62,.68)*sun,1.),clamp(.5-arm/w,0.,1.));}
float drum=box(vec2(v.x+5.,y),vec2(6.2,5.0));k=mix(k,vec4((vec3(.80,.81,.85)-.45*(1.-smoothstep(.5,1.1,abs(v.x+3.2)))-.35*(1.-smoothstep(.4,.9,abs(v.x+9.)))) *side,1.),clamp(.5-drum/w,0.,1.));
float e=clamp((v.x-1.2)/10.6,0.,1.),cone=max(max(1.2-v.x,v.x-11.8),ay-mix(6.6,2.3,e));k=mix(k,vec4((vec3(.96,.94,.90)-.55*(1.-smoothstep(.45,.95,length(vec2((v.x-5.6)*1.,ay-2.1)))))*side*1.08,1.),clamp(.5-cone/w,0.,1.));
o=vec4(k.rgb*d.z,k.a)*c.w;}`];
/** the way of the light: out along the right limb of the moon and behind it, in over the top of it and round the earth. The third number: is it to be seen */
const OUT_ = [[738, 86], [722, 82], [706, 98], [708, 138], [726, 188], [744, 242], [751, 300], [746, 358], [730, 412], [704, 462]], IN_ = [[492, 96], [520, 72], [556, 54], [606, 46], [660, 56], [710, 90], [748, 116], [770, 98], [760, 72], [738, 86]];
const along = (l, u) => { const x = Math.min(l.length - 1.001, Math.max(0, u * (l.length - 1))), i = Math.floor(x), f = x - i, q = k => l[Math.min(l.length - 1, Math.max(0, i + k))], c = j => { const [a, b, d, e] = [q(-1)[j], q(0)[j], q(1)[j], q(2)[j]]; return b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - e + f * (3 * (b - d) + e - a))); }; return [c(0), c(1)]; };
const hidden = p => Math.hypot(p[0] - 430, p[1] - 350) < 316;
const AWAY = 1.35, BACK = 2.0, HERE = 3.35;   // seconds: it goes behind the moon, it comes out again, it is at home
const where = t => t < AWAY ? along(OUT_, (Math.max(0, t) / AWAY) ** 1.25) : along(IN_, 1 - (1 - Math.min(1, (t - BACK) / (HERE - BACK))) ** 1.5), light = t => { if (t < 0 || t > HERE || t >= AWAY && t < BACK) return null; const p = where(t); return hidden(p) ? null : p; };
let tex = null, card = null, spots = null, who = null;
/** a line of the sign, dot by dot */
function dots(gl) {
  const k = 4, c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = COLS * k; c.height = ROWS * k; g.font = `700 ${17 * k}px Sans`; const font = `700 ${(17 * k * Math.min(.95, (COLS - 8) * k / Math.max(...D.say.map(t => g.measureText(t).width)))).toFixed(1)}px Sans`, out = new Uint8Array(COLS * ROWS * 2);
  D.say.forEach((t, j) => { g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = '#fff'; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, c.width / 2, c.height / 2 + k * .7); const d = g.getImageData(0, 0, c.width, c.height).data; for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) { let s = 0; for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) s += d[((y * k + b) * c.width + x * k + a) * 4]; out[(y * COLS + x) * 2 + j] = s / k / k > 118 ? 255 : 0; } });
  const w = s => g.measureText(s).width / k * P, all = D.say[1], x0 = (X + X1) / 2 - w(all) / 2, from = all.indexOf(D.mark); spots = [...D.mark].map((ch, i) => ch === ' ' ? null : [x0 + w(all.slice(0, from + i)) + w(ch) / 2, (Y + Y1) / 2, i / D.mark.length * .1, 13]).filter(Boolean); c.width = c.height = 0;
  card = gl; tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, COLS, ROWS, 0, gl.RG, gl.UNSIGNED_BYTE, out); gl.generateMipmap(gl.TEXTURE_2D); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); for (const [a, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, v);
}
/** 0: come back, 1: thank you, as soon as he is at home in his scene */
const HOME = cue(5, 'wolf', 'home', 2.7), thanks = (K, r) => { const s = K.sceneAt(r); return !s ? K.span(r, 2.2, 2.7) : r < 1 || s.name === 'wolf' && s.r < 0 ? 0 : s.name === 'moon' || s.name === 'toilet' ? 1 : K.span(s.r, HOME, HOME + .5); };
export default {
  uses: ['glow'], programs: { sign: SIGN, fence: FENCE, ship: SHIP }, warm(K) { if ((!tex || card !== K.gl) && !K.gl.isContextLost()) dots(K.gl); }, forget() { tex = null; },
  /** how bright the ring of grains is meanwhile: when the light is behind the moon it is quiet everywhere */
  hush: s => { const k = (a, b) => Math.min(1, Math.max(0, (s.r - a) / (b - a))); return 1 - .7 * k(0, .3) - .24 * k(1.2, 1.45) + .24 * k(1.95, 2.1) + .7 * k(3.25, 3.55); },
  /** the sign stands in front of the rim of the moon */
  front(K, S, a) {
    net(K, S, a); const { gl } = K, r = K.r; if (!tex || card !== gl) dots(gl); const u = K.use('sign', true), l = K.lean, on = K.smooth(K.span(r, .1, .5)); K.tex(u.M, 0, tex); gl.uniform4f(u.box, X - 60, Y - 60, X1 - X + 120, 240); gl.uniform4f(u.B, X, Y, X1, Y1); gl.uniform4f(u.s, a, thanks(K, r) * 1.06, S.time, 1.06 * (1 - on)); gl.uniform4f(u.L, l[0] * .35, l[1] * .35, 0, 0); gl.uniform1f(u.off, K.away < 0 ? 0 : K.span(K.away, 0, .17)); gl.uniform4fv(u.post, [...POSTS[0], 0, 0, ...POSTS[1], 0, 0]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  },
  live(K, S, a) {
    const s = K.sceneAt(); if (!s || s.name !== 'moon' || s.r < 0) return; const t = s.r, p = light(t), trail = Array.from({ length: 24 }, (_, i) => { const q = light(t - i / 23 * 1.5); return q ? [q[0], q[1], 1] : [0, 0, 0]; });
    K.parts({ kind: 'dot', n: 1500, trail, life: 1.5 / 1.35, v: [0, 0], spread: 0, size: [1.7, 2.8], z: .5, near: 1, color: [1, .95, .84], color2: [.7, .85, 1], a: .9 * a, seed: 51, rise: .01, fall: .1, hush: 0, swirl: .5 });
    if (p) {
      const q = where(t + .02), o = where(t - .02), g = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1, far = Math.min(1, Math.hypot(p[0] - 738, p[1] - 86) / 150), z = .30 + .78 * far, dx = (q[0] - o[0]) / g, dy = (q[1] - o[1]) / g, u = K.use('ship', true); K.glow(p[0], p[1], 64, [.72, .86, 1], .46 * a); K.glow(p[0] - dx * 15 * z, p[1] - dy * 15 * z, 13, [1, .92, .8], 1.3 * a);
      K.use('ship', true); K.gl.uniform4f(u.c, p[0], p[1], z, a * Math.min(1, t / .12)); K.gl.uniform4f(u.d, dx, dy, 1, 0); K.gl.drawArrays(K.gl.TRIANGLE_STRIP, 0, 4);
    }
    for (const [at, x, y] of [[BACK + .1, 540, 58], [HERE, 738, 86]]) { const w = t - at; if (w > 0) { K.glow(x, y, 26 + 90 * w, [.85, .93, 1], 1.1 * Math.exp(-w * 7) * a); } }
  },
  text(K, S, a) {
    const { line, el, LUT, S500, put, WHO } = K.words; if (!who) { const b = el('div', 'who', K.dom), u = line(K.q, b, D.who, { x: 784, y: 550, font: S500(WHO), size: WHO, lut: LUT.light.quiet }); u.cue = 1; u.step = .02; who = b; K.q.mark = { at: spots || [], runs: [], lit: 0, cold: true }; }
    K.q.mark.at = spots || []; K.q.mark.lit = thanks(K, K.r) >= 1 ? 0 : 1e9; put(who, who, Math.min(a, K.gone));
  }
};
