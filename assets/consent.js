/* Logi83: cookie banner and preferences (Garante Privacy 2021 guidelines, Google Consent Mode v2).
   The <head> of every page sets the Consent Mode defaults (denied) before any tag and reads the saved
   choice from the l83_consent cookie; this file shows the banner and saves the choice.
   - X closes the banner and keeps only technical cookies, like "Rifiuta"
   - "Accetta" and "Rifiuta" look the same; "Personalizza" chooses category by category
   - the choice lasts 6 months, then the banner comes back; "Preferenze cookie" in the footer reopens it
   Categories: s = misurazione (Google Analytics 4), m = marketing (Google Ads). */
(()=>{
const POLICY='https://www.iubenda.com/app/privacy-policy/7855354/legal';   // replace with the cookie policy page once Logi83 confirms it
const VERSION=1,DAYS=180,NAME='l83_consent';
const g=v=>v?'granted':'denied';

function save(s,m){
 const c={v:VERSION,t:Date.now(),s:!!s,m:!!m};
 document.cookie=NAME+'='+encodeURIComponent(JSON.stringify(c))+';max-age='+DAYS*86400+';path=/;SameSite=Lax'+(location.protocol==='https:'?';Secure':'');
 window.L83_C=c;
 if(window.gtag)gtag('consent','update',{analytics_storage:g(c.s),ad_storage:g(c.m),ad_user_data:g(c.m),ad_personalization:g(c.m)});
 if(window.dataLayer)dataLayer.push({event:'consent_update',consent_misurazione:c.s,consent_marketing:c.m});
 document.dispatchEvent(new CustomEvent('l83:consent',{detail:c}));
 hideBanner()}

const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const link=`<a href="${esc(POLICY)}" target="_blank" rel="noopener">privacy e cookie policy</a>`;

/* banner */
let bn=null;
function showBanner(){if(bn)return;
 bn=document.createElement('section');bn.className='ckb';bn.setAttribute('aria-label','Informativa sui cookie');
 bn.innerHTML=`<button type="button" class="ckx" data-ck="x" aria-label="Chiudi: restano attivi solo i cookie tecnici"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
 <div class="ckt"><h2>Rispettiamo la vostra privacy</h2>
 <p>Usiamo cookie tecnici, necessari al funzionamento del sito. Con il vostro consenso, noi e Google usiamo anche cookie di <b>misurazione</b>, per capire come viene usato il sito, e di <b>marketing</b>, per misurare le campagne pubblicitarie. Potete accettarli, rifiutarli o sceglierli con «Personalizza», e cambiare idea da «Preferenze cookie» in fondo alla pagina. Chiudendo il banner restano attivi solo i cookie tecnici. Dettagli nella ${link}.</p></div>
 <div class="ckbt"><button type="button" class="ckp" data-ck="prefs">Personalizza</button><button type="button" class="btn" data-ck="no">Rifiuta</button><button type="button" class="btn" data-ck="yes">Accetta</button></div>`;
 bn.addEventListener('click',e=>{const b=e.target.closest('[data-ck]');if(!b)return;const a=b.dataset.ck;
  if(a==='yes')save(1,1);else if(a==='no'||a==='x')save(0,0);else openPrefs(b)});
 const skip=document.querySelector('.skip');if(skip)skip.after(bn);else document.body.prepend(bn);
 requestAnimationFrame(()=>bn.classList.add('on'))}
function hideBanner(){if(!bn)return;const b=bn;bn=null;
 if(b.contains(document.activeElement)){const m=document.getElementById('main');if(m){m.tabIndex=-1;m.focus({preventScroll:true})}}
 b.classList.remove('on');setTimeout(()=>b.remove(),matchMedia('(prefers-reduced-motion: reduce)').matches?0:300)}

/* preferences */
let dl=null,back=null;
const CATS=[
 ['n','Necessari','Servono al funzionamento del sito: pagine, moduli, sicurezza e memoria delle vostre scelte sui cookie. Non richiedono il consenso.'],
 ['s','Misurazione','Ci dicono, in forma aggregata, quante persone visitano il sito, da dove arrivano e quali pagine e richieste completano. Servizio: Google Analytics 4.'],
 ['m','Marketing','Misurano i risultati degli annunci su Google: quali clic diventano richieste o telefonate. Google può usarli anche per mostrarvi annunci più pertinenti. Servizio: Google Ads.']];
function openPrefs(from){back=from||document.activeElement;
 if(!dl){dl=document.createElement('dialog');dl.className='ckd';dl.setAttribute('aria-labelledby','ckd-h');
  dl.innerHTML=`<form method="dialog"><div class="ckdh"><h2 id="ckd-h">Preferenze cookie</h2><button type="button" class="ckx" data-ck="close" aria-label="Chiudi senza salvare"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
  <p class="ckdi">Scegliete quali cookie attivare oltre a quelli tecnici. Potete cambiare le scelte quando volete da «Preferenze cookie» in fondo alla pagina. Tutti i dettagli sono nella ${link}.</p>
  ${CATS.map(([k,t,d])=>`<div class="ckc"><div class="ckch"><h3 id="ckc-${k}">${t}</h3>${k==='n'?'<span class="ckon">Sempre attivi</span>':`<label class="cksw"><input type="checkbox" data-cat="${k}" aria-labelledby="ckc-${k}" aria-describedby="ckc-${k}-d"><span aria-hidden="true"></span></label>`}</div><p id="ckc-${k}-d">${d}</p></div>`).join('')}
  <div class="ckdb"><button type="button" class="btn" data-ck="no">Rifiuta tutti</button><button type="button" class="btn" data-ck="save">Salva le scelte</button><button type="button" class="btn" data-ck="yes">Accetta tutti</button></div></form>`;
  dl.addEventListener('click',e=>{if(e.target===dl){closePrefs();return}const b=e.target.closest('[data-ck]');if(!b)return;const a=b.dataset.ck;
   if(a==='close'){closePrefs();return}
   if(a==='yes')save(1,1);else if(a==='no')save(0,0);else if(a==='save')save(dl.querySelector('[data-cat=s]').checked,dl.querySelector('[data-cat=m]').checked);
   closePrefs()});
  dl.addEventListener('close',()=>{document.documentElement.classList.remove('ckmo');
   if(back&&back.isConnected&&!back.closest('.ckb:not(.on)'))back.focus();else{const m=document.getElementById('main');if(m){m.tabIndex=-1;m.focus({preventScroll:true})}}});
  document.body.append(dl)}
 const c=window.L83_C;dl.querySelector('[data-cat=s]').checked=!!(c&&c.s);dl.querySelector('[data-cat=m]').checked=!!(c&&c.m);
 document.documentElement.classList.add('ckmo');dl.showModal();const f=dl.querySelector('[data-cat=s]');if(f)f.focus()}
function closePrefs(){if(dl&&dl.open)dl.close()}

document.addEventListener('click',e=>{const b=e.target.closest('[data-cookie-prefs]');if(b){e.preventDefault();openPrefs(b)}});
window.L83_CONSENT={open:()=>openPrefs(),get:()=>window.L83_C||null};

const c=window.L83_C;
if(!c||c.v!==VERSION||Date.now()-c.t>DAYS*864e5)showBanner();
})();
