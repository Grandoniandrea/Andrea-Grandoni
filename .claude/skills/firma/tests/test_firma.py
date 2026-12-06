"""Test della skill /firma. Si lanciano da questa cartella con:
    python -m unittest discover -s tests -v
Usano solo materiale finto creato al volo (vedi fixture.py)."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

import cv2
import pymupdf as fitz

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(QUI), "scripts")
sys.path.insert(0, QUI)
sys.path.insert(0, SCRIPTS)
import fixture  # noqa: E402
import trova_dati  # noqa: E402

def env():
    # FIRMA_DIR la imposta Base.setUp: i test non toccano mai la cartella Firma vera
    return dict(os.environ, PYTHONIOENCODING="utf-8")


def lancia(script, *args):
    return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args],
                          capture_output=True, text=True, encoding="utf-8", env=env(), timeout=120)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def scrivi_json(path, dati):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dati, f)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.vecchio_dir = os.environ.get("FIRMA_DIR")
        os.environ["FIRMA_DIR"] = self.p("Firma")

    def tearDown(self):
        if self.vecchio_dir is None:
            os.environ.pop("FIRMA_DIR", None)
        else:
            os.environ["FIRMA_DIR"] = self.vecchio_dir
        self.tmp.cleanup()

    def p(self, nome):
        return os.path.join(self.d, nome)


class PartitaIva(unittest.TestCase):
    def test_valida_e_non_valida(self):
        self.assertTrue(trova_dati.piva_valida("01234567897"))
        self.assertFalse(trova_dati.piva_valida("01234567890"))
        self.assertFalse(trova_dati.piva_valida("123"))


class TrovaDati(Base):
    def test_fattura_emittente_e_cliente(self):
        fixture.crea_fattura(self.p("fattura.pdf"))
        r = lancia("trova_dati.py", self.p("fattura.pdf"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("01234567897", r.stdout)
        self.assertIn("FRRGLI90A41H501X", r.stdout)
        self.assertIn("giuliaferri@pec.it", r.stdout)
        self.assertIn("(NON valida)", r.stdout)          # la partita IVA del cliente


class PulisciFirma(Base):
    def test_png_trasparente_senza_segni_sul_bordo(self):
        fixture.crea_foto_firma(self.p("foto.jpg"))
        r = lancia("pulisci_firma.py", self.p("foto.jpg"), self.p("firma.png"))
        self.assertEqual(r.returncode, 0, r.stderr)
        img = cv2.imread(self.p("firma.png"), cv2.IMREAD_UNCHANGED)
        self.assertEqual(img.shape[2], 4)
        alpha = img[..., 3]
        self.assertGreater(int(alpha.max()), 200)         # c'e' inchiostro
        self.assertEqual(int(alpha[0, 0]), 0)             # lo sfondo e' trasparente
        self.assertEqual(int(alpha[-1, -1]), 0)
        self.assertLess(img.shape[0], 300)                # ritagliata, senza il segno spurio in basso


class Analizza(Base):
    def test_campi_e_punti_firma(self):
        fixture.crea_contratto(self.p("c.pdf"))
        fixture.crea_foto_firma(self.p("foto.jpg"))
        lancia("pulisci_firma.py", self.p("foto.jpg"), self.p("firma.png"))
        r = lancia("analizza_pdf.py", self.p("c.pdf"), self.p("firma.png"))
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn('FIRMA [sotto "Il Committente"]', out)
        self.assertIn('FIRMA [sotto "Il Collaboratore"]', out)
        for etichetta in ("sottoscritto/a", "nato/a a", "C.F.", "P.IVA", "residente in", "Luogo e data"):
            self.assertIn(etichetta, out, f"campo non trovato: {etichetta}")
        self.assertNotIn("ATTENZIONE tocca", out)         # le firme non toccano altro testo


class Compila(Base):
    def test_compila_firma_e_non_tocca_l_originale(self):
        fixture.crea_contratto(self.p("c.pdf"))
        fixture.crea_foto_firma(self.p("foto.jpg"))
        lancia("pulisci_firma.py", self.p("foto.jpg"), self.p("firma.png"))
        prima = sha(self.p("c.pdf"))
        piano = {"firma_png": self.p("firma.png"),
                 "testi": [{"pagina": 1, "x": 160, "y": 116, "testo": "Giulia Ferri", "size": 10}],
                 "firme": [{"pagina": 1, "rect": [336, 351, 483, 374]}]}
        scrivi_json(self.p("piano.json"), piano)
        r = lancia("compila_pdf.py", self.p("c.pdf"), self.p("piano.json"),
                   self.p("c - firmato.pdf"), self.p("anteprime"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sha(self.p("c.pdf")), prima)     # originale intatto
        out = fitz.open(self.p("c - firmato.pdf"))
        self.assertIn("Giulia Ferri", out[0].get_text())
        self.assertEqual(len(out[0].get_images()), 1)     # la firma e' dentro
        self.assertTrue(os.path.exists(self.p(os.path.join("anteprime", "pagina_1.png"))))

    def test_rifiuta_di_sovrascrivere_l_originale(self):
        fixture.crea_contratto(self.p("c.pdf"))
        scrivi_json(self.p("piano.json"), {})
        r = lancia("compila_pdf.py", self.p("c.pdf"), self.p("piano.json"), self.p("c.pdf"), self.p("a"))
        self.assertNotEqual(r.returncode, 0)


class Maschera(Base):
    """I dati di terzi non devono comparire in nessun file che legge il modello."""

    def prepara(self):
        fixture.crea_nda(self.p("nda.pdf"))
        os.makedirs(self.p("Firma"))
        scrivi_json(self.p(os.path.join("Firma", "dati.json")), fixture.DATI_UTENTE)
        r = lancia("maschera.py", self.p("nda.pdf"), self.p("Firma"), self.p("lavoro"), "--automatico")
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def leggi(self, nome):
        with open(self.p(os.path.join("lavoro", nome)), encoding="utf-8") as f:
            return f.read()

    def test_niente_dati_di_terzi_per_il_modello(self):
        r = self.prepara()
        testo = self.leggi("testo_mascherato.txt") + self.leggi("analisi_mascherata.txt") + r.stdout
        for dato in fixture.DATI_TERZI:
            self.assertNotIn(dato, testo, f"dato di terzi visibile: {dato}")
        for seg in ("[NOME_1]", "[AZIENDA_1]", "[CF_1]", "[IBAN_1]", "[MIO_NOME]", "[MIA_PIVA]"):
            self.assertIn(seg, testo)
        self.assertIn("Tribunale di Milano", testo)      # la citta' del foro resta: serve all'analisi
        self.assertIn('FIRMA [sotto "Il Ricevente"]', testo)
        self.assertNotIn("nda.pdf", self.leggi("analisi_mascherata.txt"))

    def test_mappa_privata_e_originale_protetto(self):
        self.prepara()
        with open(self.p(os.path.join("Firma", "privato", "mappa.json")), encoding="utf-8") as f:
            mappa = json.load(f)["segnaposto"]
        valori = {v["valore"] for v in mappa.values()}
        self.assertIn("Marco Bianchi", valori)
        self.assertTrue(mappa["[MIO_NOME]"]["mio"])
        with open(self.p(os.path.join("Firma", "privato", "protetti.json")), encoding="utf-8") as f:
            self.assertIn(os.path.abspath(self.p("nda.pdf")), json.load(f))

    def test_scansione_rifiutata(self):
        doc = fitz.open()
        doc.new_page()
        doc.save(self.p("scansione.pdf"))
        r = lancia("maschera.py", self.p("scansione.pdf"), self.p("Firma"), self.p("lavoro"), "--automatico")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SCANSIONE", r.stderr)

    def test_compila_rimette_i_dati_veri_e_copre_le_anteprime(self):
        self.prepara()
        fixture.crea_foto_firma(self.p("foto.jpg"))
        lancia("pulisci_firma.py", self.p("foto.jpg"), self.p("firma.png"))
        piano = {"firma_png": self.p("firma.png"),
                 "testi": [{"pagina": 1, "x": 118, "y": 253, "testo": "Roma, [MIO_NOME] per [AZIENDA_1]", "size": 9}],
                 "firme": [{"pagina": 1, "rect": [326, 314, 448, 340]}]}
        scrivi_json(self.p("piano.json"), piano)
        mappa = self.p(os.path.join("Firma", "privato", "mappa.json"))
        r = lancia("compila_pdf.py", self.p("nda.pdf"), self.p("piano.json"), self.p("nda - firmato.pdf"),
                   self.p("anteprime"), "--mappa", mappa)
        self.assertEqual(r.returncode, 0, r.stderr)
        firmato = fitz.open(self.p("nda - firmato.pdf"))[0].get_text()
        self.assertIn("Roma, Giulia Ferri per Studio Alfa", firmato)   # dati veri nel PDF
        self.assertNotIn("[", firmato)
        # l'anteprima ha riquadri scuri dove c'erano i dati di terzi
        img = cv2.imread(self.p(os.path.join("anteprime", "pagina_1.png")), cv2.IMREAD_GRAYSCALE)
        self.assertGreater(int((img < 60).sum()), 20000)                 # tanti pixel scuri = riquadri
        bad = dict(piano, testi=[{"pagina": 1, "x": 10, "y": 10, "testo": "[NOME_99]"}])
        scrivi_json(self.p("piano_bad.json"), bad)
        r3 = lancia("compila_pdf.py", self.p("nda.pdf"), self.p("piano_bad.json"), self.p("x.pdf"),
                    self.p("a"), "--mappa", mappa)
        self.assertNotEqual(r3.returncode, 0)                            # segnaposto inventato


class Guardia(Base):
    def chiedi(self, tool, inp):
        return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "guardia.py")],
                              input=json.dumps({"tool_name": tool, "tool_input": inp}),
                              capture_output=True, text=True, env=env(), timeout=30).returncode

    def test_blocca_i_file_veri_e_lascia_gli_script(self):
        fixture.crea_nda(self.p("nda.pdf"))
        os.makedirs(self.p("Firma"))
        scrivi_json(self.p(os.path.join("Firma", "dati.json")), fixture.DATI_UTENTE)
        lancia("maschera.py", self.p("nda.pdf"), self.p("Firma"), self.p("lavoro"), "--automatico")
        pdf = self.p("nda.pdf")
        mappa = self.p(os.path.join("Firma", "privato", "mappa.json"))
        self.assertEqual(self.chiedi("Read", {"file_path": pdf}), 2)
        self.assertEqual(self.chiedi("Read", {"file_path": mappa}), 2)
        self.assertEqual(self.chiedi("Grep", {"pattern": "x", "path": self.p("Firma")}), 2)
        self.assertEqual(self.chiedi("Bash", {"command": f'python -c "print(open(r\'{pdf}\').read())"'}), 2)
        self.assertEqual(self.chiedi("Bash", {"command": "pdftotext nda.pdf -"}), 2)
        self.assertEqual(self.chiedi("Bash", {"command": f'python -I "/s/scripts/compila_pdf.py" "{pdf}" p o a'}), 0)
        self.assertEqual(self.chiedi("Bash", {"command": f'python -I "/s/scripts/compila_pdf.py" "{pdf}" p o a; cat "{pdf}"'}), 2)
        self.assertEqual(self.chiedi("Read", {"file_path": self.p(os.path.join("lavoro", "testo_mascherato.txt"))}), 0)
        self.assertEqual(self.chiedi("Bash", {"command": "ls -la"}), 0)

    def test_protegge_anche_una_cartella_firma_di_prova(self):
        fixture.crea_nda(self.p("nda2.pdf"))
        os.makedirs(self.p("Prova"))
        scrivi_json(self.p(os.path.join("Prova", "dati.json")), fixture.DATI_UTENTE)
        r = lancia("maschera.py", self.p("nda2.pdf"), self.p("Prova"), self.p("lavoro2"), "--automatico")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.chiedi("Read", {"file_path": self.p(os.path.join("Prova", "privato", "mappa.json"))}), 2)
        self.assertEqual(self.chiedi("Read", {"file_path": self.p("nda2.pdf")}), 2)


if __name__ == "__main__":
    unittest.main()
