# Interpelli Milano 🍎

## Obiettivo
Uno strumento che trova da solo gli interpelli (chiamate per supplenze) pubblicati
dalle scuole della provincia di Milano, filtrati per le classi di concorso a cui
Francesca può accedere con la laurea magistrale LM-12 (Design), e la avvisa.
Ispirazione: siti come Voglio Insegnare e Docenti.it (a pagamento).

## Cosa fanno i siti di riferimento (studiati il 21/12/2026)
- **Voglio Insegnare**: dice di controllare h24 i siti delle scuole e degli uffici
  scolastici. Lista per provincia gratis (titolo, data, scadenza, codice classe),
  niente filtri. Avvisi per email/SMS/WhatsApp a pagamento (circa 19–25 €/anno,
  1 provincia + 1 classe).
- **Docenti.it**: lista con scuola, stato (aperto / in scadenza / scaduto),
  provincia, classe, data, scadenza, ore. Avvisi in tempo reale e app, a pagamento
  (32–42 € a provincia all'anno).
- Milano è tra le province con più interpelli in Italia (circa 1.900 in un anno,
  dato riportato da siti di settore, non ufficiale), ma la maggior parte sono per
  infanzia, primaria e sostegno.

## Classi di concorso con la LM-12 (da verificare sul piano di studi)
Fonti: Tabella A del DM 259/2017 (MIM) + classidiconcorso.it (aggiornato al DM 22/12/2023).
- **A-01** Disegno e storia dell'arte (medie e superiori; dal 2024 unisce ex A-01
  Arte e immagine + ex A-17). Servono 48 CFU ICAR e L-ART (16 in ICAR/17;
  16 in L-ART/01-02-03 o ICAR/18; 8 in L-ART/01-04 o ICAR/18; 8 in ICAR/06 o ICAR/17).
- **A-02** Design dei metalli, oreficeria, pietre dure e gemme — solo se insieme
  a un diploma d'arte applicata / maestro d'arte / liceo artistico indirizzo design.
- **A-08** Discipline geometriche, architettura, design d'arredamento e scenotecnica
  — solo se insieme a diploma d'arte applicata (scenotecnica), liceo artistico
  (scenografia) o diplomi tecnici/professionali indicati.
- **A-16** Disegno artistico e modellazione odontotecnica — nessun requisito in più.
- **A-37** Costruzioni, tecnologie e tecniche di rappresentazione grafica — almeno
  24 CFU in ICAR/06 o ICAR/17.
- **A-60** Tecnologia alle medie — nessun requisito in più (segnalata da Francesca).
Negli avvisi i codici si scrivono in vari modi: A-60, A060, A60, AM01 (medie), AS01
(superiori), vecchia A017. Attenzione: A028 oggi è Matematica e scienze, non arte.

## Decisioni prese
- Nome cartella: `interpelli-milano`
- Sessione nella sezione **Lavoro** della barra laterale
- 21/12/2026: Francesca approva il piano in 4 fasi (elenco scuole → segugio →
  bacheca + notifiche → automatico ogni giorno)
- Fonte delle scuole: open data MIM "Anagrafe scuole statali" 2026/27.
  Teniamo gli istituti (non i plessi) con medie o superiori; esclusi infanzia,
  primaria e CPIA. Risultato: 325 istituti (131 a Milano città)
- Solo scuole statali per ora (le paritarie non fanno interpelli)
- 21/12/2026 – Fase 2 (segugio) prima versione, provata su 10 scuole:
  trova la pagina "Interpelli" dalla home, raccoglie i singoli avvisi (post o PDF,
  anche PDF firmati), legge il testo e cerca le classi, la scadenza e la data.
  Ha trovato 30 avvisi, 1 per Francesca (A-01 a Magenta, marzo 2026, già scaduto)
- Portali che bloccano i programmi (Spaggiari, trasparenzascuole.it): NON li
  aggiriamo, per quelle scuole leggiamo solo il loro sito
- Portale Axios: si legge bene (tabella caricata a parte)
- 21/12/2026 – Giro completo su 325 scuole: 868 avvisi, 17 per le classi di
  Francesca (soprattutto A-01 e A-60; A-37 a Bollate). Nessuno sicuramente aperto
  oggi. 154 scuole hanno una pagina interpelli trovata, 116 no, 54 siti irraggiungibili
- Il segugio ignora: link di calendario/accessibilità, "Tecnologia" e "Arte e
  immagine" vicino a "primaria/ambito", classi citate dal decreto 255/2023,
  date prima del 2024
