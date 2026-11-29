# Recon map: CamScanner (iOS/Android) → scanner web di Andrea

Scope: il cuore di CamScanner: foto del documento → ritaglio bordi e
raddrizzamento → filtro "documento" → più pagine → PDF → condivisione.
Fuori per ora: account, cloud, abbonamenti, OCR, firme.
Per: Andrea e il suo lavoro (bolle e fatture, collegabile a ToucHACCP);
eventualmente da vendere più avanti.
Piattaforma della nostra versione: app web installabile (PWA), come ToucHACCP.
Date: 2026-11-29

Metodo: skill Replica (github.com/Jakeschincariol/replica-skill), passi
recon + entrepreneur. Si copiano funzioni e percorsi, **mai** codice, logo,
nome, testi o grafica di CamScanner.

## Fonti

| # | fonte | URL | note |
| --- | --- | --- | --- |
| 1 | App Store | https://apps.apple.com/PH/app/id388627783 | descrizione e funzioni dichiarate |
| 2 | Capterra (recensioni) | https://www.capterra.com/p/210426/CamScanner/reviews/ | ~230 recensioni, voto ~4.7; lamentele su filigrana |
| 3 | Capterra 1 stella | https://www.capterra.com/p/210426/CamScanner/reviews/?rating=1 | recensioni negative |
| 4 | Software Advice | https://www.softwareadvice.com/ocr/camscanner-profile/reviews/ | pubblicità invadente nella versione gratis |
| 5 | JustUseApp | https://justuseapp.com/en/app/388627783/camscanner-pdf-scanner-app/ | addebiti dopo disdetta della prova |
| 6 | Confronto app scanner 2026 | https://unstar.app/blog/adobe-scan-camscanner-microsoft-lens-genius-scan-swiftscan-pdf-scanner-apps-ranked-2026 | OCR a pagamento, caso SDK pubblicitario 2019 (fonte secondaria) |

Non raggiungibili da questa sessione: feed RSS recensioni Apple (rete
bloccata), TikTok. Reddit non ancora letto.

## Core loop

Fotografare un foglio e ottenere in pochi secondi un PDF pulito e
leggibile da mandare a qualcuno.

## Schermate (originale, dedotte da store e descrizione — confidenza media)

| ID | schermata | come ci si arriva | scopo | componenti | stati |
| --- | --- | --- | --- | --- | --- |
| S01 | Home / elenco documenti | apertura app | vedere e cercare i documenti | lista, ricerca, pulsante fotocamera | vuoto, pieno |
| S02 | Fotocamera | pulsante fotocamera | scattare una o più pagine | anteprima, rilevamento bordi live, scatto, modalità singola/multipla | permesso negato, poca luce |
| S03 | Ritaglio | dopo lo scatto | regolare i 4 angoli | maniglie angoli, lente d'ingrandimento, ruota | bordi non trovati |
| S04 | Filtri | dopo il ritaglio | rendere il foglio leggibile | filtri (originale, migliora, B/N, grigi), luminosità | |
| S05 | Documento | salvataggio | vedere/riordinare pagine, aggiungerne | miniature, trascina per riordinare, elimina, aggiungi pagina | 1 pagina, molte pagine |
| S06 | Condividi/esporta | pulsante condividi | PDF o JPG, inviare | scelta formato, nome file, foglio di condivisione | file grande |
| S07 | Abbonamento | spesso a comparsa | vendere il premium | paywall | — (non lo rifacciamo) |

## Flussi

```
F01 Scansionare un documento di una pagina e mandarlo
    S01 -> S02 -> S03 -> S04 -> S06
    clic nel percorso felice: ~5 (obiettivo nostro: 4 o meno)
    casi limite: bordi non trovati, foglio storto, poca luce, permesso fotocamera negato

F02 Documento di più pagine (es. fattura di 3 pagine)
    S01 -> S02 (multiplo) -> S03 x n -> S04 -> S05 -> S06
    casi limite: riordinare, eliminare una pagina sbagliata, aggiungerne dopo

F03 Ritrovare un documento vecchio
    S01 (ricerca per nome/data) -> S05 -> S06
```

## Componenti

| componente | varianti | stati | dove |
| --- | --- | --- | --- |
| Pulsante | principale, secondario, icona | normale, premuto, disattivo | ovunque |
| Maniglie angoli | 4 angoli + lente | trascinamento | S03 |
| Miniatura pagina | normale, selezionata | trascinamento | S01, S05 |
| Barra filtri | 4-5 filtri | selezionato | S04 |
| Foglio di condivisione | nativo del telefono | | S06 |
| Avviso (toast) | info, errore | | ovunque |

## Modello dati (per la nostra versione, salvato solo sul telefono)

```
Documento  id, nome, creato_il, modificato_il, pagine[] (ordine), etichetta (bolla|fattura|altro)
           evidenza: S01, S05 — confidenza: alta
Pagina     id, documento_id, immagine_originale, angoli[4], filtro, rotazione, immagine_finale
           evidenza: S03, S04 — confidenza: alta
```
Relazioni: Documento 1-n Pagina. Salvataggio: IndexedDB del telefono.

## Matrice funzioni

Vedi `features.csv`.

## Fuori portata (non si può o non si deve copiare)

- Nome, logo, colori e testi di CamScanner.
- Il loro cloud e la loro base utenti.
- OCR di qualità commerciale e traduzione: rimandati (possibili dopo con
  librerie open source tipo Tesseract.js).
- Fax, stampa via loro server.

## Dimensione

Schermate 6, flussi 3, entità 2. Parti difficili:
1. rilevamento automatico dei bordi del foglio (OpenCV.js o algoritmo
   leggero scritto a mano);
2. raddrizzamento prospettico di qualità;
3. PDF leggeri ma leggibili (compressione) creati sul telefono.
Taglia: **S-M** (poche sessioni).
