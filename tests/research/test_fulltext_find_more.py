"""Volltexte suchen, Lehren aus der Handsuche für eine echte Recherche (Liste Punkt 7): andere Fassungen über den Titel,
Übersichtsseiten von Repositorien (citation_pdf_url, DSpace 7), DataCite, grosse Dateien, gezippte PDFs, Semantic
Scholar mit Bot-Sperre und die Seite zum Selbstholen – ohne Netz."""

from __future__ import annotations

import io
import zipfile

import httpx

from zotivity.research.fulltext_find import LARGE_PDF, Finder
from zotivity.research.http import Http

TITLE = "Fear of crime in time and place developing and testing a model"


def pdf(text: str = TITLE) -> bytes:
    return b"%PDF-1.7\n" + text.encode() + b"\n" + b" " * 16_000 + b"%%EOF"


class Router:
    """Antworten je Adresse (ohne Abfrageteil); zeichnet alle Abrufe auf."""

    def __init__(self, routes: dict):
        self.routes = routes
        self.calls: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        self.calls.append(url)
        base = url.split("?")[0]
        r = self.routes.get(url, self.routes.get(base))
        return r(request) if callable(r) else r if r is not None else httpx.Response(404)


def finder(routes: dict) -> tuple[Finder, Router]:
    router = Router(routes)
    f = Finder(Http(transport=httpx.MockTransport(router), sleep=lambda s: None), lambda data, pages: data.decode("utf-8", "ignore"),
               transport=httpx.MockTransport(router), sleep=lambda s: None)
    return f, router


def oa_search(*works):
    return httpx.Response(200, json={"results": list(works)})


def test_other_version_found_by_title_via_repository_page():
    thesis = {"id": "W2", "title": TITLE, "publication_year": 2018, "doi": None,
              "best_oa_location": {"is_oa": True, "landing_page_url": "https://research.example.edu/handle/10072/1"},
              "locations": []}
    page = ('<html><head><meta name="citation_title" content="x">'
            '<meta content="/bitstreams/abc/download" name="citation_pdf_url"></head></html>')
    f, net = finder({
        "https://api.openalex.org/works/doi:10.1/journal": httpx.Response(200, json={"id": "W1", "title": TITLE, "publication_year": 2018}),
        "https://api.openalex.org/works": oa_search(thesis),
        "https://research.example.edu/handle/10072/1": httpx.Response(200, text=page),
        "https://research.example.edu/bitstreams/abc/download": httpx.Response(200, content=pdf()),
    })
    out = f.free_pdf(TITLE, "10.1/journal", year=2018)
    assert out.found and out.source == "OpenAlex (andere Fassung)"
    assert out.url == "https://research.example.edu/bitstreams/abc/download"


def test_dspace7_page_without_meta():
    base = "https://repo.example.org/server/api"
    f, _ = finder({
        "https://repo.example.org/handle/10072/7": httpx.Response(200, text="<html><app-root></app-root></html>"),
        f"{base}/pid/find": httpx.Response(200, json={"_links": {"bundles": {"href": f"{base}/core/items/1/bundles"}}}),
        f"{base}/core/items/1/bundles": httpx.Response(200, json={"_embedded": {"bundles": [
            {"name": "THUMBNAIL", "_links": {"bitstreams": {"href": f"{base}/b/thumb"}}},
            {"name": "ORIGINAL", "_links": {"bitstreams": {"href": f"{base}/b/orig"}}}]}}),
        f"{base}/b/orig": httpx.Response(200, json={"_embedded": {"bitstreams": [
            {"name": "Thesis.pdf", "_links": {"content": {"href": f"{base}/core/bitstreams/9/content"}}}]}}),
    })
    assert f.resolve_page("https://repo.example.org/handle/10072/7") == (f"{base}/core/bitstreams/9/content", "")


def test_bot_protection_and_large_files_go_to_the_manual_list():
    page = "https://pub.example.org/record/1"
    works = {"id": "W1", "title": TITLE, "publication_year": 2018,
             "best_oa_location": {"is_oa": True, "landing_page_url": page},
             "locations": [{"is_oa": True, "pdf_url": "https://big.example.org/scan.pdf"}]}
    f, _ = finder({
        "https://api.openalex.org/works/doi:10.1/x": httpx.Response(200, json=works),
        page: httpx.Response(403, text="Just a moment..."),
        "https://big.example.org/scan.pdf": httpx.Response(200, headers={"content-length": str(LARGE_PDF + 1)}, content=b"%PDF"),
    })
    out = f.free_pdf(TITLE, "10.1/x", year=2018)
    assert not out.found and out.manual == "https://big.example.org/scan.pdf"
    assert any("grosse Datei" in n for n in out.notes) and any("Bot-Schutz" in n for n in out.notes)


def test_doi_page_as_fallback_for_manual_fetch():
    f, _ = finder({})
    out = f.free_pdf(TITLE, "10.5555/nothing", year=2018)
    assert not out.found and out.manual == "https://doi.org/10.5555/nothing"


def test_zipped_pdf_is_unpacked():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("readme.txt", "ICPSR")
        z.writestr("codebook.pdf", pdf("Some other study"))
        z.writestr("questionnaire.pdf", pdf())
    f, _ = finder({
        "https://api.openalex.org/works/doi:10.3886/icpsr1": httpx.Response(200, json={
            "id": "W1", "title": TITLE, "best_oa_location": {"is_oa": True, "pdf_url": "https://data.example.org/doc.pdf.zip"}}),
        "https://data.example.org/doc.pdf.zip": httpx.Response(200, content=buf.getvalue()),
    })
    out = f.free_pdf(TITLE, "10.3886/icpsr1")
    assert out.found and out.data == pdf()


def test_semantic_scholar_is_skipped_after_403():
    s2 = "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1/a"
    f, net = finder({s2: httpx.Response(403)})
    f.candidates("10.1/a")
    f.candidates("10.1/b")
    assert f.s2_blocked and not any("DOI:10.1/b" in c for c in net.calls)


def test_datacite_as_third_doi_source():
    f, _ = finder({
        "https://api.openalex.org/works": oa_search(),
        "https://api.crossref.org/works": httpx.Response(200, json={"message": {"items": []}}),
        "https://api.datacite.org/dois": httpx.Response(200, json={"data": [
            {"attributes": {"doi": "10.4232/1.5171", "publicationYear": 2008,
                            "titles": [{"title": "Sicherheit und Kriminalität in Deutschland Datenhandbuch"}]}}]}),
    })
    assert f.find_doi("Sicherheit und Kriminalität in Deutschland Datenhandbuch", 2008) == ("10.4232/1.5171", "DataCite")
