# Logi83 — prototipo del nuovo sito

Prototipo di design del nuovo sito di Logi83, multipagina. La home ha una scena 3D in tempo reale
(three.js, luce calcolata con Cycles) che segue un pallet dal ricevimento alla spedizione mentre si
scorre; le altre pagine hanno un'intestazione classica con immagine, menu a tendina e percorso.
Non è il sito pubblicato: i moduli non inviano nulla, e testi, numeri e foto vanno validati con Logi83.
I moduli mostrano il percorso completo fino alla conferma, ma non inviano nulla: l'evento GA4 va in
`dataLayer` se presente, e destinatari e CRM di ogni esito sono in `RES` dentro `site/forms.js`.
Le pagine non mostrano più la barra del prototipo, le note gialle né gli avvisi nei moduli: l'elenco di cosa confermare o
fornire, pagina per pagina, è in [`sorgenti/sito/note-da-validare.md`](sorgenti/sito/note-da-validare.md).

## Pagine

| Sezione | Pagine |
| --- | --- |
| Home | `/` (scena 3D) |
| Azienda | `/azienda`, `/azienda/chi-siamo`, `/azienda/mission-e-vision`, `/azienda/partners`, `/azienda/news` e tre articoli in `/azienda/news/…` |
| Servizi | `/servizi`, `/servizi/logistica-e-deposito-merci`, `/servizi/consulenza-logistica`, `/servizi/logistica-in-outsourcing`, `/servizi/software-ai-per-la-logistica`, `/servizi/logistica-per-ecommerce` |
| LogisticLab | `/logistic-lab`, `/logistic-lab/corsi` (corsi per magazzinieri e addetti alla logistica di magazzino) |
| Contatti | `/contatti`, `/contatti/dove-siamo`, `/contatti/lavora-con-noi` |
| Campagne | Google Ads: `/campagne/outsourcing`, `/campagne/ecommerce`, `/campagne/deposito-merci`, `/campagne/consulenza-logistica`, `/campagne/software-magazzino`, `/campagne/corsi-logisticlab`. LinkedIn: `/campagne/food-beverage`. Indeed e Meta: `/campagne/lavora-con-noi`. Sono landing senza menu, per gli annunci: dal sito si arriva solo a outsourcing, dal piè di pagina, e a food-beverage, dai settori in home; le altre si aprono dal loro indirizzo |

## Landing per Google Ads

Il kit delle campagne è in [`sorgenti/campagne-google-ads.md`](sorgenti/campagne-google-ads.md): per ogni
landing ci sono gruppi di annunci, parole chiave, parole escluse, titoli e descrizioni degli annunci e
cosa preparare prima di accenderle (moduli collegati, banner cookie, tag Google, conversioni).

- **Titolo per parola chiave.** Con `?kw=` la landing mostra il titolo del gruppo di annunci, per esempio
  `/campagne/deposito-merci?kw=verona` o `/campagne/outsourcing?kw=facchinaggio`; per città e regioni
  sceglie anche la zona nel modulo. Valgono solo le varianti previste in `mk_site.py`; le altre lasciano
  il titolo normale.
- **Provenienza del clic.** `gclid`, `gbraid`, `wbraid`, parametri UTM e `kw` si aggiungono all'evento del
  modulo in `dataLayer`. Con il consenso «Marketing» restano in memoria per la visita (sessionStorage);
  senza, valgono solo sulla pagina di arrivo.
- **Conversioni.** Ogni richiesta commerciale completata manda `generate_lead`, ogni richiesta sui corsi
  `richiesta_corso`, ogni clic sul numero `click_to_call`. Gli ID delle conversioni Google Ads vanno in
  `window.L83_ADS` (`assets/site.js`): `lead`, `corso` e `call`.
- **Barra su telefono.** In basso compaiono «Chiama» e il pulsante della richiesta quando l'intestazione
  è passata e il modulo non è sullo schermo.

## Banner cookie

Ogni pagina ha un banner cookie sullo stile di iubenda, scritto seguendo le linee guida del Garante Privacy
(giugno 2021), con Google Consent Mode v2:

- alla prima visita compare il banner con «Accetta», «Rifiuta» (con lo stesso aspetto) e «Personalizza»;
  la X chiude il banner e lascia attivi solo i cookie tecnici, come «Rifiuta»;
