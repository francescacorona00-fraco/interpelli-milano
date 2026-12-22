"""
FASE 2 – Il segugio
Per ogni scuola:
  1. apre la home page e cerca i link che parlano di "interpelli"
     (pagina del sito, categoria del blog, portale Axios…);
  2. apre quelle pagine e raccoglie i singoli avvisi (post o PDF);
  3. per ogni avviso NUOVO legge il testo (anche dentro i PDF) e cerca
     le classi di concorso di Francesca;
  4. salva tutto in dati/interpelli.json, ricordando cosa ha già visto.

Uso:
  python3 scripts/3_segugio.py              -> tutte le scuole
  python3 scripts/3_segugio.py --prova 10   -> solo le prime 10 (per provare)
  python3 scripts/3_segugio.py --codici MIIC844005 MITF13000Q

Nota: alcuni portali (es. Spaggiari) bloccano i programmi automatici.
Non aggiriamo i blocchi: per quelle scuole leggiamo solo il loro sito.
"""
import argparse
import csv
import html
import http.cookiejar
import io
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse

CARTELLA = Path(__file__).resolve().parent.parent
SCUOLE = CARTELLA / "dati" / "scuole_milano.csv"
ARCHIVIO = CARTELLA / "dati" / "interpelli.json"

# ---- Le classi di Francesca e i modi in cui le scuole le scrivono ----------
CLASSI = {
    "A-01": ("01", "17"),   # Disegno e storia dell'arte (anche vecchia A017 / A028)
    "A-02": ("02",),
    "A-08": ("08",),
    "A-16": ("16",),
    "A-37": ("37",),
    "A-60": ("60",),
}
PAROLE = {   # se la scuola scrive il nome della materia invece del codice
    "A-01": r"arte e immagine|disegno e storia dell.arte",
    "A-60": r"\btecnologia\b",
    "A-37": r"tecnologie e tecniche di rappresentazione grafica",
}


# Le "premesse" degli avvisi (VISTO il decreto…; CONSIDERATO…;) citano leggi che
# elencano tante classi di concorso: le togliamo prima di cercare.
PREMESSE = re.compile(r"\b(VIST[OAI]|CONSIDERAT[OAI]|RITENUT[OAI]|PRESO ATTO|ACCERTAT[OAI])\b[^;]{0,600};")
# (soprattutto il decreto 255 del 22/12/2023, che ha riordinato le classi)
CITA_LEGGE = re.compile(r"(?i)\bn\.\s?255\b|255\s?/\s?2023|22 dicembre 2023|tabella A")
# Alla primaria "Tecnologia" e "Arte e immagine" sono materie, non classi di concorso
VICINO_PRIMARIA = re.compile(r"(?i)primaria|infanzia|ambito|posto comune")


def trova_classi(testo):
    testo = PREMESSE.sub(" ", testo)
    trovate = set()
    for classe, numeri in CLASSI.items():
        for n in numeri:
            # A-60, A060, A60, A 60, A-060, AM01 (medie), AS01 (superiori)
            # ma non "AA60" o "A600"
            for m in re.finditer(rf"(?<![A-Z])A[MS]?\s?[-–]?\s?0?{n}(?!\d)", testo):
                # se poco prima si cita un decreto, è una legge che elenca classi: non conta
                if not CITA_LEGGE.search(testo[max(0, m.start() - 200): m.start()]):
                    trovate.add(classe)
                    break
    for classe, parola in PAROLE.items():
        for m in re.finditer(parola, testo, re.I):
            intorno = testo[max(0, m.start() - 120): m.end() + 60]
            if not VICINO_PRIMARIA.search(intorno):
                trovate.add(classe)
                break
    return sorted(trovate)


# ---- Scaricare pagine ------------------------------------------------------
UA = {"User-Agent": "Mozilla/5.0 (segugio-interpelli; uso personale)"}
PORTALI_BLOCCATI = ("spaggiari.eu", "trasparenzascuole.it")


def scarica(url, opener=None, limite=3_000_000):
    req = urllib.request.Request(url, headers=UA)
    apri = opener.open if opener else urllib.request.urlopen
    with apri(req, timeout=25) as r:
        return r.geturl(), r.headers.get("Content-Type", ""), r.read(limite)


