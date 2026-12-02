"""Index → Texte im Korpus → „Ohne PDF“: Einträge ohne lesbare Datei finden und Volltexte suchen (ohne Netz)."""

from __future__ import annotations

from fastapi.testclient import TestClient
from test_indexing_search import run_index

from zotivity.index import fulltexts
from zotivity.index.indexer import Indexer
from zotivity.jobs import Job
from zotivity.research.fulltext_find import Outcome
from zotivity.server.app import create_app

PARA = "Die Fachpersonen dokumentieren ihre Arbeit in einem elektronischen System. "


def library(zengine, fake_zotero):
    fake_zotero.add_collection("COLA0001", "Korpus")
    fake_zotero.add_item("ITEMPDF1", "Studie mit PDF", "Muster", "2022", collections=["COLA0001"])
    fake_zotero.add_pdf("ATTPDF01", "ITEMPDF1", [PARA * 20])
    fake_zotero.add_item("ITEMZOT1", "Verlagsfassung ueber die Hochschule", "Zeller", "2021", collections=["COLA0001"])
    fake_zotero.add_item("ITEMFREE", "Freie Fassung im Repositorium", "Frei", "2020", collections=["COLA0001"])
    fake_zotero.add_item("ITEMNONE", "Nirgends frei erhaeltlich", "Niemand", "2019", collections=["COLA0001"])
    fake_zotero.add_link("ATTLINK1", "ITEMNONE")  # nur ein Link: keine lesbare Datei
    fake_zotero.add_item("ITEMOUT1", "Ausserhalb des Korpus", "Anders", "2018")
    return zengine.store.create_corpus("Korpus", ["users/0:COLA0001"])


class Port:
    """ZoteroPort für die Attrappe: Zotero findet ITEMZOT1 selbst; angehängte PDFs landen wirklich in der Attrappe,
    damit der Abgleich am Ende sie in den Index holt."""

    backend = "local"

    def __init__(self, fake, plugin=True):
        self.fake = fake
        self.plugin = plugin
        self.dois: dict[str, str] = {}
        self.attached: list[tuple[str, str]] = []

    def has_fulltext(self, lib, key):
        return any(i["data"].get("parentItem") == key and i["data"].get("contentType") == "application/pdf"
                   for i in self.fake.items.values())

    def item_data(self, lib, key):
        return self.fake.items[key]["data"]

    def set_doi(self, lib, key, doi):
        self.dois[key] = doi
        self.fake.items[key]["data"]["DOI"] = doi
        return True

    def find_fulltext(self, lib, keys):
        if not self.plugin:
            return None
        out = {}
        for k in keys:
            out[k] = {"found": k == "ITEMZOT1"}
            if out[k]["found"]:
                self.fake.add_pdf(f"Z{k[:7]}", k, [PARA * 20])
        return out

    def attach_file(self, lib, parent, name, data, url=""):
        self.attached.append((parent, url))
        self.fake.add_pdf(f"F{parent[:7]}", parent, [PARA * 20])
        return f"F{parent[:7]}"


class Finder:
    """Freie Fassungen: nur für ITEMFREE (per Titel); DOI ergänzen für alle ohne DOI."""

    def __init__(self):
        self.asked: list[str] = []

    def find_doi(self, title, year):
        return (f"10.1234/{title.split()[0].lower()}", "OpenAlex")

    def free_pdf(self, title, doi, eric=None, year=None):
        self.asked.append(title)
        if title.startswith("Freie Fassung"):
            return Outcome(source="OpenAlex", url="https://repo.example/frei.pdf", data=b"%PDF-1.7 ...")
        return Outcome(notes=["keine freie Fassung bekannt"])


def keys(entries):
    return sorted(e["item_key"] for e in entries)


def test_missing_lists_items_without_readable_file(zengine, fake_zotero):
    cid = library(zengine, fake_zotero)
    run_index(zengine, corpus_id=cid)
    missing = fulltexts.missing(zengine, Indexer(zengine), cid)
    # Mit PDF zählt nicht, ein reiner Link schon; Einträge ausserhalb des Korpus nicht
    assert keys(missing) == ["ITEMFREE", "ITEMNONE", "ITEMZOT1"]
    assert all(e["find"] is None for e in missing)


