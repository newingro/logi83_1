const {chromium}=require('playwright');
(async()=>{const [base,dir]=process.argv.slice(2);const b=await chromium.launch();
for(const [w,h] of [[1440,900],[390,844]]){const ctx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1});const p=await ctx.newPage();
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto(base+'/?q=still',{waitUntil:'load'});await p.waitForTimeout(2500);
 await p.screenshot({path:`${dir}/home_${w}_top.png`});
 const st=await p.evaluate(()=>({scene:window.__scene&&__scene().state,svc:document.querySelectorAll('#svl li').length,svcLinks:[...document.querySelectorAll('#svl a')].map(a=>a.getAttribute('href')),map:!!document.querySelector('#map svg'),areas:document.querySelectorAll('#areas div').length,header:!!document.querySelector('.hd .nv')}));
 console.log(w,JSON.stringify(st),errs);
 await p.evaluate(()=>document.querySelector('#servizi').scrollIntoView());await p.waitForTimeout(800);await p.screenshot({path:`${dir}/home_${w}_svc.png`});
 await p.evaluate(()=>document.querySelector('.ft').scrollIntoView());await p.waitForTimeout(500);await p.screenshot({path:`${dir}/home_${w}_foot.png`});
 // old hash route redirects to the new landing page
 await p.goto(base+'/#lp-ecommerce',{waitUntil:'load'});await p.waitForTimeout(800);console.log('redirect ->',p.url());
 await ctx.close()}
await b.close()})();