- «Personalizza» apre le preferenze: Necessari (sempre attivi), Misurazione (Google Analytics 4),
  Marketing (Google Ads);
- la scelta vale 6 mesi (cookie tecnico `l83_consent`), poi il banner ricompare; «Preferenze cookie» nel
  piè di pagina lo riapre in ogni momento;
- nel `<head>`, prima di qualsiasi tag, Consent Mode parte con tutto negato e applica subito la scelta
  salvata; ogni nuova scelta aggiorna il consenso e manda l'evento `consent_update` in `dataLayer`.

In home il banner aspetta la fine della schermata di caricamento del 3D. Dopo la scelta (Accetta,
Rifiuta o X) resta in basso a sinistra uno scudo con il biscotto che riapre le preferenze.

Il codice è in `assets/consent.js` (stile in `assets/site.css`). Prima della pubblicazione: indicare
l'indirizzo della cookie policy (oggi il banner porta alla privacy policy iubenda) e tenere le categorie
allineate ai servizi davvero installati. Se Logi83 attiva la Cookie Solution di iubenda, che conserva
anche il registro dei consensi, il banner si sostituisce con il codice del pannello iubenda.

I vecchi indirizzi del prototipo a pagina singola (`/#lp-outsourcing`, `/#lp-food`, `/#lp-ecommerce`,
`/#lp-lavora`) portano alle landing in `/campagne/`. Le pagine inesistenti mostrano `404.html`.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `index.html` | La home, codice della scena 3D compreso |
| `azienda/`, `servizi/`, `logistic-lab/`, `contatti/`, `campagne/`, `404.html` | Le altre pagine, HTML statico |
| `assets/site.css` | Stile comune a tutte le pagine |
| `assets/site.js` | Menu a tendina, menu mobile, animazioni allo scorrimento, mappa e filtri delle news, tracciamento delle campagne, barra delle landing su telefono e freccia per tornare su (in home riporta all'inizio dei contenuti sotto il 3D) |
| `assets/forms.js` | Moduli a passi (analisi, preventivi, corsi, contatti, candidature): non inviano nulla |
| `assets/consent.js` | Banner cookie e preferenze, con Google Consent Mode v2 |
| `js/three.min.js` | three.js r149, caricato dalla schermata di caricamento |
| `3d/scene.bgz` (`scene.bin`) | Geometria del magazzino compressa con meshoptimizer (+ gzip), carrello animato, sonda di luce |
| `3d/scene.json` | Materiali, gruppi di disegno, scheletro del carrello |
| `3d/lm/` | Lightmap calcolate con Cycles: 4096 px per i computer, 2048 px per telefoni e tablet |
| `3d/tex/` | Texture dei materiali (cartoni, legno, pavimento, insegne) |
| `f/d/000.webp`, `f/m/000.webp` | Immagine renderizzata mostrata al posto del 3D sui dispositivi troppo lenti |
| `img/foto/` | Le foto delle pagine, ognuna in 4 larghezze (480, 768, 1024 e 1536 px): il browser scarica quella adatta allo schermo |
| `img/loghi/` | Loghi delle certificazioni e dei partner |
| `img/italia.svg` | Mappa dell'Italia per le sedi, dai confini regionali ISTAT 2024 generalizzati (licenza CC BY 3.0 IT), generata da `sorgenti/sito/make_map.py`; le sedi e i collegamenti con Prato li disegna `assets/site.js` |
| `questionario/` | Questionario per il nuovo sito (le risposte si salvano solo nella versione su Claude) |
| `sorgenti/sito/` | Template e script che generano il sito (`baked_scene.js` è la scena, `mk_site.py` le pagine, `site/` stile e script comuni, `test/` i controlli) |
| `sorgenti/rendering/` | Script Blender: scena, rendering Cycles, bake delle luci (`lm_*.py`), esportazione per il web. `fixes.py` rifà l'insegna (pannello pieno sui pilastri) e le cabine dei TIR; `props.py` ha il muletto con montante a tre sezioni; `mhuman.py` gli operatori; `run_rebuild.sh` rifà preparazione, bake ed esportazione |

## Come funziona la scena

**Telefoni e schermi verticali.** Le schede delle quattro fasi non scorrono sopra la scena: in basso c'è una
didascalia compatta (numero e nome della fase, titolo, barra di avanzamento) che cambia solo al cambio di fase,
e le schede restano nella pagina per i lettori di schermo. La telecamera inquadra il pallet al centro dello
spazio sopra la didascalia. Sui telefoni la scena usa al massimo 1,5× di risoluzione e ombre a 1024 px; su
iPhone e iPad conserva l'ultimo fotogramma, così non si svuota quando la barra di Safari compare o sparisce.
Su telefono in orizzontale e sugli schermi bassi le schede sono compatte, a sinistra, e il pallet resta a destra.

La luce non è calcolata dal browser. In Blender, con il motore di path tracing Cycles, si calcolano
sole, cielo, rimbalzi della luce e ombre morbide di tutto il magazzino fermo, e si salvano in
texture (lightmap). Il browser con three.js disegna la geometria con quelle texture: l'aspetto è
quello dei rendering, ma la scena è vera 3D e gira in tempo reale. Si muove solo il carrello con il
pallet: lo illuminano il sole, una sonda di luce presa dalla stessa scena e la sua ombra, e il sole
si spegne quando passa nell'ombra delle scaffalature. La resa dei colori è la stessa dei rendering
(Khronos PBR Neutral).

La schermata di caricamento non mostra percentuali: il logo Logi83 si materializza man mano che la scena
si carica (prima il contorno, poi il riempimento che sale con una linea di scansione, poi le lettere).
Prepara tutto prima di mostrare la pagina:

1. **Verifica della scheda grafica**: senza WebGL 2, con rendering software o con il risparmio
   dati attivo si mostra subito l'immagine renderizzata. Sui computer con memoria sufficiente si
   scaricano le lightmap a 4096 px, altrimenti quelle a 2048 px.
2. **Download** di motore 3D, geometria, lightmap e texture, con l'avanzamento reale dei byte.
3. **Preparazione della scena**: decompressione della geometria e caricamento delle texture in GPU.
4. **Compilazione degli shader** e un primo disegno di ogni inquadratura, così non ci sono
   scatti la prima volta che si arriva in una zona.
5. **Test di fluidità**: la scena viene disegnata percorrendo tutta la storia e si misura il tempo
   di ogni fotogramma. Si parte dalla nitidezza massima (densità di pixel 2, cioè 4K su uno
   schermo 4K) e si scende finché il dispositivo resta sopra i 55 fotogrammi al secondo circa. Se nemmeno il
   livello più basso è fluido, al posto del 3D resta l'immagine renderizzata.

Durante la navigazione la scena si disegna solo quando è visibile e solo mentre la camera si muove:
da ferma non consuma nulla. Se i tempi peggiorano scende di un livello da sola.

Parametri di prova nell'indirizzo: `?q=0` (livello più alto), `?q=3`, `?q=still` (immagine fissa),
`?lm=2048` o `?lm=4096` (risoluzione delle lightmap), `?gpu=1` (ignora il controllo sul rendering
software). In console, `__scene()` mostra livello, tempi misurati, triangoli e chiamate di disegno.

## Come si genera il sito

Dalla cartella degli script:

1. `transform.py`: dal template `src.before-prerender.html` crea `src.html`.
2. `build_proto.py`: aggiunge la scena 3D e crea `single.html`, la home completa in un unico file.
3. `mk_site.py`: da `single.html` crea la home multipagina e genera tutte le altre pagine con
   intestazione, menu, piè di pagina, stile (`site/pages.css`) e script comuni (`site/site.js`,
   `site/forms.js`). Contenuti, menu e testi delle pagine sono in questo file. Prepara anche le foto: dagli originali
   in `foto/` crea le versioni in 4 larghezze e sceglie per ognuna il punto da tenere al centro quando la cornice la ritaglia.

I controlli in `test/` usano Playwright: `serve.py` simula gli indirizzi puliti di Vercel,
`test.js` apre ogni pagina su computer e telefono e cerca errori, link rotti, id duplicati e
contenuti che escono dallo schermo.

## Pubblicazione

Sito statico, nessun build: Vercel serve la cartella principale. `vercel.json` aggiunge
`noindex` a tutte le pagine; `sorgenti/` è esclusa dal deploy con `.vercelignore`.
