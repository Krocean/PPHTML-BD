/* gl.js : the shaders, and the tools with which a page paints over its picture. Everything is told in px of the 1280x720 picture (y down), colours are 0..1 as on the screen and may be brighter than 1.
 * Every call is one draw call and a function of its numbers alone: nothing is kept from one picture to the next.
 *
 * tools(gl, more) -> { parts, rays, glow, ring, fire, line, sheet, pane, base }   (see README.md, "K"); more: programs of others ({ name: [vertex, fragment] }), made and warmed together with these */
const V = '#version 300 es\nprecision highp float;precision highp int;layout(location=0) in vec2 q;\n', F = '#version 300 es\nprecision highp float;precision highp int;out vec4 o;\n';
const AT = 'vec4 at(vec2 p){return vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}\n';
const RND = 'uvec3 pcg(uvec3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}\n';
const NOISE = 'float h1(float n){return fract(sin(n*127.1)*43758.5453);}float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f);}float h2(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}\n';

/* the picture itself: A below, B above it (cross-faded by w, or inside a circle), both leaning with their depth, then lens and film */
const BASE = [V + AT + 'out vec2 v;void main(){v=vec2(q.x+1.,1.-q.y)*vec2(640.,360.);gl_Position=vec4(q,0.,1.);}', F + NOISE + `in vec2 v;uniform sampler2D A,B,Za,Zb;uniform vec4 pa,pb,cut,lamp,tone,sh[4],sk;uniform float w,edge;
void veil(inout vec3 c,vec4 b,float k){if(k==0.)return;vec2 e=min(v-b.xy,b.zw-v);float m=smoothstep(-110.,70.,e.x)*smoothstep(-110.,70.,e.y)*k;c=m>0.?c*(1.-m*vec3(.72,1.,1.12)):mix(c,vec3(.94,.91,.85),-m);}
vec3 pic(sampler2D T,sampler2D Z,vec4 p,vec2 u){if(p.z>0.){vec2 e=min(u,1.-u)*vec2(1280.,720.),k=p.xy/vec2(1280.,720.)*smoothstep(0.,80.,min(e.x,e.y));float z=textureLod(Z,u,0.).r;z=textureLod(Z,u+k*(z-.4),0.).r;u+=k*(z-.4);}return textureLod(T,u,0.).rgb;}
void main(){vec2 u=v/vec2(1280.,720.);vec3 c;
if(cut.w>0.){vec2 r=v-cut.xy;float l=length(r),d=l-abs(cut.z),b=exp(-d*d/900.)*edge;vec2 k=u+r/max(l,1.)*b*.022;float m=smoothstep(cut.w,-cut.w,d);if(cut.z<0.)m=1.-m;c=mix(m<1.?pic(A,Za,pa,k):vec3(0.),m>0.?pic(B,Zb,pb,k):vec3(0.),m);c+=edge*(vec3(1.,.78,.5)*exp(-d*d/7.)*1.3+vec3(1.,.42,.12)*exp(-abs(d)/16.)*.5+vec3(.9,.25,.05)*exp(-abs(d)/70.)*.16);}
else c=w<=0.?pic(A,Za,pa,u):w>=1.?pic(B,Zb,pb,u):mix(pic(A,Za,pa,u),pic(B,Zb,pb,u),w);
if(lamp.w>0.){float d=length((v-lamp.xy)*vec2(1.,1.12)),n=n2(v*.012)*60.;n=max(smoothstep(lamp.z,lamp.z-lamp.w,d+n),0.);c*=n;}
veil(c,sh[0],sk.x);veil(c,sh[1],sk.y);veil(c,sh[2],sk.z);veil(c,sh[3],sk.w);
vec2 q=(v-vec2(640.,360.))/vec2(1280.,720.);c*=1.-tone.x*smoothstep(.16,.62,dot(q,q)*1.35);
float g=h2(v*1.7+tone.z*17.3)-.5,L=dot(c,vec3(.3,.6,.1));c+=g*(tone.y*(.35+L*(1.-L)*2.6)+.0045);o=vec4(max(c,0.)*tone.w,1.);}`];

