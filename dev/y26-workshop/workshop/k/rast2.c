// 찰흙 장면을 빨리 그리는 작은 그리개: 삼각형 z-버퍼, 넓은 빛의 부드러운 그림자(그림자 지도), 확산 + 거친 반사, 스스로 내는 빛, 가까운 틈의 어두움
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
#define DOT(a,b) ((a)[0]*(b)[0]+(a)[1]*(b)[1]+(a)[2]*(b)[2])
static inline f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline void norm3(f*v){f l=sqrtf(DOT(v,v)); l=l>1e-12f?1/l:0; v[0]*=l; v[1]*=l; v[2]*=l;}
// 점마다 부드러운 법선(각도 무게)
void normals(int nv,const f*v,int nt,const int*t,f*n){
  memset(n,0,sizeof(f)*3*nv);
  for(int i=0;i<nt;i++){const int*q=t+3*i; const f*p[3]={v+3*q[0],v+3*q[1],v+3*q[2]}; f e[3][3];
    for(int k=0;k<3;k++) for(int c=0;c<3;c++) e[k][c]=p[(k+1)%3][c]-p[k][c];
    f g[3]={e[0][1]*e[1][2]-e[0][2]*e[1][1], e[0][2]*e[1][0]-e[0][0]*e[1][2], e[0][0]*e[1][1]-e[0][1]*e[1][0]}; norm3(g); f l[3]; for(int k=0;k<3;k++) l[k]=sqrtf(DOT(e[k],e[k]))+1e-12f;
    for(int k=0;k<3;k++){int j=(k+2)%3; f c=-(DOT(e[k],e[j]))/(l[k]*l[j]); f a=acosf(clampf(c,-1,1)); f*m=n+3*q[k]; m[0]+=g[0]*a; m[1]+=g[1]*a; m[2]+=g[2]*a;}}
  for(int i=0;i<nv;i++) norm3(n+3*i);}
// s: 화면 x, y, 1/z (앞쪽이 양수).  id: 세모 번호(-1 빈 곳), iz: 1/z, bc: 무게중심 둘
static void raster(int W,int H,int nt,const int*t,const f*s,int*id,f*iz,f*bc){
  for(int i=0;i<nt;i++){const f*a=s+3*t[3*i],*b=s+3*t[3*i+1],*c=s+3*t[3*i+2]; if(a[2]<=0||b[2]<=0||c[2]<=0) continue;
    f x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
    int X0=(int)ceilf(x0-.5f),X1=(int)floorf(x1-.5f),Y0=(int)ceilf(y0-.5f),Y1=(int)floorf(y1-.5f); if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=W)X1=W-1; if(Y1>=H)Y1=H-1; if(X0>X1||Y0>Y1) continue;
    f A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-9f) continue; f q=1/A;
    for(int y=Y0;y<=Y1;y++){f py=y+.5f; for(int x=X0;x<=X1;x++){f px=x+.5f; f u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*q, v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*q, w=1-u-v; if(u<-1e-5f||v<-1e-5f||w<-1e-5f) continue;
      f z=u*a[2]+v*b[2]+w*c[2]; int k=y*W+x; if(z>iz[k]){iz[k]=z; if(id){id[k]=i; bc[2*k]=u; bc[2*k+1]=v;}}}}}}
typedef struct {f P[3],D[3],U[3],V[3],L[3],size,area; int kind,shadow;} Light;       // kind 0 넓은 원판, 1 점(공)
typedef struct {f R[9],T[3],k; int n; f*iz;} SMap;
#define SM 700
static void smap(SMap*m,const Light*l,const f*cen,f rad,int nv,const f*v,int nt,const int*t,f*tmp){
  f d[3]={cen[0]-l->P[0],cen[1]-l->P[1],cen[2]-l->P[2]}; f D=sqrtf(DOT(d,d)); norm3(d); f a[3]={0,0,1}; if(fabsf(d[2])>.95f){a[0]=1;a[2]=0;} f x[3]={d[1]*a[2]-d[2]*a[1],d[2]*a[0]-d[0]*a[2],d[0]*a[1]-d[1]*a[0]}; norm3(x); f y[3]={d[1]*x[2]-d[2]*x[1],d[2]*x[0]-d[0]*x[2],d[0]*x[1]-d[1]*x[0]};
  memcpy(m->R,x,12); memcpy(m->R+3,y,12); memcpy(m->R+6,d,12); memcpy(m->T,l->P,12); f s=rad/D; if(s>.92f)s=.92f; m->k=SM*.5f/(s/sqrtf(1-s*s)); m->n=SM; memset(m->iz,0,sizeof(f)*SM*SM);
  for(int i=0;i<nv;i++){f p[3]={v[3*i]-l->P[0],v[3*i+1]-l->P[1],v[3*i+2]-l->P[2]}; f z=DOT(d,p); if(z<.05f){tmp[3*i+2]=-1; continue;} tmp[3*i]=SM*.5f+m->k*DOT(x,p)/z; tmp[3*i+1]=SM*.5f+m->k*DOT(y,p)/z; tmp[3*i+2]=1/z;}
  raster(SM,SM,nt,t,tmp,0,m->iz,0);}
static f disk[24][2]; static int ready=0;
static void init(){if(ready)return; for(int i=0;i<24;i++){f r=sqrtf((i+.5f)/24),a=i*2.39996f; disk[i][0]=r*cosf(a); disk[i][1]=r*sinf(a);} ready=1;}
static f lit(const SMap*m,const Light*l,const f*p,const f*n){          // 0 그늘 .. 1 빛 (빛의 크기만큼 부드럽다)
  f q[3]={p[0]+n[0]*.010f-m->T[0],p[1]+n[1]*.010f-m->T[1],p[2]+n[2]*.010f-m->T[2]}; f z=DOT(m->R+6,q); if(z<.05f) return 1; f x=SM*.5f+m->k*DOT(m->R,q)/z,y=SM*.5f+m->k*DOT(m->R+3,q)/z; f R=l->size*.5f;
  f wide=clampf(R*.30f/z*m->k/ (z)*1.f,1.5f,26.f); f zb=0; int nb=0;
  for(int i=0;i<24;i+=2){int X=(int)(x+disk[i][0]*wide),Y=(int)(y+disk[i][1]*wide); if(X<0||Y<0||X>=SM||Y>=SM) continue; f w=m->iz[Y*SM+X]; if(w>0&&1/w<z-.006f){zb+=1/w; nb++;}}
  if(!nb) return 1; zb/=nb; f pen=clampf(R*(z-zb)/zb*m->k/z,1.2f,30.f); f s=0; for(int i=0;i<24;i++){f fx=x+disk[i][0]*pen-.5f,fy=y+disk[i][1]*pen-.5f; int X=(int)floorf(fx),Y=(int)floorf(fy); if(X<0||Y<0||X+1>=SM||Y+1>=SM){s+=1; continue;} fx-=X; fy-=Y; f b=z-.008f; const f*r=m->iz+Y*SM+X;
    #define T_(o) (r[o]>0&&1/r[o]<b?0.f:1.f)
    s+=(T_(0)*(1-fx)+T_(1)*fx)*(1-fy)+(T_(SM)*(1-fx)+T_(SM+1)*fx)*fy;}
  return s/24;}

