"""
FASE 1 – Elenco delle scuole
Legge l'elenco ufficiale delle scuole statali (open data del Ministero)
e tiene solo gli istituti della provincia di Milano che hanno medie o superiori,
cioè dove si insegnano le classi di Francesca (A-01, A-02, A-08, A-16, A-37, A-60).

Gli interpelli li pubblica l'ISTITUTO (es. un Istituto Comprensivo), non il
singolo plesso: per questo raggruppiamo i plessi sotto il loro istituto.

Uso:  python3 scripts/1_elenco_scuole.py
Crea: dati/scuole_milano.csv
"""
import csv
import re
from pathlib import Path

CARTELLA = Path(__file__).resolve().parent.parent
ENTRATA = CARTELLA / "dati" / "scuole_statali_italia.csv"
USCITA = CARTELLA / "dati" / "scuole_milano.csv"

ESCLUSI = {"SCUOLA INFANZIA", "SCUOLA PRIMARIA", "CENTRO TERRITORIALE"}


def grado(tipo):
    """Dice se un plesso è una scuola media o una superiore."""
    if tipo in ESCLUSI:
        return None
    if tipo in {"SCUOLA PRIMO GRADO", "ISTITUTO COMPRENSIVO"}:
        return "medie"
    return "superiori"


def pulisci_sito(s):
    """Sistema gli indirizzi scritti male (es. 'htpp/WWW.ICS VIA.IT')."""
    s = (s or "").strip().lower()
    if not s or "non disponibile" in s:
        return ""
    s = re.sub(r"^h?t+p+s?[:/]*", "", s)  # toglie http://, htpp/ ecc.
    s = s.replace(" ", "").strip("/")
    if "." not in s:
        return ""
    return "https://" + s


istituti = {}
with open(ENTRATA, encoding="utf-8", errors="replace") as f:
    for r in csv.DictReader(f):
        if r["PROVINCIA"].strip().upper() != "MILANO":
            continue
        g = grado(r["DESCRIZIONETIPOLOGIAGRADOISTRUZIONESCUOLA"])
        if r["DESCRIZIONETIPOLOGIAGRADOISTRUZIONESCUOLA"] == "ISTITUTO COMPRENSIVO":
            g = None  # è la "sede" amministrativa: i gradi veri li dicono i plessi
        cod = r["CODICEISTITUTORIFERIMENTO"]
        ist = istituti.setdefault(cod, {
            "codice": cod,
            "nome": r["DENOMINAZIONEISTITUTORIFERIMENTO"].title(),
            "comune": "",
            "gradi": set(),
            "sito": "",
            "email": f"{cod.lower()}@istruzione.it",
        })
        if g:
            ist["gradi"].add(g)
        # i dati della sede principale hanno la precedenza
        sede = r["INDICAZIONESEDEDIRETTIVO"] == "SI" or r["CODICESCUOLA"] == cod
        sito = pulisci_sito(r["SITOWEBSCUOLA"])
        if sito and (sede or not ist["sito"]):
            ist["sito"] = sito
        if sede or not ist["comune"]:
            ist["comune"] = r["DESCRIZIONECOMUNE"].title()

# i CPIA (scuole per adulti) li lasciamo fuori per ora
righe = [i for i in istituti.values()
         if i["gradi"] and not i["nome"].lower().startswith("cpia")]
righe.sort(key=lambda i: (i["comune"] != "Milano", i["comune"], i["nome"]))

with open(USCITA, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["codice", "nome", "comune", "gradi", "sito", "email"])
    for i in righe:
        w.writerow([i["codice"], i["nome"], i["comune"],
                    " + ".join(sorted(i["gradi"])), i["sito"], i["email"]])

con_sito = sum(1 for i in righe if i["sito"])
print(f"Istituti con medie o superiori in provincia di Milano: {len(righe)}")
print(f"  di cui a Milano città: {sum(1 for i in righe if i['comune'] == 'Milano')}")
print(f"  con indirizzo del sito: {con_sito}  (senza: {len(righe) - con_sito})")
print(f"Salvato in {USCITA.relative_to(CARTELLA)}")