def testo_da_html(h):
    h = re.sub(r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", " ", h)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", h)).split())


def testo_da_pdf(dati):
    try:
        import pypdf
    except ImportError:
        return ""
    try:
        pdf = pypdf.PdfReader(io.BytesIO(dati))
        return " ".join((p.extract_text() or "") for p in pdf.pages[:6])
    except Exception:
        return ""


def link_della_pagina(base, h):
    for href, txt in re.findall(r'(?is)<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', h):
        href = html.unescape(href).strip()
        if href.startswith(("mailto:", "javascript:", "tel:")):
            continue
        yield urljoin(base, href), " ".join(testo_da_html(txt).split())


def e_social(url):
    return re.search(r"facebook|twitter|linkedin|whatsapp|wp-json|/feed/?$|share", url)


# link di servizio da ignorare: calendari, contrasto, dimensione testo, pagine dell'elenco
NAVIGAZIONE = re.compile(r"[?&](date|t|textMode|contrastMode|fontSize|page|paged|pag|start|order|sort)=", re.I)
PAROLE_MENU = {"<", ">", "month", "week", "day", "list", "reimposta", "alto contrasto",
               "basso contrasto", "successivo", "precedente", "leggi tutto", "leggi di più"}


def e_navigazione(url, testo, pagina):
    if NAVIGAZIONE.search(url) or testo.lower() in PAROLE_MENU:
        return True
    # stessa pagina con solo un "?…" diverso
    return url.split("?")[0].rstrip("/") == pagina.split("?")[0].rstrip("/")


# ---- Le fonti: dove la scuola pubblica gli interpelli ----------------------
def trova_fonti(sito):
    """Cerca nella home i link a pagine/portali di interpelli."""
    fonti = set()
    finale, _, h = scarica(sito)
    h = h.decode("utf-8", "replace")
    for url, txt in link_della_pagina(finale, h):
        if e_social(url):
            continue
        if re.search(r"interpell", url + " " + txt, re.I):
            fonti.add(url)
    return finale, sorted(fonti)


def leggi_axios(url):
    """Il portale Axios carica la tabella degli interpelli in un secondo momento."""
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    scarica(url, op)
    base = url.split("/Pages/")[0]
    _, _, h = scarica(f"{base}/Pages/Interpelli/INT_Ajax_Get.aspx?Action=INT_DASHBOARD", op)
    h = h.decode("utf-8", "replace")
    avvisi = []
    for riga in re.findall(r"(?is)<tr\b.*?</tr>", h):
        celle = [testo_da_html(c) for c in re.findall(r"(?is)<td\b.*?</td>", riga)]
        celle = [c for c in celle if c]
        if len(celle) >= 3:
            testo = " | ".join(celle)
            pdf = re.search(r'href="([^"]+)"', riga)
            avvisi.append({"url": urljoin(url, html.unescape(pdf.group(1))) if pdf else url,
                           "titolo": testo[:200], "testo": testo})
    return avvisi


def avvisi_dalla_fonte(fonte):
    """Da una pagina 'Interpelli' ricava i singoli avvisi (post o PDF)."""
    if "axioscloud.it" in fonte and "nterpell" in fonte:
        return leggi_axios(fonte)
    if any(b in fonte for b in PORTALI_BLOCCATI):
        return []
    finale, tipo, dati = scarica(fonte)
    if "pdf" in tipo or finale.lower().endswith(".pdf") or dati[:5] == b"%PDF-":
        return [{"url": finale, "titolo": Path(urlparse(finale).path).name, "testo": None}]
    h = dati.decode("utf-8", "replace")
    avvisi, visti = [], set()
    dominio = urlparse(finale).netloc
    for url, txt in link_della_pagina(finale, h):
        if url in visti or e_social(url) or e_navigazione(url, txt, finale):
            continue
        stesso_sito = urlparse(url).netloc == dominio
        parla_di_interpelli = re.search(r"interpell", url + " " + txt, re.I)
        e_pdf = url.lower().split("?")[0].endswith(".pdf")
        if parla_di_interpelli and (stesso_sito or e_pdf) and "/category/" not in url \
                and "/page/" not in url and len(txt) < 200:
            visti.add(url)
            avvisi.append({"url": url, "titolo": txt or Path(urlparse(url).path).name,
                           "testo": None})
    if not avvisi:  # la pagina stessa è l'avviso
        avvisi.append({"url": finale, "titolo": "Pagina interpelli", "testo": testo_da_html(h)})
    return avvisi[:40]