/* particles. A place in a box for ever, or born, alive, gone; the numbers of one come out of its index */
const PART = [V + AT + RND + `uniform vec4 box,vel,air,siz,zz,tm,par,calm,c0,c1,P[24];uniform ivec4 kd;uniform sampler2D Z;out vec2 u;flat out vec4 col,r;flat out vec2 g;
vec3 rnd(uint a,uint b){return vec3(pcg(uvec3(a,b,uint(kd.y))))*(1./4294967295.);}
/* from A into F, slowly up and then faster and faster, in a bow */
vec2 way(vec2 A,vec2 F,vec2 r,float e){float E=pow(e,2.3);vec2 D=F-A;return A+D*E+vec2(-D.y,D.x)*(r.x-.5)*.7*sin(3.1416*E)-vec2(0.,26.+44.*r.y)*sin(3.1416*min(e*1.3,1.))*(1.-E);}
void main(){uint i=uint(gl_InstanceID);vec3 a=rnd(i,1u),b=rnd(i,2u);float z=mix(zz.x,zz.y,a.z),t=tm.x,near=mix(1.,zz.z,z),k=1.,G=b.x;vec2 p,m;
if(kd.w==2){vec4 h=P[int(i)%kd.z];float L=vel.w*(.72+.28*b.y),e=(t-h.z-b.x*.09)/L;k=step(0.,e)*step(e,1.);G=clamp(e,0.,1.);vec2 A=h.xy+(a.xy*2.-1.)*h.w;p=way(A,box.xy,b.zx,G);m=(way(A,box.xy,b.zx,G+.04)-p)/(.04*L);}
else if(vel.w>0.){bool one=kd.w==3;float L=vel.w*(.65+.7*b.x),c=one?t/L:t/L+b.y*7.,n=one?0.:floor(c);G=c-n;if(one)k=step(0.,G)*step(G,1.);float s=G*L;uint j=uint(int(n)&0xfffff);vec3 d=rnd(i,j+16u),e=rnd(i,j+2000016u);
if(kd.z>0){if(kd.w==1){float x=clamp(s/(vel.w*1.35),0.,1.)*float(kd.z-1);int f=min(int(x),kd.z-2);vec4 h=mix(P[f],P[f+1],x-float(f));p=h.xy;k*=h.z;}else{vec4 h=P[min(int(d.z*float(kd.z)),kd.z-1)];p=h.xy+(d.xy*2.-1.)*h.zw;}}else p=box.xy+d.xy*box.zw;
vec2 v0=vel.xy*near*(.6+.8*e.x)+(e.yz*2.-1.)*air.w;p+=v0*s+vec2(0.,.5*vel.z*s*s);m=v0+vec2(0.,vel.z*s);k*=smoothstep(0.,tm.z,G)*smoothstep(1.,tm.w,G);}
else{vec2 v0=vel.xy*near*(.6+.8*b.x)+(b.yz*2.-1.)*air.w;p=box.xy+mod(a.xy*box.zw+v0*t,box.zw);m=v0;}
if(air.x>0.){float f=6.2832*b.z;vec2 h=p*air.y;p+=air.x*near*vec2(sin(h.y+t*air.z+f)+.5*sin(h.y*2.3-t*air.z*1.7+f*3.),cos(h.x*1.2+t*air.z*.8+f)+.5*cos(h.x*2.1+t*air.z*1.3+f*2.));}
p-=par.xy*(z-.4);if(par.w>0.){vec2 e=min(p-box.xy,box.xy+box.zw-p);k*=smoothstep(0.,par.w,min(e.x,e.y));}
if(zz.w>0.){float s=textureLod(Z,p/vec2(1280.,720.),0.).r;k*=smoothstep(s-.05,s+.02,z);}
if(par.z>0.){vec2 e=min(p-calm.xy,calm.zw-p);k*=1.-par.z*smoothstep(-30.,40.,min(e.x,e.y));}
int K=kd.x;if(K==4)k*=.55+.45*sin(t*(1.+3.*b.y)+b.x*40.);if(K==7)k*=pow(max(0.,sin(t*(.5+.6*b.y)+b.x*40.)),3.);
float s=mix(siz.x,siz.y,b.z*b.z*b.z)*near;if(K==9)s*=.35+G*1.1;vec2 X=vec2(1.,0.);if(siz.z>0.)X=(m+vec2(1e-4))/max(length(m),1e-3);else if(K==3||K==6){float w=(b.y-.5)*5.*t+b.x*6.283;X=vec2(cos(w),sin(w));}
float flip=K==3||K==6?cos(t*(1.4+3.6*b.z)+a.x*40.):1.,lo=siz.z*length(m)*.5;vec2 Y=vec2(-X.y,X.x);col=mix(c0,c1,K==1?smoothstep(.1,.9,G):b.y);col.a*=k;r=vec4(a.xy,b.xy);g=vec2(G,flip);
if(col.a<.002){gl_Position=vec4(3.,3.,3.,1.);return;}u=q;float blur=1.+siz.w*abs(z-.5)*2.;r.w=siz.w>0.?blur:1.;s*=blur;col.a/=mix(1.,blur*blur,.75);gl_Position=at(p+X*q.x*(s+lo)+Y*q.y*s*(K==3||K==6?max(abs(flip),.08):1.));}`,
F + NOISE + `in vec2 u;flat in vec4 col,r;flat in vec2 g;uniform ivec4 kd;void main(){int K=kd.x;float d=length(u),a,s=0.;vec3 c=col.rgb;
if(K==0)a=max(0.,exp(-d*d*4.5)-.011);
else if(K==1){a=exp(-d*d*26.)*1.5+max(0.,exp(-d*3.4)-.034)*.55;c=mix(c,vec3(1.,.93,.8),exp(-d*d*40.)*(1.-g.x));}
else if(K==2){a=smoothstep(1.,.25,d);s=.85;}
else if(K==3){vec2 e=abs(u);a=smoothstep(1.,.86,max(e.x,e.y/.62));float l=abs(g.y);c*=.42+.75*l+1.6*pow(l,24.);s=1.;}
else if(K==4){a=exp(-d*d*60.)*1.4+max(0.,exp(-d*7.)-.001)*.5+(exp(-abs(u.x)*40.)*max(0.,1.-abs(u.y))+exp(-abs(u.y)*40.)*max(0.,1.-abs(u.x)))*.16*step(.6,r.x);}
else if(K==5){float e=smoothstep(1.,.2,abs(u.y))*smoothstep(1.,.3,abs(u.x));a=e*(.35+.65*smoothstep(.2,.9,u.x));s=.25;}
else if(K==6){vec2 p=vec2(u.x,u.y);float f=length(p-vec2(0.,.75)),h=atan(p.x,.75-p.y);a=smoothstep(1.42,1.36,f+.10*cos(h*14.)*.4+.16*exp(-h*h*90.))*smoothstep(1.02,.9,abs(h))*step(.12,f);a=max(a,smoothstep(.07,.03,abs(p.x))*step(p.y,1.)*step(.6,p.y));c*=(.55+.5*abs(g.y))*(.86+.14*cos(h*46.));s=1.;}
else if(K==7){a=exp(-d*d*50.)*1.5+max(0.,exp(-d*4.)-.018)*.6;}
else if(K==8){float n=n2(u*3.+r.xy*90.);a=smoothstep(.95,.35,d+n*.5);c*=.55+.9*n;s=.6;}
else if(K==9){float n=n2(u*2.2+r.xy*50.+g.x)*.6+n2(u*5.+r.yz*50.)*.4;a=smoothstep(1.,.1,d)*smoothstep(.25,.85,n);a*=a;s=.5;}
else{float e=smoothstep(1.,.9,d);a=e*(.4+.6*smoothstep(.55,.95,d));}
o=vec4(c*a*col.a,a*s*min(col.a,1.));}`];

