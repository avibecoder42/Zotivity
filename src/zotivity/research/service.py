"""Fassade der Recherche: verbindet Ablage, Quellen und Zotero. Die API (api.py) ruft nur diese Klasse auf."""

from __future__ import annotations

import re
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import PurePath

from . import ai as ai_mod
from . import export as export_mod
from . import protocol
from .errors import NotFound, ResearchError, SourceError, ZoteroWriteRefused
from .fulltext_find import Finder, Target, find_and_attach, publisher
from .http import Http
from .pool import (DEFAULT_PREFILTERS, balanced, evaluate, filter_pool, lang_matches, languages, status_of, summarize,
                   with_ids)
from .ports import KEY_NCBI, KEY_OPENALEX, KEY_SEMANTICSCHOLAR, KEY_ZOTERO_WEB, ChatModel, KeyStore, ZoteroPort
from .querybuild import TRANSLATABLE, build_all, clean_terms, parse_pubmed
from .querybuild import translate as translate_query_string
from .records import dedup_keys, find_dois, norm_doi, same_work, zotero_record
from .sources import ISO639_2, LANGUAGE_LIMIT_SOURCES, LIVE_SOURCES, SOURCES, SearchResult, source_label
from .sources import catalog
from .sources import ris as ris_mod
from .sources.arxiv import ArXiv
from .sources.crossref import Crossref
from .sources.econbiz import EconBiz
from .sources.eric import ERIC
from .sources.europepmc import EuropePMC
from .sources.openalex import OpenAlex
from .sources.osf import OSFPreprints
from .sources.pubmed import PubMed
from .sources.semanticscholar import SemanticScholar
from .sources.swisscovery import Swisscovery
from .store import Store, now

STATUSES = ("include", "exclude", "maybe", "open")
FOLDER_SLOTS = range(1, export_mod.MAX_FOLDERS + 1)
VERDICTS = ("restore", "borderline", "exclude")
DEFAULT_SOURCES = ["pubmed", "openalex"]
# Voreinstellungen je Quelle beim Übersetzen (wie im Projekt Onlineaggression bei OpenAlex)
DEFAULT_LIMITS = {"openalex": {"types": ["article", "review"], "max": 200}}
MAX_REVIEWERS = 3
FULLTEXT_STATUSES = ("", "not_retrieved", "include", "exclude")
SET_ASIDE_TAG = "litsearch-volltext-ausgeschlossen"


@dataclass
class ResearchConfig:
    email: str = ""          # für NCBI, OpenAlex und Crossref („polite pool“)
    zotero_user_id: str = ""
    user_name: str = ""      # wer entscheidet (Protokoll), wenn im Projekt niemand gewählt ist
    default_backend: str = "web"  # Zotero-Zugang neuer Projekte


