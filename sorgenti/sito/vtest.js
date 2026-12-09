// Test the video scene player: splash, progress, scrubbing, settle on real frames, errors.
// Serves /home/user/logi83-prototipo through request interception (no local server).
// usage: node vtest.js d|m [outPrefix]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT='/home/user/logi83-prototipo',OUT='/tmp/claude-0/s/824075182483/scratchpad/p3/';
const TY={'.html':'text/html','.js':'text/javascript','.json':'application/json','.webp':'image/webp','.png':'image/png','.mp4':'video/mp4','.webm':'video/webm','.svg':'image/svg+xml'};
const k=process.argv[2]||'d';fs.mkdirSync(OUT,{recursive:true});
(async()=>{const b=await chromium.launch();
 const ctx=await b.newContext(k==='m'?{viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true}:{viewport:{width:1440,height:860}});
 const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+' '+m.text().slice(0,200))});
 await p.route('http://site.local/**',async r=>{const u=new URL(r.request().url());const f=path.join(ROOT,decodeURIComponent(u.pathname==='/'?'/index.html':u.pathname));
  if(!f.startsWith(ROOT)||!fs.existsSync(f))return r.fulfill({status:404,body:''});
  const body=fs.readFileSync(f);await new Promise(z=>setTimeout(z,f.endsWith('.mp4')||f.endsWith('.webm')?400:0));
  r.fulfill({status:200,body,headers:{'content-type':TY[path.extname(f)]||'application/octet-stream','content-length':String(body.length)}})});
 const t0=Date.now();await p.goto('http://site.local/');
 await p.waitForTimeout(150);await p.screenshot({path:OUT+k+'-splash.png'});
 await p.waitForTimeout(800);if(errs.length)console.log('early errors',JSON.stringify(errs));const ext=await p.evaluate(()=>window.__scene&&window.__scene().ext);
 await p.waitForFunction(()=>!document.getElementById('load'),null,{timeout:30000});
 console.log(k,'ext',ext,'splash gone after',Date.now()-t0,'ms');
 const info=await p.evaluate(()=>{const s=document.querySelector('#story'),q=window.__scene();return{top:s.offsetTop,h:s.offsetHeight,ih:innerHeight,n:q.n,real:q.real,ready:q.ready}});
 console.log(k,'meta',JSON.stringify(info));
 // smooth scroll through the story, count seeks
 await p.evaluate(()=>{window.__sk=0;document.querySelector('video').addEventListener('seeked',()=>window.__sk++)});
 const H=info.h-info.ih,t1=Date.now();
 for(let y=0;y<=H;y+=24){await p.evaluate(y=>scrollTo(0,y),info.top+y);await p.waitForTimeout(16)}
 const dt=(Date.now()-t1)/1000,sk=await p.evaluate(()=>window.__sk);
 console.log(k,'scrolled',H,'px in',dt.toFixed(1),'s, seeks',sk,'=',(sk/dt).toFixed(1),'/s');
 for(const [i,f] of [[0,0],[1,.2],[2,.42],[3,.62],[4,.85],[5,1]]){await p.evaluate(y=>scrollTo(0,y),Math.round(H*f)+info.top);await p.waitForTimeout(900);
  const st=await p.evaluate(()=>window.__scene());
  console.log(k,'stop',f,JSON.stringify(st));await p.screenshot({path:OUT+k+'-story'+i+'.png'})}
 console.log(k,'errors',JSON.stringify(errs));await b.close()})();