def leggi_avviso(avviso):
    """Scarica il testo dell'avviso (pagina o PDF) e dei PDF allegati."""
    if avviso["testo"] is not None:
        return avviso["testo"], ""
    finale, tipo, dati = scarica(avviso["url"])
    if "pdf" in tipo or finale.lower().endswith(".pdf") or dati[:5] == b"%PDF-":
        return testo_da_pdf(dati), ""
    h = dati.decode("utf-8", "replace")
    testo = testo_da_html(h)
    # se il post ha PDF allegati, leggiamo anche quelli (al massimo 3)
    pdfs = [u for u, _ in link_della_pagina(finale, h) if u.lower().split("?")[0].endswith(".pdf")]
    for u in pdfs[:3]:
        try:
            testo += " " + testo_da_pdf(scarica(u)[2])
        except Exception:
            pass
    return testo, h


MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]
DATA = (r"(\d{1,2})\s?[/.\-]\s?(\d{1,2})\s?[/.\-]\s?(\d{4}|\d{2})(?!\d)"
        r"|(\d{1,2})\s+(" + "|".join(MESI) + r")\s+(\d{4})")


def a_data(m):
    """Trasforma un pezzo di testo trovato in una data vera (aaaa-mm-gg).
    Tiene solo date plausibili (dal 2024 a un anno da oggi)."""
    if m.group(1):
        g, me, a = int(m.group(1)), int(m.group(2)), m.group(3)
    else:
        g, me, a = int(m.group(4)), MESI.index(m.group(5).lower()) + 1, m.group(6)
    a = int(a) + 2000 if len(a) == 2 else int(a)
    try:
        d = date(a, me, g)
    except ValueError:
        return ""
    if d.year < 2024 or (d - date.today()).days > 400:
        return ""
    return d.isoformat()


def trova_scadenza(testo):
    """Cerca la data entro cui candidarsi.
    Prima le frasi più sicure ('entro e non oltre', 'entro le ore'), poi le altre.
    (Attenzione: 'scadenza' nelle tabelle è spesso la fine del contratto.)"""
    for parole in (r"non oltre|entro le ore|entro il|entro e non", r"entro|termine|scadenza"):
        m = re.search(rf"(?is)(?:{parole}).{{0,90}}?(?:{DATA})", testo)
        if m:
            d = re.search(DATA, m.group(0)[len(m.group(0)) - 40:], re.I) or re.search(DATA, m.group(0), re.I)
            r = a_data(d) if d else ""
            if r:
                return r
    return ""


def trova_pubblicazione(h, url):
    """Data di pubblicazione: dai dati nascosti della pagina, o dall'indirizzo/titolo."""
    m = re.search(r'(?i)(?:published_time|datePublished)"?\s*(?:content=|:)\s*"(\d{4})-(\d{2})-(\d{2})', h or "")
    if m and 2024 <= int(m.group(1)) <= date.today().year + 1:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    nome = Path(urlparse(url).path).name.replace("-", ".").replace("_", " ")
    d = re.search(DATA, nome, re.I)
    if d and a_data(d):
        return a_data(d)
    # WordPress mette i file in /uploads/2026/07/: almeno sappiamo il mese
    m = re.search(r"/uploads/(20\d\d)/(\d\d)/", url)
    if m and 2024 <= int(m.group(1)) <= date.today().year:
        return f"{m.group(1)}-{m.group(2)}-01"
    # titoli tipo "giugno 2026"
    m = re.search(r"(?i)(" + "|".join(MESI) + r")\W{0,3}(20\d\d)", nome)
    if m and 2024 <= int(m.group(2)) <= date.today().year:
        return f"{m.group(2)}-{MESI.index(m.group(1).lower()) + 1:02d}-01"
    return ""


