/* lantern.js : the small scenes of a page are a shadow play: black paper with one red thing in it, seen against a candle.
 * hang: a lantern of wood and paper comes down on its cord from above the picture; a spark out of the man's lantern lights it. When a scene is over the lantern spins round on its cord and has the next one on its other side. When the page is
 * left it goes up again. The other ways are for pages that have a ground on which light can fall (night: a pool of light that comes from the man's lantern) or paper on which one can draw (ink). All of it is a function of the numbers handed in.
 *
 * The films of a page lie one after the other in one file, eNN.mp4: how much light goes through the paper, white = all of it. EMBER (made by tools/ember.py) tells where each begins and when it plays. One round is 12 s,
 * like the loops of the sound, or 24. */
import { EMBER } from './ember.js';
const HEAD = '#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;\n';
export const FIRST = 1, FPS = 30, OUT = .32;   // seconds (r) until the first scene begins; pictures per second; how long the light takes to go out when the page is left
const WIDE = 1.75;   // the light spills over the edge of the pool: so far at most (in its widths)
export const PROGRAMS = {
  /** box: [middle x, middle y, width, height]; v: -.5..+.5 is the pool; wide: how large the square is that is drawn. m.x: 0 = what the shadow takes away (multiplied), 1 = the light (added). What is not seen is not reckoned: this is drawn in
   * every picture, over half of the screen */
  pool: [HEAD + `layout(location=0) in vec2 q;uniform vec4 box;uniform float wide;out vec2 v;void main(){v=q*.5*wide;vec2 p=box.xy+v*box.zw;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}`, HEAD + `in vec2 v;uniform sampler2D A;uniform vec4 box,m,k,s,f;uniform vec3 hot,rimc;out vec4 o;
float h2(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
/* the picture at u (0..1), nothing (= light) beside it */
vec3 film(vec2 u){vec2 e=smoothstep(vec2(-.004),vec2(.012),min(u,1.-u));return mix(vec3(1.),textureLod(A,clamp(u,.002,.998),0.).rgb,e.x*e.y*m.y);}
void main(){vec2 a=box.zw/min(box.z,box.w),p=v*a;                                                                                       /* p: in heights of the pool */
/* the edge: uneven like light that comes through a hand-made thing (well inside it that changes nothing: .09 is the most it can be). s.x: 0..1 how far the pool has opened */
vec2 q=abs(v)*2.;float l=pow(pow(q.x,k.w)+pow(q.y,k.w),1./k.w),as=mix(.35,1.,s.x);if(l>.72*as-.09)l+=((n2(p*2.1+s.z)-.5)*.13+(n2(p*5.3-s.z)-.5)*.05)*min(1.,2.2/a.x);l/=as;float in_=smoothstep(1.03,f.w,l)*s.x;
vec3 c=vec3(0.);if(in_>0.){
/* the wall of the lantern is round: the picture bends towards the sides while it goes by (s.y: how far it is from its place, in widths of the pool) */
vec2 u=v+.5;if(s.y!=0.)u.x=mix(v.x,asin(clamp(v.x/.92*1.12,-1.,1.))/1.12*.92,min(1.,abs(s.y)*2.))-s.y+.5;
float speed=f.x;if(speed>.002){float j=h2(gl_FragCoord.xy+s.z)-.5;for(int i=0;i<12;i++)c+=film(u+vec2((float(i)-5.5+j)*speed*.17,0.));c/=12.;}
else{c=film(u);vec2 d=vec2(.0032)/a;vec3 b=(film(u+d)+film(u-d)+film(u+vec2(d.x,-d.y))+film(u+vec2(-d.x,d.y)))*.25;c=vec3(mix(c.r,b.r,.55),mix(c.g,b.g,.22),c.b);}
if(m.x<.5){o=vec4(mix(vec3(1.),mix(vec3(1.),c,m.w)*mix(vec3(1.),rimc,k.x)*(1.-m.z),in_),1.);return;}
/* the lattice stands farther from the paper: soft and pale. It turns with the picture */
vec2 g=vec2(v.x*a.x,v.y)*2.6+vec2(s.w,.5);vec2 bar=abs(fract(g)-.5);float lat=1.-k.z*max(smoothstep(.40,.50,bar.x),smoothstep(.405,.5,bar.y)*.8);
/* paper: long fibres and clouds */
float r1=n2(p*vec2(9.,130.)+n2(p*4.)*7.),r2=n2(p.yx*vec2(7.,110.)+n2(p*5.+3.)*8.),paper=1.+(n2(p*3.7+9.)-.5)*.16+(max(smoothstep(.80,1.,r1),smoothstep(.84,1.,r2))-.12)*.13;
float d=length((v-f.yz)*vec2(1.,1.05)),bl=smoothstep(1.25,1.9,c.b/(c.r+.04))*smoothstep(.12,.34,c.b),deep=c.b;c*=mix(hot,rimc*vec3(1.,.86,.7),smoothstep(.05,.62,d))*(1.1-.62*smoothstep(0.,.7,d))*lat*paper*in_;c=mix(c,vec3(.03,.16,.80)*(.35+.65*deep)*(1.1-.62*smoothstep(0.,.7,d))*in_,bl);}   /* blue stays blue: under the warm light it would be green */
else if(m.x<.5){o=vec4(1.);return;}
float halo=exp(-max(l-.72,0.)*5.2)*(1.-in_)*smoothstep(${(WIDE).toFixed(2)},1.1,l)*s.x;
o=vec4((c+rimc*halo*k.y)*m.z,0.);o.rgb+=(h2(gl_FragCoord.xy+s.z)-.5)*.006*in_;}`],
  /** one side of the hanging lantern, or its cord, or its light on the picture. O: the left upper corner, U and Vv: along its upper and its left edge (px of the picture, z towards us), E: [the eye x, y, how far away]. S: [width, height (px), what, frame];
   * edge: which of the edges left, right, top, bottom are to be smoothed; L: [candle 0..1, day 0..1, how much of the picture is there, a number that is never the same]; M: [how light the wood is, how light the paper] */
  hang: [HEAD + `layout(location=0) in vec2 q;uniform vec3 O,U,Vv,E;uniform vec4 S;uniform float wide;out vec2 p;void main(){vec2 m=vec2(wide)/S.xy,v=mix(-m,1.+m,q*.5+.5);p=v*S.xy;vec3 a=O+U*v.x+Vv*v.y;float w=(E.z-a.z)/E.z;vec2 c=E.xy*w+a.xy;gl_Position=vec4(c.x/640.-w,w-c.y/360.,0.,w);}`, HEAD + `in vec2 p;uniform sampler2D A;uniform vec4 S,edge,L,M;out vec4 o;
float h2(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float bell(float x){x=min(abs(x),9.);return exp(-x*x);}
/* paper of every colour becomes black or amber, only a strong red and a strong blue stay */
vec3 cut(vec3 c,vec3 light){float v=dot(c,vec3(.34,.52,.14)),r=(1.-smoothstep(.30,.52,c.g/(c.r+.03)))*(1.-smoothstep(.40,.64,c.b/(c.r+.03)))*smoothstep(.16,.42,c.r),b=smoothstep(1.25,1.9,c.b/(c.r+.04))*smoothstep(.12,.34,c.b);return mix(mix(light*v,vec3(.90,.085,.05)*(.35+.75*c.r)*(.55+.45*light.g),r),vec3(.10,.22,.62)*(.4+.8*c.b),b);}
void main(){vec2 fw=max(fwidth(p),vec2(1e-3));vec4 e=vec4(p.x,S.x-p.x,p.y,S.y-p.y),aa=mix(vec4(1.),clamp(e/fw.xxyy+.5,0.,1.),edge);float cov=aa.x*aa.y*aa.z*aa.w,k=S.z,fr=S.w,day=L.y,on=L.x;
if(k>5.5){vec2 q=max(abs(p-S.xy*.5)-S.xy*.5,0.);float d=length(q),a=(exp(-d/26.)*.34+exp(-d/80.)*.20)*(1.-smoothstep(60.,118.,d));o=vec4(vec3(1.,.50,.17)*a*on*(1.-.85*day)*M.w,0.);return;}
if(cov<=.002)discard;
vec3 wood=mix(vec3(.082,.043,.022),vec3(.300,.178,.098),day)*M.x,c;
if(k<1.5){                                                                                                                               /* 0: the side with the picture, 1: the narrow side */
float d=min(min(e.x,e.y),min(e.z,e.w)),f=clamp((d-fr)/min(fw.x,fw.y)+.5,0.,1.);vec2 I=S.xy-2.*fr,u=(p-fr)/I,v=p/S.xy;
vec3 T=vec3(1.);if(k<.5&&L.z>0.){vec2 w=clamp(u,.002,.998),t=vec2(.0030*I.y/I.x,.0030);vec3 m=textureLod(A,w,0.).rgb,b=(textureLod(A,w+t,0.).rgb+textureLod(A,w-t,0.).rgb+textureLod(A,w+vec2(t.x,-t.y),0.).rgb+textureLod(A,w+vec2(-t.x,t.y),0.).rgb)*.25;T=mix(vec3(1.),mix(m,b,.30),L.z);}
float r=length((v-vec2(.5,.70))*vec2(min(S.x/S.y,1.25),1.)),clouds=(n2(p*.021+L.w)-.5)*.13,r1=n2(p*vec2(.05,.62)+n2(p*.022)*7.),r2=n2(p.yx*vec2(.04,.55)+n2(p*.027+3.)*8.),fibre=max(smoothstep(.80,1.,r1),smoothstep(.84,1.,r2))*.11;
vec3 night=mix(vec3(1.,.82,.52),vec3(.98,.47,.14),smoothstep(.02,.72,r))*(1.10-.60*smoothstep(0.,.95,r)),noon=vec3(.965,.915,.800)*(1.04-.16*smoothstep(.1,.95,r))+vec3(.10,.045,0.)*exp(-r*r*7.)*on,lit=mix(night,noon,day)*(1.+clouds+fibre-.02);
vec3 cold=mix(vec3(.115,.090,.078),vec3(.80,.755,.66),day)*(1.+clouds+fibre);vec3 paper=mix(cold,lit,day>.5?max(on,.0):on)*M.y;
vec3 body=mix(vec3(.040,.018,.009),vec3(.085,.055,.038),day);c=body*(1.-dot(T,vec3(.34,.52,.14)))+cut(T,paper);
float shade=1.-.42*exp(-max(d-fr,0.)/5.);c*=shade;
/* the lattice before the paper: one thin bar all round, it makes a small square in every corner */
float g=fr+(k<.5?clamp(S.y*.075,15.,24.):clamp(S.x*.24,11.,18.)),hw=k<.5?1.25:1.05,bx=min(abs(e.x-g),abs(e.y-g)),by=min(abs(e.z-g),abs(e.w-g)),bar=max(clamp((hw-bx)/fw.x+.5,0.,1.),clamp((hw-by)/fw.y+.5,0.,1.));if(k>.5){float q=abs(mod(p.y-g,(S.y-2.*g)/3.));q=min(q,(S.y-2.*g)/3.-q);bar=max(bar,clamp((hw-q)/fw.y+.5,0.,1.));}
c*=1.-.20*exp(-min(bx,by)/2.6);c=mix(c,wood*.62+vec3(.16,.066,.018)*on*(1.-day),bar);
/* the frame: light from inside on its inner edge, a fine line of light where it is planed off */
float side=step(min(e.z,e.w),min(e.x,e.y)),along=side>.5?p.x:p.y,over=side>.5?p.y:p.x,grain=n2(vec2(along*.035+L.w,over*.9))*.5+n2(vec2(along*.11,over*2.7+9.))*.5;
vec3 w=wood*(.72+.56*grain)*(side>.5&&e.z<e.w?1.22:e.x<e.y?1.05:.92);w+=mix(vec3(.10,.055,.026),vec3(.20,.145,.095),day)*bell((d-1.6)/1.1)*M.x;w+=vec3(1.,.42,.11)*exp(-max(fr-d,0.)/1.7)*.62*on*(1.-.75*day)*M.y;w*=1.-.35*bell((d-fr+3.6)/1.1);c=mix(w,c,f);}
else if(k<3.5){float grain=n2(vec2(p.x*.030+L.w*3.,p.y*.8))*.55+n2(vec2(p.x*.12,p.y*2.3+4.))*.45;c=wood*(.72+.56*grain);if(k<2.5)c+=mix(vec3(.10,.055,.026),vec3(.22,.16,.10),day)*bell(e.z-1.3)*M.x;else c=c*.55+vec3(.75,.30,.08)*.20*on*(1.-.8*day);}
else if(k<4.5){float x=(p.x/S.x-.5)*2.,tw=.62+.38*sin((p.y*.95+x*2.1)*1.05);c=mix(vec3(.085,.115,.265),vec3(.17,.235,.47),day)*tw*(1.15-.55*x*x);c+=vec3(.9,.40,.12)*.14*on*(1.-day)*(1.-smoothstep(0.,70.,e.w));}
else{                                                                                                                                  /* 5: the tassel: a flat knot, a ring of brass, threads */
float x=p.x-S.x*.5-M.z*pow(clamp(p.y/S.y,0.,1.),1.6),y=p.y,a=0.;vec3 blue=mix(vec3(.080,.110,.270),vec3(.150,.215,.460),day);c=blue;
float q=(abs(x)/8.6+abs(y-12.)/10.)-1.;float kn=clamp(-q*5./max(fw.x*.6,.4)+.5,0.,1.);if(kn>0.){vec2 w=vec2(x+y-12.,x-y+12.)*.48;float weave=.55+.45*smoothstep(.1,.5,abs(fract(w.x)-.5))*smoothstep(.1,.5,abs(fract(w.y)-.5))*2.;c=blue*(.75+.75*weave);a=kn;}
float st=clamp((.95-abs(x))/fw.x+.5,0.,1.)*step(y,3.);a=max(a,st);
if(y>21.&&y<27.){a=clamp((4.6-abs(x))/fw.x+.5,0.,1.);c=mix(vec3(.42,.25,.09),vec3(.78,.58,.26),day)*(.55+.75*bell((x+1.5)/1.8));}
if(y>=27.){float t=(y-27.)/(S.y-27.),h=4.2+3.4*sqrt(t),i=x/h,n=n2(vec2(i*6.5+L.w*7.,t*1.7)),l=1.-.13*n2(vec2(i*9.,3.7));a=clamp((h-abs(x))/fw.x+.5,0.,1.)*(1.-smoothstep(l-.05,l,t))*(.80+.20*n);c=blue*(.48+1.05*n)*(1.12-.35*i*i);}
c+=vec3(.9,.40,.12)*.10*on*(1.-day)*(1.-smoothstep(0.,34.,y))*a;cov=a;if(a<=.004)discard;}
c+=(h2(gl_FragCoord.xy+L.w)-.5)*.014;o=vec4(max(c,0.)*cov,cov)*M.w;}`],
  /** a figure cut out of its film, on the picture itself: the left upper quarter of the film is its colour (premultiplied), the right one how much it covers. box: [middle x, middle y, width, height] */
  cutout: [HEAD + `layout(location=0) in vec2 q;uniform vec4 box;out vec2 v;void main(){v=q*.5+.5;vec2 p=box.xy+q*.5*box.zw;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);}`, HEAD + `in vec2 v;uniform sampler2D A;uniform float a;out vec4 o;void main(){vec2 u=clamp(v,vec2(.004),vec2(.996))*.5;vec3 c=max(textureLod(A,u,0.).rgb-.012,0.)*1.012;float k=clamp((textureLod(A,u+vec2(.5,0.),0.).g-.02)*1.04,0.,1.);o=vec4(min(c,vec3(max(k,max(c.r,max(c.g,c.b)))))*a,k*a);}`],
  /** the plays on the wall of snow (page 3): the light of the man's lantern falls on it, so the snow itself carries the picture. H: from the picture (px) to the play (0..1); C, M: how the camera has moved since the page was left (see pages/p03.js: the wall is a tube of 7 m) */
  wall: [HEAD + `layout(location=0) in vec2 q;uniform vec4 box;out vec2 p0;void main(){p0=box.xy+(q*.5+.5)*box.zw;gl_Position=vec4(p0.x/640.-1.,1.-p0.y/360.,0.,1.);}`, HEAD + `in vec2 p0;uniform sampler2D A,Z;uniform mat3 H;uniform vec4 k,s,L,C;uniform vec3 M;out vec4 o;
float h2(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}float n2(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
vec2 rest(vec2 q){vec2 d=q-M.xy;float c=cos(M.z),s=sin(M.z);d=vec2(d.x*c+d.y*s,-d.x*s+d.y*c)/C.x;vec2 k=vec2(d.x,-d.y);float A=max(dot(k,k),1e-6),B=C.z*k.y,w=(sqrt(max(B*B-A*(C.z*C.z-49.),0.))-B)/A,y=max(C.y+w,.1);return vec2(640.+853.3333*w*k.x/y,539.7143-853.3333*(C.z+w*k.y+4.5)/y);}
vec3 film(vec2 u){vec2 e=smoothstep(vec2(-.004),vec2(.012),min(u,1.-u));return mix(vec3(1.,.80,.50),textureLod(A,clamp(u,.002,.998),0.).rgb,e.x*e.y*k.w);}
void main(){vec2 p=C.x>0.?rest(p0):p0;p+=L.xy*(textureLod(Z,p/vec2(1280.,720.),0.).r-.4)*L.z;vec3 h=H*vec3(p,1.);o=vec4(k.x>.5?vec3(0.):vec3(.5),1.);if(h.z<=.02)return;vec2 v=h.xy/h.z-.5,q=min(abs(v)*2.,vec2(3.));
float l=pow(pow(q.x,5.)+pow(q.y,5.),.2),as=mix(.35,1.,s.x);l=(l+(n2(v*vec2(3.1,2.1)+s.z)-.5)*.10+(n2(v*vec2(8.,5.3)-s.z)-.5)*.05)/as;float in_=(1.-smoothstep(.88,1.05,l))*s.x;if(k.x>.5&&l>2.4)return;if(k.x<.5&&in_<=0.)return;
vec2 u=v+.5;u.x-=s.y;vec3 c=vec3(0.);if(in_>0.){if(s.w>.002){float j=h2(gl_FragCoord.xy+s.z)-.5;for(int i=0;i<10;i++)c+=film(u+vec2((float(i)-4.5+j)*s.w*.2,0.));c/=10.;}else c=film(u);c*=vec3(1.,.86,.62);}
if(k.x<.5){o=vec4(mix(vec3(.5),mix(vec3(.25,.235,.25),vec3(1.),c)*mix(1.,.80,smoothstep(.45,1.,l)),in_*k.y),1.);return;}      /* what the light and the paper do to the snow: twice as light, half as light */
o=vec4((c*c*in_*.17+vec3(1.,.52,.18)*exp(-max(l-.86,0.)*3.4)*(1.-smoothstep(1.4,2.4,l))*.085*s.x)*k.y*k.z,0.);}`],
  /** the plays that stand on the paper like the figures of a pop-up card (page 12): what is white in the film is nothing, the rest is paper that stands on the line at the bottom (v = .94), and its shadow lies on the ground. Multiplied, 1 = unchanged. b: left edge, line, width, height; k: how far it has stood up, all, how far the shadow goes to the right and down for one px of height */
  stand: [HEAD + `layout(location=0) in vec2 q;uniform vec4 box;out vec2 p0;void main(){p0=box.xy+(q*.5+.5)*box.zw;gl_Position=vec4(p0.x/640.-1.,1.-p0.y/360.,0.,1.);}`, HEAD + `in vec2 p0;uniform sampler2D A;uniform vec4 b,k;out vec4 o;
vec3 film(vec2 p){float h=(b.y-p.y)/(b.w*max(k.x,.001));vec2 u=vec2((p.x-b.x)/b.z,.94-h*.94);if(h<0.||u.x<.002||u.x>.998||u.y<.002)return vec3(1.);return min(textureLod(A,u,0.).rgb*1.018,1.);}
void main(){vec3 c=film(p0);float d=p0.y-b.y,s=0.;if(d>-3.){float h=max(d,0.)/k.w,r=.8+h*.055;vec2 q=vec2(p0.x-k.z*h,b.y-h-.5);for(int i=0;i<9;i++){float a=float(i)*2.4,l=sqrt(float(i)/8.)*r;s+=1.-dot(film(q+vec2(cos(a),sin(a))*l),vec3(.33));}s=s/9.*exp(-h/(b.w*.24))*(1.-smoothstep(b.w*.50,b.w*.72,h));}
float e=0.;vec3 n=film(p0+vec2(-1.3,-1.1));e=max(0.,dot(n-c,vec3(.33)));c=mix(vec3(1.),mix(c,vec3(.80,.77,.72),e*.42),k.y);vec3 g=mix(vec3(1.),vec3(.52,.60,.74),clamp(s*1.05,0.,1.)*k.y*smoothstep(0.,.5,k.x));o=vec4(c*g,1.);}`],
  /** the way from the lantern to the pool: P the flame, Q and R the upper and the lower edge of the pool where the light comes in */
  beam: [HEAD + 'uniform vec4 P,Q;out vec2 w;void main(){int i=gl_VertexID;float far=float(i>>1),side=float(i&1);vec2 a=vec2(P.x,P.y+(side*2.-1.)*3.),b=mix(Q.xy,Q.zw,side),p=mix(a,b,far);w=vec2(far,side);gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);float z=mix(1.,P.w,far);gl_Position*=z;}', HEAD + `in vec2 w;uniform vec4 c;out vec4 o;float h2(vec2 p){vec3 v=fract(vec3(p.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(h2(vec2(i,3.)),h2(vec2(i+1.,3.)),f);}
void main(){float e=w.y*2.-1.,a=pow(max(1.-e*e,0.),1.4)*(.55+.45*n1(w.y*7.+c.w)+.25*n1(w.y*19.-c.w))*smoothstep(0.,.10,w.x)*(1.-.62*w.x)*smoothstep(1.,.86,w.x);o=vec4(c.rgb*a+(h2(gl_FragCoord.xy)-.5)*.004*a,0.);}`]
};
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = x => x * x * (3 - 2 * x), AWAY = 1.25;
/** how the light falls: night: on a dark picture; day: on a bright one, there the shadow does the work; sky: on a blue one, which would turn it grey: the paper hides it (cover). (how 'bare': no paper, no pool: the figure itself stands on the picture, see cutout) */
/** how the lantern hangs: at night it glows, by day it is paper in the sun */
const HANG = { hang: 0, noon: 1 };
/** the pages whose plays are in a hanging lantern: when, before the end of a scene, the lantern stands edge-on and has the next picture on its other side */
const spins = new Set(); export const spinning = (n, how) => { if (how in HANG) spins.add(n); else spins.delete(n); };
const EDGE = (n, gap) => spins.has(n) ? gap * .45 : .16;
const HOW = { night: { light: 1, shade: .80, warm: .55, halo: .30, lattice: .20, glow: .15, edge: .76 }, day: { light: .36, shade: .94, warm: .60, halo: .12, lattice: .24, glow: .10, edge: .86 }, sky: { light: .97, shade: .86, warm: .3, halo: .16, lattice: .18, glow: .10, edge: .84, cover: .86 } };

