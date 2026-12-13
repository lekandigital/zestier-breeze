// Differential model of curved leaf illumination. n fins, 9 parameters each.
// In local coordinates, x follows the leaf and y is across the leaf.
#include <cmath>
#include <algorithm>
extern "C" void illuminate(double *a, int n,int width,int height,double x0,double y0,double *work,double *grad,bool adjoint){
  for(int i=0;i<n;i++,a+=9,grad+=9){
    double c=std::cos(a[2]),s=std::sin(a[2]),l=a[3],w=a[4],k=a[5],cx=a[0]-x0,cy=a[1]-y0;
    double xl=4.1*l*fabs(c)+fabs(s)*(4.1*w+16.81*fabs(k));
    double yl=4.1*l*fabs(s)+fabs(c)*(4.1*w+16.81*fabs(k));
    int xlo=std::max(0,int(floor(cx-xl))),xhi=std::min(width,int(ceil(cx+xl)));
    int ylo=std::max(0,int(floor(cy-yl))),yhi=std::min(height,int(ceil(cy+yl)));
    for(int y=ylo;y<yhi;y++){
      for(int x=xlo;x<xhi;x++){
        double rx=x-cx,ry=y-cy;
        double X=c*rx+s*ry,Y=c*ry-s*rx;
        double u=X/l, v=(Y-k*u*u)/w;
        double d=u*u+v*v;
        if(d>16.81)continue;
        double mask=exp(-.5*d);
        double* q=work+3*(x+y*width);
        if(!adjoint){
          for(int j=0;j<3;j++)q[j]+=mask*a[6+j];
        }else{
          double m=mask*(q[0]*a[6]+q[1]*a[7]+q[2]*a[8]);
          double dv=m*v/w,du=(m*u-dv*2*k*u)/l;
          grad[0]+=du*c-dv*s; grad[1]+=du*s+dv*c;
          grad[2]+=X*dv-Y*du;
          grad[3]+=du*u; grad[4]+=dv*v; grad[5]+=dv*u*u;
          for(int j=0;j<3;j++)grad[6+j]+=q[j]*mask;
        }
      }
    }
  }
}
