'use strict';
{
/* Everything is drawn in "plate" units: a 1600 x 660 picture centred on the screen.
   u is the slider position: 0 = light, 1 = dark. */
const $ = id => document.getElementById(id);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mix = (a, b, t) => a + (b - a) * t, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };

const TOGGLES = [
 {id:'blade', tab:'Blade', name:'The Two-Sided Blade', hint:'Drag the handle, or tap to switch sides.', k:u=>800+(-2.3+4.6*u)*142.4, dark:.28, tex:{pl:'bpl',pm:'bpm',pd:'bpd',hl:'bhl',hm:'bhm',hd:'bhd'}},
 {id:'suns', tab:'Two suns', name:'Two Suns, One Ember Moon', hint:'Drag the suns down, or tap to bring the night.', k:u=>800+(-2.72+5.34*u)*139.1, dark:.25, tex:{pl:'spl',pm:'spm',pd:'spd',mo:'moon'}},
 {id:'jump', tab:'Long jump', name:'The Long Jump', hint:'Drag the ship, or tap to jump.', k:u=>800+(-2.35+4.65*u)*134.7, dark:.72, tex:{pl:'jpl',pm:'jpm',pd:'jpd',bl:'jbl',bd:'jbd',sh:'ship'}},
 {id:'lamps', tab:'Lamplighter', name:'The Lamplighter', hint:'Roll the robot, or tap to send it out for the night.', k:u=>452+696*u, dark:.3, tex:{pl:'ppl',pm:'ppm',pd:'ppd',pn:'ppn',bl:'rbl',bm:'rbm',bd:'rbd',wl:'rwl',wm:'rwm',wd:'rwd'}}
];

/* ---------- WebGL ---------- */
const cv = $('gl'), gl = cv.getContext('webgl2', {antialias:false, alpha:false, powerPreference:'high-performance', preserveDrawingBuffer:false});
const fx = $('fx'), g2 = fx.getContext('2d');
const tx = {};
function shader(type, src){ const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
  if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s; }
function program(fs){ const p = gl.createProgram();
  gl.attachShader(p, shader(gl.VERTEX_SHADER, '#version 300 es\nvoid main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0,1);}'));
  gl.attachShader(p, shader(gl.FRAGMENT_SHADER, COMMON + fs)); gl.linkProgram(p);
  if(!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
  const loc = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for(let i=0;i<n;i++){ const a = gl.getActiveUniform(p,i).name; loc[a] = gl.getUniformLocation(p,a); } return {p, loc}; }
async function texture(key){ if(tx[key]) return; const im = new Image(); im.src = ART[key]; await im.decode();
  const t = tx[key] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); }

/* ---------- state ---------- */
let cur = TOGGLES[0], u = 0, goal = 0, vel = 0, drag = null, tween = null, W = 0, H = 0, S = 1, dpr = 1, last = 0, clock = 0, slow = 0, dirty = true;
const lampFront = u => cur.k(u) + mix(-150, 270, u);
const uLampY = 330-139.1*(1.4+(.24-1.4)*26/28.1);
let lean = 0, lit = 0;
function size(){ W = innerWidth; H = innerHeight; dpr = Math.min(devicePixelRatio || 1, 2) * (slow ? .6 : 1);
  cv.width = Math.round(W*dpr); cv.height = Math.round(H*dpr); fx.width = cv.width; fx.height = cv.height;
  S = Math.min(W / (W < 620 ? 1290 : 1500), H / 760);
  const s = $('sw').style; s.width = 1160*S+'px'; s.height = 330*S+'px'; s.left = W/2-580*S+'px'; s.top = H/2-165*S+'px'; dirty = true; }
