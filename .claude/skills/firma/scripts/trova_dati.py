"""Trova i dati aziendali (ragione sociale, P.IVA, codice fiscale, indirizzo, email, PEC)
per la prima configurazione della skill. Si usa UNA volta sola, poi i dati stanno in dati.json.

Uso: python -I trova_dati.py <fattura.pdf | visura.pdf | https://sito.it>

Fonti, dalla migliore: una fattura emessa o la visura camerale (PDF) hanno dati ufficiali
e aggiornati; il sito (home piu' privacy, cookie, note legali, contatti) spesso ha dati vecchi.
Stampa i candidati con la fonte. Non salva niente: si confermano con l'utente.
"""
import html
import re
import sys
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (compatible; firma-skill/1.0)"
PAGINE = re.compile(r"privacy|cookie|note[-_]?legali|legal|contatt|contact|chi[-_]?siamo|about|"
                    r"impressum|termini|condizioni|terms|azienda|company", re.I)


def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        cs = r.headers.get_content_charset() or "utf-8"
        return r.read(2_000_000).decode(cs, "replace")


def testo(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|td|tr|footer|section)>", "\n", h)
    h = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return "\n".join(re.sub(r"[ \t\xa0]+", " ", l).strip() for l in h.splitlines() if l.strip())


def piva_valida(p):
    """Controllo del carattere di controllo della partita IVA italiana."""
    if not re.fullmatch(r"\d{11}", p):
        return False
    s = 0
    for i, c in enumerate(p[:10]):
        n = int(c)
        if i % 2:
            n *= 2
            n = n - 9 if n > 9 else n
        s += n
    return (10 - s % 10) % 10 == int(p[10])


def cerca(t):
    out = {}
    for m in re.finditer(r"(?i)(?:p\.?\s?iva|partita\s+iva|vat(?:\s+number)?|c\.?f\.?\s*/\s*p\.?\s?iva)"
                         r"[^\d]{0,25}(?:IT\s?)?(\d{11})", t):
        out.setdefault("partita_iva", set()).add(m.group(1) + ("" if piva_valida(m.group(1)) else "  (NON valida)"))
    for m in re.finditer(r"\b([A-Z]{6}\d{2}[A-EHLMPRST]\d{2}[A-Z]\d{3}[A-Z])\b", t):
        out.setdefault("codice_fiscale", set()).add(m.group(1))
    for m in re.finditer(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t):
        e = m.group(0).rstrip(".")
        chiave = "pec" if re.search(r"pec|legalmail|postacert|arubapec", e, re.I) else "email"
        out.setdefault(chiave, set()).add(e)
    for l in t.splitlines():
        if len(l) > 200:
            continue
        if re.search(r"\b\d{5}\b", l) and re.search(r"(?i)\b(via|viale|piazza|corso|largo|strada|contrada|"
                                                     r"vicolo|borgo|localit[aà])\b", l):
            out.setdefault("indirizzo", set()).add(l)
        if re.search(r"(?i)\b(s\.?r\.?l\.?s?|s\.?p\.?a\.?|s\.?n\.?c\.?|s\.?a\.?s\.?|ditta|"
                     r"ragione sociale|titolare del trattamento)\b", l):
            out.setdefault("ragione_sociale (righe candidate)", set()).add(l)
        if re.search(r"(?i)\brea\b", l):
            out.setdefault("rea", set()).add(l)
    return out


def da_pdf(path):
    import pymupdf as fitz
    t = "\n".join(p.get_text() for p in fitz.open(path))
    if not t.strip():
        sys.exit("Il PDF non ha testo (e' una scansione): leggilo dall'immagine o chiedi i dati")
    return t


def stampa(trovati, fonti):
    print(f"Fonti lette: {len(fonti)}")
    for p in sorted(fonti):
        print(f"  {p}")
    if not trovati:
        print("\nNessun dato aziendale trovato: chiedili all'utente.")
    for k in ("ragione_sociale (righe candidate)", "partita_iva", "codice_fiscale", "indirizzo", "rea", "pec", "email"):
        if k in trovati:
            print(f"\n{k}:")
            for v, p in list(trovati[k].items())[:6]:
                print(f"  {v}   [da {p}]")


def main(url):
    if url.lower().endswith(".pdf"):
        trovati = {}
        for k, vals in cerca(da_pdf(url)).items():
            for v in vals:
                trovati.setdefault(k, {})[v] = url
        print("ATTENZIONE: in una fattura ci sono anche i dati del CLIENTE: tieni solo quelli dell'emittente.")
        return stampa(trovati, {url})
    if not url.startswith("http"):
        url = "https://" + url
    pagine, visti = [url], set()
    try:
        home = scarica(url)
    except Exception as e:
        sys.exit(f"Non riesco ad aprire {url}: {e}")
    host = urllib.parse.urlparse(url).netloc
    for href in re.findall(r'href=["\']([^"\'#]+)', home):
        full = urllib.parse.urljoin(url, href)
        if (urllib.parse.urlparse(full).netloc == host and PAGINE.search(href) and full not in pagine
                and not re.search(r"\.(css|js|png|jpe?g|svg|gif|webp|pdf|xml|json)(\?|$)", full, re.I)):
            pagine.append(full)
    trovati = {}
    for p in pagine[:8]:
        try:
            t = testo(home if p == url else scarica(p))
        except Exception as e:
            print(f"(saltata {p}: {e})")
            continue
        visti.add(p)
        for k, vals in cerca(t).items():
            for v in vals:
                trovati.setdefault(k, {}).setdefault(v, p)
    stampa(trovati, visti)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
