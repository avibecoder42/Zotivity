"""Deutschsprachige Literatur und Reihenfolge in der Recherche: Quellen abwechselnd im Screening und KI-Lauf, Sprachfilter
mit Anzahl, Sprachgrenze je Suchanfrage, zweite Anfrage «nur Deutsch», Hinweise zu swisscovery und zu den
deutschsprachigen Datenbanken (Anlass: «KI und tertiäre Bildung2», 4269 Treffer, nur 11 deutsch, keiner gesichtet)."""

from __future__ import annotations

import httpx
import pytest
from research_fakes import openalex_work, pubmed_article

from zotivity.research.errors import ResearchError
from zotivity.research.pool import balanced, filter_pool, languages
from zotivity.research.sources import catalog
from zotivity.research.sources.europepmc import _with_limits
from zotivity.research.sources.openalex import OpenAlex
from zotivity.research.sources.pubmed import PubMed
from zotivity.research.sources.swisscovery import Swisscovery, short_terms_note


def project(service):
    return service.create_project({"title": "KI und Hochschule", "folder_map": [{"slot": 1, "label": "A", "path": "A"}]})["id"]


def import_from(service, pid, source, recs):
    run = service.store.add_run(pid, kind="import", source=source, name=source)
    service.store.add_records(pid, run, recs)


def rec(i, lang="en", source=""):
    return {"title": f"Hochschule und künstliche Intelligenz, Studie {source}{i}", "abstract": "a" * 80, "lang": lang}


def test_balanced_takes_the_sources_in_turn():
    items = [{"id": i, "sources": [s]} for i, s in enumerate(["eric"] * 4 + ["openalex"] * 2 + ["swisscovery"])]
    assert [it["sources"][0] for it in balanced(items)] == ["eric", "openalex", "swisscovery", "eric", "openalex", "eric", "eric"]
    assert [it["id"] for it in balanced(items) if it["sources"][0] == "eric"] == [0, 1, 2, 3]  # Reihenfolge je Quelle bleibt


def test_languages_and_filter():
    items = [{"lang": "en"}, {"lang": "EN"}, {"lang": "de"}, {"lang": ""}, {"lang": None}]
    assert languages(items) == [{"code": "en", "count": 2}, {"code": "de", "count": 1}, {"code": "none", "count": 2}]
    base = {"hidden_by": [], "matched_by": [], "sources": [], "queries": [], "year": None, "journal": "", "title": "",
            "abstract": "", "borderline": [], "decision": None}
    pool = [{**base, **x, "id": i} for i, x in enumerate(items)]
    assert [it["id"] for it in filter_pool(pool, lang="de")] == [2]
    assert [it["id"] for it in filter_pool(pool, lang="none")] == [3, 4]
    assert [it["id"] for it in filter_pool(pool, lang="de,en")] == [0, 1, 2]


def test_screening_and_ai_run_alternate_sources_and_filter_language(service):
    pid = project(service)
    import_from(service, pid, "eric", [rec(i, source="E") for i in range(5)])
    import_from(service, pid, "openalex", [rec(i, source="O") for i in range(3)])
    import_from(service, pid, "swisscovery", [rec(0, "de", "S"), rec(1, "", "S")])
    q = service.queue(pid, "open")
    assert [it["sources"][0] for it in q["items"][:4]] == ["eric", "openalex", "swisscovery", "eric"]
    assert q["languages"] == [{"code": "en", "count": 8}, {"code": "de", "count": 1}, {"code": "none", "count": 1}]
    de = service.queue(pid, "open", lang="de")
    assert [it["lang"] for it in de["items"]] == ["de"] and de["lang"] == "de"
    assert len(service.queue(pid, "open", lang="none")["items"]) == 1
    # KI-Lauf: dieselbe Reihenfolge und derselbe Filter
    assert [it["sources"][0] for it in service._ai_candidates(pid, "open")[:3]] == ["eric", "openalex", "swisscovery"]
    assert [it["lang"] for it in service._ai_candidates(pid, "open", lang="de")] == ["de"]
    plan = service.ai_plan(pid, lang="de")
    assert plan["scopes"]["open"]["new"] == 1 and plan["languages"][1] == {"code": "de", "count": 1}
    # Pool: Sprachen mit Anzahl für die Auswahl
    assert service.pool(pid)["languages"][0] == {"code": "en", "count": 8}


def test_language_prefilter_hides_other_languages_but_not_unknown(service):
    pid = project(service)
    import_from(service, pid, "openalex", [rec(0, "en"), rec(1, "de"), rec(2, "")])
    service.update_project(pid, {"prefilters": [{"kind": "language", "allowed": ["de"], "active": True}]})
    pool = service.pool(pid)
    assert pool["hidden"] == 1 and sorted(it["lang"] for it in pool["items"]) == ["", "de"]