/* the beam that runs round the circle */
const RING = [V + AT + 'uniform vec4 C,H;uniform vec4 par;uniform sampler2D Z;out vec2 v;flat out float vis;void main(){float n=float(gl_InstanceID)+q.x*.5+.5,a=n/144.*6.2831853;vec2 d=vec2(sin(a),-cos(a)),m=C.xy+d*C.z;v=vec2(a,q.y*26.);vis=1.;if(par.w>0.){float s=0.;for(int i=-1;i<=1;i++){float b=(float(gl_InstanceID)+.5+float(i)*.6)/144.*6.2831853;s+=step(textureLod(Z,(C.xy+vec2(sin(b),-cos(b))*C.z)/vec2(1280.,720.),0.).r,par.z+.09);}vis=s/3.;}m-=par.xy*(par.z-.4);gl_Position=at(m+d*v.y);}',
F + NOISE + `in vec2 v;flat in float vis;uniform vec4 C,H,T,Q,tint;void main(){float x=abs(v.y),a=v.x,t=mod(H.x-a,6.2831853),l=T.x*C.z,s=t*C.z;
float tail=exp(-s/max(l,1.)),head=exp(-min(s,6.2831853*C.z-s)*min(s,6.2831853*C.z-s)/420.),g=mod(H.z-a+3.14159265,6.2831853)-3.14159265,p=exp(-g*g*C.z*C.z/9000.)*H.w,w=.85+.35*n1(s*.05-T.y*3.);
float e=((Q.y>0.?1.:tail)*w+head*1.6)*Q.x+p*.9,core=exp(-x*x/(1.1+head*1.4)),soft=max(0.,exp(-x/5.2)-.0067)*.36,all=T.z*(.16+.05*n1(a*30.+T.y));
vec3 c=mix(vec3(.95,.24,.05),vec3(1.,.62,.24),smoothstep(0.,.5,e));c=mix(c,vec3(1.,.95,.84),smoothstep(.7,1.7,e));c=mix(c,tint.rgb,tint.a);if(Q.y>0.)e*=step(a,H.x);o=vec4(c*(core*(e+all)+soft*(e+all*Q.z))*H.y*vis,0.);}`];

