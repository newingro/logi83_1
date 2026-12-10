const {chromium}=require('playwright');
(async()=>{const [base,dir,w,h,...urls]=process.argv.slice(2);const b=await chromium.launch();
const ctx=await b.newContext({viewport:{width:+w,height:+h},deviceScaleFactor:1,reducedMotion:'reduce'});
for(const u of urls){const p=await ctx.newPage();await p.goto(base+u,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)});await p.waitForTimeout(500);
 await p.screenshot({path:dir+'/'+w+(u.replace(/[\/?#=]/g,'_'))+'.png',fullPage:true});await p.close()}
await b.close()})();
