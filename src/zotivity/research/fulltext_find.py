"""Volltexte finden: DOI ergänzen und freie Fassungen suchen, herunterladen und prüfen.

Erfahrung mit einer echten Recherche (98 Einträge, fast alle aus ERIC): Zoteros „Volltext finden“ fand mit VPN 39
PDFs. Die meisten übrigen hatten **keine DOI** – mit der über OpenAlex ergänzten DOI fand Zotero 12 weitere (vor allem
Verlagsfassungen über den Hochschulzugang), und freie Fassungen aus OpenAlex (Repositorien, offene Verlagsfassungen)
brachten 18, die Zotero nicht fand. Darum je Eintrag:

1. **DOI ergänzen** (OpenAlex per Titel und Jahr, sonst Crossref) – siehe ``find_doi``.
2. **Zotero selbst suchen lassen** (über das Zotivity-Plugin; macht der Dienst, nicht dieses Modul).
3. **Freie Fassungen**: alle offenen Fundstellen von OpenAlex, Semantic Scholar, Europe PMC, arXiv, ERIC (nur
   Dokumente mit Volltext bei ERIC). Jede PDF wird geprüft: wirklich eine PDF, Titel (oder DOI) auf den ersten Seiten.

Nur legale Wege: offene Fassungen. Bezahlschranken und Bot-Schutz (HTTP 403, Captcha) werden nicht umgangen – das
bleibt Zotero mit dem Hochschulzugang überlassen.
"""

from __future__ import annotations

import difflib
import io
import re
import threading
import time
import zipfile
from collections import Counter
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from urllib.parse import quote, urlsplit

import httpx

from . import __version__
from .errors import ResearchError, SourceError
from .http import Http

OPENALEX = "https://api.openalex.org/works"
CROSSREF = "https://api.crossref.org/works"
DATACITE = "https://api.datacite.org/dois"  # Datensätze (ICPSR, GESIS) und viele Dissertationen
LARGE_PDF = 25 * 1024 * 1024  # grössere Dateien nicht von selbst anhängen (Speicher der Gruppe in Zotero)
MAX_PAGE = 2 * 1024 * 1024  # Übersichtsseiten von Repositorien (HTML)
META_PDF = re.compile(r"""<meta\s[^>]*?(?:name|property)\s*=\s*["']citation_pdf_url["'][^>]*?content\s*=\s*["']([^"']+)["']"""
                      r"""|<meta\s[^>]*?content\s*=\s*["']([^"']+)["'][^>]*?(?:name|property)\s*=\s*["']citation_pdf_url["']""",
                      re.IGNORECASE)
HANDLE = re.compile(r"/handle/(\d+(?:\.\d+)*/[\w.-]+)")
S2 = "https://api.semanticscholar.org/graph/v1/paper/DOI:"
EUROPEPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
ERIC = "https://api.ies.ed.gov/eric/"
MIN_PDF_BYTES = 15_000
TITLE_SHARE = 0.7  # Anteil der Titelwörter (ab 4 Buchstaben), der auf den ersten Seiten stehen muss
HOST_PAUSE = 1.0  # Sekunden zwischen zwei Abrufen beim selben Server
ERIC_ID = re.compile(r"\b(E[DJ]\d{6,7})\b")

# Verlage nach DOI-Präfix – für den Bericht („wo fehlt die Lizenz?“)
PUBLISHERS = {
    "10.1007": "Springer", "10.1111": "Wiley", "10.1002": "Wiley", "10.1108": "Emerald", "10.1177": "Sage",
    "10.1080": "Taylor & Francis", "10.1016": "Elsevier", "10.1186": "BioMed Central", "10.3389": "Frontiers",
    "10.3390": "MDPI", "10.1371": "PLOS", "10.1145": "ACM", "10.1109": "IEEE", "10.1093": "Oxford University Press",
    "10.1017": "Cambridge University Press", "10.1037": "APA", "10.1515": "De Gruyter", "10.1057": "Palgrave",
    "10.4324": "Routledge", "10.1038": "Nature", "10.1126": "Science", "10.2196": "JMIR", "10.48550": "arXiv",
    "10.31234": "PsyArXiv", "10.35542": "EdArXiv", "10.1186/s41239": "Springer (IJETHE)",
}


