/* p03 : February. What she said is cut into the wall of snow (it is a part of the picture). When the page has arrived a glowing point runs through the cuts in the order of the strokes, the snow in them glows, goes cold and stays dark (in a small picture the bare cuts could be read as 당시 instead of 다시);
 * when the page is left they glow once more, go with the wall as the camera leaves it, and every letter becomes embers. p03-ink.webp: left half = where the cuts are (and how far their light reaches), right half = when the light comes by. */
import { WORDS } from '../words.js';
const HEAD = '#version 300 es\nprecision highp float;precision highp int;\n', BOX = [926, 238, 354, 284], FROM = .45, TOOK = .55;
/** the middle of the six letters, and 24 places on the way of the light (tools: .build/ink3.py) */
const AT = [[1097.0, 354.0], [1189.8, 328.8], [975.8, 455.5], [1041.2, 453.8], [1124.2, 442.0], [1218.5, 434.5]], WAY = [[1072.0, 354.0], [1072.0, 375.5], [1112.0, 346.5], [1125.0, 349.5], [1163.0, 347.5], [1221.0, 293.0], [1209.5, 355.5], [968.5, 454.0], [992.0, 428.5], [978.5, 468.5], [985.0, 480.5], [986.0, 493.5], [1016.5, 462.0], [1042.5, 448.0], [1065.5, 455.0], [1089.0, 417.5], [1136.0, 409.5], [1138.5, 439.5], [1095.0, 480.0], [1140.0, 472.5], [1185.0, 431.0], [1188.0, 447.5], [1234.0, 425.5], [1252.5, 426.5]];
/** how the camera of the film t04 leaves the pipe (a tube of 7 m), every 1/30 s: length of the lens in pixels, where it stands (y, z), where its axis lies in the picture, how far it has turned (scenes/try/wall3.py) */
const CAM = [[853.3333,-0,-4.5,640,539.7143,0],[852.3106,0.0413,-4.4773,639.7324,538.9475,0.0014],[849.3714,0.1596,-4.4214,638.8848,537.115,0.006],[844.7095,0.3456,-4.3334,637.409,534.204,0.0142],[838.5186,0.59,-4.2124,635.2899,530.0818,0.0268],[830.9923,0.8831,-4.0571,632.5567,524.5967,0.0441],[822.3244,1.2157,-3.8671,629.2947,517.6105,0.0668],[812.7086,1.5784,-3.6431,625.6536,509.0254,0.0953],[802.3385,1.9623,-3.3874,621.8513,498.8098,0.1303],[791.4078,2.3591,-3.1039,618.1687,487.0219,0.1723],[780.1103,2.7609,-2.7985,614.9343,473.8285,0.2218],[768.6396,3.1601,-2.4783,612.4975,459.5135,0.2794],[757.1895,3.5499,-2.152,611.193,444.4726,0.3456],[745.9535,3.9237,-1.8283,611.3357,429.2086,0.4205]];
const INK = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 quad;out vec2 p0;void main(){p0=quad.xy+(q*.5+.5)*quad.zw;gl_Position=vec4(p0.x/640.-1.,1.-p0.y/360.,0.,1.);}', HEAD + `in vec2 p0;uniform sampler2D A,Z;uniform vec4 box,T,L,C;uniform vec3 M;out vec4 o;
/** the place on the wall that is seen here, where it lies in the picture of the page at rest */
vec2 rest(vec2 q){vec2 d=q-M.xy;float c=cos(M.z),s=sin(M.z);d=vec2(d.x*c+d.y*s,-d.x*s+d.y*c)/C.x;vec2 k=vec2(d.x,-d.y);float A=max(dot(k,k),1e-6),B=C.z*k.y,w=(sqrt(max(B*B-A*(C.z*C.z-49.),0.))-B)/A,y=max(C.y+w,.1);return vec2(640.+853.3333*w*k.x/y,539.7143-853.3333*(C.z+w*k.y+4.5)/y);}
float h(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float n(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec2 v=C.x>0.?rest(p0):p0,u=v/vec2(1280.,720.);float z=textureLod(Z,u,0.).r;vec2 p=v+L.xy*(z-.4)*L.z;p=(p-box.xy)/box.zw;vec2 e=min(p,1.-p);if(e.x<0.||e.y<0.){o=vec4(0.);return;}
float x=textureLod(A,vec2(clamp(p.x,.002,.998)*.5,p.y),0.).r,s=textureLod(A,vec2(clamp(p.x,.002,.998)*.5+.5,p.y),0.).r,in_=smoothstep(.46,.78,x),halo=min(x*2.,1.)*smoothstep(0.,.05,min(e.x,e.y));
float a=T.x-${FROM}-${TOOK}*s,f=.82+.36*n(v*.11+vec2(0.,-T.w*1.7)),heat=smoothstep(-.025,.035,a)*(.72*exp(-max(a,0.)*3.4)+.28*exp(-max(a,0.)*1.15)),head=exp(-a*a*1500.);
if(T.y>=0.){float b=T.y-.02-.09*s;heat=max(heat,smoothstep(0.,.07,b)*exp(-max(b-.09,0.)*6.))*(1.-smoothstep(.34,.48,T.y));}
heat=clamp(heat*f,0.,1.);vec3 c=mix(vec3(.62,.075,.008),vec3(1.,.40,.07),smoothstep(.04,.42,heat));c=mix(c,vec3(1.,.84,.52),smoothstep(.5,1.,heat));
float k=smoothstep(0.,.30,heat),g=in_*k*.78,cold=smoothstep(.37,.58,x)*.86*(T.y>=0.?1.-smoothstep(0.,.18,T.y):smoothstep(.03,.4,a));o=vec4(c*(in_*k*1.05+halo*halo*heat*.42)+vec3(1.,.9,.7)*head*halo*.9+vec3(.03,.05,.105)*cold*(1.-g),g+cold*(1.-g))*T.z;}`];
let who = null;
/** the camera, so many seconds after the page was left */
const camAt = away => { const i = Math.min(CAM.length - 2, Math.max(0, Math.floor(away * 30))), f = away * 30 - i; return CAM[i].map((v, k) => v + (CAM[i + 1][k] - v) * f); };
export default {
  cam: camAt,
  programs: { carve: INK },
  live(K, S, a) {
    const t = K.still('p03-ink'), r = K.r, away = S.from === 3 && S.scene !== 3 && S.t < .5 ? S.t : -1; if (!t || r < FROM - .1 && a > .01) return;
    const u = K.use('carve', true), l = K.lean, d = K.deepOf(3); K.tex(u.A, 0, t); K.tex(u.Z, 1, d); K.gl.uniform4f(u.box, ...BOX); const c = camAt(away); K.gl.uniform4f(u.quad, ...(away < 0 ? BOX : [840, 200, 440, 520])); K.gl.uniform4f(u.C, away < 0 ? 0 : c[0], c[1], c[2], 0); K.gl.uniform3f(u.M, c[3], c[4], c[5]); K.gl.uniform4f(u.T, r, away, away < 0 ? a : Math.min(1, a * 1.6), S.time); const o = away < 0 ? 1 : 1 - K.smooth(K.span(away, 0, .07)); K.gl.uniform4f(u.L, l[0] * o, l[1] * o, d ? 1 : 0, 0); K.gl.drawArrays(K.gl.TRIANGLE_STRIP, 0, 4);
    if (away >= 0 || r < FROM || r > FROM + TOOK + 1.2) return; const LIFE = .8, trail = Array.from({ length: 24 }, (_, i) => { const w = (r - FROM - i / 23 * LIFE * 1.35) / TOOK, x = Math.min(22.99, Math.max(0, w * 23)), j = Math.floor(x), f = x - j; return [K.mix(WAY[j][0], WAY[j + 1][0], f), K.mix(WAY[j][1], WAY[j + 1][1], f), w > 0 && w < 1 ? 1 : 0]; });
    K.parts({ kind: 'ember', n: 90, trail, life: LIFE, v: [6, -26], g: 58, spread: 26, size: [1.2, 3.2], z: .8, near: 1, streak: .05, color: [1, .82, .46], color2: [1, .34, .07], a: .95 * a, seed: 61, rise: .03, fall: .3, hush: 0, swirl: 3 });
  },
  text(K, S, a) {
    const { line, el, LUT, S500, put, WHO } = K.words; if (!who) { const b = el('div', 'who', K.dom), u = line(K.q, b, WORDS[3].who, { x: 1234, y: 512, align: 'right', font: S500(WHO), size: WHO, lut: LUT.dark.say }); u.cue = FROM + TOOK + .1; u.step = .02; b.style.transformOrigin = '1234px 512px'; b.style.rotate = '-5deg'; who = b; K.q.mark = { at: AT.map(([x, y], i) => [x, y, i / 6 * .1, 15]), runs: [], lit: FROM + TOOK, cold: true }; }
    put(who, who, Math.min(a, K.gone));
  }
};
