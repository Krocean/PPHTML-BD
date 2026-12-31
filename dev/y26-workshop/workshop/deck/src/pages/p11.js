/* p11 : October. The rocket climbs: its flame trembles, the smoke rolls out under it, its light shivers on the wet square. The picture itself is the material: it is read again a little beside itself (two readings that relieve each other,
 * so that the smoke flows on and never jumps back), inside the stone ring only. */
const HEAD = '#version 300 es\nprecision highp float;precision highp int;\n';
const NOISE = 'float h1(float n){return fract(sin(n*127.1)*43758.5453);}float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f);}float h2(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}\n';
const PLUME = [HEAD + 'layout(location=0) in vec2 q;uniform vec4 box;out vec2 v;void main(){v=mix(box.xy,box.zw,q*.5+.5);gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);}', HEAD + NOISE + `in vec2 v;uniform sampler2D P,Z;uniform vec4 L;uniform float kind;out vec4 o;
/* L: how the picture leans (px), seconds, how much */
void main(){vec2 s=vec2(1280.,720.),u=v/s,k=L.xy/s;float z=textureLod(Z,u,0.).r,t=L.z,m;z=textureLod(Z,u+k*(z-.4),0.).r;vec2 b=v+L.xy*(z-.4);vec3 c;
float beat=n1(t*17.)*.6+n1(t*31.+7.)*.4;
if(kind<.5){                                                           /* the flame and the smoke: r is measured from the nozzle */
vec2 r=v-vec2(467.9,358.);float d=max(r.y,0.),w=9.+22.*smoothstep(46.,110.,d)+34.*smoothstep(96.,134.,d);
m=smoothstep(1.,7.,r.y)*(1.-smoothstep(w+2.,w*1.18+13.,abs(r.x)))*(1.-smoothstep(164.,169.5,length(v-vec2(468.,322.))));
float smoke=smoothstep(44.,84.,d);
vec2 flow=smoke*vec2(r.x*.46,17.-.07*d)+vec2((n2(vec2(v.x*.06,d*.045-t*.7))-.5)*9.*smoke,0.);                 /* px a second */
float a=fract(t/1.7),e=fract(t/1.7+.5),q=abs(a*2.-1.);
vec2 edge=vec2((n1(d*.13-t*24.+(r.x>0.?40.:0.))-.5)*3.4*smoothstep(3.,30.,d)*(1.-smoke),(n1(t*19.+3.)-.5)*2.2*(1.-smoke));
c=mix(textureLod(P,(b+edge-flow*(a-.5)*1.7)/s,0.).rgb,textureLod(P,(b+edge-flow*(e-.5)*1.7)/s,0.).rgb,q);
float core=exp(-r.x*r.x/90.)*(1.-smoke),lick=n2(vec2(r.x*.30,d*.07-t*21.));
c*=mix(vec3(1.),vec3(1.,.74,.40),clamp(core*(smoothstep(.30,.85,lick)*.85+.15*(1.-beat))*(.35+.65*smoothstep(8.,60.,d)),0.,1.));c*=1.-.10*smoke*(1.-beat)*(1.-smoothstep(60.,130.,d));
c+=vec3(1.,.62,.26)*exp(-r.x*r.x/260.)*(1.-smoothstep(40.,120.,d))*.10*(beat-.5);}
else{                                                                  /* its light on the water */
vec2 r=v-vec2(465.,648.);m=(1.-smoothstep(13.,30.,abs(r.x)))*(1.-smoothstep(34.,48.,abs(r.y)));
vec2 w=vec2((n1(v.y*.42-t*3.1)-.5)*7.+(n1(v.y*.9+t*4.3)-.5)*3.,(n1(v.y*.12+t*1.7)-.5)*2.);c=textureLod(P,(b+w)/s,0.).rgb*(1.-.16*(1.-beat))*.985;}
m*=L.w;o=vec4(clamp(c,0.,1.)*m,m);}`];
export default {
  programs: { plume: PLUME },
  live(K, S, a) {
    const p = K.plate(11), z = K.deepOf(11), k = a * K.smooth(K.span(K.r, .02, .45)); if (!p || !z || k <= .004) return;
    const u = K.use('plume', true), l = K.lean, gl = K.gl; K.tex(u.P, 0, p); K.tex(u.Z, 1, z);
    for (const [i, b] of [[405, 356, 531, 496], [432, 598, 498, 698]].entries()) { gl.uniform4f(u.box, ...b); gl.uniform4f(u.L, l[0], l[1], S.time % 600, k); gl.uniform1f(u.kind, i); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); K.draws++; }
  }
};
