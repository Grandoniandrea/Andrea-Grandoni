"""Compila un PDF secondo un piano JSON e crea le anteprime delle pagine toccate.

Uso: python -I compila_pdf.py <originale.pdf> <piano.json> <uscita.pdf> <cartella_anteprime>
                              [--mappa <Firma>/privato/mappa.json] [--apri]

Piano (tutte le chiavi facoltative tranne quelle usate):
{
  "firma_png": "C:/Users/.../Firma/firma.png",
  "campi":  {"Nome campo modulo": "valore"},
  "testi":  [{"pagina": 5, "x": 262, "y": 364, "testo": "[MIO_NOME]", "size": 12}],
  "firme":  [{"pagina": 5, "rect": [112, 584, 262, 614]}]
}
"pagina" parte da 1. "y" e' la linea di base del testo. "rect" e' x0, y0, x1, y1.

--mappa (quando il contratto e' stato coperto con maschera.py):
  - nei valori di "campi" e "testi" i segnaposto come [MIO_NOME] o [NOME_1] diventano i dati
    veri, QUI sul computer: il modello scrive il piano solo con i segnaposto;
  - nelle anteprime i dati dell'altra parte e di terzi sono coperti da riquadri col segnaposto,
    cosi' il modello puo' controllare l'impaginazione senza vederli. Il PDF firmato invece e'
    completo e vero.
--apri: apre il PDF firmato nel lettore PDF dell'utente, che lo controlla con i dati veri.
Non sovrascrive mai l'originale.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import pymupdf as fitz

SEGNAPOSTO = re.compile(r"\[[A-Z_]+(?:_\d+)?\]")


def carica_mappa(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["segnaposto"]


def sostituisci(testo, mappa):
    def vero(m):
        if m.group(0) not in mappa:
            sys.exit(f"Segnaposto sconosciuto: {m.group(0)} (vedi testo_mascherato.txt)")
        return mappa[m.group(0)]["valore"]
    return SEGNAPOSTO.sub(vero, testo)


def copri_anteprima(page, mappa):
    """Riquadri scuri col segnaposto sopra i dati che non sono dell'utente (solo per l'anteprima)."""
    voci = [(var, seg) for seg, voce in mappa.items() if not voce.get("mio") for var in set(voce["varianti"])]
    coperti = []
    for var, seg in sorted(voci, key=lambda x: -len(x[0])):     # prima i piu' lunghi
        for r in page.search_for(var):
            if any(c.contains(r) for c in coperti):                 # pezzo di un dato gia' coperto
                continue
            coperti.append(r)
            page.draw_rect(r, color=None, fill=(0.15, 0.15, 0.15), overlay=True)
            size = max(5, min(9, r.height * 0.7))
            page.insert_text((r.x0 + 1, r.y1 - r.height * 0.22), seg, fontsize=size,
                             color=(1, 1, 1), overlay=True)


def registra_protetto(*percorsi):
    """Aggiunge i file con dati veri all'elenco che guardia.py tiene lontano dal modello
    (sempre nella cartella Firma solita o in FIRMA_DIR, come fa maschera.py)."""
    base = os.environ.get("FIRMA_DIR") or os.path.join(os.path.expanduser("~"), "Documents", "Firma")
    os.makedirs(os.path.join(base, "privato"), exist_ok=True)
    p = os.path.join(base, "privato", "protetti.json")
    try:
        with open(p, encoding="utf-8") as f:
            lista = json.load(f)
    except (OSError, ValueError):
        lista = []
    for x in map(os.path.abspath, percorsi):
        if x not in lista:
            lista.append(x)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(lista[-200:], f, ensure_ascii=False, indent=1)


def apri(path):
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa: S606
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])


def main(src, piano_path, out, cartella_prev, mappa_path=None, aprire=False):
    if os.path.abspath(src).lower() == os.path.abspath(out).lower():
        sys.exit("L'uscita deve essere un file diverso dall'originale")
    with open(piano_path, encoding="utf-8") as f:
        piano = json.load(f)
    mappa = carica_mappa(mappa_path) if mappa_path else None
    vero = (lambda s: sostituisci(s, mappa)) if mappa else (lambda s: s)
    doc = fitz.open(src)
    toccate = set()

    campi = {k: vero(v) if isinstance(v, str) else v for k, v in (piano.get("campi") or {}).items()}
    if campi:
        for page in doc:
            for w in page.widgets() or []:
                if w.field_name in campi:
                    w.field_value = campi[w.field_name]
                    w.update()
                    toccate.add(page.number)
        mancanti = set(campi) - {w.field_name for p in doc for w in (p.widgets() or [])}
        if mancanti:
            print(f"Campi non trovati nel modulo: {sorted(mancanti)}")

    for t in piano.get("testi") or []:
        page = doc[t["pagina"] - 1]
        page.insert_text((t["x"], t["y"]), vero(t["testo"]), fontname=t.get("font", "tiro"),
                         fontsize=t.get("size", 11))
        toccate.add(page.number)

    firme = piano.get("firme") or []
    if firme:
        png = piano.get("firma_png")
        if not png or not os.path.exists(png):
            sys.exit(f"Firma non trovata: {png}")
        for fm in firme:
            page = doc[fm["pagina"] - 1]
            page.insert_image(fitz.Rect(fm["rect"]), filename=png, keep_proportion=True)
            toccate.add(page.number)

    doc.save(out, garbage=3, deflate=True)
    if mappa:
        registra_protetto(out)
    os.makedirs(cartella_prev, exist_ok=True)
    for n in sorted(toccate):
        if mappa:
            copri_anteprima(doc[n], mappa)   # solo in memoria: il PDF salvato resta intatto
        p = os.path.join(cartella_prev, f"pagina_{n + 1}.png")
        doc[n].get_pixmap(dpi=110).save(p)
        print(f"Anteprima{' (dati di terzi coperti)' if mappa else ''}: {p}")
    with open(out, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    print(f"Salvato: {out}\nsha256: {h}")
    if aprire:
        apri(out)
        print("Aperto nel lettore PDF dell'utente.")


if __name__ == "__main__":
    a = sys.argv[1:]
    aprire = "--apri" in a
    a = [x for x in a if x != "--apri"]
    mappa_path = None
    if "--mappa" in a:
        i = a.index("--mappa")
        mappa_path = a[i + 1]
        del a[i:i + 2]
    if len(a) != 4:
        sys.exit(__doc__)
    main(*a, mappa_path=mappa_path, aprire=aprire)
