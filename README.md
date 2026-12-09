# Logi83 — prototipo del nuovo sito

Prototipo di design del nuovo sito di Logi83: home con scena 3D renderizzata che segue un pallet
dal ricevimento alla spedizione, sezioni della home e quattro landing page
(outsourcing, food & beverage, e-commerce, lavora con noi). Non è il sito pubblicato:
i moduli non inviano nulla e le immagini sono rendering di un magazzino tipo.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `index.html` | Il prototipo (home + landing, navigazione con `#`) |
| `f/d/`, `f/m/` | Fotogrammi della scena per desktop (1440×810) e mobile (720×1280) |
| `img/` | Rendering usati nelle sezioni e nelle landing |
| `questionario/` | Questionario per il nuovo sito (le risposte si salvano solo nella versione su Claude) |
| `sorgenti/sito/` | Template e script che generano `index.html` |
| `sorgenti/rendering/` | Scena Blender, modelli, script di rendering (Cycles) |

## Pubblicazione

Sito statico, nessun build: Vercel serve la cartella principale. `vercel.json` aggiunge
`noindex` a tutte le pagine; `sorgenti/` è esclusa dal deploy con `.vercelignore`.
