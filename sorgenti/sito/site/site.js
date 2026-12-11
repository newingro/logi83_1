/* Logi83: shared behaviour for every page (menus, counters, reveals, map) */
(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const root=document.documentElement;

/* header: shadow once the page scrolls */
const hd=$('.hd');
const onS=()=>{if(hd)hd.classList.toggle('sc',scrollY>4)};addEventListener('scroll',onS,{passive:true});onS();

/* mega menu: hover with a short delay for the mouse, click and keyboard for everything else */
const items=$$('.nvi');let tO=0,tC=0;
function setOpen(li,on,hov){items.forEach(x=>{const o=!!on&&x===li;x.classList.toggle('open',o);if(!o)delete x.dataset.hov;else if(hov)x.dataset.hov='1';
  const b=x.querySelector('.nvb');if(b)b.setAttribute('aria-expanded',String(o));const p=x.querySelector('.mm');if(p)p.inert=!o});
 const any=items.some(x=>x.classList.contains('open'));document.body.classList.toggle('mmo',any);if(hd)hd.classList.toggle('mo',any)}
items.forEach(li=>{const b=li.querySelector('.nvb'),p=li.querySelector('.mm');if(!b||!p)return;p.inert=true;
 b.addEventListener('click',()=>{clearTimeout(tO);if(li.dataset.hov){delete li.dataset.hov;return}setOpen(li,!li.classList.contains('open'))});
 li.addEventListener('pointerenter',e=>{if(e.pointerType!=='mouse')return;clearTimeout(tC);if(li.classList.contains('open'))return;const any=items.some(x=>x.classList.contains('open'));tO=setTimeout(()=>{setOpen(li,true,true);setTimeout(()=>{delete li.dataset.hov},450)},any?0:110)});
 li.addEventListener('pointerleave',e=>{if(e.pointerType!=='mouse')return;clearTimeout(tO);tC=setTimeout(()=>setOpen(li,false),200)});
 li.addEventListener('focusout',e=>{if(e.relatedTarget&&!li.contains(e.relatedTarget))setOpen(li,false)});
 li.addEventListener('keydown',e=>{if(e.key==='Escape'&&li.classList.contains('open')){e.stopPropagation();setOpen(li,false);b.focus()}})});
const scrim=$('.scrim');if(scrim)scrim.addEventListener('click',()=>setOpen(null,false));

/* mobile drawer with accordions */
const bg=$('.burg'),dw=$('.drw');
function drawer(o){if(!bg||!dw)return;dw.classList.toggle('open',o);dw.inert=!o;bg.setAttribute('aria-expanded',String(o));bg.setAttribute('aria-label',o?'Chiudi il menu':'Apri il menu');
 root.style.overflow=o?'hidden':'';if(hd){hd.classList.toggle('mo',o);root.style.setProperty('--hdb',Math.max(0,hd.getBoundingClientRect().bottom)+'px')}}
if(bg&&dw){dw.inert=true;bg.addEventListener('click',()=>drawer(!dw.classList.contains('open')));
 dw.querySelectorAll('.dh').forEach(h=>{const l=h.nextElementSibling;if(l)l.inert=h.getAttribute('aria-expanded')!=='true';
  h.addEventListener('click',()=>{const o=h.getAttribute('aria-expanded')!=='true';h.setAttribute('aria-expanded',String(o));if(l)l.inert=!o})});
 addEventListener('resize',()=>{if(innerWidth>980&&dw.classList.contains('open'))drawer(false)})}
addEventListener('keydown',e=>{if(e.key!=='Escape')return;if(dw&&dw.classList.contains('open')){drawer(false);bg.focus()}else setOpen(null,false)});

/* in-page links: smooth scroll, and focus the first field when the target is a form */
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||a.getAttribute('href').length<2)return;const t=document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));if(!t)return;
 e.preventDefault();drawer(false);t.scrollIntoView({behavior:RM?'auto':'smooth',block:'start'});history.replaceState(null,'',a.getAttribute('href'));
 const f=t.matches('form')?t:t.querySelector('form');if(f)setTimeout(()=>{const i=f.querySelector('input:not([type=hidden]),select,textarea');if(i)i.focus({preventScroll:true})},RM?0:600)});

/* reveal on scroll */
const rv=$$('.rv');
if(rv.length){if(RM||!('IntersectionObserver'in window))rv.forEach(el=>el.classList.add('in'));
 else{const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12,rootMargin:'0px 0px -6% 0px'});rv.forEach(el=>io.observe(el))}}

/* counters */
const cio=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;cio.unobserve(e.target);if(RM)return;const el=e.target,n=+el.dataset.n,t0=performance.now();
 const step=t=>{const k=Math.min(1,(t-t0)/1400);el.textContent=String(Math.round(n*(1-(1-k)**3)));if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)}),{threshold:.6});
