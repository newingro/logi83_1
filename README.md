# Logi83 — prototipo del nuovo sito

Prototipo di design del nuovo sito di Logi83: home con una scena 3D in tempo reale (three.js, luce calcolata con Cycles) che
segue un pallet dal ricevimento alla spedizione mentre si scorre, sezioni della home e quattro landing
page (outsourcing, food & beverage, e-commerce, lavora con noi). Non è il sito pubblicato:
i moduli non inviano nulla e le immagini sono rendering di un magazzino tipo.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `index.html` | Il prototipo (home + landing, navigazione con `#`), codice della scena 3D compreso |
| `js/three.min.js` | three.js r149, caricato dalla schermata di caricamento |
| `3d/scene.bgz` (`scene.bin`) | Geometria del magazzino compressa con meshoptimizer (+ gzip), carrello animato, sonda di luce |
| `3d/scene.json` | Materiali, gruppi di disegno, scheletro del carrello |
| `3d/lm/` | Lightmap calcolate con Cycles: 4096 px per i computer, 2048 px per telefoni e tablet |
| `3d/tex/` | Texture dei materiali (cartoni, legno, pavimento, insegne) |
| `f/d/000.webp`, `f/m/000.webp` | Immagine renderizzata mostrata al posto del 3D sui dispositivi troppo lenti |
| `img/` | Rendering usati nelle sezioni e nelle landing |
| `questionario/` | Questionario per il nuovo sito (le risposte si salvano solo nella versione su Claude) |
| `sorgenti/sito/` | Template e script che generano `index.html` (`baked_scene.js` è la scena) |
| `sorgenti/rendering/` | Script Blender: scena, rendering Cycles, bake delle luci (`lm_*.py`), esportazione per il web |

## Come funziona la scena

La luce non è calcolata dal browser. In Blender, con il motore di path tracing Cycles, si calcolano
sole, cielo, rimbalzi della luce e ombre morbide di tutto il magazzino fermo, e si salvano in
texture (lightmap). Il browser con three.js disegna la geometria con quelle texture: l'aspetto è
quello dei rendering, ma la scena è vera 3D e gira in tempo reale. Si muove solo il carrello con il
pallet: lo illuminano il sole, una sonda di luce presa dalla stessa scena e la sua ombra, e il sole
si spegne quando passa nell'ombra delle scaffalature. La resa dei colori è la stessa dei rendering
(Khronos PBR Neutral).

La schermata di caricamento prepara tutto prima di mostrare la pagina:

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

## Pubblicazione

Sito statico, nessun build: Vercel serve la cartella principale. `vercel.json` aggiunge
`noindex` a tutte le pagine; `sorgenti/` è esclusa dal deploy con `.vercelignore`.
