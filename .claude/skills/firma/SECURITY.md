# Sicurezza

## Segnalare una vulnerabilità

Se trovi un problema di sicurezza, **non aprire una issue pubblica**. Usa la segnalazione privata di GitHub: scheda *Security* del repository, poi *Report a vulnerability*.

## Cosa gestisce la skill

La skill lavora con dati sensibili: la tua firma, i tuoi dati aziendali e il testo dei contratti. Per questo:

- firma e dati restano nella tua cartella `Documenti/Firma` e il `.gitignore` li esclude dal repository;
- lo script `trova_dati.py` apre solo l'indirizzo che gli dai tu;
- la skill non invia mai email da sola: prepara solo bozze;
- il contenuto del contratto passa dal modello di Claude Code come qualunque file che gli dai (vedi la sezione *Privacy* del README).