$$('[data-n]').forEach(el=>cio.observe(el));

/* warehouse surfaces */
const ar=$('#areas');
if(ar){const AR=[['Mantova',14500,'14.500 m²'],['Verona',9000,'6.000 + 3.000 m²'],['Arezzo',2000,'2.000 m²'],['Firenze',1500,'1.500 m²']];
 ar.innerHTML=AR.map(a=>`<div><b>${a[0]}</b><i style="--v:${(a[1]/14500).toFixed(3)}"></i><em>${a[2]}</em></div>`).join('');
 if(!RM){ar.classList.add('pre');const o=new IntersectionObserver(es=>{if(es[0].isIntersecting){ar.classList.remove('pre');o.disconnect()}},{threshold:.5});o.observe(ar)}}

/* network map: Italy from the ISTAT regional boundaries (img/italia.svg, regions with Logi83 sites tinted), the sites
   at their real position, every one linked to Prato. Sizes are kept in screen pixels whatever the width of the card */
const mp=$('#map');
if(mp){const VW=600,VH=686.9,P=[['Prato',217.7,220.1,1,'r'],['Verona',210.1,120.9,1,'r'],['Mantova',201.6,139.1,1,'l'],['Modena',208.4,171.3,1,'r'],['La Spezia',158.7,206.8,1,'l'],['Pistoia',209.1,216.7,0],['Firenze',224.9,226.8,0],['Pisa',185.6,230.6,0],['Livorno',181.6,241.8,1,'l'],['Arezzo',254.3,245.4,1,'r'],['Siena',229.2,255.4,0],['Grosseto',220.0,291.2,1,'l'],['Pesaro',300.9,215.0,1,'r'],['Urbino',288.7,227.3,0],['Tolentino',320.3,258.8,1,'r']],hub=P[0];
 let mw=0;
 const draw=()=>{const w=mp.clientWidth;if(!w||w===mw)return;mw=w;const k=VW/w,f=v=>(v*k).toFixed(2);
  let s=`<defs><pattern id="dt" width="${f(12)}" height="${f(12)}" patternUnits="userSpaceOnUse"><circle cx="${f(6)}" cy="${f(6)}" r="${f(1)}" fill="#d3dee7"/></pattern></defs><rect width="${VW}" height="${VH}" fill="url(#dt)"/>`
   +`<image href="/img/italia.svg" width="${VW}" height="${VH}"/>`;
  P.forEach((c,i)=>{if(!i||!c[3])return;const[x,y]=[c[1],c[2]],mx=(hub[1]+x)/2,my=(hub[2]+y)/2,dx=x-hub[1],dy=y-hub[2],L=Math.hypot(dx,dy)||1,q=Math.min(L*.25,18);
   s+=`<path id="mr${i}" d="M${hub[1]} ${hub[2]}Q${(mx-dy/L*q).toFixed(1)} ${(my+dx/L*q).toFixed(1)} ${x} ${y}" fill="none" stroke="#0f7dc2" stroke-opacity=".55" stroke-width="${f(1.4)}"/>`
    +(RM?'':`<circle r="${f(3)}" fill="#f2b705" stroke="#8a6500" stroke-width="${f(.6)}"><animateMotion dur="${(3+(i%4)*.7).toFixed(1)}s" begin="-${(i*.5).toFixed(1)}s" repeatCount="indefinite" keyPoints="0;1;0" keyTimes="0;.5;1" calcMode="linear"><mpath href="#mr${i}"/></animateMotion></circle>`)});
  P.forEach((c,i)=>{const[x,y]=[c[1],c[2]];s+=`<circle data-c="${c[0]}" cx="${x}" cy="${y}" r="${f(!i?6:c[3]?4:3)}" fill="${!i?'#0f7dc2':c[3]?'#0a5f96':'#5b9fd0'}" stroke="#fff" stroke-width="${f(!i?2:1)}"/>`;
   if(c[3]){const a=c[4],lx=x+(a==='l'?-1:1)*7*k,ly=y+4*k;s+=`<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${a==='l'?'end':'start'}" style="font:${!i?700:500} ${f(!i?13:12)}px Inter,sans-serif;fill:#0f1c27;paint-order:stroke;stroke:#fff;stroke-width:${f(3)}px;stroke-linejoin:round">${c[0]}</text>`}});
  s+=`<text x="${VW-8*k}" y="${VH-8*k}" text-anchor="end" style="font:400 ${f(10)}px Inter,sans-serif;fill:#8797a3">Confini regionali: ISTAT</text>`;
  mp.innerHTML=`<svg viewBox="0 0 ${VW} ${VH}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Mappa dell'Italia con le 15 sedi Logi83, collegate alla sede di Prato">${s}</svg>`;
  mp.querySelectorAll('circle[data-c]').forEach(c=>{if(hl[c.dataset.c])c.classList.add('hl')})};
 const hl={};draw();if('ResizeObserver'in window)new ResizeObserver(draw).observe(mp);
 /* city chips on the Dove siamo page light up their dot */
 $$('[data-city]').forEach(li=>{const on=v=>{hl[li.dataset.city]=v;const c=mp.querySelector(`circle[data-c="${li.dataset.city}"]`);if(c)c.classList.toggle('hl',v);li.classList.toggle('hl',v)};
  li.addEventListener('pointerenter',()=>on(true));li.addEventListener('pointerleave',()=>on(false))})}

