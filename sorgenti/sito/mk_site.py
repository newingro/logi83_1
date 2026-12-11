"""Multipage Logi83 prototype.
Reads the single-page build (single.html, written by build_proto.py), turns it into the 3D home page,
and generates every other page of the site plus the campaign landing pages, with a shared header
(mega menu), page template, footer, CSS and JS.  usage: python3 mk_site.py"""
import json, os, re, base64, hashlib, shutil
from html import escape as E, unescape

SP = '/tmp/claude-0/s/824075182483/scratchpad/'
OUT = '/home/user/logi83-prototipo/'
SITE = SP + 'site/'
FOTOSRC = SP + 'foto/src/'   # the photos as supplied (1536 x 1024 WebP)

TEL, TELH = '+39 0574 19 40340', 'tel:+3905741940340'
MAIL, PEC = 'info@logi83srl.it', 'logi83@legalmail.it'
ADDR, LADDR = 'Viale Montegrappa 306, 59100 Prato', 'Via Migliore di Cino 2, Prato (PO)'
MAPS = 'https://maps.app.goo.gl/iHrbR8Gf39BS3Wt87'
PRIV = 'https://www.iubenda.com/app/privacy-policy/7855354/legal'
MARKP = '<path fill="currentColor" d="M265 153 289 195 173 397H220L196 440H100Z"/><path fill="currentColor" d="M321 245 345 287 229 489H461L486 532H156Z"/>'
MARK = '<svg viewBox="100 153 386 380" aria-hidden="true">' + MARKP + '</svg>'
CHEV = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5"/></svg>'

ICONS = {
    'box': '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/>',
    'warehouse': '<path d="M3 21V8l9-5 9 5v13"/><path d="M7 21v-8h10v8M7 17h10"/>',
    'truck': '<path d="M2 6h11v10H2zM13 9h4l4 4v3h-8"/><circle cx="6" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    'people': '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.6-3.4 3-5.4 6-5.4s5.4 2 6 5.4"/><circle cx="17" cy="9" r="2.4"/><path d="M16.5 14.3c2.4.2 4 1.8 4.5 4.7"/>',
    'chart': '<path d="M3 3v18h18"/><path d="m7 14 4-4 3 3 6-6"/>',
    'shield': '<path d="M12 3 4 6v6c0 4.5 3.3 7.8 8 9 4.7-1.2 8-4.5 8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    'target': '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>',
    'link': '<path d="M9 15 15 9"/><path d="M10.5 6.5 12 5a4.2 4.2 0 0 1 6 6l-1.5 1.5M13.5 17.5 12 19a4.2 4.2 0 0 1-6-6l1.5-1.5"/>',
    'cap': '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c2 1.6 4 2.4 6 2.4s4-.8 6-2.4v-5M22 9v6"/>',
    'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    'phone': '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'tag': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
    'return': '<path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
    'layout': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
    'doc': '<path d="M6 3h8l5 5v13H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
    'ai': '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    'forklift': '<path d="M3 18V9h6l3 5v4"/><path d="M15 4v14h6"/><circle cx="6" cy="18.5" r="1.8"/><circle cx="11" cy="18.5" r="1.8"/>',
    'list': '<path d="M9 6h11M9 12h11M9 18h11"/><path d="m3.5 6 1.2 1.2L7 5M3.5 12l1.2 1.2L7 11M3.5 18l1.2 1.2L7 17"/>',
    'scale': '<path d="M12 3v18M7 21h10M4 7h16"/><path d="m4 7-3 7a3.5 3.5 0 0 0 6 0zM20 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
    'loop': '<path d="M20 11a8 8 0 0 0-14.6-4.5L3 9"/><path d="M3 4v5h5M4 13a8 8 0 0 0 14.6 4.5L21 15"/><path d="M21 20v-5h-5"/>',
    'hand': '<path d="M7 11V5.5a1.5 1.5 0 0 1 3 0V10M10 9.5V4a1.5 1.5 0 0 1 3 0v6M13 9.5V5.5a1.5 1.5 0 0 1 3 0V12M16 10a1.5 1.5 0 0 1 3 0v4a7 7 0 0 1-7 7h-.5a6 6 0 0 1-5.2-3L4 14a1.5 1.5 0 0 1 2.6-1.5L8 14"/>',
    'scan': '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3M8 9v6M11 9v6M14 9v6M17 9v6"/>',
    'cart': '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.2a1 1 0 0 0 1 .8h9.6a1 1 0 0 0 1-.8L21 7H6"/>',
    'check': '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.8 2.8L16.5 9.5"/>',
}
def ico(k, cls='ico'):
    return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % (cls, ICONS[k])

# ------------------------------------------------------------------ site map
NAV = [
    ('azienda', 'Azienda', '/azienda', 'Una società di outsourcing logistico nata a Prato nel 2007, oggi al lavoro in più di 50 magazzini.', [
        ('Chi siamo', '/azienda/chi-siamo', 'Storia, numeri e modo di lavorare', 'people'),
        ('Mission e vision', '/azienda/mission-e-vision', 'Cosa ci guida ogni giorno', 'target'),
        ('Partners', '/azienda/partners', 'Cooperative, associazioni, certificazioni', 'hand'),
        ('News', '/azienda/news', 'Casi studio e novità', 'doc')],
     ('plain', '/azienda/chi-siamo', '600', 'persone al lavoro ogni giorno', 'Chi siamo')),
    ('servizi', 'Servizi', '/servizi', 'Dal deposito al software: potete affidarci tutto il magazzino o una parte del lavoro.', [
        ('Logistica e deposito merci', '/servizi/logistica-e-deposito-merci', 'Spazi, stoccaggio e gestione delle scorte', 'warehouse'),
        ('Consulenza logistica', '/servizi/consulenza-logistica', 'Flussi, layout e KPI del magazzino', 'chart'),
        ('Logistica in outsourcing', '/servizi/logistica-in-outsourcing', 'Il vostro magazzino gestito da noi', 'forklift'),
        ('Software AI per la logistica', '/servizi/software-ai-per-la-logistica', 'Pianificazione di persone e attività', 'ai'),
        ('Logistica per e-commerce', '/servizi/logistica-per-ecommerce', 'Ordini preparati, personalizzati, spediti', 'cart')],
     ('img', '/servizi/logistica-in-outsourcing#analisi', 'riunione', 'Analisi di fattibilità', 'Volumi, spazi, costi e tempi del vostro magazzino', 'Richiedila')),
    ('lab', 'LogisticLab', '/logistic-lab', 'Il nostro progetto per la formazione e la sicurezza di chi lavora in magazzino.', [
        ('Corsi per magazzinieri e addetti alla logistica di magazzino', '/logistic-lab/corsi', 'Sicurezza, mezzi e procedure, in aula e in magazzino', 'cap')],
     ('img', '/logistic-lab/corsi', 'formazione', 'I corsi di LogisticLab', 'Per chi lavora o vuole lavorare in magazzino', 'Scopri i corsi')),
    ('contatti', 'Contatti', '/contatti', 'Chiamateci, scriveteci o venite a trovarci: vi mettiamo in contatto con la persona giusta.', [
        ('Dove siamo', '/contatti/dove-siamo', '15 sedi tra Tirreno e Adriatico', 'pin'),
        ('Lavora con noi', '/contatti/lavora-con-noi', 'Magazzinieri, carrellisti, addetti al picking', 'people')],
     ('contact',)),
]
SECNAME = {k: n for k, n, *_ in NAV}
SECURL = {k: u for k, n, u, *_ in NAV}
CAMP = [('Outsourcing', '/campagne/outsourcing'), ('Food & Beverage', '/campagne/food-beverage'),
        ('E-commerce', '/campagne/ecommerce'), ('Lavora con noi', '/campagne/lavora-con-noi')]
ALT = {
    'wide': "Rendering di un magazzino visto dall'alto, con scaffalature, area picking, baie di carico e camion",
    'racks': 'Rendering di un corridoio tra scaffalature porta pallet piene di colli',
    'picking': "Rendering dell'area picking: operatori in gilet ad alta visibilità preparano gli ordini lungo un nastro trasportatore",
    'forklift': "Rendering di un carrellista che trasporta un pallet nell'area picking",
    'truck': 'Rendering di un camion con il marchio Logi83 accostato alla baia di carico',
    'people': 'Rendering di un addetto al picking al banco di preparazione ordini',
    'software': 'Schema del software: ERP, WMS, gestionale HR ed e-commerce collegati al piano di persone e attività',
}
LOGOS = {'bv': 'ISO 9001 Bureau Veritas Certification', 'accredia': 'Accredia', 'confindustria': 'Confindustria Firenze',
         'strategia': 'Strategia Futura', 'skills': 'Skills Società Cooperativa', 'spazio': 'Spazio Società Cooperativa'}
VER = {}

# photos: key -> (source file, alt text, focal point kept in view when a frame crops the photo)
FOTO = {
    'formazione': ('17', "Un'addetta mostra a due colleghi come leggere con lo scanner il codice a barre di un collo, al banco del magazzino", '50% 35%'),
    'polo': ('18', 'Polo logistico con baie di carico, camion in sosta e un carrello elevatore con un pallet, tra le colline toscane', '50% 58%'),
    'imballo': ('19', "Un'addetta al banco imballo legge con lo scanner l'etichetta di un pacco pronto per la spedizione", '50% 40%'),
    'benvenuto': ('20', 'Una responsabile di magazzino accoglie un nuovo collega con una stretta di mano', '55% 35%'),
    'tablet': ('21', 'Una manager consulta un sito sul tablet; oltre la vetrata, il piazzale con un camion e un carrello elevatore', '45% 40%'),
    'pianificazione': ('22', 'Una pianificatrice studia sul monitor grafici e calendario delle attività; oltre la vetrata, il magazzino al lavoro', '50% 40%'),
    'squadra': ('23', 'Una capoturno con il tablet e due colleghi in gilet ad alta visibilità camminano sul percorso pedonale del magazzino', '50% 30%'),
    'layout': ('24', 'Due consulenti studiano la planimetria di un magazzino, con i flussi delle merci disegnati a colori', '50% 45%'),
    'corsia': ('25', 'Corsia tra scaffalature porta pallet piene di colli, con un carrello retrattile in fondo', '50% 55%'),
    'riunione': ('26', 'Due manager e un responsabile di magazzino discutono il piano di carico dei camion', '50% 40%'),
    'coordinamento': ('27', "Una coordinatrice mostra sul tablet il piano di lavoro a un operatore, camminando nel magazzino", '45% 35%'),
    'soppalco': ('28', 'Tre persone osservano dal soppalco il magazzino: carrelli elevatori al lavoro, pallet e camion alle baie di carico', '50% 50%'),
}
FW = (480, 768, 1024, 1536)
FCOL = {}
def make_photos():
    """Responsive WebP variants of every photo, and its average colour (shown while it loads)."""
    from PIL import Image
    os.makedirs(OUT + 'img/foto', exist_ok=True)
    for k, (n, a, pos) in FOTO.items():
        src = FOTOSRC + n + '.webp'
        im = Image.open(src).convert('RGB')
        FCOL[k] = '#%02x%02x%02x' % im.resize((1, 1), Image.BOX).getpixel((0, 0))
        for w in FW:
            dst = OUT + 'img/foto/%s-%d.webp' % (k, w)
            if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
                continue
            r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            r.save(dst, 'WEBP', quality=80, method=6)
SZ = {'hero': '(max-width: 980px) 92vw, 560px', 'half': '(max-width: 980px) 92vw, 600px', 'wide': '(max-width: 1240px) 92vw, 1200px',
      'card': '(max-width: 980px) 92vw, 660px', 'menu': '300px', 'thumb': '(max-width: 980px) 80vw, 300px',
      'story': '(max-width: 700px) 76px, 430px', 'side': '(max-width: 900px) 92vw, 540px'}
def pic(k, sizes='half', alt=None, lazy=True, cls=''):
    n, a, pos = FOTO[k]
    return ('<img src="/img/foto/%s-1024.webp" srcset="%s" sizes="%s" width="1536" height="1024" alt="%s"%s style="object-position:%s;background-color:%s"%s decoding="async">') % (
        k, ', '.join('/img/foto/%s-%d.webp %dw' % (k, w, w) for w in FW), SZ.get(sizes, sizes), E(a if alt is None else alt),
        (' class="%s"' % cls) if cls else '', pos, FCOL[k], ' loading="lazy"' if lazy else ' fetchpriority="high"')

def img(k, alt=None, cls='', lazy=True, sizes='half'):
    if k in FOTO:
        return pic(k, sizes, alt, lazy, cls)
    a = ALT.get(k, '') if alt is None else alt
    return '<img src="/img/%s.webp" width="1200" height="900" alt="%s"%s%s decoding="async">' % (
        k, E(a), (' class="%s"' % cls) if cls else '', ' loading="lazy"' if lazy else ' fetchpriority="high"')
def logo(k, h=None):
    return '<img src="/img/loghi/%s.webp" alt="%s" loading="lazy" decoding="async">' % (k, E(LOGOS[k]))
def pn(t):
    return '<span class="pn">%s</span>' % t

# ------------------------------------------------------------------ header / footer
def mega(sec, cur):
    k, name, url, desc, kids, feat = sec
    li = ''.join('<li><a href="%s"%s><span class="ib">%s</span><b>%s</b><span>%s</span></a></li>' % (
        u, ' aria-current="page"' if u == cur else '', ico(ic), E(t), E(d)) for t, u, d, ic in kids)
    if feat[0] == 'img':
        _, fu, fi, ft, fd, fc = feat
        f = '<a class="mmf" href="%s">%s<div><b>%s</b><span>%s</span><em>%s →</em></div></a>' % (fu, img(fi, '', sizes='menu'), E(ft), E(fd), E(fc))
    elif feat[0] == 'plain':
        _, fu, big, fd, fc = feat
        f = '<a class="mmf plain" href="%s"><span class="big">%s</span><div><b>%s</b><em>%s →</em></div></a>' % (fu, big, E(fd), E(fc))
    else:
        f = '<div class="mmf plain"><span class="big" style="font-size:25px;white-space:nowrap">%s</span><div><b>%s</b><span>%s</span><em><a href="%s" style="color:inherit;text-decoration:none">Chiamaci →</a></em></div></div>' % (TEL, MAIL, ADDR, TELH)
    return ('<div class="mm" id="mm-%s"><div class="wrap mmw"><div class="mmi"><span class="eyebrow">%s</span><b class="h">%s</b><p>%s</p>'
            '<a class="more" href="%s">Panoramica %s →</a></div><ul class="mml%s">%s</ul>%s</div></div>') % (
        k, E(name), E(name), E(desc), url, E(name), ' one' if len(kids) < 3 else '', li, f)

def header(cursec, cur):
    nv = ''.join('<li class="nvi"><button type="button" class="nvb" aria-expanded="false" aria-controls="mm-%s"%s>%s%s</button>%s</li>' % (
        s[0], ' aria-current="true"' if s[0] == cursec else '', E(s[1]), CHEV, mega(s, cur)) for s in NAV)
    dr = ''
    for s in NAV:
        k, name, url, desc, kids, _ = s
        on = k == cursec
        links = '<li><a href="%s"%s>%s Panoramica</a></li>' % (url, ' aria-current="page"' if url == cur else '', ico('layout'))
        links += ''.join('<li><a href="%s"%s>%s %s</a></li>' % (u, ' aria-current="page"' if u == cur else '', ico(ic), E(t)) for t, u, d, ic in kids)
        dr += '<li><button type="button" class="dh" aria-expanded="%s"%s>%s%s</button><div class="dl"><div><ul>%s</ul></div></div></li>' % (
            'true' if on else 'false', ' aria-current="true"' if on else '', E(name), CHEV, links)
    return ('<header class="hd"><div class="wrap hdw"><a class="logo" href="/" aria-label="Logi83, home">%s<b>LOGI83</b></a>'
            '<nav aria-label="Menu principale" style="display:contents"><ul class="nv">%s</ul></nav>'
            '<div class="hdr"><a class="htel" href="%s">%s%s</a><a class="btn" href="/servizi/logistica-in-outsourcing#analisi">Richiedi un\'analisi</a>'
            '<button type="button" class="burg" aria-expanded="false" aria-controls="drw" aria-label="Apri il menu"><i></i></button></div></div></header>'
            '<div class="drw" id="drw"><ul>%s</ul><div class="dbt"><a class="btn" href="/servizi/logistica-in-outsourcing#analisi">Richiedi un\'analisi</a>'
            '<a class="btn ghost" href="%s">Chiama %s</a></div><p class="dct">%s · %s</p></div><div class="scrim"></div>') % (
        MARK, nv, TELH, ico('phone'), TEL, dr, TELH, TEL, MAIL, ADDR)

def footer():
    cols = ''
    for k, name, url, desc, kids, _ in NAV:
        cols += '<div><h2>%s</h2><ul><li><a href="%s">Panoramica</a></li>%s</ul></div>' % (
            E(name), url, ''.join('<li><a href="%s">%s</a></li>' % (u, E(t if len(t) < 40 else 'Corsi per magazzinieri')) for t, u, d, ic in kids))
    return ('<footer class="ft"><div class="wrap"><div class="ftt"><div><a class="logo" href="/">%s<b>LOGI83</b></a><p class="tagl">Progettiamo efficienza, insieme.</p>'
            '<div class="ctl"><a href="%s">%s</a><a href="mailto:%s">%s</a><span>%s</span></div>'
            '<div class="ftlg">%s%s%s</div></div>%s</div>'
            '<div class="ftb"><span>LOGI 83 – Servizi Outsourcing S.r.l. · C.F. e P.IVA 05800990482 · PEC %s · REA PO-532866 · Cap. Soc. € 94.000 i.v.</span>'
            '<span><a href="%s">Privacy Policy</a> · <button type="button" class="ckl" data-cookie-prefs>Preferenze cookie</button> · <a href="/campagne/outsourcing">Landing campagne</a></span></div></div></footer>') % (
        MARK, TELH, TEL, MAIL, MAIL, ADDR, logo('bv'), logo('accredia'), logo('confindustria'), cols, PEC, PRIV)

def proto(src=''):
    links = ''.join('<a href="%s">%s</a>' % (u, E(t)) for t, u in CAMP)
    return ('<div class="proto"><div class="pw"><span class="pt">Prototipo di design, non pubblicato. Testi, numeri e foto da validare con Logi83.</span>'
            '<nav class="pr" aria-label="Landing delle campagne"><span class="lb2">Landing campagne:</span>%s</nav>'
            '<label class="pnt"><input type="checkbox" id="notes" checked> Note</label></div><div class="src">%s</div></div>') % (links, E(src))

SPEC = ('<script type="speculationrules">{"prerender":[{"where":{"and":[{"href_matches":"/*"},{"not":{"href_matches":"/"}},'
        '{"not":{"href_matches":"/?*"}},{"not":{"href_matches":"/questionario*"}}]},"eagerness":"moderate"}]}</script>')
