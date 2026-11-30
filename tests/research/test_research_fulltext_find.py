"""Volltexte suchen: DOI ergänzen, Zotero suchen lassen (Plugin), freie Fassungen prüfen und anhängen – ohne Netz."""

from __future__ import annotations

import json

import httpx
import pytest
from research_fakes import FakeZoteroPort, MemoryKeyStore

from zotivity.research.fulltext_find import Finder, clean_doi, filename, publisher
from zotivity.research.http import Http
from zotivity.research.ports import doi_patch
from zotivity.research.service import ResearchConfig, ResearchService

T1 = "Generative AI in higher education assessment"
T2 = "Students using chatbots for academic writing"
T3 = "Lecturers attitudes towards artificial intelligence tools"


def fake_pdf(text: str) -> bytes:
    return b"%PDF-1.7\n" + text.encode("utf-8") + b"\n" + b" " * 16_000 + b"%%EOF"


class FulltextPort(FakeZoteroPort):
    """Zotero-Attrappe mit Volltext-Funktionen; ``zotero_finds``: Schlüssel, für die Zotero selbst etwas findet."""

    backend = "local"

    def __init__(self, *a, plugin=True, **kw):
        super().__init__(*a, **kw)
        self.files: dict[str, list] = {}
        self.zotero_finds: set[str] = set()
        self.plugin = plugin
        self.asked_zotero: list[str] = []

    def has_fulltext(self, lib, key):
        return bool(self.files.get(key))

    def item_data(self, lib, key):
        return self.items[key]["data"]

    def set_doi(self, lib, key, doi):
        patch = doi_patch(self.items[key]["data"], doi)
        if patch:
            self.items[key]["data"].update(patch)
        return bool(patch)

    def attach_file(self, lib, parent, name, data, url=""):
        self.files.setdefault(parent, []).append((name, url, len(data)))
        return f"ATT{len(self.files)}"

    def find_fulltext(self, lib, keys):
        if not self.plugin:
            return None
        self.asked_zotero += keys
        out = {}
        for k in keys:
            found = k in self.zotero_finds
            if found:
                self.files.setdefault(k, []).append(("Zotero.pdf", "", 1))
            out[k] = {"found": found}
        return out


