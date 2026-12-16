"""Export von Antworten, Textstellen und Forschungsstand: Text, Markdown, LaTeX und Word mit Zotero-Feldern."""

import io
import json
import re
import zipfile
from xml.dom import minidom

from test_server import H, client  # noqa: F401 - Fixture

SOURCES = [
    {"n": 1, "lib": "users/0", "item_key": "ITEMA001", "page_label": "2", "citation": "Müller 2024",
     "title": "Chatbots als Gesprächspartner", "text": "Jugendliche nutzen Chatbots bei persönlichen Problemen."},
    {"n": 2, "lib": "users/0", "item_key": "ITEMB001", "page_label": "", "citation": "Devlieghere 2018",
     "title": "Information systems in social work", "text": "Information systems shape social work."},
]


def _message(engine) -> int:
    chat = engine.store.create_chat("Wie nutzen Jugendliche Chatbots?")
    engine.store.add_chat_message(chat, "user", "Wie nutzen Jugendliche Chatbots?")
    return engine.store.add_chat_message(
        chat, "assistant", "## Befund\n\nJugendliche suchen Rat bei **Chatbots** [1]. Auch die Soziale Arbeit "
        "ist betroffen [1][2], vgl. [1, 2].", sources=SOURCES)


def _get(client, kind, mid, fmt):
    r = client.get(f"/api/export?kind={kind}&id={mid}&format={fmt}")
    assert r.status_code == 200, r.text
    return r


def test_answer_as_text_and_markdown(client):
    mid = _message(client.app.state.engine)
    r = _get(client, "answer", mid, "text").json()
    assert "(Müller, 2024, S. 2)" in r["text"] and "(Müller, 2024, S. 2; Devlieghere, 2018)" in r["text"]
    assert "Literatur" in r["text"] and "Devlieghere, A. (2018)" in r["text"]  # Verzeichnis aus Zotero
    assert r["from_zotero"] and "<b>Chatbots</b>" in r["html"] and "<h2>Befund</h2>" in r["html"]
    md = _get(client, "answer", mid, "md").text
    assert md.startswith("# Wie nutzen Jugendliche Chatbots?") and "## Literatur" in md
    assert 'attachment; filename*=' in _get(client, "answer", mid, "md").headers["content-disposition"]


def test_answer_as_word_with_zotero_fields(client):
    mid = _message(client.app.state.engine)
    data = _get(client, "answer", mid, "docx").content
    z = zipfile.ZipFile(io.BytesIO(data))
    doc = z.read("word/document.xml").decode()
    minidom.parseString(doc)  # gültiges XML
    # drei Belege + Literaturverzeichnis, dazu das Inhaltsverzeichnis mit den Seiten seiner zwei Einträge
    assert doc.count('w:fldCharType="begin"') == 4 + 3 == doc.count('w:fldCharType="end"')
    code = "".join(re.findall(r"<w:instrText[^>]*>(.*?)</w:instrText>", doc))
    code = code.replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    first = re.search(r"ADDIN ZOTERO_ITEM CSL_CITATION (\{.*?\})\s+ADDIN", code).group(1)
    cit = json.loads(first)
    item = cit["citationItems"][0]
    assert item["uris"] == ["http://zotero.org/users/local/abcd1234/items/ITEMA001"]  # vom Zotivity-Plugin
    assert item["locator"] == "2" and item["label"] == "page"
    assert item["itemData"]["title"] == "Chatbots als Gesprächspartner"
    assert "ADDIN ZOTERO_BIBL" in code and "CSL_BIBLIOGRAPHY" in code
    prefs = z.read("docProps/custom.xml").decode()
    assert "ZOTERO_PREF_1" in prefs and "http://www.zotero.org/styles/apa" in prefs.replace("&quot;", '"')
    for name in z.namelist():
        if name.endswith(".xml") or name.endswith(".rels"):
            minidom.parseString(z.read(name))


def test_answer_as_latex(client):
    mid = _message(client.app.state.engine)
    tex = _get(client, "answer", mid, "tex").text
    assert r"\parencite[S.~2]{müller_chatbots_2024}" in tex
    assert r"\parencites[S.~2]{müller_chatbots_2024}{devlieghere_information_2018}" in tex
    assert r"\textbf{Chatbots}" in tex and r"\section*{Befund}" in tex
    assert "@article{müller_chatbots_2024" in tex and r"\printbibliography" in tex