def test_hidden_and_decided_hits_do_not_push_a_source_back(service):
    """Abwechselnd wird in der Liste, die gezeigt wird: Ausgeblendete (hier englische) Treffer von OpenAlex dürfen
    dessen zwei deutschsprachige nicht ans Ende schieben (in der Demo gefunden)."""
    pid = project(service)
    import_from(service, pid, "openalex", [rec(i, "en", "O") for i in range(6)] + [rec(9, "de", "O")])
    import_from(service, pid, "eric", [rec(i, "de", "E") for i in range(6)])
    service.update_project(pid, {"prefilters": [{"kind": "language", "allowed": ["de"], "active": True}]})
    assert [it["sources"][0] for it in service.queue(pid, "open")["items"][:2]] == ["openalex", "eric"]
    assert [it["sources"][0] for it in service._ai_candidates(pid, "open")[:2]] == ["openalex", "eric"]
    first_eric = service.queue(pid, "open")["items"][1]["id"]
    service.decide(pid, first_eric, "exclude")  # entschieden: fällt aus «offen», die nächsten rücken nach
    assert [it["sources"][0] for it in service.queue(pid, "open")["items"][:3]] == ["openalex", "eric", "eric"]


def test_language_limit_in_the_sources(sim):
    pm = PubMed(sim.http(), sleep=lambda s: None)
    assert pm.count("teasing[tiab]", {"languages": ["de", "en"]}).translation == \
        "translated((teasing[tiab]) AND (german[la] OR english[la]))"
    assert pm.count("teasing[tiab]", {"languages": ["xx"]}).translation == "translated(teasing[tiab])"  # unbekannt: ohne
    assert _with_limits("teen", {"languages": ["de"], "year_from": 2020}) == "((teen) AND PUB_YEAR:[2020 TO 3000]) AND (LANG:ger)"
    sim.openalex_works = [openalex_work("W1", "Ein Titel")]
    OpenAlex(sim.http()).count("teen", {"languages": ["de"]})
    assert "language:de" in sim.calls[-1][2]["filter"]


SRU = """<?xml version="1.0" encoding="UTF-8"?><searchRetrieveResponse xmlns="http://www.loc.gov/zing/srw/">
<numberOfRecords>2</numberOfRecords><records>
<record><recordSchema>dc</recordSchema><recordData><srw_dc:dc xmlns:dc="http://purl.org/dc/elements/1.1/"
xmlns:srw_dc="info:srw/schema/1/dc-schema"><dc:title>KI in der Hochschullehre</dc:title><dc:date>2024</dc:date>
<dc:language>ger</dc:language></srw_dc:dc></recordData><recordIdentifier>1</recordIdentifier></record>
<record><recordSchema>dc</recordSchema><recordData><srw_dc:dc xmlns:dc="http://purl.org/dc/elements/1.1/"
xmlns:srw_dc="info:srw/schema/1/dc-schema"><dc:title>L'IA à l'université</dc:title><dc:date>2024</dc:date>
<dc:language>fre</dc:language></srw_dc:dc></recordData><recordIdentifier>2</recordIdentifier></record>
</records></searchRetrieveResponse>"""


def test_swisscovery_language_and_short_terms(sim):
    sim.extra["swisscovery.slsp.ch"] = lambda req: httpx.Response(200, content=SRU.encode())
    src = Swisscovery(sim.http())
    src.count('alma.all_for_ui="hochschule"', {"languages": ["de"]})
    assert sim.calls[-1][2]["query"] == 'alma.language=ger and (alma.all_for_ui="hochschule")'
    # mehrere Sprachen: im Katalog keine Bedingung (ODER vor dem Klammerblock wertet er falsch aus), danach geprüft
    res = src.search('alma.all_for_ui="hochschule"', {"languages": ["de", "it"]})
    assert "alma.language" not in sim.calls[-1][2]["query"] and [r["lang"] for r in res.records] == ["de"]
    assert any("Mehrere Sprachen" in w for w in res.warnings)
    # sehr kurze Begriffe
    q = 'alma.all_for_ui="KI" or alma.all_for_ui="AI" and alma.all_for_ui="Hochschule"'
    assert "(KI, AI)" in short_terms_note(q)[0]
    assert any("Sehr kurze Begriffe" in w for w in src.count(q).warnings)
    assert short_terms_note('alma.all_for_ui="künstliche Intelligenz"') == []


def test_second_query_only_german(service):
    pid = project(service)
    q = service.add_query(pid, "K1", "openalex", "artificial intelligence higher education", {"max": 200})
    de = service.language_query(q["id"], "de")
    assert (de["name"], de["source"], de["string"]) == ("K1_de", "openalex", q["string"])
    assert de["limits"] == {"max": 200, "languages": ["de"]}
    assert service.language_query(q["id"], "de")["id"] == de["id"]  # nochmals: keine neue Version
    eric = service.add_query(pid, "K2", "eric", "ai")
    with pytest.raises(ResearchError, match="Sprachgrenze"):
        service.language_query(eric["id"], "de")
    with pytest.raises(ResearchError, match="Unbekannte Sprache"):
        service.language_query(q["id"], "xx")
    assert "openalex" in service.info()["language_limit_sources"]


def test_german_databases_have_an_export_guide():
    for sid in ("fis", "ssoar", "pedocs"):
        entry = catalog.BY_ID[sid]
        assert entry["access"] == "export" and "de" in entry["languages"] and "RIS" in entry["how"]
    assert "pedocs" in catalog.suggest(["edu"], ["de", "en"]) and "pedocs" not in catalog.suggest(["edu"])
