'use strict';
SHADERS.blade = `uniform sampler2D pl,pm,pd,hl,hm,hd;
#define PL(t) plate(t,p)
#define HI(t) spr(t,p,vec2(uK,330),vec2(480,240),0.)
vec3 blade(vec2 p,float a,float b,vec3 c,float sd,out float lit){
  lit=0.; float len=abs(b-a); if(len<4.) return vec3(0);
  float s=sign(b-a), x=(p.x-a)*s, y=p.y-331.; float t=uT;
  float tip=clamp((len-x)/70.,0.,1.), on=smoothstep(4.,120.,len);
  float w=9.5*sqrt(tip)*(1.+.07*n1(x*.05-t*9.+sd));
  vec2 q=vec2(x-clamp(x,0.,len-12.),y); float d=length(q);
  float core=smoothstep(1.6,-1.6,abs(y)-w)*step(0.,x)*step(x,len);
  float halo=(exp(-max(d-7.,0.)/11.)*.9+exp(-d/42.)*.5+exp(-d/150.)*.18)*mix(1.,smoothstep(1500.,1380.,abs(p.x-800.)+800.),.55);
  float fil=0.; float en=smoothstep(0.,40.,x)*smoothstep(0.,60.,len-x);
  for(int k=0;k<5;k++){ float f=float(k)*7.3+sd; float jt=floor(t*(11.+float(k)))*3.1;
    float am=15.+17.*abs(n1(x*.012+f-t*1.7));
    float yy=am*sin(x*(.021+.006*float(k))+f*2.-t*(5.+float(k)))+20.*n1(x*.045+f+t*3.)*n1(x*.02+jt)+5.*n1(x*.16+jt+f);
    float dd=abs(y-yy); fil+=(smoothstep(1.7,.3,dd)+.35*exp(-dd/5.))*(.45+.55*n1(x*.03+f-t*4.)); }
  fil=max(fil,0.)*en*step(0.,x)*step(x,len);
  lit=halo*on; float fl=.94+.06*n1(t*23.+sd);
  return (c*halo*fl+mix(c,vec3(1),.92)*core*1.6+mix(c,vec3(1),.55)*fil*1.0)*on; }
void main(){ P
  vec3 col=THREE(pl,pm,pd,PL).rgb;
  vec3 G=vec3(1,.60,.20), V=vec3(.60,.26,1);
  float a=uK+158., b=mix(mix(1346.,1419.,smoothstep(.05,.4,uU)),a,smoothstep(.72,.97,uU)), a2=uK-158., b2=mix(181.,a2,1.-smoothstep(.03,.28,uU));
  float l1,l2; vec3 g=blade(p,a,b,G,1.,l1), v=blade(p,a2,b2,V,9.,l2);
  vec4 sh=spr(hd,p,vec2(uK+10.,352.),vec2(500,260),4.5); col*=1.-.6*sh.a;
  col+=col*(G*l1+V*l2)*1.5;
  vec4 h=THREE(hl,hm,hd,HI); vec3 hc=h.rgb+h.rgb*(G*l1+V*l2)*.7;
  float behind=1.-h.a; 
  col=scr(col,(g+v)*behind); col=col*behind+hc;
  col=scr(col,(g+v)*h.a*.45);
  o=vec4(col,1); }`;