def norm(s: str | None) -> str:
    return " ".join(re.sub(r"[^\w]+", " ", (s or "").casefold()).split())


def same_title(a: str | None, b: str | None) -> bool:
    return bool(a and b) and difflib.SequenceMatcher(None, norm(a), norm(b)).ratio() >= 0.9


def publisher(doi: str | None) -> str:
    if not doi:
        return ""
    d = doi.lower()
    for prefix in sorted(PUBLISHERS, key=len, reverse=True):
        if d.startswith(prefix + "/") or d.startswith(prefix):
            return PUBLISHERS[prefix]
    return d.split("/")[0]


def eric_id(*texts: str | None) -> str:
    m = ERIC_ID.search(" ".join(t or "" for t in texts))
    return m.group(1) if m else ""


def clean_doi(doi: str | None) -> str:
    d = (doi or "").strip()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", d, flags=re.IGNORECASE)
    return d


@dataclass
class Outcome:
    """Ergebnis der Suche nach einer freien Fassung für einen Eintrag."""
    source: str = ""  # OpenAlex, Semantic Scholar, …; "" = nicht gefunden
    url: str = ""
    data: bytes = b""
    notes: list[str] = field(default_factory=list)  # Fehlversuche: „OpenAlex: HTTP 403“
    # Seite zum Selbstholen im eigenen Browser (Bot-Schutz, Login, grosse Datei; sonst die DOI-Seite des Verlags)
    manual: str = ""

    @property
    def found(self) -> bool:
        return bool(self.data)


