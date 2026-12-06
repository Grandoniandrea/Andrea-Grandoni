"""Copre i dati personali di un PDF PRIMA che il modello lo legga.

Uso: python -I maschera.py <contratto.pdf> <cartella Firma> <cartella di lavoro> [--automatico]
     python -I maschera.py --pulisci <cartella Firma>     (a fine lavoro: cancella mappa.json)

1. Legge il PDF sul computer dell'utente e trova i dati personali: codici fiscali, partite
   IVA, IBAN, email, PEC, telefoni, indirizzi, luogo e data di nascita, nomi di persone e di
   aziende (dove il contratto li annuncia), e i dati dell'utente presi da dati.json.
2. Apre una pagina locale (http://127.0.0.1, solo su questo computer) dove l'utente controlla
   l'elenco, toglie quello che non va coperto e aggiunge quello che manca selezionandolo nel
   testo. Nel dubbio tutto parte spuntato. Con --automatico salta la pagina e copre tutto
   quello che ha trovato (per i test).
3. Scrive nella cartella di lavoro, gia' coperti con segnaposto come [NOME_1] o [CF_1]:
     testo_mascherato.txt    il testo del contratto, pagina per pagina
     analisi_mascherata.txt  campi da riempire e punti firma (come analizza_pdf.py)
   e nella cartella <Firma>/privato/ la tabella segnaposto -> dato vero (mappa.json), che
   serve solo a compila_pdf.py per rimettere i dati veri in locale.

Il modello legge solo i due file mascherati. Questo script non stampa mai i dati trovati:
solo quanti sono e di che tipo.
"""
import contextlib
import difflib
import io
import json
import os
import re
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analizza_pdf  # noqa: E402
import pymupdf as fitz  # noqa: E402

M = r"A-ZÀ-ÖØ-Ý"          # maiuscole, anche accentate
m = r"a-zà-öø-ÿ"          # minuscole
PAROLA = rf"(?:[{M}][{m}'’]+|[{M}]{{2,}})"
NOME = rf"{PAROLA}(?:[ \t]+{PAROLA}){{1,3}}"

