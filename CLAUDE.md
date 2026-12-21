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
| `medico/` | App **Corpo & Farmaci**: corpo umano 3D spiegato + bugiardini AIFA + armadietto di casa |

## Strumenti installati
- `.claude/skills/modern-web-guidance` e `.claude/skills/chrome-extensions`
  (da GoogleChrome/modern-web-guidance): usarle per lavori su HTML/CSS/JS.
- `.claude/skills/impeccable` (da pbakaus/impeccable, visto su TikTok e
  controllato il 29/11/2026): **solo le guide scritte** di design. Il
  programma `scripts/impeccable` (si scarica da solo) e gli hook automatici
  NON sono installati di proposito. Usarla per revisioni di grafica, ma
  proporre i cambi ad Andrea prima di toccare colori/font.
- `.claude/skills/firma` (da sebyrockcostantino/skill-firma, codice controllato
  il 06/12/2026, 12 test ok): compila e firma PDF con la firma salvata. Comando
  `/firma`. Hook `guardia.py` attivo in `.claude/settings.json`. Firma e dati
  stanno in `~/Documents/Firma`, **mai nel repository** (sito pubblico;
  `.gitignore` li esclude). Pensata per Claude Code su computer: nella
  sessione cloud la pagina di controllo (127.0.0.1) non si apre dal telefono
  e la cartella Firma si perde a fine sessione.
  **Installata anche sul Mac di Andrea** (06/12/2026, da sessione cloud
  collegata al Mac): `~/.claude/skills/firma`, Python dedicato
  `.venv` (3.12, quello di sistema è 3.9), SKILL.md modificato per usarlo,
  guardia in `~/.claude/settings.json` (copia di prima:
  `settings.json.prima-di-firma`). 12 test ok sul Mac.
- **console-skill** (Jakeschincariol/console-skill, commit a508929, codice
  controllato il 06/12/2026): 11 skill per portare giochi PS2 su PC
  (`/console-reverse`, `/console-mod`, ...). Installata **solo sul Mac** in
  `~/.claude/skills/console-*`, sorgente in `~/.claude/console-skill-sorgente`.
  559 test ok. Servono anche PS2Recomp, Ghidra e un disco PS2 di Andrea.
