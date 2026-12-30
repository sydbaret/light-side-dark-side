'use strict';
SHADERS.jump = `uniform sampler2D pl,pm,pd,bl,bd,sh;
#define PL(t) plate(t,p)
vec3 smear(sampler2D t,vec2 p,float L,float off){ vec3 c=vec3(0); float j=h2(p+uT)*(L>4.?1.:0.);
  for(int k=0;k<14;k++){ float s=(float(k)+j)/14.; vec2 q=vec2((p.x+off+(s-.5)*L-800.)/1200.+.5,(p.y-330.)/320.+.5); c+=texture(t,clamp(q,.004,.996)).rgb; } return c/14.; }
vec4 fr(float i,vec2 p,vec2 c){ vec2 q=(p-c)/vec2(384,300)+.5; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) return vec4(0);
  vec2 g=vec2(mod(i,3.),floor(i/3.)); return texture(sh,(g+clamp(q,.004,.996))/3.); }
vec3 flame(vec2 p,vec2 e,vec2 d,float L,vec3 c){ vec2 q=p-e; float x=dot(q,d), y=dot(q,vec2(-d.y,d.x)); float t=x/L;
  if(t<-.1||t>1.5) return vec3(0); float w=8.*(1.-smoothstep(0.,1.,t))*(1.+.18*n1(x*.12-uT*26.)); 
  float k=smoothstep(2.5,-2.5,abs(y)-w)*step(0.,x)*smoothstep(1.02,.8,t); float g=exp(-length(vec2(max(x-L*.6,0.)+min(x,0.),y))/14.);
  return mix(c,vec3(1),.75)*k*1.2+c*g*.75; }
void main(){ P
  vec4 L=THREE(pl,pm,pd,PL);
  float w=smoothstep(.16,.44,uU)*(1.-smoothstep(.56,.84,uU));
  float len=pow(w,1.5)*900.;
  vec3 a=smear(bl,p,len,uU*150.), b=smear(bd,p,len,(uU-1.)*150.);
  vec3 c=mix(a,b,smoothstep(.42,.58,uU));
  vec2 z=(p-vec2(800,330))/vec2(640,190); vec3 deep=mix(vec3(.50,.66,.97),vec3(.13,.24,.60),clamp(length(z),0.,1.));
  c=mix(c,deep,w*.85);
  float s=0.; vec3 sc=vec3(0);
  for(int k=0;k<4;k++){ float hh=3.2+float(k)*2.1; float r=floor(p.y/hh)+float(k)*77.; float q=h1(r), ln=mix(20.,520.,w)*(.5+q), gap=ln+300.+900.*h1(r+9.);
    float x=mod(p.x+uT*(260.+700.*h1(r+5.))*(1.+float(k)*.5)*(.3+w*2.2)+q*3000.,gap); float fy=abs(fract(p.y/hh)-.5)*2.;
    float m=smoothstep(0.,ln*.75,x)*smoothstep(ln,ln*.93,x)*smoothstep(.95,.25,fy)*step(.35,h1(r+2.)); sc+=m*mix(vec3(.55,.75,1),vec3(1,.96,.92),h1(r+4.))*(.5+.5*h1(r+6.)); }
  c=scr(c,sc*w*1.05);
  c=scr(c,vec3(.85,.93,1)*exp(-pow((uU-.5)/.055,2.))*clamp(abs(uV)*.9,0.,.85));
  float k=clamp(uU,0.,1.)*8., i=min(floor(k),7.); vec2 S=vec2(uK,uA.y);
  vec4 ship=mix(fr(i,p,S),fr(i+1.,p,S),k-i);
  vec3 fc=mix(vec3(1,.62,.28),vec3(.35,.80,1),smoothstep(.3,.7,uU)); float FL=mix(52.,95.,smoothstep(0.,1.,uU))+w*190.; FL*=1.+.06*n1(uT*17.);
  vec3 f=flame(p,uB.xy,uA.zw,FL,fc)+flame(p,uB.zw,uA.zw,FL,fc);
  c=scr(c,f*(1.-ship.a)); c=c*(1.-ship.a)+ship.rgb; c=scr(c,f*ship.a*.2);
  vec3 col=c*(1.-L.a)+L.rgb;
  col=scr(col,vec3(.6,.78,1)*w*.16*exp(-max(length((p-vec2(clamp(p.x,383.,1217.),330.)))-139.,0.)/70.)*step(.5,L.a));
  o=vec4(col,1); }`;
