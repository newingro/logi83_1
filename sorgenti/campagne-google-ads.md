# Campagne Google Ads: kit pronto da caricare

Generato da `mk_site.py`. Ogni campagna porta a una landing page in `/campagne/`; ogni gruppo di annunci apre la stessa pagina con `?kw=`, che cambia il titolo (e, dove serve, la zona già scelta nel modulo) per riprendere le parole cercate.

Il dominio qui sotto è quello del prototipo: sostituitelo con quello definitivo prima di pubblicare gli annunci.

## Prima di accendere le campagne

1. **Collegare i moduli.** Oggi i moduli mostrano tutto il percorso ma non inviano nulla: destinatari e CRM sono in `RES` dentro `assets/forms.js`.
2. **Consenso ai cookie.** Il banner c'è già (`assets/consent.js`) e imposta Google Consent Mode v2: tutto negato finché l'utente non sceglie, poi `analytics_storage` segue «Misurazione» e `ad_storage`, `ad_user_data`, `ad_personalization` seguono «Marketing». Ogni scelta manda anche l'evento `consent_update` in `dataLayer`.
3. **Tag Google.** Installare il tag Google (gtag.js o Google Tag Manager) con l'ID dell'account Ads e di GA4, **dopo** lo script del consenso nel `<head>`. Scegliere tra Consent Mode di base (i tag partono solo dopo il consenso) e avanzata (senza consenso inviano solo segnali senza cookie). Il sito invia già gli eventi in `dataLayer`.
4. **Conversioni.** Creare in Google Ads due azioni di conversione e incollarne gli ID in `window.L83_ADS` (in `assets/site.js`):
   - `lead`: «Richiesta dal modulo», scatta con l'evento `generate_lead`, a ogni richiesta commerciale completata (commessa, e-commerce, spazi, consulenza, demo);
   - `corso`: «Richiesta informazioni corsi», scatta con l'evento `richiesta_corso` (landing dei corsi; il parametro `chi` dice se è un'azienda, un lavoratore o chi cerca lavoro);
   - `call`: «Clic sul numero di telefono», scatta con l'evento `click_to_call`.
   In alternativa, importare in Google Ads gli eventi chiave `generate_lead` e `click_to_call` da GA4.
5. **Tracciamento.** Lasciare attivo il tagging automatico (gclid) e impostare a livello di account il suffisso dell'URL finale:

   ```
   utm_source=google&utm_medium=cpc&utm_campaign={campaignid}&utm_content={adgroupid}&utm_term={keyword}
   ```

   Il sito aggiunge gclid, parametri UTM e `kw` all'evento del modulo. Con il consenso «Marketing» li conserva per tutta la visita; senza, solo sulla pagina di arrivo.
6. **Indicizzazione.** Le landing restano `noindex`: vanno bene per gli annunci, non compaiono nei risultati organici.

## Parole chiave escluse per tutte le campagne

lavoro, offerte di lavoro, lavora con noi, assunzioni, stipendio, corso, corsi, tesi, pdf, significato, cos'è, wikipedia, gratis, self storage, box auto, usato, scaffalature usate, capannone in vendita

## Campagna «Logistica in outsourcing»