/* the flame of the lantern: a small body of fire, and light around it */
const FIRE = [V + AT + 'uniform vec4 C;out vec2 v;void main(){v=q*vec2(C.w,C.w);gl_Position=at(C.xy+v);}', F + NOISE + `in vec2 v;uniform vec4 C,T;void main(){float s=C.z,t=T.x,d=length(v);float fl=.86+.14*n1(t*7.)+.07*sin(t*23.+n1(t*11.)*4.);
vec2 p=v/s;p.x+=T.z*(p.y-.4)*.5*step(p.y,.4);float up=-p.y+.35;p.x+=(n2(vec2(p.x*1.4,p.y*1.6+t*3.2))-.5)*.55*max(up,0.)+sin(t*2.1)*.06*max(up,0.);float w=.50*sqrt(max(0.,1.-pow(abs(up-.62)/1.05,2.)))*(1.-.42*up),b=smoothstep(.12,-.16,abs(p.x)-w*.9)*step(-.45,up)*step(up,1.75);
vec3 c=mix(vec3(1.,.36,.07),vec3(1.,.80,.42),smoothstep(.0,.75,b));c=mix(c,vec3(1.,.97,.86),smoothstep(.55,1.,b)*smoothstep(1.2,.1,up));
float h=exp(-d/(s*1.5))*.75+exp(-d/(s*5.))*.24+exp(-d*d/(C.w*C.w*.16))*.05;h*=smoothstep(1.,.55,d/C.w);o=vec4((c*b*1.15+vec3(1.,.55,.2)*h*fl)*T.y,b*.6*T.y);}`];

