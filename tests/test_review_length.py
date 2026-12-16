"""Länge des Forschungsstands: verbindliche Obergrenze je Abschnitt, Ausgleich nach zu langen Abschnitten, Prüfung auf
zu lange Abschnitte und „Kürzen“ (Anlass: 1600 Wörter geplant, rund 2400 geschrieben)."""

from fastapi.testclient import TestClient

from zotivity.jobs import Job
from zotivity.rag.review import count_display_words, count_words, display_ratio, section_budget
from test_truncation import H, Scripted, service

LONG = "## Einleitung\n\n" + "Jugendliche nutzen Chatbots häufig und vielfältig. " * 30 + "[@A, S. 2]."
SHORT = "## Einleitung\n\nJugendliche nutzen Chatbots häufig [@A, S. 2]."


def make_review(zengine, sections=None):
    outline = {"title": "T", "sections": [
        {"heading": "Einleitung", "focus": "Gegenstand", "keys": [], "words": 100},
        {"heading": "Befunde", "focus": "Motive", "keys": [], "words": 100}]}
    state = {"outline": outline, "target_words": 200}
    if sections:
        state["sections"] = sections
    return zengine.store.create_review("T", "Wie nutzen Jugendliche Chatbots?", state)


def test_section_budget():
    plan = [330, 400, 400, 300, 170]
    assert section_budget(plan, 0, []) == 330
    # erster Abschnitt 138 Wörter zu lang: der zweite trägt seinen Anteil (400 von 1270) an der Überschreitung
    assert section_budget(plan, 1, [468]) == 357
    assert section_budget(plan, 1, [300]) == 400  # kürzere gleichen nicht nach oben aus
    assert section_budget([100, 100], 1, [400]) == 60  # höchstens bis auf 60 % des Plans
    assert section_budget([None, 100], 0, []) == 500  # ohne Plan wie bisher 500


def test_write_prompt_sets_binding_limit_and_balances(zengine):
    model = Scripted(lambda p, params: (LONG, "STOP") if "Abschnitt „Einleitung“" in p
                     else ("## Befunde\n\nKurz [@A].", "STOP"))
    svc = service(zengine, model)
    rid = make_review(zengine)
    svc.write(Job("review", "t"), rid)
    first, second = (c[0] for c in model.calls)
    # 100 Wörter im Dokument: Belege werden dort länger, dem Modell (Platzhalter „[@KEY]“) also ≈ 100 / 1.13
    assert "Umfang: 70–88 Wörter, Überschrift und Belege eingerechnet." in first and "verbindlich" in first
    assert "bisherigen Abschnitte" not in first
    # Einleitung ~180 statt 100 Wörter: die Befunde bekommen nur noch 60 (Untergrenze), umgerechnet mit dem gemessenen
    # Verhältnis der Einleitung, und den Stand mitgeteilt
    shown = svc.word_counter(rid)(LONG)
    assert shown == count_display_words(LONG) == count_words(LONG) - 1  # „##“ zählt nicht („[@A]“ ist kein Schlüssel)
    ratio = display_ratio(count_words(LONG), shown)
    w = round(60 / ratio)
    assert f"Umfang: {round(0.8 * w)}–{w} Wörter" in second
    assert (f"Die bisherigen Abschnitte haben {count_words(LONG)} Wörter; für den ganzen Text sind etwa "
            f"{round(200 / ratio)}") in second

    # Wer geschrieben hat, steht am Abschnitt (Vermerk im Word-Export)
    assert [s["models"] for s in svc.get(rid)["state"]["sections"]] == [[model.model]] * 2
    check = svc.get(rid)["state"]["check"]
    assert check["planned_words"] == 200 and check["words"] == shown + 3 and check["words_mode"] == "display"
    assert check["long_sections"] == [{"index": 0, "heading": "Einleitung", "words": shown, "planned": 100}]


