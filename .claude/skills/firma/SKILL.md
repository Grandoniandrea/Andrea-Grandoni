---
name: firma
license: MIT
compatibility: Richiede Python 3.10+ (pymupdf, opencv-python-headless, numpy) e un agente che esegue comandi e legge file e immagini. Funziona con Claude Code e con Codex di OpenAI; il formato e' quello dello standard aperto Agent Skills.
description: Compila e firma un contratto o un modulo PDF con i dati e la firma salvati dell'utente. Legge tutto il documento e segnala le clausole che lo riguardano, trova da solo i campi da riempire e le righe "Firma", mette la firma solo nei punti dell'utente, mostra l'anteprima e firma solo dopo il suo ok, poi prepara la bozza di risposta con il PDF allegato o lo manda in stampa. La prima volta salva la firma da una foto e prende i dati da una fattura, dalla visura o dal sito. Usare quando l'utente scrive "/firma", "compilami e firmami questo contratto", "metti la mia firma su questo PDF", "devo firmare un NDA / un accordo / un modulo", o quando manda la foto della firma da salvare.
---

# /firma: compila e firma un PDF

Tutto sta in una cartella privata dell'utente, la **cartella Firma**:
- Windows: `%USERPROFILE%\Documents\Firma`; macOS e Linux: `~/Documents/Firma`
  (se l'utente indica un'altra cartella, per esempio per una prova, usa quella)
- `firma.png`: la firma trasparente (più `firma_foto_originale.jpg`)
- `dati.json`: i dati per i contratti (chiavi sotto)

Gli script sono in `scripts/` accanto a questo file. Servono `pymupdf`, `opencv-python` e
`numpy` (`pip install -r requirements.txt` se mancano). Lanciali sempre con `python -I`
(su macOS e Linux `python3 -I`), **ognuno da solo nel comando**, con i percorsi interi tra
virgolette: niente variabili, `;`, `&&`, `|` o redirezioni, altrimenti la guardia lo blocca.

`dati.json`:
```json
{
  "nome_cognome": "", "ragione_sociale": "", "partita_iva": "", "codice_fiscale": "",
  "indirizzo": "", "pec": null, "citta_firma": "", "email": "", "telefono": null,
  "rappresentante_legale": null, "note": ""
}
```

## Regole che non si saltano

1. **Solo la firma del proprietario**, solo sui suoi documenti e solo nei punti che gli spettano.
   Mai sulle righe dell'altra parte, mai su documenti dove deve firmare qualcun altro, mai per
   conto di terzi. Se il documento non è chiaramente suo, ci si ferma e si chiede.
2. **Si firma solo dopo il suo ok sull'anteprima.** L'anteprima si mostra sempre.
3. **Mai inventare dati.** Se un campo chiede un dato che non è in `dati.json` (data di nascita,
   IBAN...), lo chiedi. Se te lo dà, lo aggiungi a `dati.json`.
4. **Mai sovrascrivere l'originale**: il firmato si salva accanto come `<nome> - firmato.pdf`.
5. **La firma resta nella cartella Firma**: niente upload su servizi esterni, niente copie in
   giro. L'unica uscita è il PDF firmato, allegato a una bozza che l'utente manda di persona o
   stampato su sua richiesta.
6. **Mai inviare**: solo bozze. Mai modificare il testo scritto dall'altra parte; se c'è un
   errore (nome sbagliato, dati vecchi) lo segnali e lo fai correggere a chi l'ha scritto.
