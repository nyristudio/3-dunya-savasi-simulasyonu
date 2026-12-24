// film finish: bloom add, split tone, S curve, vignette, grain -> bgr8
#include <math.h>
#include <stdint.h>
void finish(const float*im,const float*bl,int w,int h,int bw,int bh,float bamt,const float*tint/*sh bgr, hi bgr*/,float sat,float contrast,float expo,
            const float*vig,const int8_t*grain,int gn,int gx,int gy,float gamt,uint8_t*out){
  float lut[4097]; for(int i=0;i<=4096;i++){ float x=i/1024.0f*expo; float k=0.72f; float y=x<k?x:k+(1-k)*(1-expf(-(x-k)/(1-k)*0.92f)); // yumusak omuz
     float c=y; float s=c*c*(3-2*c); c=c+(s-c)*contrast; c=c-0.012f*(1-c); lut[i]=c<0?0:(c>1?1:c);}
  #pragma omp parallel for
  for(int y=0;y<h;y++){ float fy=(y+0.5f)*bh/h-0.5f; if(fy<0)fy=0; int y0=(int)fy; if(y0>bh-2)y0=bh-2; float wy=fy-y0;
    for(int x=0;x<w;x++){ int i=y*w+x; float fx=(x+0.5f)*bw/w-0.5f; if(fx<0)fx=0; int x0=(int)fx; if(x0>bw-2)x0=bw-2; float wx=fx-x0;
      const float*a=bl+(y0*bw+x0)*3,*b=a+bw*3; float c[3];
      for(int k=0;k<3;k++){ float v=(a[k]*(1-wx)+a[k+3]*wx)*(1-wy)+(b[k]*(1-wx)+b[k+3]*wx)*wy; c[k]=im[i*3+k]+v*bamt; if(c[k]<0)c[k]=0; }
      float L=0.114f*c[0]+0.587f*c[1]+0.299f*c[2]; float hi=L/(L+0.35f), sh=1-hi;
      float g=grain[((y+gy)%gn)*gn+((x+gx)%gn)]*(1.0f/127)*gamt*(0.35f+1.3f*sh*sh+0.25f*hi);
      for(int k=0;k<3;k++){ float v=L+(c[k]-L)*sat; v*=(tint[k]*sh+tint[k+3]*hi)*vig[i]; if(v<0)v=0; float q=v*1024; if(q>4095)q=4095; int qi=(int)q; float f=q-qi; v=lut[qi]*(1-f)+lut[qi+1]*f; v=(v+g)*255.0f+0.5f; out[i*3+k]=v<0?0:(v>255?255:(uint8_t)v); }
    } } }
