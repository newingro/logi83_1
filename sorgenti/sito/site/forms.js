/* Logi83 prototype: step-by-step forms that qualify and route a contact. Nothing is sent or stored. */
(()=>{
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const PRIV='https://www.iubenda.com/app/privacy-policy/7855354/legal';
const CONTACT=[{id:'nome',l:'Nome e cognome',t:'text',req:1,ac:'name'},{id:'azienda',l:'Azienda',t:'text',req:1,ac:'organization'},{id:'ruolo',l:'Ruolo',t:'text',ac:'organization-title'},{id:'email',l:'Email di lavoro',t:'email',req:1,ac:'email'},{id:'tel',l:'Telefono',t:'tel',ac:'tel'},{id:'privacy',t:'privacy',req:1}];
const AREE=['Toscana','Veneto','Lombardia','Emilia-Romagna','Marche','Liguria','Altra regione'];
const SETT=['Food & Beverage','Abbigliamento e fashion','Arredamento','Cosmetica','E-commerce','Produzione industriale','Altro'];
const FORMS={
 commessa:{title:'Analisi di fattibilità',steps:[
  {t:'Il vostro magazzino',f:[{id:'settore',l:'Settore',t:'select',o:SETT,req:1},{id:'merce',l:'Che merce gestite?',t:'text',ph:'Es. bevande in bottiglia, componenti elettrici'},{id:'area',l:'Dove serve il servizio?',t:'select',o:AREE,req:1}]},
  {t:'Volumi e tempi',f:[{id:'pallet',l:'Pallet movimentati al mese',t:'seg',o:['Meno di 500','500–2.000','2.000–5.000','Oltre 5.000'],req:1},{id:'mq',l:'Spazio necessario',t:'seg',o:['Meno di 2.000 m²','2.000–5.000 m²','5.000–10.000 m²','Oltre 10.000 m²'],req:1},{id:'wms',l:'Avete un WMS attivo?',t:'seg',o:['Sì','No','In valutazione'],req:1},{id:'valore',l:'Valore annuo stimato del servizio',t:'seg',o:['Meno di 250.000 €','250.000–500.000 €','500.000 €–1 milione','Oltre 1 milione','Non so'],req:1},{id:'durata',l:'Durata del contratto che immaginate',t:'seg',o:['Meno di 1 anno','1–2 anni','Oltre 2 anni'],req:1},{id:'avvio',l:'Quando vorreste partire?',t:'seg',o:['Entro 3 mesi','3–6 mesi','6–12 mesi','Più avanti']}]},
  {t:'I vostri contatti',f:CONTACT}],
  route:a=>{const big=['500.000 €–1 milione','Oltre 1 milione'].includes(a.valore);if(big&&a.durata==='Oltre 2 anni'&&a.wms==='Sì')return'A';if(big||a.valore==='Non so')return'B';return'C'}},
 ecommerce:{title:'Preventivo logistica e-commerce',steps:[
  {t:'Il vostro shop',f:[{id:'piattaforma',l:'Piattaforma',t:'select',o:['Shopify','WooCommerce','Magento','PrestaShop','Altra'],req:1},{id:'categoria',l:'Cosa vendete?',t:'text',ph:'Es. cosmetici, abbigliamento, accessori'},{id:'area',l:'Da dove spedite oggi?',t:'select',o:AREE}]},
  {t:'Ordini e servizi',f:[{id:'ordini',l:'Ordini al giorno',t:'seg',o:['Meno di 100','100–500','500–2.000','Oltre 2.000'],req:1},{id:'sku',l:'Articoli a catalogo',t:'seg',o:['Meno di 500','500–5.000','Oltre 5.000']},{id:'servizi',l:'Servizi che vi servono',t:'check',o:['Stoccaggio','Picking e imballo','Confezioni personalizzate','Gestione resi']},{id:'avvio',l:'Quando vorreste partire?',t:'seg',o:['Entro 3 mesi','3–6 mesi','Più avanti']}]},
  {t:'I vostri contatti',f:CONTACT}],
  route:a=>['500–2.000','Oltre 2.000'].includes(a.ordini)?'A':a.ordini==='100–500'?'B':'C'},
 deposito:{title:'Richiesta di spazi',steps:[
  {t:'Merce e spazi',f:[{id:'merce',l:'Che merce volete depositare?',t:'text',req:1,ph:'Es. arredi imballati, materie prime, bevande'},{id:'area',l:'In quale zona?',t:'select',o:['Mantova','Verona','Arezzo','Firenze','Prato','Altra zona'],req:1},{id:'posti',l:'Posti pallet a stock',t:'seg',o:['Meno di 200','200–1.000','1.000–5.000','Oltre 5.000'],req:1},{id:'durata',l:'Per quanto tempo?',t:'seg',o:['Meno di 6 mesi','6–12 mesi','Oltre 12 mesi'],req:1},{id:'servizi',l:'Servizi in più',t:'check',o:['Picking e preparazione ordini','Facchinaggio','Trasporto']}]},
  {t:'I vostri contatti',f:CONTACT}],
  route:()=>'D'},
 consulenza:{title:'Richiesta di consulenza',steps:[
  {t:'Il vostro obiettivo',f:[{id:'obiettivo',l:'Cosa volete ottenere?',t:'check',o:['Ridurre i costi','Riorganizzare layout e ubicazioni','Aumentare la produttività','Misurare il servizio con KPI','Valutare l\'outsourcing'],req:1},{id:'settore',l:'Settore',t:'select',o:SETT,req:1},{id:'mq',l:'Dimensione del magazzino',t:'seg',o:['Meno di 2.000 m²','2.000–5.000 m²','Oltre 5.000 m²']}]},
  {t:'I vostri contatti',f:CONTACT}],
  route:()=>'K'},
 software:{title:'Richiesta di demo',steps:[
  {t:'I vostri sistemi',f:[{id:'sistemi',l:'Quali sistemi usate?',t:'check',o:['ERP','WMS','Gestionale HR','Piattaforma e-commerce'],req:1},{id:'persone',l:'Persone in magazzino',t:'seg',o:['Meno di 20','20–100','Oltre 100'],req:1},{id:'nomi',l:'Quali prodotti? (facoltativo)',t:'text',ph:'Es. il nome del vostro ERP e del vostro WMS'}]},
  {t:'I vostri contatti',f:CONTACT}],
  route:()=>'S'},
 corsi:{title:'Informazioni sui corsi',steps:[
  {t:'Il corso',f:[{id:'chi',l:'Chi siete?',t:'seg',o:['Un\'azienda','Un lavoratore o una lavoratrice','Cerco lavoro in magazzino'],req:1},{id:'corsi',l:'Corsi che vi interessano',t:'check',o:['Sicurezza in magazzino','Carrelli elevatori','Picking e preparazione ordini','Ricevimento e spedizione','Coordinamento e KPI'],req:1},{id:'persone',l:'Quante persone?',t:'seg',o:['1','2–5','6–15','Oltre 15']},{id:'sede',l:'Sede preferita',t:'select',o:['Prato','Firenze','Arezzo','Verona','Mantova','Altra sede']}]},
  {t:'I vostri contatti',f:[{id:'nome',l:'Nome e cognome',t:'text',req:1,ac:'name'},{id:'azienda',l:'Azienda',t:'text',ac:'organization'},{id:'email',l:'Email',t:'email',req:1,ac:'email'},{id:'tel',l:'Telefono',t:'tel',ac:'tel'},{id:'privacy',t:'privacy',req:1}]}],
  route:()=>'L'},
 contatto:{title:'Scriveteci',steps:[
  {t:'Il vostro messaggio',f:[{id:'motivo',l:'Di cosa volete parlarci?',t:'seg',o:['Preventivo','Consulenza','Software','Corsi','Candidatura','Partner o fornitore','Altro'],req:1},{id:'nome',l:'Nome e cognome',t:'text',req:1,ac:'name'},{id:'azienda',l:'Azienda',t:'text',ac:'organization'},{id:'email',l:'Email',t:'email',req:1,ac:'email'},{id:'tel',l:'Telefono',t:'tel',ac:'tel'},{id:'messaggio',l:'Messaggio',t:'area',req:1,ph:'Raccontateci in breve di cosa avete bisogno'},{id:'privacy',t:'privacy',req:1}]}],
  route:()=>'G'},
 lavoro:{title:'Candidatura',steps:[
  {t:'La posizione',f:[{id:'mansione',l:'Che lavoro cercate?',t:'seg',o:['Magazziniere','Carrellista','Addetto al picking','Impiegato logistico'],req:1},{id:'sede',l:'Sede preferita',t:'select',o:['Prato','Firenze','Arezzo','Verona','Mantova','Altra sede'],req:1},{id:'patentino',l:'Avete il patentino per il carrello elevatore?',t:'seg',o:['Sì','No'],req:1},{id:'turni',l:'Turni disponibili',t:'check',o:['Mattina','Pomeriggio','Notte']}]},
  {t:'I vostri dati',f:[{id:'nome',l:'Nome e cognome',t:'text',req:1,ac:'name'},{id:'tel',l:'Telefono',t:'tel',req:1,ac:'tel'},{id:'email',l:'Email',t:'email',ac:'email'},{id:'cv',l:'Curriculum (facoltativo)',t:'file'},{id:'privacy',t:'privacy',req:1}]}],
  route:()=>'H'}};
const DEST={'Preventivo':'Commerciale','Consulenza':'Consulenza logistica','Software':'Commerciale software','Corsi':'LogisticLab','Candidatura':'Ufficio del personale','Partner o fornitore':'Acquisti','Altro':'Segreteria'};
/* badge class, badge, title, text, GA4 event, outcome, recipient, CRM stage */
const RES={
 A:['b-a','In target','Il vostro progetto è in linea con il nostro modello di commessa','Un consulente vi chiama entro 24 ore lavorative. Se preferite, scegliete subito un orario per la call.','generate_lead','in_target','Commerciale','Nuove commesse, fase «Da chiamare entro 24 ore»'],
 B:['b-b','Da approfondire','Grazie, ci servono ancora alcuni dati','Un consulente vi contatta per completare l\'analisi: volumi, valore e tempi della commessa.','generate_lead','da_qualificare','Commerciale','Nuove commesse, fase «Da qualificare»'],
 C:['b-c','Sotto soglia','Per un progetto di questa dimensione vi proponiamo la consulenza','Un consulente valuta con voi un intervento mirato sul vostro magazzino.','generate_lead','sotto_soglia','Consulenza logistica','Consulenza, fase «Primo contatto»'],
 D:['b-b','Richiesta spazi','Richiesta ricevuta','Verifichiamo la disponibilità di spazi nella zona che avete indicato e vi inviamo una proposta.','generate_lead','deposito','Commerciale','Deposito, fase «Spazi da verificare»'],
 K:['b-b','Consulenza','Grazie, parliamo del vostro magazzino','Un consulente vi contatta per fissare un primo incontro.','generate_lead','consulenza','Consulenza logistica','Consulenza, fase «Primo contatto»'],
 S:['b-b','Demo','Richiesta di demo ricevuta','Vi contattiamo per fissare la demo e verificare il collegamento con i sistemi che usate.','generate_lead','demo_software','Commerciale software','Software, fase «Demo da fissare»'],
 L:['b-h','Formazione','Richiesta ricevuta','Vi inviamo il calendario e i dettagli dei corsi che avete scelto.','richiesta_corso','corsi','LogisticLab','Formazione, fase «Informazioni da inviare»'],
 G:['b-b','Messaggio','Messaggio ricevuto','Lo riceve la persona giusta, in base all\'argomento che avete scelto.','contatto','contatto',a=>DEST[a.motivo]||'Segreteria','Contatti, fase «Da smistare»'],
 H:['b-h','Candidatura','Candidatura ricevuta','La riceve l\'ufficio del personale della sede che avete scelto. Se il profilo è in linea vi chiamiamo per un colloquio.','candidatura','candidato','Ufficio del personale','Selezione, fase «Nuove candidature»']};
function slots(){const out=[],d=new Date();d.setHours(12,0,0,0);while(out.length<6){d.setDate(d.getDate()+1);const w=d.getDay();if(w===0||w===6)continue;const lab=d.toLocaleDateString('it-IT',{weekday:'short',day:'numeric',month:'short'});out.push(lab+', 10:00',lab+', 15:00')}return out.slice(0,6)}

class Flow{
 constructor(box){this.box=box;this.D=FORMS[box.dataset.form];this.src=box.dataset.src||'';this.S=0;this.A={};
  try{Object.assign(this.A,JSON.parse(box.dataset.preset||'{}'))}catch(e){}
  if(window.LP_PRESET)Object.assign(this.A,window.LP_PRESET);   // Google Ads keyword variant of a landing page (?kw=)
  const q=new URLSearchParams(location.search).get('motivo');if(q&&box.dataset.form==='contatto'){const m=this.D.steps[0].f[0].o.find(o=>o.toLowerCase().startsWith(q.toLowerCase()));if(m)this.A.motivo=m}
  box.setAttribute('novalidate','');
  box.addEventListener('submit',e=>{e.preventDefault();this.read();if(!this.valid())return;if(this.S<this.D.steps.length-1){this.S++;this.render();this.box.scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})}else this.result()});
  box.addEventListener('change',e=>{const f=e.target.closest('.fld');if(f)f.classList.remove('bad')});
  this.render()}
 field(f){const id='f-'+f.id,req=f.req?' required':'',opt=f.req?'':' <span style="font-weight:400;color:var(--mut)">(facoltativo)</span>';
  const E=`<span class="err" id="${id}-e">${f.t==='privacy'?'Serve il consenso per ricontattarvi.':f.t==='email'?'Inserite un\'email valida.':f.t==='check'?'Scegliete almeno una voce.':'Campo obbligatorio.'}</span>`;
  switch(f.t){
   case 'text':case 'email':case 'tel':return `<div class="fld" data-f="${f.id}"><label for="${id}">${esc(f.l)}${/\(facoltativo\)/.test(f.l)?'':opt}</label><input type="${f.t}" id="${id}" data-k="${f.id}"${f.ph?` placeholder="${esc(f.ph)}"`:''} autocomplete="${f.ac||'off'}"${req} aria-describedby="${id}-e">${E}</div>`;
   case 'area':return `<div class="fld" data-f="${f.id}"><label for="${id}">${esc(f.l)}</label><textarea id="${id}" data-k="${f.id}" rows="4"${f.ph?` placeholder="${esc(f.ph)}"`:''}${req} aria-describedby="${id}-e"></textarea>${E}</div>`;
   case 'select':return `<div class="fld" data-f="${f.id}"><label for="${id}">${esc(f.l)}${opt}</label><select id="${id}" data-k="${f.id}"${req} aria-describedby="${id}-e"><option value="">Scegliete…</option>${f.o.map(o=>`<option>${esc(o)}</option>`).join('')}</select>${E}</div>`;
   case 'seg':case 'check':return `<div class="fld" data-f="${f.id}" role="group" aria-labelledby="${id}-l"><span class="lb" id="${id}-l">${esc(f.l)}${f.t==='check'?' <span style="font-weight:400;color:var(--mut)">(anche più di una)</span>':''}</span><div class="seg">${f.o.map((o,i)=>`<label><input type="${f.t==='seg'?'radio':'checkbox'}" name="${f.id}" value="${esc(o)}" id="${id}-${i}"><span>${esc(o)}</span></label>`).join('')}</div>${E}</div>`;
   case 'file':return `<div class="fld" data-f="${f.id}"><label for="${id}">${esc(f.l)}</label><input type="file" id="${id}" data-k="${f.id}" accept=".pdf,.doc,.docx,.jpg,.png"></div>`;
   case 'privacy':return `<div class="fld" data-f="privacy"><label class="priv"><input type="checkbox" id="${id}" data-k="privacy"><span>Ho letto l'<a href="${PRIV}">informativa privacy</a> e acconsento a essere ricontattato.</span></label>${E}</div>`}
  return ''}
 render(){const D=this.D,st=D.steps[this.S],n=D.steps.length,b=this.box;
  b.innerHTML=`<div class="fhd"><h2>${esc(D.title)}</h2>${n>1?`<span>Passo ${this.S+1} di ${n}</span>`:''}</div>${n>1?`<div class="prog" style="--n:${n}">${D.steps.map((s,i)=>`<i class="${i<=this.S?'on':''}"></i>`).join('')}</div><h3 style="font-size:20px;margin-bottom:16px">${esc(st.t)}</h3>`:'<div style="height:14px"></div>'}${st.f.map(f=>this.field(f)).join('')}<div class="fnav">${this.S?'<button type="button" class="btn ghost" data-prev>Indietro</button>':'<span></span>'}<button type="submit" class="btn">${this.S<n-1?'Avanti':'Invia'}</button></div>`;
  b.querySelectorAll('[data-k]').forEach(el=>{const v=this.A[el.dataset.k];if(el.type==='checkbox')el.checked=!!v;else if(el.type!=='file'&&v!=null)el.value=v});
  b.querySelectorAll('.seg input').forEach(el=>{const v=this.A[el.name];el.checked=Array.isArray(v)?v.includes(el.value):v===el.value});
  const p=b.querySelector('[data-prev]');if(p)p.addEventListener('click',()=>{this.read();this.S--;this.render()})}
 read(){const b=this.box;b.querySelectorAll('[data-k]').forEach(el=>{this.A[el.dataset.k]=el.type==='checkbox'?el.checked:el.type==='file'?(el.files[0]?el.files[0].name:''):el.value.trim()});
  this.D.steps[this.S].f.forEach(f=>{if(f.t==='seg'){const c=b.querySelector(`input[name="${f.id}"]:checked`);this.A[f.id]=c?c.value:''}if(f.t==='check')this.A[f.id]=[...b.querySelectorAll(`input[name="${f.id}"]:checked`)].map(x=>x.value)})}
 valid(){let first=null;this.D.steps[this.S].f.forEach(f=>{const el=this.box.querySelector(`[data-f="${f.id}"]`);if(!el)return;const v=this.A[f.id];let ok=true;
   if(f.req)ok=Array.isArray(v)?v.length>0:!!v;if(ok&&f.t==='email'&&v)ok=/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);el.classList.toggle('bad',!ok);if(!ok&&!first)first=el});
  if(first){const i=first.querySelector('input,select,textarea');if(i)i.focus();return false}return true}
 result(){const A=this.A,k=this.D.route(A),r=RES[k],b=this.box;
  const params={pagina:this.src,esito:r[5]};['settore','valore','durata','ordini','mansione','sede','area','motivo','posti','persone','chi'].forEach(x=>{if(A[x])params[x]=A[x]});
  if(window.dataLayer)dataLayer.push(Object.assign({event:r[4]},params,window.L83_AT||{}));   // GA4 event with the ad click it came from; recipient and CRM stay in RES for the real backend
  const cv=(window.L83_ADS||{})[{generate_lead:'lead',richiesta_corso:'corso'}[r[4]]];if(cv&&window.gtag)gtag('event','conversion',{send_to:cv});
  const extra=k==='C'?'<a class="btn ghost" href="/servizi/consulenza-logistica">Scoprite la consulenza logistica</a>':k==='G'&&A.motivo==='Candidatura'?'<a class="btn ghost" href="/contatti/lavora-con-noi">Candidatevi dal modulo dedicato</a>':'';
  b.innerHTML=`<div class="res" aria-live="polite"><span class="badge ${r[0]}">${r[1]}</span><h2>${esc(r[2])}</h2><p>${A.nome?esc(A.nome.split(' ')[0])+', '+esc(r[3].charAt(0).toLowerCase()+r[3].slice(1)):esc(r[3])}</p>${k==='A'?`<div class="slots">${slots().map(s=>`<button type="button" data-slot="${esc(s)}">${esc(s)}</button>`).join('')}</div><p class="fnote slotok" aria-live="polite"></p>`:''}${extra}
  ${this.D.steps.length>1?'<p class="fnote"><button type="button" class="btn ghost" data-again style="min-height:40px">Rivedi le risposte</button></p>':''}</div>`;
  b.querySelectorAll('[data-slot]').forEach(x=>x.addEventListener('click',()=>{b.querySelectorAll('[data-slot]').forEach(y=>y.classList.toggle('on',y===x));b.querySelector('.slotok').textContent=`Call richiesta per ${x.dataset.slot}. Vi mandiamo la conferma via email con l'invito a calendario.`}));
  const ag=b.querySelector('[data-again]');if(ag)ag.addEventListener('click',()=>{this.S=0;this.render()});
  b.scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})}
}
document.querySelectorAll('form[data-form]').forEach(f=>{if(FORMS[f.dataset.form])new Flow(f)});
})();