# dati che hanno un formato fisso: sicuri
FORMATI = [
    ("IBAN", r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,7}(?:[ ]?[A-Z0-9]{1,4})?\b"),
    ("CF", r"(?i)\b[A-Z]{6}[0-9LMNPQRSTUV]{2}[A-EHLMPR-T][0-9LMNPQRSTUV]{2}[A-Z][0-9LMNPQRSTUV]{3}[A-Z]\b"),
    ("EMAIL", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    ("PIVA", r"\b(?:IT[ ]?)?\d{11}\b"),
    ("TELEFONO", r"(?:\+39[ .]?)?\b(?:3\d{2}|0\d{1,3})[ .\-/]?\d{3,4}[ .\-]?\d{3,4}\b"),
    ("INDIRIZZO", r"(?i)\b(?:via|viale|v\.le|piazza|p\.zza|piazzale|corso|c\.so|largo|vicolo|vico|strada|"
                  r"contrada|c\.da|localit[aà]|loc\.|borgo|lungomare|frazione|fraz\.)[ \t]+[^,\n;]{2,50}?"
                  r"(?:,[ \t]*|[ \t]+)(?:n\.?[ \t]*)?\d+[A-Za-z]?(?:/[A-Za-z0-9]+)?"
                  r"(?:,?[ \t]*\d{5}[ \t]+[^\n,;()]{2,30}(?:[ \t]*\([A-Z]{2}\))?)?"),
    ("LUOGO", r"\b\d{5}[ \t]+" + rf"[{M}][{m}'’]+(?:[ \t]+[{M}][{m}'’]+)*(?:[ \t]*\([A-Z]{{2}}\))?"),
]

# dati annunciati da parole del contratto: sicuri (gruppo 1 = il dato)
SPIE = [
    ("NOME", rf"(?:sottoscritt[oa](?:/[oa])?|sig\.(?:ra)?|signor[a]?|dott\.(?:ssa)?|avv\.|ing\.|arch\.|geom\.|"
             rf"in persona del(?:la)?|nella persona di|legale rappresentante(?: pro tempore)?|"
             rf"rappresentat[oa] da|titolare)[ \t]+(?:sig\.(?:ra)?[ \t]+)?({NOME})"),
    ("LUOGO", rf"(?i:nat[oa](?:/[ao])?)[ \t]+(?i:a)[ \t]+([{M}][{m}'’]+(?:[ \t]+[{M}][{m}'’]+)*(?:[ \t]*\([A-Z]{{2}}\))?)"),
    ("DATA_NASCITA", r"(?i:nat[oa](?:/[ao])?)\b[^.\n]{0,60}?\bil[ \t]+(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4})"),
    # dove abita una persona e' un dato personale; la citta' della sede di un'azienda no (e serve per il foro)
    ("LUOGO", rf"(?i:residente|domiciliat[oa])[ \t]+(?:in|a)[ \t]+([{M}][^,\n;]{{1,40}}?)(?=,|\n|;| in via| via| di seguito|$)"),
    ("AZIENDA", rf"((?:[{M}0-9][\w&'’.\-]*[ \t]+){{0,4}}[{M}0-9][\w&'’.\-]*)[ \t]*,?[ \t]+"
                r"(?:S\.?r\.?l\.?s?|S\.?p\.?A\.?|S\.?n\.?c\.?|S\.?a\.?s\.?|S\.?s\.?|Soc\.?[ \t]+coop\.?|SRL|SPA|SNC|SAS)(?![\w.])\.?"),
]

# parole comuni dei contratti: non sono nomi
COMUNI = set("""
il lo la le gli i un una uno art articolo articoli tra fra e ed o di da del della dello dei degli delle
in con su per nel nella sul sulla al alla ai agli che non se come
committente collaboratore fornitore cliente parte parti contratto accordo codice civile penale euro
firma luogo data tribunale foro regolamento privacy gdpr legge decreto repubblica italiana italia
europea unione societa società spett spettabile gentile oggetto premesso premesse considerato
tutto ciò informazioni riservate riservatezza confidenzialità divulgazione nda ricevente divulgante
durata compenso corrispettivo pagamento fattura recesso risoluzione clausola clausole allegato
pagina totale iva studio srl spa snc sas modulo dichiarazione dati personali trattamento titolare
responsabile interessato consenso sottoscritto sottoscritta nome cognome indirizzo email telefono
gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre
lunedì martedì mercoledì giovedì venerdì sabato domenica servizi servizio prestazione prestazioni
incarico mandato opera lavoro lavori progetto video diritti autore proprietà intellettuale
condizioni generali termini disposizioni finali legale sede rappresentante dott sig avv ing
via viale piazza piazzale corso largo vicolo strada contrada località borgo lungomare frazione
""".split())

PRIO = ["IBAN", "CF", "EMAIL", "PIVA", "TELEFONO", "INDIRIZZO", "DATA_NASCITA", "AZIENDA", "NOME", "LUOGO", "ALTRO"]

MIEI = [("nome_cognome", "MIO_NOME"), ("ragione_sociale", "MIA_AZIENDA"), ("partita_iva", "MIA_PIVA"),
        ("codice_fiscale", "MIO_CF"), ("indirizzo", "MIO_INDIRIZZO"), ("pec", "MIA_PEC"),
        ("email", "MIA_EMAIL"), ("telefono", "MIO_TELEFONO"), ("rappresentante_legale", "MIO_RAPPRESENTANTE")]


def pulito(v):
    return re.sub(r"\s+", " ", v).strip(" \t,.;:")


def regex_valore(v):
    """Regex che trova il valore anche spezzato su due righe; le parole singole solo con la maiuscola."""
    parti = [re.escape(p) for p in pulito(v).split(" ") if p]
    corpo = r"\s+".join(parti)
    if len(parti) == 1 and not re.search(r"\d|@", v):
        return re.compile(rf"(?<![\w@.]){corpo}(?![\w@])")
    return re.compile(rf"(?<![\w@]){corpo}(?![\w@])", re.I)


def candidati(testo, dati):
    """Elenco di {valore, tipo, sicuro, mio} trovati nel testo."""
    trovati = {}

    def aggiungi(valore, tipo, sicuro, mio=None):
        v = pulito(valore)
        if len(v) < 3:
            return
        k = v.lower()
        if k in trovati:
            vecchio = trovati[k]
            vecchio["sicuro"] = vecchio["sicuro"] or sicuro
            if mio:
                vecchio.update(tipo=mio, mio=True)
            return
        trovati[k] = {"valore": v, "tipo": mio or tipo, "sicuro": sicuro, "mio": bool(mio)}

    # 1. i dati dell'utente, che conosciamo esattamente
    for chiave, tipo in MIEI:
        v = (dati or {}).get(chiave)
        if v and regex_valore(v).search(testo):
            aggiungi(v, tipo, True, tipo)

    # 2. formati fissi e parole spia
    for tipo, rx in FORMATI:
        for mt in re.finditer(rx, testo):
            if tipo == "TELEFONO" and re.fullmatch(r"\d{11}", re.sub(r"\D", "", mt.group(0))):
                continue
            aggiungi(mt.group(0), tipo, True)
    for tipo, rx in SPIE:
        for mt in re.finditer(rx, testo):
            v = mt.group(1)
            if tipo == "AZIENDA":
                v = re.sub(rf"^(?:(?i:tra|fra|e|la|il|per|a|ad|da|di|con|società|societa|ditta|spett\.(?:le)?)[ \t]+)+", "", v)
                if not v or v.lower() in COMUNI:
                    continue
                pieno = testo[mt.start(1):mt.end()].strip()
                pieno = pieno[pieno.find(v):] if v in pieno else pieno
                aggiungi(pieno, tipo, True)
                aggiungi(v, tipo, True)
                continue
            if tipo == "NOME":
                parole = [p for p in v.split() if p.lower() not in COMUNI]
                if len(parole) < 2:
                    continue
                v = " ".join(parole)
            aggiungi(v, tipo, True)

    # 3. sequenze di parole con la maiuscola che non sono parole comuni: forse nomi, da spuntare
    for mt in re.finditer(rf"(?<![\w.])({NOME})(?![\w])", testo):
        parole = mt.group(1).split()
        if all(p.lower().strip("'’") not in COMUNI for p in parole) and not all(p.isupper() for p in parole):
            aggiungi(mt.group(1), "NOME", False)

    # 4. via i pezzi dei dati dell'utente (es. il CAP del suo indirizzo): sono gia' coperti dal dato intero
    miei = [(pulito(dati[c]).lower(), t) for c, t in MIEI if (dati or {}).get(c)]
    trovati = {k: c for k, c in trovati.items() if c["mio"] or not any(k in mv for mv, _ in miei)}

    # 5. un dato simile a uno dell'utente ma diverso: forse c'e' un errore nel contratto
    for k, c in trovati.items():
        if c["mio"]:
            continue
        for mv, t in miei:
            if k != mv and difflib.SequenceMatcher(None, k, mv).ratio() >= 0.85:
                c["simile_a"] = t
                c["sicuro"] = True
    return list(trovati.values())


class Mappa:
    """Segnaposto -> dato vero. Le varianti (es. 'Studio Alfa' e 'Studio Alfa S.r.l.') condividono il segnaposto."""

    def __init__(self, scelti):
        self.voci = {}
        conta = {}
        aziende = []
        for c in sorted(scelti, key=lambda c: PRIO.index(c["tipo"]) if c["tipo"] in PRIO else 0):
            v = pulito(c["valore"])
            if c["tipo"] == "AZIENDA":
                base = next((a for a in aziende if v.lower().startswith(a["valore"].lower())
                             or a["valore"].lower().startswith(v.lower())), None)
                if base:
                    base["varianti"].append(v)
                    if len(v) > len(base["valore"]):
                        base["valore"] = v
                    continue
            if c.get("mio"):
                seg = f"[{c['tipo']}]"
                if seg in self.voci:
                    self.voci[seg]["varianti"].append(v)
                    continue
            else:
                tipo = c["tipo"] if c["tipo"] in PRIO else "ALTRO"
                if c.get("simile_a"):
                    tipo = "FORSE_" + c["simile_a"]
                conta[tipo] = conta.get(tipo, 0) + 1
                seg = f"[{tipo}_{conta[tipo]}]"
            voce = {"valore": v, "varianti": [v], "tipo": c["tipo"], "mio": bool(c.get("mio"))}
            self.voci[seg] = voce
            if c["tipo"] == "AZIENDA":
                aziende.append(voce)

    def regole(self):
        r = [(regex_valore(var), seg) for seg, voce in self.voci.items() for var in set(voce["varianti"])]
        return sorted(r, key=lambda x: -len(x[0].pattern))

    def copri(self, testo, regole=None):
        for rx, seg in regole or self.regole():
            testo = rx.sub(seg, testo)
        return testo

    def salva(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"segnaposto": self.voci}, f, ensure_ascii=False, indent=1)