function paint(t){
  const c = cur, pr = c.prog; gl.viewport(0,0,cv.width,cv.height); gl.useProgram(pr.p);
  const U = (n,...v) => pr.loc[n] && gl['uniform'+v.length+'f'](pr.loc[n],...v);
  const x = c.k(u); U('uC',cv.width/2,cv.height/2); U('uS',S*dpr); U('uH',cv.height); U('uU',u); U('uT',calm?1:t); U('uV',vel); U('uK',x); U('uCalm',calm?1:0);
  if(c.id==='jump'){ // the engines follow the ship as it banks
    const L=(a,b,d)=>u<.5?mix(a,b,u*2):mix(b,d,u*2-1), r=Math.PI/180, a=52*r, b=L(-9,0,-5)*r, g=L(14,6,14)*r, sc=.92*134.7;
    const bob = calm?0:Math.sin(t*1.7)*2.5, y=330-L(.12,0,-.02)*134.7+bob;
    const rot=(X,Y,Z)=>{ const y1=Y*Math.cos(a)-Z*Math.sin(a), z1=Y*Math.sin(a)+Z*Math.cos(a), x2=X*Math.cos(b)+z1*Math.sin(b), z2=-X*Math.sin(b)+z1*Math.cos(b); return [x2*Math.cos(g)-y1*Math.sin(g), z2]; };
    const e=s=>{const q=rot(-1.02,s*.2,.03);return [x+q[0]*sc,y-q[1]*sc-10]}, d=rot(-1,0,0), l=Math.hypot(...d);
    U('uA',0,y,d[0]/l,-d[1]/l); U('uB',...e(-1),...e(1)); }
  if(c.id==='lamps'){ const idle=calm?0:1, look=clamp(vel*1.6,-1,1)||0, wander=idle*(Math.abs(vel)<.02?1:0);
    lean=mix(lean,clamp(-vel*.10,-.20,.20),.12);
    const lx=mix(look,Math.sin(t*.7)*Math.sin(t*.31)*.8,wander), ly=wander*Math.sin(t*.53)*.35, bk=idle&&(t%4.3)<.16?Math.abs((t%4.3)/.08-1):1;
    U('uA',lampFront(u),lx,uLampY,ly); U('uB',455-58*.86,lean+idle*Math.sin(t*1.9)*.012,(x-452)/(58*.86),idle*(Math.sin(t*2.6)*1.3+Math.min(Math.abs(vel),1.5)*Math.sin(t*31)*1.2)); U('uB2',bk); U('uC2',-47,-172); }
  let i=0; for(const [n,k] of Object.entries(c.tex)){ gl.activeTexture(gl.TEXTURE0+i); gl.bindTexture(gl.TEXTURE_2D,tx[k]); if(pr.loc[n]) gl.uniform1i(pr.loc[n],i); i++; }
  gl.drawArrays(gl.TRIANGLES,0,3);
}

/* ---------- sparks ---------- */
const parts = [];
function spark(x,y,vx,vy,c,life,r=1.6,g=520){ if(parts.length<420) parts.push({x,y,vx,vy,c,life,t:life,r,g}); }
const rnd = (a,b)=>a+Math.random()*(b-a);
let owed = 0;
function emit(dt){
  if(calm) return; const x = cur.k(u), sp = Math.min(Math.abs(vel),3);
  if(cur.id==='blade'){ const m = smooth(.12,.4,u)*(1-smooth(.6,.88,u)); owed += dt*(m*(drag?95:45)+sp*130);
    while(owed>1){ owed--; const s = Math.random()<u?-1:1; if((s>0&&u>.9)||(s<0&&u<.1)) continue; spark(x+s*165,331+rnd(-10,10),s*rnd(-40,360),rnd(-380,260),s>0?'255,178,84':'186,120,255',rnd(.25,.9)); } }
  if(cur.id==='lamps'){ const n=u<.22?0:clamp(Math.floor((lampFront(u)-376.6)/148)+1,0,7); if(n!==lit){ if(n>lit){ thud(660+n*70,640+n*70,.45,.07); for(let i=0;i<12;i++) spark(376.6+148*(n-1),uLampY,rnd(-120,120),rnd(-150,60),'255,190,100',rnd(.25,.7),1.1,240); } lit=n; } }
  if(cur.id==='suns'&&u>.8&&Math.random()<dt*2) spark(x+rnd(-50,50),300,rnd(-14,14),rnd(-40,-14),'255,120,50',rnd(1,2),1.3,-6);
}
function drawSparks(dt){ g2.setTransform(1,0,0,1,0,0); g2.clearRect(0,0,fx.width,fx.height); if(!parts.length) return;
  const k=S*dpr; g2.setTransform(k,0,0,k,fx.width/2-800*k,fx.height/2-330*k); g2.globalCompositeOperation='lighter'; g2.lineCap='round';
  for(let i=parts.length;i--;){ const p=parts[i]; p.t-=dt; if(p.t<=0){ parts.splice(i,1); continue; } p.vy+=p.g*dt; p.x+=p.vx*dt; p.y+=p.vy*dt; const a=Math.min(1,p.t/p.life*1.6), l=.022;
    for(const [w,o] of [[p.r*4.5,.16],[p.r*1.7,1]]){ g2.strokeStyle=`rgba(${p.c},${a*o})`; g2.lineWidth=w; g2.beginPath(); g2.moveTo(p.x,p.y); g2.lineTo(p.x-p.vx*l,p.y-p.vy*l); g2.stroke(); } }
  g2.globalCompositeOperation='source-over'; }

