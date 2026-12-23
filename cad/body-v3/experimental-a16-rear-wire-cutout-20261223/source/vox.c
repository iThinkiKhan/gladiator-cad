#include <math.h>
#include <stdlib.h>
#include <string.h>
/* winding along z. tri: n*9 floats. adds id into lab where inside */
void vox(const float*t,int n,const double*o,const int*N,unsigned short*lab,unsigned short id){
 int nx=N[0],ny=N[1],nz=N[2]; int*acc=calloc((size_t)nx*ny*(nz+1),4); int x0=nx,x1=-1,y0=ny,y1=-1;
 for(int i=0;i<n;i++){const float*a=t+9*i; double p[3][3]; for(int k=0;k<3;k++)for(int c=0;c<3;c++)p[k][c]=a[3*k+c]-o[c];
  double A=(p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[2][0]-p[0][0])*(p[1][1]-p[0][1]); if(fabs(A)<1e-12)continue;
  double mx=fmin(p[0][0],fmin(p[1][0],p[2][0])),Mx=fmax(p[0][0],fmax(p[1][0],p[2][0])),my=fmin(p[0][1],fmin(p[1][1],p[2][1])),My=fmax(p[0][1],fmax(p[1][1],p[2][1]));
  int i0=fmax(0,floor(mx)-1),i1=fmin(nx-1,ceil(Mx)+1),j0=fmax(0,floor(my)-1),j1=fmin(ny-1,ceil(My)+1);
  for(int x=i0;x<=i1;x++)for(int y=j0;y<=j1;y++){double X=x+.5137,Y=y+.4891;
   double u=((X-p[0][0])*(p[2][1]-p[0][1])-(p[2][0]-p[0][0])*(Y-p[0][1]))/A,v=((p[1][0]-p[0][0])*(Y-p[0][1])-(X-p[0][0])*(p[1][1]-p[0][1]))/A;
   if(u<0||v<0||u+v>1)continue; double z=p[0][2]+u*(p[1][2]-p[0][2])+v*(p[2][2]-p[0][2]); int k=(int)ceil(z-.5); if(k<0)k=0; if(k>nz)k=nz;
   acc[((size_t)x*ny+y)*(nz+1)+k]+=A>0?1:-1; if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}}
 for(int x=x0;x<=x1;x++)for(int y=y0;y<=y1;y++){int w=0;for(int k=0;k<nz;k++){w+=acc[((size_t)x*ny+y)*(nz+1)+k]; if(w)lab[((size_t)x*ny+y)*nz+k]=id;}}
 free(acc);}
/* BFS, 26 moves approximated by 6; returns path length, writes flat idx */
int bfs(const unsigned char*ok,const int*N,int s,int g,int*out,int cap){int nx=N[0],ny=N[1],nz=N[2];size_t T=(size_t)nx*ny*nz;int*pr=malloc(T*4),*q=malloc(T*4);memset(pr,255,T*4);size_t h=0,e=0;q[e++]=s;pr[s]=s;
 while(h<e){int c=q[h++];if(c==g)break;int z=c%nz,y=(c/nz)%ny,x=c/nz/ny;for(int dx=-1;dx<2;dx++)for(int dy=-1;dy<2;dy++)for(int dz=-1;dz<2;dz++){int a=x+dx,b=y+dy,d=z+dz;if(a<0||b<0||d<0||a>=nx||b>=ny||d>=nz)continue;int m=(a*ny+b)*nz+d;if(ok[m]&&pr[m]<0){pr[m]=c;q[e++]=m;}}}
 int n=0;if(pr[g]>=0){for(int c=g;n<cap;c=pr[c]){out[n++]=c;if(c==s)break;}}free(pr);free(q);return n;}