def test_export_without_zotero_uses_stored_metadata(client, monkeypatch):
    engine = client.app.state.engine
    mid = _message(engine)
    monkeypatch.setattr(engine.zotero(), "is_available", lambda: False)
    r = _get(client, "answer", mid, "text").json()
    assert not r["from_zotero"] and "(Müller, 2024, S. 2)" in r["text"]
    tex = _get(client, "answer", mid, "tex").text
    assert "@article{mueller_chatbots_2024," in tex and r"\parencite[S.~2]{mueller_chatbots_2024}" in tex
    assert "author = {Müller, A.}" in tex and "journal" not in tex  # ohne Zeitschrift kein leeres Feld
    doc = zipfile.ZipFile(io.BytesIO(_get(client, "answer", mid, "docx").content)).read("word/document.xml").decode()
    assert "http://zotero.org/users/local/" in doc


def test_sources_and_review_export(client):
    engine = client.app.state.engine
    mid = _message(engine)
    txt = _get(client, "sources", mid, "text").json()["text"]
    assert "Jugendliche nutzen Chatbots" in txt and "(Müller, 2024, S. 2)" in txt
    state = {"step": "written", "language": "en", "queries": ["chatbots youth"],
             "query_stats": [{"query": "chatbots youth", "docs": 2, "unique": 1}],
             "outline": {"title": "Chatbots and youth"},
             "sections": [{"text": "## Use\n\nYoung people use chatbots [@ITEMA001, S. 2; @ITEMB001]."}]}
    rid = engine.store.create_review("Chatbots", "How do young people use chatbots?", state)
    engine.store.put_review_docs(rid, [{"lib": "users/0", "item_key": "ITEMA001", "included": True},
                                      {"lib": "users/0", "item_key": "ITEMB001", "included": True}])
    md = _get(client, "review", rid, "md").text
    assert md.startswith("# Chatbots and youth") and "## References" in md  # Sprache des Forschungsstands
    assert "(Müller, 2024, p. 2; Devlieghere, 2018)" in md
    assert "Appendix: Literature search method" in md and "| chatbots youth | 2 | 1 |" in md
    tex = _get(client, "review", rid, "tex").text
    assert r"\parencites[p.~2]{müller_chatbots_2024}{devlieghere_information_2018}" in tex
    assert "english" in tex


def test_export_errors(client):
    assert client.get("/api/export?kind=answer&id=9999&format=docx").status_code == 404
    mid = _message(client.app.state.engine)
    assert client.get(f"/api/export?kind=answer&id={mid}&format=pdf").status_code == 400
    assert client.get(f"/api/export?kind=x&id={mid}&format=md").status_code == 400


def test_formulas_become_text():
    from zotivity.rag.markdown import latex_to_text

    assert latex_to_text(r"($\beta = .35$ and $.39$; $\alpha \approx .89\text{--}.91$; $I^2 > 98\%$; $r = -.14$)") == \
        "(β = .35 and .39; α ≈ .89–.91; I² > 98%; r = −.14)"
    assert latex_to_text(r"cut-offs of $\ge 21$ ($\text{aOR} = 1.40$ for $>2\text{ h/day}$)") == \
        "cut-offs of ≥ 21 (aOR = 1.40 for >2 h/day)"
    # Geldbeträge bleiben
    for money in ("income below $15,000; 8.8% $20,000 or more", "between $100,000–$150,000", "costs ($10 USD) and $5"):
        assert latex_to_text(money) == money


def test_author_named_before_citation():
    from zotivity.rag.review import named_before

    shin = {"creators": [{"creatorType": "author", "lastName": "Shin"}, {"creatorType": "author", "lastName": "Kim"},
                         {"creatorType": "author", "lastName": "Lee"}]}
    assert named_before("whereas Shin et al. ", shin) and named_before("as Shin and Kim ", shin)
    assert named_before("Shin, Kim und Lee", shin) and named_before("(see Shin)", shin) is False
    assert not named_before("whereas the findings ", shin) and not named_before("Shinto ", shin)
    assert named_before("Die WHO ", {"creators": [{"creatorType": "author", "name": "WHO"}]})