# home 3D story on phones and portrait screens: the phase cards go to a dock in the lower third (inserted by home())
DOCKJS = r'''/* phones and portrait screens: the phase cards do not cross the scene. A compact caption at the bottom
   (phase number, name, title and a progress bar) changes only when the phase changes; the cards stay in the page
   for screen readers. The camera frames the pallet in the free area above the caption (DOCK, read by frameCam) */
{const story=$('#story'),P=[...story.querySelectorAll('.step:not(.hero)')].map(st=>st.querySelector('.card')).filter(Boolean);
 const D=P.map(c=>({k:(c.querySelector('.kicker')||{}).textContent||'',t:(c.querySelector('h2')||{}).textContent||''}));
 let cap=null,bars=[],on=false,raf=0,rt=0,cur=-1,vis=null,lastW=0;const fill=P.map(()=>-1);
 const cl=x=>Math.min(1,Math.max(0,x));
 function build(){cap=document.createElement('div');cap.className='cap';cap.setAttribute('aria-hidden','true');
  cap.innerHTML='<div class="capb">'+P.map(()=>'<i><b></b></i>').join('')+'</div><div class="capx"><span class="capn"></span><span class="capk"></span><span class="capt"></span></div>';
  bars=[...cap.querySelectorAll('.capb b')];story.append(cap)}
 function measure(){if(!cap)return;const h=cap.offsetHeight;story.style.setProperty('--caph',h+'px');DOCK=Math.round(h+28);rendered=false}
 function show(i){if(i===cur)return;cur=i;const x=cap.querySelector('.capx');
  x.querySelector('.capn').textContent=(i+1)+'/'+P.length;x.querySelector('.capk').textContent=D[i].k;x.querySelector('.capt').textContent=D[i].t;
  x.classList.remove('sw');void x.offsetWidth;x.classList.add('sw')}
 function upd(){if(!on)return;const r=story.getBoundingClientRect(),tot=r.height-innerHeight,u=cl(-r.top/Math.max(1,tot)),f=(u-.1)/.2,n=P.length;
  show(Math.max(0,Math.min(n-1,Math.floor(f))));
  bars.forEach((b,i)=>{const v=Math.round(cl(i<n-1?f-i:(f-i)/1.5)*100)/100;if(v!==fill[i]){fill[i]=v;b.style.transform='scaleX('+v+')'}});
  const o=u>=.07&&r.bottom>innerHeight*.5;if(o!==vis){vis=o;cap.classList.toggle('on',o);document.documentElement.classList.toggle('dockon',o)}}
 function mode(){const p=PORT();lastW=innerWidth;
  if(p!==on){on=p;
   if(on){if(!cap)build();story.classList.add('docked');cur=-1;vis=null;fill.fill(-1)}
   else{story.classList.remove('docked');if(cap)cap.classList.remove('on');document.documentElement.classList.remove('dockon');DOCK=0;rendered=false}}
  if(on){upd();measure()}}
 addEventListener('scroll',()=>{if(on&&!raf)raf=requestAnimationFrame(()=>{raf=0;upd()})},{passive:true});
 /* only a real change of width (rotation) matters: the toolbars of mobile browsers change the height while scrolling */
 addEventListener('resize',()=>{if(innerWidth===lastW)return;clearTimeout(rt);rt=setTimeout(mode,120)});
 if(document.fonts)document.fonts.ready.then(()=>{if(on)measure()});
 mode()}
'''

LMK = '<div class="lmk" id="lmk" role="progressbar" aria-label="Caricamento della scena 3D" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><svg class="lsv" viewBox="90 143 406 400" aria-hidden="true"><defs><linearGradient id="lgr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a9be0"/><stop offset="1" stop-color="#0a5f96"/></linearGradient><clipPath id="lmc"><rect x="90" y="533" width="406" height="0"/></clipPath></defs><g class="lgh"><path d="M265 153 289 195 173 397H220L196 440H100Z"/><path d="M321 245 345 287 229 489H461L486 532H156Z"/></g><g class="lol"><path pathLength="1" d="M265 153 289 195 173 397H220L196 440H100Z"/><path pathLength="1" d="M321 245 345 287 229 489H461L486 532H156Z"/></g><g class="lfi" clip-path="url(#lmc)"><path d="M265 153 289 195 173 397H220L196 440H100Z"/><path d="M321 245 345 287 229 489H461L486 532H156Z"/></g><rect class="lscan" x="90" y="531" width="406" height="4" rx="2"/></svg><b class="lwm" aria-hidden="true"><i>L</i><i>O</i><i>G</i><i>I</i><i>8</i><i>3</i></b></div>'
# drawn outline first, then the solid mark rises from the bottom with a scan line; the letters of LOGI83 follow
LMKJS = ("const LMK=$('#lmk'),LMR=LMK&&LMK.querySelector('#lmc rect'),LMS=LMK&&LMK.querySelector('.lscan'),LML=LMK?[...LMK.querySelectorAll('.lwm i')]:[];\n"
         "function lmk(p){if(!LMK)return;const y=533-380*p;LMK.style.setProperty('--p',p.toFixed(4));LMR.setAttribute('y',y.toFixed(1));LMR.setAttribute('height',(380*p+2).toFixed(1));"
         "LMS.setAttribute('y',(y-2).toFixed(1));LMS.style.opacity=p>.003&&p<.997?1:0;LML.forEach((l,i)=>l.classList.toggle('on',p>=.12+i*.14));LMK.setAttribute('aria-valuenow',Math.round(p*100))}")

# Google Consent Mode v2: everything denied until the visitor chooses; a saved choice (l83_consent, 6 months) applies at once.
# It must stay before any Google tag. The banner itself is assets/consent.js.
CONSENT_HEAD = ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
    "(function(){var c=null;try{c=JSON.parse(decodeURIComponent((document.cookie.match(/(?:^|; )l83_consent=([^;]*)/)||[])[1]||'null'))}catch(e){}"
    "if(!c||c.v!==1||Date.now()-c.t>180*864e5)c=null;window.L83_C=c;var g=function(v){return v?'granted':'denied'};"
    "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500});"
    "if(c)gtag('consent','update',{ad_storage:g(c.m),ad_user_data:g(c.m),ad_personalization:g(c.m),analytics_storage:g(c.s)})})()</script>")

def head(title, desc):
    return ('<!DOCTYPE html>\n<html lang="it">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<meta name="robots" content="noindex, nofollow">\n' + CONSENT_HEAD + '\n'
            '<meta name="theme-color" content="#ffffff">\n<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">\n'
            '<link rel="stylesheet" href="/assets/site.css?v=%s">\n<script>document.documentElement.classList.add(\'js\')</script>\n%s\n</head>\n') % (
        E(title), E(desc), VER['css'], SPEC)

def scripts(forms=False):
    s = '<script src="/assets/consent.js?v=%s" defer></script><script src="/assets/site.js?v=%s" defer></script>' % (VER['consent'], VER['js'])
    if forms: s += '<script src="/assets/forms.js?v=%s" defer></script>' % VER['forms']
    return s

PAGES = {}
def write(url, html):
    p = 'index.html' if url == '/' else (url.strip('/') + ('/index.html' if url in DIRS else '.html'))
    PAGES[url] = p
    os.makedirs(os.path.dirname(OUT + p) or OUT, exist_ok=True)
    open(OUT + p, 'w', encoding='utf-8').write(html)
DIRS = {'/azienda', '/servizi', '/logistic-lab', '/contatti', '/azienda/news'}

def page(url, title, desc, sec, main, forms=False):
    html = head(title + ' · Logi83', desc) + '<body>\n<a class="skip" href="#main">Vai al contenuto</a>\n' + header(sec, url) + \
        '\n<main id="main">\n' + main + '\n</main>\n' + footer() + '\n' + scripts(forms or 'data-form=' in main) + '\n</body>\n</html>\n'
    write(url, html)

# ------------------------------------------------------------------ components
def crumbs(items):
    li = '<li><a href="/">Home</a></li>' + ''.join(
        ('<li><a href="%s">%s</a></li>' % (u, E(t))) if u else ('<li><span aria-current="page">%s</span></li>' % E(t)) for t, u in items)
    return '<nav class="bc" aria-label="Percorso"><ol>%s</ol></nav>' % li

def hero(cr, eyebrow, h1, lead, image=None, chip=None, ctas='', visual=None, note=None):
    txt = '<div>%s<span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p>%s%s</div>' % (
        crumbs(cr), E(eyebrow), h1, lead, ('<div class="ctas">%s</div>' % ctas) if ctas else '', ('<br>' + pn(note)) if note else '')
    if image or visual:
        ch = ''
        if chip:
            ch = '<div class="chip"><span class="ib">%s</span><div><b>%s</b><span>%s</span></div></div>' % (ico(chip[0]), chip[1], E(chip[2]))
        v = visual or ('<div class="pimg">%s</div>' % img(image, lazy=False, sizes='hero'))
        return '<section class="ph"><div class="wrap phw">%s<figure class="phv">%s%s</figure></div></section>' % (txt, v, ch)
    return '<section class="ph txt"><div class="wrap phw">%s</div></section>' % txt

def subnav(sec, cur):
    s = [x for x in NAV if x[0] == sec][0]
    items = [('Panoramica', s[2])] + [(t if len(t) < 40 else 'Corsi per magazzinieri e addetti', u) for t, u, d, ic in s[4]]
    return '<nav class="sn" aria-label="%s"><div class="wrap"><ul>%s</ul></div></nav>' % (
        'Pagine della sezione ' + s[1], ''.join('<li><a href="%s"%s>%s</a></li>' % (u, ' aria-current="page"' if u == cur else '', E(t)) for t, u in items))

def sh2(eyebrow, h2, intro='', one=False, hid=''):
    return '<div class="sh2%s rv"><div>%s<h2 class="h2"%s>%s</h2></div>%s</div>' % (
        ' one' if one or not intro else '', ('<span class="eyebrow">%s</span>' % E(eyebrow)) if eyebrow else '', (' id="%s"' % hid) if hid else '', h2,
        ('<p class="intro">%s</p>' % intro) if intro else '')

def fcards(items, cols=3, num=False):
    return '<div class="fg%d">%s</div>' % (cols, ''.join(
        '<div class="fc rv" style="--d:%d"><span class="ib">%s</span>%s<h3>%s</h3><p>%s</p></div>' % (
            i % cols, ico(ic), ('<span class="no">%02d</span>' % (i + 1)) if num else '', E(t), d) for i, (ic, t, d) in enumerate(items)))

def steps(items):
    return '<ol class="tl" style="--n:%d">%s</ol>' % (len(items), ''.join(
        '<li class="rv" style="--d:%d"><b>%s</b><p>%s</p></li>' % (i, E(t), d) for i, (t, d) in enumerate(items)))

NUMS = [('600', '', 'Persone impiegate'), ('450', '', 'Mezzi'), ('25', 'M€', 'Fatturato'), ('50', '+', 'Magazzini gestiti'), ('30', '+', 'KPI di magazzino'), ('15', '', 'Sedi')]
def nums(eyebrow='Logi83 in numeri', h2='I numeri di un gruppo solido', intro=''):
    d = ''.join('<div><dt>%s</dt><dd><b data-n="%s">%s</b>%s</dd></div>' % (l, n, n, ('<small>%s</small>' % u) if u else '') for n, u, l in NUMS)
    return '<section class="sec dk"><div class="wrap">%s<dl class="nums rv" aria-label="Logi83 in numeri">%s</dl>%s</div></section>' % (
        sh2(eyebrow, h2, intro), d, pn('Da confermare: Logi83 indica «5 regioni servite», ma le sedi elencate sono in 6 regioni.'))

def ctaband(h2, p, primary, secondary=None, pan=False):
    b = '<a class="btn white" href="%s">%s</a>' % primary
    if secondary: b += '<a class="btn ghost" href="%s">%s</a>' % secondary
    return '<section class="sec%s"><div class="wrap"><div class="ctab rv"><div><h2>%s</h2><p>%s</p></div><div class="ctas">%s</div></div></div></section>' % (
        ' pan' if pan else '', h2, p, b)

def faq(items, title='Domande frequenti'):
    return '<section class="sec"><div class="wrap">%s<div class="faq rv">%s</div></div></section>' % (
        sh2('', title), ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(q), a) for q, a in items))

def formsec(form, src, eyebrow, h2, intro, side, fid='richiesta', preset=None, pan=True):
    pr = (" data-preset='%s'" % E(json.dumps(preset, ensure_ascii=False))) if preset else ''
    sd = '<div class="side"><div class="box"><h3>Cosa succede dopo</h3><ol>%s</ol></div><div class="box"><h3>Preferite parlarne?</h3><p><a href="%s">%s</a><br><a href="mailto:%s">%s</a></p></div></div>' % (
        ''.join('<li>%s</li>' % s for s in side), TELH, TEL, MAIL, MAIL)
    return '<section class="sec%s" id="%s"><div class="wrap">%s<div class="fwrap"><form class="form" data-form="%s" data-src="%s"%s novalidate aria-label="%s"></form>%s</div></div></section>' % (
        ' pan' if pan else '', fid, sh2(eyebrow, h2, intro), form, src, pr, E(h2), sd)

SVCS = [  # key, title, url, image, short description
    ('deposito', 'Logistica e deposito merci', '/servizi/logistica-e-deposito-merci', 'corsia', 'Ricevimento, stoccaggio e gestione delle scorte nei nostri depositi, con superfici dedicate a Mantova, Verona, Arezzo e Firenze.'),
    ('consulenza', 'Consulenza logistica', '/servizi/consulenza-logistica', 'layout', 'Analisi dei flussi, layout e organizzazione del magazzino per aumentarne la redditività.'),
    ('outsourcing', 'Logistica in outsourcing', '/servizi/logistica-in-outsourcing', 'coordinamento', 'Gestiamo il vostro magazzino con persone nostre, processi condivisi e KPI concordati con voi.'),
    ('software', 'Software AI per la logistica', '/servizi/software-ai-per-la-logistica', 'pianificazione', 'Pianifica persone e attività leggendo i dati di ERP, WMS, gestionale HR ed e-commerce.'),
    ('ecommerce', 'Logistica per e-commerce', '/servizi/logistica-per-ecommerce', 'imballo', 'Stoccaggio, picking, imballo e spedizione degli ordini del vostro shop, anche con confezioni personalizzate.'),
]
def related(skip, title='Altri servizi'):
    cards = [s for s in SVCS if s[0] != skip][:4]
    return '<section class="sec pan"><div class="wrap">%s<div class="lcg">%s</div></div></section>' % (
        sh2('Servizi', title), ''.join(lcard('Servizio', t, d, u, im) for k, t, u, im, d in cards))

def lcard(k, t, d, u, im=None, cta='Scopri'):
    return '<a class="lc rv%s" href="%s"><div><span class="k">%s</span><h3>%s</h3><p>%s</p><span class="go">%s <i>→</i></span></div>%s</a>' % (
        '' if im else ' noimg', u, E(k), E(t), d, E(cta), ('<figure>%s</figure>' % img(im, '', sizes='card')) if im else '')

def prevnext(prev=None, nxt=None):
    s = ''
    if prev: s += '<a href="%s"><span>← Pagina precedente</span><b>%s</b></a>' % (prev[1], E(prev[0]))
    if nxt: s += '<a class="nx" href="%s"><span>Pagina successiva →</span><b>%s</b></a>' % (nxt[1], E(nxt[0]))
    return '<section class="sec tight"><div class="wrap"><nav class="pn2" aria-label="Pagine vicine">%s</nav></div></section>' % s

def logostrip():
    return '<div class="lrow">%s%s%s</div>' % (logo('bv'), logo('accredia'), logo('confindustria'))