PAGINA = """<!doctype html><html lang="it"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Dati da coprire</title>
<style>
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,Segoe UI,sans-serif;background:#0d0f10;color:#e8e8e8}
header{padding:16px 20px;border-bottom:1px solid #222;position:sticky;top:0;background:#0d0f10;z-index:2}
h1{font-size:18px;margin:0 0 4px}p{margin:0;color:#aaa;font-size:14px}
main{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:0;min-height:calc(100vh - 80px)}
#testo{padding:16px 20px;white-space:pre-wrap;font:13px/1.6 ui-monospace,Consolas,monospace;overflow:auto}
#testo h2{font:600 12px system-ui;color:#777;margin:18px 0 6px;text-transform:uppercase}
mark{background:#1EE3D3;color:#000;border-radius:3px;padding:0 2px}mark.no{background:none;color:inherit;outline:1px dashed #e0b84a}
aside{border-left:1px solid #222;padding:16px;overflow:auto;max-height:calc(100vh - 80px);position:sticky;top:80px}
.voce{display:flex;gap:8px;align-items:flex-start;padding:8px;border-radius:6px;margin-bottom:4px;background:#16191b}
.voce input[type=text]{flex:1;min-width:0;background:#0d0f10;color:#fff;border:1px solid #333;border-radius:4px;padding:4px 6px}
.tipo{font-size:11px;color:#1EE3D3;min-width:78px;padding-top:6px}.tipo.mio{color:#9ad}
.avviso{font-size:12px;color:#e0b84a}
button{font:600 15px system-ui;border:0;border-radius:6px;padding:10px 14px;cursor:pointer}
.riga{display:flex;gap:16px;align-items:center;justify-content:space-between}
#ok{background:#1EE3D3;color:#000;flex:none;padding:12px 22px}
.agg{display:flex;gap:6px;margin-bottom:12px}#sel{background:#2a2f33;color:#fff;flex:1}
#tipoSel{background:#16191b;color:#fff;border:1px solid #333;border-radius:6px;padding:0 6px}
h3{font-size:13px;color:#888;margin:14px 0 6px;font-weight:600}
@media (max-width:800px){.riga{flex-direction:column;align-items:stretch}main{grid-template-columns:1fr}aside{position:static;max-height:none;border-left:0;border-top:1px solid #222}}
</style>
<header><div class="riga"><div><h1>Controlla i dati da coprire</h1>
<p>Quello evidenziato diventa un segnaposto (es. [NOME_1]) prima che l'IA legga il contratto. Togli la spunta a quello che non va coperto,
seleziona nel testo quello che manca e premi "Copri la selezione". Questa pagina gira solo sul tuo computer.</p></div>
<button id="ok">Conferma</button></div></header>
<main><div id="testo"></div><aside>
<div class="agg"><select id="tipoSel"></select><button id="sel">Copri la selezione</button></div>
<div id="lista"></div></aside></main>
<script>
const DATI = __DATI__;
const TIPI = ["NOME","AZIENDA","CF","PIVA","IBAN","EMAIL","TELEFONO","INDIRIZZO","LUOGO","DATA_NASCITA","ALTRO"];
let voci = DATI.candidati.map(c => ({...c, on: true}));
const esc = s => s.replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
const rx = v => new RegExp(v.trim().split(/\\s+/).map(p => p.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&")).join("\\\\s+"), "gi");
function disegnaTesto(){
  let h = "";
  DATI.pagine.forEach((t, i) => {
    const r = [];
    voci.forEach(v => { if (!v.valore.trim()) return; for (const m of t.matchAll(rx(v.valore))) r.push([m.index, m.index + m[0].length, v.on]); });
    r.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
    let out = "", pos = 0;
    for (const [a, b, on] of r) { if (a < pos) continue; out += esc(t.slice(pos, a)) + `<mark class="${on ? "" : "no"}">` + esc(t.slice(a, b)) + "</mark>"; pos = b; }
    h += `<h2>Pagina ${i + 1}</h2>` + out + esc(t.slice(pos));
  });
  document.getElementById("testo").innerHTML = h;
}
function disegnaLista(){
  const L = document.getElementById("lista"); L.innerHTML = "";
  const gruppi = [["Dati trovati", v => v.sicuro && !v.mio], ["Forse nomi: togli la spunta se non lo sono", v => !v.sicuro], ["I tuoi dati", v => v.mio]];
  for (const [tit, f] of gruppi) {
    const sel = voci.filter(f); if (!sel.length) continue;
    L.insertAdjacentHTML("beforeend", `<h3>${tit}</h3>`);
    sel.forEach(v => {
      const d = document.createElement("div"); d.className = "voce";
      d.innerHTML = `<input type="checkbox" ${v.on ? "checked" : ""}><span class="tipo ${v.mio ? "mio" : ""}">${v.tipo}</span><div style="flex:1;min-width:0"><input type="text"></div>`;
      d.querySelector("input[type=text]").value = v.valore;
      if (v.simile_a) d.lastChild.insertAdjacentHTML("beforeend", `<div class="avviso">Simile a un tuo dato ma diverso: controlla che il contratto non abbia un errore.</div>`);
      d.querySelector("input[type=checkbox]").onchange = e => { v.on = e.target.checked; disegnaTesto(); };
      d.querySelector("input[type=text]").oninput = e => { v.valore = e.target.value; disegnaTesto(); };
      L.appendChild(d);
    });
  }
}
let ultimaSel = "";   // la selezione si ricorda al rilascio: scegliere il tipo dal menu non la perde
const ricorda = () => { const s = String(getSelection()).trim(); if (s) ultimaSel = s; };
document.getElementById("testo").addEventListener("mouseup", ricorda);
document.getElementById("testo").addEventListener("touchend", ricorda);
document.getElementById("sel").onclick = () => {
  const s = String(getSelection()).trim() || ultimaSel; ultimaSel = "";
  if (!s) { document.getElementById("sel").textContent = "Prima seleziona il testo"; setTimeout(() => document.getElementById("sel").textContent = "Copri la selezione", 1800); return; }
  const tipo = document.getElementById("tipoSel").value;
  voci.unshift({valore: s.replace(/\\s+/g, " "), tipo, sicuro: true, mio: false, on: true});
  disegnaLista(); disegnaTesto();
};
document.getElementById("ok").onclick = async () => {
  const scelti = voci.filter(v => v.on && v.valore.trim());
  await fetch(location.pathname + "/ok", {method: "POST", body: JSON.stringify(scelti)});
  document.body.innerHTML = "<header><h1>Fatto</h1><p>Puoi chiudere questa scheda e tornare alla chat.</p></header>";
};
document.getElementById("tipoSel").innerHTML = TIPI.map(t => `<option>${t}</option>`).join("");
disegnaLista(); disegnaTesto();
</script></html>"""