/* ---------- sound: made live, no recordings ---------- */
let AC=null, sndOn=true, voices={}, master;
function audio(){ if(AC||!sndOn) { AC&&AC.state==='suspended'&&AC.resume(); return; }
  const C=window.AudioContext||window.webkitAudioContext; if(!C) return; try{ AC=new C(); }catch{ return; }
  master=AC.createGain(); master.gain.value=.7; const cp=AC.createDynamicsCompressor(); master.connect(cp).connect(AC.destination);
  const nb=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate), d=nb.getChannelData(0); for(let i=0;i<d.length;i++) d[i]=Math.random()*2-1;
  const osc=(type,f)=>{ const o=AC.createOscillator(); o.type=type; o.frequency.value=f; o.start(); return o; }, noise=()=>{ const n=AC.createBufferSource(); n.buffer=nb; n.loop=true; n.start(); return n; };
  const voice=(srcs,type,f,q)=>{ const fl=AC.createBiquadFilter(); fl.type=type; fl.frequency.value=f; fl.Q.value=q; const g=AC.createGain(); g.gain.value=0; srcs.forEach(([s,a])=>{ const k=AC.createGain(); k.gain.value=a; s.connect(k).connect(fl); }); fl.connect(g).connect(master); return {g:g.gain,f:fl.frequency,o:srcs.map(s=>s[0])}; };
  voices={ hum:voice([[osc('sawtooth',74),.5],[osc('sawtooth',74.9),.5],[osc('triangle',148),.5]],'lowpass',420,3), fizz:voice([[noise(),1]],'bandpass',3600,.8),
    pad:voice([[osc('sine',220),.4],[osc('sine',277),.3],[osc('sine',330),.3]],'lowpass',1400,.3), wind:voice([[noise(),1]],'bandpass',500,1.1), sub:voice([[osc('sine',46),1],[osc('sawtooth',46.4),.16]],'lowpass',170,1), fire:voice([[noise(),1]],'lowpass',900,.6) }; }
function thud(f0,f1,len,vol){ if(!AC||!sndOn) return; const o=AC.createOscillator(), g=AC.createGain(), t=AC.currentTime; o.frequency.setValueAtTime(f0,t); o.frequency.exponentialRampToValueAtTime(f1,t+len); g.gain.setValueAtTime(vol,t); g.gain.exponentialRampToValueAtTime(.0008,t+len); o.connect(g).connect(master); o.start(); o.stop(t+len); }
let energy=0;
function sound(dt){ if(!AC) return; const sp=Math.min(Math.abs(vel),3); energy=Math.max(energy-dt*.8, drag?.55:0, Math.min(1,sp*.8)); const e=sndOn?energy:0, t=AC.currentTime, mid=1-Math.abs(2*u-1);
  const set=(v,g,f)=>{ v.g.setTargetAtTime(g,t,.05); if(f) v.f.setTargetAtTime(f,t,.05); }, on=id=>cur.id===id?e:0; const v=voices;
  set(v.hum,on('blade')*.20,300+sp*420+mid*260); v.hum.o.forEach((o,i)=>o.frequency.setTargetAtTime([74,74.9,148][i]*mix(1.12,.84,u)*(1+sp*.12),t,.05));
  set(v.fizz,on('blade')*(.012+mid*.05)); 
  const fr=u<.5?[220,277,330]:[196,233,294]; v.pad.o.forEach((o,i)=>o.frequency.setTargetAtTime(fr[i]*mix(1,.75,u),t,.18)); set(v.pad,on('suns')*.22,mix(1600,520,u));
  const w=smooth(.16,.44,u)*(1-smooth(.56,.84,u)); set(v.wind,on('jump')*(.10+w*.5),300+w*2300+sp*400);
  set(v.sub,on('jump')*.22); set(v.fire,on('lamps')*(.05+sp*.12),240+sp*420); }

/* ---------- moving the slider ---------- */
const sw=$('sw');
function go(to,ms){ goal=to; sw.setAttribute('aria-checked',to===1); const from=u, d=Math.abs(to-from); if(calm||d<.002){ u=to; tween=null; dirty=true; return; }
  tween={from,to,t:0,ms:Math.max(220,ms*Math.pow(d,.7))}; }