/* shafts of light out of one point */
const RAYS = [V + AT + 'uniform vec4 box;out vec2 v;void main(){v=box.xy+(q*.5+.5)*box.zw;gl_Position=at(v);}', F + NOISE + `in vec2 v;uniform vec4 S,D,c,T,calm;void main(){vec2 r=v-S.xy;float l=length(r),a=atan(r.y,r.x)-D.x;a=mod(a+3.14159265,6.2831853)-3.14159265;float x=a/D.y*3.;
float n=n1(x*S.w+T.x*.11+7.)*.55+n1(x*S.w*2.3-T.x*.17+31.)*.3+n1(x*S.w*5.1+T.x*.07)*.15;n=smoothstep(.38,.86,n);float f=smoothstep(D.y,D.y*.35,abs(a))*smoothstep(D.z,D.z*.25,l)*smoothstep(D.w*.2,D.w,l);
f*=.75+.25*n2(v*.012+vec2(T.x*.2,-T.x*.12));vec2 e=min(v-calm.xy,calm.zw-v);f*=1.-T.w*smoothstep(-60.,60.,min(e.x,e.y));float k=n*f*c.a;o=vec4(c.rgb*k+(h2(v+T.x)-.5)*.004*step(.002,k),0.);}`];

/* a round light, or a line with soft ends */
const GLOW = [V + AT + 'uniform vec4 C,c;uniform vec2 D;out vec2 v;void main(){v=q;gl_Position=at(C.xy+D*q.x*C.z+vec2(-D.y,D.x)*q.y*C.w);}', F + 'in vec2 v;uniform vec4 c;uniform float hard;void main(){float d=length(v),a=hard>0.?smoothstep(1.,.2,abs(v.y))*smoothstep(1.,.8,abs(v.x)):max(0.,exp(-d*d*4.)-.018);o=vec4(c.rgb*a*c.a,0.);}'];

/* a part of a film laid over the picture. how: 0 covers, 1 light only; half > 0: the right half of the film says where it covers (2: the colours are multiplied with it already) */
const SHEET = [V + AT + 'uniform vec4 box;out vec2 v;void main(){v=q*.5+.5;gl_Position=at(box.xy+v*box.zw);}', F + 'in vec2 v;uniform sampler2D A;uniform vec4 T;uniform vec4 box;void main(){vec2 e=min(v,1.-v)*box.zw;float k=T.w>0.?smoothstep(0.,T.w,min(e.x,e.y)):1.;if(T.z>0.){vec2 u=vec2(clamp(v.x,.002,.998)*.5,v.y);vec3 c=textureLod(A,u,0.).rgb;float a=textureLod(A,u+vec2(.5,0.),0.).r;if(T.z>1.5){a=clamp((a-.012)/.976,0.,1.);o=vec4(max(c-.006,0.),a)*T.x;}else{a=smoothstep(.06,.94,a)*T.x;o=vec4(c*a,a);}}else{vec3 c=textureLod(A,v,0.).rgb*T.x*k;o=vec4(c,T.y>0.?0.:T.x*k);}}'];

/* a picture on a leaf of the lantern: four corners, seen in perspective; it lets the light of the paper through (what lies below is multiplied, 0.5 = unchanged) */
const PANE = [V + 'uniform mat3 M;out vec2 v;void main(){v=q*.5+.5;vec3 p=M*vec3(v,1.);gl_Position=vec4(p.x/640.-p.z,p.z-p.y/360.,0.,p.z);}', F + NOISE + `in vec2 v;uniform sampler2D A;uniform vec4 T;void main(){vec2 e=min(v,1.-v);float m=smoothstep(0.,.05,e.x)*smoothstep(0.,.035,e.y),n=n2(v*vec2(7.,11.)+T.z*9.)*.55+n2(v*vec2(23.,35.)+T.z*3.)*.45,on=smoothstep(n*.6,n*.6+.4,T.x);vec3 c=textureLod(A,v,0.).rgb;o=vec4(.5*mix(vec3(1.),c*T.y,on*m*T.w)+vec3(.5,.30,.12)*(on-on*on)*m*T.w*.8,1.);}`];

