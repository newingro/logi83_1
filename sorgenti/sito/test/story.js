// Home 3D story: real scene (software GL), screenshots along the scroll, and where the pallet is against the cards.
// node mp/story.js base outdir WxH[,WxH...] [prefix]
const {chromium}=require('playwright');
(async()=>{const [base,dir,sizes,pre='st']=process.argv.slice(2);const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const sz of sizes.split(',')){const [w,h]=sz.split('x').map(Number);
 const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:w<700,hasTouch:w<700});
 await c.addCookies([{name:'l83_consent',value:encodeURIComponent(JSON.stringify({v:1,t:Date.now(),s:false,m:false})),url:base}]);
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(base+'/?gpu&q=9',{waitUntil:'load'});
 await p.waitForFunction(()=>!document.documentElement.classList.contains('loading')&&(window.SC?SC.state!=='boot':true),null,{timeout:120000}).catch(()=>{});
 await p.waitForTimeout(1500);await p.evaluate(()=>{window.__snap=true});
 const mode=await p.evaluate(()=>document.querySelector('.stage canvas')?'3d':'still');
 const out=[];
 const total=await p.evaluate(()=>{const s=document.getElementById('story');return s.offsetTop+s.offsetHeight-innerHeight});
 for(const f of [0.08,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.92]){
  await p.evaluate(y=>scrollTo(0,y),Math.round(total*f));await p.waitForTimeout(900);
  const r=await p.evaluate(()=>{let px=-1,py=-1,vis=false;
   const t=document.getElementById('tag'),m=/translate\(([-\d.]+)px, *([-\d.]+)px\)/.exec(t.style.transform||'');
   if(m&&t.style.opacity==='1'){vis=true;px=+m[1];py=+m[2]+40}   // the tag sits 1.45 m above the pallet
   const dk=document.querySelector('.dock'),dr=dk&&dk.getBoundingClientRect();
   const cards=[...document.querySelectorAll('.step .card, .dock .card')].map(e=>{const r=e.getBoundingClientRect();if(!dk||!dk.contains(e))return r;
     const t=Math.max(r.top,dr.top),bt=Math.min(r.bottom,dr.bottom);return {left:r.left,right:r.right,top:t,bottom:bt,width:bt>t?r.width:0}}).filter(r=>r.bottom>0&&r.top<innerHeight&&r.width>0);
   const over=cards.some(r=>px>=r.left&&px<=r.right&&py>=r.top-20&&py<=r.bottom+20);
   const cover=cards.reduce((a,r)=>a+Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0))*Math.max(0,Math.min(r.right,innerWidth)-Math.max(r.left,0)),0)/(innerWidth*innerHeight);
   return {tag:vis?[Math.round(px),Math.round(py)]:null,over,cover:+cover.toFixed(2)}});
  r.dock=await p.evaluate(()=>{const d=document.querySelector('.dock');if(!d)return null;const r=d.getBoundingClientRect();return [Math.round(r.top),Math.round(r.height),d.classList.contains('on')]});
  out.push(Object.assign({f},r));
  if(dir)await p.screenshot({path:`${dir}/${pre}-${w}x${h}-${String(Math.round(f*100)).padStart(2,'0')}.png`})}
 console.log(sz,mode,JSON.stringify(out),errs.length?errs:'');await c.close()}
await b.close()})();