- **watch / claude-video** (bradautomates/claude-video, commit 03ceb42,
  controllato il 06/12/2026): `/watch <link o file>` → fotogrammi +
  trascrizione con minutaggio, poi si può farne una skill. Installata **solo
  sul Mac** in `~/.claude/skills/watch` (copiata, non come plugin: niente hook
  all'avvio), sorgente in `~/.claude/claude-video-sorgente`. SKILL.md usa
  `/opt/homebrew/bin/python3.12`. Installati con brew `yt-dlp` e `deno`.
  Modalità locale, senza chiavi (sottotitoli del video; config
  `~/.config/watch/.env`). Provata su "Me at the zoo": ok. Per video senza
  sottotitoli: **WhisperX installato** (06/12/2026, modello "small", in
  `~/.cache/watch/whisperx-venv`): trascrive l'audio sul Mac, niente cloud.
  Si possono analizzare i link TikTok anche da questa chat: lanciare
  `watch.py` sul Mac con `_host`.
- **Ponytail** (DietrichGebert/ponytail v5.3.3, commit ebd8654, controllato
  il 06/12/2026): fa scrivere a Claude meno codice e più semplice. Installato
  **solo sul Mac** come plugin (marketplace locale
  `~/.claude/ponytail-sorgente`, ambito utente). Si attiva da solo a ogni
  sessione; si spegne con "stop ponytail", si toglie con
  `/plugin remove ponytail`. Comandi: `/ponytail lite|full|ultra`.
- **Insomnia** (krishhgg/Insomnia v0.2.0, commit 7b00449, controllato il
  06/12/2026): app barra dei menu del Mac che tiene sveglio il MacBook (anche
  a schermo chiuso) per un tempo deciso. Sorgente scaricato e compilato con
  successo in `~/Insomnia-sorgente`. L'installazione finale chiede la
  password del Mac (regola sudoers `/etc/sudoers.d/insomnia` per 4 comandi
  `pmset`, più un controllo automatico ogni minuto): la lancia **Andrea dal
  Terminale** con `cd ~/Insomnia-sorgente && ./scripts/install.sh`.
  Disinstallare: `./scripts/uninstall.sh`. Usare su superficie ventilata,
  mai in borsa.
- **trucchi-logic** (creata il 06/12/2026, solo sul Mac mini in
  `~/.claude/skills/trucchi-logic/SKILL.md`): raccolta di scorciatoie Logic
  Pro dai video che Andrea manda (prima fonte: SEIDS, YouTube PkMp2mWlb5U).
  Per aggiungere un video: analizzarlo con `watch.py` sul Mac e aggiungere i
  trucchi nella sezione giusta + riga in "Fonti". Nota: YouTube può dare la
  traccia doppiata (es. arabo); usare `--sub-lang en` se serve.
- **Webcam di casa dal Mac mini** (06/12/2026): il computer collegato
  ("Mac-mini-di-Andrea", Mac16,11) ha una webcam "USB Live Camera".
  Quando Andrea scrive "fai vedere casa": `open -a Terminal
  /Users/andreagrandoni/foto-casa.command`, aspettare ~8 s, poi Read di
  `/Users/andreagrandoni/Pictures/casa/ultima.jpg` (copie con data nella
  stessa cartella). Lo script usa ffmpeg 1280x720@10fps con `-ss 1.5`
  (a 1920x1080 l'immagine arriva verde). Va lanciato **tramite Terminale**:
  il permesso Fotocamera è dato a Terminale; ffmpeg lanciato direttamente da
  Claude si blocca senza avviso. Mac mini: stop automatico già disattivato.
  Ogni comando sul Mac chiede l'approvazione di Andrea: se non risponde il
  collegamento cade. FaceTime: stesso Apple ID su Mac e iPhone, servirebbe
  un secondo Apple ID (non fatto). Insomnia non serve sul Mac mini.
- **Craft Anything** (storytold/craft-anything v0.7.0, codice controllato
  il 15/12/2026, visto su TikTok): app per Mac che studia un sito/app/gioco
  e fa creare a Claude Code una versione propria. Open source (Rust),
  niente telemetria, firmata e notarizzata da Apple (verificati firma e
  SHA256). Installata **solo sul Mac mini** in `/Applications/Craft
  Anything.app` (CLI dentro `Contents/MacOS/craft-anything-cli`,
  `doctor` ok). Collegata a Claude Code su richiesta di Andrea
  (`setup --client claude_code`, senza `--allow-run`): server MCP
  "craft-anything" in `~/.claude.json` (copia di prima:
  `~/.claude.json.craft-anything.backup`) e skill
  `~/.claude/skills/craft-anything`. Non collegata a Cursor/Codex/altri.
  Sul Mac la prova si è fermata: Claude Code lì **non ha l'accesso**
  (Andrea deve fare `claude auth login` nel Terminale). Prova fatta allora
  nella sessione cloud (versione Linux, sito servito in locale, clean room,
  1 giro, `--unattended`): copia del biglietto da visita al 96% in ~10
  minuti, ma senza la foto di Andrea (Craft Anything non copia le foto
  senza un sì esplicito). Copia non salvata nel repository. Avvisato: usarla su
  cose proprie, non dare "always allow" ai comandi. Alpha.
- **Wayfinder** (mattpocock/skills) controllato: sicuro ma non serve, non
  installato. **OmniRoute** controllato e sconsigliato (manda tutto a servizi
  IA di terzi), non installato.
- **agent-desktop** (vercel-labs): controllata, NON installata; spiegato ad
  Andrea il rischio del permesso Accessibilità; Andrea ha deciso di non installarla (06/12/2026). Non riproporre Wayfinder, OmniRoute, agent-desktop.

## Regole di lavoro
- Lavorare sul ramo indicato dalla sessione, fare commit spesso con messaggi in
  italiano chiari, e push. Niente pull request se Andrea non la chiede.
- **Autorizzazione permanente di Andrea (29/11/2026):** a ogni salvataggio
  ("salva il punto" o fine lavoro) unire sempre il ramo di lavoro anche in
  `main` e fare push, così la sessione successiva trova tutto. Se l'unione
  dà conflitti, fermarsi e chiedere.
- Non cambiare colori, font o testi già scelti se non è richiesto.
- Non installare router/proxy tipo OmniRoute o strumenti visti su TikTok senza
  averne prima controllato il codice e spiegato i rischi.

## Stato attuale (aggiornato 29/11/2026, sera)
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

- **ScanPocket costruita** in `scanner/` (nome scelto da Claude, Andrea può
  cambiarlo; colori propri: blu notte #1d2433 + arancio #d9481f).
  Indirizzo: https://grandoniandrea.github.io/Andrea-Grandoni/scanner/
  Un solo `index.html` senza librerie esterne: foto (input fotocamera),
  bordi automatici (soglia Otsu + componente più grande) e 4 angoli
  trascinabili con lente, raddrizzamento prospettico, filtri Migliorato
  (toglie ombre) / B/N (soglia adattiva) / Grigi / Originale, rotazione,
  più pagine, riordino, etichetta Bolla/Fattura/Altro con nome automatico,
  PDF creato sul telefono, condivisione nativa. Salvataggio in IndexedDB.
  PWA: `manifest.json`, `sw.js` (cache `scanpocket-vN`: alzare N a ogni
  modifica), icone.
  Testata in Chromium (iPhone simulato): angoli trovati a <20 px, PDF valido
  a 2 pagine, documenti presenti dopo ricarica, nessun errore.
  **Non ancora provata da Andrea su un iPhone vero.**
- ScanPocket: home trasformata in **dashboard** (richiesta di Andrea):
  pulsante Scansiona + scorciatoie Bolla / Fattura / Galleria (mettono già
  l'etichetta), riquadri Documenti / Pagine / Questo mese / Spazio usato,
  ricerca per nome, filtri con conteggi, elenco diviso Oggi / Ultimi 7
  giorni / Prima. Cache service worker alzata a `scanpocket-v2`.

- **ToucHACCP nuova versione** in `haccp-nuova/` (richiesta di Andrea: la
  vecchia `haccp-dido/` resta com'è). Indirizzo:
  https://grandoniandrea.github.io/Andrea-Grandoni/haccp-nuova/
  Stessa app, stessa password, **stessi dati** (localStorage
  `haccp-local-v1` dello stesso sito): cambia solo la Home, ora dashboard a
  riquadri (hero con giro rapido, anelli letture/pulizie, frigoriferi con
  temperatura e mini-grafico, settimana con pallini, scadenze, numeri NC /
  fatture / ordini / scadenze, avvisi, tutte le schede compatte, link alla
  versione classica). Link "installa sensore" punta a `../haccp-dido/installa/`.
  **L'app è cifrata (AES-GCM + PBKDF2)**: per modificarla serve la password,
  che va chiesta ad Andrea e **non va mai scritta nel repository**.
  Strumenti: `node strumenti/haccp-decifra.mjs <index.html> <password> <out>`
  e `node strumenti/haccp-cifra.mjs <pagina-accesso> <app-in-chiaro> <password> <out>`.
  Le copie in chiaro vanno tenute solo nello scratchpad e cancellate dopo.
  Testata: accesso con password giusta/sbagliata, dashboard, vecchia versione
  ancora funzionante con gli stessi dati.

- ToucHACCP nuova, **dashboard v2 interattiva** (Andrea voleva qualcosa
  di più simile al video "Dashboard V22"): calendario con frecce ‹ › e
  tocco sul giorno → dettaglio letture per frigo; statistiche a barre
  Settimana/Mese con tocco sulla barra; frigoriferi a schede scorrevoli con
  grafico 24 ore / 7 giorni; "In regola di fila" (giorni consecutivi con
  tutte le letture); "La squadra" con iniziali del personale; avvisi
  Urgenti/Tutti; riquadri che si sollevano al tocco. Stato delle
  interazioni nella variabile `HS`, clic gestiti con `data-hs="tipo:valore"`.
  Cache service worker `haccp-nuova-v2`.

- **Collegamento ScanPocket → ToucHACCP nuova** (29/11/2026): in Bolle e fatture → "Nuovo documento" c'è il tasto
  "Scansiona con ScanPocket" (apre `../scanner/?haccp=1&tipo=Bolla` in un
  riquadro a tutto schermo; in quella modalità ScanPocket mostra "Chiudi" e
  "Allega a ToucHACCP", che manda le pagine con `postMessage`). Nel dettaglio
  di un documento: "Aggiungi pagine con ScanPocket" e foto ingrandibili con
  Condividi. Le foto ora vengono **salvate sul telefono** (IndexedDB
  `haccp-foto`, id `loc_...`); prima, fuori da Claude, si perdevano. Il
  backup JSON non contiene le foto. La vecchia `haccp-dido/` non mostra
  queste foto (non è stata toccata). Cache: `haccp-nuova-v3`, `scanpocket-v3`.
  Testato in Chromium (iPhone): scansione, allegato, ricarica, aggiunta
  pagine, eliminazione (foto cancellate), accesso con password.

- **Revisione grafica con Impeccable** di ToucHACCP nuova (29/11/2026, voto
  29/40) e correzioni approvate da Andrea: tocchi da almeno 44 px
  (pulizie, selettori, frecce, pulsanti piccoli), scritte minime 13 px,
  Home da ~3640 a ~2430 px (riquadri numerici a zero nascosti, 23 schede
  dentro "Tutte le sezioni" con conteggio avvisi, pillole "urgenti / da
  guardare" che portano all'elenco), "In regola di fila" conta solo giorni
  senza fuori limite senza azione e va "in pausa" se ci sono urgenti, Bolle
  con spiegazioni in "Come funziona e quanto conservare", Alimenti con
  "Consumato" + menu "Altro…", avviso backup che dice che le foto non ci
  sono. Colori e font invariati. Cache `haccp-nuova-v4`.

- **Home a semaforo** (scelta da Andrea tra 3 bozze, versione "C"; bozze
  nel canvas privato https://claude.ai/artifact/WnTNYZgxuKZzfQ4KxF6E6N):
  riquadro grande rosso/arancio/verde "Non in regola / Quasi in regola / In
  regola" con gli urgenti (tocco → sezione giusta, campo `g` negli avvisi) e
  "Vedi tutte e N"; quattro righe con pallino: Temperature, Pulizie,
  Scadenze, Documenti e controlli; tasto "Fai il giro rapido"; frigoriferi,
  calendario, statistiche, serie e squadra spostati in "Frigoriferi,
  calendario e statistiche" (da aprire); poi "Tutte le sezioni". In Home la
  scritta in alto ora è la data di oggi (le altre schede tengono il loro
  titolo). Funziona anche in tema scuro. Cache `haccp-nuova-v5`.

- **Corpo & Farmaci** (06/12/2026, richiesta di Andrea: app medica per lui e
  la famiglia) in `medico/`. Indirizzo:
  https://grandoniandrea.github.io/Andrea-Grandoni/medico/
  Scelte di Andrea: uso personale/famiglia, bugiardino = link ufficiale AIFA
  (https://medicinali.aifa.gov.it/it/#/it/, confermato da Andrea), corpo
  anatomico dettagliato. Corpo 3D: modello **BodyParts3D** (CC BY-SA 2.1 JP,
  citato in Info; uomo adulto), 934 parti raggruppate in 68 zone toccabili,
  ~600 mila triangoli, `corpo.glb` 2,2 MB (meshopt). Motore three.js 0.187
  compilato in `motore3d.js` (sorgente e istruzioni in `medico/src/`).
  Strati accendibili (pelle, scheletro, muscoli, nervi, cuore e vasi, ...),
  ricerca ("ginocchio", "pancia"...), viste Fronte/Lato/Retro, tocco su una
  parte → scheda (cos'è, a cosa serve, problemi comuni, medicinali usati
  spesso con nota "con ricetta") e il resto diventa trasparente; "Avvicina",
  "Solo questa". Testi in `dati.js` (oggetto `ZONE`). Tocco su un farmaco →
  copia il nome e apre AIFA (il sito AIFA non ha un link diretto alla
  ricerca, e dalla sessione cloud AIFA non si raggiunge). Sezioni:
  Bugiardini (ricerca + come si legge + regole), Armadietto (medicinali di
  casa con scadenza e "per chi", localStorage `corpo-farmaci-armadietto-v1`),
  Info (112, centri antiveleni Niguarda/Bambino Gesù/Pavia, avvertenza
  "solo informativa", crediti). PWA, cache `corpofarmaci-vN`. Testata in
  Chromium (iPhone simulato), nessun errore. **Non ancora provata da Andrea
  sul telefono.**

- **Routine pelle** (11/12/2026, solo consigli in chat, niente codice nel
  repository): pagina privata (artifact) "Routine pelle"
  https://claude.ai/artifact/5hBPkWvvhapwK5ZBijMyru con spunte
  mattina/sera, griglia di 12 settimane, partenza graduale e prodotti
  ordinati. Dettagli personali e di salute **non** vanno nel repository
  (sito pubblico): stanno solo nella pagina privata e nella chat.
  Aggiornata il 16/12/2026: ogni passo (mattina/sera, numerati) ha la foto
  del prodotto (scatole di Andrea, scontornate e raddrizzate, tutte della
  stessa misura, file `img/*.png` dell'artifact), riga breve + "Come si fa"
  con la spiegazione completa, spunta; "Prossimi giorni" (7 giorni con sere
  di Retinal e date speciali); inizio fissato al 16/12/2026 (localStorage
  `routine-pelle-v1`, campo `set` se Andrea cambia la data). Sorgente solo
  nello scratchpad: per modifiche rileggere l'artifact con read_artifact.
  Rifatta la sera del 16/12/2026 come app (stile pastello "vetro" scelto
  da Andrea da un esempio, font Instrument Serif + Manrope): 4 schede in
  basso (Oggi, Programma, Prodotti, Guida), "Il tuo percorso" con
  percentuali di **costanza** (non analisi della pelle, detto ad Andrea),
  e **simulatore sulla foto del viso di Andrea** (`img/viso.jpg`
  dell'artifact, mai nel repository): scansione, puntini con nome della
  zona, tratti, crema sfumata, zone rosse da evitare, per ogni prodotto.
  Il simulatore parte sempre col tasto, anche con "Riduci movimento". Scheda
  **Report** (stile da esempio di Andrea): foto con zone da curare toccabili
  (protezione, macchie, rughe, zampe di gallina), costanza per ogni crema,
  prossimo Retinal e prossima foto. Foto del viso sostituita con quella a
  collo scoperto (16/12 sera). Aggiunti poi: riquadro "Oggi" con passi e
  "Fatti x/y", diario della pelle (bene/pizzica/rossa/si spella, consiglio
  automatico: 2 giorni rossa/spella = salta Retinal), foto dei progressi
  (ovale guida, salvate solo sul telefono in IndexedDB, confronto prima/dopo),
  scorte dei prodotti con data di riordino, riepilogo per il dermatologo
  (#riepilogo, note, copia/stampa), rete di linee sul viso durante la
  scansione. Il 18/12: fotocamera con guida (ovale, controllo luce,
  3-2-1; se la pagina non può usare la fotocamera c'è il tasto della
  fotocamera del telefono), **analisi della foto** fatta sul telefono
  (macchie scure, rossore, lucido, grana, uniformità in zone fisse
  dell'ovale, confronto con la prima foto; detto ad Andrea che servono
  stessa luce e che non è una diagnosi), grafico della costanza
  Settimana/Mese, consiglio del giorno. Il 21/12 (idee dal progetto
  Behance "Dermora", solo grafica: niente "età della pelle", idratazione o
  voti inventati, spiegato ad Andrea): riquadro scuro "La tua pelle in foto"
  nel Report con puntini sul viso (rossi = più rosso, arancio = macchie,
  verdi = niente), lancetta "rispetto alla prima foto" (media delle 5
  misure), riquadri Macchie (linea nel tempo) e Rossore (nuvola di
  puntini), scansione animata con mirino; **tema scuro** col tasto luna in
  alto (localStorage `routine-pelle-tema`). Il riquadro sta in cima al Report subito sotto la foto, anche senza foto
  (allora mostra "Fai la prima foto"). **Riconoscimento del viso con AI**
  sul telefono (MediaPipe Face Landmarker, @mediapipe/tasks-vision 0.10.21,
  file in `mp/` dell'artifact; il modello sta in `mp/face_model.mjs` in
  base64 perché i file .task/.bin non sono serviti): trova occhi, naso,
  bocca e mette zone e puntini al posto giusto; se non trova il viso usa
  l'ovale fisso. Spiegato ad Andrea che l'AI trova il viso, non giudica la
  pelle. Poi **"Dove intervenire"** nel riquadro scuro: 4 zone (fronte,
  guance, naso, lati degli occhi) in ordine di priorità, per ognuna il segno
  più marcato rispetto al resto del suo viso (non un voto assoluto), numeri
  sulla foto e, toccando, i suoi prodotti da usare lì. Versione artifact
  1797812657-801b.
  Promemoria creati nel
  Google Calendar di Andrea (16/12, eventi privati, fino al 9/3/2027):
  mattina lun–ven 4:45 (si alza alle 4:30), weekend 8:00 da spostare lui,
  Retinal 20:30 nelle sere giuste (3 serie per le 3 fasi), foto di
  controllo 13/1, 10/2, 9/3 alle 18:00. Orari modificabili da Andrea.

- **Pratica TFR col nuovo lavoro** (12/12/2026, solo chat e Gmail, niente
  nel repository): il datore di lavoro chiedeva conferma dell'IBAN del fondo
  pensione dove va il TFR. Controllati il modulo di adesione e l'estratto
  conto: confermato. Mandate da Andrea due mail (preparate come bozze Gmail):
  una al fondo (cambio indirizzo + conferma IBAN, con documento allegato) e
  una al datore di lavoro (conferma IBAN). Numeri, indirizzi e documenti
  **non vanno nel repository** (sito pubblico).

- **Diario salute** dentro Corpo & Farmaci (19/12/2026, richiesta di Andrea:
  app "come Clino: Medical Records"). Detto ad Andrea che la grafica identica
  non si copia: funzioni simili, grafica nostra (colori di Corpo & Farmaci).
  Nuova scheda "Diario" (barra in basso ora a 5): persone di famiglia con
  profilo (allergie, malattie, gruppo sanguigno, medico), "Medicine di oggi"
  con spunte dalle cure da seguire (orari, dal/al; la spunta crea la voce nel
  diario), 5 pulsanti: Sintomo (intensità 1-10, zona), Medicina, Visita,
  Referto, Misura (pressione, febbre, peso, glicemia, battito, saturazione,
  con mini-grafico), foto/PDF allegati (IndexedDB `corpo-farmaci-allegati`),
  elenco per giorno con filtri e ricerca, riepilogo per il medico (30/90/365
  giorni, stampa o PDF, copia testo), backup JSON con le foto. Dal corpo 3D:
  "Segna un sintomo qui nel diario". Codice in `medico/diario.js`, dati in
  localStorage `corpo-farmaci-diario-v1`. Cache `corpofarmaci-v2`. Testato in
  Chromium (iPhone simulato), nessun errore. **Non ancora provato da Andrea.**
  **Chiedi al diario** (20/12/2026, Andrea ha mandato screenshot dell'assistente
  AI di Clino): chat in `medico/assistente.js` che risponde in italiano
  leggendo il diario (ultimo esame, valore di un esame, ultime medicine,
  quale medico, pressione/misure con media e andamento, quante volte un
  sintomo, cure di oggi, allergie, gruppo sanguigno, altra persona per nome,
  periodi "ultimo mese/settimana"). **Non è un'IA**: regole + ricerca, senza
  internet (detto ad Andrea: un'IA vera manderebbe i dati fuori e
  richiederebbe una chiave). Domanda a voce dove il browser lo permette.
  Referti ora con "Medico / laboratorio" e "Valori importanti" (uno per riga),
  usati dall'assistente e nel riepilogo. Cache `corpofarmaci-v3`.

## Prossimi passi
- Andrea prova il Diario salute sul telefono; se manda screenshot di Clino,
  si può avvicinare la disposizione delle schermate (non la grafica).
- Pratica TFR: aspettare la risposta del fondo pensione; se dà un IBAN
  diverso o chiede un modulo per il nuovo datore di lavoro, aiutare Andrea.
  Controllo: busta paga di gennaio e prossimo estratto conto (marzo).
- **Iscrizione a Previambiente** (fondo di categoria del contratto FISE
  servizi ambientali, consigliato dal nipote): Andrea ha chiesto aiuto per
  iscriversi. Passi: chiedere al datore di lavoro modulo e percentuali
  (lavoratore/azienda), compilare, poi chiedere al fondo attuale spese di
  uscita e trasferire la posizione. Motivo: contributo dell'azienda (perso
  nel fondo privato) e costi più bassi. Cifre esatte da verificare.
- Routine pelle (aggiornato 16/12/2026): arrivati **tutti e 5** i prodotti,
  controllati con le foto (alcune confezioni estere ma originali). Iniziata
  il 16/12/2026; prima sera di crema giovedì 17/12; prodotto per le macchie
  dal 30/12; tutte le sere dal 13/01/2027. Chiedere ad Andrea come reagisce
  la pelle. A marzo confronto foto prima/dopo. Domande per il dermatologo
  già suggerite in chat.
- Pinterest sbloccato nell'ambiente cloud (18/12, richiesta di Andrea):
  pin.it, pinterest.com, www/it.pinterest.com, api.pinterest.com,
  i.pinimg.com, v.pinimg.com, v1.pinimg.com. I link pin.it portano a
  pinterest.it (non sbloccato): usare www.pinterest.com/pin/<numero>/; i
  video sono su v1.pinimg.com (mp4), si guardano con ffmpeg.
- Behance sbloccato (21/12): www.behance.net e mir-s3-cdn-cf.behance.net,
  ma il sito blocca i programmi automatici: farsi mandare gli screenshot.
- Andrea prova Corpo & Farmaci sul telefono: velocità di caricamento,
  fluidità del 3D, schede. Possibili aggiunte: modello femminile (altro
  dataset), più testi per singoli muscoli/ossa, quiz.
(Punto salvato il 29/11/2026 in tarda serata: tutto su `main`. Ultimi
lavori: collegamento ScanPocket → ToucHACCP, guide Impeccable, revisione
e correzioni grafiche di ToucHACCP nuova.)
- Andrea prova ToucHACCP nuova sul telefono (Home più corta, tasti più
  grandi, ScanPocket nelle bolle) e dice cosa cambiare. Per modificarla
  chiedere la password ad Andrea (vedi sopra).
- Andrea prova la Home a semaforo sul telefono.
- Proposto ad Andrea di cambiare la password dell'app (è stata scritta in
  chat): se accetta, ricifrare sia `haccp-dido/` sia `haccp-nuova/` con la
  nuova password e avvisarlo di comunicarla al personale.
- Andrea prova ScanPocket sul telefono con bolle vere e riferisce.
- Andrea prova sul telefono il tasto "Scansiona con ScanPocket" dentro
  ToucHACCP nuova (Bolle e fatture).
- Andrea prova sul telefono la Home più corta e i tasti più grandi.
- Controllato anche God's Eye View (bilawalsidhu/gods-eye-view): sicuro ma
  non serve, non installato.
- ScanPocket, possibili aggiunte: lettura testo (OCR) con Tesseract.js,
  link dalla pagina principale. Il filtro "Migliorato" su una foto finta
  ha dato un colore giallastro: verificare con foto vere.