- **Landing:** [/campagne/outsourcing](https://logi83-prototipo.vercel.app/campagne/outsourcing)
- **Titolo della pagina:** Esternalizzate il magazzino a chi ne gestisce più di 50 in Italia
- **Pulsante:** Richiedi l'analisi

### Gruppi di annunci

Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.

| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |
|---|---|---|---|
| logistica-outsourcing | `/campagne/outsourcing?kw=logistica-outsourcing` | Logistica in outsourcing: il vostro magazzino gestito da chi ne gestisce più di 50 | logistica in outsourcing, outsourcing logistico, logistica outsourcing |
| esternalizzare-magazzino | `/campagne/outsourcing?kw=esternalizzare-magazzino` | Esternalizzare il magazzino conviene? Ve lo diciamo con un'analisi gratuita | esternalizzare magazzino, esternalizzazione magazzino, esternalizzare la logistica |
| gestione-magazzino | `/campagne/outsourcing?kw=gestione-magazzino` | Gestione del magazzino in outsourcing, misurata su oltre 30 KPI | gestione magazzino in outsourcing, gestione magazzino conto terzi, operatore logistico |
| facchinaggio | `/campagne/outsourcing?kw=facchinaggio` | Facchinaggio e logistica di magazzino, con personale formato e KPI concordati | facchinaggio industriale, servizi di facchinaggio, facchinaggio magazzino |
| toscana | `/campagne/outsourcing?kw=toscana` | Logistica in outsourcing in Toscana: il vostro magazzino gestito da Logi83 | logistica in outsourcing toscana, operatore logistico toscana |
| veneto | `/campagne/outsourcing?kw=veneto` | Logistica in outsourcing in Veneto: il vostro magazzino gestito da Logi83 | logistica in outsourcing veneto, operatore logistico veneto |
| lombardia | `/campagne/outsourcing?kw=lombardia` | Logistica in outsourcing in Lombardia: il vostro magazzino gestito da Logi83 | logistica in outsourcing lombardia, operatore logistico lombardia |
| emilia-romagna | `/campagne/outsourcing?kw=emilia-romagna` | Logistica in outsourcing in Emilia-Romagna: il vostro magazzino gestito da Logi83 | logistica in outsourcing emilia romagna, operatore logistico emilia romagna |
| marche | `/campagne/outsourcing?kw=marche` | Logistica in outsourcing nelle Marche: il vostro magazzino gestito da Logi83 | logistica in outsourcing marche, operatore logistico marche |
| liguria | `/campagne/outsourcing?kw=liguria` | Logistica in outsourcing in Liguria: il vostro magazzino gestito da Logi83 | logistica in outsourcing liguria, operatore logistico liguria |

**Esclusioni in più:** nessuna

### Annuncio adattabile della rete di ricerca

**Titoli** (max 30 caratteri):

1. Logistica in outsourcing (24)
2. Esternalizzate il magazzino (27)
3. Analisi gratuita del magazzino (30)
4. Oltre 50 magazzini gestiti (26)
5. 600 persone e 450 mezzi (23)
6. Certificazione ISO 9001:2015 (28)
7. Servizio misurato su 30+ KPI (28)
8. Un solo referente (17)
9. Logi83, logistica dal 2007 (26)
10. Facchinaggio e magazzino (24)

**Descrizioni** (max 90 caratteri):

1. Gestiamo più di 50 magazzini in Italia. Per il vostro, analisi di fattibilità gratuita. (87)
2. Commessa con KPI concordati e report periodici: sapete quanto costa ogni attività. (82)
3. Personale dedicato e formato. Magazzino, facchinaggio e trasporti, un solo referente. (85)
4. Diteci volumi e spazi: vi diciamo se e quanto conviene esternalizzare il magazzino. (83)

**Estensioni:** chiamata +39 0574 19 40340; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).

## Campagna «Logistica e-commerce»

