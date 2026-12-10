// Home loading screen: logo frames while loading; cookie banner only after it; shield and back-to-top.
const {chromium}=require('playwright');
(async()=>{const [base,dir]=process.argv.slice(2);const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});const R={};
const c=await b.newContext({viewport:{width:1440,height:900}});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(base+'/?gpu&q=9',{waitUntil:'commit'});
const frames=[];let k=0;
for(let i=0;i<60;i++){await p.waitForTimeout(250);
 const st=await p.evaluate(()=>({loading:document.documentElement.classList.contains('loading'),now:(document.getElementById('lmk')||{}).getAttribute?.('aria-valuenow'),banner:!!document.querySelector('.ckb'),step:(document.querySelector('.lstep')||{}).textContent})).catch(()=>null);
 if(!st)continue;frames.push([i*250,st.now,st.loading,st.banner,st.step]);
 if(st.loading&&dir&&(k<6)&&+st.now>=[3,20,40,60,85,100][k]){await p.screenshot({path:`${dir}/ld-${String(k).padStart(2,'0')}-${st.now}.png`});k++}
 if(!st.loading&&st.banner)break}
R.frames=frames.filter((f,i)=>i%3===0||!f[2]);
R.bannerDuringLoading=frames.some(f=>f[2]&&f[3]);
await p.waitForTimeout(800);R.bannerAfter=await p.evaluate(()=>!!document.querySelector('.ckb.on'));
if(dir)await p.screenshot({path:dir+'/ld-after.png'});
await p.click('.ckb [data-ck=no]');await p.waitForTimeout(600);
R.fab=await p.evaluate(()=>{const f=document.querySelector('.ckf');return f&&f.classList.contains('on')});
await p.click('.ckf');await p.waitForTimeout(300);R.fabOpens=await p.evaluate(()=>document.querySelector('.ckd').open);await p.keyboard.press('Escape');
// back to top: hidden during the story, shown well below it, goes to the content under the 3D
const tot=await p.evaluate(()=>{const s=document.getElementById('story');return s.offsetTop+s.offsetHeight});
await p.evaluate(y=>scrollTo(0,y),Math.round(tot*.5));await p.waitForTimeout(500);R.totopInStory=await p.evaluate(()=>document.querySelector('.totop').classList.contains('on'));
await p.evaluate(y=>scrollTo(0,y),tot+2500);await p.waitForTimeout(500);R.totopBelow=await p.evaluate(()=>document.querySelector('.totop').classList.contains('on'));
if(dir)await p.screenshot({path:dir+'/ld-totop.png'});
await p.click('.totop');await p.waitForTimeout(1500);
R.afterClick=await p.evaluate(()=>{const s=document.getElementById('story'),n=s.nextElementSibling,hd=document.querySelector('.hd');return {storyBottom:Math.round(s.getBoundingClientRect().bottom),nextTop:Math.round(n.getBoundingClientRect().top),hd:hd.offsetHeight,focus:document.activeElement===n}});
// another page
const p2=await c.newPage();await p2.goto(base+'/servizi',{waitUntil:'load'});await p2.waitForTimeout(400);
R.page2={banner:await p2.evaluate(()=>!!document.querySelector('.ckb')),fab:await p2.evaluate(()=>!!document.querySelector('.ckf.on'))};
await p2.evaluate(()=>scrollTo(0,2500));await p2.waitForTimeout(400);R.page2.totop=await p2.evaluate(()=>document.querySelector('.totop').classList.contains('on'));
await p2.click('.totop');await p2.waitForTimeout(1200);R.page2.y=await p2.evaluate(()=>scrollY);
R.errs=errs;console.log(JSON.stringify(R));await b.close()})();
