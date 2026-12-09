// Test the real-time scene: splash progress, device test, chosen tier or still fallback, scroll stops, errors.
// Serves /home/user/logi83-prototipo through request interception (no local server).
// usage: node stest.js d|m "?query" [prefix]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT='/home/user/logi83-prototipo',OUT='/tmp/claude-0/s/824075182483/scratchpad/p4/';
const TY={'.html':'text/html','.js':'text/javascript','.json':'application/json','.webp':'image/webp','.png':'image/png','.svg':'image/svg+xml'};
const k=process.argv[2]||'d',Q=process.argv[3]||'',PF=process.argv[4]||k;fs.mkdirSync(OUT,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext(k==='m'?{viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true}:{viewport:{width:1440,height:860}});
 const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(['error','warning'].includes(m.type()))errs.push(m.type()+' '+m.text().slice(0,300))});
 await p.route('http://site.local/**',async r=>{const u=new URL(r.request().url());const f=path.join(ROOT,decodeURIComponent(u.pathname==='/'?'/index.html':u.pathname));
  if(!f.startsWith(ROOT)||!fs.existsSync(f))return r.fulfill({status:404,body:''});
  const body=fs.readFileSync(f);await new Promise(z=>setTimeout(z,f.endsWith('three.min.js')?300:0));
  r.fulfill({status:200,body,headers:{'content-type':TY[path.extname(f)]||'application/octet-stream','content-length':String(body.length)}})});
 const t0=Date.now();await p.goto('http://site.local/'+Q);
 const seen=new Set();for(let i=0;i<40;i++){const s=await p.evaluate(()=>{const l=document.getElementById('load');return l?l.querySelector('p').textContent+' '+document.getElementById('lpc').textContent:'-'});seen.add(s.replace(/ \d+$/,''));
  if(i===3)await p.screenshot({path:OUT+PF+'-splash.png'});if(await p.evaluate(()=>document.getElementById('load').classList.contains('out')))break;await p.waitForTimeout(500)}
 await p.waitForFunction(()=>document.getElementById('load').classList.contains('out'),null,{timeout:300000});
 console.log(PF,'splash steps',JSON.stringify([...seen]));
 console.log(PF,'ready after',Date.now()-t0,'ms',JSON.stringify(await p.evaluate(()=>window.__scene())));
 await p.evaluate(()=>window.__snap=true);
 const info=await p.evaluate(()=>{const s=document.querySelector('#story');return{top:s.offsetTop,h:s.offsetHeight,ih:innerHeight}});
 const H=info.h-info.ih;
 for(const [i,f] of [[0,0],[1,.2],[2,.42],[3,.62],[4,.85],[5,1]]){await p.evaluate(y=>scrollTo(0,y),Math.round(H*f)+info.top);await p.waitForTimeout(f===1?9000:2500);
  await p.screenshot({path:OUT+PF+'-story'+i+'.png'})}
 const st=await p.evaluate(()=>window.__scene());console.log(PF,'after scroll',JSON.stringify({state:st.state,tier:st.tier,dpr:st.dpr,calls:st.calls,tris:st.tris,drops:st.drops}));
 console.log(PF,'errors',JSON.stringify(errs));await b.close()})();