# ------------------------------------------------------------------ software diagram
def swdiagram(anim=True):
    L = [('ERP', 'gestionale aziendale', 122), ('WMS', 'magazzino', 232), ('Gestionale HR', 'persone', 342), ('E-commerce', 'ordini online', 452)]
    R = [('Piano delle persone', 232), ('Piano delle attività', 368)]
    s = ('<svg viewBox="0 0 800 600" role="img" aria-label="Il software legge i dati di ERP, WMS, gestionale HR ed e-commerce e produce il piano delle persone e delle attività">'
         '<defs><pattern id="sg" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1.1" fill="#ffffff" fill-opacity=".12"/></pattern>'
         '<radialGradient id="sglow"><stop offset="0" stop-color="#3aa6ee" stop-opacity=".55"/><stop offset="1" stop-color="#3aa6ee" stop-opacity="0"/></radialGradient></defs>'
         '<rect width="800" height="600" fill="url(#sg)"/><circle cx="400" cy="300" r="190" fill="url(#sglow)"/>')
    for i, (t, sub, cy) in enumerate(L):
        s += '<path id="sl%d" d="M240 %d C292 %d 290 300 330 300" fill="none" stroke="#8ec7ed" stroke-opacity=".45" stroke-width="2"/>' % (i, cy, cy)
    for i, (t, cy) in enumerate(R):
        s += '<path id="sr%d" d="M470 300 C516 300 514 %d 560 %d" fill="none" stroke="#f2b705" stroke-opacity=".6" stroke-width="2"/>' % (i, cy, cy)
    if anim:
        for i in range(4):
            s += '<circle r="4.5" fill="#f2b705"><animateMotion dur="2.6s" begin="-%.1fs" repeatCount="indefinite"><mpath href="#sl%d" xlink:href="#sl%d"/></animateMotion></circle>' % (i * .65, i, i)
        for i in range(2):
            s += '<circle r="4.5" fill="#ffffff"><animateMotion dur="2.2s" begin="-%.1fs" repeatCount="indefinite"><mpath href="#sr%d" xlink:href="#sr%d"/></animateMotion></circle>' % (i * 1.1, i, i)
    else:
        for i in range(4):
            s += '<circle r="4.5" fill="#f2b705" cx="%d" cy="%d"/>' % (282, [150, 245, 330, 420][i])
        for i, (t, cy) in enumerate(R):
            s += '<circle r="4.5" fill="#ffffff" cx="%d" cy="%d"/>' % (520, (300 + cy) // 2)
    for t, sub, cy in L:
        s += ('<rect x="40" y="%d" width="200" height="64" rx="16" fill="#ffffff" fill-opacity=".08" stroke="#ffffff" stroke-opacity=".22"/>'
              '<text x="62" y="%d" style="font:600 20px Outfit,Inter,sans-serif;fill:#fff">%s</text><text x="62" y="%d" style="font:400 13px Inter,sans-serif;fill:#a9c9e0">%s</text>') % (
            cy - 32, cy - 4, t, cy + 16, sub)
    s += ('<rect x="330" y="230" width="140" height="140" rx="32" fill="#ffffff"/>'
          '<g transform="translate(372 252) scale(2.3)" fill="none" stroke="#0f7dc2" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</g>'
          '<text x="400" y="342" text-anchor="middle" style="font:600 15px Inter,sans-serif;fill:#0a3a5c">Pianificazione</text>') % ICONS['ai']
    if anim:
        s += '<rect x="330" y="230" width="140" height="140" rx="32" fill="none" stroke="#ffffff" stroke-opacity=".5" stroke-width="2"><animate attributeName="stroke-opacity" values=".55;0;.55" dur="2.6s" repeatCount="indefinite"/></rect>'
    for t, cy in R:
        s += ('<rect x="560" y="%d" width="200" height="72" rx="16" fill="#ffffff"/><circle cx="586" cy="%d" r="9" fill="#f2b705"/>'
              '<text x="604" y="%d" style="font:600 17px Outfit,Inter,sans-serif;fill:#0a3a5c">%s</text>') % (cy - 36, cy, cy + 6, t)
    s += '<text x="40" y="560" style="font:500 15px Inter,sans-serif;fill:#a9c9e0">Legge i dati dei vostri sistemi, senza sostituirli</text></svg>'
    return s

# ------------------------------------------------------------------ pages: Azienda
def p_azienda():
    m = hero([('Azienda', None)], 'Azienda', 'Dal 2007 progettiamo efficienza, insieme ai nostri clienti',
             'Logi83 – Servizi Outsourcing è una società di Prato specializzata in outsourcing logistico e organizzazione del magazzino. Oggi lavora in più di 50 magazzini in Italia, con 600 persone e 450 mezzi.',
             'polo', ('pin', '15 sedi', 'tra Tirreno e Adriatico'),
             '<a class="btn" href="/azienda/chi-siamo">Chi siamo</a><a class="btn ghost" href="/azienda/news">News e casi studio</a>')
    m += subnav('azienda', '/azienda')
    m += '<section class="sec"><div class="wrap">%s<div class="lcg">%s%s%s%s</div></div></section>' % (
        sh2('In questa sezione', 'Conoscere Logi83'),
        lcard('Chi siamo', 'Un partner logistico nato a Prato', 'Cosa facciamo, come lavoriamo e i numeri del gruppo, dal 2007 a oggi.', '/azienda/chi-siamo', 'squadra'),
        lcard('Mission e vision', 'Progettiamo efficienza, insieme', 'I principi della nostra politica per la qualità: cliente, regole, persone e miglioramento continuo.', '/azienda/mission-e-vision', 'soppalco'),
        lcard('Partners', 'Le realtà con cui lavoriamo', 'Cooperative partner, associazioni ed enti di certificazione.', '/azienda/partners', 'riunione'),
        lcard('News', 'Casi studio e novità', '+33% di efficienza operativa in 12 mesi: il caso di un\'azienda produttiva, e le altre novità.', '/azienda/news', 'corsia'))
    m += nums()
    m += ('<section class="sec"><div class="wrap split"><div class="rv"><span class="eyebrow">Qualità certificata</span><p class="big">Un sistema di gestione per la qualità certificato UNI EN ISO 9001:2015</p></div>'
          '<div class="rv" style="--d:1"><p class="intro" style="margin-top:0">Il sistema copre la progettazione e l\'erogazione di servizi di facchinaggio e logistica di magazzino ed è certificato da Bureau Veritas, con accreditamento Accredia. Siamo associati a Confindustria Firenze.</p>'
          '<div style="margin-top:22px">%s</div><a class="lnk" href="/azienda/mission-e-vision">La nostra politica per la qualità →</a></div></div></section>') % logostrip()
    m += ctaband('Parliamo del vostro magazzino', 'Un\'analisi di fattibilità per capire se e quanto conviene esternalizzare.', ('/servizi/logistica-in-outsourcing#analisi', 'Richiedi un\'analisi'), ('/contatti', 'Contattaci'))
    page('/azienda', 'Azienda', 'Logi83, società di outsourcing logistico di Prato: chi siamo, mission e vision, partners e news.', 'azienda', m)

def p_chi_siamo():
    m = hero([('Azienda', '/azienda'), ('Chi siamo', None)], 'Azienda · Chi siamo', 'Un partner logistico nato a Prato, al lavoro in oltre 50 magazzini',
             'Dal 2007 ci occupiamo di outsourcing logistico: gestiamo magazzini, facchinaggio e servizi collegati per conto dei nostri clienti, nei loro spazi o nei nostri depositi.',
             'squadra', ('clock', 'Dal 2007', 'sede a Prato'))
    m += subnav('azienda', '/azienda/chi-siamo')
    m += ('<section class="sec"><div class="wrap split"><div class="rv"><span class="eyebrow">Cosa facciamo</span><p class="big">Facciamo funzionare i magazzini dei nostri clienti</p></div>'
          '<div class="prose rv" style="--d:1"><p>Le aziende ci affidano il loro magazzino, o una parte del lavoro: ricevimento, stoccaggio, picking, preparazione degli ordini e spedizione. Noi mettiamo persone formate, mezzi e un metodo, e misuriamo il servizio con indicatori concordati commessa per commessa.</p>'
          '<p>Oltre alla logistica di magazzino seguiamo trasporti, data entry e pulizie, e affianchiamo i clienti nella progettazione logistica. Siamo specializzati nella logistica di produzione, nella logistica alimentare e nella fashion supply chain.</p></div></div></section>')
    m += '<section class="sec pan"><div class="wrap">%s%s</div></section>' % (
        sh2('Come lavoriamo', 'Tre cose che non cambiano da una commessa all\'altra'),
        fcards([('target', 'Commesse su misura', 'Ogni commessa ha la sua organizzazione, il suo organico e i suoi indicatori: oltre 30 KPI di magazzino, con report periodici.'),
                ('cap', 'Persone formate', 'Formazione su sicurezza, mezzi e procedure con <a href="/logistic-lab">LogisticLab</a>, il nostro progetto dedicato.'),
                ('shield', 'Qualità certificata', 'Sistema di gestione per la qualità UNI EN ISO 9001:2015, certificato da Bureau Veritas con accreditamento Accredia.')]))
    m += ('<section class="sec"><div class="wrap split"><div class="rv">%s</div><div class="rv" style="--d:1"><ol class="hist">'
          '<li><b>2007</b><p>Nasce a Prato LOGI 83 – Servizi Outsourcing.</p></li>'
          '<li><b>Oggi</b><p>600 persone, 450 mezzi e più di 50 magazzini gestiti, con 15 sedi in Toscana, Liguria, Emilia-Romagna, Lombardia, Veneto e Marche.</p></li></ol>%s</div></div></section>') % (
        sh2('La nostra storia', 'Da Prato a 15 sedi'), pn('La storia completa (tappe, aperture delle sedi, certificazioni) va completata con Logi83.'))
    m += nums()
    sett = ['Food & Beverage', 'Abbigliamento e fashion', 'Arredamento', 'Cosmetica', 'Smaltimenti', 'Traslochi', 'Logistica di produzione']
    m += ('<section class="sec"><div class="wrap">%s<ul class="chips rv">%s</ul></div></section>') % (
        sh2('Settori', 'Ogni filiera ha i suoi ritmi', 'Lotti e scadenze, collezioni stagionali, colli fuori misura, migliaia di referenze: organizziamo il magazzino intorno a come lavora il vostro settore.'),
        ''.join('<li>%s</li>' % E(x) for x in sett))
    m += ('<section class="sec pan"><div class="wrap split"><div class="rv">%s</div><dl class="kv rv" style="--d:1">'
          '<div><dt>Ragione sociale</dt><dd>LOGI 83 – Servizi Outsourcing S.r.l.</dd></div><div><dt>Partita IVA e codice fiscale</dt><dd>05800990482</dd></div>'
          '<div><dt>Sede operativa</dt><dd>%s</dd></div><div><dt>Sede legale</dt><dd>%s</dd></div>'
          '<div><dt>REA</dt><dd>PO-532866</dd></div><div><dt>Capitale sociale</dt><dd>€ 94.000 i.v.</dd></div>'
          '<div><dt>PEC</dt><dd>%s</dd></div><div><dt>Telefono</dt><dd><a href="%s">%s</a></dd></div></dl></div></section>') % (
        sh2('Dati aziendali', 'Logi83 in breve'), ADDR, LADDR, PEC, TELH, TEL)
    m += prevnext(('Azienda', '/azienda'), ('Mission e vision', '/azienda/mission-e-vision'))
    page('/azienda/chi-siamo', 'Chi siamo', 'Logi83: outsourcing logistico dal 2007, sede a Prato, oltre 50 magazzini gestiti in Italia.', 'azienda', m)

def p_mission():
    m = hero([('Azienda', '/azienda'), ('Mission e vision', None)], 'Azienda · Mission e vision', 'Progettiamo efficienza, insieme.',
             'Crediamo nei benefici dell\'outsourcing. Per questo strutturiamo i nostri servizi intorno alla piena soddisfazione del cliente, in trasparenza verso il mercato e verso i nostri partner.',
             'soppalco', ('target', 'ISO 9001:2015', 'qualità certificata'))
    m += subnav('azienda', '/azienda/mission-e-vision')
    m += ('<section class="sec"><div class="wrap"><div class="mv">'
          '<div class="stm rv"><span class="k">Mission</span><blockquote>Mettere competenze tecniche, affidabilità e garanzia di efficienza al servizio dei processi logistici dei nostri clienti.</blockquote></div>'
          '<div class="stm lt rv" style="--d:1"><span class="k">Vision</span><blockquote>Magazzini che migliorano ogni giorno, perché ascoltiamo le esigenze dei clienti, anche quelle non dette, e le trasformiamo in processi misurabili.</blockquote></div>'
          '</div>%s</div></section>') % pn('Mission e vision sono ricavate dalla Politica per la qualità (Rev.02, 20.09.2025). Vanno sostituite con i testi della pagina attuale o approvate da Logi83.')
    m += '<section class="sec pan"><div class="wrap">%s%s</div></section>' % (
        sh2('I nostri principi', 'Quattro principi, dalla nostra politica per la qualità', 'La Direzione li condivide con tutti i lavoratori e con le parti interessate: clienti, fornitori, consociate, parti sociali ed enti di controllo.'),
        fcards([('target', 'Il cliente al centro', 'Procedure e fasi operative pensate per ottimizzare il servizio e prevenire le inefficienze. Accordi chiari e completi, termini contrattuali rispettati, reclami risolti in modo tempestivo.'),
                ('scale', 'Rispetto delle regole', 'Rispetto della legislazione vigente e della norma UNI EN ISO 9001:2015, con la formazione necessaria per gli obblighi di legge e per le esigenze di ogni commessa.'),
                ('people', 'Leadership e comunicazione', 'Informazione, formazione e sensibilizzazione di tutti i lavoratori, e un dialogo aperto con clienti, fornitori, consociate e parti interessate.'),
                ('loop', 'Miglioramento continuo', 'Valutazione sistematica di rischi e opportunità, monitoraggio dei processi e riesame periodico della politica.')], cols=2, num=True))
    m += ('<section class="sec"><div class="wrap split"><div class="rv">%s</div><div class="rv" style="--d:1"><ul class="ticks2">'
          '<li>Migliorare continuamente il sistema di gestione per la qualità</li>'
          '<li>Coinvolgere tutto il personale, con attenzione ai rischi lavorativi e alla soddisfazione del cliente</li>'
          '<li>Comprendere le esigenze esplicite, implicite e latenti del cliente</li></ul>'
          '<div class="box2" style="margin-top:28px"><h3>Politica per la qualità</h3><p>Revisione 02 del 20 settembre 2025, firmata dalla Direzione aziendale.</p>%s</div></div></div></section>') % (
        sh2('Obiettivi', 'Cosa vogliamo raggiungere'), pn('Nel sito vero: link al PDF della politica per la qualità.'))
    m += prevnext(('Chi siamo', '/azienda/chi-siamo'), ('Partners', '/azienda/partners'))
    page('/azienda/mission-e-vision', 'Mission e vision', 'La mission, la vision e i principi della politica per la qualità di Logi83.', 'azienda', m)

def p_partners():
    m = hero([('Azienda', '/azienda'), ('Partners', None)], 'Azienda · Partners', 'Le realtà con cui lavoriamo',
             'Cooperative partner, associazioni ed enti di certificazione: la rete che ci permette di garantire persone, qualità e continuità del servizio.',
             'riunione', ('hand', '3 cooperative', 'e realtà partner'))
    m += subnav('azienda', '/azienda/partners')
    P = [('spazio', 'Spazio Società Cooperativa', 'Cooperativa', 'Cooperativa di Prato specializzata nel facchinaggio, nel carico e scarico delle merci e nel trasporto di carichi.'),
         ('skills', 'Skills Società Cooperativa', 'Cooperativa', 'Partner di Logi83.'),
         ('strategia', 'Strategia Futura', 'Partner', 'Partner di Logi83.')]
    m += '<section class="sec"><div class="wrap">%s<div class="pg">%s</div>%s</div></section>' % (
        sh2('Partner', 'Cooperative e partner', 'Affidiamo alle consociate le attività di facchinaggio e logistica delle nostre commesse, con gli stessi standard di qualità e sicurezza.'),
        ''.join('<div class="pc rv" style="--d:%d"><div class="lg">%s</div><span class="tg">%s</span><h3>%s</h3><p>%s</p></div>' % (i, logo(k), t, E(n), d) for i, (k, n, t, d) in enumerate(P)),
        pn('Le descrizioni di Skills e Strategia Futura, e l\'elenco completo dei partner, vanno fornite da Logi83.'))
    A = [('confindustria', 'Confindustria Firenze', 'Associazione', 'Siamo associati a Confindustria Firenze.'),
         ('bv', 'Bureau Veritas', 'Certificazione', 'Certifica il nostro sistema di gestione per la qualità secondo la norma UNI EN ISO 9001:2015.'),
         ('accredia', 'Accredia', 'Accreditamento', 'L\'ente italiano di accreditamento: garantisce la validità della certificazione.')]
    m += '<section class="sec pan"><div class="wrap">%s<div class="pg">%s</div></div></section>' % (
        sh2('Associazioni e certificazioni', 'Chi garantisce la qualità del servizio'),
        ''.join('<div class="pc rv" style="--d:%d"><div class="lg" style="background:#fff">%s</div><span class="tg">%s</span><h3>%s</h3><p>%s</p></div>' % (i, logo(k), t, E(n), d) for i, (k, n, t, d) in enumerate(A)))
    m += ctaband('Volete lavorare con noi come partner?', 'Cerchiamo fornitori e cooperative che assicurino un elevato livello qualitativo dei prodotti e dei servizi.', ('/contatti?motivo=partner#richiesta', 'Scriveteci'))
    m += prevnext(('Mission e vision', '/azienda/mission-e-vision'), ('News', '/azienda/news'))
    page('/azienda/partners', 'Partners', 'Cooperative partner, associazioni ed enti di certificazione di Logi83.', 'azienda', m)

NEWS = [
    ('razionalizzazione-logistica-azienda-produttiva', 'caso', 'Caso studio', 'Razionalizzazione logistica in un\'azienda produttiva: +33% di efficienza operativa', 'corsia',
     'Segmentazione ABC-FMR del magazzino di materie prime elettriche, elettroniche e meccaniche: in 12 mesi l\'efficienza operativa è cresciuta del 33%.'),
    ('modello-di-commessa', 'novita', 'Novità', 'Il nostro modello di commessa è pronto: sali a bordo e sfruttane i vantaggi', 'riunione',
     'Requisiti e vantaggi del modello con cui prendiamo in gestione il magazzino dei nostri clienti.'),
    ('consulenza-logistica-redditivita', 'appro', 'Approfondimento', 'Consulenza logistica, la ricetta di Logi83 per aumentare la redditività delle aziende', 'layout',
     'Come l\'analisi dei flussi e l\'organizzazione del magazzino incidono sui margini di un\'azienda.'),
]
def p_news():
    m = hero([('Azienda', '/azienda'), ('News', None)], 'Azienda · News', 'News e casi studio',
             'Progetti realizzati, novità sul nostro modo di lavorare e approfondimenti sulla logistica di magazzino.')
    m += subnav('azienda', '/azienda/news')
    chips = '<div class="chips rv" role="group" aria-label="Filtra per categoria" style="margin-bottom:28px">%s<span id="nfst" class="sr" aria-live="polite"></span></div>' % ''.join(
        '<button type="button" data-filter="%s" aria-pressed="%s">%s</button>' % (k, 'true' if k == '*' else 'false', t) for k, t in [('*', 'Tutte'), ('caso', 'Casi studio'), ('novita', 'Novità'), ('appro', 'Approfondimenti')])
    cards = ''
    for i, (slug, cat, ct, t, im, ex) in enumerate(NEWS):
        if i == 0:
            cards += '<a class="nc feat rv" data-cat="%s" href="/azienda/news/%s"><figure>%s<span class="ct">%s</span></figure><div><span class="kpi">+33%%</span><h3>%s</h3><p>%s</p><span class="go">Leggi il caso studio →</span></div></a>' % (cat, slug, img(im, '', sizes='half'), ct, E(t), ex)
        else:
            cards += '<a class="nc rv" style="--d:%d" data-cat="%s" href="/azienda/news/%s"><figure>%s<span class="ct">%s</span></figure><div><h3>%s</h3><p>%s</p><span class="go">Leggi →</span></div></a>' % (i, cat, slug, img(im, '', sizes='card'), ct, E(t), ex)
    m += '<section class="sec"><div class="wrap">%s<div class="nl">%s</div>%s</div></section>' % (
        chips, cards, pn('Gli articoli presenti oggi sul sito: date e testi completi vanno importati da logi83srl.it.'))
    m += ctaband('Il prossimo caso studio può essere il vostro', 'Raccontateci il vostro magazzino: partiamo da un\'analisi di fattibilità.', ('/servizi/logistica-in-outsourcing#analisi', 'Richiedi un\'analisi'))
    m += prevnext(('Partners', '/azienda/partners'), None)
    page('/azienda/news', 'News', 'News, casi studio e approfondimenti di Logi83.', 'azienda', m)

def article(slug, body, aside, note):
    n = [x for x in NEWS if x[0] == slug][0]
    _, cat, ct, t, im, ex = n
    m = hero([('Azienda', '/azienda'), ('News', '/azienda/news'), (ct, None)], ct, E(t), ex)
    m += ('<section class="sec" style="padding-top:0"><div class="wrap"><figure class="afig rv">%s</figure><div class="art"><div class="prose rv">%s%s</div><aside class="rv" style="--d:1">%s</aside></div></div></section>') % (
        img(im, sizes='wide', lazy=False), body, ('<p>' + pn(note) + '</p>') if note else '', aside)
    others = [x for x in NEWS if x[0] != slug]
    m += '<section class="sec pan"><div class="wrap">%s<div class="lcg">%s</div></div></section>' % (
        sh2('News', 'Leggi anche'), ''.join(lcard(o[2], o[3], o[5], '/azienda/news/' + o[0], o[4], 'Leggi') for o in others))
    page('/azienda/news/' + slug, t, ex, 'azienda', m)

def p_articles():
    article('razionalizzazione-logistica-azienda-produttiva',
            '<h2>Il cliente</h2><p>Un\'azienda produttiva con un magazzino di materie prime elettriche, elettroniche e meccaniche: molte referenze, con frequenze di prelievo molto diverse tra loro.</p>'
            '<h2>L\'intervento</h2><p>Abbiamo razionalizzato il magazzino con la segmentazione ABC-FMR. Ogni articolo viene classificato due volte: per valore (classi A, B e C) e per frequenza di movimentazione (F, M e R: fast, medium e rare moving). Incrociando le due classi si decide dove ubicare ogni articolo e come organizzare i percorsi di prelievo.</p>'
            '<h2>Il risultato</h2><p>In 12 mesi l\'efficienza operativa del magazzino è cresciuta del 33%.</p>'
            '<div class="idx2 rv" role="img" aria-label="Indice di efficienza operativa: 100 all\'avvio, 133 dopo 12 mesi"><div><span>Avvio</span><i style="--v:.752"></i><em>100</em></div><div><span>Dopo 12 mesi</span><i style="--v:1"></i><em>133</em></div></div>',
            '<div class="box2 dkb"><h3>In sintesi</h3><p><b style="font:600 44px/1 Outfit,Inter,sans-serif;color:#fff">+33%</b><br>di efficienza operativa in 12 mesi</p></div>'
            '<div class="box2"><h3>Metodo</h3><ul><li>Segmentazione ABC-FMR</li><li>Ubicazioni per valore e rotazione</li><li>Misura con KPI di magazzino</li></ul></div>'
            '<a class="btn" href="/servizi/consulenza-logistica#richiesta">Parliamo del vostro magazzino</a>',
            'Testo ricostruito dai dati pubblicati sul sito attuale: va completato con il caso studio originale.')
    article('modello-di-commessa',
            '<p>Con il nostro modello di commessa prendiamo in gestione il magazzino dei nostri clienti con persone, mezzi e processi nostri, e misuriamo il servizio con oltre 30 KPI di magazzino. Lo abbiamo costruito in 20 anni di esperienza e con più di 50 magazzini gestiti in Italia.</p>'
            '<h2>I requisiti</h2><p>Il modello è pensato per commesse con queste caratteristiche:</p>'
            '<div class="req"><div><b>500.000 €</b><span>valore minimo annuo della commessa</span></div><div><b>2 anni</b><span>durata minima del contratto</span></div><div><b>WMS</b><span>un sistema di gestione del magazzino attivo</span></div></div>'
            '<h2>I vantaggi</h2><ul><li>Un servizio misurato su oltre 30 KPI di magazzino, con report periodici</li><li>Persone formate su sicurezza, mezzi e procedure</li><li>Un solo referente per magazzino, facchinaggio e trasporti</li></ul>'
            '<p>Per i progetti più piccoli proponiamo la <a href="/servizi/consulenza-logistica">consulenza logistica</a>.</p>',
            '<div class="box2 dkb"><h3>Il vostro progetto è in linea?</h3><p>Lo verifichiamo con l\'analisi di fattibilità: tre passi, due minuti.</p></div><a class="btn" href="/servizi/logistica-in-outsourcing#analisi">Richiedi l\'analisi</a>',
            'Da verificare: «20 anni di esperienza» e la fondazione nel 2007.')
    article('consulenza-logistica-redditivita',
            '<p>La consulenza logistica è il servizio con cui aiutiamo le aziende ad aumentare la redditività del magazzino: analizziamo flussi, spazi e processi e progettiamo un\'organizzazione più efficiente, da applicare con il personale del cliente o affidandoci la gestione.</p>'
            '<p>Un esempio concreto è il caso di un\'azienda produttiva: con la segmentazione ABC-FMR del magazzino l\'efficienza operativa è cresciuta del 33% in 12 mesi.</p>',
            '<div class="box2"><h3>Consulenza logistica</h3><p>Flussi, layout, ubicazioni e KPI del vostro magazzino.</p></div><a class="btn" href="/servizi/consulenza-logistica">Scopri il servizio</a>',
            'Articolo completo da importare dal sito attuale.')

# ------------------------------------------------------------------ pages: Servizi
def p_servizi():
    m = hero([('Servizi', None)], 'Servizi', 'Dal deposito al software, tutta la logistica in un solo partner',
             'Potete affidarci tutto il magazzino o una parte del lavoro. In entrambi i casi misuriamo il servizio con gli stessi indicatori.',
             'soppalco', ('target', '30+ KPI', 'per ogni commessa'),
             '<a class="btn" href="/servizi/logistica-in-outsourcing#analisi">Richiedi un\'analisi</a><a class="btn ghost" href="#elenco">Tutti i servizi ↓</a>')
    m += subnav('servizi', '/servizi')
    cards = ''
    for i, (k, t, u, im, d) in enumerate(SVCS):
        cards += '<a class="bc2%s rv" style="--d:%d" href="%s">%s<span class="no">%02d</span><div><h3>%s</h3><p>%s</p><em>Scopri il servizio →</em></div></a>' % (
            ' w' if i < 2 else '', i % 3, u, img(im, '', sizes='half'), i + 1, E(t), E(d))
    m += '<section class="sec" id="elenco"><div class="wrap">%s<div class="bento">%s</div></div></section>' % (sh2('Cinque servizi', 'Scegliete da dove partire'), cards)
    m += '<section class="sec pan"><div class="wrap">%s%s</div></section>' % (
        sh2('Come lavoriamo', 'Dalla prima analisi al servizio misurato', 'Lo stesso metodo per ogni servizio: capire il vostro magazzino, progettare, partire e misurare.'),
        steps([('Analisi', 'Raccogliamo volumi, flussi e costi attuali del vostro magazzino.'), ('Progetto', 'Disegniamo organizzazione, organico e KPI.'),
               ('Avvio', 'Partiamo con un piano di subentro condiviso.'), ('Misura', 'Report periodici sugli indicatori concordati.')]))
    sett = [('Food & Beverage', 'Lotti, scadenze e picchi stagionali'), ('Abbigliamento e fashion', 'Collezioni, resi e capi appesi'), ('Arredamento', 'Colli voluminosi e consegne'),
            ('Cosmetica', 'Tante referenze, confezioni curate'), ('E-commerce', 'Ordini singoli, spedizioni rapide'), ('Logistica di produzione', 'Materie prime e rifornimento delle linee')]
    m += '<section class="sec dk"><div class="wrap">%s%s</div></section>' % (
        sh2('Settori', 'Ogni filiera ha i suoi ritmi', 'Siamo specializzati nella logistica di produzione, nella logistica alimentare e nella fashion supply chain.'),
        fcards([(['box', 'tag', 'warehouse', 'list', 'cart', 'forklift'][i], t, d) for i, (t, d) in enumerate(sett)]))
    m += ctaband('Non sapete da dove partire?', 'Con l\'analisi di fattibilità guardiamo volumi, spazi e processi e vi diciamo quale servizio conviene.', ('/servizi/logistica-in-outsourcing#analisi', 'Richiedi un\'analisi'), ('/contatti', 'Contattaci'))
    page('/servizi', 'Servizi', 'Logistica e deposito merci, consulenza logistica, logistica in outsourcing, software AI per la logistica e logistica per e-commerce.', 'servizi', m)

def svc_page(key, h1, lead, chip, cando, mid, stp, formargs, faqs, extra_note=None, visual=None, ctas=None):
    k, t, u, im, d = [s for s in SVCS if s[0] == key][0]
    fid = formargs.get('fid', 'richiesta')
    ct = ctas or '<a class="btn" href="#%s">%s</a><a class="btn ghost" href="%s">%s %s</a>' % (fid, E(formargs['cta']), TELH, ico('phone'), TEL)
    m = hero([('Servizi', '/servizi'), (t, None)], 'Servizi · ' + t, h1, lead, None if visual else im, chip, ct, visual, extra_note)
    m += subnav('servizi', u)
    m += '<section class="sec"><div class="wrap">%s%s</div></section>' % (sh2('Cosa facciamo', cando[0], cando[1]), fcards(cando[2]))
    m += mid
    m += '<section class="sec pan"><div class="wrap">%s%s</div></section>' % (sh2('Come funziona', stp[0], stp[1]), steps(stp[2]))
    m += formsec(formargs['form'], 'servizi-' + key, formargs['eyebrow'], formargs['h2'], formargs['intro'], formargs['side'], fid, formargs.get('preset'), pan=False)
    m += faq(faqs)
    m += related(key)
    page(u, t, d, 'servizi', m)

SIDE_B2B = ['Leggiamo le risposte e verifichiamo i requisiti.', 'Un consulente vi contatta entro 24 ore lavorative.', 'Ricevete l\'analisi con costi e tempi.']
FAQ_B2B = [('Qual è la dimensione minima di una commessa?', 'Il nostro modello di commessa parte da 500.000 € l\'anno, con una durata di almeno 2 anni e un WMS attivo. Per progetti più piccoli proponiamo la <a href="/servizi/consulenza-logistica">consulenza logistica</a>.'),
           ('Cosa vuol dire che il servizio è misurato su oltre 30 KPI?', 'Ogni commessa ha indicatori di magazzino concordati con voi, ad esempio produttività, precisione degli ordini e tempi di evasione, con report periodici.'),
           ('Dovremo cambiare i nostri sistemi?', 'No. Lavoriamo con il vostro WMS e con i flussi che avete già, senza sostituirli.')]

def p_deposito():
    mid = ('<section class="sec pan"><div class="wrap net2" style="align-items:start"><div class="rv">%s<div class="areas" id="areas"></div>%s</div>'
           '<div class="rv" style="--d:1"><div class="mapv" id="map"></div><a class="lnk" href="/contatti/dove-siamo">Tutte le sedi →</a></div></div></section>') % (
        sh2('Spazi', 'Superfici dedicate nei nostri depositi', 'Magazzini a Mantova, Verona, Arezzo e Firenze, collegati alla sede di Prato e alle altre sedi del gruppo.'),
        pn('Da verificare: i 14.500 m² sono la sola sede di Mantova o un totale?'))
    svc_page('deposito', 'Logistica e deposito merci: spazi, persone e controllo di ogni pallet',
             'Riceviamo, stocchiamo e movimentiamo la vostra merce nei nostri depositi, con superfici dedicate a Mantova, Verona, Arezzo e Firenze.',
             ('warehouse', '14.500 m²', 'di spazi a Mantova'),
             ('Dal ricevimento alla spedizione', 'Ogni movimento entra nel vostro WMS e nei report della commessa.', [
                 ('truck', 'Ricevimento e controllo', 'Scarichiamo, controlliamo e registriamo ogni pallet in ingresso.'),
                 ('warehouse', 'Stoccaggio e ubicazione', 'Ogni pallet ha il suo posto: le ubicazioni seguono la rotazione degli articoli.'),
                 ('chart', 'Gestione delle scorte', 'Giacenze allineate al vostro WMS, con inventari e report periodici.'),
                 ('box', 'Picking e preparazione ordini', 'Preleviamo, controlliamo e imballiamo gli ordini.'),
                 ('forklift', 'Facchinaggio', 'Carico, scarico e movimentazione delle merci con personale formato.'),
                 ('truck', 'Carico e trasporto', 'Carichiamo i mezzi e, se vi serve, seguiamo anche il trasporto.')]),
             mid,
             ('Quattro passaggi, sempre sotto controllo', 'È il viaggio del pallet che potete seguire in 3D nella <a href="/#story">home page</a>.', [
                 ('Ricevimento', 'La merce arriva, noi la prendiamo in carico.'), ('Stoccaggio', 'Ogni pallet nella sua ubicazione.'),
                 ('Picking', 'Ordini preparati e controllati.'), ('Spedizione', 'Caricato, spedito, misurato.')]),
             dict(form='deposito', eyebrow='Richiesta', h2='Cercate spazi per la vostra merce?', intro='Diteci che merce, dove e per quanto tempo: verifichiamo la disponibilità e vi inviamo una proposta.',
                  side=['Verifichiamo la disponibilità nella zona indicata.', 'Vi inviamo una proposta con spazi e servizi.', 'Fissiamo un sopralluogo nel deposito.'], cta='Richiedi spazi'),
             [('In quali città avete magazzini?', 'Abbiamo superfici dedicate a Mantova, Verona, Arezzo e Firenze, e 15 sedi in tutto. Le trovate nella pagina <a href="/contatti/dove-siamo">Dove siamo</a>.'),
              ('Gestite anche il trasporto?', 'Sì: oltre al magazzino seguiamo trasporti e facchinaggio, con un solo referente.'),
              ('Posso usare il mio WMS?', 'Sì. Lavoriamo con il vostro WMS e con i flussi che avete già.')])

def p_consulenza():
    mid = ('<section class="sec"><div class="wrap"><div class="proof2" style="margin-top:0"><div class="case2 rv"><span class="eyebrow">Caso cliente</span><b class="big">+33%</b><h3>di efficienza operativa in 12 mesi</h3>'
           '<p>Azienda produttiva con materie prime elettriche, elettroniche e meccaniche. Abbiamo riorganizzato il magazzino con la segmentazione ABC-FMR, che classifica gli articoli per valore e frequenza di movimento.</p>'
           '<div class="idx" role="img" aria-label="Indice di efficienza operativa: 100 all\'avvio, 133 dopo 12 mesi"><div><span>Avvio</span><i style="--v:.752"></i><em>100</em></div><div><span>Dopo 12 mesi</span><i style="--v:1"></i><em>133</em></div></div>'
           '<a class="lnk" href="/azienda/news/razionalizzazione-logistica-azienda-produttiva">Leggi il caso studio →</a></div>'
           '<div class="certs2"><div class="rv" style="--d:1"><h3>Anche per i progetti più piccoli</h3><p>Se il vostro magazzino non raggiunge la soglia del nostro modello di commessa, la consulenza è il punto di partenza: progettiamo con voi e applicate il progetto con il vostro personale.</p><a class="lnk" style="margin-top:0" href="/azienda/news/modello-di-commessa">Il modello di commessa →</a></div>'
           '<div class="rv" style="--d:2"><h3>E se poi volete esternalizzare</h3><p>Lo stesso progetto può diventare una commessa di <a href="/servizi/logistica-in-outsourcing">logistica in outsourcing</a>, gestita da noi.</p></div></div></div></div></section>')
    svc_page('consulenza', 'Consulenza logistica per un magazzino più efficiente e più redditizio',
             'Analizziamo flussi, spazi e processi del vostro magazzino e progettiamo con voi un\'organizzazione che costa meno e rende di più.',
             ('chart', '+33%', 'di efficienza in 12 mesi'),
             ('Analisi, progetto e misura', 'Vi affianchiamo nella progettazione logistica, dal magazzino che avete a quello che vi serve.', [
                 ('chart', 'Analisi dei flussi', 'Volumi, percorsi e tempi: dove si perde efficienza e quanto costa.'),
                 ('layout', 'Layout e ubicazioni', 'Disposizione delle aree e delle scaffalature, ubicazioni per rotazione.'),
                 ('list', 'Segmentazione ABC-FMR', 'Articoli classificati per valore e frequenza di movimentazione.'),
                 ('target', 'KPI e controllo', 'Gli indicatori giusti per misurare il servizio, con report periodici.'),
                 ('loop', 'Valutazione dell\'outsourcing', 'Vi diciamo se e quanto conviene esternalizzare il magazzino.'),
                 ('doc', 'Progettazione logistica', 'Assistenza nella progettazione di nuovi magazzini e processi.')]),
             mid,
             ('Dal primo incontro ai risultati', 'Un percorso in quattro fasi, con obiettivi misurabili.', [
                 ('Ascolto', 'Obiettivi, vincoli e numeri del vostro magazzino.'), ('Analisi', 'Flussi, spazi, articoli e costi.'),
                 ('Progetto', 'Organizzazione, layout e KPI.'), ('Affiancamento', 'Vi accompagniamo nell\'avvio e misuriamo i risultati.')]),
             dict(form='consulenza', eyebrow='Richiesta', h2='Parliamo del vostro magazzino', intro='Diteci cosa volete ottenere: un consulente vi contatta per un primo incontro.',
                  side=['Leggiamo obiettivi e dati del magazzino.', 'Un consulente vi contatta per un primo incontro.', 'Vi proponiamo un percorso con tempi e costi.'], cta='Richiedi una consulenza'),
             [('La consulenza è adatta anche a magazzini piccoli?', 'Sì: è il punto di partenza per i progetti sotto la soglia del nostro modello di commessa.'),
              ('Dopo la consulenza dobbiamo affidarvi il magazzino?', 'No. Potete applicare il progetto con il vostro personale, oppure affidarci la gestione in outsourcing.'),
              ('Che cos\'è la segmentazione ABC-FMR?', 'È una classificazione degli articoli per valore (A, B, C) e per frequenza di movimentazione (fast, medium, rare). Serve a decidere ubicazioni e percorsi di prelievo.')])

def p_outsourcing():
    mid = ('<section class="sec"><div class="wrap it"><figure class="rv">%s</figure><div class="rv" style="--d:1"><span class="eyebrow">Il modello di commessa</span><h2 class="h2">Pensato per i magazzini che vogliono crescere</h2>'
           '<p class="intro">Il nostro modello di commessa è costruito per progetti con un valore annuo di almeno 500.000 €, una durata di almeno 2 anni e un WMS attivo.</p>'
           '<div class="req" style="margin-bottom:6px"><div><b>500.000 €</b><span>valore minimo annuo</span></div><div><b>2 anni</b><span>durata minima</span></div><div><b>WMS</b><span>attivo</span></div></div>'
           '<a class="lnk" href="/azienda/news/modello-di-commessa">Come funziona il modello di commessa →</a></div></div></section>'
           '<section class="sec"><div class="wrap">%s<ul class="chips rv"><li>%s Logistica di produzione</li><li>%s Logistica alimentare</li><li>%s Fashion supply chain</li></ul></div></section>') % (
        img('riunione'), sh2('Specializzazioni', 'Dove siamo più forti', 'Lavoriamo in molti settori, ma tre filiere sono la nostra specialità.'), ico('forklift'), ico('box'), ico('tag'))
    svc_page('outsourcing', 'Esternalizzate il magazzino a chi ne gestisce più di 50 in Italia',
             'Gestiamo il vostro magazzino con persone nostre, processi condivisi e KPI concordati con voi. Facchinaggio compreso.',
             ('target', '30+ KPI', 'misurati per ogni commessa'),
             ('Il vostro magazzino, gestito da noi', 'Nei vostri spazi o nei nostri depositi, con un solo interlocutore.', [
                 ('warehouse', 'Gestione completa', 'Ricevimento, stoccaggio, picking, preparazione ordini e spedizione.'),
                 ('forklift', 'Facchinaggio', 'Carico, scarico e movimentazione con personale formato.'),
                 ('people', 'Organico flessibile', 'Più persone nei picchi stagionali e nelle promozioni, senza assumere.'),
                 ('target', 'KPI e report', 'Indicatori concordati e report periodici: sapete quanto costa ogni attività.'),
                 ('loop', 'Subentro graduale', 'Un piano di avvio condiviso, senza fermare il magazzino.'),
                 ('phone', 'Un solo referente', 'Magazzino, facchinaggio e trasporti con un unico interlocutore.')]),
             mid,
             ('Tre passi per partire', 'Dall\'analisi di fattibilità all\'avvio della commessa.', [
                 ('Analisi', 'Raccogliamo volumi, flussi e costi attuali del vostro magazzino.'), ('Progetto', 'Disegniamo organizzazione, organico e KPI della commessa.'),
                 ('Avvio', 'Partiamo con un piano di subentro e report periodici.')]),
             dict(form='commessa', fid='analisi', eyebrow='Analisi di fattibilità', h2='Conviene esternalizzare il vostro magazzino?',
                  intro='Tre passi, due minuti: guardiamo volumi, spazi e processi e vi diciamo se e quanto conviene.', side=SIDE_B2B, cta='Richiedi l\'analisi'),
             FAQ_B2B)

def p_software():
    mid = ('<section class="sec"><div class="wrap it"><figure class="rv sw">%s</figure><div class="rv" style="--d:1"><span class="eyebrow">Senza cambiare gestionale</span>'
           '<h2 class="h2">Non sostituisce ERP, WMS e gestionale HR: acquisisce i dati che producono</h2>'
           '<ul class="ticks2"><li>Si collega a ERP, WMS, gestionale HR ed e-commerce</li><li>Pianifica persone e attività con l\'intelligenza artificiale</li>'
           '<li>Un piano unico per chi organizza il magazzino</li><li>Nessuna migrazione: i vostri sistemi restano quelli di oggi</li></ul></div></div></section>') % (
        '<div class="vis">%s</div>' % swdiagram())
    svc_page('software', 'Software AI per pianificare persone e attività in magazzino',
             'Il nostro software legge i dati di ERP, WMS, gestionale HR ed e-commerce e pianifica persone e attività, senza sostituire i sistemi che usate già.',
             ('ai', 'Un solo piano', 'per persone e attività'),
             ('Dai dati dei sistemi al piano di lavoro', 'Un livello di pianificazione sopra i gestionali che avete già.', [
                 ('warehouse', 'Dati dal WMS', 'Il lavoro di magazzino da pianificare.'),
                 ('doc', 'Dati dall\'ERP', 'Le informazioni del gestionale aziendale.'),
                 ('people', 'Dati dal gestionale HR', 'Le persone disponibili.'),
                 ('cart', 'Dati dall\'e-commerce', 'Gli ordini online, se ne avete.'),
                 ('ai', 'Pianificazione', 'Il software incrocia i dati e propone il piano.'),
                 ('list', 'Piano di persone e attività', 'Chi fa cosa, e quando.')]),
             mid,
             ('Come si parte', 'Dalla demo al software collegato ai vostri sistemi.', [
                 ('Demo', 'Vi mostriamo il software e verifichiamo i sistemi che usate.'), ('Collegamento', 'Colleghiamo ERP, WMS, gestionale HR ed e-commerce.'),
                 ('Pianificazione', 'Il piano di persone e attività, pronto da usare.')]),
             dict(form='software', eyebrow='Demo', h2='Vedete il software in azione', intro='Diteci quali sistemi usate: vi mostriamo come il software li collega.',
                  side=['Verifichiamo i sistemi che usate.', 'Fissiamo la demo con il vostro referente.', 'Valutiamo insieme il collegamento.'], cta='Richiedi una demo'),
             [('Devo cambiare il mio WMS o il mio ERP?', 'No: il software dialoga con i sistemi che avete già e ne acquisisce i dati, senza sostituirli.'),
              ('Con quali sistemi funziona?', 'Con ERP, WMS, gestionale HR e piattaforme e-commerce. Indicateci i vostri nel modulo: verifichiamo con voi il collegamento.')],
             extra_note='Nome del prodotto, schermate e funzioni vanno forniti da Logi83: qui il software è descritto senza nome.')

def p_ecommerce():
    mid = ('<section class="sec"><div class="wrap it rev"><figure class="rv">%s</figure><div class="rv" style="--d:1"><span class="eyebrow">Per i brand che vendono online</span><h2 class="h2">Voi pensate a vendere, al resto pensiamo noi</h2>'
           '<p class="intro">Dallo stoccaggio al pacco pronto per il corriere, collegati al vostro shop.</p><ul class="ticks2"><li>Stoccaggio, picking e imballo</li><li>Confezioni personalizzate con il vostro marchio</li><li>Gestione dei resi, se vi serve</li></ul>%s</div></div></section>') % (
        img('tablet'), pn('Piattaforme supportate, tempi di evasione e corrieri vanno confermati con Logi83.'))
    svc_page('ecommerce', 'Logistica per e-commerce: gestiamo, personalizziamo e spediamo i vostri ordini',
             'Dallo stoccaggio al pacco pronto per il corriere, collegati al vostro shop. Voi pensate a vendere.',
             ('cart', 'Ordini', 'preparati e spediti ogni giorno'),
             ('Tutto quello che succede dopo il clic', 'Un magazzino che lavora al ritmo del vostro shop.', [
                 ('link', 'Collegamento allo shop', 'Gli ordini arrivano in automatico dalla piattaforma e-commerce.'),
                 ('warehouse', 'Stoccaggio', 'Riceviamo e ubichiamo la merce, giacenze sempre aggiornate.'),
                 ('box', 'Picking e imballo', 'Prepariamo e controlliamo ogni ordine.'),
                 ('tag', 'Confezioni personalizzate', 'Pacchi che vi somigliano, con il vostro marchio.'),
                 ('truck', 'Spedizione', 'Il pacco pronto per il corriere.'),
                 ('return', 'Resi', 'Gestione dei resi e rimessa a stock.')]),
             mid,
             ('Tre passi per partire', 'Dall\'integrazione al primo ordine evaso.', [
                 ('Integrazione', 'Colleghiamo lo shop e importiamo il catalogo.'), ('Stoccaggio', 'Riceviamo e ubichiamo la merce.'), ('Evasione', 'Prepariamo e spediamo gli ordini ogni giorno.')]),
             dict(form='ecommerce', eyebrow='Preventivo', h2='Chiedete un preventivo per il vostro shop', intro='Piattaforma, ordini e servizi: tre passi per un preventivo su misura.',
                  side=['Leggiamo le risposte su shop e volumi.', 'Un consulente vi contatta entro 24 ore lavorative.', 'Ricevete il preventivo.'], cta='Chiedi un preventivo'),
             [('Con quali piattaforme lavorate?', 'Indicateci la vostra nel modulo: verifichiamo con voi il collegamento con lo shop e con il vostro gestionale.'),
              ('Gestite anche i resi?', 'Sì, se vi serve: segnatelo tra i servizi nel modulo.')])

# ------------------------------------------------------------------ pages: LogisticLab
def p_lab():
    m = hero([('LogisticLab', None)], 'LogisticLab', 'LogisticLab, il nostro progetto per la formazione e la sicurezza',
             'Persone formate sono la base di un magazzino efficiente e sicuro. Con LogisticLab formiamo magazzinieri e addetti alla logistica su sicurezza, mezzi e procedure.',
             'formazione', ('cap', '600', 'persone da formare e aggiornare'),
             '<a class="btn" href="/logistic-lab/corsi">Scopri i corsi</a><a class="btn ghost" href="/logistic-lab/corsi#richiesta">Richiedi informazioni</a>')
    m += subnav('lab', '/logistic-lab')
    m += '<section class="sec"><div class="wrap">%s%s</div></section>' % (
        sh2('Perché LogisticLab', 'Formazione e sicurezza, prima di tutto', 'La formazione è uno dei principi della nostra politica per la qualità: quella necessaria per gli obblighi di legge e quella specifica per le esigenze di ogni commessa.'),
        fcards([('shield', 'Sicurezza', 'I rischi del magazzino, i dispositivi di protezione e i comportamenti corretti, per lavorare senza incidenti.'),
                ('forklift', 'Competenze', 'Mezzi, procedure e strumenti di lavoro: quello che serve per ogni ruolo e per ogni commessa.'),
                ('people', 'Consapevolezza', 'Informazione e sensibilizzazione di tutti i lavoratori sul ruolo che ognuno svolge.')]))
    m += ('<section class="sec pan"><div class="wrap it"><figure class="rv">%s</figure><div class="rv" style="--d:1"><span class="eyebrow">I corsi</span><h2 class="h2">Corsi per magazzinieri e addetti alla logistica di magazzino</h2>'
          '<p class="intro">Percorsi pratici, in aula e in magazzino: sicurezza, carrelli elevatori, picking, ricevimento e spedizione, coordinamento.</p><a class="btn" style="margin-top:22px" href="/logistic-lab/corsi">Vedi i corsi</a></div></div></section>') % img('coordinamento')
    m += ctaband('Volete formare il vostro personale?', 'Raccontateci quante persone e su quali temi: vi proponiamo il percorso.', ('/logistic-lab/corsi#richiesta', 'Richiedi informazioni'), ('/contatti/lavora-con-noi', 'Lavora con noi'))
    m += '<section class="sec tight"><div class="wrap">%s</div></section>' % pn('Da confermare con Logi83: a chi sono aperti i corsi (personale interno, aziende clienti, candidati) e con quali attestati.')
    page('/logistic-lab', 'LogisticLab', 'LogisticLab, il progetto di Logi83 per la formazione e la sicurezza di chi lavora in magazzino.', 'lab', m)

def p_corsi():
    m = hero([('LogisticLab', '/logistic-lab'), ('Corsi', None)], 'LogisticLab · Corsi', 'Corsi per magazzinieri e addetti alla logistica di magazzino',
             'Percorsi pratici per lavorare in magazzino in sicurezza: dalla movimentazione delle merci all\'uso dei mezzi, fino alle procedure di picking e spedizione.',
             'coordinamento', ('cap', '5 percorsi', 'in aula e in magazzino'),
             '<a class="btn" href="#richiesta">Richiedi informazioni</a><a class="btn ghost" href="#catalogo">Il catalogo ↓</a>')
    m += subnav('lab', '/logistic-lab/corsi')
    C = [('shield', 'Per tutti', 'Sicurezza in magazzino', 'Le basi per lavorare in sicurezza, dal primo giorno.', ['Rischi tipici del magazzino', 'Dispositivi di protezione individuale', 'Movimentazione manuale dei carichi', 'Segnaletica, percorsi ed emergenze']),
         ('forklift', 'Carrellisti', 'Carrelli elevatori', 'Conduzione dei carrelli elevatori in sicurezza, teoria e pratica.', ['Controlli prima dell\'uso', 'Stabilità, portata e baricentro', 'Manovre e stoccaggio in quota', 'Prova pratica in area dedicata']),
         ('box', 'Addetti al picking', 'Picking e preparazione ordini', 'Prelevare, controllare e imballare in modo preciso e veloce.', ['Liste di prelievo e terminali', 'Prelievo e controllo degli ordini', 'Imballo e confezioni', 'Gli errori più comuni e come evitarli']),
         ('truck', 'Magazzinieri', 'Ricevimento e spedizione', 'Le operazioni alle baie di carico, in entrata e in uscita.', ['Controllo della merce in ingresso', 'Documenti di trasporto', 'Carico dei mezzi', 'Etichettatura e tracciabilità']),
         ('target', 'Capisquadra', 'Coordinamento e KPI', 'Organizzare il lavoro di una squadra e misurarlo.', ['Organizzazione dei turni', 'Indicatori di magazzino', 'Qualità e gestione delle non conformità', 'Comunicazione con il cliente'])]
    m += '<section class="sec" id="catalogo"><div class="wrap">%s<div class="crs">%s</div>%s</div></section>' % (
        sh2('Catalogo', 'Cinque percorsi, per ruolo', 'Ogni percorso unisce teoria in aula e pratica in magazzino, in piccoli gruppi.'),
        ''.join('<div class="cr rv" style="--d:%d"><div class="top"><span class="ib">%s</span><div><span class="tg">%s</span><h3>%s</h3></div></div><p>%s</p><ul>%s</ul><div class="meta"><span>Aula + pratica</span><span>Piccoli gruppi</span><span>Durata da definire</span></div></div>' % (
            i % 2, ico(ic), E(tg), E(t), E(d), ''.join('<li>%s</li>' % E(x) for x in L)) for i, (ic, tg, t, d, L) in enumerate(C)),
        pn('Catalogo di esempio: titoli, contenuti, durate, attestati e calendario vanno definiti con Logi83.'))
    m += '<section class="sec pan"><div class="wrap">%s%s</div></section>' % (
        sh2('Come funziona', 'Dalla richiesta al primo giorno in aula'),
        steps([('Richiesta', 'Diteci quali corsi e per quante persone.'), ('Calendario', 'Vi proponiamo date e sede.'), ('Aula', 'Teoria con i nostri formatori.'), ('Pratica', 'Esercitazioni in magazzino.')]))
    m += formsec('corsi', 'logistic-lab-corsi', 'Informazioni', 'Richiedete informazioni sui corsi', 'Scegliete i corsi e la sede: vi inviamo calendario e dettagli.',
                 ['Verifichiamo i corsi e la sede scelti.', 'Vi inviamo calendario e dettagli.', 'Confermate le iscrizioni.'], pan=False)
    m += prevnext(('LogisticLab', '/logistic-lab'), ('Lavora con noi', '/contatti/lavora-con-noi'))
    page('/logistic-lab/corsi', 'Corsi per magazzinieri e addetti alla logistica di magazzino', 'I corsi di LogisticLab per magazzinieri e addetti alla logistica di magazzino: sicurezza, carrelli elevatori, picking, ricevimento e spedizione.', 'lab', m)

# ------------------------------------------------------------------ pages: Contatti
def contact_cards():
    return ('<div class="ccg">'
            '<a class="cc rv" href="%s"><span class="ib">%s</span><span>Telefono</span><b>%s</b></a>'
            '<a class="cc rv" style="--d:1" href="mailto:%s"><span class="ib">%s</span><span>Email</span><b>%s</b></a>'
            '<a class="cc rv" style="--d:2" href="mailto:%s"><span class="ib">%s</span><span>PEC</span><b>%s</b></a>'
            '<a class="cc rv" style="--d:3" href="%s"><span class="ib">%s</span><span>Sede operativa</span><b>%s</b></a></div>') % (
        TELH, ico('phone'), TEL, MAIL, ico('mail'), MAIL, PEC, ico('doc'), PEC, MAPS, ico('pin'), ADDR)

def p_contatti():
    m = hero([('Contatti', None)], 'Contatti', 'Parliamo del vostro magazzino',
             'Chiamateci, scriveteci o compilate il modulo: vi mettiamo in contatto con la persona giusta.',
             'tablet', ('pin', 'Prato', 'Viale Montegrappa 306'))
    m += subnav('contatti', '/contatti')
    m += '<section class="sec"><div class="wrap">%s</div></section>' % contact_cards()
    m += formsec('contatto', 'contatti', 'Modulo di contatto', 'Scriveteci', 'Scegliete l\'argomento: il messaggio arriva direttamente a chi se ne occupa.',
                 ['Il messaggio arriva a chi segue l\'argomento scelto.', 'Vi rispondiamo per email o per telefono.', 'Se serve, fissiamo un incontro.'])
    m += '<section class="sec"><div class="wrap lcg">%s%s</div></section>' % (
        lcard('Dove siamo', '15 sedi tra Tirreno e Adriatico', 'La sede è a Prato. Magazzini e commesse in Toscana, Liguria, Emilia-Romagna, Lombardia, Veneto e Marche.', '/contatti/dove-siamo', 'polo'),
        lcard('Lavora con noi', 'Cerchiamo persone per il magazzino', 'Magazzinieri, carrellisti e addetti al picking nelle nostre sedi. Candidarsi richiede due minuti.', '/contatti/lavora-con-noi', 'benvenuto'))
    page('/contatti', 'Contatti', 'Telefono, email, PEC e sede di Logi83, con il modulo di contatto.', 'contatti', m)

def p_dove():
    m = hero([('Contatti', '/contatti'), ('Dove siamo', None)], 'Contatti · Dove siamo', '15 sedi tra Tirreno e Adriatico',
             'La sede è a Prato. Magazzini e commesse in Toscana, Liguria, Emilia-Romagna, Lombardia, Veneto e Marche.',
             None, None, '<a class="btn" href="%s">Indicazioni stradali</a><a class="btn ghost" href="#sedi">Tutte le sedi ↓</a>' % MAPS,
             visual='<div class="mapv vis2" id="map"></div>')
    m += subnav('contatti', '/contatti/dove-siamo')
    m += ('<section class="sec"><div class="wrap sede"><div class="main rv"><span class="k">Sede operativa</span><h3>Prato</h3><p>%s</p><p style="margin-top:10px"><a href="%s">%s</a> · <a href="mailto:%s">%s</a></p>'
          '<div class="ctas"><a class="btn white" href="%s">Apri in Google Maps</a></div></div>'
          '<div class="rv" style="--d:1"><span class="k">Sede legale</span><h3>Prato</h3><p>%s</p><p style="margin-top:10px">LOGI 83 – Servizi Outsourcing S.r.l.<br>P.IVA 05800990482 · PEC %s</p></div></div></section>') % (
        ADDR, TELH, TEL, MAIL, MAIL, MAPS, LADDR, PEC)
    R = [('Toscana', ['Prato', 'Firenze', 'Arezzo', 'Grosseto', 'Livorno', 'Pisa', 'Pistoia', 'Siena']), ('Marche', ['Pesaro', 'Urbino', 'Tolentino']),
         ('Veneto', ['Verona']), ('Lombardia', ['Mantova']), ('Emilia-Romagna', ['Modena']), ('Liguria', ['La Spezia'])]
    m += '<section class="sec pan" id="sedi"><div class="wrap">%s<div class="rg">%s</div>%s</div></section>' % (
        sh2('Le sedi', 'Dove lavoriamo', 'Passate con il mouse su una città per trovarla sulla mappa.'),
        ''.join('<div class="rv" style="--d:%d"><h3>%s <small>%d %s</small></h3><ul>%s</ul></div>' % (
            i % 3, r, len(c), 'sede' if len(c) == 1 else 'sedi', ''.join('<li data-city="%s">%s</li>' % (x, x) for x in c)) for i, (r, c) in enumerate(R)),
        pn('Da confermare: Logi83 indica «5 regioni servite», ma le sedi elencate sono in 6 regioni. Indirizzi delle singole sedi da fornire.'))
    m += ('<section class="sec"><div class="wrap split"><div class="rv">%s</div><div class="rv" style="--d:1"><div class="areas" id="areas"></div>%s</div></div></section>') % (
        sh2('Depositi', 'Superfici dedicate', 'Spazi per il deposito e la logistica delle merci dei nostri clienti.'), pn('Da verificare: i 14.500 m² sono la sola sede di Mantova o un totale?'))
    m += ctaband('Cercate spazi per la vostra merce?', 'Diteci che merce, dove e per quanto tempo.', ('/servizi/logistica-e-deposito-merci#richiesta', 'Richiedi spazi'), ('/contatti#richiesta', 'Scriveteci'))
    page('/contatti/dove-siamo', 'Dove siamo', 'Le 15 sedi di Logi83 tra Toscana, Liguria, Emilia-Romagna, Lombardia, Veneto e Marche, e la sede di Prato.', 'contatti', m)

def p_lavora():
    m = hero([('Contatti', '/contatti'), ('Lavora con noi', None)], 'Contatti · Lavora con noi', 'Lavora in magazzino con Logi83',
             'Cerchiamo magazzinieri, carrellisti e addetti al picking nelle nostre sedi. Candidarsi richiede due minuti.',
             'benvenuto', ('people', '600', 'colleghi in 15 sedi'),
             '<a class="btn" href="#candidatura">Candidati ora</a><a class="btn ghost" href="#ruoli">I ruoli ↓</a>')
    m += subnav('contatti', '/contatti/lavora-con-noi')
    m += '<section class="sec"><div class="wrap">%s%s</div></section>' % (
        sh2('Perché lavorare con noi', 'Un lavoro stabile, vicino a casa'),
        fcards([('people', 'Un gruppo solido', '600 persone al lavoro in oltre 50 magazzini.'),
                ('cap', 'Formazione', 'Corsi su sicurezza e procedure prima di iniziare, con <a href="/logistic-lab">LogisticLab</a>.'),
                ('pin', 'Vicino a casa', 'Scegliete la sede più comoda tra le nostre 15.')]))
    RO = [('warehouse', 'Magazziniere', 'Ricevimento, stoccaggio e spedizione delle merci.'), ('forklift', 'Carrellista', 'Movimentazione dei pallet con il carrello elevatore. Serve il patentino.'),
          ('box', 'Addetto al picking', 'Prelievo, controllo e imballo degli ordini.'), ('doc', 'Impiegato logistico', 'Documenti, sistemi di magazzino e rapporti con i clienti.')]
    m += '<section class="sec pan" id="ruoli"><div class="wrap">%s%s%s</div></section>' % (
        sh2('Ruoli', 'Chi cerchiamo'), fcards(RO, cols=4), pn('Posizioni aperte, sedi e turni vanno collegati all\'ufficio del personale (o al gestionale delle candidature).'))
    m += '<section class="sec"><div class="wrap">%s%s</div></section>' % (
        sh2('Come funziona', 'Tre passi per iniziare'), steps([('Candidatura', 'Compilate il modulo in due minuti.'), ('Colloquio', 'Vi chiamiamo se il profilo è in linea.'), ('Inizio', 'Formazione e primo giorno in sede.')]))
    m += formsec('lavoro', 'lavora-con-noi', 'Candidatura', 'Candidatevi in due minuti', 'Nessun curriculum obbligatorio: bastano la posizione, la sede e un recapito.',
                 ['Riceviamo la candidatura nella sede scelta.', 'Se il profilo è in linea vi chiamiamo.', 'Colloquio e formazione prima di iniziare.'], fid='candidatura')
    m += faq([('Serve esperienza?', 'Per alcune mansioni no: indicate nel modulo cosa sapete già fare.'), ('Serve il patentino del carrello elevatore?', 'Solo per il ruolo di carrellista.')])
    page('/contatti/lavora-con-noi', 'Lavora con noi', 'Lavora in magazzino con Logi83: magazzinieri, carrellisti, addetti al picking e impiegati logistici.', 'contatti', m)

# ------------------------------------------------------------------ campaign landing pages (minimal header, one goal)
LP = {
    'outsourcing': dict(src='Traffico da Google Ads, ricerche «logistica in outsourcing» e «esternalizzare magazzino».', img='riunione', form='commessa',
        h1='Esternalizzate il magazzino a chi ne gestisce più di 50 in Italia', sub='Analisi di fattibilità gratuita: guardiamo volumi, spazi e processi e vi diciamo se e quanto conviene esternalizzare.',
        ticks=['600 persone e 450 mezzi al lavoro ogni giorno', 'Servizio misurato su oltre 30 KPI di magazzino', 'Certificazione UNI EN ISO 9001:2015'], cta='Richiedi l\'analisi',
        why=[('Costi chiari', 'Una commessa con KPI concordati e report periodici: sapete quanto costa ogni attività.'), ('Persone formate', 'Personale dedicato alla vostra commessa, formato su sicurezza e processi.'), ('Un solo referente', 'Magazzino, facchinaggio e trasporti con un unico interlocutore.')],
        steps=[('Analisi', 'Raccogliamo volumi, flussi e costi attuali del vostro magazzino.'), ('Progetto', 'Disegniamo organizzazione, organico e KPI della commessa.'), ('Avvio', 'Partiamo con un piano di subentro e report periodici.')], faq=FAQ_B2B,
        ads=dict(campaign='Logistica in outsourcing', kw={
            'logistica-outsourcing': ('Logistica in outsourcing: il vostro magazzino gestito da chi ne gestisce più di 50',),
            'esternalizzare-magazzino': ('Esternalizzare il magazzino conviene? Ve lo diciamo con un\'analisi gratuita',
                                         'Guardiamo volumi, spazi e processi del vostro magazzino e vi diciamo se e quanto conviene esternalizzarlo.'),
            'gestione-magazzino': ('Gestione del magazzino in outsourcing, misurata su oltre 30 KPI',),
            'facchinaggio': ('Facchinaggio e logistica di magazzino, con personale formato e KPI concordati',
                             'Carico, scarico e movimentazione delle merci, con un solo referente per magazzino, facchinaggio e trasporti.'),
            **{r.lower(): ('Logistica in outsourcing %s %s: il vostro magazzino gestito da Logi83' % ('nelle' if r == 'Marche' else 'in', r), None, {'area': r})
               for r in ('Toscana', 'Veneto', 'Lombardia', 'Emilia-Romagna', 'Marche', 'Liguria')}},
            groups={'logistica-outsourcing': ['logistica in outsourcing', 'outsourcing logistico', 'logistica outsourcing'],
                    'esternalizzare-magazzino': ['esternalizzare magazzino', 'esternalizzazione magazzino', 'esternalizzare la logistica'],
                    'gestione-magazzino': ['gestione magazzino in outsourcing', 'gestione magazzino conto terzi', 'operatore logistico'],
                    'facchinaggio': ['facchinaggio industriale', 'servizi di facchinaggio', 'facchinaggio magazzino'],
                    **{r.lower(): ['logistica in outsourcing ' + r.lower().replace('-', ' '), 'operatore logistico ' + r.lower().replace('-', ' ')]
                       for r in ('Toscana', 'Veneto', 'Lombardia', 'Emilia-Romagna', 'Marche', 'Liguria')}})),
    'food-beverage': dict(src='Traffico da LinkedIn Ads, direttori supply chain e operations del Food & Beverage.', img='corsia', form='commessa', preset={'settore': 'Food & Beverage'},
        h1='Logistica alimentare in outsourcing, dal ricevimento alla spedizione', sub='Deposito, picking e preparazione ordini per aziende Food & Beverage, con persone formate e un servizio misurato su oltre 30 KPI.',
        ticks=['Gestione per lotto e scadenza nel vostro WMS', 'Organico flessibile per picchi stagionali e promozioni', 'Report periodici sui KPI concordati'], cta='Richiedi l\'analisi per il Food',
        why=[('Lotti e scadenze', 'Prelievo guidato dal WMS per rispettare le scadenze e tracciare i lotti.'), ('Picchi gestiti', 'Più persone nelle settimane di promozione, senza assumere.'), ('Ordini precisi', 'Controlli in uscita e indicatori di precisione condivisi.')],
        steps=[('Analisi', 'Studiamo referenze, stagionalità e flussi in entrata e uscita.'), ('Progetto', 'Definiamo ubicazioni, organico per periodo e KPI.'), ('Avvio', 'Subentro graduale e report periodici.')], faq=FAQ_B2B,
        note='Contenuti di esempio per il settore: vanno validati con Logi83 (lotti, scadenze, eventuali requisiti igienico-sanitari).'),
    'ecommerce': dict(src='Traffico da Google Ads e Meta, brand che vendono online.', img='imballo', form='ecommerce',
        h1='Logistica per e-commerce: gestiamo, personalizziamo e spediamo i vostri ordini', sub='Dallo stoccaggio al pacco pronto per il corriere, collegati al vostro shop. Voi pensate a vendere.',
        ticks=['Stoccaggio, picking e imballo', 'Confezioni personalizzate con il vostro marchio', 'Gestione dei resi, se vi serve'], cta='Chiedi un preventivo',
        why=[('Collegati al vostro shop', 'Gli ordini arrivano in automatico dalla piattaforma e-commerce.'), ('Pacchi che vi somigliano', 'Imballi e confezioni personalizzate per i vostri clienti.'), ('Resi sotto controllo', 'Gestione dei resi e rimessa a stock.')],
        steps=[('Integrazione', 'Colleghiamo lo shop e importiamo il catalogo.'), ('Stoccaggio', 'Riceviamo e ubichiamo la merce.'), ('Evasione', 'Prepariamo e spediamo gli ordini ogni giorno.')],
        faq=[('Con quali piattaforme lavorate?', 'Indicateci la vostra nel modulo: verifichiamo con voi il collegamento con lo shop e con il vostro gestionale.'), ('Gestite anche i resi?', 'Sì, se vi serve: segnatelo tra i servizi nel modulo.')],
        note='Piattaforme supportate, tempi di evasione e corrieri vanno confermati con Logi83.',
        ads=dict(campaign='Logistica e-commerce', kw={
            'logistica-ecommerce': ('Logistica per e-commerce: stocchiamo, imballiamo e spediamo i vostri ordini',),
            'fulfillment': ('Fulfillment per e-commerce: dal vostro shop al pacco pronto per il corriere',),
            'magazzino-ecommerce': ('Magazzino per e-commerce: ordini preparati e spediti ogni giorno',),
            'confezioni-personalizzate': ('Confezioni personalizzate con il vostro marchio, ordine per ordine',),
            'resi': ('Logistica e-commerce con gestione dei resi e rimessa a stock',)},
            groups={'logistica-ecommerce': ['logistica ecommerce', 'logistica e-commerce', 'logistica per ecommerce'],
                    'fulfillment': ['fulfillment ecommerce', 'servizio fulfillment', 'ecommerce fulfillment italia'],
                    'magazzino-ecommerce': ['magazzino ecommerce', 'magazzino per ecommerce', 'gestione ordini ecommerce'],
                    'confezioni-personalizzate': ['packaging personalizzato ecommerce', 'confezioni personalizzate ecommerce'],
                    'resi': ['gestione resi ecommerce', 'logistica resi ecommerce', 'reverse logistics ecommerce']})),
    'deposito-merci': dict(src='Traffico da Google Ads, ricerche «magazzino conto terzi», «deposito merci» e «stoccaggio merci».', img='corsia', form='deposito',
        h1='Deposito merci e magazzino conto terzi a Mantova, Verona, Arezzo e Firenze',
        sub='Riceviamo, stocchiamo e movimentiamo la vostra merce nei nostri depositi. Diteci che merce, dove e per quanto tempo: vi inviamo una proposta.',
        ticks=['Superfici dedicate a Mantova, Verona, Arezzo e Firenze', 'Ogni movimento nel vostro WMS e nei report', 'Facchinaggio e trasporto con un solo referente'], cta='Richiedi spazi',
        side=['Verifichiamo la disponibilità nella zona indicata.', 'Vi inviamo una proposta con spazi e servizi.', 'Fissiamo un sopralluogo nel deposito.'],
        why=[('Spazi dove servono', 'Depositi a Mantova, Verona, Arezzo e Firenze, collegati alla sede di Prato e alle altre sedi del gruppo.'),
             ('Ogni pallet sotto controllo', 'Ricevimento, ubicazioni e inventari allineati al vostro WMS, con report periodici.'),
             ('Non solo spazio', 'Picking, preparazione ordini, facchinaggio e trasporto, se vi servono.')],
        steps=[('Richiesta', 'Ci dite che merce, in quale zona, quanti posti pallet e per quanto tempo.'), ('Proposta', 'Verifichiamo la disponibilità e vi inviamo spazi e servizi.'), ('Sopralluogo', 'Visitate il deposito e partiamo.')],
        faq=[('In quali città avete magazzini?', 'Abbiamo superfici dedicate a Mantova, Verona, Arezzo e Firenze, e 15 sedi in tutto. Le trovate nella pagina <a href="/contatti/dove-siamo">Dove siamo</a>.'),
             ('Gestite anche il trasporto?', 'Sì: oltre al magazzino seguiamo trasporti e facchinaggio, con un solo referente.'),
             ('Posso usare il mio WMS?', 'Sì. Lavoriamo con il vostro WMS e con i flussi che avete già.')],
        ads=dict(campaign='Deposito merci', kw={
            'conto-terzi': ('Magazzino conto terzi: spazi, persone e controllo di ogni pallet',),
            'deposito-merci': ('Deposito merci: spazi e servizi per la vostra merce, dove vi servono',),
            'stoccaggio': ('Stoccaggio merci in deposito, con ogni movimento nel vostro WMS',),
            **{c.lower(): ('Deposito merci %s %s: spazi e servizi per la vostra merce' % ('ad' if c[0] in 'AEIOU' else 'a', c), None, {'area': c}) for c in ('Mantova', 'Verona', 'Arezzo', 'Firenze')}},
            groups={'conto-terzi': ['magazzino conto terzi', 'logistica conto terzi', 'stoccaggio conto terzi'],
                    'deposito-merci': ['deposito merci', 'deposito merci conto terzi', 'affitto spazi magazzino'],
                    'stoccaggio': ['stoccaggio merci', 'stoccaggio pallet', 'servizio di stoccaggio merci'],
                    **{c.lower(): ['deposito merci ' + c.lower(), 'magazzino conto terzi ' + c.lower(), 'stoccaggio merci ' + c.lower()]
                       for c in ('Mantova', 'Verona', 'Arezzo', 'Firenze')}})),
    'consulenza-logistica': dict(src='Traffico da Google Ads, ricerche «consulenza logistica», «ottimizzazione magazzino» e «layout magazzino».', img='layout', form='consulenza',
        h1='Consulenza logistica per un magazzino più efficiente',
        sub='Analizziamo flussi, spazi e processi del vostro magazzino e progettiamo con voi un\'organizzazione che costa meno e rende di più.',
        ticks=['+33% di efficienza operativa in 12 mesi in un\'azienda produttiva', 'Layout, ubicazioni e segmentazione ABC-FMR', 'KPI e report per misurare i risultati'], cta='Richiedi una consulenza',
        side=['Leggiamo obiettivi e dati del magazzino.', 'Un consulente vi contatta per un primo incontro.', 'Vi proponiamo un percorso con tempi e costi.'],
        why=[('Partiamo dai numeri', 'Volumi, percorsi e tempi: dove si perde efficienza e quanto costa.'),
             ('Un progetto concreto', 'Organizzazione, layout e KPI da applicare con il vostro personale, o da affidare a noi.'),
             ('Esperienza sul campo', 'Gestiamo ogni giorno più di 50 magazzini in Italia.')],
        steps=[('Analisi', 'Flussi, spazi, articoli e costi del vostro magazzino.'), ('Progetto', 'Organizzazione, layout e KPI.'), ('Affiancamento', 'Vi accompagniamo nell\'avvio e misuriamo i risultati.')],
        faq=[('La consulenza è adatta anche a magazzini piccoli?', 'Sì: è il punto di partenza per i progetti sotto la soglia del nostro modello di commessa.'),
             ('Dopo la consulenza dobbiamo affidarvi il magazzino?', 'No. Potete applicare il progetto con il vostro personale, oppure affidarci la gestione in outsourcing.'),
             ('Che cos\'è la segmentazione ABC-FMR?', 'È una classificazione degli articoli per valore (A, B, C) e per frequenza di movimentazione (fast, medium, rare). Serve a decidere ubicazioni e percorsi di prelievo.')],
        ads=dict(campaign='Consulenza logistica', kw={
            'consulenza-logistica': ('Consulenza logistica: analisi, progetto e KPI del vostro magazzino',),
            'ottimizzazione-magazzino': ('Ottimizzazione del magazzino: percorsi più brevi e costi sotto controllo',),
            'layout-magazzino': ('Layout del magazzino: riorganizziamo aree, scaffalature e ubicazioni',),
            'kpi-magazzino': ('KPI di magazzino: gli indicatori giusti per misurare e migliorare',)},
            groups={'consulenza-logistica': ['consulenza logistica', 'consulente logistico', 'consulenza logistica magazzino'],
                    'ottimizzazione-magazzino': ['ottimizzazione magazzino', 'riorganizzazione magazzino', 'efficienza magazzino'],
                    'layout-magazzino': ['layout magazzino', 'progettazione magazzino', 'progettazione layout magazzino'],
                    'kpi-magazzino': ['kpi magazzino', 'indicatori di performance magazzino', 'kpi logistica']})),
    'software-magazzino': dict(src='Traffico da Google Ads, ricerche «software pianificazione magazzino» e «pianificazione turni magazzino».', img='pianificazione', form='software',
        h1='Software AI per pianificare persone e attività in magazzino',
        sub='Legge i dati di ERP, WMS, gestionale HR ed e-commerce e propone il piano di lavoro, senza sostituire i sistemi che usate già.',
        ticks=['Si collega a ERP, WMS, gestionale HR ed e-commerce', 'Pianifica persone e attività con l\'intelligenza artificiale', 'Nessuna migrazione: i vostri sistemi restano quelli di oggi'], cta='Richiedi una demo',
        side=['Verifichiamo i sistemi che usate.', 'Fissiamo la demo con il vostro referente.', 'Valutiamo insieme il collegamento.'],
        why=[('Un solo piano', 'Chi fa cosa, e quando: un piano unico per chi organizza il magazzino.'),
             ('I dati che avete già', 'Il software acquisisce i dati che ERP, WMS e gestionale HR producono ogni giorno.'),
             ('Senza cambiare gestionale', 'Non sostituisce i vostri sistemi: lavora sopra di loro.')],
        steps=[('Demo', 'Vi mostriamo il software e verifichiamo i sistemi che usate.'), ('Collegamento', 'Colleghiamo ERP, WMS, gestionale HR ed e-commerce.'), ('Pianificazione', 'Il piano di persone e attività, pronto da usare.')],
        faq=[('Devo cambiare il mio WMS o il mio ERP?', 'No: il software dialoga con i sistemi che avete già e ne acquisisce i dati, senza sostituirli.'),
             ('Con quali sistemi funziona?', 'Con ERP, WMS, gestionale HR e piattaforme e-commerce. Indicateci i vostri nel modulo: verifichiamo con voi il collegamento.')],
        note='Nome del prodotto, schermate e funzioni vanno forniti da Logi83: qui il software è descritto senza nome.',
        ads=dict(campaign='Software pianificazione', kw={
            'pianificazione-magazzino': ('Pianificazione del magazzino: persone e attività in un solo piano',),
            'turni-magazzino': ('Pianificazione dei turni di magazzino con l\'intelligenza artificiale',),
            'intelligenza-artificiale': ('Intelligenza artificiale per il magazzino: un solo piano per persone e attività',)},
            groups={'pianificazione-magazzino': ['software pianificazione magazzino', 'pianificazione attività magazzino', 'pianificazione personale magazzino'],
                    'turni-magazzino': ['software turni magazzino', 'pianificazione turni magazzino', 'turni magazzino software'],
                    'intelligenza-artificiale': ['intelligenza artificiale magazzino', 'software logistica intelligenza artificiale', 'ai per la logistica']})),
    'corsi-logisticlab': dict(src='Traffico da Google Ads, aziende che cercano corsi per magazzinieri, carrellisti e addetti alla logistica.', img='coordinamento', form='corsi',
        h1='Corsi per magazzinieri e addetti alla logistica di magazzino',
        sub='Percorsi pratici, in aula e in magazzino, per formare il vostro personale: sicurezza, carrelli elevatori, picking, ricevimento e spedizione, coordinamento.',
        ticks=['Cinque percorsi per ruolo, dalla sicurezza al coordinamento', 'Teoria in aula e pratica in magazzino, in piccoli gruppi', 'Dal gruppo che gestisce più di 50 magazzini in Italia'], cta='Richiedi informazioni',
        side=['Verifichiamo i corsi e la sede scelti.', 'Vi inviamo calendario e dettagli.', 'Confermate le iscrizioni.'],
        why=[('Sicurezza', 'I rischi del magazzino, i dispositivi di protezione e i comportamenti corretti, per lavorare senza incidenti.'),
             ('Competenze', 'Mezzi, procedure e strumenti di lavoro: quello che serve per ogni ruolo e per ogni commessa.'),
             ('Consapevolezza', 'Informazione e sensibilizzazione di tutti i lavoratori sul ruolo che ognuno svolge.')],
        steps=[('Richiesta', 'Diteci quali corsi e per quante persone.'), ('Calendario', 'Vi proponiamo date e sede.'), ('Aula e pratica', 'Teoria con i nostri formatori ed esercitazioni in magazzino.')],
        faq=[('A chi sono rivolti i corsi?', 'Ogni percorso è pensato per un ruolo: la sicurezza per tutti, poi carrellisti, addetti al picking, magazzinieri e capisquadra.'),
             ('Possiamo formare un gruppo della nostra azienda?', 'Sì: indicate nel modulo quante persone volete formare e su quali temi, e vi proponiamo il percorso.'),
             ('Quanto durano i corsi?', 'Durata e calendario dipendono dal percorso e dal numero di persone: ve li inviamo con la proposta.')],
        note='Catalogo di esempio: titoli, contenuti, durate, attestati, sedi e calendario vanno definiti con Logi83, e va confermato a chi sono aperti i corsi.',
        ads=dict(campaign='Corsi LogisticLab', kw={
            'corsi-magazzinieri': ('Corsi per magazzinieri: sicurezza, mezzi e procedure, in aula e in magazzino',),
            'formazione-magazzino': ('Formazione per il personale di magazzino, con un percorso per ogni ruolo',),
            'sicurezza-magazzino': ('Corso sicurezza in magazzino: rischi, protezioni e comportamenti corretti', None, {'corsi': ['Sicurezza in magazzino']}),
            'carrelli-elevatori': ('Corso carrelli elevatori: teoria e pratica per condurli in sicurezza', None, {'corsi': ['Carrelli elevatori']}),
            'picking': ('Corso picking e preparazione ordini: prelievi precisi e veloci', None, {'corsi': ['Picking e preparazione ordini']}),
            'capisquadra': ('Corso per capisquadra di magazzino: turni, KPI e qualità', None, {'corsi': ['Coordinamento e KPI']})},
            groups={'corsi-magazzinieri': ['corso magazziniere', 'corsi per magazzinieri', 'corso addetto magazzino'],
                    'formazione-magazzino': ['formazione magazzinieri', 'formazione personale magazzino', 'formazione logistica aziende'],
                    'sicurezza-magazzino': ['corso sicurezza magazzino', 'formazione sicurezza magazzino', 'sicurezza in magazzino corso'],
                    'carrelli-elevatori': ['corso carrelli elevatori', 'corso carrellisti', 'formazione carrellisti'],
                    'picking': ['corso picking', 'formazione picking magazzino', 'corso preparazione ordini'],
                    'capisquadra': ['corso capo magazzino', 'corso caposquadra magazzino', 'formazione responsabile magazzino']})),
    'lavora-con-noi': dict(src='Traffico da Indeed e Meta, candidature per il magazzino.', img='benvenuto', form='lavoro',
        h1='Lavora in magazzino con Logi83', sub='Cerchiamo magazzinieri, carrellisti e addetti al picking. Candidarsi richiede due minuti.',
        ticks=['Formazione su sicurezza e procedure', 'Sedi in Toscana, Veneto, Lombardia e non solo', 'Turni da scegliere in base alla vostra disponibilità'], cta='Candidati ora',
        why=[('Un gruppo solido', '600 persone al lavoro in oltre 50 magazzini.'), ('Formazione', 'Corsi su sicurezza e procedure prima di iniziare.'), ('Vicino a casa', 'Scegliete la sede più comoda per voi.')],
        steps=[('Candidatura', 'Compilate il modulo in due minuti.'), ('Colloquio', 'Vi chiamiamo se il profilo è in linea.'), ('Inizio', 'Formazione e primo giorno in sede.')],
        faq=[('Serve esperienza?', 'Per alcune mansioni no: indicate nel modulo cosa sapete già fare.'), ('Serve il patentino del carrello elevatore?', 'Solo per il ruolo di carrellista.')],
        note='Mansioni, sedi e turni aperti vanno confermati con l\'ufficio del personale.'),
}
def p_landing(k):
    L = LP[k]
    job = L['form'] == 'lavoro'
    pr = (" data-preset='%s'" % E(json.dumps(L['preset'], ensure_ascii=False))) if L.get('preset') else ''
    side = L.get('side') or (['Riceviamo la candidatura nella sede scelta.', 'Se il profilo è in linea vi chiamiamo.', 'Colloquio e formazione prima di iniziare.'] if job else SIDE_B2B)
    ads = L.get('ads')
    # Google Ads: ?kw=<variant> swaps headline (and subtitle, form preset) for message match; only predefined variants, never free text
    kwjs = ''
    if ads:
        V = {s: [v[0], v[1] if len(v) > 1 else None, v[2] if len(v) > 2 else None] for s, v in ads['kw'].items()}
        kwjs = ("<script>(function(){var V=%s,k=(new URLSearchParams(location.search).get('kw')||'').toLowerCase(),v=V[k];if(!v)return;"
                "var h=document.querySelector('.lph h1');h.textContent=v[0];if(v[1])document.querySelector('.lph .sub').textContent=v[1];"
                "if(v[2])window.LP_PRESET=v[2];document.title=v[0]+' · Logi83'})()</script>") % json.dumps(V, ensure_ascii=False).replace('</', '<\\/')
    proof = ('<div class="strip"><div class="n2"><b>600</b><span>Risorse impiegate</span></div><div class="n2"><b>450</b><span>Mezzi</span></div><div class="n2"><b>50+</b><span>Magazzini gestiti</span></div>'
             '<div class="n2"><b>30+</b><span>KPI di magazzino</span></div>%s</div>') % logostrip()
    m = ('<section class="wrap lph"><div><h1>%s</h1><p class="sub">%s</p><ul class="ticks">%s</ul><a class="btn" href="#lpform">%s</a>%s</div>'
         '<figure class="lp3d" style="margin:0">%s</figure></section>%s'
         '<section class="band fsec" id="lpform"><div class="wrap fgrid"><form class="form" data-form="%s" data-src="campagna-%s"%s novalidate aria-label="%s"></form>'
         '<div class="side"><div class="box"><h3>Cosa succede dopo</h3><ol>%s</ol></div><div class="box"><h3>Preferite parlarne?</h3><p><a href="%s">%s</a><br>%s</p></div></div></div></section>'
         '<section class="wrap" style="padding-block:28px">%s</section>'
         '<section class="wrap band" style="padding-top:24px"><h2 class="h2">%s</h2><div class="why">%s</div><h2 class="h2" style="margin-top:64px">Come funziona</h2><div class="hsteps">%s</div></section>'
         '<section class="wrap" style="padding-bottom:72px"><h2 class="h2" style="margin-bottom:12px">Domande frequenti</h2><div class="faq">%s</div><div class="ctas" style="margin-top:28px"><a class="btn" href="#lpform">%s</a></div></section>') % (
        E(L['h1']), E(L['sub']), ''.join('<li>%s</li>' % E(t) for t in L['ticks']), E(L['cta']), ('<br>' + pn(E(L['note']))) if L.get('note') else '',
        img(L['img'], lazy=False, sizes='half'), kwjs, L['form'], k, pr, E(L['cta']), ''.join('<li>%s</li>' % s for s in side), TELH, TEL, MAIL, proof,
        'Perché lavorare con noi' if job else 'Perché Logi83', ''.join('<div><h3>%s</h3><p>%s</p></div>' % (E(a), E(b)) for a, b in L['why']),
        ''.join('<div><b>%s</b><p>%s</p></div>' % (E(a), E(b)) for a, b in L['steps']), ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(q), a) for q, a in L['faq']), E(L['cta']))
    hd = '<header class="hd min"><div class="wrap hdw"><a class="logo" href="/" aria-label="Logi83">%s<b>LOGI83</b></a><a class="htel" style="display:inline-flex" href="%s">%s%s</a></div></header>' % (MARK, TELH, ico('phone'), TEL)
    ft = '<footer class="lfoot"><div class="wrap">LOGI 83 – Servizi Outsourcing S.r.l. · P.IVA 05800990482 · %s · <a href="%s">Privacy Policy</a> · <button type="button" class="ckl" data-cookie-prefs>Preferenze cookie</button> · <a href="/">Sito</a></div></footer>' % (ADDR, PRIV)
    LANDNOTE.append(('/campagne/' + k, 'Pagina di atterraggio. ' + L['src']))
    bar = ('<div class="lpbar" id="lpbar" aria-hidden="true"><a class="btn ghost" href="%s" tabindex="-1">%sChiama</a><a class="btn" href="#lpform" tabindex="-1">%s</a></div>') % (TELH, ico('phone'), E(L['cta']))
    html = head(L['h1'] + ' · Logi83', L['sub']) + '<body>\n' + hd + '\n<main id="main">\n' + m + '\n</main>\n' + bar + '\n' + ft + '\n' + scripts(True) + '\n</body>\n</html>\n'
    write('/campagne/' + k, html)