def chiedi_conferma(pagine, cands, attesa=900):
    token = secrets.token_urlsafe(16)
    risposta, fatto = {}, threading.Event()
    corpo = PAGINA.replace("__DATI__", json.dumps({"pagine": pagine, "candidati": cands}, ensure_ascii=False)
                           .replace("</", "<\\/")).encode("utf-8")

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            if self.path != f"/{token}":
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(corpo)

        def do_POST(self):
            if self.path != f"/{token}/ok":
                self.send_error(404)
                return
            n = int(self.headers.get("Content-Length", 0))
            risposta["scelti"] = json.loads(self.rfile.read(n).decode("utf-8"))
            self.send_response(204)
            self.end_headers()
            fatto.set()

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/{token}"
    print("Ho aperto nel browser la pagina di controllo dei dati da coprire. Aspetto la conferma dell'utente...\n"
          f"Se non si e' aperta: {url}", flush=True)
    webbrowser.open(url)
    ok = fatto.wait(attesa)
    srv.shutdown()
    if not ok:
        sys.exit("Nessuna conferma entro 15 minuti: niente e' stato passato al modello. Rilancia quando sei pronto.")
    return risposta["scelti"]


def registro():
    """Elenco dei file protetti letto da guardia.py: sempre nella cartella Firma solita
    (o in FIRMA_DIR), anche quando si lavora su una cartella Firma di prova."""
    base = os.environ.get("FIRMA_DIR") or os.path.join(os.path.expanduser("~"), "Documents", "Firma")
    priv = os.path.join(base, "privato")
    os.makedirs(priv, exist_ok=True)
    return os.path.join(priv, "protetti.json")