#define SS 4
#define MIN(a,b) ((a)<(b)?(a):(b))
// 한 점이 빛 하나에서 받는 빛(확산 dif, 거친 반사 spe). 원판은 일곱 군데에서 온다
static inline void one(const Light*l,const f*p,const f*g,const f*e,f a2,f ne,f*dif,f*spe){
  f d0[3]={l->P[0]-p[0],l->P[1]-p[1],l->P[2]-p[2]}; f R=l->size*.5f; *dif=*spe=0; if(DOT(g,d0)<-R) return; int ns=l->kind?1:7; f D_=0,S_=0;
  for(int j=0;j<ns;j++){f dl[3]; f rr=j==0?0:R*.72f,a=j*1.0472f,ca=cosf(a)*rr,sa=sinf(a)*rr; for(int c=0;c<3;c++) dl[c]=d0[c]+(l->kind?0:ca*l->U[c]+sa*l->V[c]); f r2=DOT(dl,dl),ir=1/sqrtf(r2); for(int c=0;c<3;c++) dl[c]*=ir; f nl=DOT(g,dl); if(l->kind){f w=clampf(R*ir,0,.5f); nl=(nl+w)/(1+w); r2=fmaxf(r2,R*R);} if(nl<=0) continue; f cl=l->kind?1:-DOT(dl,l->D); if(cl<=0) continue; f fa=nl*cl/r2; D_+=fa;
    if(e){f h[3]={dl[0]+e[0],dl[1]+e[1],dl[2]+e[2]}; norm3(h); f nh=clampf(DOT(g,h),0,1),vh=clampf(DOT(e,h),0,1),q=nh*nh*(a2-1)+1,D=a2/(3.14159f*q*q+1e-9f),G=.5f/(nl*sqrtf(ne*ne*(1-a2)+a2)+ne*sqrtf(nl*nl*(1-a2)+a2)+1e-6f),x=1-vh,F=.04f+.96f*x*x*x*x*x; S_+=fa*D*G*F;}}
  *dif=D_/ns; *spe=S_/ns;}