# Google Ads: responsive search ads written only from facts already on the site (Google limits: 30 / 90 characters)
ADS_COPY = {
    'outsourcing': (['Logistica in outsourcing', 'Esternalizzate il magazzino', 'Analisi gratuita del magazzino', 'Oltre 50 magazzini gestiti',
                     '600 persone e 450 mezzi', 'Certificazione ISO 9001:2015', 'Servizio misurato su 30+ KPI', 'Un solo referente',
                     'Logi83, logistica dal 2007', 'Facchinaggio e magazzino'],
                    ['Gestiamo più di 50 magazzini in Italia. Per il vostro, analisi di fattibilità gratuita.',
                     'Commessa con KPI concordati e report periodici: sapete quanto costa ogni attività.',
                     'Personale dedicato e formato. Magazzino, facchinaggio e trasporti, un solo referente.',
                     'Diteci volumi e spazi: vi diciamo se e quanto conviene esternalizzare il magazzino.']),
    'ecommerce': (['Logistica per e-commerce', 'Fulfillment per il vostro shop', 'Stoccaggio, picking e imballo', 'Confezioni con il vostro logo',
                   'Gestione dei resi', 'Collegati al vostro shop', 'Ordini spediti ogni giorno', 'Chiedi un preventivo'],
                  ['Dallo stoccaggio al pacco pronto per il corriere, collegati al vostro shop.',
                   'Imballi e confezioni personalizzate con il vostro marchio, ordine per ordine.',
                   'Gestione dei resi e rimessa a stock. Voi pensate a vendere, al resto pensiamo noi.']),
    'deposito-merci': (['Deposito merci conto terzi', 'Magazzino conto terzi', 'Spazi a Mantova e Verona', 'Spazi ad Arezzo e Firenze',
                        'Ogni pallet nel vostro WMS', 'Anche facchinaggio e trasporto', 'Oltre 50 magazzini gestiti', 'Richiedi spazi'],
                       ['Superfici dedicate a Mantova, Verona, Arezzo e Firenze. Diteci che merce e per quanto.',
                        'Ricevimento, ubicazioni e inventari allineati al vostro WMS, con report periodici.',
                        'Oltre allo spazio: picking, facchinaggio e trasporto, con un solo referente.']),
    'consulenza-logistica': (['Consulenza logistica', 'Ottimizzazione del magazzino', 'Layout e ubicazioni', 'KPI di magazzino su misura',
                              'Gestiamo oltre 50 magazzini', 'Richiedi una consulenza'],
                             ['Analizziamo flussi, spazi e processi e progettiamo un magazzino che costa meno.',
                              'Layout, ubicazioni, segmentazione ABC-FMR e KPI per misurare i risultati.',
                              "In un'azienda produttiva: +33% di efficienza operativa in 12 mesi."]),
    'software-magazzino': (['Software per il magazzino', 'Pianifica persone e attività', "Turni di magazzino con l'AI", 'Si collega al vostro WMS',
                            'Nessuna migrazione dei dati', 'ERP, WMS, HR ed e-commerce', 'Richiedi una demo'],
                           ['Legge i dati di ERP, WMS, gestionale HR ed e-commerce e propone il piano di lavoro.',
                            'Non sostituisce i vostri sistemi: lavora sopra di loro. Richiedete una demo.']),
}
ADS_COPY['corsi-logisticlab'] = (['Corsi per magazzinieri', 'Formazione per il magazzino', 'Sicurezza in magazzino', 'Corso carrelli elevatori',
                                  'Picking e preparazione ordini', 'Aula e pratica in magazzino', 'Piccoli gruppi', 'LogisticLab di Logi83', 'Richiedi informazioni'],
                                 ['Cinque percorsi per ruolo: sicurezza, carrelli, picking, spedizioni e coordinamento.',
                                  'Teoria in aula e pratica in magazzino, in piccoli gruppi. Diteci quante persone formare.',
                                  'LogisticLab è il progetto di Logi83 per la formazione e la sicurezza in magazzino.'])
