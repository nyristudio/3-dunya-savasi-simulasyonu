// 2.5D parallax: relief-march a depth map, two layers (front + inpainted back). Outputs remap coords.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC par.c -o par.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static inline float smp(const float*d,int w,int h,float x,float y){
  if(x<0)x=0; if(y<0)y=0; if(x>w-1.001f)x=w-1.001f; if(y>h-1.001f)y=h-1.001f;
  int xi=(int)x, yi=(int)y; float fx=x-xi, fy=y-yi; const float*p=d+yi*w+xi;
  return (p[0]*(1-fx)+p[1]*fx)*(1-fy)+(p[w]*(1-fx)+p[w+1]*fx)*fy;
}
// p = s + (o + (s-c) z)(D - f)  -> s = (p - (o - c z) k)/(1 + z k), k = D-f     (source px units)
void parallax(const float*d0,const float*d1,int sw,int sh,int ow,int oh,
              float scale,float rot,float cx,float cy,float shx,float shy,
              float ox,float oy,float z,float f,int steps,float thick,
              float*mx,float*my,float*lay,float*dep){
  float cr=cosf(rot)*scale, sr=sinf(rot)*scale;
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<oh;y++){
    for(int x=0;x<ow;x++){
      float px0=(x-ow*0.5f)+shx, py0=(y-oh*0.5f)+shy;
      float px=cx+cr*px0-sr*py0, py=cy+sr*px0+cr*py0;   // source-space target for depth==f
      float hitx=px,hity=py,hd=0; int got=0;
      float prevD=1.0f, prevs=0;
      for(int i=0;i<=steps;i++){
        float D=1.0f-(float)i/steps, k=D-f, q=1.0f/(1.0f+z*k);
        float sx=(px-(ox-cx*z)*k)*q, sy=(py-(oy-cy*z)*k)*q;
        float d=smp(d0,sw,sh,sx,sy);
        if(d>=D){
          if(d-D<thick || i==0){
            float a=prevD,b=D;
            for(int j=0;j<5;j++){ float m=0.5f*(a+b),km=m-f,qm=1.0f/(1.0f+z*km);
              float tx=(px-(ox-cx*z)*km)*qm, ty=(py-(oy-cy*z)*km)*qm;
              if(smp(d0,sw,sh,tx,ty)>=m) b=m; else a=m; }
            float kb=b-f,qb=1.0f/(1.0f+z*kb);
            hitx=(px-(ox-cx*z)*kb)*qb; hity=(py-(oy-cy*z)*kb)*qb; hd=b; got=1; break;
          }
        }
        prevD=D;
      }
      float L=0;
      if(!got){ // behind an edge: march the inpainted back layer
        prevD=1.0f; L=1;
        for(int i=0;i<=steps;i++){
          float D=1.0f-(float)i/steps, k=D-f, q=1.0f/(1.0f+z*k);
          float sx=(px-(ox-cx*z)*k)*q, sy=(py-(oy-cy*z)*k)*q;
          if(smp(d1,sw,sh,sx,sy)>=D||i==steps){ hitx=sx;hity=sy;hd=D; break; }
        }
      }
      int id=y*ow+x; mx[id]=hitx; my[id]=hity; lay[id]=L; dep[id]=hd;
    }
  }
}
// drifting particles (embers / rain / snow / ash) drawn as motion-blurred gaussian streaks, additive into float rgb
void streaks(float*img,int w,int h,int n,const float*p/*x,y,dx,dy,rad,r,g,b*/){
  for(int i=0;i<n;i++){ const float*q=p+i*8; float len=hypotf(q[2],q[3]); int k=(int)(len/ (q[4]*0.6f+0.4f))+1; if(k>64)k=64;
    float r=q[4]; int R=(int)(r*2.6f)+1; float s2=-0.5f/(r*r*0.36f+0.05f);
    for(int j=0;j<k;j++){ float t=(k==1)?0.f:((float)j/(k-1)-0.5f); float X=q[0]+q[2]*t,Y=q[1]+q[3]*t;
      int x0=(int)floorf(X)-R,x1=x0+2*R+1,y0=(int)floorf(Y)-R,y1=y0+2*R+1;
      if(x1<0||y1<0||x0>=w||y0>=h) continue; if(x0<0)x0=0; if(y0<0)y0=0; if(x1>=w)x1=w-1; if(y1>=h)y1=h-1;
      for(int yy=y0;yy<=y1;yy++){ float*o=img+(yy*w+x0)*3; for(int xx=x0;xx<=x1;xx++,o+=3){
        float a=expf(s2*((xx-X)*(xx-X)+(yy-Y)*(yy-Y)))/k; o[0]+=a*q[5]; o[1]+=a*q[6]; o[2]+=a*q[7]; } } } }
}
