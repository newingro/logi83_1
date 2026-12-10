// Crawl every page of the multipage prototype: errors, broken links/anchors, horizontal overflow, screenshots.
const {chromium}=require('playwright');const fs=require('fs');
const BASE=process.argv[2]||'http://127.0.0.1:8183';const SHOT=process.argv[3]||'';const PAGES=JSON.parse(fs.readFileSync(__dirname+'/../pages.json'));
(async()=>{const b=await chromium.launch();const out={errors:[],links:new Set(),bad:[],overflow:[]};
for(const vp of [{n:'d',w:1440,h:900},{n:'m',w:390,h:844}]){
 const ctx=await b.newContext({viewport:{width:vp.w,height:vp.h},deviceScaleFactor:1});
 for(const url of Object.keys(PAGES)){const p=await ctx.newPage();
  p.on('pageerror',e=>out.errors.push(vp.n+' '+url+' pageerror '+e.message));
  p.on('console',m=>{if(m.type()==='error'&&!/fonts\.g|ERR_TUNNEL|net::ERR/.test(m.text()))out.errors.push(vp.n+' '+url+' console '+m.text())});
  p.on('requestfailed',r=>{if(!/fonts\.g/.test(r.url()))out.errors.push(vp.n+' '+url+' failed '+r.url()+' '+(r.failure()||{}).errorText)});
  p.on('response',r=>{if(r.status()>=400&&r.url().startsWith(BASE))out.errors.push(vp.n+' '+url+' HTTP '+r.status()+' '+r.url())});
  await p.goto(BASE+url+(url==='/'?'?q=still':''),{waitUntil:'load'});await p.waitForTimeout(url==='/'?1500:300);
  const r=await p.evaluate(()=>{const ids=new Set([...document.querySelectorAll('[id]')].map(e=>e.id));
   const links=[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'));
   const badHash=links.filter(h=>h.startsWith('#')&&h.length>1&&!ids.has(h.slice(1)));
   const sw=document.documentElement.scrollWidth,cw=document.documentElement.clientWidth;
   const wide=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>cw+1&&getComputedStyle(e).position!=='fixed'&&r.width>0}).slice(0,4).map(e=>e.tagName+'.'+e.className);
   const dupIds=[...document.querySelectorAll('[id]')].map(e=>e.id).filter((x,i,a)=>a.indexOf(x)!==i);
   const h1=document.querySelectorAll('h1').length;
   const forms=[...document.querySelectorAll('form[data-form]')].map(f=>f.children.length);
   return {links,badHash,sw,cw,wide,dupIds,h1,forms}});
  r.links.forEach(l=>out.links.add(l));
  if(r.badHash.length)out.bad.push(url+' bad anchors '+r.badHash.join(','));
  if(r.dupIds.length)out.bad.push(url+' duplicate ids '+[...new Set(r.dupIds)].join(','));
  if(r.h1!==1)out.bad.push(url+' h1 count '+r.h1);
  if(r.forms.some(n=>n===0))out.bad.push(url+' empty form');
  if(r.sw>r.cw)out.overflow.push(vp.n+' '+url+' '+r.sw+'>'+r.cw+' '+r.wide.join(' '));
  if(SHOT){const f=SHOT+'/'+vp.n+(url.replace(/\//g,'_')||'_home')+'.png';await p.screenshot({path:f,fullPage:url!=='/'})}
  await p.close()}
 await ctx.close()}
// internal links must resolve
const ok=new Set(Object.keys(PAGES));const bad=[];
for(const l of out.links){if(!l.startsWith('/')||l.startsWith('//'))continue;const [path,hash]=l.split('#');const pth=path.split('?')[0];
 if(pth.startsWith('/img/')||pth.startsWith('/assets/'))continue;if(!ok.has(pth))bad.push('link to missing page '+l)}
console.log(JSON.stringify({errors:out.errors,bad:out.bad.concat(bad),overflow:out.overflow,nlinks:out.links.size},null,1));
await b.close()})();