def test_review_export_formulas_and_named_authors(client):
    """Formeln des Modells werden Text (in LaTeX bleiben sie Formeln); steht der Name vor dem Beleg, nennt der Beleg nur
    Jahr und Seite – in Word mit suppress-author, sonst stünde „Müller (Müller, 2024)“ da."""
    engine = client.app.state.engine
    state = {"step": "written", "language": "en", "outline": {"title": "Chatbots"},
             "sections": [{"text": "## Use\n\nMüller [@ITEMA001, S. 2] found an effect ($\\beta = .35$, $I^2 > 98\\%$), "
                                   "costs of $15,000 and $20,000 aside. Others agree [@ITEMB001]."}]}
    rid = engine.store.create_review("Chatbots", "How do young people use chatbots?", state)
    engine.store.put_review_docs(rid, [{"lib": "users/0", "item_key": "ITEMA001", "included": True},
                                      {"lib": "users/0", "item_key": "ITEMB001", "included": True}])
    md = _get(client, "review", rid, "md").text
    assert "Müller (2024, p. 2) found an effect (β = .35, I² > 98%)" in md and "$15,000 and $20,000" in md
    assert "Others agree (Devlieghere, 2018)" in md
    tex = _get(client, "review", rid, "tex").text
    assert r"Müller \parencite*[p.~2]{müller_chatbots_2024}" in tex and r"($\beta = .35$, $I^2 > 98\%$)" in tex
    assert r"\$15,000" in tex and r"\usepackage{amsmath}" in tex
    doc = zipfile.ZipFile(io.BytesIO(_get(client, "review", rid, "docx").content)).read("word/document.xml").decode()
    code = "".join(re.findall(r"<w:instrText[^>]*>(.*?)</w:instrText>", doc))
    code = code.replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    cits = [json.loads(c) for c in re.findall(r"ADDIN ZOTERO_ITEM CSL_CITATION (\{.*?\})\s+(?=ADDIN)", code)]
    assert cits[0]["citationItems"][0]["suppress-author"] is True and cits[0]["properties"]["formattedCitation"] == "(2024, p. 2)"
    assert "suppress-author" not in cits[1]["citationItems"][0]
    assert "β = .35" in doc and "\\beta" not in doc
    # Anzeige im Programm (und Notiz in Zotero) aus derselben Aufbereitung
    shown = client.get(f"/api/reviews/{rid}/text").json()["markdown"]
    assert "Müller ([2024, p. 2](#cite-0)) found an effect (β = .35, I² > 98%)" in shown


def _word(client, kind, mid) -> dict[str, str]:
    z = zipfile.ZipFile(io.BytesIO(_get(client, kind, mid, "docx").content))
    files = {n: z.read(n).decode() for n in z.namelist()}
    for content in files.values():
        minidom.parseString(content)
    return files


def _paras(xml: str) -> list[tuple[str, str]]:
    """(Format, sichtbarer Text) je Absatz; Tabulatoren als |."""
    out = []
    for p in re.findall(r"<w:p>.*?</w:p>", xml, re.S):
        style = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        text = "".join("|" if tab else t for tab, t in re.findall(r"(<w:tab/>)|<w:t [^>]*>([^<]*)</w:t>", p))
        out.append((style.group(1) if style else "", text))
    return out


def test_word_has_numbers_contents_page_numbers_and_notice(client):
    """Forschungsstand in Word: Vermerk mit dem Modell unter dem Titel (gelb), Inhaltsverzeichnis als Word-Feld,
    Überschriften mit Word-Nummern (von Hand gesetzte fallen weg), Seitenzahl rechts unten."""
    engine = client.app.state.engine
    state = {"step": "written", "language": "de", "outline": {"title": "Chatbots"}, "sections": [
        {"text": "## 1. Einleitung\n\nText [@ITEMA001, S. 2].", "models": ["modell-a"]},
        {"text": "## 2. Befunde\n\n### 2.1 Nutzung\n\nText.\n\n### 2.2 Wirkung\n\n" + "Wort " * 900, "models": ["modell-a"]},
        {"text": "## 3. 2024 im Rückblick\n\nText.", "models": ["modell-a", "modell-b"]}]}
    rid = engine.store.create_review("Chatbots", "Frage?", state)
    engine.store.put_review_docs(rid, [{"lib": "users/0", "item_key": "ITEMA001", "included": True}])
    files = _word(client, "review", rid)
    doc = files["word/document.xml"]
    paras = _paras(doc)
    notice = "Erstellt mit Zotivity (modell-a, modell-b), Status: nur maschinell, ungeprüft."
    assert paras[:3] == [("Title", "Chatbots"), ("", notice), ("TOCHeading", "Inhaltsverzeichnis")]
    assert re.search(r'<w:highlight w:val="yellow"/></w:rPr><w:t [^>]*>' + re.escape(notice), doc)
    toc = [(s, t.split("|")) for s, t in paras if re.fullmatch(r"TOC\d", s)]
    assert [(s, n, t) for s, (n, t, _) in toc] == [
        ("TOC1", "1", "Einleitung"), ("TOC1", "2", "Befunde"), ("TOC2", "2.1", "Nutzung"), ("TOC2", "2.2", "Wirkung"),
        ("TOC1", "3", "2024 im Rückblick"), ("TOC1", "4", "Literatur"), ("TOC1", "5", "Anhang: Methode der Literatursuche")]
    pages = [int(p) for _, (_, _, p) in toc]
    assert pages[:4] == [1, 1, 1, 1] and pages == sorted(pages) and pages[4] > 1  # geschätzt, bis Word aktualisiert
    assert r' TOC \o "1-3" \h \z \u ' in doc.replace("&quot;", '"')
    headings = [(s, t) for s, t in paras if s.startswith("Heading")]
    assert headings == [(s.replace("TOC", "Heading"), t) for s, (_, t, _) in toc]  # ohne Nummer im Text
    marks = re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"/>', doc)
    assert len(marks) == len(toc) and marks == re.findall(r'w:anchor="([^"]+)"', doc)
    assert files["word/styles.xml"].count("<w:numPr>") == 3 and 'w:pStyle w:val="Heading1"' in files["word/numbering.xml"]
    assert '<w:updateFields w:val="true"/>' in files["word/settings.xml"]
    footer = files["word/footer1.xml"]
    assert " PAGE " in footer and 'w:pStyle w:val="Footer"' in footer
    assert re.search(r'w:styleId="Footer">.*?<w:jc w:val="right"/>', files["word/styles.xml"], re.S)
    rel = re.search(r'<w:footerReference w:type="default" r:id="(\w+)"', doc).group(1)
    assert re.search(rf'Id="{rel}" Type="[^"]+/footer" Target="footer1.xml"', files["word/_rels/document.xml.rels"])


