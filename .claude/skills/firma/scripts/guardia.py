"""Hook PreToolUse di Claude Code: tiene lontani dal modello i file con i dati veri.

Protegge:
  - la cartella <Firma>/privato (mappa.json con i dati veri, protetti.json);
  - ogni PDF passato da maschera.py (l'originale) e ogni PDF firmato con --mappa.
Blocca Read, Grep, Edit e Write su quei file, e i comandi di shell che li nominano, tranne
le chiamate dirette agli script della skill che li usano senza stamparne il contenuto
(maschera.py, compila_pdf.py, stampa.py).

Installazione (in ~/.claude/settings.json):
  "hooks": {"PreToolUse": [{"matcher": "Read|Grep|Edit|Write|Bash|PowerShell",
    "hooks": [{"type": "command", "command": "python -I \"<percorso>/scripts/guardia.py\""}]}]}
Cartella Firma diversa dalla solita: variabile d'ambiente FIRMA_DIR.

Evita le letture per sbaglio, non e' una cassaforte: non ferma chi la vuole aggirare.
"""
import json
import os
import re
import sys

CONSENTITI = re.compile(r"^\s*(?:&\s*)?[\"']?[^\"'|;&<>`]*?python3?(?:\.exe)?[\"']?\s+-I\s+[\"']?[^\"'|;&<>`]*?"
                        r"[/\\]scripts[/\\](?:maschera|compila_pdf|stampa)\.py[\"']?(?:\s|$)", re.I)
PERICOLOSI = re.compile(r"[;|<>`\n]|&&|\$\(")


def norma(p):
    return os.path.normcase(os.path.abspath(os.path.expanduser(p))).replace("\\", "/")


def cartella_firma():
    d = os.environ.get("FIRMA_DIR")
    return d or os.path.join(os.path.expanduser("~"), "Documents", "Firma")


def protetti():
    priv = os.path.join(cartella_firma(), "privato")
    try:
        with open(os.path.join(priv, "protetti.json"), encoding="utf-8") as f:
            voci = [norma(x) for x in json.load(f)]
    except (OSError, ValueError):
        voci = []
    # le cartelle (privato di una cartella Firma di prova) si proteggono come la privato solita
    cartelle = [norma(priv)] + [v for v in voci if os.path.isdir(v)]
    file = [v for v in voci if v not in cartelle]
    return cartelle, file


def blocca(motivo):
    sys.stderr.write(f"Bloccato dalla skill firma: {motivo} Contiene dati personali veri: usa "
                     "testo_mascherato.txt, analisi_mascherata.txt e le anteprime coperte.\n")
    sys.exit(2)


def main():
    try:
        ev = json.load(sys.stdin)
    except ValueError:
        return
    tool, inp = ev.get("tool_name", ""), ev.get("tool_input") or {}
    cartelle, file = protetti()

    if tool in ("Bash", "PowerShell"):
        cmd = str(inp.get("command", ""))
        c = os.path.normcase(cmd).replace("\\", "/")
        aghi = cartelle + ["privato/mappa", "privato/protetti", "mappa.json"] + file + \
               [os.path.basename(f) for f in file]
        if any(a and a in c for a in aghi):
            if CONSENTITI.search(cmd) and not PERICOLOSI.search(cmd):
                return
            blocca("il comando nomina un file protetto. Gli script della skill (maschera.py, compila_pdf.py, "
                   "stampa.py) passano solo se lanciati da soli: python -I \"<percorso script>\" <argomenti>, "
                   "senza variabili, ; && | o redirezioni.")
        return

    for k in ("file_path", "path", "notebook_path"):
        if not inp.get(k):
            continue
        p = norma(str(inp[k]))
        if p in file or any(p == d or p.startswith(d + "/") for d in cartelle):
            blocca(f"{os.path.basename(p)} e' protetto.")
        if tool == "Grep" and any(d.startswith(p + "/") for d in cartelle):
            blocca("la ricerca passerebbe dentro file protetti; restringila ad altre cartelle.")


if __name__ == "__main__":
    main()
