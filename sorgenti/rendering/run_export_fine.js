// Exports only the animation samples (meta) at a finer step: n=1441 → 8 samples per original key.
// Files are served to the page straight from disk through request interception (no local server).
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ROOT='/tmp/claude-0/s/824075182483/scratchpad';
const TYPES={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.glb':'model/gltf-binary','.woff2':'font/woff2'};
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage();p.on('pageerror',e=>console.log('PE',e.message));
 await p.route('http://scene.local/**',async r=>{const u=new URL(r.request().url());const f=path.join(ROOT,decodeURIComponent(u.pathname));
  if(!f.startsWith(ROOT)||!fs.existsSync(f))return r.fulfill({status:404,body:''});
  r.fulfill({status:200,body:fs.readFileSync(f),headers:{'content-type':TYPES[path.extname(f)]||'application/octet-stream'}})});
 await p.goto('http://scene.local/rp/export.html?n=1441');await p.waitForFunction(()=>window.__W3&&window.__go,null,{timeout:120000});await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>window.__go());
 fs.writeFileSync(ROOT+'/rp/meta_fine.json',JSON.stringify(r.meta));
 console.log('ok',r.meta.frames.length);await b.close()})();