// 물감 칸 8: 색3 스스로내는빛3 거칠기 0 / cam: R9 자리3 초점(px) / sj: 되비침을 내는 세모 번호, sw: 그 세모가 대표하는 넓이의 배수 / kb: 되비침 세기
void render(int nv,const f*v,int nt,const int*t,const int*tm,const unsigned char*flat,const f*mats,const f*cam,int W,int H,int nl,const Light*L,int ns,const int*sj,const f*sw,f kb,f*rgb,f*alpha,f*depth,f*info){
  init(); int w=W*SS,h=H*SS,N=w*h; f*n=malloc(12*nv),*s=malloc(12*nv); int*id=malloc(4*(size_t)N); f*iz=calloc(N,4),*bc=malloc(8*(size_t)N); normals(nv,v,nt,t,n); for(int i=0;i<N;i++) id[i]=-1; const f*C=cam+9; f fo=cam[12]*SS;
  f lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};
  for(int i=0;i<nv;i++){f p[3]={v[3*i]-C[0],v[3*i+1]-C[1],v[3*i+2]-C[2]}; f z=-(cam[2]*p[0]+cam[5]*p[1]+cam[8]*p[2]); if(z<.05f){s[3*i+2]=-1; continue;} f X=cam[0]*p[0]+cam[3]*p[1]+cam[6]*p[2],Y=cam[1]*p[0]+cam[4]*p[1]+cam[7]*p[2]; s[3*i]=w*.5f+fo*X/z; s[3*i+1]=h*.5f-fo*Y/z; s[3*i+2]=1/z;
    if(s[3*i]>-w*.3f&&s[3*i]<w*1.3f&&s[3*i+1]>-h*.3f&&s[3*i+1]<h*1.3f) for(int c=0;c<3;c++){if(v[3*i+c]<lo[c])lo[c]=v[3*i+c]; if(v[3*i+c]>hi[c])hi[c]=v[3*i+c];}}
  raster(w,h,nt,t,s,id,iz,bc);
  f cen[3],rad=0; for(int c=0;c<3;c++){cen[c]=(lo[c]+hi[c])*.5f; rad+=(hi[c]-lo[c])*(hi[c]-lo[c])*.25f;} rad=sqrtf(rad)*1.02f+.05f;
  SMap*M=calloc(nl,sizeof(SMap)); for(int i=0;i<nl;i++) if(L[i].shadow){M[i].iz=malloc(4*SM*SM); smap(M+i,L+i,cen,rad,nv,v,nt,t,s);}
  // 되비침: 세모 ns 개가 받은 빛을 물감 색으로 돌려준다(앞뒤 두 쪽)
  f*S=malloc(4*(size_t)ns*13); f*sx=S,*sy=S+ns,*sz=S+2*ns,*nx=S+3*ns,*ny=S+4*ns,*nz=S+5*ns,*sa=S+6*ns,*B=S+7*ns;
  for(int i=0;i<ns;i++){int k=sj[i]; const f*a=v+3*t[3*k],*b=v+3*t[3*k+1],*c=v+3*t[3*k+2]; f u[3],q[3],g[3],p[3]; for(int j=0;j<3;j++){u[j]=b[j]-a[j]; q[j]=c[j]-a[j]; p[j]=(a[j]+b[j]+c[j])/3;} g[0]=u[1]*q[2]-u[2]*q[1]; g[1]=u[2]*q[0]-u[0]*q[2]; g[2]=u[0]*q[1]-u[1]*q[0]; f A=sqrtf(DOT(g,g)); norm3(g); sx[i]=p[0];sy[i]=p[1];sz[i]=p[2];nx[i]=g[0];ny[i]=g[1];nz[i]=g[2]; sa[i]=A*.5f*sw[i]; const f*m=mats+8*tm[k];
    for(int side=0;side<2;side++){f gg[3]={side?-g[0]:g[0],side?-g[1]:g[1],side?-g[2]:g[2]}; f E[3]={0,0,0}; for(int l=0;l<nl;l++){f d,sp; one(L+l,p,gg,0,0,0,&d,&sp); if(d<=0) continue; if(L[l].shadow) d*=lit(M+l,L+l,p,gg); for(int c_=0;c_<3;c_++) E[c_]+=L[l].L[c_]*d;} for(int c_=0;c_<3;c_++) B[(side*3+c_)*ns+i]=m[c_]*E[c_]/3.14159f+m[3+c_];}}
  // 보이는 세모의 꼭짓점마다 되비친 빛을 모은다(바깥쪽 E, 안쪽 E+3)
  char*see=calloc(nv,1); for(int i=0;i<N;i++) if(id[i]>=0){const int*q=t+3*id[i]; see[q[0]]=see[q[1]]=see[q[2]]=1;} f*I=calloc((size_t)nv*6,4); int seen=0;
  if(kb>0&&ns>0) for(int i=0;i<nv;i++) if(see[i]){seen++; f px=v[3*i],py=v[3*i+1],pz=v[3*i+2],gx=n[3*i],gy=n[3*i+1],gz=n[3*i+2],r0=0,r1=0,r2=0,q0=0,q1=0,q2=0;
    for(int j=0;j<ns;j++){f dx=sx[j]-px,dy=sy[j]-py,dz=sz[j]-pz,d2=dx*dx+dy*dy+dz*dz+1e-6f; f ci=gx*dx+gy*dy+gz*dz,cj=-(nx[j]*dx+ny[j]*dy+nz[j]*dz); f F=fabsf(ci)*fabsf(cj)/d2*sa[j]/(3.14159f*d2+sa[j]); f a=cj>0?F:0,b=cj>0?0:F; f x=a*B[j]+b*B[3*ns+j],y=a*B[ns+j]+b*B[4*ns+j],z=a*B[2*ns+j]+b*B[5*ns+j]; f o=ci>0?1.f:0.f,k=1-o; r0+=x*o; r1+=y*o; r2+=z*o; q0+=x*k; q1+=y*k; q2+=z*k;}
    f*o=I+6*i; f k=kb*3.14159f; o[0]=r0*k;o[1]=r1*k;o[2]=r2*k;o[3]=q0*k;o[4]=q1*k;o[5]=q2*k;}
  long shades=0;
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){f*o=rgb+3*(y*W+x); o[0]=o[1]=o[2]=0; int kk[6],rp[6],ct[6],ng=0,hit=0; f zz[6],best[6],zm=1e5f;
    for(int j=0;j<SS;j++) for(int i=0;i<SS;i++){int k=(y*SS+j)*w+x*SS+i; if(id[k]<0) continue; hit++; f z=1/iz[k]; if(z<zm) zm=z; int m=tm[id[k]],q; f dd=(i-1.5f)*(i-1.5f)+(j-1.5f)*(j-1.5f); for(q=0;q<ng;q++) if(kk[q]==m&&fabsf(zz[q]-z)<.05f) break; if(q==ng){if(ng==6) q=5; else {ng++; kk[q]=m; zz[q]=z; best[q]=1e9f; ct[q]=0;}} ct[q]++; if(dd<best[q]){best[q]=dd; rp[q]=k;}}
    alpha[y*W+x]=hit/(f)(SS*SS); depth[y*W+x]=zm;
    for(int q_=0;q_<ng;q_++){int k=rp[q_]; shades++; const int*q=t+3*id[k]; const f*m=mats+8*tm[id[k]]; f z=1/iz[k],u=bc[2*k],b=bc[2*k+1],r=1-u-b,p[3],g[3],a[3],bn[3]; for(int c=0;c<3;c++) a[c]=0; (void)bn;
      // s 는 그림자 지도를 만들며 덮였으므로 깊이를 다시 센다
      {f za[3]; for(int c=0;c<3;c++){const f*P_=v+3*q[c]; za[c]=-(cam[2]*(P_[0]-C[0])+cam[5]*(P_[1]-C[1])+cam[8]*(P_[2]-C[2]));} a[0]=u*z/za[0]; a[1]=b*z/za[1]; a[2]=r*z/za[2];}
      for(int c=0;c<3;c++){p[c]=a[0]*v[3*q[0]+c]+a[1]*v[3*q[1]+c]+a[2]*v[3*q[2]+c]; g[c]=a[0]*n[3*q[0]+c]+a[1]*n[3*q[1]+c]+a[2]*n[3*q[2]+c];}
      if(flat&&flat[id[k]]){f e1[3],e2[3]; for(int c=0;c<3;c++){e1[c]=v[3*q[1]+c]-v[3*q[0]+c]; e2[c]=v[3*q[2]+c]-v[3*q[0]+c];} g[0]=e1[1]*e2[2]-e1[2]*e2[1]; g[1]=e1[2]*e2[0]-e1[0]*e2[2]; g[2]=e1[0]*e2[1]-e1[1]*e2[0];}
      norm3(g); f e[3]={C[0]-p[0],C[1]-p[1],C[2]-p[2]}; norm3(e); int fl=0;
      {f e1[3],e2[3],fn[3]; for(int c=0;c<3;c++){e1[c]=v[3*q[1]+c]-v[3*q[0]+c]; e2[c]=v[3*q[2]+c]-v[3*q[0]+c];} fn[0]=e1[1]*e2[2]-e1[2]*e2[1]; fn[1]=e1[2]*e2[0]-e1[0]*e2[2]; fn[2]=e1[0]*e2[1]-e1[1]*e2[0]; if(DOT(fn,e)<0) fl=1;}       // 뒷면을 보고 있으면 뒤집는다(얇은 천)
      if(fl){g[0]=-g[0];g[1]=-g[1];g[2]=-g[2];} f nv_=DOT(g,e); if(nv_<.02f){for(int c=0;c<3;c++) g[c]+=(.02f-nv_)*e[c]; norm3(g);} f ne=clampf(DOT(g,e),.02f,1),al=m[6]*m[6],a2=al*al; f E[3]={0,0,0},Sp[3]={0,0,0};
      // 가까운 틈의 어두움(되비침에만)
      f occ=0; int cnt=0; int X0=k%w,Y0=k/w; f rr=clampf(.16f*fo/z,2*SS,40*SS); for(int i=1;i<24;i+=2){int X=X0+(int)(disk[i][0]*rr),Y=Y0+(int)(disk[i][1]*rr); if(X<0||Y<0||X>=w||Y>=h) continue; cnt++; int j=Y*w+X; if(id[j]<0) continue; f zj=1/iz[j],dd[3],cx=(X+.5f-w*.5f)/fo*zj,cy=-(Y+.5f-h*.5f)/fo*zj; for(int c=0;c<3;c++) dd[c]=C[c]+cam[3*c]*cx+cam[3*c+1]*cy-cam[3*c+2]*zj-p[c]; f dl=sqrtf(DOT(dd,dd))+1e-6f,co=DOT(g,dd)/dl; if(co>.12f) occ+=co*clampf(1.35f-dl/.30f,0,1);}
      f ao=1-clampf(1.3f*occ/(cnt?cnt:1),0,.75f);
      for(int i=0;i<nl;i++){f d,sp; one(L+i,p,g,e,a2,ne,&d,&sp); if(d<=0) continue; f sh=L[i].shadow?lit(M+i,L+i,p,g):1; for(int c=0;c<3;c++){E[c]+=L[i].L[c]*d*sh; Sp[c]+=L[i].L[c]*sp*sh;}}
      f wt=ct[q_]/(f)(SS*SS); f x5=1-ne; x5=x5*x5*x5*x5*x5; f Fr=.04f+.30f*x5; for(int c=0;c<3;c++){f in=(a[0]*I[6*q[0]+3*fl+c]+a[1]*I[6*q[1]+3*fl+c]+a[2]*I[6*q[2]+3*fl+c])*ao/3.14159f; o[c]+=wt*(m[c]*.955f*(E[c]/3.14159f+in)+Sp[c]+in*Fr+m[3+c]);}}}
  // 붓끝을 아주 조금 부드럽게(1.5 화소 거르개 흉내)
  f*T=malloc(16*(size_t)W*H); for(int i=0;i<W*H;i++){T[4*i]=rgb[3*i];T[4*i+1]=rgb[3*i+1];T[4*i+2]=rgb[3*i+2];T[4*i+3]=alpha[i];} const f k0=.80f,k1=.10f; f*Q=malloc(16*(size_t)W*H);
  for(int y=0;y<H;y++) for(int x=0;x<W;x++) for(int c=0;c<4;c++) Q[4*(y*W+x)+c]=k0*T[4*(y*W+x)+c]+k1*(T[4*(y*W+(x?x-1:0))+c]+T[4*(y*W+(x<W-1?x+1:x))+c]);
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){f*q=Q+4*(y*W+x),*u=Q+4*((y?y-1:0)*W+x),*d=Q+4*((y<H-1?y+1:y)*W+x); for(int c=0;c<3;c++) rgb[3*(y*W+x)+c]=k0*q[c]+k1*(u[c]+d[c]); alpha[y*W+x]=k0*q[3]+k1*(u[3]+d[3]);}
  {f*Z=Q; for(int i=0;i<W*H;i++) Z[i]=depth[i]; for(int y=0;y<H;y++) for(int x=0;x<W;x++) if(Z[y*W+x]>9e4f){f m=1e5f; if(x&&Z[y*W+x-1]<m)m=Z[y*W+x-1]; if(x<W-1&&Z[y*W+x+1]<m)m=Z[y*W+x+1]; if(y&&Z[(y-1)*W+x]<m)m=Z[(y-1)*W+x]; if(y<H-1&&Z[(y+1)*W+x]<m)m=Z[(y+1)*W+x]; depth[y*W+x]=m;}}
  if(info){info[0]=seen; info[1]=shades; info[2]=ns;}
  for(int i=0;i<nl;i++) if(M[i].iz) free(M[i].iz); free(M); free(n); free(s); free(id); free(iz); free(bc); free(S); free(see); free(I); free(T); free(Q);}

