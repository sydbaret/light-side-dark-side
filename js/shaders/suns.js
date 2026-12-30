'use strict';
SHADERS.suns = `uniform sampler2D pl,pm,pd,mo;
#define PL(t) plate(t,p)
const float HZ=356.;
vec3 g3(float t,vec3 a,vec3 b,vec3 c){ return t<.42?mix(a,b,t/.42):mix(b,c,(t-.42)/.58); }
vec3 sky(vec2 p){
  float t=clamp((HZ-p.y)/170.,0.,1.);
  vec3 c=g3(t,vec3(.97,.80,.66),vec3(.93,.82,.72),vec3(.58,.78,.78))*w3a(uU)+g3(t,vec3(.95,.55,.33),vec3(.87,.39,.45),vec3(.55,.28,.45))*w3b(uU)+g3(t,vec3(.28,.45,.50),vec3(.13,.25,.34),vec3(.045,.09,.17))*w3c(uU);
  float st=smoothstep(.55,.95,uU);
  for(int k=0;k<2;k++){ float g=22.+float(k)*13.; vec2 i=floor(p/g),f=fract(p/g)-.5; float r=h2(i+float(k)*31.); vec2 j=vec2(h2(i+3.),h2(i+7.))-.5;
    if(r>.72) c+=st*smoothstep(1.5,.2,length((f-j*.8)*g))*(.55+.45*sin(uT*(1.+3.*r)+r*40.))*vec3(.85,.95,1)*smoothstep(0.,40.,HZ-p.y); }
  float sink=smoothstep(.42,.82,uU);
  vec2 a=vec2(uK,330.-139.*mix(.36,.17,smoothstep(0.,.5,uU))+sink*150.), b=vec2(uK+mix(128.,42.,smoothstep(0.,.5,uU)),330.-139.*mix(.60,.10,smoothstep(0.,.5,uU))+sink*150.);
  float ra=mix(69.,62.,uU*2.), rb=mix(38.,42.,uU*2.), da=length(p-a), db=length(p-b), hot=w3b(uU);
  vec3 ca=mix(vec3(.98,.53,.33),vec3(1,.56,.40),hot), cb=mix(vec3(.90,1,.95),vec3(1,.92,.74),hot);
  c=scr(c,ca*exp(-max(da-ra,0.)/mix(26.,60.,hot))*mix(.35,.7,hot)*(1.-sink));
  c=mix(c,ca,smoothstep(1.2,-1.2,da-ra));
  c=scr(c,cb*exp(-max(db-rb,0.)/mix(18.,40.,hot))*mix(.3,.75,hot)*(1.-sink));
  c=mix(c,cb,smoothstep(1.2,-1.2,db-rb));
  float up=smoothstep(.56,.98,uU); vec2 m=vec2(uK,330.-139.*mix(-.85,.34,up));
  float dm=length(p-m); c=scr(c,vec3(.25,.75,.9)*exp(-max(dm-74.,0.)/26.)*.45*up);
  vec4 q=spr(mo,p,m,vec2(330,230),0.); c=c*(1.-q.a)+q.rgb*(1.+q.r*.25*sin(uT*2.2)*(1.-uCalm));
  c=scr(c,vec3(1,.35,.12)*spr(mo,p,m,vec2(330,230),4.).r*.5*up);
  return c; }
void main(){ P
  vec4 L=THREE(pl,pm,pd,PL); vec3 c;
  if(p.y<HZ) c=sky(p); else { float d=p.y-HZ; c=sky(vec2(p.x+n1(p.y*.5+uT*2.)*(1.+d*.12),HZ-d))*.86; }
  vec3 col=c*(1.-L.a)+L.rgb;
  float hot=w3b(uU); float d=length((p-vec2(uK,mix(280.,310.,hot)))*vec2(1,1.15));
  vec3 gl=mix(vec3(1,.75,.5)*.10,vec3(1,.45,.2)*.34,hot)*(1.-smoothstep(.6,.85,uU))+vec3(1,.25,.1)*.16*smoothstep(.75,1.,uU);
  col=scr(col,gl*exp(-d/150.));
  o=vec4(col,1); }`;
