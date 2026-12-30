'use strict';
/* Helpers shared by every slider's fragment shader. */
const COMMON = `#version 300 es
precision highp float;
uniform vec2 uC; uniform float uS, uH, uU, uT, uV, uK, uCalm;
uniform vec4 uA, uB; uniform float uB2; uniform vec2 uC2;
out vec4 o;
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n1(float x){ float i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(h1(i),h1(i+1.),f)*2.-1.; }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
vec4 spr(sampler2D t, vec2 p, vec2 c, vec2 s, float lod){ vec2 q=(p-c)/s+.5;
  vec4 k=textureLod(t,q,lod); if(lod<=0.) k=texture(t,q);
  vec2 e=smoothstep(vec2(0),vec2(.015),q)*smoothstep(vec2(0),vec2(.015),1.-q); return k*e.x*e.y; }
/* the plate, with its edges melting into a blurred extension that fills any screen */
vec4 wall(sampler2D t,float y){ vec4 k=vec4(0); for(int i=0;i<8;i++) k+=textureLod(t,vec2((float(i)+.5)/8.,y),3.5); return k/8.; }
vec4 plate(sampler2D t, vec2 p){ vec2 q=p/vec2(1600,660); vec2 d=max(abs(q-.5)-vec2(.44,.40),0.)/vec2(.06,.10);
  float m=smoothstep(0.,1.,length(d)); vec2 c=clamp(q,vec2(.03,.05),vec2(.97,.95));
  return mix(texture(t,clamp(q,.002,.998)),mix(textureLod(t,c,6.),wall(t,q.y<.5?.035:.965),smoothstep(.55,1.1,abs(q.y-.5))),m); }
vec3 scr(vec3 a, vec3 b){ return 1.-(1.-a)*(1.-clamp(b,0.,1.)); }
float w3a(float u){return clamp(1.-2.*u,0.,1.);} float w3b(float u){return 1.-abs(2.*u-1.);} float w3c(float u){return clamp(2.*u-1.,0.,1.);}
#define P vec2 p=(vec2(gl_FragCoord.x,uH-gl_FragCoord.y)-uC)/uS+vec2(800,330);
#define THREE(a,b,c,F) (F(a)*w3a(uU)+F(b)*w3b(uU)+F(c)*w3c(uU))
`;

/* Each file in this folder adds one slider's shader here. */
const SHADERS = {};
