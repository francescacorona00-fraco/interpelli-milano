# Interpelli Milano 🔎

Cerca ogni mattina gli **interpelli** (chiamate per supplenze) pubblicati sui siti
delle scuole medie e superiori statali della provincia di Milano, e li raccoglie
in una bacheca, evidenziando le classi di concorso raggiungibili con la laurea
LM-12 (Design): A-01, A-02, A-08, A-16, A-37, A-60.

- `scripts/1_elenco_scuole.py` – elenco delle scuole (open data del Ministero)
- `scripts/3_segugio.py` – visita i siti delle scuole e cerca gli interpelli
- `scripts/4_bacheca.py` – crea la bacheca
- `.github/workflows/giro-quotidiano.yml` – il giro automatico di ogni mattina

Strumento personale: legge solo pagine pubbliche e non aggira le protezioni
dei portali che bloccano i programmi automatici.
