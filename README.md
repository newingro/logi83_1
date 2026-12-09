# Logi83 — prototipo del nuovo sito

Prototipo di design del nuovo sito di Logi83: home con una scena 3D in tempo reale (three.js) che
segue un pallet dal ricevimento alla spedizione mentre si scorre, sezioni della home e quattro landing
page (outsourcing, food & beverage, e-commerce, lavora con noi). Non è il sito pubblicato:
i moduli non inviano nulla e le immagini sono rendering di un magazzino tipo.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `index.html` | Il prototipo (home + landing, navigazione con `#`), scena 3D compresa |
| `js/three.min.js` | three.js r149, caricato dalla schermata di caricamento |
| `f/d/000.webp`, `f/m/000.webp` | Immagine renderizzata mostrata al posto del 3D sui dispositivi troppo lenti |
| `img/` | Rendering usati nelle sezioni e nelle landing |
| `questionario/` | Questionario per il nuovo sito (le risposte si salvano solo nella versione su Claude) |
| `sorgenti/sito/` | Template e script che generano `index.html` (`new_scene.js` è la scena) |
| `sorgenti/rendering/` | Scena Blender e script Cycles usati per le immagini di `img/` e `f/` |

## Come funziona la scena

La scena gira nel browser con three.js: geometrie raggruppate (poche chiamate di disegno),
pallet e colli instanziati, luce ambientale da una stanza virtuale, ombre di un sole, nessun video.

La schermata di caricamento prepara tutto prima di mostrare la pagina:

1. **Verifica della scheda grafica**: senza WebGL 2, con rendering software o con il risparmio
   dati attivo si mostra subito l'immagine renderizzata.
2. **Caricamento del motore 3D** (three.js, con l'avanzamento reale dei byte).
3. **Costruzione del magazzino**: materiali, edifici, scaffalature, mezzi e persone.
4. **Compilazione degli shader** e un primo disegno di ogni inquadratura, così non ci sono
   scatti la prima volta che si arriva in una zona.
5. **Test di fluidità**: la scena viene disegnata percorrendo tutta la storia e si misura il tempo
   di ogni fotogramma. Si parte dalla nitidezza massima (densità di pixel 2, cioè 4K su uno
   schermo 4K) e si scende finché il dispositivo resta sopra i 55 fotogrammi al secondo circa. Se nemmeno il
   livello più basso è fluido, al posto del 3D resta l'immagine renderizzata.

Durante la navigazione la scena si disegna solo quando è visibile; da ferma passa a 30
fotogrammi al secondo, e se i tempi peggiorano scende di un livello da sola.

Parametri di prova nell'indirizzo: `?q=0` (livello più alto), `?q=3`, `?q=still` (immagine fissa),
`?gpu=1` (ignora il controllo sul rendering software). In console, `__scene()` mostra livello,
tempi misurati e chiamate di disegno.

## Pubblicazione

Sito statico, nessun build: Vercel serve la cartella principale. `vercel.json` aggiunge
`noindex` a tutte le pagine; `sorgenti/` è esclusa dal deploy con `.vercelignore`.
