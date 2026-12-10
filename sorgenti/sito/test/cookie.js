// Cookie banner: first visit, X / Rifiuta / Accetta / Personalizza, footer reopen, expiry, attribution only with marketing consent.
const {chromium}=require('playwright');
(async()=>{const [base,dir]=process.argv.slice(2);const b=await chromium.launch();const R={};const errs=[];
const ctxOf=async(w,h)=>{const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,reducedMotion:'reduce'});return c};
const ck=async c=>{const x=(await c.cookies()).find(k=>k.name==='l83_consent');return x?JSON.parse(decodeURIComponent(x.value)):null};
const consentCalls=p=>p.evaluate(()=>dataLayer.filter(a=>a&&a[0]==='consent').map(a=>[a[1],a[2].ad_storage,a[2].analytics_storage]));
const banner=p=>p.evaluate(()=>{const e=document.querySelector('.ckb');return e?e.classList.contains('on'):false});
async function page(c,u){const p=await c.newPage();p.on('pageerror',e=>errs.push(u+': '+e.message));await p.goto(base+u,{waitUntil:'load'});await p.waitForTimeout(300);return p}
// 1. first visit + X
let c=await ctxOf(1440,900),p=await page(c,'/servizi');
R.first={banner:await banner(p),cookie:await ck(c),consent:await consentCalls(p),firstTab:await p.evaluate(()=>{const e=document.querySelector('.ckb');return !!e&&e.compareDocumentPosition(document.getElementById('main'))&Node.DOCUMENT_POSITION_FOLLOWING})};
if(dir)await p.screenshot({path:dir+'/ck-banner-1440.png'});
await p.click('.ckb [data-ck=x]');await p.waitForTimeout(100);
R.x={banner:await banner(p),cookie:await ck(c),consent:await consentCalls(p)};
await p.reload({waitUntil:'load'});await p.waitForTimeout(300);R.xReload={banner:await banner(p),consent:await consentCalls(p)};
// footer reopen: shows saved state, Escape closes, focus back on the button
await p.click('.ftb [data-cookie-prefs]');await p.waitForTimeout(100);
R.reopen={open:await p.evaluate(()=>document.querySelector('.ckd').open),s:await p.isChecked('[data-cat=s]'),m:await p.isChecked('[data-cat=m]')};
if(dir)await p.screenshot({path:dir+'/ck-prefs-1440.png'});
await p.keyboard.press('Escape');await p.waitForTimeout(100);
R.reopen.closed=!(await p.evaluate(()=>document.querySelector('.ckd').open));R.reopen.focus=await p.evaluate(()=>document.activeElement.matches('[data-cookie-prefs]'));
await c.close();
// 2. Accetta
c=await ctxOf(1440,900);p=await page(c,'/');await p.waitForFunction(()=>document.querySelector('.ckb.on'),null,{timeout:120000});
R.home={banner:await banner(p),z:await p.evaluate(()=>{const e=document.querySelector('.ckb'),r=e.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return e.contains(t)})};
if(dir)await p.screenshot({path:dir+'/ck-home-1440.png'});
await p.click('.ckb [data-ck=yes]');R.yes={cookie:await ck(c),consent:await consentCalls(p)};
p=await page(c,'/contatti');R.yesReload={banner:await banner(p),consent:await consentCalls(p)};await c.close();
// 3. Personalizza: misurazione only
c=await ctxOf(390,844);p=await page(c,'/campagne/outsourcing?kw=toscana&gclid=G1');
R.mob={banner:await banner(p),at:await p.evaluate(()=>sessionStorage.getItem('l83-at'))};
if(dir)await p.screenshot({path:dir+'/ck-banner-390.png'});
await p.click('.ckb [data-ck=prefs]');await p.waitForTimeout(150);if(dir)await p.screenshot({path:dir+'/ck-prefs-390.png'});
await p.click('.cksw:has([data-cat=s])');await p.click('.ckd [data-ck=save]');await p.waitForTimeout(100);
R.custom={cookie:await ck(c),consent:await consentCalls(p),at:await p.evaluate(()=>sessionStorage.getItem('l83-at')),banner:await banner(p)};
// then marketing on from the footer: attribution kept for the visit
await p.click('.lfoot [data-cookie-prefs]');await p.click('.cksw:has([data-cat=m])');await p.click('.ckd [data-ck=save]');await p.waitForTimeout(100);
R.mkt={cookie:await ck(c),at:await p.evaluate(()=>sessionStorage.getItem('l83-at'))};
await p.goto(base+'/servizi',{waitUntil:'load'});R.mktNext={at:await p.evaluate(()=>window.L83_AT&&L83_AT.gclid)};
await p.click('footer [data-cookie-prefs]');await p.click('.ckd [data-ck=no]');R.revoke={at:await p.evaluate(()=>sessionStorage.getItem('l83-at')),cookie:await ck(c)};
await c.close();
// 4. expired choice: banner again
c=await ctxOf(1440,900);await c.addCookies([{name:'l83_consent',value:encodeURIComponent(JSON.stringify({v:1,t:Date.now()-181*864e5,s:true,m:true})),url:base}]);
p=await page(c,'/azienda');R.expired={banner:await banner(p),consent:await consentCalls(p)};await c.close();
R.errs=errs;console.log(JSON.stringify(R,null,1));await b.close()})();
