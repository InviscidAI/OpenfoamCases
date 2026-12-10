#ifndef FREEZER_PHYSICS_H
#define FREEZER_PHYSICS_H
#include "fvCFD.H"
namespace Foam {
inline bool inCab(const vector& c, const label kind) {
 return kind==0 ? (c.x()>0.11 && c.x()<0.64 && c.y()>0.16 && c.y()<1.64) : (c.x()>0.16 && c.x()<0.79 && c.y()>0.27 && c.y()<0.83);
}
inline scalar uprightOpenShare(scalar t, label test) {
 if(test!=0) return 0;
 const scalar pi=constant::mathematical::pi,a=pi/2;
 scalar theta=t<=1 ? a*(1-cos(pi*t))/2 : t<20 ? a : t<=21 ? a*(1+cos(pi*(t-20)))/2 : 0;
 return min(scalar(1),scalar(2)*sin(theta/2));
}
inline scalar freezerMask(const vector& c, scalar h, scalar t, label kind, label test, vector& ub) {
 ub=vector::zero;
 scalar ramp=1,theta=0,om=0;
 if(kind==0) {
  // Upright geometry is fixed. Open share controls its resistance, not this mask.
  scalar d=max(mag(c.x()-0.67)-0.03,mag(c.y()-0.90)-0.80);
  return ramp*min(scalar(1),max(scalar(0),0.5-d/h));
 }
 const scalar pi=constant::mathematical::pi, a=80*pi/180;
 if(test!=1) {
  if(t<=1) {theta=a*(1-cos(pi*t))/2;om=a*pi*sin(pi*t)/2;}
  else if(t<20) theta=a;
  else if(t<=21) {theta=a*(1+cos(pi*(t-20)))/2;om=-a*pi*sin(pi*(t-20))/2;}
 }
 vector r=c-vector(0.10,0.86,c.z());
 scalar s=cos(theta)*r.x()+sin(theta)*r.y();
 scalar n=-sin(theta)*r.x()+cos(theta)*r.y();
 scalar d=max(mag(s-0.375)-0.375,mag(n)-0.03);
 ub=vector(-om*r.y(),om*r.x(),0);
 return min(scalar(1),max(scalar(0),0.5-d/h));
}
}
#endif