// ================================================================ 넓힌 판(render3): 해, 점 빛 그림자, 금속, 광칠, 꼭짓점마다 다른 물감, 비치는 물감
// 물감 칸 16: 0-2 색(x 무게)  3-5 내는 빛  6 거칠기  7 금속  8 앞면 반사 .08x세기(x 무게)  9 비침  10 광칠  11 광칠 거칠기  12 보풀  13 무게
#include <limits.h>
#define ML 16
#define NLAY 8
#define SM6 384
typedef struct {f R[9],T[3],k,z1; int n,ortho; f*iz;} SMap3;
static void raster3(int W,int H,int n,const int*list,const int*t,const f*s,int*id,f*iz,f*bc){
  for(int i_=0;i_<n;i_++){int i=list?list[i_]:i_; const f*a=s+3*t[3*i],*b=s+3*t[3*i+1],*c=s+3*t[3*i+2]; if(a[2]<=0||b[2]<=0||c[2]<=0) continue;
    f x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1])); if(x1<0||y1<0||x0>W||y0>H) continue;
    int X0=(int)ceilf(fmaxf(x0,0)-.5f),X1=(int)floorf(fminf(x1,W)-.5f),Y0=(int)ceilf(fmaxf(y0,0)-.5f),Y1=(int)floorf(fminf(y1,H)-.5f); if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=W)X1=W-1; if(Y1>=H)Y1=H-1; if(X0>X1||Y0>Y1) continue;
    f A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-9f) continue; f q=1/A;
    for(int y=Y0;y<=Y1;y++){f py=y+.5f; for(int x=X0;x<=X1;x++){f px=x+.5f; f u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*q, v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*q, w=1-u-v; if(u<-1e-5f||v<-1e-5f||w<-1e-5f) continue;
      f z=u*a[2]+v*b[2]+w*c[2]; int k=y*W+x; if(z>iz[k]){iz[k]=z; if(id){id[k]=i; bc[2*k]=u; bc[2*k+1]=v;}}}}}}
static void base_of(const f*d,f*x,f*y){f a[3]={0,0,1}; if(fabsf(d[2])>.95f){a[0]=1;a[2]=0;} x[0]=d[1]*a[2]-d[2]*a[1]; x[1]=d[2]*a[0]-d[0]*a[2]; x[2]=d[0]*a[1]-d[1]*a[0]; norm3(x); y[0]=d[1]*x[2]-d[2]*x[1]; y[1]=d[2]*x[0]-d[0]*x[2]; y[2]=d[0]*x[1]-d[1]*x[0];}
static void smap3(SMap3*m,const Light*l,const f*cen,f rad,int nv,const f*v,int n,const int*list,const int*t,f*tmp,f near){
  f d[3],x[3],y[3];
  if(l->kind==1){static const f DD[6][3]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}}; unsigned char*fc=malloc(nv); int*ls=malloc(4*(size_t)(n+1)); for(int i=0;i<nv;i++){f p[3]={v[3*i]-l->P[0],v[3*i+1]-l->P[1],v[3*i+2]-l->P[2]}; f a=fabsf(p[0]),b=fabsf(p[1]),c=fabsf(p[2]); fc[i]=a>=b&&a>=c?(p[0]>0?0:1):b>=c?(p[1]>0?2:3):(p[2]>0?4:5);}
    for(int q=0;q<6;q++){SMap3*o=m+q; memcpy(d,DD[q],12); base_of(d,x,y); memcpy(o->R,x,12); memcpy(o->R+3,y,12); memcpy(o->R+6,d,12); memcpy(o->T,l->P,12); o->n=SM6; o->ortho=0; o->k=SM6*.5f*.94f; o->iz=calloc(SM6*SM6,4); int c=0; for(int i_=0;i_<n;i_++){int i=list?list[i_]:i_; if(fc[t[3*i]]==q||fc[t[3*i+1]]==q||fc[t[3*i+2]]==q) ls[c++]=i;} if(!c) continue;
      for(int i=0;i<nv;i++){f p[3]={v[3*i]-l->P[0],v[3*i+1]-l->P[1],v[3*i+2]-l->P[2]}; f z=DOT(d,p); if(z<near){tmp[3*i+2]=-1; continue;} tmp[3*i]=SM6*.5f+o->k*DOT(x,p)/z; tmp[3*i+1]=SM6*.5f+o->k*DOT(y,p)/z; tmp[3*i+2]=1/z;} raster3(SM6,SM6,c,ls,t,tmp,0,o->iz,0);}
    free(fc); free(ls); return;}
  m->n=SM; m->iz=calloc(SM*SM,4);
  if(l->kind==2){memcpy(d,l->D,12); base_of(d,x,y); for(int c=0;c<3;c++) m->T[c]=cen[c]-d[c]*rad; m->ortho=1; m->z1=2.4f*rad; m->k=SM*.5f/rad; for(int i=0;i<nv;i++){f p[3]={v[3*i]-m->T[0],v[3*i+1]-m->T[1],v[3*i+2]-m->T[2]}; tmp[3*i]=SM*.5f+m->k*DOT(x,p); tmp[3*i+1]=SM*.5f+m->k*DOT(y,p); tmp[3*i+2]=m->z1-DOT(d,p);}}
  else {for(int c=0;c<3;c++) d[c]=cen[c]-l->P[c]; f D=sqrtf(DOT(d,d)); norm3(d); base_of(d,x,y); memcpy(m->T,l->P,12); f s=rad/D; if(s>.92f)s=.92f; m->ortho=0; m->k=SM*.5f/(s/sqrtf(1-s*s)); for(int i=0;i<nv;i++){f p[3]={v[3*i]-l->P[0],v[3*i+1]-l->P[1],v[3*i+2]-l->P[2]}; f z=DOT(d,p); if(z<near){tmp[3*i+2]=-1; continue;} tmp[3*i]=SM*.5f+m->k*DOT(x,p)/z; tmp[3*i+1]=SM*.5f+m->k*DOT(y,p)/z; tmp[3*i+2]=1/z;}}
  memcpy(m->R,x,12); memcpy(m->R+3,y,12); memcpy(m->R+6,d,12); raster3(SM,SM,n,list,t,tmp,0,m->iz,0);}