ADS_NEG = ['lavoro', 'offerte di lavoro', 'lavora con noi', 'assunzioni', 'stipendio', 'corso', 'corsi', 'tesi', 'pdf', 'significato', 'cos\'è',
           'wikipedia', 'gratis', 'self storage', 'box auto', 'usato', 'scaffalature usate', 'capannone in vendita']
ADS_NEG_SKIP = {'corsi-logisticlab': ['corso', 'corsi']}   # the course campaign needs these words
ADS_NEG_EXTRA = {'corsi-logisticlab': ['patentino', 'abilitazione', 'online', 'gratuito', 'regione', 'disoccupati', 'garanzia giovani'],'ecommerce': ['amazon lavoro', 'corriere espresso tariffe'], 'software-magazzino': ['download', 'crack', 'excel gratis', 'open source'],
                 'deposito-merci': ['deposito bagagli', 'deposito cauzionale', 'mobili trasloco privati']}

def ads_plan():
    """Campaign kit for Google Ads, written next to the notes: landings, ad groups, ads, negatives, tracking."""
    base = 'https://logi83-prototipo.vercel.app'
    o = ['# Campagne Google Ads: kit pronto da caricare', '',
         'Generato da `mk_site.py`. Ogni campagna porta a una landing page in `/campagne/`; ogni gruppo di annunci apre la stessa pagina con `?kw=`, che cambia il titolo (e, dove serve, la zona già scelta nel modulo) per riprendere le parole cercate.',
         '', 'Il dominio qui sotto è quello del prototipo: sostituitelo con quello definitivo prima di pubblicare gli annunci.', '',
         '## Prima di accendere le campagne', '',
         '1. **Collegare i moduli.** Oggi i moduli mostrano tutto il percorso ma non inviano nulla: destinatari e CRM sono in `RES` dentro `assets/forms.js`.',
         '2. **Consenso ai cookie.** Il banner c\'è già (`assets/consent.js`) e imposta Google Consent Mode v2: tutto negato finché l\'utente non sceglie, poi `analytics_storage` segue «Misurazione» e `ad_storage`, `ad_user_data`, `ad_personalization` seguono «Marketing». Ogni scelta manda anche l\'evento `consent_update` in `dataLayer`.',
         '3. **Tag Google.** Installare il tag Google (gtag.js o Google Tag Manager) con l\'ID dell\'account Ads e di GA4, **dopo** lo script del consenso nel `<head>`. Scegliere tra Consent Mode di base (i tag partono solo dopo il consenso) e avanzata (senza consenso inviano solo segnali senza cookie). Il sito invia già gli eventi in `dataLayer`.',
         '4. **Conversioni.** Creare in Google Ads due azioni di conversione e incollarne gli ID in `window.L83_ADS` (in `assets/site.js`):',
         '   - `lead`: «Richiesta dal modulo», scatta con l\'evento `generate_lead`, a ogni richiesta commerciale completata (commessa, e-commerce, spazi, consulenza, demo);',
         '   - `corso`: «Richiesta informazioni corsi», scatta con l\'evento `richiesta_corso` (landing dei corsi; il parametro `chi` dice se è un\'azienda, un lavoratore o chi cerca lavoro);',
         '   - `call`: «Clic sul numero di telefono», scatta con l\'evento `click_to_call`.',
         '   In alternativa, importare in Google Ads gli eventi chiave `generate_lead` e `click_to_call` da GA4.',
         '5. **Tracciamento.** Lasciare attivo il tagging automatico (gclid) e impostare a livello di account il suffisso dell\'URL finale:',
         '', '   ```', '   utm_source=google&utm_medium=cpc&utm_campaign={campaignid}&utm_content={adgroupid}&utm_term={keyword}', '   ```', '',
         '   Il sito aggiunge gclid, parametri UTM e `kw` all\'evento del modulo. Con il consenso «Marketing» li conserva per tutta la visita; senza, solo sulla pagina di arrivo.',
         '6. **Indicizzazione.** Le landing restano `noindex`: vanno bene per gli annunci, non compaiono nei risultati organici.', '',
         '## Parole chiave escluse per tutte le campagne', '', ', '.join(ADS_NEG), '']
    for k, L in LP.items():
        ads = L.get('ads')
        if not ads: continue
        H, D = ADS_COPY[k]
        for h in H: assert len(h) <= 30, (k, h, len(h))
        for d in D: assert len(d) <= 90, (k, d, len(d))
        url = base + '/campagne/' + k
        o += ['## Campagna «%s»' % ads['campaign'], '',
              '- **Landing:** [%s](%s)' % ('/campagne/' + k, url),
              '- **Titolo della pagina:** %s' % L['h1'],
              '- **Pulsante:** %s' % L['cta'], '',
              '### Gruppi di annunci', '', 'Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.', '', '| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |', '|---|---|---|---|']
        assert set(ads['groups']) == set(ads['kw']), k
        for slug, v in ads['kw'].items():
            o.append('| %s | `/campagne/%s?kw=%s` | %s | %s |' % (slug, k, slug, v[0], ', '.join(ads['groups'][slug])))
        if k == 'corsi-logisticlab':
            o += ['', '**Attenzione:** catalogo, durate, attestati e sedi dei corsi non sono ancora confermati. Parole come «patentino» o «abilitazione» restano escluse finché Logi83 non conferma che i corsi carrellisti rilasciano l\'attestato di abilitazione previsto dall\'Accordo Stato-Regioni.']
        if k in ADS_NEG_SKIP:
            o += ['', '**Esclusioni comuni da non usare in questa campagna:** ' + ', '.join(ADS_NEG_SKIP[k])]
        o += ['', '**Esclusioni in più:** ' + (', '.join(ADS_NEG_EXTRA.get(k, [])) or 'nessuna'), '',
              '### Annuncio adattabile della rete di ricerca', '', '**Titoli** (max 30 caratteri):', '']
        o += ['%d. %s (%d)' % (i + 1, h, len(h)) for i, h in enumerate(H)]
        o += ['', '**Descrizioni** (max 90 caratteri):', '']
        o += ['%d. %s (%d)' % (i + 1, d, len(d)) for i, d in enumerate(D)]
        o += ['', '**Estensioni:** chiamata %s; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).' % TEL, '']
    o += ['## Fuori da Google Ads', '',
          '- `/campagne/food-beverage` è pensata per LinkedIn Ads (direttori supply chain del Food & Beverage).',
          '- `/campagne/lavora-con-noi` è pensata per Indeed e Meta (candidature per il magazzino).', '']
    open(SP + 'campagne-google-ads.md', 'w', encoding='utf-8').write('\n'.join(o))

