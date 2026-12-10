const {chromium}=require('playwright');
(async()=>{const [base,dir]=process.argv.slice(2);const b=await chromium.launch();
let ctx=await b.newContext({viewport:{width:1440,height:900},deviceScaleFactor:1});let p=await ctx.newPage();
await p.goto(base+'/servizi/consulenza-logistica',{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
await p.hover('.nvi:nth-child(2) .nvb');await p.waitForTimeout(700);await p.screenshot({path:dir+'/mega_servizi.png'});
await p.hover('.nvi:nth-child(1) .nvb');await p.waitForTimeout(500);await p.screenshot({path:dir+'/mega_azienda.png'});
await p.mouse.move(700,800);await p.waitForTimeout(500);const open=await p.evaluate(()=>document.querySelectorAll('.nvi.open').length);console.log('open after leave',open);
// keyboard
await p.keyboard.press('Tab');await p.focus('.nvi:nth-child(4) .nvb');await p.keyboard.press('Enter');await p.waitForTimeout(400);await p.screenshot({path:dir+'/mega_contatti_kb.png'});
await p.keyboard.press('Escape');console.log('after esc',await p.evaluate(()=>document.querySelectorAll('.nvi.open').length),await p.evaluate(()=>document.activeElement.textContent));
await ctx.close();
ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});p=await ctx.newPage();
await p.goto(base+'/azienda/partners',{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:dir+'/m_top.png'});
await p.tap('.burg');await p.waitForTimeout(500);await p.screenshot({path:dir+'/m_drawer.png'});
await p.tap('.drw .dh >> nth=1');await p.waitForTimeout(450);await p.screenshot({path:dir+'/m_drawer2.png'});
await ctx.close();await b.close()})();