// 0 그늘 .. 1 빛. 빛의 크기만큼 부드럽다. su: 장면의 크기(사람 하나 = 1)
// 받는 면이 그 표본 자리에서 있을 깊이. 빛이 눕힌 면을 스쳐도 제 그림자 줄무늬가 생기지 않게 한다(더 가까운 쪽으로만 옮긴다)
static inline f onplane(f np,f den,f z,f su){if(np>=0||den>=0) return z; f r=np/den; return r<z?fmaxf(r,z-.5f*su):z;}
static f lit3(const SMap3*M,const Light*l,const f*p,const f*n,f su){
  const SMap3*m=M; f o_=.010f*su; if(l->kind==1){f a[3]={p[0]-l->P[0],p[1]-l->P[1],p[2]-l->P[2]}; f x=fabsf(a[0]),y=fabsf(a[1]),z=fabsf(a[2]); m=M+(x>=y&&x>=z?(a[0]>0?0:1):y>=z?(a[1]>0?2:3):(a[2]>0?4:5));} int S=m->n;
  f q[3]={p[0]+n[0]*o_-m->T[0],p[1]+n[1]*o_-m->T[1],p[2]+n[2]*o_-m->T[2]}; f z=DOT(m->R+6,q),R=l->size*.5f,x,y,b=.008f*su,wide,s=0; int nb=0; f zb=0; f N0=DOT(m->R,n)/m->k,N1=DOT(m->R+3,n)/m->k,N2=DOT(m->R+6,n),np=DOT(n,q),h=S*.5f-.5f;
  #define DEN(X,Y) (N0*((X)-h)+N1*((Y)-h)+N2)
  #define ORT(X,Y) (N2<-.02f?clampf((np-N0*((X)-h)-N1*((Y)-h))/N2,z-.5f*su,z):z)
  if(m->ortho){x=S*.5f+m->k*DOT(m->R,q); y=S*.5f+m->k*DOT(m->R+3,q); f w0=m->z1-z; wide=clampf(R*1.2f*su*m->k,1.5f,26.f); for(int i=0;i<24;i+=2){int X=(int)(x+disk[i][0]*wide),Y=(int)(y+disk[i][1]*wide); if(X<0||Y<0||X>=S||Y>=S) continue; f w=m->iz[Y*S+X]; if(w>m->z1-ORT(X,Y)+b){zb+=w-w0; nb++;}} if(!nb) return 1; zb/=nb; f pen=clampf(R*zb*m->k,1.2f,30.f); for(int i=0;i<24;i++){f fx=x+disk[i][0]*pen-.5f,fy=y+disk[i][1]*pen-.5f; int X=(int)floorf(fx),Y=(int)floorf(fy); if(X<0||Y<0||X+1>=S||Y+1>=S){s+=1; continue;} fx-=X; fy-=Y; const f*r=m->iz+Y*S+X; f B=m->z1+b;
      #define TO(o,i,j) (r[o]>B-ORT(X+i,Y+j)?0.f:1.f)
      s+=(TO(0,0,0)*(1-fx)+TO(1,1,0)*fx)*(1-fy)+(TO(S,0,1)*(1-fx)+TO(S+1,1,1)*fx)*fy;} s/=24; return nb<6?1-(1-s)*nb/6.f:s;}
  if(z<.01f*su) return 1; x=S*.5f+m->k*DOT(m->R,q)/z; y=S*.5f+m->k*DOT(m->R+3,q)/z; wide=clampf(R*.30f/(z*z)*m->k,1.5f,26.f);
  for(int i=0;i<24;i+=2){int X=(int)(x+disk[i][0]*wide),Y=(int)(y+disk[i][1]*wide); if(X<0||Y<0||X>=S||Y>=S) continue; f w=m->iz[Y*S+X]; if(w>0&&1/w<onplane(np,DEN(X,Y),z,su)-.75f*b){zb+=1/w; nb++;}}
  if(!nb) return 1; zb/=nb; f pen=clampf(R*(z-zb)/zb*m->k/z,1.2f,30.f); for(int i=0;i<24;i++){f fx=x+disk[i][0]*pen-.5f,fy=y+disk[i][1]*pen-.5f; int X=(int)floorf(fx),Y=(int)floorf(fy); if(X<0||Y<0||X+1>=S||Y+1>=S){s+=1; continue;} fx-=X; fy-=Y; const f*r=m->iz+Y*S+X;
    #define TP(o,i,j) (r[o]>0&&1/r[o]<onplane(np,DEN(X+i,Y+j),z,su)-b?0.f:1.f)
    s+=(TP(0,0,0)*(1-fx)+TP(1,1,0)*fx)*(1-fy)+(TP(S,0,1)*(1-fx)+TP(S+1,1,1)*fx)*fy;} s/=24; return nb<6?1-(1-s)*nb/6.f:s;}
// 빛 하나에서 받는 것: o[0] 확산, o[1] 반사(앞면 몫), o[2] 반사(스치는 몫), o[3] o[4] 광칠의 같은 둘
static void one3(const Light*l,const f*p,const f*g,const f*e,f al,f ac,f ne,f*o){
  for(int c=0;c<5;c++) o[c]=0; f R=l->size*.5f,r0=1; f d0[3]; if(l->kind==2){for(int c=0;c<3;c++) d0[c]=-l->D[c]; if(DOT(g,d0)<=0) return;} else {for(int c=0;c<3;c++) d0[c]=l->P[c]-p[c]; if(DOT(g,d0)<-R) return; r0=sqrtf(DOT(d0,d0))+1e-6f;}
  int ns=l->kind?1:7; f wd=(l->kind==2?R:R/r0)*.30f; al=clampf(fmaxf(al,wd),.0015f,1); ac=ac<0?-1:clampf(fmaxf(ac,wd),.0015f,1); f a2=al*al,c2=ac*ac;
  for(int j=0;j<ns;j++){f dl[3]; f rr=j==0?0:R*.72f,a=j*1.0472f,ca=cosf(a)*rr,sa=sinf(a)*rr; f r2=1; if(l->kind==2) memcpy(dl,d0,12); else {for(int c=0;c<3;c++) dl[c]=d0[c]+(l->kind?0:ca*l->U[c]+sa*l->V[c]); r2=DOT(dl,dl); f ir=1/sqrtf(r2); for(int c=0;c<3;c++) dl[c]*=ir;}
    f nl=DOT(g,dl); if(l->kind==1){f w=clampf(R/r0,0,.5f); nl=(nl+w)/(1+w); r2=fmaxf(r2,R*R);} if(nl<=0) continue; f cl=l->kind?1:-DOT(dl,l->D); if(cl<=0) continue; f fa=nl*cl/r2; o[0]+=fa;
    if(e){f h[3]={dl[0]+e[0],dl[1]+e[1],dl[2]+e[2]}; norm3(h); f nh=clampf(DOT(g,h),0,1),vh=clampf(DOT(e,h),0,1),x=1-vh,x5=x*x*x*x*x; f q=nh*nh*(a2-1)+1,D=a2/(3.14159f*q*q+1e-9f),G=.5f/(nl*sqrtf(ne*ne*(1-a2)+a2)+ne*sqrtf(nl*nl*(1-a2)+a2)+1e-6f); f s=fa*D*G; o[1]+=s*(1-x5); o[2]+=s*x5;
      if(ac>0){q=nh*nh*(c2-1)+1; D=c2/(3.14159f*q*q+1e-9f); G=.5f/(nl*sqrtf(ne*ne*(1-c2)+c2)+ne*sqrtf(nl*nl*(1-c2)+c2)+1e-6f); s=fa*D*G; o[3]+=s*(1-x5); o[4]+=s*x5;}}}
  f k=1.f/ns; for(int c=0;c<5;c++) o[c]*=k;}
