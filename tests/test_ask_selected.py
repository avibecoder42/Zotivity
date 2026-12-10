"""Fragen zu ausgewählten Einträgen (aus Zotero): Einträge ohne gelesenen Text im Index erkennen – von ihnen kennt
Zotivity nur Titel und Abstract –, das vor dem Senden und bei der Antwort sagen und sie gezielt indexieren."""

import pytest
from fakes import ScriptedModel
from fastapi.testclient import TestClient
from test_indexing_search import build_library, run_index
from test_rag import install_models
from test_server import H, wait_job

from zotivity.index import fulltexts
from zotivity.index.indexer import Indexer
from zotivity.jobs import Job
from zotivity.rag import AskOptions, ChatService
from zotivity.rag.plan import make_plan
from zotivity.server.app import create_app

A, C, N, S, X = ("users/0:ITEMA001", "users/0:ITEMC001", "users/0:ITEMN001", "users/0:ITEMS001",
                 "users/0:GIBTSNIX")


@pytest.fixture
def library(zengine, fake_zotero):
    """ITEMA001 gelesen; nach dem Lauf neu: ITEMC001 mit PDF (noch nicht gelesen), ITEMN001 ohne Datei, ITEMS001 mit
    einer PDF ohne lesbaren Text. Nur abgeglichen (Titel, Abstract), nicht indexiert."""
    build_library(fake_zotero)
    run_index(zengine)
    fake_zotero.add_item("ITEMC001", "Neu und ungelesen", "Graf", "2025",
                         abstract="Ein Abstract über Medienbildung in der Schule. " * 4, collections=["COLB0002"])
    fake_zotero.add_pdf("ATTC0001", "ITEMC001", ["Medienbildung in der Schule und im Alltag. " * 40])
    fake_zotero.add_item("ITEMN001", "Ohne Datei", "Roth", "2020", abstract="Nur ein Abstract. " * 5,
                         collections=["COLB0002"])
    fake_zotero.add_item("ITEMS001", "Eingescannt", "Alt", "1990", collections=["COLB0002"])
    fake_zotero.add_pdf("ATTS0001", "ITEMS001", ["Gescannter Text. " * 40])
    ix = Indexer(zengine)
    ix.sync_metadata(Job("index", "test"))
    ix.sync_abstracts(None)
    with zengine.store.write() as con:
        con.execute("UPDATE attachments SET status='no_text', n_chunks=0 WHERE key='ATTS0001'")
    return zengine


def test_states_and_plan_of_selected_items(library):
    states = library.store.fulltext_states([tuple(r.split(":", 1)) for r in (A, C, N, S, X)])
    assert [states[tuple(r.split(":", 1))] for r in (A, C, N, S, X)] == ["text", "pending", "none", "unreadable",
                                                                         "unknown"]
    plan = make_plan(library, library.make_filter({"item_keys": [A, C, N, S, X]}), "auto", {}, "anthropic")
    assert plan.selected == 5 and plan.n_docs == 1 and plan.mode == "whole"
    assert [(x["ref"], x["state"]) for x in plan.without_text] == [(C, "pending"), (N, "none"), (S, "unreadable"),
                                                                    (X, "unknown")]
    assert plan.without_text[0]["label"] == "Graf 2025 – Neu und ungelesen"
    assert plan.without_text[-1]["label"] == "GIBTSNIX"  # unbekannt: wenigstens der Schlüssel
    assert plan.as_dict()["without_text"] == plan.without_text and plan.as_dict()["selected"] == 5
    # Nur Einträge mit Text, oder Korpora statt einer Auswahl: kein Hinweis
    assert make_plan(library, library.make_filter({"item_keys": [A]}), "auto", {}, "anthropic").without_text == []
    assert make_plan(library, library.make_filter({}), "auto", {}, "anthropic").selected == 0
    # „Volltext suchen“ für ausgewählte Einträge: nur die ohne Datei
    missing = fulltexts.missing(library, Indexer(library), items=[("users/0", "ITEMN001"), ("users/0", "ITEMA001"),
                                                                  ("users/0", "ITEMC001")])
    assert [e["item_key"] for e in missing] == ["ITEMN001"]