def test_find_attaches_and_remembers(zengine, fake_zotero):
    cid = library(zengine, fake_zotero)
    run_index(zengine, corpus_id=cid)
    indexer, port, finder = Indexer(zengine), Port(fake_zotero), Finder()
    job = Job("fulltext", "Volltexte suchen")
    result = fulltexts.find(zengine, indexer, port, finder, job, cid)

    assert result["processed"] == 3 and result["found"] == 2 and result["not_found"] == 1
    assert result["counts"]["Zotero"] == 1 and result["counts"]["OpenAlex"] == 1
    assert result["counts"]["DOI ergänzt"] == 3  # alle drei hatten keine DOI
    assert port.attached == [("ITEMFREE", "https://repo.example/frei.pdf")]
    assert "ITEMZOT1" not in finder.asked  # was Zotero findet, wird nicht mehr frei gesucht
    assert job.message == "2 gefunden, 1 nicht gefunden, 3 DOI ergänzt"

    # Der Abgleich am Ende hat die neuen Anhänge geholt: nur der Eintrag ohne Fund bleibt, mit Grund
    missing = fulltexts.missing(zengine, indexer, cid)
    assert keys(missing) == ["ITEMNONE"]
    note = missing[0]["find"]["note"]
    assert not missing[0]["find"]["found"] and "Zotero: nichts gefunden" in note and "keine freie Fassung" in note
    # … und die gefundenen PDFs werden beim nächsten Lauf gelesen
    assert zengine.store.attachment("users/0", "FITEMFRE")["status"] == "pending"
    assert zengine.store.attachment("users/0", "ZITEMZOT")["status"] == "pending"

    # Ein zweiter Lauf sucht nichts mehr; „Nochmals suchen“ nur die erfolglosen
    finder.asked.clear()
    assert fulltexts.find(zengine, indexer, port, finder, Job("fulltext", "x"), cid)["processed"] == 0
    again = fulltexts.find(zengine, indexer, port, finder, Job("fulltext", "x"), cid, again=True)
    assert again["processed"] == 1 and finder.asked == ["Nirgends frei erhaeltlich"]


def test_without_plugin_only_open_versions(zengine, fake_zotero):
    cid = library(zengine, fake_zotero)
    run_index(zengine, corpus_id=cid)
    job = Job("fulltext", "Volltexte suchen")
    result = fulltexts.find(zengine, Indexer(zengine), Port(fake_zotero, plugin=False), Finder(), job, cid)
    assert result["zotero"] == "plugin" and result["found"] == 1
    assert job.message.endswith("– Zotero hat nicht selbst gesucht: Das Zotivity-Plugin fehlt in Zotero oder ist zu alt")


def test_deleted_item_does_not_stop_the_search(zengine, fake_zotero):
    """Mit dem echten Zotero-Client: Ein inzwischen in Zotero gelöschter Eintrag wird vermerkt, die übrigen laufen
    weiter; Zotero sucht über das Plugin selbst, die DOI landet in Zotero."""
    from zotivity.research_adapters import ZoteroClientPort

    cid = library(zengine, fake_zotero)
    run_index(zengine, corpus_id=cid)
    assert zengine.zotero().authorize()  # Schreibfreigabe (DOI eintragen)
    del fake_zotero.items["ITEMNONE"], fake_zotero.items["ATTLINK1"]
    fake_zotero.findable = {"ITEMZOT1"}
    port = ZoteroClientPort(lambda: zengine.zotero())
    job = Job("fulltext", "Volltexte suchen")
    result = fulltexts.find(zengine, Indexer(zengine), port, Finder(), job, cid)
    assert result["processed"] == 3 and result["zotero"] == "" and result["counts"]["Zotero"] == 1
    finds = zengine.store.fulltext_finds()
    assert finds[("users/0", "ITEMNONE")]["note"] == "Eintrag in Zotero nicht mehr vorhanden"
    assert finds[("users/0", "ITEMZOT1")] and finds[("users/0", "ITEMZOT1")]["found"]
    assert finds[("users/0", "ITEMZOT1")]["note"] == "DOI über OpenAlex ergänzt"
    assert fake_zotero.items["ITEMZOT1"]["data"]["DOI"] == "10.1234/verlagsfassung"
    # Die von Zotero gefundene PDF ist nach dem Abgleich im Index (offen)
    assert zengine.store.attachment("users/0", "ZITEMZOT")["status"] == "pending"
    # Lehnt Zotero das Hochladen ab, steht das beim Eintrag (die Attrappe kennt den Upload nicht); der schon angelegte
    # Anhang ohne Datei liegt im Papierkorb, der Eintrag bleibt „ohne PDF“
    assert "Anhängen fehlgeschlagen" in finds[("users/0", "ITEMFREE")]["note"]
    orphans = [i for i in fake_zotero.items.values() if i["data"].get("parentItem") == "ITEMFREE"]
    assert orphans and all(i["data"].get("deleted") for i in orphans)
    assert "ITEMFREE" in keys(fulltexts.missing(zengine, Indexer(zengine), cid))


def test_documents_endpoint_and_write_access(zengine, fake_zotero):
    cid = library(zengine, fake_zotero)
    run_index(zengine, corpus_id=cid)
    client = TestClient(create_app(zengine))
    docs = client.get(f"/api/corpora/{cid}/documents").json()
    assert keys(docs["no_file"]) == ["ITEMFREE", "ITEMNONE", "ITEMZOT1"]
    assert docs["no_file"][0]["select"].startswith("zotero://select/") and docs["no_file"][0]["find"] is None
    # Ohne Schreibfreigabe in Zotero: klare Antwort, damit die Oberfläche die Freigabe anfragen kann
    r = client.post(f"/api/corpora/{cid}/fulltexts", json={}, headers={"X-Zotivity": "1"})
    assert r.status_code == 409 and r.json()["kind"] == "zotero_auth"