class Finder:
    """``pdf_text(data, pages)``: Text der ersten Seiten einer PDF (das Paket kennt keinen PDF-Leser; Zotivity gibt
    seinen mit). ``download``: eigener httpx-Client für PDFs (Tests geben einen Transport mit)."""

    def __init__(self, http: Http, pdf_text: Callable[[bytes, int], str], *, mailto: str | None = None,
                 openalex_key: str | None = None, s2_key: str | None = None,
                 transport: httpx.BaseTransport | None = None, sleep: Callable[[float], None] = time.sleep,
                 timeout: float = 20.0):
        self.http = http
        self.pdf_text = pdf_text
        self.mailto = mailto
        self.openalex_key = openalex_key
        self.s2_key = s2_key
        self.sleep = sleep
        self.download_client = httpx.Client(
            timeout=httpx.Timeout(timeout, connect=10.0), follow_redirects=True, transport=transport,
            headers={"User-Agent": f"Zotivity/{__version__} (literature research; full text lookup)",
                     "Accept": "application/pdf,*/*;q=0.5"})
        self._host_lock: dict[str, threading.Lock] = {}
        self._host_last: dict[str, float] = {}
        self._guard = threading.Lock()
        self._works: dict[str, dict | None] = {}
        self._versions: dict[str, list[dict]] = {}
        # Semantic Scholar sperrt Abfragen ohne Schlüssel oft ganz (HTTP 403): dann für den Rest des Laufs auslassen
        self.s2_blocked = False

    def close(self) -> None:
        self.download_client.close()

    # -- Höflich je Server ----------------------------------------------------------------------------
    def _polite(self, url: str):
        host = urlsplit(url).netloc
        with self._guard:
            lock = self._host_lock.setdefault(host, threading.Lock())
        lock.acquire()
        wait = HOST_PAUSE - (time.monotonic() - self._host_last.get(host, 0.0))
        if wait > 0:
            self.sleep(wait)
        return host, lock

    def _done(self, host: str, lock: threading.Lock) -> None:
        self._host_last[host] = time.monotonic()
        lock.release()

    def _api(self, url: str, **kw) -> httpx.Response | None:
        host, lock = self._polite(url)
        try:
            return self.http.request("GET", url, retries=2, check=False, **kw)
        except Exception:  # noqa: BLE001 - Dienst nicht erreichbar: dann eben nichts von dort
            return None
        finally:
            self._done(host, lock)

    def _oa_params(self, **extra) -> dict:
        params = dict(extra)
        if self.openalex_key:
            params["api_key"] = self.openalex_key
        if self.mailto:
            params["mailto"] = self.mailto
        return params

    # -- 1. DOI ------------------------------------------------------------------------------------------
    def openalex_work(self, doi: str | None = None, title: str | None = None, year: int | None = None) -> dict | None:
        cache_key = f"doi:{doi.lower()}" if doi else f"t:{norm(title)}|{year}"
        if cache_key in self._works:
            return self._works[cache_key]
        work = None
        if doi:
            r = self._api(f"{OPENALEX}/doi:{quote(doi, safe='/')}", params=self._oa_params())
            work = r.json() if r is not None and r.status_code == 200 else None
        elif title:
            r = self._api(OPENALEX, params=self._oa_params(search=title[:250], per_page=5))
            if r is not None and r.status_code == 200:
                for w in r.json().get("results", []):
                    if same_title(w.get("title") or w.get("display_name"), title) and _year_ok(w.get("publication_year"), year):
                        work = w
                        break
        self._works[cache_key] = work
        return work

    def crossref_doi(self, title: str, year: int | None) -> str:
        params = {"query.bibliographic": title[:300], "rows": 5, "select": "DOI,title,issued"}
        if self.mailto:
            params["mailto"] = self.mailto
        r = self._api(CROSSREF, params=params)
        if r is None or r.status_code != 200:
            return ""
        for it in ((r.json() or {}).get("message") or {}).get("items", []):
            t = (it.get("title") or [""])[0]
            y = (((it.get("issued") or {}).get("date-parts") or [[None]])[0] or [None])[0]
            if same_title(t, title) and _year_ok(y, year):
                return clean_doi(it.get("DOI"))
        return ""

    def datacite_doi(self, title: str, year: int | None) -> str:
        r = self._api(DATACITE, params={"query": "titles.title:\"" + title[:200].replace('"', " ") + "\"", "page[size]": 5})
        if r is None or r.status_code != 200:
            return ""
        for d in (r.json() or {}).get("data") or []:
            a = d.get("attributes") or {}
            titles = [t.get("title") for t in a.get("titles") or [] if isinstance(t, dict)]
            if any(same_title(t, title) for t in titles) and _year_ok(a.get("publicationYear"), year):
                return clean_doi(a.get("doi"))
        return ""

    def find_doi(self, title: str, year: int | None) -> tuple[str, str]:
        """(DOI, Quelle) per Titel und Jahr – OpenAlex, Crossref, sonst DataCite; ("", "") wenn keine sicher passt."""
        if not title or len(norm(title)) < 12:
            return "", ""
        w = self.openalex_work(title=title, year=year)
        doi = clean_doi((w or {}).get("doi"))
        if doi:
            self._works[f"doi:{doi.lower()}"] = w
            return doi, "OpenAlex"
        doi = self.crossref_doi(title, year)
        if doi:
            return doi, "Crossref"
        doi = self.datacite_doi(title, year)
        return (doi, "DataCite") if doi else ("", "")

    def openalex_versions(self, title: str, year: int | None) -> list[dict]:
        """Alle Werke mit (fast) gleichem Titel und Jahr ± 1: Dissertation, Preprint, Bericht oder Blogbeitrag stehen in
        OpenAlex oft als eigenes Werk neben der Verlagsfassung – oder sind dort das einzige, ohne DOI."""
        if not title or len(norm(title)) < 12:
            return []
        key = f"{norm(title)}|{year}"
        if key not in self._versions:
            r = self._api(OPENALEX, params=self._oa_params(search=title[:250], per_page=10))
            found = r.json().get("results", []) if r is not None and r.status_code == 200 else []
            self._versions[key] = [w for w in found if same_title(w.get("title") or w.get("display_name"), title)
                                   and _year_ok(w.get("publication_year"), year)]
        return self._versions[key]

    # -- 3. Freie Fassungen --------------------------------------------------------------------------------
    @staticmethod
    def _oa_locations(work: dict, source: str) -> list[tuple[str, str]]:
        """Offene Fundstellen eines Werks: PDFs zuerst, dann Übersichtsseiten (Repositorien), die erst aufzulösen sind
        – als (Quelle, Adresse); Seiten tragen die Markierung „page:“ vor der Adresse."""
        pdfs, pages = [], []
        for loc in [work.get("best_oa_location") or {}] + list(work.get("locations") or []):
            if not loc or not loc.get("is_oa"):
                continue
            if loc.get("pdf_url"):
                pdfs.append((source, loc["pdf_url"]))
            elif loc.get("landing_page_url") and "doi.org/" not in loc["landing_page_url"]:
                pages.append((source, "page:" + loc["landing_page_url"]))
        return pdfs + pages

    def candidates(self, doi: str | None, eric: str | None = None, title: str | None = None,
                   year: int | None = None) -> list[tuple[str, str]]:
        """Mögliche Adressen einer freien Fassung, die besten zuerst. „page:…“ ist eine Übersichtsseite, deren PDF
        ``resolve_page`` sucht."""
        out: list[tuple[str, str]] = []
        if eric and eric.startswith("ED"):
            r = self._api(ERIC, params={"search": f"id:{eric}", "fields": "id,e_fulltextauth", "format": "json"})
            docs = (((r.json() if r is not None and r.status_code == 200 else {}) or {}).get("response") or {}).get("docs", [])
            if any(str(d.get("e_fulltextauth")) in ("1", "True", "true") for d in docs):
                out.append(("ERIC", f"https://files.eric.ed.gov/fulltext/{eric}.pdf"))
        main_id = None
        if doi:
            w = self.openalex_work(doi=doi)
            if w:
                main_id = w.get("id")
                out += [x for x in self._oa_locations(w, "OpenAlex") if not x[1].startswith("page:")]
            if not self.s2_blocked:
                r = self._api(S2 + quote(doi, safe="/"), params={"fields": "openAccessPdf"},
                              headers={"x-api-key": self.s2_key} if self.s2_key else {})
                if r is not None and r.status_code == 403:
                    self.s2_blocked = True
                if r is not None and r.status_code == 200 and ((r.json() or {}).get("openAccessPdf") or {}).get("url"):
                    out.append(("Semantic Scholar", r.json()["openAccessPdf"]["url"]))
            r = self._api(EUROPEPMC, params={"query": f'DOI:"{doi}"', "format": "json", "resultType": "lite"})
            if r is not None and r.status_code == 200:
                for res in ((r.json() or {}).get("resultList") or {}).get("result", []):
                    if res.get("pmcid") and res.get("isOpenAccess") == "Y":
                        out.append(("Europe PMC", f"https://europepmc.org/articles/{res['pmcid']}?pdf=render"))
                        break
            m = re.match(r"10\.48550/arxiv\.(.+)", doi, re.IGNORECASE)
            if m:
                out.append(("arXiv", f"https://arxiv.org/pdf/{m.group(1)}"))
            if w:  # Übersichtsseiten der Verlagsfassung erst nach den direkten PDFs
                out += [x for x in self._oa_locations(w, "OpenAlex") if x[1].startswith("page:")]
        # Andere Fassungen über den Titel (Dissertation, Preprint, Bericht, Blogbeitrag – oft ohne DOI)
        for v in self.openalex_versions(title or "", year):
            if v.get("id") != main_id:
                out += self._oa_locations(v, "OpenAlex (andere Fassung)")
        seen: set[str] = set()
        return [(s, u) for s, u in out if not (u in seen or seen.add(u))]

    def resolve_page(self, url: str) -> tuple[str, str]:
        """PDF einer Übersichtsseite (Repositorium): Angabe ``citation_pdf_url`` im Seitenkopf (DSpace, EPrints, OJS
        …), sonst bei DSpace 7 über dessen Schnittstelle. Rückgabe (PDF-Adresse, Grund wenn keine)."""
        host, lock = self._polite(url)
        try:
            with self.download_client.stream("GET", url, headers={"Accept": "text/html,*/*;q=0.5"}) as r:
                if r.status_code in (401, 403, 429):
                    return "", f"HTTP {r.status_code} (Bot-Schutz oder Login)"
                if r.status_code != 200:
                    return "", f"HTTP {r.status_code}"
                body = b""
                for chunk in r.iter_bytes():
                    body += chunk
                    if len(body) > MAX_PAGE:
                        break
                final = str(r.url)
        except httpx.HTTPError as e:
            return "", f"nicht erreichbar ({type(e).__name__})"
        finally:
            self._done(host, lock)
        html = body.decode("utf-8", "replace")
        if "challenge-platform" in html or "Just a moment..." in html or "anubis" in html.lower()[:5000]:
            return "", "Bot-Schutz"
        m = META_PDF.search(html)
        if m:
            return httpx.URL(final).join((m.group(1) or m.group(2)).replace("&amp;", "&")).__str__(), ""
        hm = HANDLE.search(urlsplit(final).path) or HANDLE.search(urlsplit(url).path)
        if hm:
            pdf = self._dspace7_pdf(final, hm.group(1))
            if pdf:
                return pdf, ""
        return "", "Übersichtsseite ohne PDF-Angabe"

    def _dspace7_pdf(self, page: str, handle: str) -> str:
        """DSpace 7: Eintrag per Handle → Bündel ORIGINAL → erste PDF-Datei → Adresse zum Herunterladen."""
        base = f"{urlsplit(page).scheme}://{urlsplit(page).netloc}/server/api"

        def get(url, **params):
            r = self._api(url, params=params or None, headers={"Accept": "application/json"})
            try:
                return r.json() if r is not None and r.status_code == 200 else None
            except ValueError:
                return None

        item = get(f"{base}/pid/find", id=f"hdl:{handle}")
        href = (((item or {}).get("_links") or {}).get("bundles") or {}).get("href")
        bundles = get(href) if href else None
        for b in ((bundles or {}).get("_embedded") or {}).get("bundles") or []:
            if b.get("name") != "ORIGINAL":
                continue
            bs = get(((b.get("_links") or {}).get("bitstreams") or {}).get("href") or "")
            for f in ((bs or {}).get("_embedded") or {}).get("bitstreams") or []:
                if str(f.get("name") or "").lower().endswith(".pdf"):
                    return ((f.get("_links") or {}).get("content") or {}).get("href") or ""
        return ""

    def fetch(self, url: str, limit: int = LARGE_PDF) -> tuple[bytes | None, str]:
        """Datei holen – höchstens ``limit`` Bytes; grössere werden nicht ganz geladen („grosse Datei …“)."""
        host, lock = self._polite(url)
        try:
            with self.download_client.stream("GET", url) as r:
                if r.status_code in (401, 403, 429):
                    return None, f"HTTP {r.status_code} (Zugang verweigert oder Bot-Schutz)"
                if r.status_code != 200:
                    return None, f"HTTP {r.status_code}"
                size = int(r.headers.get("content-length") or 0)
                if size > limit:
                    return None, f"grosse Datei ({size / 1048576:.0f} MB) – nicht von selbst angehängt"
                data = b""
                for chunk in r.iter_bytes():
                    data += chunk
                    if len(data) > limit:
                        return None, f"grosse Datei (über {limit / 1048576:.0f} MB) – nicht von selbst angehängt"
                return data, ""
        except httpx.HTTPError as e:
            return None, f"nicht erreichbar ({type(e).__name__})"
        finally:
            self._done(host, lock)

    def check(self, data: bytes, title: str, doi: str | None) -> str:
        """"" wenn die Datei passt, sonst der Grund."""
        if not data.startswith(b"%PDF"):
            return "keine PDF (wohl eine Webseite)"
        if len(data) < MIN_PDF_BYTES:
            return "zu klein für einen Volltext"
        try:
            text = norm(self.pdf_text(data, 3))
        except Exception as e:  # noqa: BLE001
            return f"PDF nicht lesbar ({type(e).__name__})"
        if doi and norm(doi) in text:
            return ""
        words = [w for w in norm(title).split() if len(w) >= 4]
        if not words:
            return ""
        share = sum(1 for w in words if w in text) / len(words)
        return "" if share >= TITLE_SHARE else f"anderer Text ({round(share * 100)} % der Titelwörter)"

    def pdf_in(self, data: bytes, title: str, doi: str | None) -> tuple[bytes | None, str]:
        """Die passende PDF aus einer Datei: die Datei selbst oder – bei einem ZIP (ICPSR liefert „.pdf.zip“) – die
        erste PDF darin, deren erste Seiten zum Eintrag passen. Rückgabe (PDF, Grund wenn keine)."""
        if data[:2] != b"PK":
            why = self.check(data, title, doi)
            return (None, why) if why else (data, "")
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                why = "ZIP ohne PDF"
                for info in z.infolist():
                    if not info.filename.lower().endswith(".pdf") or info.file_size > LARGE_PDF:
                        continue
                    pdf = z.read(info)
                    why = self.check(pdf, title, doi)
                    if not why:
                        return pdf, ""
                return None, f"ZIP: {why}"
        except (zipfile.BadZipFile, OSError, RuntimeError) as e:
            return None, f"ZIP nicht lesbar ({type(e).__name__})"

    def free_pdf(self, title: str, doi: str | None, eric: str | None = None, year: int | None = None) -> Outcome:
        out = Outcome()
        for source, url in self.candidates(doi, eric, title, year):
            page = ""
            if url.startswith("page:"):
                page = url[5:]
                url, why = self.resolve_page(page)
                if not url:
                    out.notes.append(f"{source}: {why}")
                    if "Bot" in why or "Login" in why:
                        out.manual = out.manual or page
                    continue
            data, why = self.fetch(url)
            if data is not None:
                data, why = self.pdf_in(data, title, doi)
            if why:
                out.notes.append(f"{source}: {why}")
                if "Bot-Schutz" in why or "grosse Datei" in why:
                    out.manual = out.manual or page or url
                continue
            out.source, out.url, out.data = source, url, data
            return out
        if not out.notes:
            out.notes.append("keine freie Fassung bekannt" if doi else "ohne DOI keine freie Fassung auffindbar")
        if not out.manual and doi:
            out.manual = f"https://doi.org/{doi}"  # Verlagsseite – mit Hochschulzugang oft erreichbar
        return out