class Net:
    """Dienste und PDF-Server als MockTransport."""

    def __init__(self):
        self.works: dict[str, dict] = {}       # DOI → OpenAlex-Werk
        self.search: dict[str, dict] = {}      # Titel → OpenAlex-Werk (Suche nach Titel)
        self.pdfs: dict[str, httpx.Response] = {}
        self.calls: list[str] = []

    def api(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(str(request.url))
        host, path = request.url.host, request.url.path
        if host == "api.openalex.org" and path.startswith("/works/doi:"):
            w = self.works.get(path[len("/works/doi:"):].lower())
            return httpx.Response(200, json=w) if w else httpx.Response(404)
        if host == "api.openalex.org" and path == "/works":
            q = request.url.params.get("search", "")
            return httpx.Response(200, json={"results": [w for t, w in self.search.items() if t.lower() in q.lower()]})
        if host == "api.crossref.org":
            return httpx.Response(200, json={"message": {"items": []}})
        return httpx.Response(404)  # Semantic Scholar, Europe PMC, ERIC: nichts

    def download(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(str(request.url))
        return self.pdfs.get(str(request.url), httpx.Response(404))


def work(title, doi, pdf_url=None, year=2024):
    loc = {"is_oa": True, "pdf_url": pdf_url} if pdf_url else None
    return {"title": title, "doi": f"https://doi.org/{doi}", "publication_year": year,
            "best_oa_location": loc, "locations": [loc] if loc else []}


@pytest.fixture
def setup(store):
    port = FulltextPort()
    net = Net()
    svc = ResearchService(store, MemoryKeyStore(), {"local": port, "web": port},
                          config=ResearchConfig(default_backend="local"), sleep=lambda s: None,
                          pdf_text=lambda data, pages: data.decode("utf-8", "ignore"))
    svc._ft_finder = Finder(Http(transport=httpx.MockTransport(net.api), sleep=lambda s: None),
                            lambda data, pages: data.decode("utf-8", "ignore"),
                            transport=httpx.MockTransport(net.download), sleep=lambda s: None)
    pid = svc.create_project({"title": "KI und tertiäre Bildung", "target_library": "groups/1",
                              "folder_map": [{"slot": 1, "label": "Kurz", "path": "Kurz"}]})["id"]
    svc.store.update_project(pid, {"zotero_backend": "local"}) if hasattr(svc.store, "update_project") else None
    run = svc.store.add_run(pid, kind="import", source="ris")
    svc.store.add_records(pid, run, [{"title": T1, "year": 2024, "doi": "10.1007/s41239-024-1"},
                                     {"title": T2, "year": 2023},
                                     {"title": T3, "year": 2022, "doi": "10.1108/ET-01-2022-1"}])
    ids = {r["title"]: r["id"] for r in svc.store.records(pid)}
    svc.decide_bulk(pid, [{"record_id": rid, "status": "include", "folder": 1} for rid in ids.values()])
    res = svc.export(pid, backend="local", confirm=True, crossref=False)
    assert res["created"] == 3
    keys = {svc.store.record(pid, rid)["data"]["title"]: link["item_key"]
            for link in svc.store.links(pid) for rid in [link["record_id"]]}
    return svc, port, net, pid, ids, keys


def test_helpers():
    assert clean_doi(" https://doi.org/10.1/AbC ") == "10.1/AbC" and clean_doi("doi: 10.2/x") == "10.2/x"
    assert publisher("10.1108/ET-1") == "Emerald" and publisher("10.1186/s41239-023-1") == "Springer (IJETHE)"
    assert publisher("10.9999/x") == "10.9999" and publisher(None) == ""
    assert doi_patch({"itemType": "journalArticle", "DOI": ""}, "10.1/x") == {"DOI": "10.1/x"}
    assert doi_patch({"itemType": "bookSection", "extra": "Seiten: 3"}, "10.1/x") == {"extra": "Seiten: 3\nDOI: 10.1/x"}
    assert doi_patch({"itemType": "journalArticle", "DOI": "10.1/y"}, "10.1/x") is None
    assert doi_patch({"itemType": "bookSection", "extra": "DOI: 10.1/y"}, "10.1/x") is None
    name = filename({"creators": [{"lastName": "Muster"}, {"lastName": "Probst"}], "date": "2024-05", "title": "KI: ja/nein?"})
    assert name == "Muster et al. - 2024 - KI ja nein.pdf"


def test_find_fulltexts_in_three_steps(setup):
    svc, port, net, pid, ids, keys = setup
    # T1: Zotero findet die Verlagsfassung selbst (Hochschulzugang)
    port.zotero_finds.add(keys[T1])
    # T2: ohne DOI – OpenAlex kennt den Titel, dazu eine freie Fassung im Repositorium
    net.search[T2] = work(T2, "10.1080/abc", "https://repo.example.org/t2.pdf", 2023)
    net.works["10.1080/abc"] = net.search[T2]
    net.pdfs["https://repo.example.org/t2.pdf"] = httpx.Response(200, content=fake_pdf(f"Preprint. {T2}. Introduction"))
    # T3: freie Fassung beim Verlag blockiert (Bot-Schutz), eine zweite ist ein anderer Text
    net.works["10.1108/et-01-2022-1"] = {**work(T3, "10.1108/ET-01-2022-1", "https://emerald.example/t3.pdf", 2022),
                                         "locations": [{"is_oa": True, "pdf_url": "https://emerald.example/t3.pdf"},
                                                       {"is_oa": True, "pdf_url": "https://repo.example.org/other.pdf"}]}
    net.pdfs["https://emerald.example/t3.pdf"] = httpx.Response(403)
    net.pdfs["https://repo.example.org/other.pdf"] = httpx.Response(200, content=fake_pdf("Something entirely different about cats"))

    res = svc.find_fulltexts(pid, limit=10)
    assert res["processed"] == 3 and res["remaining"] == 0 and res["zotero"] == ""
    assert res["run"] == {"DOI ergänzt": 1, "Zotero": 1, "OpenAlex": 1, "nicht gefunden": 1}
    by_title = {x["title"]: x for x in res["items"]}
    assert by_title[T1]["found_via"] == "Zotero" and by_title[T1]["has_file"]
    assert by_title[T2]["found_via"] == "OpenAlex" and by_title[T2]["found_url"] == "https://repo.example.org/t2.pdf"
    assert by_title[T2]["find_note"] == "DOI über OpenAlex ergänzt"
    assert port.items[keys[T2]]["data"]["DOI"] == "10.1080/abc"  # in Zotero eingetragen
    assert svc.store.record(pid, ids[T2])["data"]["doi"] == "10.1080/abc"
    name, url, size = port.files[keys[T2]][0]
    assert name.endswith(".pdf") and T2.split()[0] in name and url == "https://repo.example.org/t2.pdf" and size > 15_000
    t3 = by_title[T3]
    assert t3["found_via"] == "" and not t3["has_file"] and t3["publisher"] == "Emerald"
    assert "HTTP 403" in t3["find_note"] and "anderer Text" in t3["find_note"] and "Zotero: nichts gefunden" in t3["find_note"]
    assert res["find"] == {"open": 0, "tried": 1, "found": {"Zotero": 1, "OpenAlex": 1}}
    # Nochmals: nichts mehr offen; mit again die versuchten erneut
    assert svc.find_fulltexts(pid)["processed"] == 0
    assert svc.find_fulltexts(pid, again=True)["processed"] == 1


def test_batches_and_missing_plugin(setup):
    svc, port, net, pid, ids, keys = setup
    port.plugin = False
    first = svc.find_fulltexts(pid, limit=2, add_doi=False)
    assert first["processed"] == 2 and first["remaining"] == 1 and first["zotero"] == "plugin"
    assert not any("Zotero: nichts gefunden" in x["find_note"] for x in first["items"])
    second = svc.find_fulltexts(pid, limit=2, add_doi=False, zotero=False)
    assert second["processed"] == 1 and second["remaining"] == 0 and second["zotero"] == "off"
    assert port.asked_zotero == []
    log = [json.loads(r["detail"]) for r in svc.store.q("SELECT detail FROM log WHERE kind='fulltext_find'")]
    assert [x["processed"] for x in log] == [2, 1]


def test_wrong_pdf_is_not_attached(setup):
    svc, port, net, pid, ids, keys = setup
    net.works["10.1007/s41239-024-1"] = work(T1, "10.1007/s41239-024-1", "https://x.example/landing")
    net.pdfs["https://x.example/landing"] = httpx.Response(200, content=b"<html>Please log in</html>" * 1000)
    res = svc.find_fulltexts(pid, limit=1, zotero=False)
    item = next(x for x in res["items"] if x["title"] == T1)
    assert not port.files.get(keys[T1]) and "keine PDF" in item["find_note"]
