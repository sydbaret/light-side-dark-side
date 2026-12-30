'use strict';
SHADERS.lamps = `uniform sampler2D pl,pm,pd,pn,bl,bm,bd,wl,wm,wd;
#define PL(t) plate(t,p)
#define BO(t) spr(t,q,vec2(0),vec2(240,380),0.)
#define WH(t) spr(t,w,vec2(0),vec2(140,140),0.)
const float SZ=.86;
float lamp(float k){ return smoothstep(0.,46.,uA.x-(376.6+148.*k)); }
void main(){ P
  vec4 D=plate(pd,p); vec3 col=(plate(pl,p)*w3a(uU)+plate(pm,p)*w3b(uU)+D*w3c(uU)).rgb;
  /* each street lamp lights its own stretch of the street */
  float g=(p.x-376.6)/148., k0=floor(g), f=smoothstep(.2,.8,g-k0);
  float on=mix(lamp(clamp(k0,0.,6.)),lamp(clamp(k0+1.,0.,6.)),f)*smoothstep(.22,.62,uU);
  vec3 N=max(plate(pn,p).rgb-D.rgb,0.); col=scr(col,N*on*1.15);
  float gl=0.; for(int k=0;k<7;k++){ float a=lamp(float(k))*smoothstep(.22,.55,uU); vec2 d=p-vec2(376.6+148.*float(k),uA.z); gl+=a*(exp(-length(d)/9.)*.9+exp(-length(d)/34.)*.34)*(.95+.05*n1(uT*9.+float(k)*7.)); }
  col=scr(col,vec3(1,.66,.32)*gl);
  /* the robot: body leans on its wheel, wheel turns with the drag */
  vec2 axle=vec2(uK,uB.x); vec2 sh=(p-vec2(uK+12.,455.))/vec2(82.,11.); col*=1.-.55*exp(-dot(sh,sh)*1.2);
  float a=uB.y, ca=cos(a), sa=sin(a); vec2 r=(p-axle)/SZ; vec2 q=mat2(ca,-sa,sa,ca)*r-vec2(0,-92.3+uB.w);
  float b=uB.z, cb=cos(b), sb=sin(b); vec2 w=mat2(cb,-sb,sb,cb)*r;
  vec4 W=WH(wl)*w3a(uU)+WH(wm)*w3b(uU)+WH(wd)*w3c(uU); col=col*(1.-W.a)+W.rgb;
  vec4 B=BO(bl)*w3a(uU)+BO(bm)*w3b(uU)+BO(bd)*w3c(uU); col=col*(1.-B.a)+B.rgb;
  /* eye */
  vec2 e=q-vec2(10.1,-27.1); float R=33., d=length(e), in_=smoothstep(R,R-1.5,d);
  vec3 ec=mix(vec3(.30,.88,.92),vec3(1,.60,.20),smoothstep(.3,.7,uU));
  vec2 lk=uA.yw; vec2 i=e-lk*10.; i.y/=max(uB2,.06); float di=length(i);
  vec3 eye=ec*(smoothstep(20.,18.5,di)*(.55+.45*smoothstep(4.,18.,di))+.30*exp(-max(di-18.,0.)/6.));
  eye+=vec3(1)*smoothstep(2.6,1.2,abs(di-15.))*.35; eye*=1.-.88*smoothstep(8.5,7.,di);
  eye+=vec3(1)*smoothstep(3.8,2.6,length(e-lk*10.-vec2(-6,-7)))*uB2*.9;
  col=scr(col,eye*in_); col=scr(col,ec*exp(-max(d-R,0.)/16.)*mix(.05,.28,uU)*(1.-in_));
  vec2 an=q-uC2; col=scr(col,mix(vec3(1,.72,.35),vec3(1,.35,.14),uU)*exp(-length(an)/10.)*(.35+.35*sin(uT*3.)*(1.-uCalm)+.2*uU));
  o=vec4(col,1); }`;
