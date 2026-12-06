"""Analizza un PDF da compilare: campi modulo, spazi da riempire, punti firma.

Uso: python -I analizza_pdf.py <contratto.pdf> [<firma.png>]

Stampa, pagina per pagina:
  - CAMPO MODULO: campi compilabili veri (AcroForm), con nome e valore attuale
  - DA RIEMPIRE: ogni spazio "____" (con l'etichetta che lo precede) e ogni etichetta breve
    che finisce con ":" seguita da spazio vuoto, con il punto dove scrivere (x, y di base)
  - FIRMA [sotto "..."]: punti da firmare, con l'intestazione in grassetto sopra (di chi e'
    la firma) e il rettangolo suggerito per l'immagine; avviso se tocca altro testo
  - LINEA: righe orizzontali disegnate: il testo non deve finirci sopra
Coordinate in punti PDF, origine in alto a sinistra. Sono proposte da controllare
sempre sull'anteprima: possono esserci falsi positivi e spazi mancati.
"""
import re
import sys
import pymupdf as fitz

PAROLE_FIRMA = re.compile(r"\b(firma|signature|signed|sign here)\b", re.I)


def righe(page):
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            chars = [c for s in l["spans"] for c in s["chars"]]
            testo = "".join(c["c"] for c in chars)
            if not testo.strip():
                continue
            gruppi, cur, label = [], None, ""
            for c in chars:
                if c["c"] == "_":
                    if cur is None:
                        cur = [c["bbox"][0], c["bbox"][2], 1, label.strip()]
                        label = ""
                    else:
                        cur[1], cur[2] = c["bbox"][2], cur[2] + 1
                else:
                    if cur is not None:
                        if cur[2] >= 4:
                            gruppi.append(cur)
                        cur = None
                    label += c["c"]
            if cur is not None and cur[2] >= 4:
                gruppi.append(cur)
            sp = l["spans"][0]
            out.append({
                "testo": testo.strip(),
                "bbox": fitz.Rect(l["bbox"]),
                "base": sp["origin"][1],
                "size": sp["size"],
                "gruppi": [(g[0], g[1], g[3]) for g in gruppi],
                "bold": any((s["flags"] & 16) or "bold" in s["font"].lower() for s in l["spans"]),
            })
    out.sort(key=lambda o: (round(o["bbox"].y0), o["bbox"].x0))
    return out


def linee_disegnate(page):
    out = []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                p1, p2 = it[1], it[2]
                if abs(p1.y - p2.y) < 1 and abs(p2.x - p1.x) > 60:
                    out.append((min(p1.x, p2.x), max(p1.x, p2.x), p1.y))
            elif it[0] == "re" and it[1].height < 2 and it[1].width > 60:
                out.append((it[1].x0, it[1].x1, it[1].y0))
    return sorted(set((round(a, 1), round(b, 1), round(c, 1)) for a, b, c in out), key=lambda t: t[2])


def sovrapposti(o, x0, x1):
    return o["bbox"].x1 > x0 and o["bbox"].x0 < x1


def rect_firma(rr, linee, r, x0, x1, aspect, page, sotto_label):
    """Rettangolo per la firma che poggia sulla riga senza toccare il testo vicino."""
    b = r["bbox"]
    h = r["size"] * 2.6
    bottom = b.y1 + (2 if sotto_label is None else 3)
    top_min = max([o["bbox"].y1 for o in rr if o is not r and sovrapposti(o, x0, x1)
                   and o["bbox"].y1 <= b.y0 + 2] + [0]) + 1
    sotto = [o["bbox"].y0 for o in rr if o is not r and sovrapposti(o, x0, x1) and o["bbox"].y0 >= b.y1 - 2]
    sotto += [y for a, bx, y in linee if bx > x0 and a < x1 and y >= b.y1 - 2]
    bottom_max = (min(sotto) if sotto else page.rect.height - 30) - 1
    bottom = min(bottom, bottom_max)
    top = bottom - h
    if top < top_min:
        bottom = min(top_min + h, bottom_max)
        top = max(top_min, bottom - h)
    h = bottom - top
    w = min(h * aspect, x1 - x0)
    h = w / aspect
    return fitz.Rect(x0, bottom - h, x0 + w, bottom)


