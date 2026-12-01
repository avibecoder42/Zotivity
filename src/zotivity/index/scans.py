"""Vor dem Indexieren: Sind unter den offenen Texten Scans ohne Textebene?

Ist die Texterkennung aus, liest ein Lauf Scans nur als „ohne Text“. Vor einem Lauf von Hand prüft Zotivity deshalb die
offenen PDFs im Bereich kurz (``extract.pdf.scan_probe``: eine Stichprobe von Seiten, ohne Texterkennung) und fragt, ob
die Texterkennung eingeschaltet werden soll – mit der Zahl der Seiten und der ungefähren Dauer. Das Ergebnis je Datei
bleibt gespeichert (Tabelle ``scan_probes``, gilt für dieselbe Fassung laut Zotero); geprüft wird höchstens ``budget``
Sekunden lang, der Rest zählt als „nicht vorgeprüft“. Läufe im Hintergrund fragen nie – dort sagt es die Meldung danach.
"""

from __future__ import annotations

import math
import time
from pathlib import Path

from zotivity.extract.pdf import scan_probe
from zotivity.extract.worker import ExtractionWorker
from zotivity.index.store import strip_bidi

OCR_SECONDS_PER_PAGE = 2.0  # gemessen mit dem mitgelieferten Tesseract (dichte Seite, Ryzen 7 5800U)
PROBE_TIMEOUT = 30.0


def check(engine, indexer, corpus_id: int | None = None, budget: float = 15.0, isolate: bool | None = None,
          clock=time.monotonic) -> dict:
    """Offene PDFs im Bereich (ein Korpus oder alle) auf Scans prüfen. isolate: im eigenen Leseprozess (Standard wie
    beim Einlesen, „Texte in einem eigenen Prozess lesen“) – eine defekte Datei trifft dann nur diesen Prozess."""
    icfg = engine.settings.indexing
    scope = indexer.scope(corpus_id=corpus_id)
    pending = [a for a in engine.store.pending_attachments(scope, ["application/pdf"]) if a.get("path")]
    known = engine.store.scan_probes()
    results: dict[tuple[str, str], dict] = {}
    todo = []
    for a in pending:
        k = known.get((a["lib"], a["key"]))
        if k and k["md5"] == (a.get("md5") or ""):
            results[(a["lib"], a["key"])] = {"pages": k["pages"], "scan": bool(k["scan"])}
        else:
            todo.append(a)
    isolate = icfg.isolate_extraction if isolate is None else isolate
    start, fresh, unchecked = clock(), [], 0
    worker: ExtractionWorker | None = None
    try:
        for i, a in enumerate(todo):
            if clock() - start > budget:
                unchecked = len(todo) - i
                break
            path = Path(a["path"])
            if not path.is_file():
                continue
            try:
                if isolate:
                    worker = worker or ExtractionWorker("zotivity.extract.pdf:scan_probe")
                    r = worker.call(path, icfg.min_chars_per_page, timeout=PROBE_TIMEOUT)
                else:
                    r = scan_probe(path, icfg.min_chars_per_page)
            except Exception:  # noqa: BLE001 - defekte Datei: zeigt der Lauf als Fehler; nicht merken, nächstes Mal erneut
                continue
            results[(a["lib"], a["key"])] = r
            fresh.append((a["lib"], a["key"], a.get("md5") or "", r["pages"], r["scan"]))
    finally:
        if worker is not None:
            worker.stop()
    if fresh:
        engine.store.set_scan_probes(fresh)
    scans = [a for a in pending if (results.get((a["lib"], a["key"])) or {}).get("scan")]
    items = engine.store.items((a["lib"], a["parent"]) for a in scans)
    out = []
    for a in scans:
        it = items.get((a["lib"], a["parent"])) or {}
        out.append({"lib": a["lib"], "att_key": a["key"], "item_key": a["parent"],
                    "title": it.get("title") or a.get("title") or a["key"],
                    "creators": strip_bidi(it.get("creator_summary") or ""), "year": it.get("year"),
                    "pages": results[(a["lib"], a["key"])]["pages"]})
    out.sort(key=lambda e: (e["creators"].casefold(), e["year"] or 0, e["title"].casefold()))
    pages = sum(e["pages"] for e in out)
    return {"ocr": icfg.ocr, "pending": len(pending), "checked": len(results), "unchecked": unchecked,
            "scans": out, "pages": pages, "minutes": math.ceil(pages * OCR_SECONDS_PER_PAGE / 60) if pages else 0}
