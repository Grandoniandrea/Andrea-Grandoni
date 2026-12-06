# /firma

**La skill che compila e firma i tuoi contratti. Funziona con Claude Code e con Codex di OpenAI.**

[![Test](https://github.com/sebyrockcostantino/skill-firma/actions/workflows/test.yml/badge.svg)](https://github.com/sebyrockcostantino/skill-firma/actions/workflows/test.yml)
![Licenza MIT](https://img.shields.io/badge/licenza-MIT-green)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)

![A sinistra il contratto da compilare, a destra lo stesso contratto compilato e firmato dalla skill](esempi/prima-dopo.png)

*Contratto d'esempio, persona e aziende inventate. A sinistra il foglio da compilare, a destra il risultato: la skill ha trovato i campi, ha firmato solo la riga del Collaboratore e ha lasciato vuota quella del Committente.*

## Cosa fa

Dai a Claude Code o a Codex di ChatGPT un PDF (contratto, NDA, accordo, modulo) e la skill:

1. **copre i dati personali sul tuo computer, prima che l'IA legga il contratto**: nomi, indirizzi, codici fiscali, partite IVA, IBAN, email e telefoni dell'altra parte diventano segnaposto come `[NOME_1]`. Tu controlli l'elenco in una pagina locale e confermi;
2. **legge il contratto coperto** e ti segnala le clausole da guardare: penali, esclusive, rinnovi automatici, divieti, articoli da approvare a parte;
3. **compila i campi** con i tuoi dati (nome, ragione sociale, partita IVA, indirizzo...): i dati veri li rimette uno script sul tuo computer;
4. **mette la tua firma** solo nelle righe che spettano a te, non in quelle dell'altra parte;
5. ti apre il **PDF firmato** nel tuo lettore PDF e lo consegna solo dopo il tuo ok;
6. prepara la **bozza della mail** di risposta con il PDF firmato allegato, oppure lo **manda in stampa**. Non invia mai niente da sola.

La prima volta fotografi la tua firma su un foglio: la skill la pulisce, toglie lo sfondo e la salva. I tuoi dati li prende dalla visura, dal tuo sito o da una tua fattura, e li conferma con te. Da lì in poi non te li chiede più.

## Installazione

### Con Claude Code (il modo più semplice)

Apri Claude Code e scrivi:

```
Installa la skill da https://github.com/sebyrockcostantino/skill-firma nella cartella delle mie skill personali (~/.claude/skills/firma), installa le librerie Python che servono e aggiungi alle mie impostazioni di Claude Code l'hook guardia.py come spiegato nel README.
```

Poi chiudi e riapri Claude Code.

### A mano

1. Serve **Python 3.10 o più recente** ([python.org](https://www.python.org/downloads/)).
2. Scarica questo repository (bottone verde **Code**, poi **Download ZIP**) ed estrailo.
3. Copia la cartella così che il file `SKILL.md` si trovi qui:
   - Windows: `C:\Users\<tuo nome>\.claude\skills\firma\SKILL.md`
   - macOS e Linux: `~/.claude/skills/firma/SKILL.md`
4. Apri il terminale in quella cartella e lancia:
   ```
   pip install -r requirements.txt
   ```
5. Aggiungi la **guardia** (consigliato): apri `~/.claude/settings.json` (su Windows `C:\Users\<tuo nome>\.claude\settings.json`) e aggiungi dentro le graffe principali, con il percorso giusto:
   ```json
   "hooks": {
     "PreToolUse": [{
       "matcher": "Read|Grep|Edit|Write|Bash|PowerShell",
       "hooks": [{"type": "command", "command": "python -I \"C:/Users/<tuo nome>/.claude/skills/firma/scripts/guardia.py\""}]
     }]
   }
   ```
   Se nel file c'è già una voce `"hooks"`, aggiungi il blocco dentro quella invece di crearne un'altra.
6. Riapri Claude Code.

La cartella deve chiamarsi **`firma`**, come il nome scritto in `SKILL.md`: se la scarichi con un altro nome, rinominala.

### Con Codex di OpenAI

Codex usa lo stesso formato delle skill (cartella con `SKILL.md`, standard aperto [Agent Skills](https://agentskills.io/specification)), ma le cerca in altre cartelle: `~/.agents/skills` per le tue, `.agents/skills` dentro un progetto. **Non legge `~/.claude/skills`.**

1. Copia la cartella `firma` in `~/.agents/skills/firma` (su Windows `C:\Users\<tuo nome>\.agents\skills\firma`) e installa le librerie con `pip install -r requirements.txt`.
2. Riavvia Codex e scrivi `$firma`, seguito dalla richiesta.
3. Codex deve poter **scrivere** nella cartella del contratto: in sola lettura si ferma prima di creare il PDF firmato ([documentazione Codex](https://developers.openai.com/codex/skills)).

## Come si usa

- **La prima volta**: scrivi `/firma`. La skill ti chiede prima i tuoi dati (l'indirizzo del tuo sito, una tua fattura, la visura, oppure li scrivi tu: come preferisci), poi la foto della firma (penna nera su un foglio bianco, buona luce, senza ombre) e solo dopo quale documento vuoi compilare.
- **Ogni volta dopo**: scrivi `/firma`. Dati e firma sono già salvati, quindi ti chiede subito quale documento compilare. Se è in Download te lo propone, ma sei tu a scegliere.

Firma e dati stanno sul tuo computer, nella cartella `Documenti/Firma`. Un esempio dei dati è in [`esempi/dati.esempio.json`](esempi/dati.esempio.json).

## Privacy: cosa resta sul tuo computer e cosa no

- La firma (`firma.png`) e i tuoi dati (`dati.json`) sono salvati **solo nella tua cartella Firma**. La skill non li carica su nessun servizio e non li mette in questo repository (il `.gitignore` li esclude).
- **I dati dell'altra parte vengono coperti prima che l'IA legga il contratto.** `maschera.py` legge il PDF sul tuo computer, trova nomi, indirizzi, luogo e data di nascita, codici fiscali, partite IVA, IBAN, email e telefoni, e ti apre una pagina locale (`127.0.0.1`, non esce dal tuo PC) dove controlli l'elenco: togli quello che non va coperto, selezioni quello che manca, confermi. Nel dubbio tutto parte spuntato. Al modello arrivano solo il testo con i segnaposto (`[NOME_1]`, `[CF_1]`...) e anteprime con riquadri scuri al posto di quei dati. I dati veri li rimette `compila_pdf.py` sul tuo computer, e il PDF firmato lo controlli tu nel tuo lettore PDF.
- **La guardia** (`guardia.py`, hook di Claude Code) blocca le letture del PDF originale, del PDF firmato e della tabella dei dati veri, anche da terminale. Evita gli errori, non è una cassaforte: chi vuole aggirarla può farlo.
- **Cosa passa comunque dal modello**: le clausole (servono per analizzarle), i tuoi dati e la tua firma nelle anteprime (sono tuoi), e i nomi o i dettagli che lo script non riconosce e tu non selezioni. Se usi la bozza della mail, il modello vede il mittente e il testo della mail: la skill te lo chiede prima.
- **Non funziona sulle scansioni**: un PDF senza testo non si può coprire in automatico. La skill si ferma e ti chiede come procedere.
- **Se il contratto è riservato, controlla comunque.** Alcuni NDA vietano di usare strumenti di intelligenza artificiale sul contenuto, dati personali coperti o no. La verifica del contratto è tua.
- Lo script `trova_dati.py` apre solo l'indirizzo che gli dai tu, per leggere i dati aziendali.

## Valore legale

Una firma messa come immagine su un PDF è una *firma elettronica semplice*. In Italia il suo valore come forma scritta e come prova lo valuta il giudice caso per caso (Codice dell'Amministrazione Digitale, [art. 20, c. 1-bis](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2005-03-07;82!vig=~art20)). Va bene per NDA, accordi tra privati e moduli.

Non sostituisce la firma digitale: le scritture dell'art. 1350, nn. 1-12, del Codice civile fatte in digitale vogliono la firma elettronica qualificata o la firma digitale, a pena di nullità ([CAD art. 21, c. 2-bis](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2005-03-07;82!vig=~art21)). In quei casi la skill te lo dice e non firma.

Le clausole che segnala sono un aiuto alla lettura, non un parere legale. Per i contratti importanti senti un professionista.

**Usala solo per la tua firma e per i tuoi documenti.** Non è fatta per firmare a nome di altri.

## Compatibilità e limiti

- Testata su **Windows 10**. Su macOS e Linux dovrebbe funzionare (gli script sono multipiattaforma e la stampa usa `lp`), ma non l'ho provata: se trovi problemi, apri una segnalazione.
- Lavora su **PDF con testo**. Un PDF scansionato (solo immagine) non ha testo da leggere: le posizioni vanno trovate a occhio sull'anteprima. Un `.docx` va prima convertito in PDF.
- Non crea **firme digitali o qualificate** (con certificato, SPID, CIE): solo la tua firma come immagine.
- Le posizioni di campi e firme sono una proposta da controllare sull'anteprima: documenti con impaginazioni insolite possono richiedere una correzione.

## Cosa c'è dentro

| File | Cosa fa |
|---|---|
| `SKILL.md` | le istruzioni che Claude Code segue |
| `scripts/pulisci_firma.py` | trasforma la foto della firma in un PNG trasparente |
| `scripts/trova_dati.py` | trova i tuoi dati in una fattura, nella visura o sul sito |
| `scripts/maschera.py` | copre i dati personali in locale e apre la pagina di controllo |
| `scripts/analizza_pdf.py` | trova campi da riempire e righe da firmare, e di chi sono |
| `scripts/compila_pdf.py` | rimette i dati veri, mette la firma e crea le anteprime coperte |
| `scripts/guardia.py` | hook di Claude Code che tiene lontani dal modello i file con i dati veri |
| `scripts/stampa.py` | manda il PDF firmato alla stampante predefinita |
| `esempi/` | contratto d'esempio, prima e dopo, con dati inventati |
| `tests/` | test automatici, con materiale finto |

## Sviluppo

```
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

I test creano da soli contratto, fattura e foto della firma finti: non servono file tuoi. Se apri una segnalazione, **non allegare contratti veri o la tua firma**. Vedi [CONTRIBUTING.md](CONTRIBUTING.md).

## English summary

`/firma` is a [Claude Code](https://claude.com/claude-code) skill that fills in and signs PDF contracts with your saved signature and company details. It reads the whole contract and flags risky clauses, signs only the lines that belong to you (never the other party's), shows a preview and waits for your OK, then drafts the reply email with the signed PDF attached, or sends it to the printer. Before the model reads anything, a local script masks the other party's personal data (names, addresses, tax codes, VAT numbers, IBANs, emails, phone numbers) with placeholders; you review the list in a local page, and the real values are put back on your computer when the PDF is filled. A Claude Code hook (`guardia.py`) blocks accidental reads of the original and of the real-data map. The clauses themselves still go through the model. Works with Claude Code and OpenAI Codex (copy the folder to `~/.agents/skills/firma`, run `$firma`, give it write access). The skill and its documentation are in Italian, and the legal notes refer to Italian law. A signature pasted as an image is a *simple electronic signature*: fine for NDAs and private agreements, not a substitute for a qualified or digital signature. MIT licence.

## Licenza

[MIT](LICENSE). Creata da [Seby Costantino](https://www.sebycostantino.it).
