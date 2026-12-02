"""Forschungsstand: verschriebene Schlüssel und zweite Seiten in Belegen (Liste Punkt 9) und die Frage als erste
Suchanfrage (Liste Punkt 8). Anlass: Forschungsstand mit dsv41-flash, in dem die Gliederung «K3MY5QN» statt «K3MY53QN»
nannte und 26 Belege eine zweite Seite mit Strichpunkt anhängten («[@KEY, S. 181; S. 198]»)."""

import json

from zotivity.jobs import Job
from zotivity.rag.review import (fix_key, first_sentence, format_citation, long_question, parse_citation,
                                 repair_citations, repair_outline_keys)
from test_truncation import Scripted, service

KEYS = {"K3MY53QN", "3KRMUDS3", "82FJXWXK", "ABCD2345"}


def test_parse_keeps_misspelt_keys_and_joins_second_pages():
    assert parse_citation("@K3MY5QN, S. 154") == [("K3MY5QN", "154")]  # 7 Zeichen: unbekannt, aber nicht weg
    assert parse_citation("@3KRMUDS3; @K3MY5QN, S. 154") == [("3KRMUDS3", ""), ("K3MY5QN", "154")]
    assert parse_citation("@82FJXWXK, S. 181; S. 198") == [("82FJXWXK", "181, 198")]
    assert parse_citation("@82FJXWXK, S. 181; S. 198; 203") == [("82FJXWXK", "181, 198, 203")]
    assert parse_citation("@ABCD2345, o. S.; S. 4") == [("ABCD2345", "o. S.")]
    assert parse_citation("@ABCD2345; @3KRMUDS3, S. 2") == [("ABCD2345", ""), ("3KRMUDS3", "2")]
    assert parse_citation("S. 4") == []


def test_fix_key_only_when_exactly_one_text_fits():
    assert fix_key("K3MY5QN", KEYS) == "K3MY53QN"  # ein Zeichen fehlt
    assert fix_key("K3MY53QNX", KEYS) == "K3MY53QN"  # eines zu viel
    assert fix_key("K3MY54QN", KEYS) == "K3MY53QN"  # eines falsch
    assert fix_key("3KRMDUS3", KEYS) == "3KRMUDS3"  # zwei vertauscht
    assert fix_key("ZZZZ9999", KEYS) is None
    assert fix_key("ABCD2346", KEYS | {"ABCD2347"}) is None  # zwei Kandidaten: nicht raten


def test_repair_citations():
    text = ("Furcht hat drei Dimensionen [@3KRMUDS3; @K3MY5QN, S. 154]. Moore und Shepherd [@K3MY5QN, S. 161] "
            "unterscheiden Schaden und Verlust. Ethnische Diversität dominierte [@82FJXWXK, S. 181; S. 198]. "
            "Unbekannt bleibt [@ZZZZ9999].")
    fixed, fixes, merged = repair_citations(text, KEYS)
    assert fixes == {("K3MY5QN", "K3MY53QN"): 2} and merged == 1
    assert "[@3KRMUDS3; @K3MY53QN, S. 154]" in fixed and "[@K3MY53QN, S. 161]" in fixed
    assert "[@82FJXWXK, S. 181, 198]" in fixed and "[@ZZZZ9999]" in fixed
    assert repair_citations(fixed, KEYS)[1:] == ({}, 0)  # nichts mehr zu tun
    assert format_citation(parse_citation("@82FJXWXK, S. 181, 198")) == "[@82FJXWXK, S. 181, 198]"


def test_repair_outline_keys():
    outline = {"sections": [{"heading": "A", "keys": ["K3MY5QN", "3KRMUDS3", "ZZZZ9999", "[@82FJXWXK]"]},
                            {"heading": "B", "keys": ["k3my53qn"]}, {"heading": "C"}]}
    changes = repair_outline_keys(outline, KEYS)
    assert [s.get("keys") for s in outline["sections"]] == [["K3MY53QN", "3KRMUDS3", "82FJXWXK"], ["K3MY53QN"], None]
    assert changes == {("K3MY5QN", "K3MY53QN"): 1, ("ZZZZ9999", ""): 1}


def make_review(zengine, text):
    outline = {"title": "T", "sections": [{"heading": "Begriffe", "focus": "", "keys": ["K3MY5QN"], "words": 100}]}
    rid = zengine.store.create_review("T", "Wie entsteht Kriminalitätsfurcht?",
                                      {"outline": outline, "sections": [{"heading": "Begriffe", "text": text}],
                                       "step": "written", "target_words": 100})
    zengine.store.put_review_docs(rid, [{"lib": "users/0", "item_key": k, "included": True} for k in sorted(KEYS)])
    return rid