def test_word_notice_names_the_model_of_the_answer(client):
    """Antworten nennen das Modell, das geantwortet hat; fehlt die Angabe, das eingestellte Hauptmodell. Textstellen und
    Literaturlisten schreibt kein Sprachmodell: nur Seitenzahlen, ohne Vermerk, Nummern und Verzeichnis."""
    engine = client.app.state.engine
    chat = engine.store.create_chat("Frage?")
    engine.store.add_chat_message(chat, "user", "Frage?")
    plain = engine.store.add_chat_message(chat, "assistant", "Nur ein Satz.", meta={"model": "modell-x"})
    files = _word(client, "answer", plain)
    assert _paras(files["word/document.xml"]) == [
        ("Title", "Frage?"), ("", "Erstellt mit Zotivity (modell-x), Status: nur maschinell, ungeprüft."), ("", "Nur ein Satz.")]
    assert "numPr" not in files["word/styles.xml"] and "updateFields" not in files["word/settings.xml"]
    mid = _message(engine)
    assert f"Erstellt mit Zotivity ({engine.settings.llm.model})" in _word(client, "answer", mid)["word/document.xml"]
    files = _word(client, "sources", mid)
    doc = files["word/document.xml"]
    assert "Erstellt mit" not in doc and "PAGEREF" not in doc and "numPr" not in files["word/styles.xml"]
    assert ("Heading1", "[1] Müller 2024 – Chatbots als Gesprächspartner") in _paras(doc) and " PAGE " in files["word/footer1.xml"]


def test_heading_numbers_are_only_removed_when_they_count():
    from zotivity.exporting import blocks, strip_heading_numbers

    def cleaned(md: str) -> list[str]:
        heads = [b for b in blocks(md) if b.kind == "heading"]
        strip_heading_numbers(heads)
        return [b.text for b in heads]

    assert cleaned("## 1 Einleitung\n## 2 Befunde\n### 2.1 Nutzung\n## 4 Schluss") == \
        ["Einleitung", "Befunde", "Nutzung", "Schluss"]
    assert cleaned("## Einleitung\n## 3 Thesen\n## 2024 im Rückblick") == ["Einleitung", "3 Thesen", "2024 im Rückblick"]
    assert cleaned("## 12 Monate danach") == ["12 Monate danach"] and cleaned("## 1. Befund") == ["Befund"]


def test_skipped_heading_levels_are_closed(client):
    """# → ### ergäbe in Word „1.0.1“."""
    engine = client.app.state.engine
    chat = engine.store.create_chat("Frage?")
    mid = engine.store.add_chat_message(chat, "assistant", "# A\n\n### B\n\n### C\n\n# D", meta={"model": "m"})
    paras = _paras(_word(client, "answer", mid)["word/document.xml"])
    assert [(s, t.rsplit("|", 1)[0]) for s, t in paras if re.fullmatch(r"TOC\d", s)] == \
        [("TOC1", "1|A"), ("TOC2", "1.1|B"), ("TOC2", "1.2|C"), ("TOC1", "2|D")]


