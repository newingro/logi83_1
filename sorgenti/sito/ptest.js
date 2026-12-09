const {chromium}=require('playwright');
const out='/tmp/claude-0/s/824075182483/scratchpad/p2/';
const only=process.argv[2]||'';
(async()=>{
 const b=await chromium.launch();
 for(const [name,vp] of [['d',{width:1440,height:860}],['m',{width:390,height:844}]]){
  if(only&&only!==name)continue;
  const p=await b.newPage({viewport:vp,deviceScaleFactor:1});
  const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+' '+m.text().slice(0,200))});
  p.on('requestfailed',r=>{if(!/f\/[dm]\//.test(r.url()))errs.push('RF '+r.url().slice(-60))});
  await p.goto('file:///home/user/logi83-prototipo/index.html#home');await p.waitForTimeout(1500);
  const info=await p.evaluate(()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,h:document.querySelector('#story').offsetHeight,top:document.querySelector('#story').offsetTop}));
  console.log(name,JSON.stringify(info));
  const H=info.h-vp.height;
  for(const [i,f] of [[0,0],[1,.2],[2,.42],[3,.62],[4,.85],[5,1]]){await p.evaluate(y=>scrollTo(0,y),Math.round(H*f)+info.top);await p.waitForTimeout(900);await p.screenshot({path:out+name+'-story'+i+'.png'})}
  // full page of lower sections
  const st=await p.evaluate(()=>{const s=document.querySelector('#story');return s.offsetTop+s.offsetHeight});
  await p.evaluate(y=>scrollTo(0,y),st);await p.waitForTimeout(400);
  // scroll through to trigger lazy images and counters
  const total=await p.evaluate(()=>document.body.scrollHeight);
  for(let y=st;y<total;y+=500){await p.evaluate(y=>scrollTo(0,y),y);await p.waitForTimeout(120)}
  await p.waitForTimeout(1500);
  const lower=await p.evaluate(()=>{const s=document.querySelector('#story');return s.offsetTop+s.offsetHeight});
  await p.screenshot({path:out+name+'-lower.png',fullPage:true,clip:{x:0,y:lower,width:vp.width,height:total-lower}});
  // accordion
  await p.evaluate(()=>document.getElementById('servizi').scrollIntoView());await p.waitForTimeout(300);
  await p.click('#svb2');await p.waitForTimeout(900);
  const acc=await p.evaluate(()=>[...document.querySelectorAll('#svl button')].map(b=>b.getAttribute('aria-expanded')).join(',')+' img:'+[...document.querySelectorAll('#svimg img')].findIndex(i=>i.classList.contains('on')));
  console.log(name,'accordion',acc);
  await p.screenshot({path:out+name+'-servizi.png'});
  const bad=await p.evaluate(()=>[...document.querySelectorAll('img')].filter(i=>i.complete&&!i.naturalWidth&&!/people|truck/.test(i.src)).map(i=>i.src.slice(-40)));
  console.log(name,'broken imgs',bad);
  for(const lp of ['lp-outsourcing','lp-food','lp-ecommerce','lp-lavora']){await p.goto('file:///home/user/logi83-prototipo/index.html#'+lp);await p.waitForTimeout(1200);
   const sw=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]);if(sw[0]>sw[1])console.log(name,lp,'OVERFLOW',sw);
   await p.screenshot({path:out+name+'-'+lp+'.png'})}
  await p.goto('file:///home/user/logi83-prototipo/index.html#home');await p.waitForTimeout(800);
  const sw2=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]);console.log(name,'home width',sw2);
  console.log(name,'errors',errs);
  await p.close()}
 await b.close()})();
