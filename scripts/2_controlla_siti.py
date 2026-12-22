"""
Controlla quali siti delle scuole rispondono davvero e su che "piattaforma"
sono fatti (molte scuole usano gli stessi fornitori: sapere quali ci aiuta
a costruire il segugio della fase 2).

Uso:  python3 scripts/2_controlla_siti.py
Crea: dati/siti_controllati.csv
"""
import csv
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from collections import Counter

CARTELLA = Path(__file__).resolve().parent.parent
ENTRATA = CARTELLA / "dati" / "scuole_milano.csv"
USCITA = CARTELLA / "dati" / "siti_controllati.csv"

# indizi nel codice delle pagine per riconoscere i fornitori più comuni
PIATTAFORME = {
    "Porte Aperte sul Web": r"porteapertesulweb",
    "Argo": r"argo(software|\.net)|portaleargo",
    "Spaggiari": r"spaggiari|classeviva",
    "Axios": r"axios",
    "Nuvola / Madisoft": r"madisoft|nuvola",
    "WordPress (tema scuole)": r"wp-content",
    "Joomla": r"joomla",
}


def controlla(scuola):
    url = scuola["sito"]
    esito = {"codice": scuola["codice"], "nome": scuola["nome"], "sito": url,
             "risponde": "no", "indirizzo_finale": "", "piattaforma": "",
             "parola_interpello": "no"}
    if not url:
        return esito
    for tentativo in (url, url.replace("https://", "http://")):
        try:
            req = urllib.request.Request(tentativo, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                html = r.read(400_000).decode("utf-8", "replace").lower()
                esito["risponde"] = "si"
                esito["indirizzo_finale"] = r.geturl()
                trovate = [n for n, p in PIATTAFORME.items() if re.search(p, html)]
                esito["piattaforma"] = "; ".join(trovate)
                esito["parola_interpello"] = "si" if "interpell" in html else "no"
                return esito
        except Exception:
            continue
    return esito


scuole = list(csv.DictReader(open(ENTRATA, encoding="utf-8")))
with ThreadPoolExecutor(max_workers=16) as ex:
    risultati = list(ex.map(controlla, scuole))

with open(USCITA, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(risultati[0].keys()))
    w.writeheader()
    w.writerows(risultati)

ok = [r for r in risultati if r["risponde"] == "si"]
print(f"Siti che rispondono: {len(ok)} su {len(risultati)}")
print(f"Con la parola 'interpello' già in home page: "
      f"{sum(r['parola_interpello'] == 'si' for r in ok)}")
conta = Counter(p for r in ok for p in r["piattaforma"].split("; ") if p)
print("Piattaforme riconosciute:")
for nome, n in conta.most_common():
    print(f"  {nome}: {n}")