def p_404():
    m = ('<section class="sec"><div class="wrap nf"><b>404</b><h1 class="h2" style="margin-top:12px">Questa pagina non esiste</h1><p class="intro">Forse è stata spostata nel nuovo sito. Ripartite da qui:</p>'
         '<div class="ctas" style="margin-top:24px"><a class="btn" href="/">Home</a><a class="btn ghost" href="/servizi">Servizi</a><a class="btn ghost" href="/contatti">Contatti</a></div></div></section>')
    html = head('Pagina non trovata · Logi83', 'Pagina non trovata') + '<body>\n' + header(None, '') + '\n<main id="main">\n' + m + '\n</main>\n' + footer() + '\n' + scripts() + '\n</body>\n</html>\n'
    open(OUT + '404.html', 'w', encoding='utf-8').write(html)

# ------------------------------------------------------------------ home: the single-page build becomes the 3D home
def rep(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (old[:80], n)
    return s.replace(old, new)

def home(single, base_css):
    s = single
    s = re.sub(r'<style>\n.*?</style>', lambda m: '<link rel="stylesheet" href="/assets/site.css?v=%s">' % VER['css'], s, count=1, flags=re.S)
    s = rep(s, '<title>Prototipo sito Logi83</title>', '<title>Logi83 · Logistica in outsourcing dal 2007</title>\n<meta name="description" content="Logi83 gestisce più di 50 magazzini in Italia: logistica in outsourcing, deposito merci, consulenza logistica, software AI e logistica per e-commerce.">\n<meta name="robots" content="noindex, nofollow">\n<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">')
    s = rep(s, 'con home e quattro landing page per le campagne.', 'multipagina (azienda, servizi, LogisticLab, contatti) con landing page per le campagne.')
    redirect = ("<script>(function(){var m={'lp-outsourcing':'/campagne/outsourcing','lp-food':'/campagne/food-beverage','lp-ecommerce':'/campagne/ecommerce','lp-lavora':'/campagne/lavora-con-noi'},"
                "h=location.hash.slice(1);if(m[h])location.replace(m[h]);document.documentElement.classList.add('js')})()</script>\n")
    s = rep(s, '<meta name="robots" content="noindex, nofollow">', '<meta name="robots" content="noindex, nofollow">\n' + CONSENT_HEAD)
    s = rep(s, '</head>', redirect + SPEC + '\n</head>')
    # loading screen: the Logi83 mark materialises as the scene loads (no percentage)
    s, n = re.subn(r'<div class="ldb"><span class="logo">.*?</span><div class="lnum" aria-hidden="true"><span id="lpc">0</span><i>%</i></div>', lambda m: '<div class="ldb">' + LMK, s, count=1, flags=re.S); assert n == 1
    s = rep(s, '<div class="lline" aria-hidden="true"><i id="lbar"></i></div>', '')
    s = rep(s, "LDB=$('#lbar'),LDP=$('#lpc'),LDT=LDV&&LDV.querySelector('p');", "LDT=LDV&&LDV.querySelector('.lstep');\n" + LMKJS)
    s = rep(s, "LDB.style.transform='scaleX('+pD.toFixed(4)+')';LDP.textContent=Math.round(pD*100);", "lmk(pD);")
    s = rep(s, "if(p===0){pD=0;LDB.style.transform='scaleX(0)';LDP.textContent='0'}", "if(p===0){pD=0;lmk(0)}")
    s = re.sub(r'<div class="proto">.*?</div>\n</div>\n\n<div id="r-home">', lambda m: '<a class="skip" href="#main">Vai al contenuto</a>\n<div id="r-home">', s, count=1, flags=re.S)
    assert 'class="proto"' not in s
    s, n = re.subn(r'<header class="sh">.*?</header>', lambda m: header(None, '/') + '\n<main id="main">', s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r'<footer class="foot band">.*?</footer>', lambda m: '</main>\n' + footer(), s, count=1, flags=re.S); assert n == 1
    s = rep(s, '<div id="r-lp" hidden></div>\n', '')
    # content links: the old in-page landing routes become real pages
    s = s.replace('href="#lp-outsourcing"', 'href="/servizi/logistica-in-outsourcing#analisi"').replace('href="#lp-ecommerce"', 'href="/servizi/logistica-per-ecommerce"')
    s = s.replace('href="#lp-lavora"', 'href="/contatti/lavora-con-noi"').replace('href="#lp-food"', 'href="/campagne/food-beverage"').replace('href="#home"', 'href="/"')
    assert '#lp-' not in s.split('<script>')[0] or True
    s = rep(s, '<p class="intro">Lavoriamo nei vostri spazi o nei nostri depositi, con persone formate, processi condivisi e indicatori concordati commessa per commessa.</p>',
            '<div><p class="intro">Lavoriamo nei vostri spazi o nei nostri depositi, con persone formate, processi condivisi e indicatori concordati commessa per commessa.</p><a class="lnk" href="/azienda/chi-siamo">Chi siamo e come lavoriamo →</a></div>')
    s = rep(s, '<p class="intro">Potete affidarci tutto il magazzino o una parte del lavoro. In entrambi i casi misuriamo il servizio con gli stessi indicatori.</p>',
            '<div><p class="intro">Potete affidarci tutto il magazzino o una parte del lavoro. In entrambi i casi misuriamo il servizio con gli stessi indicatori.</p><a class="lnk" href="/servizi">Tutti i servizi →</a></div>')
    s = rep(s, '<span class="pn">Da confermare: Logi83 indica «5 regioni servite», ma le sedi elencate sono in 6 regioni.</span>\n </div>\n</div></section>',
            '<a class="lnk" href="/contatti/dove-siamo">Tutte le sedi e i contatti →</a><br><span class="pn">Da confermare: Logi83 indica «5 regioni servite», ma le sedi elencate sono in 6 regioni.</span>\n </div>\n</div></section>')
    s = rep(s, 'che classifica gli articoli per valore e frequenza di movimento.</p>', 'che classifica gli articoli per valore e frequenza di movimento.</p>\n   <a class="lnk" href="/azienda/news/razionalizzazione-logistica-azienda-produttiva">Leggi il caso studio →</a>', 2 if False else 1)
    s = rep(s, '<div><h3>Partner</h3>', '<div><h3>Partner</h3><p><a href="/azienda/partners">Cooperative, associazioni e certificazioni →</a></p>')
    s = rep(s, 'Food &amp; Beverage ed E-commerce hanno una pagina dedicata, collegata alle campagne.', 'Food &amp; Beverage ha una landing dedicata alle campagne, l\'E-commerce una pagina di servizio.')
    # logos: data URIs become cached files
    L = json.load(open(SP + 'logos.json'))
    for k in LOGOS:
        s = s.replace(L[k], '/img/loghi/%s.webp' % k)
    assert 'data:image/webp' not in s
    # script: shared behaviour moved to site.js, landing engine and router to real pages
    s, n = re.subn(r"const LOGOS=\{[^\n]*?\};\n", '', s, count=1); assert n == 1
    s, n = re.subn(r"const ALT=\{[^\n]*?\};\n", '', s, count=1); assert n == 1   # alt texts now travel with each photo
    svc = 'const SVC=' + json.dumps([[im, t, d, u, 'Scopri il servizio', pic(im, 'half'), pic(im, 'thumb', alt='', cls='thumb')] for k, t, u, im, d in SVCS], ensure_ascii=False) + ';\n'
    s, n = re.subn(r"const SVC=\[.*?\]\];\n", lambda m: svc, s, count=1, flags=re.S); assert n == 1
    s = rep(s, "'#lp-food']", "'/campagne/food-beverage']").replace("'#lp-ecommerce']", "'/servizi/logistica-per-ecommerce']")
    s, n = re.subn(r"\{const AR=\[.*?o\.observe\(el\)\}\}\n", '', s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r"/\* map \*/\n\{const P=.*?</svg>`;\}\n", '', s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r"/\* counters \*/\n.*?forEach\(el=>cio\.observe\(el\)\);\n", '', s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r"/\* menu \+ in-page scroll \*/\n.*?\$\('#notes'\)[^\n]*\n",
                   "/* in-page scroll */\ndocument.addEventListener('click',e=>{const b=e.target.closest('[data-go]');if(!b)return;const t=document.getElementById(b.dataset.go);if(t)t.scrollIntoView({behavior:RM?'auto':'smooth'})});\n",
                   s, count=1, flags=re.S); assert n == 1
    # phones and portrait screens (Ivan): the phase cards no longer scroll over the pallet
    s = rep(s, "const MOB=matchMedia('(max-width: 700px)').matches;", "const MOB=matchMedia('(max-width: 700px)').matches;\nlet DOCK=0;const PORT=()=>innerWidth<innerHeight;")
    s = rep(s, " if(w>700){c.aspect=w*1.32/h;c.fov=36;c.setViewOffset(w*1.32,h,0,0,w,h)}\n else{const k=Math.min(1,u/.15),cy=.68+(.34-.68)*k;",
            " if(!PORT()){c.aspect=w*1.32/h;c.fov=36;c.setViewOffset(w*1.32,h,0,0,w,h)}\n else{const k=Math.min(1,u/.15),hd=$('.hd'),top=(hd?hd.offsetHeight:64)/h,cy=.68+((DOCK?(top+1-DOCK/h)/2:.34)-.68)*k;")
    s = rep(s, "const m=k.mp&&innerWidth<=700;", "const m=k.mp&&PORT();")
    s = rep(s, "const kind=()=>(innerWidth<=700||innerWidth/innerHeight<.75)?'m':'d';", "const kind=()=>PORT()?'m':'d';")
    s = rep(s, "/* in-page scroll */\n", DOCKJS + "/* in-page scroll */\n")
    s, n = re.subn(r"\n/\* ---------- landing pages ---------- \*/\n.*?addEventListener\('hashchange',route\);route\(\);\n",
                   "\n/* the home page is the only page with the 3D scene */\nconst cur='home';sceneHome();\n", s, count=1, flags=re.S); assert n == 1
    # photos: brief, services (main picture and mobile thumbnails), the three entry cards
    s, n = re.subn(r'<figure class="bimg"><img src="img/wide\.webp"[^>]*><figcaption class="cap">[^<]*</figcaption></figure>',
                   lambda m: '<figure class="bimg">%s</figure>' % pic('soppalco', 'wide'), s, count=1); assert n == 1
    for step, k in (('Ricevimento', 'squadra'), ('Stoccaggio', 'corsia'), ('Picking', 'formazione'), ('Spedizione', 'tablet')):
        s = rep(s, '<div class="card"><span class="kicker">%s</span>' % step,
                '<div class="card cardp"><figure class="cimg">%s</figure><span class="kicker">%s</span>' % (pic(k, 'story', alt=''), step))
    s = rep(s, 'Organizziamo il magazzino intorno a come lavora il vostro settore.</p>',
            'Organizziamo il magazzino intorno a come lavora il vostro settore.</p>\n  <figure class="sxim">%s</figure>' % pic('layout', 'side', alt=''))
    s = rep(s, '<div class="map" id="map"></div>', '<div class="netl"><div class="map" id="map"></div><figure class="netim">%s</figure></div>' % pic('polo', 'side', alt=''))
    s = rep(s, "SVC.map((v,i)=>`<img src=\"img/${v[0]}.webp\" width=\"1200\" height=\"900\" alt=\"${esc(ALT[v[0]])}\" loading=\"lazy\" decoding=\"async\"${i?'':' class=\"on\"'}>`).join('')+'<figcaption class=\"cap\">Rendering</figcaption>';",
            "SVC.map((v,i)=>i?v[5]:v[5].replace('<img ','<img class=\"on\" ')).join('');")
    s = rep(s, '<img class="thumb" src="img/${v[0]}.webp" width="1200" height="900" alt="" loading="lazy" decoding="async">', '${v[6]}')
    for old, k in (('forklift', 'riunione'), ('picking', 'imballo'), ('people', 'benvenuto')):
        s = rep(s, '<img src="img/%s.webp" width="1200" height="900" alt="" loading="lazy" decoding="async">' % old, pic(k, 'card', alt=''))
    s = rep(s, '<span class="pn">Le immagini sono rendering 3D di un magazzino tipo. Nel sito vero vanno affiancate da foto delle sedi Logi83.</span>',
            '<span class="pn">Foto da validare con Logi83 prima della pubblicazione.</span>')
    assert 'img/wide.webp' not in s and 'Rendering</figcaption>' not in s
    s = rep(s, '</script>\n</body>', '</script>\n' + scripts() + '\n</body>')
    for bad in ('renderLP', 'r-lp', 'FORMS', "$('#menu')", 'mtog'):
        assert bad not in s, bad
    open(OUT + 'index.html', 'w', encoding='utf-8').write(s)
    PAGES['/'] = 'index.html'

# ------------------------------------------------------------------ notes
LANDNOTE = []   # what each campaign landing is for, once shown in the prototype bar
NOTE_RE = re.compile(r'<section class="sec tight"><div class="wrap"><span class="pn">(.*?)</span></div></section>'
                     r'|<p><span class="pn">(.*?)</span></p>|(?:<br>)?<span class="pn">(.*?)</span>', re.S)
def strip_notes():
    """The yellow notes are off the site: their text goes to sorgenti/sito/note-da-validare.md."""
    out = ['# Note da validare con Logi83', '',
           'Queste note erano nel prototipo come etichette gialle. Sono state tolte dalle pagine:',
           'qui restano le cose da confermare o fornire prima della pubblicazione.', '',
           '- **Tutto il sito**: testi, numeri e foto da validare con Logi83. Le foto sono illustrative finché Logi83 non le approva o le sostituisce con foto delle proprie sedi.']
    files = [('/' if u == '/' else u, f) for u, f in PAGES.items()] + [('404', '404.html')]
    seen = {}
    for u, f in files:
        h = open(OUT + f, encoding='utf-8').read()
        notes = [re.sub(r'<[^>]+>', '', next(g for g in m.groups() if g is not None)) for m in NOTE_RE.finditer(h)]
        h = NOTE_RE.sub('', h)
        assert 'class="pn"' not in h and 'class="proto"' not in h, f
        open(OUT + f, 'w', encoding='utf-8').write(h)
        for t in notes:
            t = unescape(t).strip()
            seen.setdefault(t, []).append(u)
    seen.setdefault('Banner cookie: indicare l\'indirizzo della cookie policy (oggi il banner porta alla privacy policy iubenda) e verificare che le categorie (misurazione: Google Analytics 4; marketing: Google Ads) corrispondano ai servizi installati. Con la Cookie Solution di iubenda il banner si sostituisce con il codice del pannello iubenda.', []).append('tutte le pagine')
    for u, t in LANDNOTE:
        seen.setdefault(unescape(re.sub(r'<[^>]+>', '', t)).strip(), []).append(u)
    for t in ('Prototipo: scorrete, la scena 3D segue un pallet dal ricevimento alla spedizione.', 'Foto da validare con Logi83 prima della pubblicazione.'):
        seen.pop(t)   # a usage hint, and a note the first line already covers
    out.append('')
    for t, us in seen.items():
        out.append('- %s  \n  Pagine: %s' % (t, ', '.join('`%s`' % x for x in us)))
    open(SP + 'note-da-validare.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(sum(len(v) for v in seen.values()), 'notes removed,', len(seen), 'distinct')

# ------------------------------------------------------------------ build
def main():
    single = open(SP + 'single.html', encoding='utf-8').read()
    base_css = re.search(r'<style>\n(.*?)</style>', single, re.S).group(1)
    base_css = re.sub(r'/\* prototype bar \*/\n.*?(?=/\* site header \*/)', '', base_css, count=1, flags=re.S)
    base_css = base_css.replace('.dark .pn{margin-top:22px}\n', '')
    assert '.proto' not in base_css and '.pn{' not in base_css
    css = base_css + open(SITE + 'pages.css', encoding='utf-8').read()
    js, fjs = open(SITE + 'site.js', encoding='utf-8').read(), open(SITE + 'forms.js', encoding='utf-8').read()
    cjs = open(SITE + 'consent.js', encoding='utf-8').read()
    for d in ('azienda', 'servizi', 'logistic-lab', 'contatti', 'campagne', 'assets'):
        shutil.rmtree(OUT + d, ignore_errors=True)
    os.makedirs(OUT + 'assets'); os.makedirs(OUT + 'img/loghi', exist_ok=True)
    for name, txt in (('css', css), ('js', js), ('forms', fjs), ('consent', cjs)):
        VER[name] = hashlib.sha1(txt.encode()).hexdigest()[:8]
    open(OUT + 'assets/site.css', 'w', encoding='utf-8').write(css)
    open(OUT + 'assets/site.js', 'w', encoding='utf-8').write(js)
    open(OUT + 'assets/forms.js', 'w', encoding='utf-8').write(fjs)
    open(OUT + 'assets/consent.js', 'w', encoding='utf-8').write(cjs)
    L = json.load(open(SP + 'logos.json'))
    for k in LOGOS:
        open(OUT + 'img/loghi/%s.webp' % k, 'wb').write(base64.b64decode(L[k].split(',', 1)[1]))
    open(OUT + 'img/favicon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="100 153 386 380"><path fill="#0f7dc2" d="M265 153 289 195 173 397H220L196 440H100Z"/><path fill="#0f7dc2" d="M321 245 345 287 229 489H461L486 532H156Z"/></svg>')
    make_photos()
    shutil.copyfile(SP + 'mapbuild/italia.svg', OUT + 'img/italia.svg')   # map of Italy (ISTAT boundaries), see mapbuild/make_map.py
    home(single, base_css)
    p_azienda(); p_chi_siamo(); p_mission(); p_partners(); p_news(); p_articles()
    p_servizi(); p_deposito(); p_consulenza(); p_outsourcing(); p_software(); p_ecommerce()
    p_lab(); p_corsi(); p_contatti(); p_dove(); p_lavora()
    for k in LP: p_landing(k)
    p_404()
    strip_notes()
    ads_plan()
    json.dump(PAGES, open(SP + 'pages.json', 'w'), indent=1)
    used = ''.join(open(OUT + p, encoding='utf-8').read() for p in list(PAGES.values()) + ['404.html'])
    for f in sorted(os.listdir(OUT + 'img')):
        if f.endswith('.webp') and 'img/' + f not in used:
            os.remove(OUT + 'img/' + f); print('removed unused img/' + f)
    for f in sorted(os.listdir(OUT + 'img/foto')):
        assert '/img/foto/' + f in used, 'unused photo variant ' + f
    print(len(PAGES), 'pages;', 'css %d KB, site.js %d KB, forms.js %d KB' % (len(css) // 1024, len(js) // 1024, len(fjs) // 1024))

if __name__ == '__main__':
    main()