- **Landing:** [/campagne/ecommerce](https://logi83-prototipo.vercel.app/campagne/ecommerce)
- **Titolo della pagina:** Logistica per e-commerce: gestiamo, personalizziamo e spediamo i vostri ordini
- **Pulsante:** Chiedi un preventivo

### Gruppi di annunci

Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.

| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |
|---|---|---|---|
| logistica-ecommerce | `/campagne/ecommerce?kw=logistica-ecommerce` | Logistica per e-commerce: stocchiamo, imballiamo e spediamo i vostri ordini | logistica ecommerce, logistica e-commerce, logistica per ecommerce |
| fulfillment | `/campagne/ecommerce?kw=fulfillment` | Fulfillment per e-commerce: dal vostro shop al pacco pronto per il corriere | fulfillment ecommerce, servizio fulfillment, ecommerce fulfillment italia |
| magazzino-ecommerce | `/campagne/ecommerce?kw=magazzino-ecommerce` | Magazzino per e-commerce: ordini preparati e spediti ogni giorno | magazzino ecommerce, magazzino per ecommerce, gestione ordini ecommerce |
| confezioni-personalizzate | `/campagne/ecommerce?kw=confezioni-personalizzate` | Confezioni personalizzate con il vostro marchio, ordine per ordine | packaging personalizzato ecommerce, confezioni personalizzate ecommerce |
| resi | `/campagne/ecommerce?kw=resi` | Logistica e-commerce con gestione dei resi e rimessa a stock | gestione resi ecommerce, logistica resi ecommerce, reverse logistics ecommerce |

**Esclusioni in più:** amazon lavoro, corriere espresso tariffe

### Annuncio adattabile della rete di ricerca

**Titoli** (max 30 caratteri):

1. Logistica per e-commerce (24)
2. Fulfillment per il vostro shop (30)
3. Stoccaggio, picking e imballo (29)
4. Confezioni con il vostro logo (29)
5. Gestione dei resi (17)
6. Collegati al vostro shop (24)
7. Ordini spediti ogni giorno (26)
8. Chiedi un preventivo (20)

**Descrizioni** (max 90 caratteri):

1. Dallo stoccaggio al pacco pronto per il corriere, collegati al vostro shop. (75)
2. Imballi e confezioni personalizzate con il vostro marchio, ordine per ordine. (77)
3. Gestione dei resi e rimessa a stock. Voi pensate a vendere, al resto pensiamo noi. (82)

**Estensioni:** chiamata +39 0574 19 40340; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).

## Campagna «Deposito merci»

- **Landing:** [/campagne/deposito-merci](https://logi83-prototipo.vercel.app/campagne/deposito-merci)
- **Titolo della pagina:** Deposito merci e magazzino conto terzi a Mantova, Verona, Arezzo e Firenze
- **Pulsante:** Richiedi spazi

### Gruppi di annunci

Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.

| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |
|---|---|---|---|
| conto-terzi | `/campagne/deposito-merci?kw=conto-terzi` | Magazzino conto terzi: spazi, persone e controllo di ogni pallet | magazzino conto terzi, logistica conto terzi, stoccaggio conto terzi |
| deposito-merci | `/campagne/deposito-merci?kw=deposito-merci` | Deposito merci: spazi e servizi per la vostra merce, dove vi servono | deposito merci, deposito merci conto terzi, affitto spazi magazzino |
| stoccaggio | `/campagne/deposito-merci?kw=stoccaggio` | Stoccaggio merci in deposito, con ogni movimento nel vostro WMS | stoccaggio merci, stoccaggio pallet, servizio di stoccaggio merci |
| mantova | `/campagne/deposito-merci?kw=mantova` | Deposito merci a Mantova: spazi e servizi per la vostra merce | deposito merci mantova, magazzino conto terzi mantova, stoccaggio merci mantova |
| verona | `/campagne/deposito-merci?kw=verona` | Deposito merci a Verona: spazi e servizi per la vostra merce | deposito merci verona, magazzino conto terzi verona, stoccaggio merci verona |
| arezzo | `/campagne/deposito-merci?kw=arezzo` | Deposito merci ad Arezzo: spazi e servizi per la vostra merce | deposito merci arezzo, magazzino conto terzi arezzo, stoccaggio merci arezzo |
| firenze | `/campagne/deposito-merci?kw=firenze` | Deposito merci a Firenze: spazi e servizi per la vostra merce | deposito merci firenze, magazzino conto terzi firenze, stoccaggio merci firenze |

**Esclusioni in più:** deposito bagagli, deposito cauzionale, mobili trasloco privati

### Annuncio adattabile della rete di ricerca

**Titoli** (max 30 caratteri):

1. Deposito merci conto terzi (26)
2. Magazzino conto terzi (21)
3. Spazi a Mantova e Verona (24)
4. Spazi ad Arezzo e Firenze (25)
5. Ogni pallet nel vostro WMS (26)
6. Anche facchinaggio e trasporto (30)
7. Oltre 50 magazzini gestiti (26)
8. Richiedi spazi (14)

**Descrizioni** (max 90 caratteri):

1. Superfici dedicate a Mantova, Verona, Arezzo e Firenze. Diteci che merce e per quanto. (86)
2. Ricevimento, ubicazioni e inventari allineati al vostro WMS, con report periodici. (82)
3. Oltre allo spazio: picking, facchinaggio e trasporto, con un solo referente. (76)

**Estensioni:** chiamata +39 0574 19 40340; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).

