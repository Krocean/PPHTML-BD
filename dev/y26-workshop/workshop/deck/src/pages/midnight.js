/* midnight.js : the last beats of the year, as large as the picture. The clock leaves its corner: .97, .98, .99, a held breath - and with the bell six zeros stand there. Each of them opens and is a circle of the year, January
 * to June; under them lie July to December; they part, and the twelve stand like the hours of a clock. At last they fall into the middle, one spark, and that is the flame of the lantern. All of it is a function of r (seconds since the page has arrived). */
import { clamp, mix, span, smooth, smoother } from 'kit/stage.js';
const HEAD = '#version 300 es\nprecision highp float;precision highp int;\n';
export const PROGRAMS = { mid: [HEAD + `layout(location=0) in vec2 q;uniform vec4 C,F;out vec2 p;void main(){vec2 m=vec2(F.x*(1.18+C.w)+F.y,(1.18+C.w)+F.y);p=q*m;vec2 v=C.xy+p*C.z;gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}`, HEAD + `in vec2 p;uniform sampler2D A;uniform vec4 C,F,G,I;out vec4 o;
/* C: x, y, px of one unit, half the width of the stroke (units); F: how far it has turned away (cosine), how far its light reaches (units), 0, 0; G: which numeral, how bright, how far its picture is open, how hot; I: which picture, the way of the glint, closer, aa */
float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,e=b-a;return length(q-e*clamp(dot(q,e)/dot(e,e),0.,1.));}
float arc(vec2 p,vec2 c,float r,float a,float b){vec2 q=p-c;float m=(a+b)*.5,h=(b-a)*.5,x=abs(mod(atan(q.y,q.x)-m+3.14159265,6.2831853)-3.14159265);return x<=h?abs(length(q)-r):min(length(q-r*vec2(cos(a),sin(a))),length(q-r*vec2(cos(b),sin(b))));}
float num(int k,vec2 p){
if(k==0)return abs(length(p)-1.);
if(k==2)return min(arc(p,vec2(0.,-.44),.56,3.23,7.039),min(seg(p,vec2(.408,-.056),vec2(-.60,1.)),seg(p,vec2(-.60,1.),vec2(.62,1.))));
if(k==3)return min(arc(p,vec2(-.02,-.53),.47,3.55,7.70),arc(p,vec2(0.,.47),.53,4.86,9.05));
if(k==5)return min(min(seg(p,vec2(-.42,-1.),vec2(.50,-1.)),seg(p,vec2(-.42,-1.),vec2(-.477,0.))),arc(p,vec2(-.03,.40),.60,3.871,8.90));
if(k==6)p=-p;
if(k==6||k==9)return min(abs(length(p-vec2(0.,-.42))-.58),seg(p,vec2(.508,-.141),vec2(-.12,1.)));
if(k==7)return min(seg(p,vec2(-.56,-1.),vec2(.56,-1.)),seg(p,vec2(.56,-1.),vec2(-.20,1.)));
if(k==8)return min(abs(length(p-vec2(0.,-.54))-.46),abs(length(p-vec2(0.,.46))-.54));
if(k==10)return min(length(p-vec2(0.,-.42)),length(p-vec2(0.,.42)));   /* the colon */
return length(p-vec2(0.,1.));}                                         /* the point */
void main(){vec2 u=vec2(p.x/F.x,p.y);int k=int(G.x+.5);
if(k==12){float x=(length(p)-1.)/C.w,b=x<0.?exp(x*.85):exp(-x*x*7.);o=vec4(mix(vec3(1.,.50,.18),vec3(1.,.80,.50),b*b)*b*G.y,0.);return;}   /* the wave of light that the bell sends out */
float w=C.w,d=num(k,u)-(k>9?w*1.25:w),aa=1.4/C.z,l=1.-smoothstep(-aa*.5,aa*.5,d),f=max(d,0.),in_=clamp(-d/w,0.,1.),r=length(u);
vec3 hot=mix(vec3(1.,.70,.34),vec3(1.,.975,.91),smoothstep(0.,.55,in_)),c=vec3(0.);float a=0.;
if(k==0&&G.z>0.){                                                     /* the picture in the zero opens like an eye */
float R=(1.-w*.4)*G.z,m=1.-smoothstep(R-aa,R+aa*.2,r);if(m>0.){vec2 e=u/(1.02*I.z);vec2 t=(vec2(mod(I.x,6.),floor(I.x/6.+.01))+.5+.5*e)/vec2(6.,2.);vec3 q=textureLod(A,t,0.).rgb;float s=length(u);q*=1.-.50*smoothstep(.72,1.,s);q+=vec3(1.,.72,.38)*exp(-(R-r)/.045)*.55*(1.-smoothstep(.9,1.,G.z));c=q*m;a=m;}}
float g=G.y,ang=atan(u.x,-u.y),run=exp(-abs(mod(ang-I.y+3.14159265,6.2831853)-3.14159265)*2.6);
vec3 glow=vec3(1.,.50,.17)*(exp(-f/.055)*.50+exp(-f/.20)*.26*G.w)*g*(1.-l)*(1.-smoothstep(F.y*.55,F.y,max(abs(p.x)-F.x*1.18,abs(p.y)-1.18)+0.));
if(k==0&&G.z>0.)glow*=mix(1.,.45,G.z);
vec3 line=hot*(g*.92+(k==0?run*G.z*.7:0.))*mix(vec3(1.),vec3(1.,.80,.50),.75*G.z*float(k==0)*(1.-.8*run));
o=vec4(mix(c,min(line,vec3(1.25)),l)+glow,mix(a,1.,l));}`] };
/** when: the clock leaves its corner; the beats; the bell; the zeros open; they turn; they fall into one spark */
export const T0 = 2.2, BEATS = [3.0, 3.72, 4.44], Y0 = 306;
const KEYS = '23:59:59.9', A = [122, 246, 337, 428, 552, 643, 734, 858, 940, 1031, 1155], B = [139, 313, 433, 553, 727, 847, 967, 1141], HIGH = 74, ROUND = 69.5;
/** the clock in the corner of the picture (style.css): the middle of every sign */
const CORNER = (() => { const o = []; let x = 1236 - 21 * (.64 * 8 + .3 * 3); for (const c of KEYS + '6') { const w = 21 * (/\d/.test(c) ? .64 : .3); o.push(x + w / 2); x += w; } return o; })();
const beat = (r, t) => r < t ? 0 : Math.exp(-(r - t) * 5.5), spring = (x, w = 13, z = .42) => x <= 0 ? 0 : 1 - Math.exp(-z * w * x) * (Math.cos(w * Math.sqrt(1 - z * z) * x) + z / Math.sqrt(1 - z * z) * Math.sin(w * Math.sqrt(1 - z * z) * x));
/** the clock of the snow: while the breath is held nothing falls */
export const held = (r, bell) => { const a = BEATS[2] + .06; return r < a ? r : r < bell ? a + .22 * (1 - Math.exp(-(r - a) / .22)) : r - (bell - a) + .22; };
/** the clock of the year: the middle of the picture, how far the months stand from it, how large they are. January stands at one, December at twelve */
const YEAR = [640, 360, 258, 57];
export function midnight(K, r, AT, a = 1) {
  const { gl } = K, { bell, fill, again, fold } = AT; if (r < T0 - .05 || r > fold + 1.1 || a <= .003) return; const u = K.use('mid', true); K.tex(u.A, 0, K.still('p13-year') || K.none);
  const one = (k, x, y, s, w, g, o = {}) => { if (s < .8 || g <= .003) return; const far = Math.min(1.5, (o.far ?? 62) / s); gl.uniform4f(u.C, x, y, s, w); gl.uniform4f(u.F, Math.max(.03, Math.abs(o.turn ?? 1)), far, 0, 0); gl.uniform4f(u.G, k, g * a, o.open || 0, o.hot ?? 1); gl.uniform4f(u.I, o.pic || 0, o.glint || 0, o.near || 1, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); K.draws++; };
  if (r < bell) {                                                       // 23:59:59.96 leaves the corner and becomes as wide as the picture
    const n = r < BEATS[0] ? 6 : r < BEATS[1] ? 7 : r < BEATS[2] ? 8 : 9, p = BEATS.reduce((m, t) => m + beat(r, t), 0), hold = smooth(span(r, BEATS[2] + .1, bell - .06)), z = 1 + .035 * p + .035 * hold;
    [...KEYS + n].forEach((c, i) => { const e = smoother(span(r, T0 + (10 - i) * .022, T0 + .56 + (10 - i) * .022)), x = mix(CORNER[i], A[i], e), y = mix(49.75, Y0, e) - 46 * Math.sin(Math.PI * e) * (1 - e), s = 6.4 * Math.pow(HIGH / 6.4, e); one(c === ':' ? 10 : c === '.' ? 11 : +c, 640 + (x - 640) * mix(1, z, e), Y0 + (y - Y0) * mix(1, z, e), s * mix(1, z, e), mix(.17, .125, e), smooth(span(r, T0 - .05, T0 + .05)) * (.98 + .5 * p - .22 * hold), { hot: .8 + 1.2 * p + .3 * hold }); });
    return;
  }
  const b = r - bell, hit = Math.exp(-b * 3.2), out = smooth(span(r, bell + .02, bell + .22)), row = j => [0, 1, 3, 4, 6, 7][j], away = smooth(span(r, again - .1, again + .35));
  const place = i => mix(A[i], B[i], spring(b - .012 * Math.abs(i - 3.5), 13, .74));
  if (b < 1.5) { const v = 1 - (1 - b / 1.5) ** 2.2; one(12, 640, Y0, 90 + 900 * v, .16 - .06 * v, .62 * (1 - v) ** 1.6 * smooth(clamp(b * 14)), { far: 1 }); }
  // where a month (0 .. 11) stands: in its zero, then at its hour, then in the middle
  const at = (m, q) => {
    // the row of January to June turns to the right like the hand of a clock, the row that lay under it to the left, and both bend: the right and the left half of the dial
    const j = m % 6, e = smoother(span(q, again, again + 1.1)), k = Math.pow(e, 1.5), g = span(q, fold, fold + .78), f = g * g * (1.5 - .5 * g), w = (m + 1) / 6 * Math.PI + .05 * Math.max(0, q - again - 1.05) + 4.4 * f * f, R = YEAR[2] * (1 - f), l = place(row(j)) - 640, o = Math.PI / 2 * e;
    return [640 + mix(l * Math.cos(o), R * Math.sin(w), k), mix(Y0 + 3.2 * Math.sin(q * 1.1 + j * .9) * smooth(span(q, fill, fill + .6)), 360, e) + mix(l * Math.sin(o) * (m < 6 ? 1 : -1), -R * Math.cos(w), k), mix(ROUND, YEAR[3], e) * Math.pow(1 - f, .85), e, f];
  };
  for (const i of [2, 5]) one(10, place(i), Y0, HIGH, .125, .8 * (1 - away), { hot: .7 + 1.6 * hit, far: 62 + 60 * hit });
  for (const m of [6, 7, 8, 9, 10, 11, 0, 1, 2, 3, 4, 5]) {             // the second half of the year lies under the first until they part
    const j = m % 6, open = smooth(span(r, fill + j * .095, fill + j * .095 + .50)), [x, y, s, e, f] = at(m, r); if (m > 5 && e <= 0) continue;
    const big = 1 + .10 * Math.exp(-b * 6) * smooth(b / .16), zero = s * mix(.50, 1, spring(b - .012 * Math.abs(row(j) - 3.5), 15, .5));   // small while they still stand close together: never a chain of rings
    one(0, x, y, (e > 0 ? s : zero) * big, mix(.125, .058, open), (.98 + 1.1 * hit + .5 * f) * (1 - smooth(span(f, .90, 1))), { hot: .7 + 1.6 * hit + .5 * f, open, pic: m, glint: r * 1.7 + m * .52, near: 1.10 - .08 * smooth(span(r, fill, fold)), far: 58 + 60 * hit });
  }
  // the hundredths fly apart
  if (b < 1.2) K.parts({ kind: 'ember', n: 260, at: [A[8], A[9], A[10]].flatMap(x => [[x, Y0 - 50, 46, 26], [x, Y0 + 40, 46, 26]]), burst: true, t: b, life: 1.1, v: [150, -40], g: 160, spread: 190, swirl: 14, size: [1.4, 5], z: .8, near: 1, streak: .04, color: [1, .86, .5], color2: [1, .30, .06], a: .95 * out * a, rise: .02, fall: .4, seed: 71, hush: 0 });
  // sparks: where they part, and behind them on their way into the middle
  for (const [t0, t1, n, k] of [[again, again + 1.1, 26, .8], [fold, fold + .8, 40, 1]]) if (r > t0 && r < t1 + .4) for (let m = 0; m < 12; m++) K.parts({ kind: 'ember', n, trail: Array.from({ length: 24 }, (_, h) => { const q = r - h / 23 * .45, [x, y] = at(m, q); return [x, y, q > t0 && q < t1 ? 1 : 0]; }), life: .45, v: [0, 8], g: 30, spread: 30, size: [1.3, 3.8], z: .9, near: 1, streak: .05, color: [1, .86, .55], color2: [1, .4, .1], a: .85 * k * a, seed: 72 + m, rise: .02, fall: .2, hush: 0, t: r + 40 });
}