const KIND = { dot: 0, ember: 1, snow: 2, paper: 3, star: 4, drop: 5, leaf: 6, fly: 7, dust: 8, puff: 9, bokeh: 10 };
const rgb = c => typeof c === 'string' ? [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16) / 255) : c;

export function tools(gl, more = {}, none_yet = false) {
  const list = { base: BASE, part: PART, ring: RING, fire: FIRE, rays: RAYS, glow: GLOW, sheet: SHEET, pane: PANE, ...more }, P = {}, par = gl.getExtension('KHR_parallel_shader_compile');
  const make = k => { const p = gl.createProgram(); list[k].forEach((s, i) => { const x = gl.createShader(i ? gl.FRAGMENT_SHADER : gl.VERTEX_SHADER); gl.shaderSource(x, s); gl.compileShader(x); gl.attachShader(p, x); }); gl.linkProgram(p); return P[k] = { p, u: null }; };
  if (!none_yet) for (const k in list) make(k);   // (none_yet: T.make makes them one by one, or whoever draws with one first)
  const va = gl.createVertexArray(), vb = gl.createBuffer(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const none = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, none); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
  let on = null, blend = null; const T = { gl, none, draws: 0, z: none, lean: [0, 0], calm: [0, 0, 0, 0], hush: 0, time: 0 };
  const open = k => { const e = P[k] || make(k); if (!e.u) { if (!gl.getProgramParameter(e.p, gl.LINK_STATUS)) throw new Error('shader ' + k + ': ' + gl.getProgramInfoLog(e.p) + gl.getAttachedShaders(e.p).map(s => gl.getShaderInfoLog(s)).join('\n')); e.u = {}; for (let i = gl.getProgramParameter(e.p, gl.ACTIVE_UNIFORMS); i-- > 0;) { const a = gl.getActiveUniform(e.p, i); e.u[a.name.replace('[0]', '')] = gl.getUniformLocation(e.p, a.name); } } return e; };
  const use = (k, b) => { const e = open(k); if (on !== e) { gl.useProgram(e.p); on = e; } if (blend !== b) { blend = b; if (b) { gl.enable(gl.BLEND); if (b === 2) gl.blendFunc(gl.DST_COLOR, gl.SRC_COLOR); else if (b === 4) gl.blendFunc(gl.DST_COLOR, gl.ZERO); else gl.blendFunc(gl.ONE, b === 3 ? gl.ONE_MINUS_SRC_COLOR : gl.ONE_MINUS_SRC_ALPHA); } else gl.disable(gl.BLEND); } return e.u; };   // blend: false covers, true (premultiplied) lies over, 2 multiplies (.5 = unchanged), 3 adds light without burning out, 4 multiplies (1 = unchanged)
  const four = (l, v, d = 0) => gl.uniform4f(l, v[0] ?? d, v[1] ?? d, v[2] ?? d, v[3] ?? d), tex = (l, i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t || none); gl.uniform1i(l, i); }, go = n => { gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); T.draws++; }, spots = new Float32Array(96), box4 = new Float32Array(16), dim = new Float32Array(4);
  Object.assign(T, { use, tex, quad: va, names: Object.keys(list), has: k => k in P, make: k => { if (!P[k]) make(k); }, done: k => !par || !P[k] || !!P[k].u || gl.getProgramParameter(P[k].p, par.COMPLETION_STATUS_KHR), need: open,
    /** the state of WebGL as these tools need it; at the start of every picture */
    begin(w, h) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.bindVertexArray(va); on = null; blend = null; T.draws = 0; },
    ready: () => !par || Object.values(P).every(e => e.u || gl.getProgramParameter(e.p, par.COMPLETION_STATUS_KHR)),
    /** asks for the places of all numbers at once, before anything is drawn: each of these questions waits until the card has done all that was asked of it before */
    open: () => Object.keys(P).forEach(open),
    base({ a, b, za, zb, pa = [0, 0, 0], pb = [0, 0, 0], w = 0, cut = [0, 0, 0, 0], edge = 0, lamp = [0, 0, 0, 0], vignette = .3, grain = .03, light = 1, seed = 0, veils = [] }) { const u = use('base', false); for (let i = 0; i < 4; i++) { const x = veils[i], b = x && x[1] ? x[0] : null; dim[i] = b ? x[1] : 0; for (let j = 0; j < 4; j++) box4[i * 4 + j] = b ? b[j] : 0; } gl.uniform4fv(u.sh, box4); gl.uniform4fv(u.sk, dim); tex(u.A, 0, a); tex(u.B, 1, b); tex(u.Za, 2, za); tex(u.Zb, 3, zb); four(u.pa, pa); four(u.pb, pb); four(u.cut, cut); four(u.lamp, lamp); gl.uniform4f(u.tone, vignette, grain, seed, light); gl.uniform1f(u.w, w); gl.uniform1f(u.edge, edge); go(1); },
    /** particles. See README.md for the names of the numbers */
    parts(o) {
      const n = Math.min(20000, Math.round(o.n || 0)), alpha = o.a ?? 1; if (n < 1 || alpha <= .002) return; const u = use('part', true), b = o.to ? [...o.to, ...o.to] : o.box || [0, 0, 1280, 720], v = o.v || [0, 0], s = [].concat(o.size ?? 3), z = [].concat(o.z ?? [.2, 1]), c0 = rgb(o.color || [1, 1, 1]), c1 = rgb(o.color2 || o.color || [1, 1, 1]), list = o.trail || o.at;
      gl.uniform4f(u.box, b[0], b[1], b[2] - b[0], b[3] - b[1]); gl.uniform4f(u.vel, v[0], v[1], o.g || 0, o.life || 0); gl.uniform4f(u.air, o.swirl || 0, o.curl ?? .012, o.turn ?? .5, o.spread || 0); gl.uniform4f(u.siz, s[0], s[1] ?? s[0], o.streak || 0, o.blur || 0); gl.uniform4f(u.zz, z[0], z[1] ?? z[0], o.near ?? 1.8, o.cover ? 1 : 0);
      gl.uniform4f(u.tm, o.t ?? T.time, 0, o.rise ?? .15, o.fall ?? .5); gl.uniform4f(u.par, T.lean[0], T.lean[1], o.hush ?? T.hush, o.fade || 0); four(u.calm, o.calm || T.calm); gl.uniform4f(u.c0, c0[0], c0[1], c0[2], alpha); gl.uniform4f(u.c1, c1[0], c1[1], c1[2], alpha * (o.a2 ?? 1)); if (list) { spots.fill(0); list.slice(0, 24).forEach((p, i) => { spots[i * 4] = p[0]; spots[i * 4 + 1] = p[1]; spots[i * 4 + 2] = p[2] ?? (o.trail ? 1 : 0); spots[i * 4 + 3] = p[3] ?? p[2] ?? 0; }); gl.uniform4fv(u.P, spots); }
      gl.uniform4i(u.kd, KIND[o.kind] ?? 0, o.seed || 1, list ? Math.min(24, list.length) : 0, o.trail ? 1 : o.to ? 2 : o.burst ? 3 : 0); tex(u.Z, 0, T.z); go(n);
    },
    /** the beam on the rim. head, look: angles from twelve o'clock, clockwise. depth: how near the circle is (what is nearer hides the beam) */
    ring({ c, head = 0, a = 1, tail = 1.1, all = 1, look = 0, glint = 0, depth = -1, dot = 1, arc = false, soft = 0, color = null, t = T.time }) { if (a <= .002) return; const u = use('ring', true); gl.uniform4f(u.C, c[0], c[1], c[2], 0); gl.uniform4f(u.H, head, a, look, glint); gl.uniform4f(u.T, tail, t, all, 0); gl.uniform4f(u.Q, dot, arc ? 1 : 0, soft, 0); const k = color ? rgb(color) : [0, 0, 0]; gl.uniform4f(u.tint, k[0], k[1], k[2], color ? 1 : 0); gl.uniform4f(u.par, T.lean[0], T.lean[1], depth < 0 ? .4 : depth, depth < 0 ? 0 : 1); tex(u.Z, 0, T.z); go(144); },
    fire({ x, y, s = 8, a = 1, lean = 0, reach = 14, t = T.time }) { if (a <= .002) return; const u = use('fire', true); gl.uniform4f(u.C, x, y, s, s * reach); gl.uniform4f(u.T, t, a, lean, 0); go(1); },
    rays({ x, y, dir = 90, spread = 40, len = 900, near = 60, n = 5, color = [1, .8, .5], a = .3, t = T.time, box = [0, 0, 1280, 720] }) { if (a <= .002) return; const u = use('rays', true), c = rgb(color), k = Math.PI / 180; gl.uniform4f(u.box, box[0], box[1], box[2] - box[0], box[3] - box[1]); gl.uniform4f(u.S, x, y, 0, n); gl.uniform4f(u.D, dir * k, spread * k, len, near); gl.uniform4f(u.c, c[0], c[1], c[2], a); gl.uniform4f(u.T, t, 0, 0, T.hush); four(u.calm, T.calm); go(1); },
    glow(x, y, r, color = [1, .6, .3], a = .5, ry = r, angle = 0) { if (a <= .002) return; const u = use('glow', true), c = rgb(color); gl.uniform4f(u.C, x, y, r, ry); gl.uniform4f(u.c, c[0], c[1], c[2], a); gl.uniform2f(u.D, Math.cos(angle), Math.sin(angle)); gl.uniform1f(u.hard, 0); go(1); },
    line(x0, y0, x1, y1, w = 1, color = [1, .7, .4], a = .5) { if (a <= .002) return; const u = use('glow', true), c = rgb(color), l = Math.hypot(x1 - x0, y1 - y0) || 1; gl.uniform4f(u.C, (x0 + x1) / 2, (y0 + y1) / 2, l / 2, w); gl.uniform4f(u.c, c[0], c[1], c[2], a); gl.uniform2f(u.D, (x1 - x0) / l, (y1 - y0) / l); gl.uniform1f(u.hard, 1); go(1); },
    /** a texture over a part of the picture. soft: px at the edges; light: only adds; half: the right half of the film is its mask (2: the colours are multiplied with it already) */
    sheet(t, box, { a = 1, soft = 40, light = false, half = false } = {}) { if (!t || a <= .002) return; const u = use('sheet', true); gl.uniform4f(u.box, box[0], box[1], box[2] - box[0], box[3] - box[1]); gl.uniform4f(u.T, a, light ? 1 : 0, +half, soft); tex(u.A, 0, t); go(1); },
    /** a texture on four corners [[x, y] x 4] (left top, right top, right bottom, left bottom), multiplied with what is there. on: 0..1, how far it has come out; a: how strong it is */
    pane(t, p, { on = 1, a: deep = 1, gain = 1.3, seed = 0 } = {}) {
      if (!t || on * deep <= .002) return; const u = use('pane', 2), [a, b, c, d] = p, dx1 = b[0] - c[0], dy1 = b[1] - c[1], dx2 = d[0] - c[0], dy2 = d[1] - c[1], sx = a[0] - b[0] + c[0] - d[0], sy = a[1] - b[1] + c[1] - d[1], D = dx1 * dy2 - dx2 * dy1 || 1e-6, g = (sx * dy2 - dx2 * sy) / D, h = (dx1 * sy - sx * dy1) / D;
      gl.uniformMatrix3fv(u.M, false, [b[0] - a[0] + g * b[0], b[1] - a[1] + g * b[1], g, d[0] - a[0] + h * d[0], d[1] - a[1] + h * d[1], h, a[0], a[1], 1]); gl.uniform4f(u.T, on, gain, seed, deep); tex(u.A, 0, t); go(1);
    }
  });
  return T;
}