def registra_protetto(*percorsi):
    """Aggiunge file o cartelle (la cartella privato di questo lavoro) all'elenco protetto."""
    p = registro()
    try:
        with open(p, encoding="utf-8") as f:
            lista = json.load(f)
    except (OSError, ValueError):
        lista = []
    for x in percorsi:
        x = os.path.abspath(x)
        if x not in lista:
            lista.append(x)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(lista[-200:], f, ensure_ascii=False, indent=1)


def main(pdf, cartella_firma, lavoro, automatico=False):
    doc = fitz.open(pdf)
    pagine = [p.get_text() for p in doc]
    if not "".join(pagine).strip():
        sys.exit("SCANSIONE: il PDF non ha testo, quindi non si puo' coprire nulla in automatico. "
                 "Non leggerlo: chiedi all'utente se vuole procedere senza copertura o darti un PDF con testo.")
    priv = os.path.join(cartella_firma, "privato")
    os.makedirs(priv, exist_ok=True)
    registra_protetto(pdf, priv)
    dati_path = os.path.join(cartella_firma, "dati.json")
    dati = json.load(open(dati_path, encoding="utf-8")) if os.path.exists(dati_path) else {}
    tutto = "\n".join(pagine)
    cands = candidati(tutto, dati)
    # nel dubbio si copre: anche i "forse nomi" partono spuntati, l'utente toglie i falsi positivi
    scelti = cands if automatico else chiedi_conferma(pagine, cands)
    mappa = Mappa(scelti)
    regole = mappa.regole()

    os.makedirs(lavoro, exist_ok=True)
    mappa.salva(os.path.join(priv, "mappa.json"))
    with open(os.path.join(lavoro, "testo_mascherato.txt"), "w", encoding="utf-8") as f:
        for i, t in enumerate(pagine, 1):
            f.write(f"===== PAGINA {i}\n{mappa.copri(t, regole)}\n")
    buf = io.StringIO()
    firma_png = os.path.join(cartella_firma, "firma.png")
    with contextlib.redirect_stdout(buf):
        analizza_pdf.main(pdf, firma_png if os.path.exists(firma_png) else None,
                          filtro=lambda s: mappa.copri(s, regole))
    analisi = buf.getvalue().split("\n", 1)
    analisi[0] = re.sub(r"^.*?: (\d+ pagine)", r"documento: \1", analisi[0])
    with open(os.path.join(lavoro, "analisi_mascherata.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(analisi))

    conta = {}
    for seg, voce in mappa.voci.items():
        chi = "tuoi" if voce["mio"] else "altri"
        conta.setdefault(chi, {}).setdefault(voce["tipo"], 0)
        conta[chi][voce["tipo"]] += 1
    print(f"Coperti {len(mappa.voci)} dati.")
    for chi in ("altri", "tuoi"):
        if chi in conta:
            print(f"  {'dell altra parte e di terzi' if chi == 'altri' else 'tuoi'}: "
                  + ", ".join(f"{n} {t}" for t, n in sorted(conta[chi].items())))
    forse = [s for s in mappa.voci if s.startswith("[FORSE_")]
    if forse:
        print(f"ATTENZIONE: {', '.join(forse)} somiglia a un dato dell'utente ma e' diverso: "
              "chiedigli di controllare se nel contratto c'e' un errore.")
    print(f"Leggi solo: {os.path.join(lavoro, 'testo_mascherato.txt')}")
    print(f"       e: {os.path.join(lavoro, 'analisi_mascherata.txt')}")


def pulisci(cartella_firma):
    """A lavoro finito: via la tabella dei dati veri. L'elenco dei file protetti resta."""
    p = os.path.join(cartella_firma, "privato", "mappa.json")
    if os.path.exists(p):
        os.remove(p)
    print("Tabella dei dati veri cancellata.")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--pulisci":
        pulisci(sys.argv[2])
        sys.exit(0)
    args = [a for a in sys.argv[1:] if a != "--automatico"]
    if len(args) != 3:
        sys.exit(__doc__)
    main(*args, automatico="--automatico" in sys.argv)
