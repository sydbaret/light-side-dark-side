// Opens the page and tries tap, drag and keyboard on every slider.  npm i playwright && node tests/sliders.js
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:700,height:420}}); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+require('path').resolve(__dirname,'..','index.html')); await p.waitForFunction('window.__t');
const st=()=>p.getAttribute('#sw','aria-checked');
for(const t of ['Blade','Two suns','Long jump','Lamplighter']){ await p.click(`nav button:text-is("${t}")`); const r=await p.locator('#sw').boundingBox(), y=r.y+r.height/2;
 const a=await st(); await p.mouse.click(r.x+r.width*.5,y); await p.waitForTimeout(300); const c=await st();
 await p.waitForTimeout(3500); const x0=c==='true'?r.x+r.width*.8:r.x+r.width*.2, x1=c==='true'?r.x+r.width*.2:r.x+r.width*.8;
 await p.mouse.move(x0,y); await p.mouse.down(); for(let i=1;i<=12;i++){await p.mouse.move(x0+(x1-x0)*i/12,y); await p.waitForTimeout(40);} await p.waitForTimeout(400); await p.mouse.up(); await p.waitForTimeout(1500); const d=await st();
 await p.focus('#sw'); await p.keyboard.press('Space'); const e=await st(); await p.waitForTimeout(2500); await p.keyboard.press('ArrowLeft'); const f=await st(); await p.waitForTimeout(2500);
 console.log(t,'start',a,'tap',c,'drag back',d,'space',e,'left',f,p.url().split('#')[1]); }
await p.click('#cln'); await p.waitForTimeout(500); console.log('hidden',await p.evaluate("getComputedStyle(document.querySelector('nav')).opacity")); await p.keyboard.press('Escape'); await p.click('#snd'); console.log(await p.textContent('#snd'));
await b.close();})();