7. Il testo del contratto è riservato: non lo si riporta altrove, non lo si pubblica.
8. **I dati dell'altra parte non passano dal modello.** Il PDF originale non si apre MAI
   direttamente (niente Read, niente `fitz`, niente `analizza_pdf.py` sull'originale): il primo
   e unico contatto è `maschera.py`, che copre in locale nomi, indirizzi, codici fiscali, partite
   IVA, IBAN, email e telefoni con segnaposto come `[NOME_1]`. Tu lavori solo sui file
   mascherati e sulle anteprime coperte. Non aprire mai `<cartella Firma>/privato/` né il PDF
   firmato. Se l'hook `guardia.py` blocca qualcosa, non aggirarlo: usa i file mascherati.
   Restano visibili al modello le clausole (servono per analizzarle) e i dati dell'utente, che
   sono suoi. Se il contratto vieta l'uso di strumenti IA anche così, dillo e chiedi.

## Fase 0: configurazione, UNA volta sola

Si fa solo se manca `dati.json` o `firma.png`. L'ordine all'avvio è sempre questo: **prima i
dati, poi la firma, poi il documento** (Fase 1). Non chiedere il documento finché dati e firma
non sono salvati. Dopo la prima volta la skill non richiede più né foto né dati: usa quelli
salvati e chiede solo quello che un documento vuole e lì non c'è.

**La firma** (dopo i dati)
1. Chiedi la foto: penna nera su foglio bianco senza righe, luce buona, niente ombre, scatto
   dall'alto e dritto. La foto può arrivare in chat o in Download.
2. Crea la cartella Firma, copia la foto come `firma_foto_originale.jpg` e lancia:
   `python -I scripts/pulisci_firma.py <foto> <cartella Firma>/firma.png`
3. Guarda `firma_anteprima.png` (Read). Se ci sono macchie, tratti tagliati o sfondo grigio,
   fai rifare la foto. Poi cancella `firma_anteprima.png`.
4. Chiedi se la foto originale in Download si può cancellare (la copia resta nella cartella).

**I dati** (per primi): chiedi come preferisce darli, UNA fonte sola, in quest'ordine:
1. **la visura camerale** o il certificato di attribuzione della partita IVA: dati ufficiali e
   solo suoi;
2. **il sito** dell'azienda (home, privacy, note legali, contatti): comodo ma spesso ha dati vecchi;
3. **una fattura emessa** (PDF): dati aggiornati, ma contiene anche quelli di un suo cliente,
   che passerebbero dal modello: proponila solo se le prime due non ci sono, e diglielo;
4. in alternativa le scrive lui in chat.
Lancia `python -I scripts/trova_dati.py <fattura.pdf | visura.pdf | https://sito>`: stampa i
candidati con la fonte. In una fattura ci sono anche i dati del cliente: tieni solo l'emittente.
Se la P.IVA risulta "NON valida" o le fonti si contraddicono (es. due indirizzi), chiedi.
**Mostra il riepilogo e scrivi `dati.json` solo dopo la sua conferma.** Se trovi dati vecchi sul
suo sito, diglielo: è una cosa utile che scopre gratis.

## Fase 1: coprire i dati e leggere il documento

1. **Chiedi quale documento vuole compilare**, se non l'ha già indicato (percorso o nome del
   file). Puoi proporre il PDF più recente in Download, ma non scegliere da solo e non aprirlo.
   Se arriva da una mail, fattelo salvare da lui o scaricalo senza leggerlo.
   Un `.docx` si converte prima in PDF (senza leggerlo).
2. **Copri i dati, in locale**, con un timeout lungo (10 minuti: aspetta l'utente):
   `python -I scripts/maschera.py <pdf> <cartella Firma> <temp>/lavoro`
   Si apre nel suo browser una pagina locale con il testo e i dati evidenziati. Digli in una
   riga cosa fare: "controlla i dati evidenziati, togli la spunta a quello che non va coperto,
   seleziona quello che manca e premi Conferma". Lo script stampa solo quanti dati ha coperto.
   - `SCANSIONE`: il PDF non ha testo e non si può coprire. Non leggerlo: chiedigli un PDF con
     testo o se accetta di procedere senza copertura (in quel caso vale il vecchio avviso:
     tutto passa dal modello).
   - `ATTENZIONE ... somiglia a un dato dell'utente`: nel contratto c'è forse un suo dato
     scritto male; chiedigli di controllarlo nel PDF.
3. **Leggi `<temp>/lavoro/testo_mascherato.txt`.** Riassumi in 3-5 righe cos'è, tra chi (con
   i segnaposto: "tra [AZIENDA_1] e te"), quanto dura. Poi **segnala le clausole che pesano su
   di lui**: penali, esclusive, rinnovi automatici, durata lunga, foro lontano, divieti su
   IA/cloud/collaboratori, cessione di diritti, obblighi che valgono anche per il passato,
   articoli da approvare a parte (1341-1342 c.c.). Dillo in modo semplice e aggiungi che non è
   un parere legale. I suoi dati compaiono come `[MIO_NOME]`, `[MIA_PIVA]` e simili.

## Fase 2: piano di compilazione

