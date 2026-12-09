# Logi83 — prototipo del nuovo sito

Prototipo di design del nuovo sito di Logi83: home con una scena 3D renderizzata che segue un pallet
dal ricevimento alla spedizione mentre si scorre, sezioni della home e quattro landing page
(outsourcing, food & beverage, e-commerce, lavora con noi). Non è il sito pubblicato:
i moduli non inviano nulla e le immagini sono rendering di un magazzino tipo.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `index.html` | Il prototipo (home + landing, navigazione con `#`) |
| `v/` | Scena della home: un video per desktop (1280×720) e uno per mobile (720×1280), MP4 H.264 con WebM VP9 di riserva, più l'indice dei fotogrammi (`.json`) |
| `f/d/000.webp`, `f/m/000.webp` | Primo fotogramma, mostrato mentre il video si carica |
| `img/` | Rendering usati nelle sezioni e nelle landing |
| `questionario/` | Questionario per il nuovo sito (le risposte si salvano solo nella versione su Claude) |
| `sorgenti/sito/` | Template e script che generano `index.html` |
| `sorgenti/rendering/` | Scena Blender, modelli, campioni dell'animazione, script di rendering (Cycles) |
| `sorgenti/video/` | Script che uniscono i fotogrammi, aggiungono gli intermedi e codificano i video |

## Come funziona la scena

1. La scena è renderizzata offline con Cycles: fotogrammi veri ovunque la telecamera si sposta
   più di circa 30 px tra un'immagine e l'altra.
2. Tra due fotogrammi veri si aggiungono immagini intermedie con il flusso ottico, finché il
   movimento resta sotto i 14 px per fotogramma.
3. La pagina scarica il video una volta sola (schermata di caricamento con avanzamento),
   poi lo scorrimento sposta il video al fotogramma giusto. Quando ci si ferma, la scena si
   assesta sempre su un fotogramma vero.

Per rigenerare i video (da `sorgenti/video/`):

```bash
STEP=14 CRF=30 VCRF=44 SCALE=1280:720 python3 build_video.py d ../../v
STEP=14 CRF=30 VCRF=44 python3 build_video.py m ../../v
```

## Pubblicazione

Sito statico, nessun build: Vercel serve la cartella principale. `vercel.json` aggiunge
`noindex` a tutte le pagine; `sorgenti/` è esclusa dal deploy con `.vercelignore`.
