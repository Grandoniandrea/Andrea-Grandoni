# Diario di bordo — repository Andrea-Grandoni

Claude legge questo file a ogni nuova sessione. Serve per riprendere il lavoro
senza rispiegare tutto. **Aggiornalo a fine sessione** (o quando Andrea scrive
"salva il punto"): sezioni "Stato attuale" e "Prossimi passi".

## Chi è l'utente
- Andrea Grandoni scrive in **italiano** dal telefono: rispondere in italiano,
  semplice, senza gergo tecnico se non serve.
- Usa il sito e le app dal telefono: ogni pagina deve funzionare bene su mobile.

## Cosa c'è nel repository
Pubblicato con GitHub Pages: https://grandoniandrea.github.io/Andrea-Grandoni/
(pagine statiche HTML/CSS/JS, nessun build).

| Cartella / file | Cosa è |
| --- | --- |
| `index.html`, `styles.css`, `script.js` | Biglietto da visita digitale GRANDONI (DJ & Producer), con player del Mix Project |
| `sito/` | Sito completo GRANDONI (IT/EN con selettore bandiere), font Josefin Sans |
| `contatto.vcf` | Contatto da salvare in rubrica |
| `assets/` | Foto, audio, favicon |
| `giro/index.html` | App **Giro Chiamate** (fermate, consegna/ritiro, indirizzi al navigatore) |
| `giro/centrale.html` | **Centrale Giri**: pianificazione multi-mezzo e condivisione dei giri |
| `haccp-pocket/` | App **ToucHACCP** + tutorial bolle e fatture (`bolle-fatture/`) |
| `haccp-dido/` | Touch HACCP (versione Dido) con accesso, PWA (`manifest.json`, `sw.js`), pagina `installa/` e sensori |
| `haccp-facile/`, `freddamente/` | Altre versioni di HACCP Pocket |

## Strumenti installati
- `.claude/skills/modern-web-guidance` e `.claude/skills/chrome-extensions`
  (da GoogleChrome/modern-web-guidance): usarle per lavori su HTML/CSS/JS.

## Regole di lavoro
- Lavorare sul ramo indicato dalla sessione, fare commit spesso con messaggi in
  italiano chiari, e push. Niente pull request se Andrea non la chiede.
- Non cambiare colori, font o testi già scelti se non è richiesto.
- Non installare router/proxy tipo OmniRoute o strumenti visti su TikTok senza
  averne prima controllato il codice e spiegato i rischi.

## Stato attuale (aggiornato 29/11/2026)
- Ultimi lavori fatti: Giro Chiamate (scheda Consegna/Ritiro, tasto Aggiungi,
  fermate numerate) e Centrale Giri.
- Installate le skill Modern Web Guidance e creato questo diario: entrambi
  già uniti in `main`.

- **Progetto nuovo: scanner documenti** (versione propria ispirata a
  CamScanner, metodo Replica Skill: github.com/Jakeschincariol/replica-skill,
  non installata, si seguono i suoi passi). Fatti: recon + analisi recensioni.
  File in `replica/scanner/`: `recon.md` (mappa), `features.csv` (funzioni),
  `fixes.md` (cosa migliorare e posizionamento).
  Scelte fatte con Andrea: app web installabile come ToucHACCP; solo il cuore
  (foto → bordi → filtro B/N → più pagine → PDF → condividi); niente account,
  cloud, abbonamenti, OCR per ora; niente filigrana/pubblicità, documenti solo
  sul telefono.

## Prossimi passi
- Scanner: passi Replica "brand" (nome e aspetto propri, mai "CamScanner"),
  poi "build" in una cartella nuova (es. `scanner/`), poi "test" sul telefono.
- Parte difficile da affrontare per prima: rilevamento bordi + raddrizzamento.
