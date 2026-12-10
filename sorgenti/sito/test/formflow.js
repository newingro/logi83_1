// Fills every step of each form with plausible answers and checks it reaches the result screen.
const {chromium}=require('playwright');
(async()=>{const [base,...urls]=process.argv.slice(2);const b=await chromium.launch();
const ctx=await b.newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'});
for(const u of urls){const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(base+u,{waitUntil:'load'});const forms=await p.$$('form[data-form]');
 for(let fi=0;fi<forms.length;fi++){const f=forms[fi];let steps=0;
  for(;steps<8;steps++){
   if(await f.$('.res'))break;
   await f.evaluate(f=>{f.querySelectorAll('input,select,textarea').forEach(el=>{
     if(el.type==='radio'){const n=el.name;if(!f.querySelector(`input[name="${n}"]:checked`))el.checked=true}
     else if(el.type==='checkbox'){if(!f.querySelector(`input[name="${el.name}"]:checked`))el.checked=true}
     else if(el.type==='file'){}
     else if(el.tagName==='SELECT'){if(!el.value){const o=[...el.options].find(o=>o.value);if(o)el.value=o.value}}
     else if(!el.value){el.value=el.type==='email'?'test@example.com':el.type==='tel'?'+39 333 0000000':el.type==='number'?'10':'Prova'}
     el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))})});
   await f.$eval('button[type=submit]',b=>b.click());await p.waitForTimeout(250)}
  const t=await f.evaluate(f=>({res:!!f.querySelector('.res'),txt:f.innerText.slice(0,160).replace(/\s+/g,' '),bad:/Prototipo|Dietro le quinte|sito vero/.test(f.innerText)}));
  console.log(u,'form',fi,'steps',steps,JSON.stringify(t))}
 if(errs.length)console.log(u,'ERR',errs);await p.close()}
await b.close()})();
