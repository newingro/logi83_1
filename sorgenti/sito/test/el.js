// Element screenshots: node mp/el.js base outdir width height "url|selector|name" ...
const {chromium}=require('playwright');
(async()=>{const [base,dir,w,h,...jobs]=process.argv.slice(2);const b=await chromium.launch();
const ctx=await b.newContext({viewport:{width:+w,height:+h},deviceScaleFactor:1,reducedMotion:'reduce'});
const pages={};
for(const j of jobs){const [u,sel,name]=j.split('|');
 let p=pages[u];if(!p){p=await ctx.newPage();await p.goto(base+u,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,50))}scrollTo(0,0)});
  await p.waitForLoadState('networkidle');await p.waitForTimeout(300);pages[u]=p}
 const out=dir+'/'+w+'_'+name+'.png';
 if(sel==='top')await p.screenshot({path:out});
 else{await p.addStyleTag({content:'.hd,.sn{position:relative!important;top:auto!important}'});const el=p.locator(sel).first();await el.scrollIntoViewIfNeeded();await p.waitForTimeout(200);await el.screenshot({path:out})}
 console.log(out)}
await b.close()})();
