#include <stdlib.h>
#include <math.h>
#include <string.h>
// persp: f>0 focal px ; ortho: f<0 => px per metre
void splat(const float*P,const unsigned char*C,long n,const float*R,const float*T,float f,float cx,float cy,int W,int H,float ps,float minr,float maxr,unsigned char*img,float*Z){
 for(long i=0;i<n;i++){float x=P[3*i]-T[0],y=P[3*i+1]-T[1],z=P[3*i+2]-T[2];
  float X=R[0]*x+R[1]*y+R[2]*z,Y=R[3]*x+R[4]*y+R[5]*z,D=R[6]*x+R[7]*y+R[8]*z;
  float s; if(f>0){if(D<0.08f)continue;s=f/D;}else s=-f;
  float u=cx+s*X,v=cy+s*Y,r=ps*s*0.5f; if(r<minr)r=minr; if(r>maxr)r=maxr;
  int x0=(int)ceilf(u-r),x1=(int)floorf(u+r),y0=(int)ceilf(v-r),y1=(int)floorf(v+r);
  if(x1<x0)x1=x0; if(y1<y0)y1=y0;
  if(x1<0||y1<0||x0>=W||y0>=H)continue; if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  float r2=r*r+0.6f;
  for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){ if(r>1.2f){float dx=a-u,dy=b-v;if(dx*dx+dy*dy>r2)continue;}
   long k=(long)b*W+a; if(D<Z[k]){Z[k]=D;img[3*k]=C[3*i];img[3*k+1]=C[3*i+1];img[3*k+2]=C[3*i+2];}}
 }}
void edl(const float*Z,unsigned char*img,int W,int H,int rad,float str,int ortho){
 float*S=malloc(sizeof(float)*(long)W*H);int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};
 for(long y=0;y<H;y++)for(long x=0;x<W;x++){long k=y*W+x;if(Z[k]>1e8){S[k]=1;continue;}
  float l=ortho?Z[k]/12.f:log2f(Z[k]),s=0;int c=0;for(int q=0;q<8;q++){long a=x+dx[q]*rad,b=y+dy[q]*rad;if(a<0||b<0||a>=W||b>=H)continue;c++;float z=Z[b*W+a];if(z>1e8)continue;float d=l-(ortho?z/12.f:log2f(z));if(d>0)s+=d>.06f?.06f:d;}
  S[k]=expf(-str*s/(c?c:1));}
 for(long k=0;k<(long)W*H;k++)for(int c=0;c<3;c++)img[3*k+c]=(unsigned char)(img[3*k+c]*S[k]);
 free(S);}
// soma bilinear: particulas em tela
void dust(const float*xy,const float*rgb,const float*w,long n,int W,int H,float*acc){
 for(long i=0;i<n;i++){float x=xy[2*i],y=xy[2*i+1];int a=(int)floorf(x),b=(int)floorf(y);if(a<0||b<0||a>=W-1||b>=H-1)continue;float u=x-a,v=y-b;
  float k[4]={(1-u)*(1-v),u*(1-v),(1-u)*v,u*v};long o[4]={(long)b*W+a,(long)b*W+a+1,(long)(b+1)*W+a,(long)(b+1)*W+a+1};
  for(int q=0;q<4;q++){float z=k[q]*w[i];float*p=acc+4*o[q];p[0]+=z*rgb[3*i];p[1]+=z*rgb[3*i+1];p[2]+=z*rgb[3*i+2];p[3]+=z;}}}
// discos antisserrilhados, composicao "over" em float RGB
void discs(const float*xy,const float*r,const float*rgb,const float*al,long n,int W,int H,float*im){
 for(long i=0;i<n;i++){float x=xy[2*i],y=xy[2*i+1],R=r[i],A=al[i];if(A<=0.002f||R<=0)continue;
  if(R<.7f){A*=R*R/.49f;R=.7f;}
  int x0=(int)floorf(x-R-1),x1=(int)ceilf(x+R+1),y0=(int)floorf(y-R-1),y1=(int)ceilf(y+R+1);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){float d=sqrtf((a-x)*(a-x)+(b-y)*(b-y)),k=R-d+.5f;if(k<=0)continue;if(k>1)k=1;k*=A;float*p=im+3*((long)b*W+a);for(int c=0;c<3;c++)p[c]+=(rgb[3*i+c]-p[c])*k;}}}