/* Google Ads: where the visit came from (gclid, utm_*, kw) goes with the lead event. It is kept for the rest of the
   visit (sessionStorage, this tab only) only with marketing consent; without it, only on the page it arrived on. */
const mkt=()=>!!(window.L83_C&&window.L83_C.m);
const AT=(()=>{let a={};try{if(mkt())a=JSON.parse(sessionStorage.getItem('l83-at')||'{}')}catch(e){}
 const q=new URLSearchParams(location.search),n={};['gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content','kw'].forEach(k=>{const v=q.get(k);if(v)n[k]=v.slice(0,200)});
 if(Object.keys(n).length)a=Object.assign(n,{landing:location.pathname});return a})();
const keepAT=()=>{try{if(mkt()&&Object.keys(AT).length)sessionStorage.setItem('l83-at',JSON.stringify(AT));else if(!mkt())sessionStorage.removeItem('l83-at')}catch(e){}};
keepAT();document.addEventListener('l83:consent',keepAT);
window.L83_AT=AT;
/* Google Ads conversions: fill in 'AW-XXXXXXXXX/label' once the account has them; empty means dataLayer events only */
window.L83_ADS=window.L83_ADS||{lead:'',corso:'',call:''};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="tel:"]');if(!a)return;
 if(window.dataLayer)dataLayer.push(Object.assign({event:'click_to_call',pagina:location.pathname},AT));
 if(L83_ADS.call&&window.gtag)gtag('event','conversion',{send_to:L83_ADS.call})});

/* landing pages: call / request bar on phones, once the hero has scrolled away and while the form is not on screen */
const lb=$('#lpbar'),lh=$('.lph'),lf=$('#lpform');
if(lb&&lh&&lf&&'IntersectionObserver'in window){let past=false,form=false;
 const upd=()=>{const on=past&&!form;lb.classList.toggle('on',on);lb.setAttribute('aria-hidden',String(!on));lb.querySelectorAll('a').forEach(a=>a.tabIndex=on?0:-1)};
 new IntersectionObserver(es=>{past=!es[0].isIntersecting&&es[0].boundingClientRect.top<0;upd()}).observe(lh);
 new IntersectionObserver(es=>{form=es[0].isIntersecting;upd()},{rootMargin:'0px 0px -30% 0px'}).observe(lf)}

/* back to top, bottom right. On the home page it shows once the 3D story is behind the reader and goes back to
   the content just under it, not to the 3D scene; elsewhere it shows after the first screen and goes to the top */
{const story=$('#story'),tt=document.createElement('button');tt.type='button';tt.className='totop';
 tt.setAttribute('aria-label',story?'Torna all\'inizio dei contenuti':'Torna su');tt.title=tt.getAttribute('aria-label');
 tt.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5"/></svg>';document.body.append(tt);
 const target=()=>story?story.nextElementSibling:null;let tr=0;
 const upd=()=>{tr=0;const t=target();tt.classList.toggle('on',t?t.getBoundingClientRect().top<-innerHeight*.5:scrollY>innerHeight)};
 addEventListener('scroll',()=>{if(!tr)tr=requestAnimationFrame(upd)},{passive:true});addEventListener('resize',upd);upd();
 tt.addEventListener('click',()=>{const t=target(),hh=hd?hd.offsetHeight:0;
  scrollTo({top:t?Math.max(0,t.getBoundingClientRect().top+scrollY-hh):0,behavior:RM?'auto':'smooth'});
  const f=t||document.getElementById('main');if(f){if(!f.hasAttribute('tabindex'))f.setAttribute('tabindex','-1');f.focus({preventScroll:true})}})}

/* news filter */
const nf=$$('[data-filter]');
if(nf.length)nf.forEach(b=>b.addEventListener('click',()=>{const f=b.dataset.filter;nf.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
 $$('.nc[data-cat]').forEach(c=>{c.hidden=f!=='*'&&c.dataset.cat!==f});const n=$$('.nc[data-cat]:not([hidden])').length,st=$('#nfst');if(st)st.textContent=n===1?'1 articolo':n+' articoli'}));
})();