static void shade3(int nl,const Light*L,const SMap3*M,const f*p,const f*g,const f*e,const f*m,const f*in,f su,f lim,f*re){
  f ne=clampf(DOT(g,e),.02f,1),al=m[6]*m[6],ac=m[10]>.001f?m[11]*m[11]:-1,E[3]={0,0,0},S0[3]={0,0,0},S5[3]={0,0,0},C[3]={0,0,0};
  for(int i=0;i<nl;i++){f o[5]; one3(L+i,p,g,m[13]>0?e:0,al,ac,ne,o); if(o[0]<=0) continue; f sh=L[i].shadow?lit3(M+6*i,L+i,p,g,su):1; if(sh<=0) continue; for(int c=0;c<3;c++){f k=L[i].L[c]*sh; E[c]+=k*o[0]; S0[c]+=k*o[1]; S5[c]+=k*o[2]; C[c]+=k*(.04f*o[3]+o[4]);}}
  f x=1-ne,x5=x*x*x*x*x,mt=m[7],ck=1-m[10]*(.04f+.96f*x5*.5f),mx=0; for(int c=0;c<3;c++){f F0=m[8]*(1-mt)+m[c]*mt,lin=E[c]/3.14159f+in[c]; re[c]=(m[c]*(1-mt)*.955f*lin+F0*S0[c]+m[13]*S5[c]+in[c]*(F0+m[13]*.30f*x5*(1-mt*.6f)))*ck+m[10]*(C[c]+in[c]*(.04f+.30f*x5))+m[12]*lin*.55f*x*x*x; if(re[c]>mx) mx=re[c];}
  if(mx>lim){f k=lim/mx; for(int c=0;c<3;c++) re[c]*=k;}}
static inline void matat(const f*mats,const int*moff,const f*vat,int m,const int*q,const f*a,f*o){if(moff[m]==INT_MIN){memcpy(o,mats+ML*m,ML*4); return;} const f*x=vat+(long)ML*(moff[m]+q[0]),*y=vat+(long)ML*(moff[m]+q[1]),*z=vat+(long)ML*(moff[m]+q[2]); for(int c=0;c<ML;c++) o[c]=a[0]*x[c]+a[1]*y[c]+a[2]*z[c];}
typedef struct {int m,k,ct; f z,best,u,b;} Lay;
typedef struct {const f*v,*n,*cam,*C,*I; const int*t; const unsigned char*flat;} Geo;
// 세모 k 의 무게중심 (u,b) 에서 자리, 법선(카메라 쪽), 되비친 빛
static void at3(const Geo*G,int k,f u,f b,f z,f*a,f*p,f*g,f*e,f*in){const int*q=G->t+3*k; const f*C=G->C,*cam=G->cam; f za[3]; for(int c=0;c<3;c++){const f*P=G->v+3*q[c]; za[c]=-(cam[2]*(P[0]-C[0])+cam[5]*(P[1]-C[1])+cam[8]*(P[2]-C[2]));} a[0]=u*z/za[0]; a[1]=b*z/za[1]; a[2]=(1-u-b)*z/za[2]; f s=a[0]+a[1]+a[2]; if(s>1e-6f){s=1/s; a[0]*=s;a[1]*=s;a[2]*=s;}
  const f*A=G->v+3*q[0],*B=G->v+3*q[1],*D=G->v+3*q[2]; for(int c=0;c<3;c++){p[c]=a[0]*A[c]+a[1]*B[c]+a[2]*D[c]; g[c]=a[0]*G->n[3*q[0]+c]+a[1]*G->n[3*q[1]+c]+a[2]*G->n[3*q[2]+c];}
  f e1[3],e2[3],fn[3]; for(int c=0;c<3;c++){e1[c]=B[c]-A[c]; e2[c]=D[c]-A[c]; e[c]=C[c]-p[c];} norm3(e); fn[0]=e1[1]*e2[2]-e1[2]*e2[1]; fn[1]=e1[2]*e2[0]-e1[0]*e2[2]; fn[2]=e1[0]*e2[1]-e1[1]*e2[0]; if(G->flat&&G->flat[k]) memcpy(g,fn,12); norm3(g); int fl=DOT(fn,e)<0; if(fl){g[0]=-g[0];g[1]=-g[1];g[2]=-g[2];} f nv=DOT(g,e); if(nv<.02f){for(int c=0;c<3;c++) g[c]+=(.02f-nv)*e[c]; norm3(g);}
  for(int c=0;c<3;c++) in[c]=(a[0]*G->I[6*q[0]+3*fl+c]+a[1]*G->I[6*q[1]+3*fl+c]+a[2]*G->I[6*q[2]+3*fl+c])/3.14159f;}