def test_markdown_tables_become_table_blocks():
    from zotivity.exporting import blocks

    b = blocks("Vorher\n| A | B \\| C | Zahl |\n|---|:---:|---:|\n| x | y | 3 |\n| z |\nNachher")
    assert [x.kind for x in b] == ["para", "table", "para"]
    t = b[1]
    assert t.head and t.rows == [["A", "B | C", "Zahl"], ["x", "y", "3"], ["z", "", ""]]
    assert t.align == ["left", "center", "right"]
    loose = blocks("| a | b |\n| c | d |")[0]  # ohne Trennzeile: kein Kopf
    assert not loose.head and loose.rows == [["a", "b"], ["c", "d"]] and loose.align == ["left", "left"]


def _tables(xml: str) -> list[list[list[str]]]:
    """Sichtbarer Text je Zelle, je Zeile, je Tabelle."""
    return [[["".join(re.findall(r"<w:t [^>]*>([^<]*)</w:t>", tc)) for tc in re.findall(r"<w:tc>.*?</w:tc>", tr, re.S)]
             for tr in re.findall(r"<w:tr>.*?</w:tr>", tbl, re.S)]
            for tbl in re.findall(r"<w:tbl>.*?</w:tbl>", xml, re.S)]


def test_word_tables_in_text_and_search_appendix(client):
    """Die Suchanfragen im Anhang und Tabellen im Text werden echte Word-Tabellen (Kopf fett und wiederholt, Zahlen
    rechtsbündig, Belege als Zotero-Feld in der Zelle) – nicht mehr ein Absatz mit den Strichen der Trennzeile."""
    engine = client.app.state.engine
    state = {"step": "written", "language": "de", "queries": ["chatbots jugend", "rat | hilfe"],
             "query_stats": [{"query": "chatbots jugend", "docs": 12, "unique": 3}],
             "outline": {"title": "Chatbots"},
             "sections": [{"text": "## Überblick\n\n| Studie | Befund |\n|---|---|\n| Müller [@ITEMA001, S. 2] | **Rat** |\n\n"
                                   "Danach Text.", "models": ["m"]}]}
    rid = engine.store.create_review("Chatbots", "Frage?", state)
    engine.store.put_review_docs(rid, [{"lib": "users/0", "item_key": "ITEMA001", "included": True}])
    doc = _word(client, "review", rid)["word/document.xml"]
    tables = _tables(doc)
    assert tables[0] == [["Studie", "Befund"], ["Müller (2024, S. 2)", "Rat"]]  # Name steht davor
    assert tables[1] == [["Suchanfrage", "gefundene Texte", "nur durch diese Anfrage"],
                         ["chatbots jugend", "12", "3"], ["rat / hilfe", "–", "–"]]
    assert "---" not in doc and "  ·  " not in doc
    first, appendix = re.findall(r"<w:tbl>.*?</w:tbl>", doc, re.S)
    assert "ADDIN ZOTERO_ITEM" in first and "<w:tblHeader/>" in first and re.search(r"<w:b/>.*?Studie", first)
    head, row = re.findall(r"<w:tr>.*?</w:tr>", appendix, re.S)[:2]
    assert head.count('<w:jc w:val="right"/>') == 2 and row.count('<w:jc w:val="right"/>') == 2
    widths = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"/>', appendix)]
    assert sum(widths) == 9072 and widths[0] > widths[2] >= 1000
    assert "</w:tbl><w:p/>" in doc  # Absatz nach jeder Tabelle
    txt = _get(client, "review", rid, "text").json()["text"]
    assert "chatbots jugend\t12\t3" in txt and "---" not in txt
    html = client.get(f"/api/export?kind=review&id={rid}&format=html")
    if html.status_code == 200:
        assert "<table" in html.text


def test_selftest_uses_existing_export_helpers():
    """Der Selbsttest im Installer ruft Hilfsfunktionen des Exports direkt auf – nach einer Umbenennung schlug er erst
    beim Bauen fehl (1.3.7: _STYLES_XML → _styles_xml). Hier fällt das schon in den Tests auf."""
    import inspect
    import re as _re

    from zotivity import exporting, selftest

    names = set(_re.findall(r"exporting\.(\w+)", inspect.getsource(selftest)))
    assert names and all(hasattr(exporting, n) for n in names), sorted(n for n in names if not hasattr(exporting, n))