/** from the picture (px) to the unit square whose corners are quad (the matrix by columns) */
const squares = new Map(); function square(q) {
  const key = q.join(); if (squares.has(key)) return squares.get(key); const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, a1 = x1 - x2, a2 = x3 - x2, sx = x0 - x1 + x2 - x3, b1 = y1 - y2, b2 = y3 - y2, sy = y0 - y1 + y2 - y3, D = a1 * b2 - a2 * b1, g = (sx * b2 - a2 * sy) / D, h = (a1 * sy - sx * b1) / D;
  const a = x1 - x0 + g * x1, b = x3 - x0 + h * x3, c = x0, d = y1 - y0 + g * y1, e = y3 - y0 + h * y3, f = y0, I = [e - f * h, c * h - b, b * f - c * e, f * g - d, a - c * g, c * d - a * f, d * h - e * g, b * g - a * h, a * e - b * d], X = (x0 + x2) / 2, Y = (y0 + y2) / 2, k = 1 / (I[6] * X + I[7] * Y + I[8]), m = new Float32Array([I[0], I[3], I[6], I[1], I[4], I[7], I[2], I[5], I[8]].map(v => v * k)); squares.set(key, m); return m;
}
export function createLantern(T) {
  const { gl } = T, empty = gl.createVertexArray();
  return {
    /** how the lantern stands while scene s (from sceneAt) is on: { at: where the picture is, in widths of the pool (0 in its place, > 0 it comes, < 0 it has gone by), speed: widths in a second, roll: how far the lantern has turned since the
     * first scene, open: 0..1, the light (a scene that the page draws itself has none) } */
    turn(s) {
      const gone = s.left < -.16, count = s.lap * s.many + s.i + (gone ? 1 : 0), q = gone ? s.next : Math.max(0, -s.r), IN = clamp(s.gap - .18, .22, .44); let at = 0, speed = 0, open = 1;
      if (q > 0) { const u = clamp(q / IN); at = AWAY * u * u; speed = u < 1 ? AWAY * 2 * u / IN : 0; } else { const u = clamp((.14 - s.left) / .30); at = -AWAY * u * u; speed = AWAY * 2 * u / .30; }
      if (s.web) { open = s.left < 0 ? smooth(clamp(1 - s.next / Math.max(.2, s.gap))) : 0; if (s.left > 0) at = AWAY; } else if (s.then && s.left < .1) open = 1 - smooth(clamp((.1 - s.left) / .4));
      return { at, speed, roll: at - 2 * AWAY * count, open };
    },
    /** the twist of the hanging lantern while scene s (from sceneAt) is on: { yaw: 0 = we see the picture (radians), open: 0..1 the candle }. It is thrown round, comes to the other side and swings out */
    spin(s) {
      const T1 = .30, W = 11, Z = .62, w = W * Math.sqrt(1 - Z * Z), E = .27, x = s.left < 0 ? -s.left - s.gap * .45 : s.i || s.lap ? s.r + E * 11 / 9 : 9; let yaw = 0, open = 1;   // (x: seconds since it stood edge-on)
      if (x < 0) { if (x > -T1) yaw = Math.PI / 2 * Math.pow((x + T1) / T1, 2.2); } else if (x < 3) { const v = 2.2 * Math.PI / 2 / T1; yaw = Math.exp(-Z * W * x) * (-Math.PI / 2 * Math.cos(w * x) + (v - Z * W * Math.PI / 2) / w * Math.sin(w * x)); }
      if (s.left >= 0 && s.left < T1 - s.gap * .45) yaw = Math.PI / 2 * Math.pow(Math.max(0, T1 - s.gap * .45 - s.left) / T1, 2.2);
      if (s.web) { yaw = 0; open = s.left < 0 ? smooth(clamp(1 - s.next / Math.max(.2, s.gap))) : 0; } else if (s.then && s.left < .1) { yaw = 0; open = 1 - smooth(clamp((.1 - s.left) / .4)); }
      return { yaw, open };
    },
    /** the lantern that hangs from above the picture. tex: the picture on it; box: [middle x, middle y, width, height] of the picture; drop: px that it is above its place; yaw: how it is turned; open: the candle; show: how much of the picture is there (else bare paper); flare: it blazes up; eye: where on the
     * picture the horizon is; tassel: px that the tassel is long (0: none) */
    hang(tex, { box, how = 'hang', t = 0, open = 1, yaw = 0, drop = 0, flare = 0, a = 1, seed = 0, eye = [640, 430], tassel = 0, sway = 1, veer, show = open }) {
      if (a <= .003) return; const day = HANG[how] || 0, [cx, cy, w, h] = box, fr = clamp(Math.min(w, h) * .038, 8.5, 12), X = w / 2 + fr, Y = h / 2 + fr, Q = clamp(Math.min(w, h) * .17, 36, 52), flick = 1 + (.035 * Math.sin(t * 7.3) * Math.sin(t * 3.1 + 1) + .03 * Math.sin(t * 1.7)) * (1 - .6 * day);
      const phi = yaw + (veer ?? (cx < 640 ? 1 : -1) * .20) + sway * (.070 * Math.sin(t * .71 + seed) + .022 * Math.sin(t * 1.63 + seed * 2)), roll = sway * (.0085 * Math.sin(t * 1.12 + seed * 1.7) + .003 * Math.sin(t * 2.3)), c = Math.cos(phi), s = Math.sin(phi), cr = Math.cos(roll), sr = Math.sin(roll), py = -60, D = 1500, y0 = cy - drop, on = clamp(open) * flick * (1 + .55 * flare);
      const turn = (x, y, z) => { const a = x * c + z * s, b = -x * s + z * c; return [a, y, b]; }, put = ([x, y, z]) => { const b = y + y0 - py; return [cx + x * cr - b * sr, py + x * sr + b * cr, z]; }, lean = ([x, y, z]) => [x * cr - y * sr, x * sr + y * cr, z], u = T.use('hang', true); T.tex(u.A, 0, tex || T.none); gl.uniform3f(u.E, eye[0], eye[1], D);
      /** a face: its left upper corner, along, down (before the turning); size in px; what; the edges that are smoothed; how light wood and paper are */
      const face = (o, a1, b1, W, H, what, e, wood = 1, paper = 1, bend = 0, wide = 1.5) => {
        const O = put(turn(...o)), A = lean(turn(...a1)), B = lean(turn(...b1)); O[0] -= eye[0]; O[1] -= eye[1]; gl.uniform3f(u.O, ...O); gl.uniform3f(u.U, ...A); gl.uniform3f(u.Vv, ...B); gl.uniform4f(u.S, W, H, what, fr); gl.uniform4f(u.edge, ...e); gl.uniform4f(u.L, on, day, what === 0 && tex ? clamp(show * 1.6) : 0, 3.7 + seed * 1.37); gl.uniform4f(u.M, wood, paper, bend, a); gl.uniform1f(u.wide, wide); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++;
      };
      /** is the side that looks to (nx, nz) (before the turning), whose middle is at (x, z), seen? */
      const seen = (nx, nz, x, z) => { const [a, , b] = turn(x, 0, z), [n, , m] = turn(nx, 0, nz); return n * (eye[0] - cx - a) + m * (D - b) > 0; };
      /** the walls of a box from -x..x, y1..y2, -z..z: the narrow side first, then the broad one */
      const wall = (x, y1, y2, z, what, wood, paper) => {
        const H = y2 - y1; for (const k of [1, -1]) if (seen(k, 0, k * x, 0)) face([k * x, y1, k * z], [0, 0, -2 * k * z], [0, H, 0], 2 * z, H, what === 0 ? 1 : what, k > 0 ? [0, 1, 1, 1] : [1, 0, 1, 1], wood * .72, paper * .66);
        for (const k of [1, -1]) if (seen(0, k, 0, k * z)) face([-k * x, y1, k * z], [2 * k * x, 0, 0], [0, H, 0], 2 * x, H, what, [1, 1, 1, 1], wood, paper);
      };
      if (on > .01 && !day) face([-X, -Y, 0], [2 * X, 0, 0], [0, 2 * Y, 0], 2 * X, 2 * Y, 6, [0, 0, 0, 0], 1, 1, 0, 118);
      const top = -Y - 24, up = y0 + top + 60; if (up > 0) face([-2.1, top - up, 0], [4.2, 0, 0], [0, up + 2, 0], 4.2, up + 2, 4, [1, 1, 0, 0]);
      /** the tassels at the four corners of the eaves always look at us; the faster the lantern turns the farther out they fly. back: those behind the lantern */
      const tufts = back => { const l = clamp(h * .26, 58, 92), fast = clamp(Math.abs(Math.sin(yaw)) * 1.1); for (const i of [-1, 1]) for (const k of [-1, 1]) { const q = turn(i * (X + 9), -Y - 3, k * (Q + 9)); if (q[2] < 0 !== back) continue; const O = put(q), out = q[0] / (Math.hypot(q[0], q[2]) + 1), sw = 2.6 * Math.sin(t * 1.31 + seed + i * 1.3 + k) * sway;
        bodyless(O, l, clamp(out * fast * l * .75 + sw + phi * 6, -46, 46)); } };
      const bodyless = (O, l, bend) => { const W = 26 + Math.abs(bend) * 2; gl.uniform3f(u.O, O[0] - W / 2 - eye[0], O[1] - eye[1], O[2]); gl.uniform3f(u.U, W, 0, 0); gl.uniform3f(u.Vv, 0, l, 0); gl.uniform4f(u.S, W, l, 5, fr); gl.uniform4f(u.edge, 1, 1, 1, 1); gl.uniform4f(u.L, on, day, 0, 3.7 + seed * 1.37); gl.uniform4f(u.M, 1, 1, bend, a); gl.uniform1f(u.wide, 1.5); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++; };
      tufts(true);
      if (tassel > 0) { const lag = Math.sin(phi * .9) * 5 + 3.2 * Math.sin(t * 1.31 + seed) * sway; face([-13, Y + 13, 0], [26, 0, 0], [0, tassel, 0], 26, tassel, 5, [1, 1, 1, 1], 1, 1, clamp(lag, -7, 7)); }
      if (eye[1] > y0 - Y) face([-X - 8, -Y, Q + 8], [2 * X + 16, 0, 0], [0, 0, -2 * Q - 16], 2 * X + 16, 2 * Q + 16, 3, [1, 1, 1, 1]);   // (below the eaves)
      wall(X, -Y, Y, Q, 0, 1, 1); wall(X * .36, -Y - 23, -Y - 12, Q * .5, 2, .9, 1); wall(X + 8, -Y - 13, -Y + .5, Q + 8, 2, 1, 1); wall(X + 4, Y - .5, Y + 8.5, Q + 4, 2, .95, 1); tufts(false);
    },
    /** the play stands on the ground of the picture like a pop-up card. box: [middle x, the line, width, height]; up: 0 = it lies flat; cast: the shadow, px to the right and down for one px of height */
    stand(tex, { box, up = 1, a = 1, cast = [1.2, 1.1] }) {
      if (!tex || a <= .003 || up <= .004) return; const [x, y, w, h] = box, u = T.use('stand', 4), x0 = x - w / 2, down = h * .72 * cast[1], X1 = Math.min(1280, x0 + w + h * .72 * cast[0]), Y0 = Math.max(0, y - h * Math.max(1, up) - 4); T.tex(u.A, 0, tex); gl.uniform4f(u.box, x0 - 4, Y0, X1 - x0 + 8, Math.min(720, y + down) - Y0); gl.uniform4f(u.b, x0, y, w, h); gl.uniform4f(u.k, up, a, ...cast); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++;
    },
    /** how far the card has stood up while scene s (from sceneAt) is on */
    rise(s) { const gone = s.left < -.16, x = gone ? .34 - s.next : s.r + .34, down = gone ? 1 : smooth(clamp((s.left + .13) / .24)); if (x <= 0) return 0; const W = 13, Z = .5, w = W * Math.sqrt(1 - Z * Z), v = 1 - Math.exp(-Z * W * x) * (Math.cos(w * x) + Z * W / w * Math.sin(w * x)); return Math.sin(Math.PI / 2 * v) * down; },
    /** the play on a wall that is a part of the picture. quad: its four corners there (left upper one first, round with the clock); deep: how near the picture is, lean: how it leans; cam: [length of the lens, y, z, x0, y0, turned] once the page has been left */
    wall(tex, { quad, t = 0, open = 1, at = 0, speed = 0, light = 1, flame = null, flare = 0, a = 1, seed = 0, deep = null, lean = [0, 0], cam = null }) {
      const on = clamp(open) * a; if (on <= .003 || !tex) return; const flick = 1 + .035 * Math.sin(t * 7.3) * Math.sin(t * 3.1 + 1) + .03 * Math.sin(t * 1.7), k = light * flick * (1 + .35 * flare), xs = quad.map(q => q[0]), ys = quad.map(q => q[1]), x0 = Math.max(0, Math.min(...xs) - 110), y0 = Math.max(0, Math.min(...ys) - 110), x1 = Math.min(1280, Math.max(...xs) + 110), y1 = Math.min(720, Math.max(...ys) + 110), box = cam ? [0, 0, 1280, 720] : [x0, y0, x1 - x0, y1 - y0], H = square(quad);
      for (const pass of [0, 1]) {
        const u = T.use('wall', pass ? 3 : 2); T.tex(u.A, 0, tex); T.tex(u.Z, 1, deep || T.none); gl.uniform4f(u.box, ...box); gl.uniformMatrix3fv(u.H, false, H); gl.uniform4f(u.k, pass, pass ? on : Math.min(1, k), k, 1); gl.uniform4f(u.s, on, at, 3.7 + seed * 11.3, speed * .022); gl.uniform4f(u.L, lean[0], lean[1], deep ? 1 : 0, 0);
        gl.uniform4f(u.C, cam ? cam[0] : 0, cam ? cam[1] : 0, cam ? cam[2] : 0, 0); gl.uniform3f(u.M, cam ? cam[3] : 0, cam ? cam[4] : 0, cam ? cam[5] : 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++;
      }
      if (flame) { const v = T.use('beam', 3), p = .22 * on * flick * (1 + 2.6 * flare), [, B, C] = quad, d = [(B[0] + C[0]) / 2 - flame[0], 0]; gl.uniform4f(v.P, flame[0], flame[1], 0, .05); gl.uniform4f(v.Q, B[0] + d[0] * .06, B[1] + 12, C[0] + d[0] * .06, C[1] - 12); gl.uniform4f(v.c, p, .66 * p, .25 * p, t * .11); gl.bindVertexArray(empty); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.bindVertexArray(T.quad); T.draws++; }
    },
    /** tex: the picture of the film (none: only light). box; t: the clock; open: 0..1 the pool; at, speed, roll: from turn(); flame: [x, y] of the lantern, flare: it blazes up; how: see HOW; a: everything */
    draw(tex, { box, t = 0, open = 1, at = 0, speed = 0, roll = 0, how = 'night', light = 1, flame = null, flare = 0, beam = 1, a = 1, seed = 0, hot = [1, .80, .50], rim = [1, .52, .17], round = 3.2, sway = [0, 0] }) {
      if (how === 'bare') { const k = clamp(open) * a; if (!tex || k <= .003) return; const u = T.use('cutout', true); T.tex(u.A, 0, tex); gl.uniform4f(u.box, ...box); gl.uniform1f(u.a, k); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++; return; }
      const H = HOW[how] || HOW.night, on = clamp(open) * a; if (on <= .003) return; const flick = 1 + .035 * Math.sin(t * 7.3) * Math.sin(t * 3.1 + 1) + .03 * Math.sin(t * 1.7), b = [box[0] + sway[0], box[1] + sway[1], box[2], box[3]], ax = b[2] / Math.min(b[2], b[3]), fx = flame ? clamp((flame[0] - b[0]) / b[2], -.5, .5) : 0, fy = flame ? clamp((flame[1] - b[1]) / b[3], -.5, .5) : 0;
      const s = on, wide = .35 + .65 * s, lit = H.light * light * flick * (1 + .35 * flare); let far = WIDE; while (far > 1.1 && H.halo * (1 + flare) * lit * 255 * Math.exp(-(far - .77) * 5.2) * smooth((WIDE + .05 - far) / (WIDE - 1.1)) < .4) far -= .05;   // (far: from there on the light would not change the picture by one step)
      const u = T.use('pool', 4); T.tex(u.A, 0, tex); gl.uniform1f(u.wide, 1.03 * wide + .09); gl.uniform4f(u.box, ...b); gl.uniform4f(u.k, H.warm, H.halo * (1 + flare), H.lattice, round); gl.uniform4f(u.s, s, at, 3.7 + seed * 11.3, ((-roll * ax * 2.6 + t * .021 + seed * .37) % 1 + 1) % 1); gl.uniform4f(u.f, speed * .022, fx * .45, fy * .45, H.edge); gl.uniform3f(u.hot, ...hot); gl.uniform3f(u.rimc, ...rim);
      gl.uniform4f(u.m, 0, tex ? 1 : 0, H.cover || 0, H.shade); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++;
      T.use('pool', 3); gl.uniform1f(u.wide, Math.min(WIDE, far * wide + .09)); gl.uniform4f(u.m, 1, tex ? 1 : 0, lit, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); T.draws++;
      if (flame && beam > 0) {   // from the flame to the near side of the pool
        const dx = b[0] - flame[0], dy = b[1] - flame[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, w = (Math.abs(nx) * b[2] + Math.abs(ny) * b[3]) * .40, e = [b[0] - dx / l * b[2] * .10, b[1] - dy / l * b[3] * .10], v = T.use('beam', 3), p = H.glow * beam * on * flick * (1 + 2.6 * flare);
        gl.uniform4f(v.P, flame[0], flame[1], 0, Math.max(.05, 7 / w)); gl.uniform4f(v.Q, e[0] - nx * w, e[1] - ny * w, e[0] + nx * w, e[1] + ny * w); gl.uniform4f(v.c, rim[0] * p, (rim[1] + .14) * p, (rim[2] + .08) * p, t * .11); gl.bindVertexArray(empty); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.bindVertexArray(T.quad); T.draws++;
      }
    }
  };
}
/** the second of a scene at which something happens (CUES in its file, scenes/ember), or else `or` */
export const cue = (n, name, word, or) => { const c = EMBER[n] && EMBER[n].cues && EMBER[n].cues[name], x = c && c.find(c => c[1] === word); return x ? x[0] : or; };
/* cuts: [name, when it begins in the round, how long, its first picture in the file, 1 = the page draws it, seconds of its end that go on and on, how many pictures]. The last picture stays until the scene is over */
const PICS = {}, pics = n => PICS[n] = PICS[n] || (() => { const from = [], all = [], C = EMBER[n].cuts; for (const [, , , first, , , m] of C) { from.push(all.length); for (let j = 0; j < m; j++) all.push(first + j); } return { from, all, again: Math.min(C[C.length - 1][6], Math.round((C[C.length - 1][5] || 0) * FPS)) }; })();
/** the k-th picture to be shown -> its place in the file. (The last scene of page 13 has a part that goes on and on) */
export const route = n => { const { all, again } = pics(n), m = all.length; return k => all[k < m || !again ? k % m : m - again + (k - m) % again]; };
/** which scene is on, r seconds after the arrival: { name, i, r: seconds since it began (below 0: not yet), left: seconds until it ends, next: until the one after it begins, gap: the time between them, web: the page draws it itself, then: so it
 * does with the next one, k: the picture of the film }. The film runs on and on, round after round. As soon as a scene has gone by, the first picture of the next one is asked for */
export function sceneAt(n, r) {
  const e = EMBER[n]; if (!e) return null; const q = r - FIRST, lap = Math.max(0, Math.floor(q / e.round)), u = q - lap * e.round; let i = e.cuts.length - 1; while (i > 0 && u < e.cuts[i][1]) i--;
  const [name, at, len, , web, again, m] = e.cuts[i], { from, all } = pics(n), left = again ? 99 : at + len - u, to = e.cuts[i + 1] ? e.cuts[i + 1][1] : e.round + e.cuts[0][1], j = Math.floor((u - at) * FPS + 1e-4);
  return { name, i, web, r: u - at, left, len, lap, many: e.cuts.length, next: to - u, gap: to - at - len, then: (e.cuts[i + 1] || e.cuts[0])[4], k: lap * all.length + (left < -EDGE(n, to - at - len) || web ? from[i] + m : from[i] + clamp(j, 0, again ? 1e9 : m - 1)) };
}