# ---- Il giro completo per una scuola --------------------------------------
def controlla_scuola(scuola, gia_visti):
    esito = {"codice": scuola["codice"], "errori": [], "fonti": [], "nuovi": []}
    try:
        _, fonti = trova_fonti(scuola["sito"])
    except Exception as e:
        esito["errori"].append(f"home non raggiungibile: {e}")
        return esito
    esito["fonti"] = fonti
    for fonte in fonti:
        if any(b in fonte for b in PORTALI_BLOCCATI):
            esito["errori"].append(f"portale che blocca i programmi: {fonte}")
            continue
        try:
            avvisi = avvisi_dalla_fonte(fonte)
        except Exception as e:
            esito["errori"].append(f"{fonte}: {e}")
            continue
        for a in avvisi:
            if a["url"] in gia_visti:
                continue
            try:
                testo, pagina = leggi_avviso(a)
            except Exception as e:
                esito["errori"].append(f"{a['url']}: {e}")
                continue
            gia_visti.add(a["url"])
            esito["nuovi"].append({
                "codice_scuola": scuola["codice"],
                "scuola": scuola["nome"],
                "comune": scuola["comune"],
                "titolo": a["titolo"][:200],
                "url": a["url"],
                "classi_per_te": trova_classi(testo),
                "scadenza": trova_scadenza(testo),
                "pubblicato": trova_pubblicazione(pagina, a["url"])
                              or trova_pubblicazione("", a["titolo"].replace(" ", "-")),
                "letto": bool(testo.strip()),
                "trovato_il": date.today().isoformat(),
            })
    return esito


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prova", type=int, help="controlla solo le prime N scuole")
    p.add_argument("--codici", nargs="*", help="controlla solo queste scuole")
    args = p.parse_args()

    scuole = [s for s in csv.DictReader(open(SCUOLE, encoding="utf-8")) if s["sito"]]
    if args.codici:
        scuole = [s for s in scuole if s["codice"] in args.codici]
    if args.prova:
        scuole = scuole[: args.prova]

    archivio = json.loads(ARCHIVIO.read_text()) if ARCHIVIO.exists() else {"interpelli": [], "fonti": {}}
    gia_visti = {i["url"] for i in archivio["interpelli"]}

    print(f"Controllo {len(scuole)} scuole…")
    with ThreadPoolExecutor(max_workers=8) as ex:
        esiti = list(ex.map(lambda s: controlla_scuola(s, gia_visti), scuole))

    nuovi = [n for e in esiti for n in e["nuovi"]]
    archivio["interpelli"].extend(nuovi)
    for e in esiti:
        archivio["fonti"][e["codice"]] = {"fonti": e["fonti"], "errori": e["errori"]}
    ARCHIVIO.write_text(json.dumps(archivio, ensure_ascii=False, indent=1))

    per_te = [n for n in nuovi if n["classi_per_te"]]
    # Gli avvisi nuovi per te di questo giro (serviranno per le notifiche)
    (CARTELLA / "dati" / "nuovi_per_te.json").write_text(
        json.dumps(per_te, ensure_ascii=False, indent=1))
    senza_fonte = sum(1 for e in esiti if not e["fonti"] and not e["errori"])
    print(f"Avvisi nuovi trovati: {len(nuovi)}  –  con le tue classi: {len(per_te)}")
    print(f"Scuole senza una pagina 'interpelli' riconoscibile: {senza_fonte}")
    print(f"Scuole con qualche problema: {sum(1 for e in esiti if e['errori'])}")
    for n in sorted(per_te, key=lambda n: n["scadenza"] or "9999", reverse=True):
        print(f"  ★ {', '.join(n['classi_per_te']):12} {n['scadenza'] or 'scad. ?':10}  "
              f"{n['scuola']} ({n['comune']}) – {n['titolo'][:60]}\n      {n['url']}")


if __name__ == "__main__":
    sys.exit(main())