## Campagna «Consulenza logistica»

- **Landing:** [/campagne/consulenza-logistica](https://logi83-prototipo.vercel.app/campagne/consulenza-logistica)
- **Titolo della pagina:** Consulenza logistica per un magazzino più efficiente
- **Pulsante:** Richiedi una consulenza

### Gruppi di annunci

Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.

| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |
|---|---|---|---|
| consulenza-logistica | `/campagne/consulenza-logistica?kw=consulenza-logistica` | Consulenza logistica: analisi, progetto e KPI del vostro magazzino | consulenza logistica, consulente logistico, consulenza logistica magazzino |
| ottimizzazione-magazzino | `/campagne/consulenza-logistica?kw=ottimizzazione-magazzino` | Ottimizzazione del magazzino: percorsi più brevi e costi sotto controllo | ottimizzazione magazzino, riorganizzazione magazzino, efficienza magazzino |
| layout-magazzino | `/campagne/consulenza-logistica?kw=layout-magazzino` | Layout del magazzino: riorganizziamo aree, scaffalature e ubicazioni | layout magazzino, progettazione magazzino, progettazione layout magazzino |
| kpi-magazzino | `/campagne/consulenza-logistica?kw=kpi-magazzino` | KPI di magazzino: gli indicatori giusti per misurare e migliorare | kpi magazzino, indicatori di performance magazzino, kpi logistica |

**Esclusioni in più:** nessuna

### Annuncio adattabile della rete di ricerca

**Titoli** (max 30 caratteri):

1. Consulenza logistica (20)
2. Ottimizzazione del magazzino (28)
3. Layout e ubicazioni (19)
4. KPI di magazzino su misura (26)
5. Gestiamo oltre 50 magazzini (27)
6. Richiedi una consulenza (23)

**Descrizioni** (max 90 caratteri):

1. Analizziamo flussi, spazi e processi e progettiamo un magazzino che costa meno. (79)
2. Layout, ubicazioni, segmentazione ABC-FMR e KPI per misurare i risultati. (73)
3. In un'azienda produttiva: +33% di efficienza operativa in 12 mesi. (66)

**Estensioni:** chiamata +39 0574 19 40340; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).

## Campagna «Software pianificazione»

- **Landing:** [/campagne/software-magazzino](https://logi83-prototipo.vercel.app/campagne/software-magazzino)
- **Titolo della pagina:** Software AI per pianificare persone e attività in magazzino
- **Pulsante:** Richiedi una demo

### Gruppi di annunci

Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.

| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |
|---|---|---|---|
| pianificazione-magazzino | `/campagne/software-magazzino?kw=pianificazione-magazzino` | Pianificazione del magazzino: persone e attività in un solo piano | software pianificazione magazzino, pianificazione attività magazzino, pianificazione personale magazzino |
| turni-magazzino | `/campagne/software-magazzino?kw=turni-magazzino` | Pianificazione dei turni di magazzino con l'intelligenza artificiale | software turni magazzino, pianificazione turni magazzino, turni magazzino software |
| intelligenza-artificiale | `/campagne/software-magazzino?kw=intelligenza-artificiale` | Intelligenza artificiale per il magazzino: un solo piano per persone e attività | intelligenza artificiale magazzino, software logistica intelligenza artificiale, ai per la logistica |

**Esclusioni in più:** download, crack, excel gratis, open source

### Annuncio adattabile della rete di ricerca

**Titoli** (max 30 caratteri):

1. Software per il magazzino (25)
2. Pianifica persone e attività (28)
3. Turni di magazzino con l'AI (27)
4. Si collega al vostro WMS (24)
5. Nessuna migrazione dei dati (27)
6. ERP, WMS, HR ed e-commerce (26)
7. Richiedi una demo (17)

**Descrizioni** (max 90 caratteri):

1. Legge i dati di ERP, WMS, gestionale HR ed e-commerce e propone il piano di lavoro. (83)
2. Non sostituisce i vostri sistemi: lavora sopra di loro. Richiedete una demo. (76)

**Estensioni:** chiamata +39 0574 19 40340; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).

