"""Stampa il PDF firmato sulla stampante predefinita.

Uso:
  python -I stampa.py --info                 mostra la stampante predefinita (non stampa)
  python -I stampa.py <file.pdf> --conferma  stampa davvero

Si lancia con --conferma solo dopo il si' dell'utente, dicendogli prima quale stampante.
Windows: usa il programma predefinito per i PDF (verbo "print").
macOS e Linux: usa `lp`.
"""
import os
import platform
import subprocess
import sys


def predefinita():
    sistema = platform.system()
    try:
        if sistema == "Windows":
            out = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "(Get-CimInstance Win32_Printer | Where-Object Default).Name"],
                capture_output=True, text=True, timeout=30).stdout.strip()
        else:
            out = subprocess.run(["lpstat", "-d"], capture_output=True, text=True, timeout=30).stdout.strip()
            out = out.split(":", 1)[-1].strip()
    except Exception as e:
        return f"(non riesco a leggerla: {e})"
    return out or "(nessuna stampante predefinita)"


def main(argv):
    if argv == ["--info"]:
        print(f"Stampante predefinita: {predefinita()}")
        return
    if len(argv) != 2 or argv[1] != "--conferma":
        sys.exit(__doc__)
    pdf = os.path.abspath(argv[0])
    if not os.path.exists(pdf):
        sys.exit(f"File non trovato: {pdf}")
    stampante = predefinita()
    if platform.system() == "Windows":
        os.startfile(pdf, "print")
    else:
        subprocess.run(["lp", pdf], check=True)
    print(f"Inviato in stampa su: {stampante}\n{pdf}")


if __name__ == "__main__":
    main(sys.argv[1:])