def test_answer_says_which_items_had_only_the_abstract(library, monkeypatch):
    main = ScriptedModel([("Texte:", "Chatbots helfen [1, S. 1]."), ("Textstellen", "Nur aus dem Abstract [1].")])
    install_models(monkeypatch, None, main)
    events = list(ChatService(library).ask("Was steht drin?", None, AskOptions(scope="auto",
                                                                               filters={"item_keys": [A, C]})))
    note = next(e for e in events if e["type"] == "without_text")
    assert (note["n"], note["of"]) == (1, 2)
    done = events[-1]
    assert done["type"] == "done" and done["without_text"] == {"n": 1, "of": 2} and done["basis"]["mode"] == "whole"
    msg = library.store.chat_messages(events[0]["chat_id"])[-1]
    assert msg["meta"]["without_text"] == {"n": 1, "of": 2}
    # Nur der ungelesene Eintrag: Textstellen (sein Abstract), Hinweis ebenso gespeichert
    helper = ScriptedModel([("Suchanfragen", '{"queries": ["Medienbildung"]}')])
    install_models(monkeypatch, helper, main)
    events = list(ChatService(library).ask("Worum geht es?", None, AskOptions(scope="auto", filters={"item_keys": [C]})))
    assert next(e for e in events if e["type"] == "plan")["plan"]["mode"] == "passages"
    sources = next(e for e in events if e["type"] == "sources")["sources"]
    assert sources and {s["kind"] for s in sources} == {"abstract"}
    assert events[-1]["without_text"] == {"n": 1, "of": 1}


def test_index_selected_items_from_ask(library, monkeypatch):
    """„Jetzt indexieren“: Einträge in einem Korpus liest die Oberfläche gleich (mit „nochmals lesen“), für die übrigen
    kommt die Rückfrage nach dem Korpus – im selben Fenster, ohne es nochmals zu öffnen."""
    monkeypatch.setattr("zotivity.server.app.ollama_available", lambda url: False)
    c = library.store.corpora()[0]
    library.store.update_corpus(c["id"], sources=["users/0:COLB0002"])
    opened = []
    with TestClient(create_app(library, on_open_ui=lambda p: opened.append(p) or True)) as cl:
        plan = cl.post("/api/chat/plan", json={"filters": {"item_keys": [A, C, S]}}, headers=H).json()
        assert {x["ref"]: x["state"] for x in plan["without_text"]} == {C: "pending", S: "unreadable"}
        r = cl.post("/api/index/items/prepare", json={"items": [C, S, A], "titles": {A: "Müller 2024"}},
                    headers=H).json()
        assert r["known"] == [C, S] and r["assign"] and opened == []
        assert [x["ref"] for x in cl.get(f"/api/plugin/assign/{r['assign']}").json()["items"]] == [A]
        job = cl.post("/api/index/run", json={"sync": True, "items": r["known"], "retry_errors": True},
                      headers=H).json()
        assert wait_job(cl, job["id"])["counters"]["docs_total"] == 2  # die PDF ohne Text wird nochmals gelesen
        assert library.store.attachment("users/0", "ATTC0001")["status"] == "indexed"
        assert library.store.attachment("users/0", "ATTS0001")["status"] == "indexed"
        plan = cl.post("/api/chat/plan", json={"filters": {"item_keys": [A, C, S]}}, headers=H).json()
        assert plan["without_text"] == [] and plan["n_docs"] == 3
        assert cl.post("/api/index/items/prepare", json={"items": []}, headers=H).status_code == 400
        assert cl.post("/api/fulltext/find-items", json={"items": []}, headers=H).status_code == 400


def test_every_item_keeps_its_abstract(library):
    """Abstracts sind Abschnitte ohne Anhang: Das Abstract eines Eintrags darf die der anderen nicht ersetzen (bis 1.3.6
    blieb je Bibliothek nur das zuletzt geschriebene durchsuchbar)."""
    def abstracts():
        return {r[0]: r[1] for r in library.store.con.execute("SELECT item_key, id FROM chunks WHERE kind='abstract'")}

    first = abstracts()
    assert {"ITEMA001", "ITEMC001", "ITEMN001"} <= set(first)
    Indexer(library).sync_abstracts(None)
    assert abstracts() == first  # unverändert: nichts neu geschrieben, Einbettungen bleiben