def main(pdf, firma_png=None, filtro=None):
    """filtro: funzione applicata al testo prima di stamparlo (maschera.py ci copre i dati)."""
    aspect = 4.7
    if firma_png:
        pix = fitz.Pixmap(firma_png)
        aspect = pix.width / pix.height
    doc = fitz.open(pdf)
    print(f"{pdf}: {len(doc)} pagine, rapporto firma {aspect:.2f}")
    for pi, page in enumerate(doc, start=1):
        W = page.rect.width
        rr = righe(page)
        if filtro:
            for o in rr:
                o["testo"] = filtro(o["testo"])
                o["gruppi"] = [(a, b, filtro(lab)) for a, b, lab in o["gruppi"]]
        linee = linee_disegnate(page)
        trovato = []
        for w in page.widgets() or []:
            trovato.append(f"  CAMPO MODULO '{w.field_name}' ({w.field_type_string}) "
                           f"{tuple(round(v) for v in w.rect)} valore={w.field_value!r}")

        def di_chi(r, x0, x1):
            sopra = [o["testo"] for o in rr if o["bold"] and o["bbox"].y1 <= r["bbox"].y0 + 1
                     and len(o["testo"]) <= 60 and sovrapposti(o, x0 - 40, x1)]
            return sopra[-1] if sopra else "?"

        def firma(r, x0, x1, desc, sotto_label=None):
            rect = rect_firma(rr, linee, r, x0, x1, aspect, page, sotto_label)
            tocca = [o["testo"][:40] for o in rr if o is not r and o["bbox"].intersects(rect)]
            avviso = f"  ATTENZIONE tocca: {tocca}" if tocca else ""
            trovato.append(f"  FIRMA [sotto \"{di_chi(r, min(r['bbox'].x0, x0), x1)}\"] \"{desc[:50]}\" -> rect "
                           f"{[round(v) for v in rect]}{avviso}")

        for r in rr:
            t, b = r["testo"], r["bbox"]
            if r["gruppi"]:
                solo_righe = not re.sub(r"[_\s]", "", t)
                for g0, g1, label in r["gruppi"]:
                    if solo_righe:
                        # riga "_____" con l'etichetta sotto o sopra (es. "Firma" stampato sotto)
                        vicine = [o for o in rr if o is not r and sovrapposti(o, g0, g1)
                                  and abs(o["bbox"].y0 - b.y1) < r["size"] * 1.8
                                  or (o is not r and sovrapposti(o, g0, g1) and abs(b.y0 - o["bbox"].y1) < r["size"] * 0.8)]
                        etich = " / ".join(o["testo"] for o in vicine)
                        if PAROLE_FIRMA.search(etich):
                            sotto = [o for o in vicine if o["bbox"].y0 >= b.y1 - 1]
                            firma(r, g0 + 6, g1, f"____ ({etich})", sotto[0] if sotto else None)
                        else:
                            trovato.append(f"  DA RIEMPIRE \"____\" (etichetta vicina: \"{etich[:50]}\") -> "
                                           f"testo a x={round(g0 + 4)} y={round(r['base'] - 2)} (size {r['size']:.0f})")
                    elif PAROLE_FIRMA.search(label):
                        firma(r, g0 + 6, g1, f"{label} ____")
                    else:
                        trovato.append(f"  DA RIEMPIRE \"{label[-45:]} ____\" -> testo a x={round(g0 + 4)} "
                                       f"y={round(r['base'] - 2)} largo {round(g1 - g0)} (size {r['size']:.0f})")
                continue
            breve = len(t) <= 70
            dopo = [o for o in rr if o["bbox"].y0 > b.y1 - 1 and sovrapposti(o, b.x0, W)]
            spazio_sotto = (min(o["bbox"].y0 for o in dopo) - b.y1) if dopo else 999
            if breve and t.rstrip().endswith(":") and PAROLE_FIRMA.search(t):
                firma(r, b.x1 + 8, W - 50, t)
            elif breve and t.rstrip().endswith(":") and spazio_sotto > r["size"] * 1.2:
                trovato.append(f"  DA RIEMPIRE \"{t[:60]}\" -> testo a x={round(b.x1 + 6)} "
                               f"y={round(r['base'])} (size {r['size']:.0f})")
        for a, bx, y in linee:
            trovato.append(f"  LINEA y={y} da x={a} a x={bx}")
        if trovato:
            print(f"\n=== PAGINA {pi} ({W:.0f}x{page.rect.height:.0f})")
            print("\n".join(trovato))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])