- Fase 3 (bacheca): `bacheca.html`, si apre con doppio clic. Prima grafica
  bocciata da Francesca ("non mi piace e non funziona": nel pannello aveva visto
  lo stampo vuoto). Rifatta: testata blu "quaderno", sfondo a quadretti, una riga
  per avviso con il riquadro data, filtri a bottoni. Approvata il 22/12/2026
- Bacheca: una "scadenza" più di 45 giorni dopo la pubblicazione è ignorata
  (di solito è la fine del contratto); senza date → "Date da verificare"

## Da fare / dubbi aperti
- ✅ 22/12/2026: Francesca approva la nuova grafica della bacheca (quaderno blu)
- Francesca deve controllare sul suo piano di studi se ha i CFU per A-01 e A-37
- 116 scuole senza pagina "interpelli" riconoscibile (pubblicano solo nell'albo)
  e 54 siti irraggiungibili: da sistemare
- 376 avvisi su 868 senza data di pubblicazione letta
- Lo stesso interpello a volte compare 2 volte (pagina + PDF allegato)
- La pagina interpelli dell'Ufficio Scolastico di Milano non è ancora collegata
- Notifiche (Telegram) quando esce un interpello per le sue classi: il segugio
  scrive già `dati/nuovi_per_te.json`; serve che Francesca crei un bot Telegram
  e metta la chiave nei "Secrets" del repository (mai nei file!)
- Il giro su GitHub parte da computer negli USA: alcuni siti di scuole potrebbero
  rispondere diversamente che dal Mac

## File
- `CONTESTO.md` – questo file
- `scripts/1_elenco_scuole.py` – crea l'elenco delle scuole di Milano
- `scripts/2_controlla_siti.py` – controlla quali siti funzionano e su che piattaforma sono
- `dati/scuole_statali_italia.csv` – file originale del Ministero (tutta Italia)
- `dati/scuole_milano.csv` – le 325 scuole che ci interessano
- `dati/siti_controllati.csv` – esito del controllo dei siti
- `scripts/3_segugio.py` – il segugio: cerca gli interpelli e le classi di Francesca
- `dati/interpelli.json` – l'archivio di tutti gli avvisi trovati (si allunga ogni volta)
- `requirements.txt` + `.venv/` – gli "attrezzi" in più che servono (lettore di PDF)
- `scripts/4_bacheca.py` – crea la bacheca dai dati del segugio
- `scripts/bacheca_modello.html` – lo "stampo" della bacheca (grafica e filtri)
- `bacheca.html` – LA BACHECA da aprire (doppio clic)
- `dati/ultimo_giro.txt` – resoconto dell'ultimo giro del segugio (solo sul Mac)
- `dati/nuovi_per_te.json` – gli avvisi nuovi per le sue classi dell'ultimo giro
- `.github/workflows/giro-quotidiano.yml` – il giro automatico di ogni mattina
- `cloudflare/_worker.js` + `pubblica-indirizzo.sh` – l'indirizzo interpelli-milano.pages.dev
- `.gitignore` – cosa NON va su GitHub (.venv, file grande del Ministero, bacheca.html)
- `README.md` – presentazione del progetto su GitHub

## Online (Fase 4, dal 22/12/2026)
- Bacheca: **https://interpelli-milano.pages.dev** (indirizzo suo, dal 22/12/2026)
  - È un piccolo programma su Cloudflare Pages (`cloudflare/_worker.js`) che mostra la bacheca
    di GitHub Pages con il nuovo indirizzo: si aggiorna da sola insieme al giro di ogni mattina
    (al massimo 5 minuti di ritardo), senza chiavi né passaggi in più.
  - Per rimetterlo online dopo una modifica a `_worker.js`: `./pubblica-indirizzo.sh`
- Indirizzo "tecnico" (dove GitHub crea la bacheca, resta attivo): https://francescacorona00-fraco.github.io/interpelli-milano/
- Repository (pubblica): https://github.com/francescacorona00-fraco/interpelli-milano
  sull'account personale `francescacorona00-fraco` (non nell'organizzazione del portfolio)
- Ogni mattina alle 6:00 (7:00 d'estate) GitHub Actions lancia il segugio, rifà la
  bacheca, salva `dati/interpelli.json` nel repository (commit "Giro del …") e
  pubblica la bacheca con GitHub Pages
- Per lanciarlo a mano: pagina Actions del repository → "Giro quotidiano" → "Run workflow"
- Prima di cambiare i file sul Mac fare `git pull` (il giro automatico aggiunge commit)

## Come si aggiorna a mano sul Mac (dal Terminale, nella cartella del progetto)
1. `.venv/bin/python scripts/3_segugio.py` (circa 15 minuti)
2. `python3 scripts/4_bacheca.py`