function landed(){ if(cur.id==='blade') thud(goal?150:320,goal?48:160,.35,.35); if(cur.id==='lamps') [0,1,2].forEach(i=>setTimeout(()=>thud(goal?[700,560,420][i]:[520,700,980][i],goal?[660,500,300][i]:[600,820,1200][i],.13,.13),i*120)); if(cur.id==='jump') thud(130,38,.6,.5); if(cur.id==='suns') thud(goal?392:523,goal?390:520,1.4,.12); }
const span=()=> (cur.k(1)-cur.k(0))*S;
sw.addEventListener('pointerdown',e=>{ audio(); sw.setPointerCapture(e.pointerId); tween=null; drag={x:e.clientX,u,moved:0}; });
sw.addEventListener('pointermove',e=>{ if(!drag) return; const d=e.clientX-drag.x; drag.moved=Math.max(drag.moved,Math.abs(d)); if(drag.moved>5) u=clamp(drag.u+d/span()); });
const end=()=>{ if(!drag) return; const m=drag.moved; drag=null; if(m<=5) go(goal?0:1,2100); else { const flick=Math.abs(vel)>1.1?(vel>0?1:0):(u>.5?1:0); go(flick,900); } };
sw.addEventListener('pointerup',end); sw.addEventListener('pointercancel',end);
sw.addEventListener('keydown',e=>{ const k=e.key; if(![' ','Enter','ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(k)) return; e.preventDefault(); if(e.repeat) return; audio(); go(k===' '||k==='Enter'?(goal?0:1):(k==='ArrowRight'||k==='ArrowUp'?1:0),2100); });

let uiEls=[];
function theme(){ for(const el of uiEls){ el.classList.toggle('night',u>cur.dark); } }
function frame(now){ const dt=Math.min((now-last)/1000||.016,.05), raw=now-last; last=now; clock+=dt; const was=u;
  if(tween){ tween.t+=dt*1000; const q=clamp(tween.t/tween.ms), e=q<.5?4*q*q*q:1-Math.pow(-2*q+2,3)/2; u=mix(tween.from,tween.to,e); if(q>=1){ u=tween.to; tween=null; landed(); } }
  vel=mix(vel,(u-was)/dt,.35); if(Math.abs(vel)<.001) vel=0;
  if(!calm||dirty||drag||u!==was){ paint(clock); emit(dt); drawSparks(dt); theme(); dirty=false; } sound(dt);
  if(!slow&&clock>1.5){ frame.n=raw>42?(frame.n||0)+1:Math.max(0,(frame.n||0)-.5); if(frame.n>40){ slow=1; size(); } }
  requestAnimationFrame(frame); }

/* ---------- picking a slider ---------- */
const nav=document.querySelector('nav');
nav.innerHTML=TOGGLES.map(t=>`<button data-id="${t.id}">${t.tab}</button>`).join('');
uiEls=[...document.querySelectorAll('header,button')];
function pick(id){ cur=TOGGLES.find(t=>t.id===id)||TOGGLES[0]; tween=null; drag=null; parts.length=0; u=goal; vel=0; $('name').textContent=cur.name; $('hint').textContent=cur.hint; for(const b of nav.children) b.setAttribute('aria-current',b.dataset.id===cur.id); dirty=true; }
nav.addEventListener('click',e=>{ const id=e.target.dataset.id; if(id){ pick(id); try{ history.replaceState(null,'','#'+id); }catch{} } });
addEventListener('hashchange',()=>pick(location.hash.slice(1)));
$('snd').addEventListener('click',()=>{ sndOn=!sndOn; $('snd').textContent=sndOn?'Sound on':'Sound off'; $('snd').setAttribute('aria-pressed',sndOn); if(sndOn) audio(); });
$('cln').addEventListener('click',e=>{ document.body.classList.add('clean'); e.stopPropagation(); });
cv.addEventListener('click',()=>document.body.classList.remove('clean'));
addEventListener('keydown',e=>{ if(e.key==='Escape') document.body.classList.remove('clean'); });
addEventListener('resize',size);

(async()=>{ if(!gl){ $('wait').textContent='This page needs WebGL, which is turned off in this browser.'; return; }
  try{ await Promise.all([...new Set(TOGGLES.flatMap(t=>Object.values(t.tex)))].map(texture)); for(const t of TOGGLES) t.prog=program(SHADERS[t.id]); }
  catch(e){ console.error(e); $('wait').textContent='The pictures could not load. Please reload the page.'; return; }
  size(); pick(location.hash.slice(1)); $('wait').style.opacity=0;
  window.__t={set:(id,x)=>{pick(id);u=x;goal=x>.5?1:0;dirty=true}}; requestAnimationFrame(frame); })();
}
