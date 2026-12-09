const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage();p.on('pageerror',e=>console.log('PE',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CE',m.text().slice(0,300))});
 await p.goto('http://127.0.0.1:8765/rp/export.html?n=181');await p.waitForFunction(()=>window.__W3&&window.__go,null,{timeout:120000});await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>window.__go());
 const out='/tmp/claude-0/s/824075182483/scratchpad/rp/';
 fs.writeFileSync(out+'static.glb',Buffer.from(r.stat,'base64'));fs.writeFileSync(out+'props.glb',Buffer.from(r.pr,'base64'));fs.writeFileSync(out+'meta.json',JSON.stringify(r.meta));
 console.log('ok',r.meta.frames.length,r.meta.whl.length);await b.close()})();