def test_shorten_long_sections(zengine):
    rid = make_review(zengine, [{"heading": "Einleitung", "text": LONG, "models": ["frueheres-modell"]},
                                {"heading": "Befunde", "text": "## Befunde\n\nKurz [@A]."}])
    # Das Modell lässt die Überschrift weg – sie kommt wieder davor
    model = Scripted(lambda p, params: ("Jugendliche nutzen Chatbots häufig [@A, S. 2].", "STOP"))
    svc = service(zengine, model)
    job = Job("review", "t")
    out = svc.shorten(job, rid)
    prompt = model.calls[0][0]
    limit = round(100 / display_ratio(count_words(LONG), svc.word_counter(rid)(LONG)))  # 100 im Dokument
    assert len(model.calls) == 1 and f"von {count_words(LONG)} auf höchstens {limit} Wörter" in prompt and LONG in prompt
    secs = svc.get(rid)["state"]["sections"]
    assert secs[0]["text"] == SHORT and secs[1]["text"] == "## Befunde\n\nKurz [@A]."
    assert secs[0]["models"] == ["frueheres-modell", model.model] and "models" not in secs[1]
    assert out["sections"] == 1 and out["check"]["long_sections"] == []
    count = svc.word_counter(rid)
    assert job.message == f"Gekürzt: {count(LONG)} → {count(SHORT)} Wörter"

    # Wird die Antwort nicht kürzer (oder bricht ab), bleibt der Abschnitt, wie er war
    zengine.store.update_review_state(rid, {**svc.get(rid)["state"], "sections": [{"heading": "Einleitung", "text": LONG}]})
    model.fn = lambda p, params: (LONG + " Noch mehr.", "STOP")
    job = Job("review", "t")
    out = svc.shorten(job, rid, [0])
    assert out["kept"] == ["Einleitung"] and svc.get(rid)["state"]["sections"][0]["text"] == LONG
    assert job.message.endswith("unverändert: Einleitung")


def test_shorten_api(zengine, monkeypatch):
    rid = make_review(zengine, [{"heading": "Einleitung", "text": SHORT}])
    monkeypatch.setattr("zotivity.server.app.ollama_available", lambda url: False)
    from zotivity.server.app import create_app

    with TestClient(create_app(zengine)) as c:
        r = c.post(f"/api/reviews/{rid}/shorten", headers=H, json={})
        assert r.status_code == 400 and "länger als geplant" in r.text
        assert c.post(f"/api/reviews/{rid}/shorten", headers=H, json={"sections": ["x"]}).status_code == 400
        assert c.get(f"/api/reviews/{rid}", headers=H).json()["state"].get("check") is None


def test_words_counted_as_in_the_document(zengine, fake_zotero):
    """Forschungsstand 9 in «Dübi schaut hin»: Zotivity zeigte 5234 Wörter, Word nach dem Export rund 5930 – gezählt
    wurden die Platzhalter der Belege. Jetzt wie im angezeigten Text: Belege ausgeschrieben, ohne „##“."""
    from test_indexing_search import build_library, run_index

    build_library(fake_zotero)
    run_index(zengine)
    text = ("## Einleitung\n\nJugendliche nutzen Chatbots oft [@ITEMA001, S. 3; @ITEMB001]. "
            "Müller [@ITEMA001] betont die Nähe.")
    rid = make_review(zengine, [{"heading": "Einleitung", "text": text}])
    zengine.store.put_review_docs(rid, [{"lib": "users/0", "item_key": k, "included": True} for k in ("ITEMA001", "ITEMB001")])
    svc = service(zengine, Scripted(lambda p, params: ("", "STOP")))
    count = svc.word_counter(rid)
    shown = svc.render(rid, with_links=False, body_only=True)
    assert "(Müller 2024, S. 3; Devlieghere 2018)" in shown and "Müller (2024) betont" in shown  # Name im Satz
    assert count(text) == count_display_words(shown) > count_words(text) - 1
    # „## “ zählt nicht, die Belege mit Autor, Jahr und Seite schon
    assert count(text) == len("Einleitung Jugendliche nutzen Chatbots oft (Müller 2024, S. 3; Devlieghere 2018). "
                              "Müller (2024) betont die Nähe.".split())
    r = svc.get(rid)
    assert r["section_words"] == [count(text)] and r["state"].get("check") is None