class ResearchService:
    def __init__(self, store: Store, keys: KeyStore, zotero: dict[str, ZoteroPort] | None = None,
                 http: Http | None = None, chat: ChatModel | None = None, config: ResearchConfig | None = None,
                 sleep: Callable[[float], None] = time.sleep, pdf_text: Callable[[bytes, int], str] | None = None,
                 download_transport=None):
        self.store = store
        self.keys = keys
        # Volltexte suchen: Text der ersten PDF-Seiten (Zotivity gibt seinen PDF-Leser mit) und Transport für die PDFs
        self.pdf_text = pdf_text
        self.download_transport = download_transport
        self.zotero = zotero or {}
        self.http = http or Http(sleep=sleep)
        self.chat = chat  # KI-Vorauswahl folgt in Phase 2b
        self.config = config or ResearchConfig()
        self.sleep = sleep

    # ------------------------------------------------------------------------------------------ Quellen
    def pubmed(self) -> PubMed:
        return PubMed(self.http, self.keys.get(KEY_NCBI), self.config.email or None, sleep=self.sleep)

    def openalex(self) -> OpenAlex:
        return OpenAlex(self.http, self.config.email or None, self.keys.get(KEY_OPENALEX))

    def crossref(self) -> Crossref:
        return Crossref(self.http, self.config.email or None)

    def semanticscholar(self) -> SemanticScholar:
        return SemanticScholar(self.http, self.keys.get(KEY_SEMANTICSCHOLAR))

    def source(self, name: str):
        factories = {
            "pubmed": self.pubmed, "openalex": self.openalex, "semanticscholar": self.semanticscholar,
            "europepmc": lambda: EuropePMC(self.http, self.config.email or None),
            "eric": lambda: ERIC(self.http), "econbiz": lambda: EconBiz(self.http),
            "arxiv": lambda: ArXiv(self.http, sleep=self.sleep), "osf": lambda: OSFPreprints(self.http),
            "swisscovery": lambda: Swisscovery(self.http),
        }
        if name not in factories:
            raise ResearchError(f"{source_label(name)} lässt sich nicht direkt durchsuchen – Export als RIS importieren.",
                                "not_live")
        return factories[name]()

    def zotero_port(self, backend: str | None) -> ZoteroPort:
        port = self.zotero.get(backend or "web")
        if not port:
            raise ResearchError(f"Zotero-Zugang „{backend}“ ist nicht eingerichtet.", "zotero_config")
        return port

    def info(self) -> dict:
        keys = {k: bool(self.keys.get(k)) for k in (KEY_NCBI, KEY_OPENALEX, KEY_SEMANTICSCHOLAR, KEY_ZOTERO_WEB)}
        return {
            "sources": [{"id": k, "label": v, "live": k in LIVE_SOURCES} for k, v in SOURCES.items()],
            "catalog": [{**s, "key_ok": keys.get(s["key"]) if s["key"] else None} for s in catalog.CATALOG],
            "disciplines": catalog.DISCIPLINES,
            "access": catalog.ACCESS,
            "translatable": list(TRANSLATABLE),
            "zotero_backends": list(self.zotero),
            "ai": {k: v for k, v in self.ai_status().items() if k not in ("usage", "cost")},
            "keys": keys,
            "email": bool(self.config.email),
            "folder_slots": list(FOLDER_SLOTS),
            "language_limit_sources": list(LANGUAGE_LIMIT_SOURCES),
            "max_folders": export_mod.MAX_FOLDERS,
        }

    @staticmethod
    def suggest_sources(disciplines: list[str], languages: list[str] | None = None) -> list[str]:
        return catalog.suggest(disciplines, languages)

    # ------------------------------------------------------------------------------------------ Projekte
    def list_projects(self) -> list[dict]:
        return [{**p, "summary": self.summary(p["id"])} for p in self.store.projects()]

    def _settings(self, p: dict) -> dict:
        s = dict(p.get("settings") or {})
        s["sources"] = [x for x in s.get("sources") or [] if x in catalog.BY_ID and catalog.BY_ID[x]["access"] != "never"]
        if not s["sources"]:  # ältere Projekte: die Quellen, die schon Suchstrings haben
            used = {q["source"] for q in self.store.queries(p["id"])} if p.get("id") else set()
            s["sources"] = [x for x in DEFAULT_SOURCES + sorted(used) if x in SOURCES]
            s["sources"] = list(dict.fromkeys(s["sources"]))
        s.setdefault("disciplines", [])
        s.setdefault("key_papers", [])
        s.setdefault("ai_visible", True)  # KI-Schalter im Screening
        s.setdefault("reviewers", [])  # bis zu drei Namen (Screening, Protokoll)
        s.setdefault("current_reviewer", "")
        s.setdefault("selection_note", "")  # wie gesichtet wurde, wie Uneinigkeit gelöst wurde (PRISMA #8)
        s.setdefault("other_sources", [])  # Websites, Register, Referenzlisten … (PRISMA #6)
        s.setdefault("report_info", {})  # Registrierung, Förderung, Interessenkonflikte (PRISMA #24–26)
        # Sprachen der Literatur (Suchbegriffe und Datenbanken der KI); ohne Wahl nach der Sprache der Fragestellung
        s["languages_auto"] = not catalog.clean_languages(s.get("languages"))
        s["languages"] = catalog.literature_languages({**p, "settings": s})
        return s

    def get_project(self, pid: int) -> dict:
        p = self.store.project(pid)
        p["prefilters"] = with_ids(p["prefilters"])
        p["settings"] = self._settings(p)
        p["blocks"] = self.store.blocks(pid)
        p["summary"] = self.summary(pid)
        return p

    def create_project(self, data: dict) -> dict:
        data = dict(data)
        data.setdefault("prefilters", DEFAULT_PREFILTERS)
        data.setdefault("zotero_backend", self.config.default_backend)
        data["prefilters"] = with_ids(data["prefilters"])
        p = self.store.create_project(data)
        self.store.log(p["id"], "project_created", title=p["title"])
        return self.get_project(p["id"])

    def update_project(self, pid: int, data: dict) -> dict:
        data = dict(data)
        if data.get("prefilters") is not None:
            keep = ("count", "label", "matched", "hidden", "borderline", "reviewed")
            data["prefilters"] = [{k: v for k, v in f.items() if k not in keep} for f in with_ids(data["prefilters"])]
        if data.get("folder_map") is not None:
            data["folder_map"] = clean_folder_map(data["folder_map"])
        if data.get("settings") is not None:  # zusammenführen statt ersetzen
            data["settings"] = {**(self.store.project(pid).get("settings") or {}), **data["settings"]}
            if "sources" in data["settings"]:  # „nicht erlaubt“ ist nie wählbar
                data["settings"]["sources"] = [s for s in data["settings"]["sources"]
                                               if s in catalog.BY_ID and catalog.BY_ID[s]["access"] != "never"]
            data["settings"].pop("languages_auto", None)  # wird beim Lesen berechnet
            if "languages" in data["settings"]:  # leer = wieder nach der Sprache der Fragestellung
                langs = catalog.clean_languages(data["settings"]["languages"])
                if langs:
                    data["settings"]["languages"] = langs
                else:
                    data["settings"].pop("languages")
            if "reviewers" in data["settings"]:
                names = [" ".join(str(x).split()) for x in data["settings"]["reviewers"] or []]
                data["settings"]["reviewers"] = list(dict.fromkeys(x for x in names if x))[:MAX_REVIEWERS]
                if data["settings"].get("current_reviewer") not in data["settings"]["reviewers"]:
                    data["settings"]["current_reviewer"] = ""
        self.store.update_project(pid, data)
        return self.get_project(pid)

    def delete_project(self, pid: int) -> None:
        self.store.delete_project(pid)

    def _records(self, pid: int) -> list[dict]:
        """Der Pool: Treffer der jeweils letzten Suche je Suchstring und Quelle, dazu RIS-Importe. Treffer, die nur noch
        aus früheren Suchen oder gelöschten Suchstrings stammen, bleiben nur, wenn sie schon entschieden sind."""
        return [r for r in self.store.records(pid) if r["current"] or r["decision"]]

    def _pool_items(self, pid: int, project: dict | None = None) -> tuple[list[dict], list[dict]]:
        p = project or self.store.project(pid)
        prefilters = with_ids(p["prefilters"])
        reviews = self.store.reviews(pid)
        return [summarize(r, prefilters, reviews.get(r["id"])) for r in self._records(pid)], prefilters

    def reset_pool(self, pid: int, confirm: bool = False) -> dict:
        """Pool zurücksetzen: alle Treffer, Entscheide und KI-Vorschläge löschen (nur nach Bestätigung)."""
        if not confirm:
            raise ResearchError("Zurücksetzen nur nach ausdrücklicher Bestätigung.")
        decided = sum(1 for d in self.store.current_decisions(pid).values() if d["status"] != "open")
        n = self.store.delete_records(pid)
        self.store.log(pid, "pool_reset", records=n, decisions=decided)
        return {"deleted": n, "decisions": decided}

    def summary(self, pid: int) -> dict:
        """Kopfzeile jeder Ansicht: „PubMed 503 · OpenAlex 937 · gesichtet 380/1150 · ausgewählt 71“."""
        p = self.store.project(pid)
        items, prefilters = self._pool_items(pid, p)
        visible = [it for it in items if not it["hidden_by"]]
        status = Counter(status_of(it) for it in visible)
        recall = self._recall(p, items)
        lib = p["target_library"]
        handed_over = {link["record_id"] for link in self.store.links(pid)}
        queries = self.queries(pid)
        included = [it for it in items if status_of(it) == "include"]
        fulltexts = self.store.fulltexts(pid)
        asked = self.store.ai_suggestions(pid)
        stamps = self._suspect_stamps(asked)
        return {
            # KI-Vorschläge aus Stapeln vor 1.3.4 mit fehlenden Antworten: können beim falschen Treffer stehen
            "ai_suspect": sum(1 for it in visible if self._ai_kind(asked.get(it["id"]), stamps) == "suspect"),
            "sources": dict(Counter(s for it in items for s in it["sources"])),
            "pool": len(items),
            "visible": len(visible),
            "hidden": len(items) - len(visible),
            "hidden_unreviewed": sum(1 for it in items if it["hidden_by"] and not it["decision"]),
            "screened": len(visible) - status["open"],
            "included": sum(1 for it in items if status_of(it) == "include"),
            "maybe": status["maybe"],
            "excluded": status["exclude"],
            "borderline": sum(1 for it in visible if it["borderline"]),
            "borderline_open": sum(1 for it in visible if it["borderline"] and status_of(it) == "open"),
            "no_abstract": sum(1 for it in items if it["no_abstract"]),
            "in_zotero": sum(1 for it in items if it["zotero_key"] and it["zotero_lib"] == lib),
            # noch mit einer früheren Zielbibliothek abgeglichen: Der Pool bittet um einen neuen Abgleich
            "in_zotero_other": sum(1 for it in items if it["zotero_key"] and it["zotero_lib"] != lib and it["id"] not in handed_over),
            "by_folder": {str(k): v for k, v in Counter(it["decision"]["folder"] for it in items
                                                          if status_of(it) == "include").items()},
            "queries": len(queries),
            "queries_open": sum(1 for q in queries if q["source"] in LIVE_SOURCES and not q["current_run"]),  # noch nicht in dieser Fassung gesucht
            "runs": len(self.store.runs(pid)),
            "handover_open": sum(1 for it in included if it["id"] not in handed_over),
            "fulltext_done": sum(1 for it in included if (fulltexts.get(it["id"]) or {}).get("status") in ("include", "exclude", "not_retrieved")),
            "key_papers": len(recall),
            "recall_warnings": sum(1 for r in recall if r["warn"]),
        }

    # ------------------------------------------------------------------------------------------ Suchstrategie
    def set_blocks(self, pid: int, blocks: list[dict]) -> list[dict]:
        return self.store.replace_blocks(pid, blocks)

    def build(self, pid: int, blocks: list[dict] | None = None) -> dict:
        p = self.store.project(pid)
        sources = self._settings(p)["sources"]
        return build_all(blocks if blocks is not None else self.store.blocks(pid), sources)

    @staticmethod
    def translate(string: str, to: str = "openalex") -> dict:
        if to not in TRANSLATABLE:
            raise ResearchError(f"Übersetzen nach {source_label(to)} ist nicht vorgesehen.")
        return translate_query_string(string, to)

    def translate_query(self, qid: int, targets: list[str]) -> list[dict]:
        """PubMed-Suchstring in die gewählten Quellen übersetzen; je Quelle eine neue Version mit gleichem Namen."""
        q = self.store.query(qid)
        if q["source"] != "pubmed":
            raise ResearchError("Übersetzt wird von PubMed aus – bitte einen PubMed-Suchstring wählen.")
        out = []
        for t in targets:
            if t == "pubmed":
                continue
            r = self.translate(q["string"], t)
            if not r["string"]:
                continue
            existing = [x for x in self.store.queries(q["project_id"]) if x["name"] == q["name"] and x["source"] == t]
            if existing and existing[0]["string"] == r["string"]:
                out.append({**existing[0], "notes": r["notes"]})
                continue
            note = f"übersetzt aus PubMed v{q['version']}" + (f"; {' '.join(r['notes'])}" if r["notes"] else "")
            limits = existing[0]["limits"] if existing else DEFAULT_LIMITS.get(t, {})
            out.append({**self.add_query(q["project_id"], q["name"], t, r["string"], limits, note), "notes": r["notes"]})
        return out

    def terms(self, pid: int) -> dict:
        """Begriffe aus Suchstrategie und Suchstrings – als Vorschläge für Ausnahmen bei Ausschlussregeln."""
        p = self.store.project(pid)
        blocks = [{"name": b["name"] or "Block", "kind": b["kind"], "terms": clean_terms(b["terms"])}
                  for b in self.store.blocks(pid) if clean_terms(b["terms"])]
        queries = []
        for q in self.store.queries(pid):
            if q["source"] != "pubmed":
                continue
            found: list[str] = []

            def walk(n, negated=False):
                if n[0] == "term":
                    t = n[1].strip().strip('"').strip()
                    if t and not negated and t.lower() not in (x.lower() for x in found):
                        found.append(t)
                elif n[0] == "group":
                    walk(n[1], negated)
                else:
                    walk(n[1], negated)
                    walk(n[2], negated or n[0] == "not")

            walk(parse_pubmed(q["string"]))
            queries.append({"name": q["name"], "terms": found})
        return {"blocks": blocks, "queries": queries, "project": p["title"]}

    # ------------------------------------------------------------------------------------------ Suchstrings
    def queries(self, pid: int) -> list[dict]:
        self.store.project(pid)
        runs = self.store.runs(pid)
        out = []
        for q in self.store.queries(pid):
            last = [r for r in runs if r["source"] == q["source"] and r["name"] == q["name"] and r["kind"] == "search"]
            out.append({**q, "last_run": last[-1] if last else None,
                        "current_run": bool(last and last[-1]["version"] == q["version"])})
        return out

    def add_query(self, pid: int, name: str, source: str, string: str, limits: dict | None = None, note: str = "") -> dict:
        name, string = (name or "").strip(), (string or "").strip()
        if not name or not string:
            raise ResearchError("Name und Suchstring dürfen nicht leer sein.")
        if source not in SOURCES:
            raise ResearchError(f"Unbekannte Quelle: {source}")
        q = self.store.add_query(pid, name, source, string, limits, note)
        self.store.log(pid, "query_saved", name=name, source=source, version=q["version"])
        return q

    def language_query(self, qid: int, lang: str = "de") -> dict:
        """Zweite Anfrage mit derselben Suche, nur in einer Sprache (z. B. „nur Deutsch“): Bei abgeschnittenen Läufen
        („200 von 20'838“) fallen sonst die wenigen deutschsprachigen Treffer weg. Name: ``<Name>_<Sprache>``."""
        q = self.store.query(qid)
        if q["source"] not in LANGUAGE_LIMIT_SOURCES:
            raise ResearchError(f"{source_label(q['source'])} kennt keine Sprachgrenze.")
        if lang not in ISO639_2:
            raise ResearchError(f"Unbekannte Sprache: {lang}")
        name = f"{q['name']}_{lang}"
        limits = {**(q["limits"] or {}), "languages": [lang]}
        existing = [x for x in self.store.queries(q["project_id"]) if x["name"] == name and x["source"] == q["source"]]
        if existing and existing[0]["string"] == q["string"] and (existing[0]["limits"] or {}) == limits:
            return existing[0]
        return self.add_query(q["project_id"], name, q["source"], q["string"], limits,
                              f"wie {q['name']} v{q['version']}, nur Sprache {lang}")

    def import_query_files(self, pid: int, files: list[dict], source: str = "pubmed",
                           limits: dict | None = None) -> list[dict]:
        """Suchstrings aus Textdateien (z. B. queries/cyberaggression/*.txt): Name = Dateiname ohne Endung."""
        out = []
        for f in files:
            text = f.get("content") or ""
            string = " ".join(text.split())
            if not string:
                continue
            name = PurePath(f.get("filename") or "Suchstring").stem
            existing = [q for q in self.store.queries(pid) if q["name"] == name and q["source"] == source]
            if existing and existing[0]["string"] == string:
                out.append(existing[0])
                continue
            out.append(self.add_query(pid, name, source, string, limits, note=f"aus {f.get('filename', '')}"))
        return out

    def update_query(self, qid: int, data: dict) -> dict:
        return self.store.update_query(qid, string=data.get("string"), limits=data.get("limits"),
                                       name=data.get("name"), note=data.get("note"))

    def delete_query(self, qid: int) -> None:
        self.store.delete_query(qid)

    def count(self, source: str, string: str, limits: dict | None = None) -> dict:
        if not (string or "").strip():
            return {"count": 0, "translation": "", "warnings": [], "upper_bound": False}
        res: SearchResult = self.source(source).count(string, limits)
        return {"count": res.count, "translation": res.translation, "warnings": res.warnings, "upper_bound": res.upper_bound}

    def count_query(self, qid: int) -> dict:
        q = self.store.query(qid)
        res = self.count(q["source"], q["string"], q["limits"])
        self.store.set_count(qid, res["count"], res["translation"])
        self.store.log(q["project_id"], "count", name=q["name"], source=q["source"], version=q["version"], hits=res["count"])
        return {**self.store.query(qid), "warnings": res["warnings"], "upper_bound": res["upper_bound"]}

    def run_query(self, qid: int, max_records: int | None = None) -> dict:
        q = self.store.query(qid)
        pid = q["project_id"]
        limits = q["limits"] or {}
        res = self.source(q["source"]).search(q["string"], limits, max_records or limits.get("max"))
        run_id = self.store.add_run(pid, query_id=qid, kind="search", source=q["source"], name=q["name"],
                                    string=q["string"], version=q["version"], limits=limits, hits=res.count,
                                    translation=res.translation, note="; ".join(res.warnings))
        stats = self.store.add_records(pid, run_id, res.records)
        self.store.update_run(run_id, fetched=stats["fetched"], new_records=stats["new"],
                              duplicates=stats["duplicates"] + stats["duplicates_in_run"])
        self.store.set_count(qid, res.count, res.translation)
        self.store.log(pid, "run", run=run_id, name=q["name"], source=q["source"], hits=res.count, **stats)
        return {"run": run_id, "hits": res.count, "warnings": res.warnings, **stats}

    def runs(self, pid: int) -> list[dict]:
        self.store.project(pid)
        return self.store.runs(pid)

    def import_ris(self, pid: int, filename: str, content: str | bytes, source: str = "ris", name: str = "",
                   string: str = "", hits: int | None = None, searched_on: str = "") -> dict:
        """``searched_on`` (JJJJ-MM-TT): Tag der Suche in der Datenbank – PRISMA verlangt ihn, nicht den Tag des Imports."""
        self.store.project(pid)
        searched_on = (searched_on or "").strip()
        if searched_on and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", searched_on):
            raise ResearchError("Suchdatum bitte als JJJJ-MM-TT angeben.")
        records = ris_mod.parse(content)
        if not records:
            raise ResearchError("Keine RIS-Datensätze gefunden. Ist die Datei im RIS-Format exportiert?", "ris")
        name = name or PurePath(filename or "Import").stem
        run_id = self.store.add_run(pid, kind="import", source=source or "ris", name=name, string=string or "",
                                    hits=hits, filename=filename or "", searched_on=searched_on)
        stats = self.store.add_records(pid, run_id, records)
        self.store.update_run(run_id, fetched=stats["fetched"], new_records=stats["new"],
                              duplicates=stats["duplicates"] + stats["duplicates_in_run"])
        self.store.log(pid, "import", run=run_id, filename=filename, source=source, **stats)
        return {"run": run_id, "hits": hits, **stats}

    # ------------------------------------------------------------------------------------------ Pool
    @staticmethod
    def rule_stats(prefilters: list[dict], items: list[dict]) -> dict[str, dict]:
        """Je Regel: getroffen, ausgeblendet, Grenzfall (Ausnahme), geprüft, aufgenommen, ausgeschlossen."""
        out = {}
        for f in prefilters:
            hit = [it for it in items if f["id"] in it["matched_by"]]
            out[f["id"]] = {
                "matched": len(hit),
                "hidden": sum(1 for it in hit if f["id"] in it["hidden_by"]),
                "exception": sum(1 for it in hit if any(b["rule"] == f["id"] for b in it["borderline"])),
                "reviewed": sum(1 for it in hit if f["id"] in it["reviews"] or it["decision"]),
                "flagged": sum(1 for it in hit if it["borderline"]),
                "included": sum(1 for it in hit if status_of(it) == "include"),
                "excluded": sum(1 for it in hit if status_of(it) == "exclude"),
            }
        return out

    def pool(self, pid: int, **filters) -> dict:
        p = self.store.project(pid)
        items, prefilters = self._pool_items(pid, p)
        stats = self.rule_stats(prefilters, items)
        records = self._records(pid)
        reviews = self.store.reviews(pid)
        for f in prefilters:  # abgeschaltete Regel: wie viele sie ausblenden würde
            if not f.get("active"):
                on = {**f, "active": True}
                stats[f["id"]]["hidden"] = sum(1 for rec in records if evaluate([on], rec, reviews.get(rec["id"]))["hidden"])
        shown = filter_pool(items, **{k: v for k, v in filters.items() if v not in (None, "")})
        return {"items": shown, "total": len(items), "hidden": sum(1 for it in items if it["hidden_by"]),
                "languages": languages(items),
                "prefilters": [{**f, **stats.get(f["id"], {}), "count": stats.get(f["id"], {}).get("hidden", 0)}
                               for f in prefilters],
                "queries": sorted({q for it in items for q in it["queries"]}),
                "sources": sorted({s for it in items for s in it["sources"]}),
                "no_abstract": sum(1 for it in items if it["no_abstract"]),
                "stale": sum(1 for it in items if it["stale"]),
                "abstracts_open": sum(1 for r in records if self._needs_abstract(r)),
                "abstracts_retry": sum(1 for r in records if self._needs_abstract(r, True))}

    def zotero_match(self, pid: int, backend: str | None = None) -> dict:
        """Abgleich mit der Zotero-Zielbibliothek: welche Treffer sind schon da (DOI, PMID, Titel)? Eine gleiche DOI
        oder PMID genügt. Ein gleicher Titel zählt wie im Pool nur, wenn Jahr und Kennungen nicht widersprechen – sonst
        gälte ein Preprint, eine Neuauflage oder ein „Letter to the editor“ als „schon in Zotero“, würde ausgeblendet
        und bei der Übergabe durch den fremden Eintrag ersetzt."""
        p = self.store.project(pid)
        port = self.zotero_port(backend or p["zotero_backend"])
        lib = p["target_library"]
        index: dict[str, str] = {}
        by_title: dict[str, list[tuple[str, dict]]] = {}
        n_items = 0
        for item in port.iter_items(lib):
            n_items += 1
            z = zotero_record(item.get("data") or {})
            for k in dedup_keys(z):
                index.setdefault(k, item["key"])
                if k.startswith("title:"):
                    by_title.setdefault(k, []).append((item["key"], z))
        self.store.replace_zotero_index(pid, lib, index)
        found = {}
        for rec in self._records(pid):
            data = rec.get("data") or {}
            keys = sorted(dedup_keys(data))
            hit = next((index[k] for k in keys if not k.startswith("title:") and k in index), None)
            if not hit:
                hit = next((key for k in keys if k.startswith("title:")
                            for key, z in by_title.get(k, []) if same_work(data, z)), None)
            if hit:
                found[rec["id"]] = hit
        self.store.set_zotero_matches(pid, lib, found)
        self.store.log(pid, "zotero_match", library=lib, backend=port.backend, items=n_items, matches=len(found))
        return {"library": lib, "items": n_items, "matches": len(found)}

    def review(self, pid: int, record_ids: list[int], verdict: str, rule_id: str | None = None,
               by: str | None = None) -> dict:
        """Ausgeblendete prüfen: zurückholen, als Grenzfall kennzeichnen oder Ausschluss bestätigen."""
        if verdict not in VERDICTS:
            raise ResearchError(f"Unbekannte Prüfung: {verdict}")
        p = self.store.project(pid)
        prefilters = {f["id"]: f for f in with_ids(p["prefilters"])}
        items = {it["id"]: it for it in self._pool_items(pid, p)[0]}
        by = self._by(pid, by)
        done = 0
        for rid in record_ids:
            it = items.get(int(rid))
            if not it:
                continue
            rules = [rule_id] if rule_id else (it["hidden_by"] or it["matched_by"])
            labels = [prefilters[r]["label"] if r in prefilters else r for r in rules]
            for r in rules:
                self.store.set_review(pid, it["id"], r, verdict, by)
            current = self.store.current_decision(pid, it["id"])
            if verdict == "borderline":
                self.mark_borderline(pid, it["id"], True, "geprüft: " + "; ".join(labels), by)
            elif verdict == "exclude" and (not current or current["status"] == "open"):
                self.decide(pid, it["id"], "exclude", reason="Vorfilter: " + "; ".join(labels), by=by)
            done += 1
        self.store.log(pid, "review", verdict=verdict, rule=rule_id, records=done)
        return {"reviewed": done, "verdict": verdict}

    # -- Abstracts nachladen -------------------------------------------------------------------------
    @staticmethod
    def _needs_abstract(rec: dict, retry: bool = False) -> bool:
        """Noch nicht versucht – bzw. (retry) versucht, aber eine Quelle war nicht erreichbar oder überlastet."""
        data = rec.get("data") or {}
        if len((rec.get("abstract") or "").strip()) >= 50:
            return False
        return bool(data.get("abstract_failed")) if retry else not data.get("abstract_tried")

    def fetch_abstracts(self, pid: int, limit: int = 25, retry: bool = False) -> dict:
        """Fehlende Abstracts nachladen: Crossref (JATS), PubMed (PMID oder DOI), Semantic Scholar. Je Aufruf
        höchstens ``limit`` Datensätze; ohne Fund bleibt der Hinweis „nur Titel“ – nie ein Ausschluss. Fällt eine Quelle
        aus (Fehler, HTTP 429), merkt sich die App das; ``retry`` fragt später nur diese Quellen erneut."""
        todo = [r for r in self._records(pid) if self._needs_abstract(r, retry)][:limit]
        sources = ("Crossref", "PubMed", "Semantic Scholar")
        wanted = {r["id"]: set((r.get("data") or {}).get("abstract_failed") or sources) if retry else set(sources)
                  for r in todo}
        found: dict[int, tuple[str, str]] = {}
        failed: dict[int, set[str]] = {r["id"]: set() for r in todo}
        errors: list[str] = []
        cr = self.crossref()
        for r in todo:
            if r.get("doi") and "Crossref" in wanted[r["id"]]:
                try:
                    w = cr.work(r["doi"])
                except SourceError as e:
                    errors.append(str(e))
                    failed[r["id"]].add("Crossref")
                    continue
                if w and len(w.get("abstract") or "") >= 50:
                    found[r["id"]] = (w["abstract"], "Crossref")
        rest = [r for r in todo if r["id"] not in found and "PubMed" in wanted[r["id"]]]
        if rest:
            try:
                pm = self.pubmed()
                by_pmid = pm.by_pmids([r["pmid"] for r in rest if r.get("pmid")])
                by_doi = pm.by_dois([norm_doi(r["doi"]) for r in rest if r.get("doi") and not r.get("pmid")])
                for r in rest:
                    rec = by_pmid.get(r.get("pmid") or "") or by_doi.get(norm_doi(r.get("doi") or ""))
                    if rec and len(rec.get("abstract") or "") >= 50:
                        found[r["id"]] = (rec["abstract"], "PubMed")
            except SourceError as e:
                errors.append(str(e))
                for r in rest:
                    failed[r["id"]].add("PubMed")
        rest = [r for r in todo if r["id"] not in found and r.get("doi") and "Semantic Scholar" in wanted[r["id"]]]
        if rest:
            try:
                got = self.semanticscholar().abstracts([norm_doi(r["doi"]) for r in rest])
                for r in rest:
                    a = got.get(norm_doi(r["doi"]))
                    if a and len(a) >= 50:
                        found[r["id"]] = (a, "Semantic Scholar")
            except SourceError as e:
                errors.append(str(e))
                for r in rest:
                    failed[r["id"]].add("Semantic Scholar")
        by_source: Counter = Counter()
        for r in todo:
            data = dict(r.get("data") or {})
            if r["id"] in found:
                data["abstract"], data["abstract_source"] = found[r["id"]]
                by_source[data["abstract_source"]] += 1
                data.pop("abstract_failed", None)
            elif failed[r["id"]]:
                data["abstract_failed"] = sorted(failed[r["id"]])
            else:
                data.pop("abstract_failed", None)
            data["abstract_tried"] = True
            self.store.update_record_data(r["id"], data)
        records = self._records(pid)
        remaining = sum(1 for r in records if self._needs_abstract(r, retry))
        if retry:  # beim erneuten Versuch nicht endlos dieselben Treffer: was wieder scheitert, wartet auf das nächste Mal
            remaining = 0 if not found else remaining
        self.store.log(pid, "abstracts", checked=len(todo), filled=len(found), by_source=dict(by_source), retry=retry)
        return {"checked": len(todo), "filled": len(found), "by_source": dict(by_source), "remaining": remaining,
                "retry_possible": sum(1 for r in records if self._needs_abstract(r, True)),
                "errors": sorted(set(errors))[:3]}

    # -- Recall-Check ----------------------------------------------------------------------------------
    def set_key_papers(self, pid: int, text: str) -> dict:
        """Schlüsselarbeiten aus beliebigem Text (z. B. einer Markdown-Tabelle): jede DOI zählt."""
        dois = find_dois(text)
        self.update_project(pid, {"settings": {"key_papers": [{"doi": d} for d in dois]}})
        return self.recall(pid)

    def _recall(self, p: dict, items: list[dict]) -> list[dict]:
        papers = (p.get("settings") or {}).get("key_papers") or []
        by_doi = {norm_doi(it["doi"]): it for it in items if it["doi"]}
        labels = {f["id"]: f["label"] for f in with_ids(p["prefilters"])}
        out = []
        for kp in papers:
            doi = norm_doi(kp.get("doi", ""))
            it = by_doi.get(doi)
            if not it:
                out.append({"doi": doi, "status": "missing", "warn": True, "title": "",
                            "message": "nicht gefunden – kein Suchstring trifft diese Arbeit"})
                continue
            st = status_of(it)
            if it["hidden_by"] and not it["decision"]:
                status, warn = "hidden", True
                msg = "ausgeblendet durch " + "; ".join(labels.get(h, h) for h in it["hidden_by"])
            elif it["borderline"] and st == "open":
                status, warn, msg = "borderline", False, "Grenzfall – in der Warteschlange"
            elif st == "open":
                status, warn, msg = "visible", False, "sichtbar, noch nicht gesichtet"
            else:
                status, warn = st, False
                msg = {"include": "aufgenommen", "exclude": "ausgeschlossen", "maybe": "unsicher"}.get(st, st)
            out.append({"doi": doi, "status": status, "warn": warn, "message": msg, "record_id": it["id"],
                        "title": it["title"], "sources": it["sources"], "queries": it["queries"],
                        "zotero": bool(it["zotero_key"]), "no_abstract": it["no_abstract"]})
        return out

    def recall(self, pid: int) -> dict:
        p = self.store.project(pid)
        items, _ = self._pool_items(pid, p)
        rows = self._recall(p, items)
        return {"papers": rows, "warnings": sum(1 for r in rows if r["warn"])}

    # ------------------------------------------------------------------------------------------ Screening
    def queue(self, pid: int, status: str = "open", lang: str = "") -> dict:
        """status: open | maybe | include | exclude | all | borderline (Grenzfälle) | hidden (ausgeblendet).
        lang: nur Treffer dieser Sprache(n) (``de``, ``de,en``, ``none`` = ohne Angabe). Die Treffer kommen nach Quellen
        abwechselnd (``balanced``), damit nicht eine Quelle die ersten Tausend Karten füllt."""
        p = self.store.project(pid)
        items, _ = self._pool_items(pid, p)
        all_visible = [it for it in items if not it["hidden_by"]]
        langs = languages([it for it in all_visible if status_of(it) == "open"])
        if lang:
            items = [it for it in items if lang_matches(it, lang)]
        visible = [it for it in items if not it["hidden_by"]]
        if status == "hidden":
            shown = [it for it in items if it["hidden_by"]]
        elif status == "borderline":
            shown = sorted((it for it in visible if it["borderline"]),
                           key=lambda it: (status_of(it) != "open", -it["borderline_strength"], it["id"]))
        elif status.startswith("ai_"):  # offene Treffer nach KI-Vorschlag: ai_include, ai_borderline, ai_exclude, ai_none
            want = status[3:]
            shown = [it for it in visible if status_of(it) == "open"
                     and ((it.get("ai") or {}).get("label") or "none") == want]
        elif status and status != "all":
            shown = [it for it in visible if status_of(it) == status]
        else:
            shown = visible
        if status != "borderline":
            # abwechselnd in genau der Liste, die gezeigt wird – sonst rückten ausgeblendete oder schon entschiedene
            # Treffer die übrigen einer Quelle nach hinten
            shown = balanced(shown)
        return {"items": shown, "visible": len(visible), "lang": lang, "languages": langs,
                "counts": dict(Counter(status_of(it) for it in visible)),
                "ai_counts": dict(Counter((it.get("ai") or {}).get("label") or "none" for it in visible
                                          if status_of(it) == "open")),
                "borderline": sum(1 for it in visible if it["borderline"]),
                "hidden": len(items) - len(visible),
                "folders": p["folder_map"], "criteria_out": [x.strip() for x in p["criteria_out"].splitlines() if x.strip()]}

    METHODS = ("card", "list")

    def _by(self, pid: int, by: str | None = None) -> str:
        """Wer entscheidet: ausdrücklich genannt, sonst die im Projekt gewählte Person."""
        if by is not None:
            return by
        s = self.store.project(pid).get("settings") or {}
        current = s.get("current_reviewer") or ""
        return current if current in (s.get("reviewers") or []) else self.config.user_name

    def _folder_slots(self, pid: int) -> set[int]:
        """Nummern der Ordner, die unter „Ziel & Ordner“ angelegt sind."""
        return {int(f["slot"]) for f in (self.store.project(pid).get("folder_map") or []) if str(f.get("slot", "")).isdigit()}

    def _decision_row(self, pid: int, rid: int, status: str, folder, reason: str, by: str | None,
                      borderline: bool | None, borderline_reason: str | None, ai: dict, ai_shown: bool | None,
                      method: str, batch: str = "") -> dict:
        if status not in STATUSES:
            raise ResearchError(f"Unbekannter Entscheid: {status}")
        if status == "include":
            if folder is None:
                raise ResearchError("Beim Aufnehmen fehlt der Ordner.")
            if int(folder) not in FOLDER_SLOTS:
                raise ResearchError(f"Ordner 1–{export_mod.MAX_FOLDERS}.")
            if int(folder) not in self._folder_slots(pid):
                # Sonst landen Treffer in einem Ordner ohne Sammlung und fehlen bei der Übergabe
                raise ResearchError(f"Ordner {int(folder)} gibt es nicht. Lege ihn zuerst unter „Ziel & Ordner“ an.")
        else:
            folder = None
        if method not in self.METHODS:
            raise ResearchError(f"Unbekannte Entscheidweise: {method}")
        current = self.store.current_decision(pid, rid)
        if borderline is None:  # das Kennzeichen bleibt beim nächsten Entscheid erhalten
            borderline = bool(current and current["borderline"])
            if borderline_reason is None:
                borderline_reason = current["borderline_reason"] if current else ""
        # Der damalige KI-Vorschlag gehört zum Entscheid – auch wenn er ausgeblendet war (dann ai_shown = 0)
        return dict(record_id=rid, status=status, folder=int(folder) if folder is not None else None, reason=reason or "",
                    by=by if by is not None else self.config.user_name, ai_suggestion=ai.get("label") or None,
                    ai_reason=ai.get("reason") or None, borderline=borderline, borderline_reason=borderline_reason or "",
                    ai_shown=ai_shown if ai.get("label") else None, method=method, batch=batch)

    def decide(self, pid: int, rid: int, status: str, folder: int | None = None, reason: str = "",
               by: str | None = None, borderline: bool | None = None, borderline_reason: str | None = None,
               ai_shown: bool | None = None, method: str = "card") -> dict:
        ai = self.store.ai_suggestions(pid).get(rid) or {}
        row = self._decision_row(pid, rid, status, folder, reason, self._by(pid, by), borderline, borderline_reason, ai,
                                 ai_shown, method)
        return self.store.add_decisions(pid, [row])[0]

    def decide_bulk(self, pid: int, items: list[dict], ai_shown: bool | None = None, method: str = "list",
                    by: str | None = None) -> dict:
        """Sammel-Übernahme (Ansicht „Liste“): alle Entscheide als ein Stapel – „rückgängig“ nimmt ihn ganz zurück."""
        self.store.project(pid)
        if not items:
            raise ResearchError("Nichts zu übernehmen.")
        ai = self.store.ai_suggestions(pid)
        batch = f"b{int(time.time() * 1000):x}"
        by = self._by(pid, by)
        rows = [self._decision_row(pid, int(x["record_id"]), x.get("status", ""), x.get("folder"), x.get("reason", ""), by,
                                   None, None, ai.get(int(x["record_id"])) or {}, ai_shown, method, batch) for x in items]
        saved = self.store.add_decisions(pid, rows)
        self.store.log(pid, "decisions_bulk", batch=batch, count=len(saved), method=method, ai_shown=ai_shown,
                       counts=dict(Counter(r["status"] for r in saved)))
        return {"batch": batch, "count": len(saved), "counts": dict(Counter(r["status"] for r in saved))}

    def move_folder(self, pid: int, src: int, dst: int) -> dict:
        """Aufgenommene Treffer von einem Ordner in einen anderen (z. B. bevor ein Ordner gelöscht wird). Als Stapel:
        „rückgängig“ nimmt die ganze Verschiebung zurück."""
        if src == dst or src not in FOLDER_SLOTS or dst not in FOLDER_SLOTS:
            raise ResearchError("Ungültige Ordner zum Verschieben.")
        if dst not in self._folder_slots(pid):
            raise ResearchError(f"Ordner {dst} gibt es nicht. Lege ihn zuerst unter „Ziel & Ordner“ an.")
        current = [d for d in self.store.current_decisions(pid).values() if d["status"] == "include" and d["folder"] == src]
        if not current:
            return {"moved": 0}
        batch = f"m{int(time.time() * 1000):x}"
        self.store.add_decisions(pid, [{**{k: d[k] for k in ("record_id", "status", "reason", "by", "ai_suggestion", "ai_reason",
                                                                "borderline", "borderline_reason", "ai_shown", "method")},
                                        "folder": dst, "batch": batch} for d in current])
        self.store.log(pid, "folder_moved", src=src, dst=dst, count=len(current), batch=batch)
        return {"moved": len(current), "batch": batch}

    def mark_borderline(self, pid: int, rid: int, on: bool = True, reason: str = "", by: str | None = None) -> dict:
        """Kennzeichen „Grenzfall“ (Taste G) setzen oder entfernen; der Entscheid selbst bleibt."""
        current = self.store.current_decision(pid, rid)
        status = current["status"] if current else "open"
        return self.store.add_decision(pid, rid, status, current["folder"] if current else None,
                                       current["reason"] if current else "", self._by(pid, by),
                                       borderline=on, borderline_reason=reason if on else "")

    def undo(self, pid: int) -> dict | None:
        self.store.project(pid)
        return self.store.undo_decision(pid)

    # ------------------------------------------------------------------------------------------ KI-Vorschläge
    def ai_status(self) -> dict:
        if not self.chat:
            return {"available": False, "model": "", "message": "Kein Sprachmodell eingerichtet: unter Einstellungen → "
                    "Sprachmodelle einen Schlüssel speichern."}
        usage = dict(getattr(self.chat, "usage", {}) or {})
        model = getattr(self.chat, "model", "") or getattr(self.chat, "label", "")
        return {"available": True, "model": model, "label": getattr(self.chat, "label", model),
                "provider": getattr(self.chat, "provider", ""), "vendor": getattr(self.chat, "vendor", ""),
                "key_source": getattr(self.chat, "key_source", ""), "effort": getattr(self.chat, "effort", ""),
                "usage": usage, "cost": ai_mod.estimate_cost(model, usage), "used_total": ai_mod.used(model, usage),
                "prices": ai_mod.PRICES.get(model), "cost_per_record": ai_mod.estimate_cost(model, ai_mod.PER_RECORD)}

    def _model(self) -> str:
        return getattr(self.chat, "model", "") or getattr(self.chat, "label", "")

    def _snapshot(self) -> dict:
        return dict(getattr(self.chat, "usage", {}) or {})

    def _used_since(self, before: dict) -> dict:
        """Verbrauch dieses einen Aufrufs (der Adapter zählt seit Dienststart)."""
        after = self._snapshot()
        return ai_mod.used(self._model(), {k: after.get(k, 0) - before.get(k, 0) for k in after})

    def ai_estimate(self, pid: int, kind: str, blocks: list[dict] | None = None, parent: str = "") -> dict:
        """Geschätzte Token (und Kosten, falls der Preis bekannt ist) für einen KI-Vorschlag – vor dem Aufruf."""
        p = self.store.project(pid)
        if kind == "sources":
            text, schema = ai_mod.sources_system() + ai_mod.sources_prompt(p), ai_mod.sources_schema()
        elif kind == "blocks":
            text = ai_mod.blocks_system(catalog.literature_languages(p)) + ai_mod.blocks_prompt(
                p, blocks if blocks is not None else self.store.blocks(pid))
            schema = ai_mod.BLOCKS_SCHEMA
        elif kind == "folders":
            items, _ = self._pool_items(pid, p)
            text, schema = ai_mod.folders_system() + ai_mod.folders_prompt(p, export_mod.norm_path(parent), [], *self._folder_titles(items)), ai_mod.FOLDERS_SCHEMA
        elif kind == "report":
            text, schema = ai_mod.report_system("Deutsch") + protocol.report_facts(self, pid), ai_mod.REPORT_SCHEMA
        else:
            raise ResearchError(f"Unbekannte Schätzung: {kind}")
        return ai_mod.estimate(self._model() if self.chat else "", ai_mod.tokens(text) + ai_mod.schema_tokens(schema),
                               ai_mod.OUT_EST[kind])

    def _require_chat(self):
        if not self.chat:
            raise ResearchError(self.ai_status()["message"], "ai_missing")
        return self.chat

    AI_SCOPES = ("open", "borderline", "all")
    # nur neue | auch ohne gültige Antwort | dazu Vorschläge aus Stapeln mit fehlenden Antworten | auch mit Vorschlag
    AI_REDO = ("", "failed", "suspect", "all")

    @staticmethod
    def _ai_kind(a: dict | None, suspect_stamps: set) -> str:
        """new: nie gefragt; failed: ohne gültige Antwort; suspect: Vorschlag aus einem Stapel vor 1.3.4, in dem
        Antworten fehlten – dort konnte das Modell Nummern verwechseln und ein Urteil beim falschen Treffer landen;
        done: mit Vorschlag."""
        if a is None:
            return "new"
        if not a["label"]:
            return "failed"
        return "suspect" if not a.get("checked") and a["at"] in suspect_stamps else "done"

    @staticmethod
    def _suspect_stamps(asked: dict) -> set:
        return {a["at"] for a in asked.values() if not a["label"] and not a.get("checked")}

    @staticmethod
    def _ai_scope(items: list[dict], scope: str) -> list[dict]:
        visible = [it for it in items if not it["hidden_by"]]
        if scope == "borderline":
            visible = [it for it in visible if it["borderline"]]
        if scope in ("open", "borderline"):
            visible = [it for it in visible if status_of(it) == "open"]
        return visible

    def _ai_candidates(self, pid: int, scope: str, redo: str = "", since: str = "", lang: str = "") -> list[dict]:
        """Noch nie gefragt; mit ``redo`` auch vor ``since`` Gefragte. Was im laufenden Durchgang schon gefragt wurde
        (at >= since), kommt nicht noch einmal – so endet jeder Durchgang, auch bei ungültigen Antworten. Reihenfolge:
        Quellen abwechselnd; lang: nur diese Sprache(n)."""
        items, _ = self._pool_items(pid)
        if lang:
            items = [it for it in items if lang_matches(it, lang)]
        asked = self.store.ai_suggestions(pid)
        stamps = self._suspect_stamps(asked)

        def todo(it):
            a = asked.get(it["id"])
            if a is None:
                return True
            if not redo or a["at"] >= since:
                return False
            kind = self._ai_kind(a, stamps)
            return redo == "all" or kind == "failed" or (redo == "suspect" and kind == "suspect")

        # abwechselnd erst unter den Treffern, die wirklich drankommen (ohne ausgeblendete und schon gefragte)
        return balanced([it for it in self._ai_scope(items, scope) if todo(it)])

    def ai_plan(self, pid: int, lang: str = "") -> dict:
        """Je Umfang: noch nicht gefragt (new), ohne gültige Antwort (failed), mit Vorschlag (done). lang: nur diese
        Sprache(n); ``languages``: die Sprachen der offenen Treffer (für die Auswahl)."""
        self.store.project(pid)
        items, _ = self._pool_items(pid)
        langs = languages([it for it in self._ai_scope(items, "open")])
        if lang:
            items = [it for it in items if lang_matches(it, lang)]
        asked = self.store.ai_suggestions(pid)
        stamps = self._suspect_stamps(asked)

        def kind(it):
            return self._ai_kind(asked.get(it["id"]), stamps)

        kinds = ("new", "failed", "suspect", "done")
        scopes = {}
        for scope in self.AI_SCOPES:
            sel = self._ai_scope(items, scope)
            c = Counter(kind(it) for it in sel)
            tok = Counter()
            for it in sel:
                tok[kind(it)] += ai_mod.item_tokens(it)
            scopes[scope] = {**{k: c[k] for k in kinds}, "tokens": {k: tok[k] for k in kinds}}
        p = self.store.project(pid)
        return {"scopes": scopes, "lang": lang, "languages": langs, "batch": ai_mod.BATCH,
                "system_tokens": ai_mod.screening_system_tokens(p),
                "out_per_record": ai_mod.OUT_PER_RECORD, **self.ai_status()}

    def ai_screen(self, pid: int, limit: int = ai_mod.BATCH, scope: str = "open", redo: str = "",
                  since: str | None = None, lang: str = "") -> dict:
        """Ein Stapel KI-Vorschläge. Die Oberfläche ruft wieder (mit dem zurückgegebenen ``since``), bis ``remaining``
        null ist."""
        chat = self._require_chat()
        if scope not in self.AI_SCOPES:
            raise ResearchError(f"Unbekannter Umfang: {scope}")
        if redo not in self.AI_REDO:
            raise ResearchError(f"Unbekannte Wiederholung: {redo}")
        since = since or now()
        p = self.store.project(pid)
        todo = self._ai_candidates(pid, scope, redo, since, lang)
        batch = todo[:max(1, min(limit, 50))]
        if not batch:
            return {"processed": 0, "remaining": 0, "counts": {}, "since": since, **self.ai_status()}
        slots = {int(f["slot"]) for f in p["folder_map"] or []}
        before = self._snapshot()
        system = ai_mod.screening_system(p)
        result = chat.complete_json(system, ai_mod.screening_prompt(batch), ai_mod.SCREENING_SCHEMA)
        rows, unclear = ai_mod.parse_screening(result, batch, slots)
        # Fehlende oder verworfene Antworten (Nummer oder Titel passten nicht) einmal gesondert nachfragen – nicht bei
        # einem ganz leeren Ergebnis, das wäre nur derselbe Fehler zum doppelten Preis
        if unclear and len(unclear) < len(batch):
            again = [it for it in batch if it["id"] in set(unclear)]
            rows2, _ = ai_mod.parse_screening(
                chat.complete_json(system, ai_mod.screening_prompt(again), ai_mod.SCREENING_SCHEMA), again, slots)
            fixed = {r["id"]: r for r in rows2 if r["label"]}
            rows = [fixed.get(r["id"], r) for r in rows]
        spent = self._used_since(before)
        model = self._model()
        self.store.set_ai_suggestions(pid, rows, model)
        counts = dict(Counter(r["label"] or "keine Antwort" for r in rows))
        self.store.log(pid, "ai_screening", model=model, records=len(rows), counts=counts, used=spent)
        remaining = len(self._ai_candidates(pid, scope, redo, since, lang))
        return {"processed": len(rows), "remaining": remaining, "counts": counts, "since": since, "used": spent,
                **self.ai_status()}

    @staticmethod
    def _folder_titles(items: list[dict], limit: int = 60) -> tuple[list[str], list[str]]:
        """Titel für den Ordner-Vorschlag: aufgenommene Arbeiten, den Rest bis ``limit`` als gleichmässig über den Pool
        verteilte Auswahl der noch offenen Treffer."""
        included = [it["title"] for it in items if status_of(it) == "include" and it["title"]][:limit]
        rest = [it["title"] for it in items if status_of(it) == "open" and not it["hidden_by"] and it["title"]]
        n = min(limit - len(included), len(rest))
        return included, [rest[i * len(rest) // n] for i in range(n)] if n else []

    def ai_sources(self, pid: int) -> dict:
        """Vorschlag für Disziplinen und Datenbanken aus dem Projekttext – wird nicht gespeichert."""
        chat = self._require_chat()
        p = self.store.project(pid)
        if not (p.get("question") or p.get("description") or "").strip():
            raise ResearchError("Für einen Vorschlag braucht es eine Fragestellung oder Kurzbeschreibung.")
        before = self._snapshot()
        out = ai_mod.parse_sources(chat.complete_json(ai_mod.sources_system(), ai_mod.sources_prompt(p),
                                                      ai_mod.sources_schema()))
        spent = self._used_since(before)
        self.store.log(pid, "ai_sources", model=self._model(), sources=[s["id"] for s in out["sources"]], used=spent)
        return {**out, "used": spent, **self.ai_status()}

    def ai_blocks(self, pid: int, blocks: list[dict] | None = None, focus: dict | None = None) -> dict:
        """Vorschlag für Konzeptblöcke aus dem Projekttext; ``blocks``: die Blöcke, wie sie gerade in der Oberfläche
        stehen (sonst die gespeicherten). ``focus`` ({name, kind, terms, hint}): nur diesen einen Block neu vorschlagen.
        Wird nicht gespeichert."""
        chat = self._require_chat()
        p = self.store.project(pid)
        if not (p.get("question") or p.get("description") or "").strip():
            raise ResearchError("Für einen Vorschlag braucht es eine Fragestellung oder Kurzbeschreibung.")
        existing = blocks if blocks is not None else self.store.blocks(pid)
        before = self._snapshot()
        prompt = ai_mod.blocks_prompt(p, existing) + (ai_mod.blocks_focus(focus) if focus else "")
        out = ai_mod.parse_blocks(chat.complete_json(ai_mod.blocks_system(catalog.literature_languages(p)), prompt,
                                                     ai_mod.BLOCKS_SCHEMA))
        if focus:  # genau ein Block, unter dem bisherigen Namen
            name = str(focus.get("name") or "").strip()
            same = [b for b in out["blocks"] if b["name"].lower() == name.lower()] or out["blocks"][:1]
            out["blocks"] = [{**b, "name": name or b["name"]} for b in same[:1]]
        spent = self._used_since(before)
        self.store.log(pid, "ai_blocks", model=self._model(), blocks=[b["name"] for b in out["blocks"]], used=spent)
        return {**out, "used": spent, **self.ai_status()}

    def ai_folders(self, pid: int, parent: str = "", lib: str | None = None, backend: str | None = None) -> dict:
        """Vorschlag für 3–6 Untersammlungen unter ``parent`` (Pfad) – nur Vorschlag, angelegt wird nichts."""
        chat = self._require_chat()
        p = self.store.project(pid)
        if not (p.get("question") or p.get("description") or "").strip():
            raise ResearchError("Für einen Vorschlag braucht es eine Fragestellung oder Kurzbeschreibung.")
        parent = export_mod.norm_path(parent)
        children: list[str] = []
        try:
            paths = export_mod.collection_paths(self.zotero_port(backend or p["zotero_backend"]).collections(lib or p["target_library"]))
            children = sorted({path[len(parent) + 1:].split("/")[0] if parent else path.split("/")[0]
                               for path in paths if (path.startswith(parent + "/") if parent else True)})
        except ResearchError:
            pass  # Zotero nicht erreichbar: Vorschlag ohne Kenntnis der vorhandenen Sammlungen
        items, _ = self._pool_items(pid, p)
        before = self._snapshot()
        out = ai_mod.parse_folders(chat.complete_json(ai_mod.folders_system(), ai_mod.folders_prompt(p, parent, children, *self._folder_titles(items)),
                                                      ai_mod.FOLDERS_SCHEMA), children)
        spent = self._used_since(before)
        self.store.log(pid, "ai_folders", model=self._model(), parent=parent, folders=[f["name"] for f in out["folders"]], used=spent)
        return {"parent": parent, "existing": children, **out, "used": spent, **self.ai_status()}

    def ai_report(self, pid: int, language: str = "de") -> dict:
        """Methodenteil und Ablauf der Auswahl als Fliesstext. Die Fakten kommen aus dem Protokoll, das Sprachmodell
        formuliert nur; jede Zahl im Text wird gegen die Fakten geprüft (``warnings``). Der letzte Bericht bleibt beim
        Projekt gespeichert."""
        chat = self._require_chat()
        self.store.project(pid)
        facts = protocol.report_facts(self, pid)
        before = self._snapshot()
        result = chat.complete_json(ai_mod.report_system({"en": "English"}.get(language, "Deutsch")), facts, ai_mod.REPORT_SCHEMA)
        out = ai_mod.parse_report(result, facts)
        spent = self._used_since(before)
        model = self._model()
        stamp = now()
        self.store.log(pid, "ai_report", model=model, language=language, warnings=len(out["warnings"]), used=spent)
        self.update_project(pid, {"settings": {"report_last": {**out, "model": model, "language": language, "at": stamp}}})
        return {**out, "language": language, "at": stamp, "used": spent, **self.ai_status()}

    # ------------------------------------------------------------------------------------------ Volltexte
    def fulltext(self, pid: int, refresh: str = "open") -> dict:
        """Eingeschlossene Treffer mit dem Stand der Volltextprüfung. ``refresh``: in Zotero nachsehen, ob ein Volltext
        liegt – "open": nur wo noch keiner bekannt ist, "all": überall, "": gar nicht. Ist Zotero nicht erreichbar, gilt
        der zuletzt bekannte Stand; die Prüfung geht auch ganz ohne Zotero (Stand von Hand setzen)."""
        p = self.store.project(pid)
        items, _ = self._pool_items(pid, p)
        included = [it for it in items if status_of(it) == "include"]
        error = ""
        if refresh:
            known = self.store.fulltexts(pid)
            todo = [it for it in included if it["zotero_key"] and (refresh == "all" or not (known.get(it["id"]) or {}).get("has_file"))]
            found: dict[int, bool] = {}
            try:
                port = self.zotero_port(p["zotero_backend"])
                for it in todo:
                    found[it["id"]] = bool(port.has_fulltext(it["zotero_lib"] or p["target_library"], it["zotero_key"]))
            except ResearchError as e:
                error = str(e)
            if found:
                self.store.set_fulltext_files(pid, found)
        rows = self.store.fulltexts(pid)
        linked = {x["record_id"] for x in self.store.links(pid)}
        out = []
        for it in included:
            r = rows.get(it["id"]) or {}
            out.append({**{k: it[k] for k in ("id", "title", "authors", "year", "journal", "doi", "zotero_key", "zotero_lib")},
                        "folder": it["decision"].get("folder"), "state": protocol.fulltext_state(r), "reason": r.get("reason", ""),
                        "by": r.get("by", ""), "at": r.get("at", ""), "has_file": bool(r.get("has_file")),
                        "set_aside": bool(r.get("removed_at")), "found_via": r.get("found_via", ""),
                        "found_url": r.get("found_url", ""), "find_note": r.get("find_note", ""),
                        "find_at": r.get("find_at", ""), "publisher": publisher(it.get("doi"))})
        searchable = [x for x in out if x["zotero_key"] and not x["has_file"] and not x["set_aside"]]
        return {"items": out, "counts": dict(Counter(x["state"] for x in out)), "zotero_error": error,
                "find": {"open": sum(1 for x in searchable if not x["find_at"]),
                         "tried": sum(1 for x in searchable if x["find_at"]),
                         "found": dict(Counter(x["found_via"] for x in out if x["found_via"]))},
                "reasons": [x.strip() for x in p["criteria_out"].splitlines() if x.strip()],
                "to_set_aside": sum(1 for x in out if x["state"] == "exclude" and not x["set_aside"] and x["id"] in linked)}

    def set_fulltext(self, pid: int, record_ids: list[int], status: str, reason: str = "", by: str | None = None) -> dict:
        if status not in FULLTEXT_STATUSES:
            raise ResearchError(f"Unbekannter Stand: {status}")
        self.store.set_fulltext(pid, [int(x) for x in record_ids], status, " ".join((reason or "").split()) if status else "",
                                self._by(pid, by) if status else "")
        self.store.log(pid, "fulltext", status=status, reason=reason, records=len(record_ids))
        return self.fulltext(pid, refresh="")

    def fulltext_set_aside(self, pid: int, confirm: bool = False) -> dict:
        """Beim Volltext Ausgeschlossene in Zotero aus den Sammlungen dieser Recherche nehmen und mit einem Schlagwort
        versehen – nur nach ausdrücklicher Bestätigung. Gelöscht wird nichts."""
        if not confirm:
            raise ZoteroWriteRefused("Nach Zotero wird nur nach ausdrücklicher Bestätigung geschrieben.")
        p = self.store.project(pid)
        port, lib = self.zotero_port(p["zotero_backend"]), p["target_library"]
        if not port.can_write(lib):
            raise ZoteroWriteRefused("Kein Schreibzugriff auf die Zielbibliothek (Schlüssel oder Freigabe fehlt).", "zotero_auth")
        by_record: dict[int, dict] = {}
        for x in self.store.links(pid):
            if x["library"] == lib:
                by_record.setdefault(x["record_id"], {"key": x["item_key"], "collections": set()})["collections"].add(x["collection"])
        done, failed = [], []
        for rid, row in self.store.fulltexts(pid).items():
            link = by_record.get(rid)
            if row["status"] != "exclude" or row["removed_at"] or not link:
                continue
            try:
                port.set_aside(lib, link["key"], sorted(link["collections"]), SET_ASIDE_TAG)
                done.append(rid)
            except ResearchError as e:
                failed.append({"id": rid, "error": str(e)})
        self.store.mark_fulltext_removed(pid, done)
        self.store.log(pid, "fulltext_set_aside", library=lib, done=len(done), failed=len(failed))
        return {"done": len(done), "failed": failed, "tag": SET_ASIDE_TAG}

    # ------------------------------------------------------------------------------------------ Volltexte suchen
    def finder(self) -> Finder:
        """Volltextsuche mit den Schlüsseln und der Kontaktadresse der Recherche (auch für Index → Texte ohne PDF)."""
        return self._finder()

    def _finder(self) -> Finder:
        if getattr(self, "_ft_finder", None) is None:
            self._ft_finder = Finder(self.http, self.pdf_text or (lambda data, pages: ""), mailto=self.config.email or None,
                                     openalex_key=self.keys.get(KEY_OPENALEX), s2_key=self.keys.get(KEY_SEMANTICSCHOLAR),
                                     transport=self.download_transport, sleep=self.sleep)
        return self._ft_finder

    def find_fulltexts(self, pid: int, limit: int = 4, zotero: bool = True, add_doi: bool = True,
                       again: bool = False) -> dict:
        """„Volltexte suchen“ für eingeschlossene Treffer mit Zotero-Eintrag ohne Volltext – je Aufruf ein kleiner
        Stapel (die Oberfläche ruft wiederholt auf und zeigt den Fortschritt). Je Treffer: 1. DOI ergänzen (OpenAlex,
        Crossref; auch in Zotero eintragen), 2. Zotero selbst suchen lassen (Hochschulzugang; braucht das Plugin),
        3. freie Fassungen suchen, prüfen und anhängen. again: schon versuchte nochmals."""
        p = self.store.project(pid)
        port = self.zotero_port(p["zotero_backend"])
        if again:  # erster Aufruf von „Nochmals suchen“: bisher erfolglose wieder als offen
            self.store.reset_fulltext_find(pid)
        items, _ = self._pool_items(pid, p)
        rows = self.store.fulltexts(pid)
        todo = []
        for it in items:
            r = rows.get(it["id"]) or {}
            if status_of(it) != "include" or not it["zotero_key"] or r.get("has_file") or r.get("removed_at"):
                continue
            if r.get("find_at"):
                continue
            todo.append(it)
        batch = todo[:max(1, min(int(limit), 10))]
        targets = [Target(it["id"], it["zotero_lib"] or p["target_library"], it["zotero_key"], it.get("title") or "",
                          it.get("year"), it.get("doi") or "", it.get("url") or "") for it in batch]
        results, zotero_state, counts = find_and_attach(port, self._finder(), targets, zotero=zotero, add_doi=add_doi)
        for r in results:
            if r.doi_added:
                rec = self.store.record(pid, r.ref)
                self.store.update_record_data(rec["id"], {**rec["data"], "doi": r.doi_added})
            self.store.set_fulltext_find(pid, r.ref, r.source, r.url, r.note, r.found)
        self.store.log(pid, "fulltext_find", processed=len(batch), zotero=zotero_state or "on", **dict(counts))
        return {"processed": len(batch), "remaining": len(todo) - len(batch), "run": dict(counts),
                "zotero": zotero_state, **self.fulltext(pid, refresh="")}

    def flow(self, pid: int, language: str = "de") -> dict:
        data = protocol.flow(self, pid)
        return {"flow": data, "svg": protocol.flow_svg(data, language)}

    # ------------------------------------------------------------------------------------------ Zotero-Sammlungen
    def zotero_tree(self, backend: str, lib: str) -> dict:
        """Sammlungen einer Bibliothek als Baum (wie in Zotero sortiert), je mit Pfad für die Ordner-Zuordnung."""
        cols = self.zotero_port(backend).collections(lib)
        by_parent: dict[str | None, list[dict]] = {}
        for c in cols:
            by_parent.setdefault(c.get("parent") or None, []).append(c)
        keys = {c["key"] for c in cols}

        def build(parent_key, prefix, depth=0):
            kids = sorted(by_parent.get(parent_key, []), key=lambda c: c["name"].casefold())
            return [{"key": c["key"], "name": c["name"], "path": f"{prefix}{c['name']}",
                     "children": build(c["key"], f"{prefix}{c['name']}/", depth + 1) if depth < 20 else []} for c in kids]

        roots = build(None, "") + [n for c in cols if c.get("parent") and c["parent"] not in keys  # verwaiste: oben zeigen
                                   for n in [{"key": c["key"], "name": c["name"], "path": c["name"], "children": []}]]
        return {"lib": lib, "collections": roots}

    def create_collections(self, pid: int, paths: list[str], confirm: bool = False) -> dict:
        """Sammlungen in der Zielbibliothek anlegen (nur nach ausdrücklicher Bestätigung); vorhandene bleiben."""
        if not confirm:
            raise ZoteroWriteRefused("Nach Zotero wird nur nach ausdrücklicher Bestätigung geschrieben.")
        p = self.store.project(pid)
        port, lib = self.zotero_port(p["zotero_backend"]), p["target_library"]
        if not port.can_write(lib):
            raise ZoteroWriteRefused("Kein Schreibzugriff auf die Zielbibliothek (Schlüssel oder Freigabe fehlt).")
        known = export_mod.collection_paths(port.collections(lib))
        before = set(known)
        for path in dict.fromkeys(export_mod.norm_path(x) for x in paths or []):
            if path:
                export_mod.ensure_path(port, lib, path, known)
        created = sorted(set(known) - before)
        self.store.log(pid, "zotero_collections", library=lib, created=created)
        return {"created": created, "library": lib}

    # ------------------------------------------------------------------------------------------ Übergabe
    def export_plan(self, pid: int, backend: str | None = None) -> dict:
        p = self.store.project(pid)
        port = self.zotero_port(backend or p["zotero_backend"])
        out = export_mod.plan(self.store, pid, port)
        out["can_write"] = port.can_write(p["target_library"])
        return out

    def export(self, pid: int, backend: str | None = None, confirm: bool = False, crossref: bool = True) -> dict:
        p = self.store.project(pid)
        port = self.zotero_port(backend or p["zotero_backend"])
        return export_mod.execute(self.store, pid, port, confirm=confirm,
                                  crossref=self.crossref() if crossref else None,
                                  finder=self._finder() if crossref else None)

    def protocol(self, pid: int, kind: str = "md") -> tuple[str, str, str]:
        """(Inhalt, Dateiname, MIME-Typ)"""
        p = self.store.project(pid)
        slug = "".join(ch if ch.isalnum() else "_" for ch in p["title"]).strip("_")[:50] or f"projekt_{pid}"
        if kind == "md":
            return protocol.markdown(self, pid), f"Suchprotokoll_{slug}.md", "text/markdown"
        if kind == "runs":
            return protocol.runs_csv(self.store, pid), f"Suchen_{slug}.csv", "text/csv"
        if kind == "records":
            return protocol.records_csv(self, pid), f"Treffer_{slug}.csv", "text/csv"
        raise NotFound(f"Unbekanntes Protokoll: {kind}")


def clean_folder_map(folders: list[dict]) -> list[dict]:
    out = []
    for f in folders or []:
        try:
            slot = int(f.get("slot"))
        except (TypeError, ValueError):
            continue
        if slot not in FOLDER_SLOTS or not (f.get("path") or f.get("label")):
            continue
        out.append({"slot": slot, "label": (f.get("label") or "").strip(), "path": export_mod.norm_path(f.get("path", ""))})
    return sorted(out, key=lambda f: f["slot"])
