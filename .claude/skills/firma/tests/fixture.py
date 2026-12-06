"""Materiale finto per i test e per gli esempi: contratto, foto di una firma, fattura.
Tutto inventato (persona e aziende non esistono). Nessun dato reale."""
import cv2
import pymupdf as fitz
import numpy as np


def crea_contratto(path):
    """Contratto di una pagina: campi '____' nel testo, luogo e data, due firme affiancate."""
    doc = fitz.open()
    p = doc.new_page()
    y = [70]

    def t(s, x=60, size=11, bold=False):
        p.insert_text((x, y[0]), s, fontname="hebo" if bold else "helv", fontsize=size)
        y[0] += size * 1.7

    t("CONTRATTO DI COLLABORAZIONE OCCASIONALE", size=14, bold=True)
    y[0] += 8
    t('Tra Studio Alfa S.r.l., con sede in Milano, di seguito "Committente",')
    t("e il/la sottoscritto/a ______________________________ nato/a a ____________________")
    t("C.F. ______________________ P.IVA ______________________")
    t('residente in ________________________________________________, di seguito "Collaboratore".')
    y[0] += 6
    t("Art. 1 - Il Collaboratore realizza 3 video promozionali entro il 31/01/2027.")
    t("Art. 2 - Compenso: 900 euro, pagamento a 60 giorni dalla fattura.")
    t("Art. 3 - Il Collaboratore cede in esclusiva e senza limiti di tempo tutti i diritti sui video.")
    t("Art. 4 - In caso di ritardo e' prevista una penale di 100 euro per ogni giorno.")
    t("Art. 5 - Il contratto si rinnova tacitamente di anno in anno salvo disdetta.")
    y[0] += 14
    t("Luogo e data: ______________________")
    y[0] += 20
    yy = y[0]
    p.insert_text((60, yy), "Il Committente", fontname="hebo", fontsize=11)
    p.insert_text((330, yy), "Il Collaboratore", fontname="hebo", fontsize=11)
    p.insert_text((60, yy + 40), "_________________________", fontname="helv", fontsize=11)
    p.insert_text((330, yy + 40), "_________________________", fontname="helv", fontsize=11)
    p.insert_text((60, yy + 56), "Firma", fontname="helv", fontsize=9)
    p.insert_text((330, yy + 56), "Firma", fontname="helv", fontsize=9)
    doc.save(path)


DATI_UTENTE = {"nome_cognome": "Giulia Ferri", "ragione_sociale": "Giulia Ferri Design",
               "partita_iva": "01234567897", "codice_fiscale": "FRRGLI90A41H501X",
               "indirizzo": "Via dei Mille 12, 00185 Roma (RM)", "pec": "giuliaferri@pec.it",
               "citta_firma": "Roma", "email": "ciao@giuliaferri.it", "telefono": None,
               "rappresentante_legale": None, "note": ""}

# dati dell'altra parte e di terzi nell'NDA finto: nessuno deve arrivare al modello
DATI_TERZI = ["Studio Alfa", "Marco Bianchi", "Bergamo", "03/04/1978", "BNCMRC78D03A794K",
              "m.bianchi@studioalfa.it", "02 8765 4321", "09876543210", "Corso Buenos Aires 5",
              "IT60 X054 2811 1010 0000 0123 456", "Laura Conti", "347 123 4567"]


def crea_nda(path):
    """NDA finto pieno di dati personali dell'altra parte, di un terzo e dell'utente."""
    doc = fitz.open()
    p = doc.new_page()
    y = [60]

    def t(s, size=10, bold=False):
        p.insert_text((50, y[0]), s, fontname="hebo" if bold else "helv", fontsize=size)
        y[0] += size * 1.8

    t("ACCORDO DI RISERVATEZZA", 14, True)
    t("Tra Studio Alfa S.r.l., con sede legale in Milano, Corso Buenos Aires 5, 20124 Milano (MI),")
    t("P.IVA 09876543210, in persona del legale rappresentante Marco Bianchi, nato a Bergamo (BG) il 03/04/1978,")
    t('C.F. BNCMRC78D03A794K, email m.bianchi@studioalfa.it, tel. 02 8765 4321, di seguito "Divulgante",')
    t("e Giulia Ferri, titolare di Giulia Ferri Design, P.IVA 01234567897, C.F. FRRGLI90A41H501X,")
    t('con sede in Via dei Mille 12, 00185 Roma (RM), di seguito "Ricevente".')
    t("Art. 1 - Il Ricevente non divulga le informazioni ricevute da Studio Alfa.")
    t("Art. 2 - I pagamenti avvengono sul conto IBAN IT60 X054 2811 1010 0000 0123 456.")
    t("Art. 3 - Referente operativo: Laura Conti, cell. 347 123 4567.")
    t("Art. 4 - Durata 5 anni. Foro competente: Tribunale di Milano.")
    y[0] += 10
    t("Luogo e data: ______________________")
    y[0] += 20
    yy = y[0]
    p.insert_text((50, yy), "Per Studio Alfa S.r.l.", fontname="hebo", fontsize=10)
    p.insert_text((320, yy), "Il Ricevente", fontname="hebo", fontsize=10)
    p.insert_text((50, yy + 40), "_________________________", fontname="helv", fontsize=10)
    p.insert_text((320, yy + 40), "_________________________", fontname="helv", fontsize=10)
    p.insert_text((50, yy + 55), "Firma", fontname="helv", fontsize=9)
    p.insert_text((320, yy + 55), "Firma", fontname="helv", fontsize=9)
    doc.save(path)


def crea_fattura(path):
    """Fattura finta: emittente (partita IVA valida) e cliente (partita IVA non valida)."""
    doc = fitz.open()
    p = doc.new_page()
    y = 60
    righe = ["Giulia Ferri Design di Giulia Ferri", "Via dei Mille 12, 00185 Roma (RM)",
             "P.IVA 01234567897 - C.F. FRRGLI90A41H501X", "PEC giuliaferri@pec.it", "",
             "FATTURA N. 12/2026 del 15/11/2026", "", "Spett.le Studio Alfa S.r.l.",
             "Corso Buenos Aires 5, 20124 Milano (MI)", "P.IVA 09876543210", "",
             "Servizi video   900,00 euro"]
    for s in righe:
        p.insert_text((60, y), s, fontsize=11)
        y += 18
    doc.save(path)


def crea_foto_firma(path):
    """Finta foto di una firma su carta: sfondo grigio, luce non uniforme, rumore,
    un segno spurio sul bordo. Firma disegnata con una curva, senza font."""
    rng = np.random.default_rng(7)
    W, H = 1280, 300
    img = np.full((H, W), 190, np.uint8)
    x = np.linspace(80, 1100, 400)
    y = 150 + 70 * np.sin(x / 55) * np.exp(-((x - 600) / 700) ** 2) - 0.04 * (x - 80)
    pts = np.stack([x, y], 1).astype(np.int32)
    cv2.polylines(img, [pts], False, 40, 7, cv2.LINE_AA)
    cv2.line(img, (90, 60), (210, 230), 40, 6, cv2.LINE_AA)
    cv2.line(img, (900, 285), (905, 299), 50, 4)           # segno spurio sul bordo
    a = img.astype(np.float32)
    a *= np.linspace(1.0, 0.78, W)[None, :] * np.linspace(1.0, 0.9, H)[:, None]
    a += rng.normal(0, 4, a.shape)
    cv2.imwrite(path, np.clip(a, 0, 255).astype(np.uint8))
