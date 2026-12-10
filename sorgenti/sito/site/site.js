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

/* network map: every site linked to Prato */
const mp=$('#map');
if(mp){const P=[['Prato',43.88,11.10,1,'r'],['Verona',45.44,10.99,1,'r'],['Mantova',45.16,10.79,1,'l'],['Modena',44.65,10.93,1,'r'],['La Spezia',44.10,9.82,1,'b'],['Pistoia',43.93,10.92,0],['Firenze',43.77,11.25,0],['Pisa',43.72,10.40,0],['Livorno',43.55,10.31,1,'l'],['Arezzo',43.46,11.88,1,'r'],['Siena',43.32,11.33,0],['Grosseto',42.76,11.11,1,'r'],['Pesaro',43.91,12.91,1,'r'],['Urbino',43.73,12.64,0],['Tolentino',43.21,13.28,1,'b']];
 const xy=c=>[60+(c[2]-9.7)*.724*72,26+(45.6-c[1])*72],hub=xy(P[0]);let s='<defs><pattern id="dt" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="1" fill="#c9d6e0"/></pattern></defs><rect width="320" height="256" fill="url(#dt)"/>';
 P.forEach((c,i)=>{if(!i||!c[3])return;const[x,y]=xy(c),mx=(hub[0]+x)/2,my=(hub[1]+y)/2,dx=x-hub[0],dy=y-hub[1],L=Math.hypot(dx,dy)||1,k=Math.min(20,L*.25);
  s+=`<path id="mr${i}" d="M${hub[0].toFixed(1)} ${hub[1].toFixed(1)}Q${(mx-dy/L*k).toFixed(1)} ${(my+dx/L*k).toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}" fill="none" stroke="#0f7dc2" stroke-opacity=".4" stroke-width="1.4"/>`+(RM?'':`<circle r="3" fill="#f2b705" stroke="#8a6500" stroke-width=".6"><animateMotion dur="${(3+(i%4)*.7).toFixed(1)}s" begin="-${(i*.5).toFixed(1)}s" repeatCount="indefinite" keyPoints="0;1;0" keyTimes="0;.5;1" calcMode="linear"><mpath href="#mr${i}" xlink:href="#mr${i}"/></animateMotion></circle>`)});
 P.forEach((c,i)=>{const[x,y]=xy(c);s+=`<circle data-c="${c[0]}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${!i?6:c[3]?3.4:2.4}" fill="${!i?'#0f7dc2':c[3]?'#0a5f96':'#7fb7dc'}"${!i?' stroke="#fff" stroke-width="2"':''}/>`;
  if(c[3]){const a=c[4],lx=a==='l'?x-7:a==='b'?x:x+7,ly=a==='b'?y+15:y+4;s+=`<text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${a==='l'?'end':a==='b'?'middle':'start'}" style="font:${!i?600:500} 11.5px Inter,sans-serif;fill:#0f1c27;paint-order:stroke;stroke:#fff;stroke-width:3px">${c[0]}</text>`}});
 mp.innerHTML=`<svg viewBox="0 0 320 256" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Mappa delle sedi Logi83 collegate a Prato">${s}</svg>`;
 /* city chips on the Dove siamo page light up their dot */
 $$('[data-city]').forEach(li=>{const on=v=>{const c=mp.querySelector(`circle[data-c="${li.dataset.city}"]`);if(c)c.classList.toggle('hl',v);li.classList.toggle('hl',v)};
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
