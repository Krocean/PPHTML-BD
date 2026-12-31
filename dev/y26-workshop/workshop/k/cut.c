// 종이 오리기용 z-버퍼: 세모 번호(-1 빈 곳)와 1/z 만 낸다
#include <math.h>
#include <stdlib.h>
typedef float f;
void idz(int nv,const f*v,int nt,const int*t,const f*cam,int w,int h,f fo,f ox,f oy,int*id,f*iz){
  const f*C=cam+9; f*s=malloc(12*(size_t)nv); for(int i=0;i<w*h;i++){id[i]=-1; iz[i]=0;}
  for(int i=0;i<nv;i++){f p[3]={v[3*i]-C[0],v[3*i+1]-C[1],v[3*i+2]-C[2]}; f z=-(cam[2]*p[0]+cam[5]*p[1]+cam[8]*p[2]); if(z<.02f){s[3*i+2]=-1; continue;} s[3*i]=w*.5f+ox+fo*(cam[0]*p[0]+cam[3]*p[1]+cam[6]*p[2])/z; s[3*i+1]=h*.5f+oy-fo*(cam[1]*p[0]+cam[4]*p[1]+cam[7]*p[2])/z; s[3*i+2]=1/z;}
  for(int i=0;i<nt;i++){const f*a=s+3*t[3*i],*b=s+3*t[3*i+1],*c=s+3*t[3*i+2]; if(a[2]<=0||b[2]<=0||c[2]<=0) continue;
    f x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
    int X0=(int)ceilf(x0-.5f),X1=(int)floorf(x1-.5f),Y0=(int)ceilf(y0-.5f),Y1=(int)floorf(y1-.5f); if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=w)X1=w-1; if(Y1>=h)Y1=h-1; if(X0>X1||Y0>Y1) continue;
    f A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-9f) continue; f q=1/A;
    f ux=-(c[1]-b[1])*q,uy=(c[0]-b[0])*q,vx=-(a[1]-c[1])*q,vy=(a[0]-c[0])*q;
    for(int y=Y0;y<=Y1;y++){f py=y+.5f,px=X0+.5f; f u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*q,vv=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*q; for(int x=X0;x<=X1;x++,u+=ux,vv+=vx){f r=1-u-vv; if(u<-1e-5f||vv<-1e-5f||r<-1e-5f) continue; f z=u*a[2]+vv*b[2]+r*c[2]; int k=y*w+x; if(z>iz[k]){iz[k]=z; id[k]=i;}}} (void)uy;(void)vy;}
  free(s);}