## Campagna «Corsi LogisticLab»

- **Landing:** [/campagne/corsi-logisticlab](https://logi83-prototipo.vercel.app/campagne/corsi-logisticlab)
- **Titolo della pagina:** Corsi per magazzinieri e addetti alla logistica di magazzino
- **Pulsante:** Richiedi informazioni

### Gruppi di annunci

Parole chiave a corrispondenza a frase e esatta; la corrispondenza generica solo dopo qualche settimana di dati.

| Gruppo | URL finale | Titolo mostrato sulla pagina | Parole chiave |
|---|---|---|---|
| corsi-magazzinieri | `/campagne/corsi-logisticlab?kw=corsi-magazzinieri` | Corsi per magazzinieri: sicurezza, mezzi e procedure, in aula e in magazzino | corso magazziniere, corsi per magazzinieri, corso addetto magazzino |
| formazione-magazzino | `/campagne/corsi-logisticlab?kw=formazione-magazzino` | Formazione per il personale di magazzino, con un percorso per ogni ruolo | formazione magazzinieri, formazione personale magazzino, formazione logistica aziende |
| sicurezza-magazzino | `/campagne/corsi-logisticlab?kw=sicurezza-magazzino` | Corso sicurezza in magazzino: rischi, protezioni e comportamenti corretti | corso sicurezza magazzino, formazione sicurezza magazzino, sicurezza in magazzino corso |
| carrelli-elevatori | `/campagne/corsi-logisticlab?kw=carrelli-elevatori` | Corso carrelli elevatori: teoria e pratica per condurli in sicurezza | corso carrelli elevatori, corso carrellisti, formazione carrellisti |
| picking | `/campagne/corsi-logisticlab?kw=picking` | Corso picking e preparazione ordini: prelievi precisi e veloci | corso picking, formazione picking magazzino, corso preparazione ordini |
| capisquadra | `/campagne/corsi-logisticlab?kw=capisquadra` | Corso per capisquadra di magazzino: turni, KPI e qualità | corso capo magazzino, corso caposquadra magazzino, formazione responsabile magazzino |

**Attenzione:** catalogo, durate, attestati e sedi dei corsi non sono ancora confermati. Parole come «patentino» o «abilitazione» restano escluse finché Logi83 non conferma che i corsi carrellisti rilasciano l'attestato di abilitazione previsto dall'Accordo Stato-Regioni.

**Esclusioni comuni da non usare in questa campagna:** corso, corsi

**Esclusioni in più:** patentino, abilitazione, online, gratuito, regione, disoccupati, garanzia giovani

### Annuncio adattabile della rete di ricerca

**Titoli** (max 30 caratteri):

1. Corsi per magazzinieri (22)
2. Formazione per il magazzino (27)
3. Sicurezza in magazzino (22)
4. Corso carrelli elevatori (24)
5. Picking e preparazione ordini (29)
6. Aula e pratica in magazzino (27)
7. Piccoli gruppi (14)
8. LogisticLab di Logi83 (21)
9. Richiedi informazioni (21)

**Descrizioni** (max 90 caratteri):

1. Cinque percorsi per ruolo: sicurezza, carrelli, picking, spedizioni e coordinamento. (84)
2. Teoria in aula e pratica in magazzino, in piccoli gruppi. Diteci quante persone formare. (88)
3. LogisticLab è il progetto di Logi83 per la formazione e la sicurezza in magazzino. (82)

**Estensioni:** chiamata +39 0574 19 40340; sitelink «Servizi» (/servizi), «Dove siamo» (/contatti/dove-siamo), «Chi siamo» (/azienda).

## Fuori da Google Ads

- `/campagne/food-beverage` è pensata per LinkedIn Ads (direttori supply chain del Food & Beverage).
- `/campagne/lavora-con-noi` è pensata per Indeed e Meta (candidature per il magazzino).