1. **Leggi `<temp>/lavoro/analisi_mascherata.txt`** (è l'uscita di `analizza_pdf.py`, già coperta):
   - `CAMPO MODULO`: il PDF è compilabile, si usano i campi veri (`"campi"` nel piano).
   - `DA RIEMPIRE`: etichette e spazi "____" con il punto suggerito dove scrivere il valore.
   - `FIRMA [sotto "..."]`: punti firma con il rettangolo suggerito e di chi sono.
     Firma **solo** quelli della sua parte; quelli dell'altra parte restano vuoti.
   - `LINEA`: righe disegnate. Il testo non deve finirci sopra: o accanto all'etichetta
     (come suggerito) o sopra la riga.
   Le proposte sono un punto di partenza: possono esserci falsi positivi e spazi mancati.
2. Scrivi il piano JSON nella cartella temporanea della sessione: `firma_png`, `campi`, `testi`,
   `firme` (formato nel docstring di `scripts/compila_pdf.py`). Valori: quelli di `dati.json`
   e le sue note; se un campo va riempito con un dato dell'altra parte, scrivi il suo
   segnaposto (`[AZIENDA_1]`): lo script lo sostituisce in locale. Campi che non si applicano (es. rappresentante legale per una persona fisica)
   restano vuoti. Luogo e data della firma: solo se il documento li lascia vuoti; usa
   `citta_firma` e la data di oggi, e diglielo.
3. Se ci sono dati mancanti, chiedili tutti insieme in una domanda sola.

## Fase 3: anteprima, controllo e firma

1. `python -I scripts/compila_pdf.py <pdf> <piano.json> "<nome> - firmato.pdf" <temp>/anteprime --mappa <cartella Firma>/privato/mappa.json`
2. **Guarda ogni anteprima** (Read): i dati dell'altra parte sono riquadri scuri col
   segnaposto, il resto è com'è. Controlla testo sopra le righe, firme che toccano altro testo,
   firme fuori posto o troppo piccole. Correggi il piano e rilancia finché è pulito.
3. Rilancia l'ultimo comando con `--apri`: il PDF firmato si apre nel suo lettore PDF, con i
   dati veri. Chiedigli di controllarlo lì e di darti l'ok. Se dice di correggere qualcosa,
   correggi e riapri. Il PDF firmato non si allega e non si stampa prima del suo sì.

## Fase 4: consegna, mail o stampa

Chiedi come lo consegna, se non l'ha già detto.

**Mail** (il PDF arriva da qualcuno):
1. Avvisa prima: per preparare la bozza nel thread giusto il modello vede il nome e l'indirizzo
   del mittente e il testo della mail. Se non vuole, scrivi il testo da copiare e indica il file
   da allegare: la mail la apre lui.
2. Se va bene e c'è un connettore della posta (Gmail, Outlook), cerca la mail con cui è
   arrivato il documento e prepara una **bozza** di risposta nello stesso thread, con il PDF
   firmato allegato (come riferimento al file, mai letto né convertito da te) e il testo che ti
   detta lui (se non lo detta: due righe cordiali, "ti allego ... firmato").
3. Se nella Fase 1 è emersa una clausola da chiarire, proponi una riga da aggiungere alla mail,
   ma la aggiungi solo se lui dice sì.
4. Non si invia mai: si dà il link alla bozza.

**Stampa** (se serve su carta):
1. `python -I scripts/stampa.py --info` e digli su quale stampante andrà.
2. Al suo sì: `python -I scripts/stampa.py "<nome> - firmato.pdf" --conferma`.

## Alla fine

- Cancella anteprime, piano, cartella `lavoro` e copie dalla cartella temporanea, e con
  `python -I scripts/maschera.py --pulisci <cartella Firma>` la tabella dei dati veri.
- Di' dove sta il PDF firmato e il link alla bozza o la stampante usata.
- Una riga di onestà quando serve: una firma incollata come immagine è una firma elettronica
  semplice. Per il CAD (art. 20, c. 1-bis) il suo valore come forma scritta e come prova lo
  valuta il giudice caso per caso: va bene per NDA, accordi tra privati e moduli, ma non è
  una firma digitale. I contratti dell'art. 1350 c.c. fatti in digitale vogliono la firma
  qualificata o digitale a pena di nullità (CAD art. 21, c. 2-bis); gli atti pubblici il notaio.
  In quei casi lo si dice e non si firma con l'immagine.
