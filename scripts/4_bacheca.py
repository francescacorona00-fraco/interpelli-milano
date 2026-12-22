"""
FASE 3 – La bacheca
Prende l'archivio del segugio (dati/interpelli.json) e crea una pagina web,
bacheca.html, che si apre con un doppio clic: elenco degli interpelli con filtri.

Uso:  python3 scripts/4_bacheca.py
Crea: bacheca.html
"""
import json
from datetime import date
from pathlib import Path

CARTELLA = Path(__file__).resolve().parent.parent
ARCHIVIO = CARTELLA / "dati" / "interpelli.json"
MODELLO = CARTELLA / "scripts" / "bacheca_modello.html"
USCITA = CARTELLA / "bacheca.html"

archivio = json.loads(ARCHIVIO.read_text())
dati = {
    "aggiornato": date.today().isoformat(),
    "interpelli": archivio["interpelli"],
    "scuole_controllate": len(archivio["fonti"]),
    "scuole_bloccate": sum(1 for f in archivio["fonti"].values()
                           if any("blocca" in e for e in f["errori"])),
}
# "</" dentro i dati potrebbe chiudere lo <script> della pagina: lo evitiamo
blocco = json.dumps(dati, ensure_ascii=False).replace("</", "<\\/")
pagina = MODELLO.read_text().replace("/*DATI*/null", blocco)
USCITA.write_text(pagina)
per_te = sum(1 for i in dati["interpelli"] if i["classi_per_te"])
print(f"Bacheca creata: {USCITA.name}  ({len(dati['interpelli'])} avvisi, {per_te} per te)")