// opt: 되비침, 장면 크기, 반사 한도, 렌즈를 민 만큼(화소) 둘 / mk: 물감마다 0 막힘, 1 비침 / moff: 꼭짓점마다 다른 물감이면 vat 에서 찾을 자리(더할 값), 아니면 INT_MIN
void render3(int nv,const f*v,int nt,const int*t,const int*tm,const unsigned char*flat,const f*mats,const int*mk,const int*moff,const f*vat,const f*cam,int W,int H,int nl,const Light*L,int ns,const int*sj,const f*sw,const f*opt,f*rgb,f*alpha,f*depth){
  init(); f kb=opt[0],su=opt[1],lim=opt[2]; int w=W*SS,h=H*SS; f px0=w*.5f+opt[3]*SS,py0=h*.5f+opt[4]*SS; size_t N=(size_t)w*h; f*n=malloc(12*(size_t)nv),*s=malloc(12*(size_t)nv),*tmp=malloc(12*(size_t)nv); int*id=malloc(4*N); f*iz=calloc(N,4),*bc=malloc(8*N); normals(nv,v,nt,t,n); for(size_t i=0;i<N;i++) id[i]=-1; const f*C=cam+9; f fo=cam[12]*SS;
  f lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};
  for(int i=0;i<nv;i++){f p[3]={v[3*i]-C[0],v[3*i+1]-C[1],v[3*i+2]-C[2]}; f z=-(cam[2]*p[0]+cam[5]*p[1]+cam[8]*p[2]); if(z<.02f*su){s[3*i+2]=-1; continue;} f X=cam[0]*p[0]+cam[3]*p[1]+cam[6]*p[2],Y=cam[1]*p[0]+cam[4]*p[1]+cam[7]*p[2]; s[3*i]=px0+fo*X/z; s[3*i+1]=py0-fo*Y/z; s[3*i+2]=1/z;
    if(s[3*i]>-w*.3f&&s[3*i]<w*1.3f&&s[3*i+1]>-h*.3f&&s[3*i+1]<h*1.3f&&z<60*su) for(int c=0;c<3;c++){if(v[3*i+c]<lo[c])lo[c]=v[3*i+c]; if(v[3*i+c]>hi[c])hi[c]=v[3*i+c];}}
  int*op=malloc(4*(size_t)(nt+1)),*sd=malloc(4*(size_t)(nt+1)),*tr=malloc(4*(size_t)(nt+1)),no=0,nd=0,nr=0; for(int i=0;i<nt;i++){int m=tm[i]; if(mk[m]) tr[nr++]=i; else op[no++]=i; f q=moff[m]==INT_MIN?mats[ML*m+9]:(vat[(long)ML*(moff[m]+t[3*i])+9]+vat[(long)ML*(moff[m]+t[3*i+1])+9]+vat[(long)ML*(moff[m]+t[3*i+2])+9])/3; if(q<.5f) sd[nd++]=i;}
  raster3(w,h,no,op,t,s,id,iz,bc);
  f cen[3],rad=0; for(int c=0;c<3;c++){cen[c]=(lo[c]+hi[c])*.5f; rad+=(hi[c]-lo[c])*(hi[c]-lo[c])*.25f;} rad=sqrtf(rad)*1.02f+.05f*su;
  SMap3*M=calloc(6*nl+1,sizeof(SMap3)); for(int i=0;i<nl;i++) if(L[i].shadow) smap3(M+6*i,L+i,cen,rad,nv,v,nd,sd,t,tmp,.01f*su);
  f*S=malloc(4*(size_t)(ns+1)*13); f*sx=S,*sy=S+ns,*sz=S+2*ns,*nx=S+3*ns,*ny=S+4*ns,*nz=S+5*ns,*sa=S+6*ns,*B=S+7*ns; static const f third[3]={1.f/3,1.f/3,1.f/3};
  for(int i=0;i<ns;i++){int k=sj[i]; const f*a=v+3*t[3*k],*b=v+3*t[3*k+1],*c=v+3*t[3*k+2]; f u[3],q[3],g[3],p[3],m[ML]; for(int j=0;j<3;j++){u[j]=b[j]-a[j]; q[j]=c[j]-a[j]; p[j]=(a[j]+b[j]+c[j])/3;} g[0]=u[1]*q[2]-u[2]*q[1]; g[1]=u[2]*q[0]-u[0]*q[2]; g[2]=u[0]*q[1]-u[1]*q[0]; f A=sqrtf(DOT(g,g)); norm3(g); sx[i]=p[0];sy[i]=p[1];sz[i]=p[2];nx[i]=g[0];ny[i]=g[1];nz[i]=g[2]; sa[i]=A*.5f*sw[i]; matat(mats,moff,vat,tm[k],t+3*k,third,m);
    for(int side=0;side<2;side++){f gg[3]={side?-g[0]:g[0],side?-g[1]:g[1],side?-g[2]:g[2]}; f E[3]={0,0,0}; if(A>0) for(int l=0;l<nl;l++){f o[5]; one3(L+l,p,gg,0,0,-1,0,o); if(o[0]<=0) continue; if(L[l].shadow) o[0]*=lit3(M+6*l,L+l,p,gg,su); for(int c_=0;c_<3;c_++) E[c_]+=L[l].L[c_]*o[0];} for(int c_=0;c_<3;c_++) B[(side*3+c_)*ns+i]=m[c_]*E[c_]/3.14159f+m[3+c_];}}
  char*see=calloc(nv,1); for(size_t i=0;i<N;i++) if(id[i]>=0){const int*q=t+3*id[i]; see[q[0]]=see[q[1]]=see[q[2]]=1;} for(int i=0;i<nr;i++){const int*q=t+3*tr[i]; see[q[0]]=see[q[1]]=see[q[2]]=1;} f*I=calloc((size_t)nv*6,4);
  if(kb>0&&ns>0) for(int i=0;i<nv;i++) if(see[i]){f px=v[3*i],py=v[3*i+1],pz=v[3*i+2],gx=n[3*i],gy=n[3*i+1],gz=n[3*i+2],r0=0,r1=0,r2=0,q0=0,q1=0,q2=0; f ep=1e-6f*su*su;
    for(int j=0;j<ns;j++){f dx=sx[j]-px,dy=sy[j]-py,dz=sz[j]-pz,d2=dx*dx+dy*dy+dz*dz+ep; f ci=gx*dx+gy*dy+gz*dz,cj=-(nx[j]*dx+ny[j]*dy+nz[j]*dz); f F=fabsf(ci)*fabsf(cj)/d2*sa[j]/(3.14159f*d2+sa[j]); f a=cj>0?F:0,b=cj>0?0:F; f x=a*B[j]+b*B[3*ns+j],y=a*B[ns+j]+b*B[4*ns+j],z=a*B[2*ns+j]+b*B[5*ns+j]; f o=ci>0?1.f:0.f,k=1-o; r0+=x*o; r1+=y*o; r2+=z*o; q0+=x*k; q1+=y*k; q2+=z*k;}
    f*o=I+6*i; f k=kb*3.14159f; o[0]=r0*k;o[1]=r1*k;o[2]=r2*k;o[3]=q0*k;o[4]=q1*k;o[5]=q2*k;}
  Geo G={v,n,cam,C,I,t,flat}; int WH=W*H; f*em=calloc(3*(size_t)WH,4); f gap=.05f*su;
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){f*o=rgb+3*(y*W+x),*eo=em+3*(y*W+x); o[0]=o[1]=o[2]=0; int kk[6],ct[6],ng=0,hit=0; size_t rp[6]; f zz[6],best[6],zm=1e5f;
    for(int j=0;j<SS;j++) for(int i=0;i<SS;i++){size_t k=(size_t)(y*SS+j)*w+x*SS+i; if(id[k]<0) continue; hit++; f z=1/iz[k]; if(z<zm) zm=z; int m=tm[id[k]],q; f dd=(i-1.5f)*(i-1.5f)+(j-1.5f)*(j-1.5f); for(q=0;q<ng;q++) if(kk[q]==m&&fabsf(zz[q]-z)<gap) break; if(q==ng){if(ng==6) q=5; else {ng++; kk[q]=m; zz[q]=z; best[q]=1e9f; ct[q]=0;}} ct[q]++; if(dd<best[q]){best[q]=dd; rp[q]=k;}}
    alpha[y*W+x]=hit/(f)(SS*SS); depth[y*W+x]=zm;
    for(int q_=0;q_<ng;q_++){size_t k=rp[q_]; f z=1/iz[k],a[3],p[3],g[3],e[3],in[3],m[ML],re[3]; at3(&G,id[k],bc[2*k],bc[2*k+1],z,a,p,g,e,in); matat(mats,moff,vat,tm[id[k]],t+3*id[k],a,m); f wt=ct[q_]/(f)(SS*SS);
      if(m[13]>0||m[12]>0||m[10]>0){f occ=0; int cnt=0; int X0=k%w,Y0=k/w; f rr=clampf(.16f*su*fo/z,2*SS,40*SS); for(int i=1;i<24;i+=2){int X=X0+(int)(disk[i][0]*rr),Y=Y0+(int)(disk[i][1]*rr); if(X<0||Y<0||X>=w||Y>=h) continue; cnt++; size_t j=(size_t)Y*w+X; if(id[j]<0) continue; f zj=1/iz[j],dd[3],cx=(X+.5f-px0)/fo*zj,cy=-(Y+.5f-py0)/fo*zj; for(int c=0;c<3;c++) dd[c]=C[c]+cam[3*c]*cx+cam[3*c+1]*cy-cam[3*c+2]*zj-p[c]; f dl=sqrtf(DOT(dd,dd))+1e-6f*su,co=DOT(g,dd)/dl; if(co>.12f) occ+=co*clampf(1.35f-dl/(.30f*su),0,1);}
        f ao=1-clampf(1.3f*occ/(cnt?cnt:1),0,.75f); for(int c=0;c<3;c++) in[c]*=ao; shade3(nl,L,M,p,g,e,m,in,su,lim,re); for(int c=0;c<3;c++) o[c]+=wt*re[c];}
      for(int c=0;c<3;c++) eo[c]+=wt*m[3+c];}}
  // 외톨이 밝은 점은 비친 빛에서만 눅인다(스스로 빛나는 불티는 그대로)
  {f*lu=malloc(4*(size_t)WH),*cp=malloc(12*(size_t)WH); memcpy(cp,rgb,12*(size_t)WH); for(int i=0;i<WH;i++) lu[i]=fmaxf(rgb[3*i],fmaxf(rgb[3*i+1],rgb[3*i+2]));
   for(int y=1;y<H-1;y++) for(int x=1;x<W-1;x++){int k=y*W+x; f a1=0,a2=0,a3=0; for(int j=-1;j<2;j++) for(int i=-1;i<2;i++) if(i||j){f q=lu[k+j*W+i]; if(q>a1){a3=a2;a2=a1;a1=q;} else if(q>a2){a3=a2;a2=q;} else if(q>a3) a3=q;} f cap=.5f*(a2+a3)*1.08f+.01f; if(lu[k]>cap){f r=cap/lu[k]; for(int c=0;c<3;c++) rgb[3*k+c]=cp[3*k+c]*r;}} free(lu); free(cp);}
  for(int i=0;i<3*WH;i++) rgb[i]+=em[i];
  // 비치는 것들: 화소마다 겹을 모아 먼 것부터 얹는다
  if(nr){Lay*Y=malloc(sizeof(Lay)*NLAY*(size_t)WH); unsigned char*yn=calloc(WH,1);
    for(int i_=0;i_<nr;i_++){int i=tr[i_]; const f*a=s+3*t[3*i],*b=s+3*t[3*i+1],*c=s+3*t[3*i+2]; if(a[2]<=0||b[2]<=0||c[2]<=0) continue; f x0=fmaxf(fminf(a[0],fminf(b[0],c[0])),0),x1=fminf(fmaxf(a[0],fmaxf(b[0],c[0])),w),y0=fmaxf(fminf(a[1],fminf(b[1],c[1])),0),y1=fminf(fmaxf(a[1],fmaxf(b[1],c[1])),h); if(x0>x1||y0>y1) continue; int X0=(int)ceilf(x0-.5f),X1=(int)floorf(x1-.5f),Y0=(int)ceilf(y0-.5f),Y1=(int)floorf(y1-.5f); if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=w)X1=w-1; if(Y1>=h)Y1=h-1; f A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-9f) continue; f q=1/A;
      for(int y=Y0;y<=Y1;y++){f py=y+.5f; for(int x=X0;x<=X1;x++){f px=x+.5f; f u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*q,v_=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*q,r=1-u-v_; if(u<-1e-5f||v_<-1e-5f||r<-1e-5f) continue; f zi=u*a[2]+v_*b[2]+r*c[2]; if(zi<=iz[(size_t)y*w+x]) continue; f z=1/zi; int P=(y/SS)*W+x/SS,g; Lay*l=Y+(size_t)P*NLAY; for(g=0;g<yn[P];g++) if(l[g].m==tm[i]&&fabsf(l[g].z-z)<gap) break; if(g==yn[P]){if(g==NLAY) continue; yn[P]++; l[g].m=tm[i]; l[g].z=z; l[g].ct=0; l[g].best=1e9f;} f dd=(x%SS-1.5f)*(x%SS-1.5f)+(y%SS-1.5f)*(y%SS-1.5f); l[g].ct++; if(dd<l[g].best){l[g].best=dd; l[g].k=i; l[g].u=u; l[g].b=v_; l[g].z=z;}}}}
    for(int P=0;P<WH;P++) if(yn[P]){Lay*l=Y+(size_t)P*NLAY; int c_=yn[P]; for(int i=1;i<c_;i++){Lay q=l[i]; int j=i-1; while(j>=0&&l[j].z<q.z){l[j+1]=l[j]; j--;} l[j+1]=q;}
      for(int i=0;i<c_;i++){f a[3],p[3],g[3],e[3],in[3],m[ML],re[3]={0,0,0}; at3(&G,l[i].k,l[i].u,l[i].b,l[i].z,a,p,g,e,in); matat(mats,moff,vat,l[i].m,t+3*l[i].k,a,m); f cv=l[i].ct/(f)(SS*SS),tt=clampf(m[9],0,1),pass=cv<=1?1-(1-tt)*cv:powf(tt,cv); if(m[13]>.002f) shade3(nl,L,M,p,g,e,m,in,su,lim,re); for(int c=0;c<3;c++) rgb[3*P+c]=rgb[3*P+c]*pass+(re[c]+m[3+c])*cv; alpha[P]=1-(1-alpha[P])*pass; if(pass<.5f&&l[i].z<depth[P]) depth[P]=l[i].z;}}
    free(Y); free(yn);}
  f*T=malloc(16*(size_t)WH); for(int i=0;i<WH;i++){T[4*i]=rgb[3*i];T[4*i+1]=rgb[3*i+1];T[4*i+2]=rgb[3*i+2];T[4*i+3]=alpha[i];} const f k0=.80f,k1=.10f; f*Q=malloc(16*(size_t)WH);
  for(int y=0;y<H;y++) for(int x=0;x<W;x++) for(int c=0;c<4;c++) Q[4*(y*W+x)+c]=k0*T[4*(y*W+x)+c]+k1*(T[4*(y*W+(x?x-1:0))+c]+T[4*(y*W+(x<W-1?x+1:x))+c]);
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){f*q=Q+4*(y*W+x),*u=Q+4*((y?y-1:0)*W+x),*d=Q+4*((y<H-1?y+1:y)*W+x); for(int c=0;c<3;c++) rgb[3*(y*W+x)+c]=k0*q[c]+k1*(u[c]+d[c]); alpha[y*W+x]=k0*q[3]+k1*(u[3]+d[3]);}
  {f*Z=Q; for(int i=0;i<WH;i++) Z[i]=depth[i]; for(int y=0;y<H;y++) for(int x=0;x<W;x++) if(Z[y*W+x]>9e4f){f m=1e5f; if(x&&Z[y*W+x-1]<m)m=Z[y*W+x-1]; if(x<W-1&&Z[y*W+x+1]<m)m=Z[y*W+x+1]; if(y&&Z[(y-1)*W+x]<m)m=Z[(y-1)*W+x]; if(y<H-1&&Z[(y+1)*W+x]<m)m=Z[(y+1)*W+x]; depth[y*W+x]=m;}}
  for(int i=0;i<6*nl;i++) if(M[i].iz) free(M[i].iz); free(M); free(n); free(s); free(tmp); free(id); free(iz); free(bc); free(op); free(sd); free(tr); free(S); free(see); free(I); free(em); free(T); free(Q);}