def test_existing_review_is_repaired_on_check(zengine):
    svc = service(zengine, Scripted(lambda p, params: ("", "STOP")))
    rid = make_review(zengine, "## Begriffe\n\nFurcht [@3KRMUDS3; @K3MY5QN, S. 154] und [@82FJXWXK, S. 181; S. 198].")
    # Prüfung aus 1.3.3 (ohne repaired_keys): Beim Öffnen wird neu geprüft und dabei repariert
    state = zengine.store.get_review(rid)["state"]
    state["check"] = {"incomplete_sections": [], "removed_docs": [], "long_sections": [], "unknown_keys": []}
    zengine.store.update_review_state(rid, state)
    review = svc.get(rid)
    state = review["state"]
    assert state["sections"][0]["text"].endswith("[@3KRMUDS3; @K3MY53QN, S. 154] und [@82FJXWXK, S. 181, 198].")
    assert state["outline"]["sections"][0]["keys"] == ["K3MY53QN"]
    c = state["check"]
    assert c["unknown_keys"] == [] and c["repaired_keys"] == [{"from": "K3MY5QN", "to": "K3MY53QN", "count": 1}]
    assert c["repaired_pages"] == 1 and "K3MY53QN" not in {d["key"] for d in c["uncited_docs"]}
    # gespeichert, nicht nur angezeigt; ein zweites Prüfen ändert nichts mehr
    assert "@K3MY53QN" in zengine.store.get_review(rid)["state"]["sections"][0]["text"]
    assert svc.check(rid)["repaired_keys"][0]["count"] == 1


def test_unknown_key_in_mixed_citation_is_reported(zengine):
    svc = service(zengine, Scripted(lambda p, params: ("", "STOP")))
    rid = make_review(zengine, "## Begriffe\n\nFurcht [@3KRMUDS3; @QQQQ77, S. 3].")
    assert svc.check(rid)["unknown_keys"] == ["QQQQ77"]
    assert "[?QQQQ77]" in svc.render(rid, with_links=False)  # sichtbar markiert, nicht still weg


def test_written_section_is_repaired_before_the_next_one(zengine):
    def answer(prompt, params):
        return "## Begriffe\n\nFurcht [@K3MY5QN, S. 154; S. 160].", "STOP"

    model = Scripted(answer)
    svc = service(zengine, model)
    rid = make_review(zengine, "")
    state = zengine.store.get_review(rid)["state"]
    state["sections"] = []
    state["step"] = "outlined"
    zengine.store.update_review_state(rid, state)
    svc.write(Job("review", "t"), rid)
    text = zengine.store.get_review(rid)["state"]["sections"][0]["text"]
    assert text.endswith("[@K3MY53QN, S. 154, 160].")


def test_long_question_gets_a_core_query(zengine):
    prompt_seen = []

    def answer(prompt, params):
        prompt_seen.append(prompt)
        return json.dumps({"title": "Sicherheit und Unordnung", "core": "Wie hängen Unordnung und Sicherheitsempfinden zusammen?",
                           "queries": ["fear of crime disorder", "Vandalismus Sicherheitsempfinden"]}), "STOP"

    svc = service(zengine, Scripted(answer))
    long_q = ("Erstelle einen Forschungsstand zum Sicherheitsempfinden im öffentlichen Raum.\n"
              "Gliedere nach Theorien, Befunden und Messung; etwa 6000 Wörter; Schwerpunkt Vandalismus.")
    rid = svc.create("", long_q)
    svc.generate_strategy(Job("review", "t"), rid)
    state = zengine.store.get_review(rid)["state"]
    assert state["queries"][0] == "Wie hängen Unordnung und Sicherheitsempfinden zusammen?" == state["core_query"]
    assert long_q not in state["queries"] and '"core"' in prompt_seen[0] and "eigentliche Forschungsfrage" in prompt_seen[0]

    short = svc.create("", "Wie entsteht Kriminalitätsfurcht?")
    svc.generate_strategy(Job("review", "t"), short)
    state = zengine.store.get_review(short)["state"]
    assert state["queries"][0] == "Wie entsteht Kriminalitätsfurcht?" and "eigentliche Forschungsfrage" not in prompt_seen[1]


def test_core_query_fallback():
    assert long_question("a" * 201) and long_question("Frage?\nHinweis") and not long_question("Kurze Frage?")
    assert first_sentence("Wie hängt X mit Y zusammen? Gliedere nach Z.") == "Wie hängt X mit Y zusammen?"
    assert first_sentence("Zeile eins\nZeile zwei") == "Zeile eins"
    assert len(first_sentence("wort " * 100)) <= 200
