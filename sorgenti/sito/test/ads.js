// Google Ads landings: ?kw= variants (title, preset), click attribution in the lead event, phone bar on mobile.
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [base,cases]=process.argv.slice(2);const C=JSON.parse(fs.readFileSync(cases));const b=await chromium.launch();const out=[];
for(const c of C){const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:1,reducedMotion:'reduce'});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{window.dataLayer=[]});
 await p.goto(base+c.url,{waitUntil:'load'});await p.waitForTimeout(300);
 const r=await p.evaluate(()=>({h1:document.querySelector('.lph h1').textContent,title:document.title,sub:document.querySelector('.lph .sub').textContent,
   at:sessionStorage.getItem('l83-at'),area:(document.querySelector('form [data-k="area"]')||{}).value||null,corsi:[...document.querySelectorAll('form input[name="corsi"]:checked')].map(x=>x.value)}));
 const bar=async()=>p.evaluate(()=>{const e=document.getElementById('lpbar');return e?e.classList.contains('on'):null});
 const top=await bar();
 await p.evaluate(()=>document.getElementById('lpform').scrollIntoView());await p.waitForTimeout(400);const atForm=await bar();
 await p.evaluate(()=>scrollTo(0,document.body.scrollHeight));await p.waitForTimeout(400);const bottom=await bar();
 if(c.shot)await p.screenshot({path:c.shot});
 // click to call, then go to a site page and back: attribution stays in the tab
 await p.evaluate(()=>{document.querySelector('a[href^="tel:"]').addEventListener('click',e=>e.preventDefault(),{once:true});document.querySelector('a[href^="tel:"]').click()});
 const call=await p.evaluate(()=>dataLayer.find(x=>x.event==='click_to_call')||null);
 // fill the form to the result
 const f=await p.$('form[data-form]');for(let s=0;s<8;s++){if(await f.$('.res'))break;
  await f.evaluate(f=>{f.querySelectorAll('input,select,textarea').forEach(el=>{
   if(el.type==='radio'){if(!f.querySelector(`input[name="${el.name}"]:checked`))el.checked=true}
   else if(el.type==='checkbox'){if(!f.querySelector(`input[name="${el.name}"]:checked`))el.checked=true}
   else if(el.type==='file'){}
   else if(el.tagName==='SELECT'){if(!el.value){const o=[...el.options].find(o=>o.value);if(o)el.value=o.value}}
   else if(!el.value){el.value=el.type==='email'?'test@example.com':el.type==='tel'?'+39 333 0000000':el.type==='number'?'10':'Prova'}
   el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))})});
  await f.$eval('button[type=submit]',x=>x.click());await p.waitForTimeout(250)}
 const lead=await p.evaluate(()=>dataLayer.filter(x=>x.event&&x.event!=='click_to_call').pop()||null);
 out.push({url:c.url,ok:r.h1===c.h1&&(!c.area||r.area===c.area||(lead&&lead.area===c.area))&&(!c.corsi||JSON.stringify(r.corsi)===JSON.stringify(c.corsi))&&top===false&&atForm===false&&bottom===true&&!!call&&!!lead&&(!c.gclid||(lead.gclid===c.gclid&&call.gclid===c.gclid))&&!errs.length,
  h1:r.h1,title:r.title,area:r.area,corsi:r.corsi,leadArea:lead&&lead.area,bar:[top,atForm,bottom],call:!!call,lead:lead&&{event:lead.event,esito:lead.esito,chi:lead.chi,gclid:lead.gclid,kw:lead.kw,utm_campaign:lead.utm_campaign,landing:lead.landing},errs});
 await ctx.close()}
console.log(JSON.stringify(out,null,1));await b.close()})();