# -- Ablauf je Eintrag (Recherche → Volltexte und Index → Texte ohne PDF) ---------------------------------------------
@dataclass
class Target:
    """Ein Eintrag in Zotero, zu dem ein Volltext fehlt. ``ref``: Schlüssel des Aufrufers (Treffer-ID, (lib, key))."""
    ref: object
    lib: str
    item_key: str
    title: str = ""
    year: int | None = None
    doi: str = ""
    url: str = ""


@dataclass
class Found:
    """Ergebnis je Eintrag. source: Zotero, OpenAlex, …; "" = nicht gefunden. note: was unterwegs geschah bzw. warum
    nichts gefunden wurde. doi_added: in Zotero ergänzte DOI. present: lag schon in Zotero."""
    ref: object
    found: bool
    source: str = ""
    url: str = ""
    note: str = ""
    doi_added: str = ""
    present: bool = False


def find_and_attach(port, finder: Finder, targets: Sequence[Target], *, zotero: bool = True,
                    add_doi: bool = True) -> tuple[list[Found], str, Counter]:
    """Je Eintrag: 1. DOI ergänzen (OpenAlex, Crossref; auch in Zotero eintragen), 2. Zotero selbst suchen lassen
    (Hochschulzugang; braucht das Plugin, nur Zotero auf diesem Computer), 3. freie Fassungen suchen, prüfen und
    anhängen. ``port``: ZoteroPort mit has_fulltext, item_data, set_doi, find_fulltext, attach_file.

    Rückgabe: Ergebnisse (in der Reihenfolge der Einträge), Zustand der Zotero-Suche ("" = gesucht, "off" = abgewählt,
    "web" = über die Web-API nicht möglich, "plugin" = Plugin fehlt oder ist zu alt) und Zählung für das Protokoll."""
    counts: Counter = Counter()
    results: dict[int, Found] = {}
    prepared = []  # (Index, Eintrag, DOI, Zotero-Daten, Notiz)
    for i, t in enumerate(targets):
        try:
            present = port.has_fulltext(t.lib, t.item_key)
            zdata = {} if present else port.item_data(t.lib, t.item_key)
        except SourceError as e:
            # Eintrag inzwischen in Zotero gelöscht: vermerken und weiter (Zotero nicht erreichbar: Abbruch)
            if e.http_status != 404:
                raise
            results[i] = Found(t.ref, False, "", "", "Eintrag in Zotero nicht mehr vorhanden")
            counts["nicht gefunden"] += 1
            continue
        if present:  # inzwischen in Zotero ergänzt
            results[i] = Found(t.ref, True, "Zotero", "", "lag schon in Zotero", present=True)
            counts["vorhanden"] += 1
            continue
        doi = clean_doi(t.doi) or clean_doi(zdata.get("DOI"))
        if not doi:
            m = re.search(r"^\s*DOI:\s*(\S+)", zdata.get("extra") or "", re.IGNORECASE | re.MULTILINE)
            doi = clean_doi(m.group(1)) if m else ""
        note, added = "", ""
        if not doi and add_doi:
            doi, src = finder.find_doi(t.title or zdata.get("title") or "", t.year)
            if doi:
                port.set_doi(t.lib, t.item_key, doi)
                note, added = f"DOI über {src} ergänzt", doi
                counts["DOI ergänzt"] += 1
        prepared.append((i, t, doi, zdata, note, added))

    port_backend = getattr(port, "backend", "local")
    zotero_state = "off" if not zotero else ("web" if port_backend != "local" else "")
    # Freie Quellen gleichzeitig mit Zotero abfragen (Zotero sucht Eintrag um Eintrag und braucht dafür am längsten);
    # angehängt wird eine freie Fassung nur, wenn Zotero nichts fand
    ex = ThreadPoolExecutor(max_workers=4)  # verschiedene Server gleichzeitig, jeder höflich
    pending = {x[0]: ex.submit(lambda x: finder.free_pdf(
        x[1].title or x[3].get("title") or "", x[2] or None,
        eric_id(x[3].get("url"), x[3].get("archiveLocation"), x[3].get("extra"), x[1].url), x[1].year), x)
        for x in prepared}
    try:
        if zotero and port_backend == "local" and prepared:
            for lib in sorted({x[1].lib for x in prepared}):
                group = [x for x in prepared if x[1].lib == lib]
                res = port.find_fulltext(lib, [x[1].item_key for x in group])
                if res is None:
                    zotero_state = "plugin"
                    break
                for i, t, _, _, note, added in group:
                    if (res.get(t.item_key) or {}).get("found"):
                        results[i] = Found(t.ref, True, "Zotero", "", note, added)
                        counts["Zotero"] += 1
                        pending[i].cancel()
        rest = [x for x in prepared if x[0] not in results]
        outcomes = [pending[x[0]].result() for x in rest]
    finally:
        ex.shutdown(wait=True, cancel_futures=True)
    for (i, t, doi, zdata, note, added), out in zip(rest, outcomes):
        if out.found:
            try:
                port.attach_file(t.lib, t.item_key, filename(zdata or {"title": t.title}), out.data, out.url)
                results[i] = Found(t.ref, True, out.source, out.url, note, added)
                counts[out.source] += 1
                continue
            except ResearchError as e:
                out.notes.append(f"Anhängen fehlgeschlagen: {e}")
        reason = "; ".join(x for x in [note, *out.notes] if x)
        if zotero_state == "":
            reason = "; ".join(x for x in ["Zotero: nichts gefunden", reason] if x)
        # Nicht gefunden: ``url`` ist die Seite zum Selbstholen (Liste „Selbst holen“), sofern es eine gibt
        results[i] = Found(t.ref, False, "", out.manual, reason, added)
        counts["nicht gefunden"] += 1
    return [results[i] for i in range(len(targets))], zotero_state, counts


def _year_ok(found, wanted) -> bool:
    try:
        return not wanted or not found or abs(int(found) - int(wanted)) <= 1
    except (TypeError, ValueError):
        return True


def filename(data: dict) -> str:
    """Dateiname wie in Zotero: „Erstautor et al. - Jahr - Titel.pdf“."""
    creators = data.get("creators") or []
    first = creators[0] if creators else {}
    who = first.get("lastName") or first.get("name") or "o. A."
    if len(creators) > 1:
        who += " et al."
    year = (re.search(r"\d{4}", str(data.get("date") or data.get("year") or "")) or [""])[0]
    title = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", data.get("title") or "Volltext")
    return " ".join(f"{who} - {year} - {title}".split())[:120].strip() + ".pdf"
