"""Vor dem Indexieren auf Scans prüfen: Stichprobe je PDF, Ergebnis gespeichert, Zeitlimit, Schnittstelle."""

from __future__ import annotations

from fastapi.testclient import TestClient
from fakes import make_pdf
from test_indexing_search import TEEN

from zotivity.extract.pdf import scan_probe
from zotivity.index import scans
from zotivity.index.indexer import Indexer
from zotivity.server.app import create_app

STAMP = "Kopie von subito e.V., geliefert für Hochschule für Soziale Arbeit FHNW (SLI-Nr. 4711)"


def test_probe_uses_the_same_rule_as_reading(tmp_path):
    text = make_pdf(tmp_path / "text.pdf", [TEEN * 4] * 12, header=STAMP)
    assert scan_probe(text) == {"pages": 12, "scan": False}
    # Scan mit einer Stempelzeile je Seite: die Zeile wiederholt sich und zählt nicht als Text
    stamped = make_pdf(tmp_path / "stamped.pdf", [STAMP] * 20, first_page=None)
    assert scan_probe(stamped) == {"pages": 20, "scan": True}
    blank = make_pdf(tmp_path / "blank.pdf", [""] * 2, first_page=None)
    assert scan_probe(blank) == {"pages": 2, "scan": True}


def library(zengine, fake_zotero):
    fake_zotero.add_item("ITEMTEXT", "Gedruckter Aufsatz", "Muster", "2022")
    fake_zotero.add_pdf("ATTTEXT1", "ITEMTEXT", [TEEN * 4] * 5)
    fake_zotero.add_item("ITEMSCAN", "Eingescanntes Buchkapitel", "Probst", "1998")
    fake_zotero.add_pdf("ATTSCAN1", "ITEMSCAN", [STAMP] * 30, first_page=None)
    fake_zotero.add_item("ITEMSCN2", "Zweiter Scan", "Zeller", "2001")
    fake_zotero.add_pdf("ATTSCAN2", "ITEMSCN2", [""] * 6, first_page=None)
    Indexer(zengine).sync_metadata(libraries=["users/0"])


def test_check_lists_scans_with_pages_and_minutes(zengine, fake_zotero, monkeypatch):
    library(zengine, fake_zotero)
    r = scans.check(zengine, Indexer(zengine), isolate=False)
    assert r["pending"] == 3 and r["checked"] == 3 and r["unchecked"] == 0 and r["ocr"] is False
    assert [e["item_key"] for e in r["scans"]] == ["ITEMSCAN", "ITEMSCN2"]
    assert r["pages"] == 36 and r["minutes"] == 2  # 36 Seiten × 2 s
    assert r["scans"][0]["title"] == "Eingescanntes Buchkapitel" and r["scans"][0]["pages"] == 30

    # Zweiter Aufruf: aus dem Speicher, ohne die Dateien nochmals zu öffnen
    def no_probe(*a, **kw):
        raise AssertionError("schon geprüft")

    monkeypatch.setattr(scans, "scan_probe", no_probe)
    assert [e["item_key"] for e in scans.check(zengine, Indexer(zengine), isolate=False)["scans"]] == ["ITEMSCAN", "ITEMSCN2"]


def test_check_stops_after_the_time_budget(zengine, fake_zotero):
    library(zengine, fake_zotero)
    ticks = iter(range(100))
    r = scans.check(zengine, Indexer(zengine), budget=2.5, isolate=False, clock=lambda: next(ticks))  # je Datei ein Takt
    assert r["checked"] == 2 and r["unchecked"] == 1


def test_failed_probe_is_not_remembered(zengine, fake_zotero, monkeypatch):
    """Scheitert die Prüfung einer Datei (z. B. Leseprozess abgestürzt), gilt sie nicht dauerhaft als „kein Scan“."""
    library(zengine, fake_zotero)
    real = scans.scan_probe

    def broken(path, *a):
        if "ATTSCAN1" in str(path):
            raise RuntimeError("Lese-Prozess abgestürzt")
        return real(path, *a)

    monkeypatch.setattr(scans, "scan_probe", broken)
    r = scans.check(zengine, Indexer(zengine), isolate=False)
    assert [e["item_key"] for e in r["scans"]] == ["ITEMSCN2"] and r["checked"] == 2
    monkeypatch.setattr(scans, "scan_probe", real)
    assert [e["item_key"] for e in scans.check(zengine, Indexer(zengine), isolate=False)["scans"]] == ["ITEMSCAN", "ITEMSCN2"]


def test_check_in_own_process(zengine, fake_zotero):
    """Wie beim Einlesen im eigenen Leseprozess: eine defekte Datei träfe nur ihn."""
    library(zengine, fake_zotero)
    r = scans.check(zengine, Indexer(zengine), isolate=True)
    assert [e["item_key"] for e in r["scans"]] == ["ITEMSCAN", "ITEMSCN2"]


def test_endpoint_asks_only_without_ocr(zengine, fake_zotero):
    library(zengine, fake_zotero)
    zengine.settings_store.update({"indexing": {"isolate_extraction": False}})
    client = TestClient(create_app(zengine))
    r = client.get("/api/index/scan-check").json()
    assert len(r["scans"]) == 2 and r["minutes"] == 2
    zengine.settings_store.update({"indexing": {"ocr": True}})
    assert client.get("/api/index/scan-check").json() == {"ocr": True, "pending": 0, "checked": 0, "unchecked": 0,
                                                          "scans": [], "pages": 0, "minutes": 0}
