// For every page: are all photos loaded, and is the chosen srcset candidate sharp enough for the box it fills?
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [base,pagesJson]=process.argv.slice(2);const urls=Object.keys(JSON.parse(fs.readFileSync(pagesJson))).map(u=>u==='/'?'/?q=still':u);
const b=await chromium.launch();const report=[];const bytes={};
for(const [w,h,dpr] of [[1440,900,1],[1440,900,2],[390,844,3]]){const ctx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:dpr,reducedMotion:'reduce'});
 for(const u of urls){const p=await ctx.newPage();let kb=0;p.on('response',async r=>{if(r.url().includes('/img/foto/')){try{kb+=(await r.body()).length/1024}catch(e){}}});
  await p.goto(base+u,{waitUntil:'load'});
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}});
  await p.waitForLoadState('networkidle');
  const r=await p.evaluate(dpr=>[...document.querySelectorAll('img[srcset]')].map(i=>{const b=i.getBoundingClientRect();const cs=getComputedStyle(i);
    const vis=b.width>0&&b.height>0&&cs.visibility!=='hidden'&&cs.display!=='none';
    // object-fit:cover: the photo is scaled to cover the box, so the needed width depends on the box ratio
    const need=Math.max(b.width,b.height*1.5)*dpr;
    const src=(i.currentSrc||'').split('/').pop(),m=src.match(/-(\d+)\.webp/);return {src,nw:i.naturalWidth?(m?+m[1]:i.naturalWidth):0,need:Math.round(need),vis,complete:i.complete}}),dpr);
  for(const x of r){if(!x.vis)continue;
   if(!x.complete||!x.nw)report.push(['NOT LOADED',w,dpr,u,x.src]);
   else if(x.nw<Math.min(1536,x.need)*0.85)report.push(['SOFT',w,dpr,u,x.src,'has',x.nw,'needs',x.need])}
  bytes[w+'@'+dpr+' '+u]=Math.round(kb);await p.close()}
 await ctx.close()}
await b.close();
console.log(report.length?report.map(r=>r.join(' ')).join('\n'):'all photos loaded and sharp');
const top=Object.entries(bytes).sort((a,b)=>b[1]-a[1]).slice(0,6);console.log('heaviest pages (photo KB):',JSON.stringify(top))})();
