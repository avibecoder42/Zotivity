# Zotivity – Handbuch

## Überblick

Zotivity (vormals ZotLLM) ermöglicht umfassendes wissenschaftliches Arbeiten mit der eigenen Zotero-Bibliothek, auch mit Gruppenbibliotheken: von der Recherche in Fachdatenbanken über das Lesen und Befragen der Texte bis zum geprüften Forschungsstand. Es liest die PDFs und weiteren Texte, zerlegt sie in Abschnitte und macht sie nach Bedeutung und nach Stichworten durchsuchbar. Darauf bauen drei Arbeitsweisen auf:

- **Suchen** – eine schnelle Suchmaschine über alle Bibliotheken, ganz ohne Sprachmodell: Titel, Personen, Jahre, Schlagwörter, Abstracts und auf Wunsch der Volltext.
- **Fragen** – Fragen in eigenen Worten; das Sprachmodell antwortet nur aus den gefundenen Textstellen, und jede Aussage ist mit Quelle und Seite belegt.
- **Forschungsstand** – ein begleiteter Ablauf von der Suchstrategie über Auswertungsblätter je Text bis zur geprüften Synthese mit Literaturverzeichnis.

Davor kann die **Recherche** stehen: eine Literatursuche in Fachdatenbanken (PubMed, OpenAlex und weitere), mit Screening und Übergabe der ausgewählten Literatur in Zotero-Sammlungen.

Die Navigationsleiste links ist zweigeteilt. Ganz oben steht die **Anleitung**, darunter die Ansichten des aktiven **Projekts** in der Reihenfolge des Ablaufs: Projekt, Recherche, Korpora, Fragen und Forschungsstand – erst neue Literatur finden, dann festlegen, was gelesen wird, dann damit arbeiten. Unten stehen **Suchen**, **CSL-Editor**, **Index**, **Hilfe** und **Einstellungen**; sie gelten für alle Projekte. Über dem Menü zeigt die Projektkachel das aktive Projekt; ein Klick darauf (oder **Strg+P**) wechselt das Projekt.

Zotivity ist ein unabhängiges Projekt und steht in keiner Verbindung zu Zotero oder der Corporation for Digital Scholarship; „Zotero“ ist deren eingetragene Marke.

Die Statusleiste unten zeigt, ob Zotero erreichbar ist, welches Sprachmodell antwortet, welches Embedding-Modell sucht und wie viele Abschnitte durchsuchbar sind. Laufende Aufträge (Indexierung, Abgleich, Forschungsstand) erscheinen rechts mit Fortschritt; das × bricht sie ab.

Warnhinweise (braun hinterlegt) lassen sich mit dem × oben rechts ausblenden. Hinweise zum Zustand – etwa „Zotero ist nicht erreichbar“ – erscheinen nach dem nächsten Programmstart wieder; Hinweise zum Index erscheinen wieder, sobald sich die Lage ändert (z. B. ein anderes Embedding-Modell oder neue Texte).

### Der übliche Ablauf

Die **Anleitung**, der oberste Eintrag der Navigationsleiste, hat zwei Teile: zuerst die **Einrichtung** (einmal je Computer, siehe Kapitel Einrichtung), dann den **Arbeitsablauf** für jedes Vorhaben, mit Links in die Ansichten und dem Stand im aktiven Projekt:

1. **Projekt anlegen**
2. **Recherche** (optional) – wer schon eine Sammlung in Zotero hat, geht direkt zu Schritt 3
3. **Korpus anlegen und indexieren**
4. **Mit den Korpora arbeiten** – Fragen und Forschungsstand

### Tastenkürzel

- **Strg+1 … Strg+5** Projekt, Recherche, Korpora, Fragen, Forschungsstand
- **Strg+6** Suchen, **Strg+7** CSL-Editor, **Strg+8** Index, **Strg+,** Einstellungen, **F1** Hilfe
- **Strg+P** Projekt wechseln
- In der Recherche: **Alt+1 … Alt+9** wechselt den Reiter; im Screening siehe Kapitel Recherche
- Im Programmfenster: **Strg + Mausrad**, **Pinch** auf dem Touchpad oder **Strg +/−** vergrössert oder verkleinert die ganze Oberfläche, **Strg+0** setzt sie zurück
- **Esc** schliesst Menüs, Vorschauen und Dialoge
- In Eingabefeldern startet **Enter** die Suche bzw. sendet die Frage; **Umschalt+Enter** macht im Fragefeld eine neue Zeile.

> Zeigt eine Ansicht einmal einen Anzeigefehler, hilft **Neu laden** in der Fehlermeldung. Der Fehler wird im Protokoll festgehalten (Einstellungen → Programm & Daten → Protokolle).

### Seitenleisten

Die Leisten links und die rechten Fenster (Index, Recherche) lassen sich in der Breite verschieben: den Rand mit der Maus ziehen. Ein Doppelklick auf den Rand stellt die Standardbreite wieder her; mit dem Rand im Fokus ändern die Pfeiltasten ← → die Breite. Die gewählte Breite bleibt gespeichert. Rechte Fenster passen sich dem Bildschirm an, bis Sie sie ziehen.

### Breite und Zoom

Lesetexte und Formulare behalten eine lesbare Breite und stehen in der Mitte; Listen und Tabellen (etwa Pool oder Suche & Import) nutzen die ganze Breite, auf sehr breiten Bildschirmen bis zu einer Obergrenze. Die ganze Oberfläche lässt sich im Programmfenster unten rechts in der Statusleiste zoomen; der Wert bleibt über den Neustart.

### Programm schliessen

Schliessen des Fensters beendet Zotivity ganz. Läuft gerade eine Indexierung, ein Abgleich oder ein Forschungsstand, fragt Zotivity nach: Auf Wunsch läuft der Auftrag unsichtbar zu Ende, danach beendet sich das Programm selbst. Mit dem Zotero-Plugin startet Zotivity beim nächsten Start von Zotero bzw. bei einem Befehl aus Zotero wieder unsichtbar im Hintergrund und endet einige Minuten nach Zotero.

## Einrichtung

Die Einrichtung umfasst nur das Technische und geschieht einmal je Computer: Zotero, Sprachmodell, Embedding-Modell, auf Wunsch Schreibzugriff, Plugin und Schlüssel für Datenbanken. Beim ersten Start öffnet Zotivity die **Anleitung**; ihr erster Teil ist die Einrichtung, darunter folgt der Arbeitsablauf. Jeder Schritt lässt sich überspringen und nennt, wofür er nötig ist. Danach öffnet Zotivity immer das zuletzt offene Projekt in der zuletzt benutzten Ansicht, auch wenn Zotero gerade nicht läuft.

Die Checkliste steht zuoberst in der Anleitung und unter **Einstellungen → Einrichtung**. Ist alles Nötige eingerichtet, ist sie in der Anleitung eingeklappt (**Details** klappt sie auf). Fehlt später etwas, meldet das die Statusleiste oder die Stelle, die es braucht; fehlt ein Sprachmodell oder Embedding-Modell, klappt die Einrichtung in der Anleitung auf, und der Eintrag Anleitung trägt einen Punkt. Wie es mit der Arbeit weitergeht, zeigen die **Anleitung** und auf der Projektseite die Zeile **Nächster Schritt**.

### Zotero verbinden

Zotivity liest die Bibliothek über die lokale Schnittstelle von Zotero. Sie muss einmal eingeschaltet werden:

1. Zotero öffnen und **Bearbeiten → Einstellungen** wählen (macOS: Zotero → Einstellungen).
2. Den Bereich **Erweitert** öffnen.
3. Das Häkchen bei **„Anderen Anwendungen auf diesem Computer erlauben, mit Zotero zu kommunizieren“** setzen.

Zotero muss geöffnet sein, solange Zotivity abgleicht oder indexiert. Suchen, Fragen und Forschungsstand funktionieren danach auch bei geschlossenem Zotero – nur die Links nach Zotero brauchen ein laufendes Zotero. Die Zotero-Datenbank wird nie direkt gelesen oder verändert. Während Zotero startet, wartet Zotivity mit seinen Anfragen. Zeigt Zotero bei **Meine Bibliothek** dauerhaft „Lade Einträge“ und meldet Zotivity, die Schnittstelle antworte nicht, hilft ein Neustart von Zotero.

### Sprachmodell und API-Schlüssel

Unter **Einstellungen → Sprachmodelle** wählen Sie den Anbieter (Anthropic Claude, OpenAI, Google Gemini, DeepSeek, Mistral, Ollama lokal oder ein OpenAI-kompatibler Server) und tragen den API-Schlüssel ein. Der Schlüssel wird verschlüsselt im Anmeldeinformationsspeicher von Windows abgelegt und nie im Klartext angezeigt oder in Dateien geschrieben. Bei Mistral lässt sich die Server-Adresse ändern: `https://api.eu.mistral.ai` verarbeitet in der EU, mit 10 % Aufschlag und nicht für alle Modelle.

Es gibt zwei Rollen:

- Das **Hauptmodell** schreibt Antworten, Gliederung und Text des Forschungsstands – hier lohnt sich ein starkes Modell.
- Das **Hilfsmodell** formuliert Suchanfragen und trifft die Vorauswahl der Texte – es darf günstig und schnell sein.

**Denktiefe** bestimmt, wie gründlich das Modell vor der Antwort „nachdenkt“. Höher ist besser bei schwierigen Fragen, aber langsamer und teurer. Lehnt ein OpenAI-kompatibler Server einen Wert ab (der Hochschulserver z. B. „mittel“), nimmt Zotivity den nächsten erlaubten – zuerst höher, sonst tiefer –, merkt sich das je Server und Modell und zeigt es unter dem Feld an; abgelehnte Werte bietet die Auswahl nicht mehr an. **Verbindung testen** schickt eine kurze Probeanfrage.

### Empfehlungen, Kosten und Output-Limit

Bei jedem Anbieter zeigt Zotivity ein **empfohlenes** Haupt- und Hilfsmodell mit Denktiefe und einer kurzen Begründung; **Empfehlung übernehmen** stellt beides ein. Die Empfehlungen stützen sich auf Benchmarks (z. B. FACTS Grounding für belegtreues Schreiben), die Preise der Anbieter und Erfahrungen mit Zotivity und werden von Hand geprüft. Wird ein Modell abgeschaltet, warnt Zotivity mit dem Datum und bietet den Nachfolger an.

**Preise:** Zotivity kennt die Preise der gängigen Modelle (USD je 1 Mio. Token, auch für gelesenen Cache) aus den **Modell-Infos** – einer Datei im Zotivity-Repository auf GitHub, die wöchentlich aus der öffentlichen Preisliste von LiteLLM nachgeführt wird. Beim Start holt Zotivity sie höchstens einmal am Tag; abschalten oder von Hand abrufen unter Einstellungen → Sprachmodelle → **Preise, Grenzen und Empfehlungen**. Eigene Preise beim Modell gehen vor, etwa für einen Hochschulserver oder in CHF.

**Zwischenspeicher (Cache):** Kommt derselbe lange Anfang einer Anfrage gleich wieder, lesen die Anbieter ihn günstiger aus dem Zwischenspeicher. Claude verrechnet dafür das erste Schreiben teurer (das 1,25-Fache der Eingabe); Zotivity rechnet das mit und lässt Claude nur dort zwischenspeichern, wo es sich lohnt: beim Schreiben des Forschungsstands (alle Auswertungsblätter für jeden Abschnitt) und beim Fragen mit ganzen Texten.

**Kosten (Schätzung):** Die Kachel unter Einstellungen → Sprachmodelle zeigt die geschätzten Kosten für diese Sitzung, diese Woche, diesen Monat und gesamt, dazu je Modell Aufrufe und Token (beim Output, soweit der Anbieter es meldet, den Anteil fürs Denken; beim Input zeigt der Tooltip, wie viel aus dem Zwischenspeicher gelesen und hineingeschrieben wurde). Die Statusleiste zeigt die Kosten der Sitzung; ein Klick führt zur Kachel. **Ab heute neu zählen** lässt „Gesamt“ neu beginnen, gelöscht wird nichts. Gerechnet wird mit dem Preis zum Zeitpunkt des Aufrufs; war damals keiner bekannt, mit dem heutigen (markiert mit *). Alle Kosten sind Schätzungen – massgebend ist die Abrechnung beim Anbieter. Gespeichert werden nur Zahlen, keine Texte.

**Max. Output-Token** (Einstellungen → Experten → Sprachmodell) steht auf **Automatisch**. Das Denken des Modells zählt bei allen Anbietern zum Output-Limit: Ist es zu klein, denkt das Modell das Limit auf, und Abschnitte bleiben leer. „Automatisch“ nimmt das Maximum des Modells (höchstens 64 000 Token, unbekannt 16 000), lernt aus den letzten Aufrufen, wie viel es beim Forschungsstand denkt, und verkleinert, wenn ein Server weniger erlaubt. Ein hohes Limit kostet nichts extra – abgerechnet wird nur, was das Modell tatsächlich denkt und schreibt. Eine feste Zahl gilt als harte Obergrenze. Fehlt ein Abschnitt, weil das Denken das Limit aufgebraucht hat, sagt die Prüfung das und nennt, was hilft.

### Embedding-Modell

Das Embedding-Modell wandelt Textabschnitte in Vektoren um, damit nach Bedeutung gesucht werden kann – auch sprachübergreifend (eine deutsche Frage findet englische Texte). Standard ist **Eingebaut**: Zotivity führt das Modell selbst aus (mit llama.cpp, derselben Technik, die Ollama nutzt), ohne zusätzliche Installation. Die Texte verlassen den Rechner nicht. Vorausgewählt ist **bge-m3**; wie alle Modelle wird es erst per Knopf heruntergeladen (ca. 0,6 GB).

Weiterhin wählbar sind **Ollama** (falls schon installiert), Cloud-Modelle (OpenAI, Gemini – schneller, die Texte gehen dann aber an den Anbieter), ein OpenAI-kompatibler Server und Sentence-Transformers. Jedes Modell hat einen eigenen Index (siehe **Modell wechseln**); der bisherige bleibt erhalten, bis Sie ihn unter **Gespeicherte Indizes** löschen. Diese Karte ist zugeklappt und nennt Anzahl, Platzbedarf und den aktiven Index; aufgeklappt zeigt sie je Modell die Modellgrösse, die Dimensionen, die Zahl der Abschnitte und den Platzbedarf der Vektoren.

### Modellkatalog: Auswahl, Download, Kurztest

Unter **Einstellungen → Embedding → Eingebaut** stehen im Alltag nur zwei Dinge: das aktive Modell und die **Installierten Modelle** (heruntergeladene, gerade ladende und eigene Modelle) mit Grösse, Zeit für 100 Seiten, Index und Aktionen. Alle weiteren Modelle öffnet **Modell hinzufügen …** in einem Dialog mit zwei Reitern: **Katalog** und **Nach Namen suchen**. Ist noch nichts heruntergeladen, schlägt die Karte das empfohlene Modell mit einem Download-Knopf vor. Selten Gebrauchtes – CPU-Threads, Parallelität, Entladen und der zentrale Modellkatalog – steht zugeklappt unter **Erweitert**.

Der **Katalog** enthält geprüfte Modelle, gruppiert nach *Empfohlen*, *Schnell*, *Alternativen*, *Gross* und *Fachmodelle*. Jede Zeile zeigt Stärken und die Fächer, für die das Modell besonders passt, Sprachen, Textlänge, die Wertung im mehrsprachigen MTEB-Test, die Lizenz, die Download-Grösse mit Arbeitsspeicher, die **Zeit für 100 Seiten** auf diesem Rechner und den Platzbedarf des Index für Ihre Bibliothek. **Details** (bei heruntergeladenen Modellen **Details und Präfixe**) unter dem Namen klappt Präfixe, Pooling, Datei und Messwerte auf; zu Beginn ist alles zugeklappt.

- **Herunterladen** lädt die Datei mit Fortschrittsanzeige in den lokalen Datenordner (nie in einen Cloud-Ordner) und prüft ihre Prüfsumme. Abbrechen ist jederzeit möglich; **Fortsetzen** lädt nur den Rest.
- Danach misst ein **Kurztest** (10–60 Sekunden) Tempo und Arbeitsspeicher und prüft mit deutschen und englischen Testfragen, ob das Modell die richtigen Stellen findet. Aus „geschätzt“ wird „gemessen“; die Schätzungen der übrigen Modelle richten sich danach. Vor dem ersten Kurztest beruhen sie auf einem kurzen Rechentest und den Messwerten des Referenzrechners.
- **Verwenden** macht das Modell zum aktiven Embedding-Modell. Gibt es schon einen Index desselben Modells aus Ollama, bietet Zotivity an, ihn zu übernehmen: 24 Stichproben werden neu eingebettet und verglichen; stimmen die Vektoren überein, entfällt das Neu-Einbetten der ganzen Bibliothek. Die Rückmeldung nennt gleich, was der übernommene Index nicht enthält – etwa Texte, die zuletzt mit einem anderen Modell indexiert wurden –, und bietet an, nur diese einzubetten.
- **Präfixe** stehen vor jedem Text, bevor er eingebettet wird; viele Modelle unterscheiden so Suchanfrage und Textstelle. Bei heruntergeladenen Modellen lassen sie sich in den Details ändern (bei eigenen Modellen auch das Pooling); **Standard wiederherstellen** setzt die geprüften Werte des Katalogs zurück. Geänderte Präfixe ergeben einen eigenen Index – der bisherige bleibt unter **Gespeicherte Indizes** erhalten. Beim aktiven Modell erklärt Zotivity danach wie bei einem Modellwechsel, was einzubetten ist.
- Über **⋯** lassen sich die Modelldatei löschen, die Modellbeschreibung öffnen und ein abgebrochener Download verwerfen. Den Index eines Modells löschen Sie getrennt unter **Gespeicherte Indizes**.
- Modelle mit wählbarer **Vektorlänge** (z. B. EmbeddingGemma 2) bieten in der Detailansicht kürzere Vektoren an: kleinerer Index, etwas ungenauer.

Für die meisten Bibliotheken – auch in den Geistes- und Sozialwissenschaften mit deutsch- und englischsprachiger Literatur – sind mehrsprachige Allzweckmodelle die beste Wahl. Fachmodelle gibt es meist nur auf Englisch (z. B. MedEmbed für Medizin). Grosse Modelle wie Qwen3-Embedding 4B finden am genauesten, sind ohne Grafikkarte aber sehr langsam. Auf Rechnern ohne AVX2 (ältere oder günstige Prozessoren) läuft die eingebaute Laufzeit ebenfalls, nur langsamer; dort eignen sich die schnellen Modelle.

Der Katalog wird mit Zotivity geliefert und mit jeder Version erneuert. Unter **Erweitert → Zentraler Modellkatalog** lässt sich zusätzlich die Adresse eines zentralen Katalogs eintragen (später die Datei im GitHub-Repository von Zotivity): Er wird beim Start geladen und nur übernommen, wenn er neuer ist.

### Modell nach Namen suchen

Weitere Embedding-Modelle im GGUF-Format sucht der Reiter **Nach Namen suchen** (im Dialog **Modell hinzufügen …**) auf Hugging Face, z. B. „e5“, „gte“ oder „granite-embedding“; auch eine eingefügte Adresse von Hugging Face funktioniert. Die Treffer zeigen Bauweise (ob llama.cpp sie als Embedding-Modell ausführen kann), Grösse, Lizenz, Downloads und Datum. **Auswählen** öffnet die Dateivarianten (Q8_0 empfohlen) und schlägt Präfixe und Pooling aus der Beschreibung des Originalmodells vor. Das Modell erscheint dann unter **Eigene Modelle**, als „nicht geprüft“ markiert – der Kurztest nach dem Download zeigt, ob die Suche damit funktioniert. Modelle, die eine Anmeldung bei Hugging Face verlangen, werden nicht unterstützt.

### Modelle vergleichen und Modell je Projekt

**Modelle vergleichen …** (bei den gespeicherten Indizes, sobald zwei Modelle einen Index haben) stellt in einem Dialog dieselbe Frage an zwei Modelle mit Index (reine Bedeutungssuche) und zeigt die Treffer nebeneinander; Texte, die beide finden, sind hervorgehoben. So lässt sich am eigenen Bestand entscheiden, welches Modell besser passt.

Im Dialog **Projekt bearbeiten** kann ein Projekt ein eigenes Embedding-Modell bekommen. Beim Öffnen des Projekts schaltet Zotivity dann auf dieses Modell um; jedes Modell behält seinen eigenen Index, und fehlen dem Modell noch Texte, bietet Zotivity das Einbetten an (siehe unten).

### Modell wechseln

Die Vektoren eines Modells passen nur zu diesem Modell – darum hat jedes Modell seinen eigenen Index. Nach einem Wechsel werden die Texte **nicht neu gelesen**: Der gelesene Text und seine Abschnitte bleiben, sie müssen nur für das neue Modell **eingebettet** werden (zum Begriff siehe **Index → Indexieren = Lesen + Einbetten**). Das geht deutlich schneller als eine erste Indexierung.

- Direkt nach dem Wechsel fragt Zotivity einmal, ob die Texte gleich eingebettet werden sollen, und nennt die Zahl der Texte und Abschnitte und die geschätzte Dauer. **Jetzt einbetten** bettet nur ein – es wird nichts neu gelesen und nichts mit Zotero abgeglichen; **Später** schliesst den Dialog. Derselbe Wechsel wird nicht ein zweites Mal gemeldet.
- Bis dahin gelten diese Texte als **einzubetten**: Sie sind gelesen, aber mit dem neuen Modell noch nicht durchsuchbar. **Indexiert** heisst immer: mit dem aktiven Modell durchsuchbar. Die Bedeutungssuche findet einzubettende Texte noch nicht, die Stichwortsuche schon.
- Fragen und Forschungsstand zeigen in dieser Zeit einen Hinweis „Mit … sind erst … von … Texten durchsuchbar“ mit **Jetzt einbetten** und **Zurück zu …** (dem Modell mit dem bisher grössten Index).
- Unter **Gespeicherte Indizes** wechselt **Verwenden** sofort zu einem Modell zurück, dessen Index vorhanden ist – samt seinen Präfixen.
- Neue Texte, die nach dem Wechsel dazukommen, liest und bettet die nächste Indexierung wie gewohnt ein; dabei werden auch die einzubettenden Texte mit erledigt.
- **Wechsel während einer Indexierung**: Der laufende Lauf endet nach dem aktuellen Paket von Abschnitten mit dem Ergebnis „Modell gewechselt“. Bereits Verarbeitetes bleibt erhalten, und kein Vektor landet im Index des falschen Modells. Läufe in der Warteschlange arbeiten mit dem neuen Modell; im Bericht setzt **Mit dem neuen Modell weitermachen** den Lauf fort. Während ein Lauf arbeitet, weist **Einstellungen → Embedding** darauf hin.

### Schreibzugriff und Zotero-Plugin

Beide sind optional.

- **Schreibzugriff** braucht Zotivity, um Auswertungsblätter als Notizen an Einträgen zu speichern und für den Forschungsstand Sammlungen anzulegen. Nach **Schreibzugriff freigeben** fragt Zotero in einem eigenen Dialog nach. Wählen Sie dort **„Entscheidung merken“**, sonst gilt die Freigabe nur bis zum nächsten Neustart. Liegt der Dialog hinter anderen Fenstern, in der Taskleiste auf Zotero klicken.
- Das **Zotero-Plugin** ergänzt Zotero um das Rechtsklick-Menü „Zotivity“ (Indexieren, Fragen, Forschungsstand für Sammlungen und Einträge) und startet Zotivity zusammen mit Zotero. Installation: **Einstellungen → Zotero und Export → Plugin speichern**, dann in Zotero **Werkzeuge → Plugins → Zahnrad → Plugin aus Datei installieren**. Für die Volltextsuche braucht es das Plugin ab Version 1.3.1: Erst damit sucht Zotero selbst mit. Fehlt es oder ist es älter, weist Zotivity vor der Suche darauf hin.
- **Ausgewählte Einträge indexieren** (Rechtsklick in Zotero) indexiert genau diese Einträge, nicht die übrigen Texte der Korpora. Ist ein Eintrag in keinem Wissenskorpus, fragt Zotivity, wohin er gehört: einen bestehenden Korpus wählen (der Eintrag wird dort aufgenommen), **Neuer Korpus …** anlegen oder **Ohne Korpus indexieren**. Ohne Korpus lässt sich ein Eintrag bei Fragen und im Forschungsstand nicht auswählen – nur in Zotero über Rechtsklick → Zotivity → „Fragen zu ausgewählten Einträgen …“. Die Meldung in Zotero nennt die Korpora, in denen die Einträge liegen. Plugin ab Version 1.3.6; ältere Plugins zeigt die Einrichtung als veraltet an.
- **Fragen zu ausgewählten Einträgen** (Rechtsklick in Zotero) öffnet „Fragen“ mit genau diesen Einträgen. Hat einer davon keinen Volltext im Index, steht über dem Eingabefeld ein Hinweis: Von diesen Einträgen kennt Zotivity nur Titel und Abstract. Der Hinweis nennt den Grund (noch nicht indexiert, PDF ohne lesbaren Text, keine PDF in Zotero). **Jetzt indexieren** liest genau diese Einträge – gehören sie zu keinem Korpus, fragt Zotivity zuerst, wohin – und liest auch PDFs nochmals, bei denen das Lesen früher scheiterte. **Volltext suchen** sucht für Einträge ohne PDF wie unter Index → **Ohne PDF (nur Angaben)**. Sobald die Texte gelesen sind, verschwindet der Hinweis. Fragst du trotzdem, steht bei der Antwort „Nur Titel und Abstract“.

## Projekte

Ein Projekt bündelt Korpora, Chats und Forschungsstände zu einem Vorhaben, z. B. einer Masterarbeit oder einem Artikel. Alles wird laufend gespeichert; es gibt kein „Speichern“.

Die Ansicht **Projekt** zeigt links alle Projekte untereinander; oben stehen **Neues Projekt** und **Importieren**. Bei vielen Projekten scrollt die Liste für sich. Ein Klick öffnet ein Projekt; es wird hervorgehoben, die Reihenfolge bleibt. Die Reihenfolge lässt sich von Hand ändern: eine Kachel mit der Maus nach oben oder unten ziehen (eine Linie zeigt, wo sie landet; am Rand scrollt die Liste mit), oder im Menü **⋯** **Nach oben** bzw. **Nach unten** wählen. Neue Projekte kommen ans Ende. Rechts steht die Übersicht des aktiven Projekts: seine Korpora mit Indexierstand, die letzten Fragen und die Forschungsstände.

- **Neues Projekt** legt ein leeres Projekt an (Name, Beschreibung, Farbe).
- Das Menü **⋯** auf einer Projektkachel bietet Bearbeiten, Nach oben/unten, Als Datei exportieren, Duplizieren, Archivieren und Löschen.
- **Als Datei exportieren** speichert das Projekt als `.zoty`-Datei (`.zllm`-Dateien früherer Versionen lassen sich weiter importieren) – mit Korpus-Definitionen, Chats, Forschungsständen und Auswertungsblättern, aber ohne Index. So lässt sich ein Projekt sichern oder auf einen anderen Rechner bringen. **Importieren** lädt eine solche Datei; fehlende Sammlungen werden gemeldet.
- Forschungsstände nehmen die **PDF-Seiten ihrer Belege** mit: Am Ziel öffnet ein Beleg die richtige Seite in Zotero, auch bevor die Texte dort indexiert sind – sofern es dieselbe PDF-Datei ist. Zum Anklicken der Belege braucht es weder Index noch Embedding-Modell. Zotivity muss die Bibliotheken aber einmal mit Zotero abgleichen, und die Einträge müssen im eigenen Zotero vorhanden sein: Bei Gruppen genügt die Mitgliedschaft; Einträge aus «Meine Bibliothek» findet nur dieselbe Person auf einem anderen Rechner.
- Ein Korpus kann zu mehreren Projekten gehören. Beim Löschen eines Projekts bleiben Korpora, die auch anderswo verwendet werden, erhalten.

### Archiv

**Archivieren** (Menü **⋯** oder Knopf in der Projektübersicht) räumt abgeschlossene Projekte weg, ohne etwas zu löschen: Das Projekt verschwindet aus der Liste und aus dem Projektumschalter und liegt unten in der Projektspalte unter **Archiv** (aufklappbar). Ein Klick auf ein archiviertes Projekt zeigt **Aus dem Archiv holen**, **Zurückholen und öffnen**, **Als Datei exportieren** und **Löschen**. Archivierte Projekte lassen sich erst nach dem Zurückholen öffnen. Mindestens ein Projekt bleibt immer offen.

## Wissenskorpora

Ein Wissenskorpus legt fest, welche Texte aus Zotero durchsucht werden. Er besteht aus Sammlungen (jeweils mit allen Untersammlungen), ganzen Bibliotheken oder einzelnen Einträgen – aus der eigenen Bibliothek und aus Gruppen.

### Korpus anlegen und bearbeiten

1. **Korpora → Neuer Korpus** wählen und einen Namen eingeben.
2. In der Liste **Zotero-Bibliothek** die gewünschten Sammlungen anhaken. Eine angehakte Sammlung schliesst ihre Untersammlungen ein; diese erscheinen dann ebenfalls markiert.
3. **Korpus anlegen** bzw. **Speichern**.

Die Sammlungsliste scrollt in einem eigenen Bereich; Kopf und Suchfeld bleiben stehen. Die eigene Bibliothek und die Gruppen sind farblich unterschieden: Bibliothekstitel und die Überschriften „Eigene Bibliothek“ und „Gruppen“ tragen einen farbigen Balken. Das Suchfeld filtert die Sammlungen nach Namen; **Alle aufklappen/zuklappen** und **Aktualisieren** stehen oben rechts.

Einzelne Einträge kommen über die Ansicht **Suchen** in einen Korpus (**In Korpus aufnehmen**). Sie erscheinen als gestrichelte Chips über der Sammlungsliste.

Das **⋯** neben einem Korpus in der linken Liste bietet **Aus diesem Projekt entfernen** (der Korpus bleibt bestehen und steht dann unter „Weitere Korpora“), **Indexieren** und **Korpus löschen …**. Beim Löschen fragt ein kleiner Dialog nach; dort lässt sich der Korpus stattdessen auch nur aus dem Projekt entfernen.

### Die Kennzahlen

Unter den gewählten Quellen zeigt Zotivity – schon vor dem Indexieren:

- **Einträge** – Zotero-Einträge in der Auswahl (ohne Notizen).
- **Texte (PDF u. a.)** – Dateien mit Text, die indexiert werden können. Sie verteilen sich vollständig auf die nächsten vier Zahlen: Texte = indexiert + einzubetten + offen + ohne Text / Fehler.
- **indexiert** – mit dem aktiven Embedding-Modell durchsuchbar. Der Zusatz **davon … zu aktualisieren** nennt indexierte Texte, die der nächste Lauf neu einliest, etwa für genauere Seitenzahlen nach einem Update oder weil sich die Datei geändert hat; bis dahin sind sie mit dem bisherigen Text durchsuchbar.
- **einzubetten** – gelesen, aber für das aktive Embedding-Modell noch nicht eingebettet (nach einem Modellwechsel). Der Hinweis darunter bietet **Jetzt einbetten** an.
- **offen** – mit dem aktiven Modell noch nicht durchsuchbar; der nächste Lauf liest sie. Das sind neue Texte, aber auch früher gelesene, denen die Vektoren des aktiven Modells fehlen und die ohnehin neu gelesen werden.
- **ohne Text / Fehler** – z. B. Scans ohne Textebene.
- **Abschnitte durchsuchbar** – Textabschnitte, die mit dem aktiven Embedding-Modell gefunden werden.

Für eine Bibliothek, die noch nie abgeglichen wurde, steht „–“ und der Hinweis **Jetzt abgleichen**: Der Abgleich liest die Metadaten aus Zotero, danach erscheinen die Zahlen.

Über die Knöpfe unten lässt sich der Korpus direkt indexieren, befragen, für einen Forschungsstand verwenden oder seine Texte im Index ansehen.

## Index

Die Ansicht **Index** gilt für alle Projekte. Hier werden die Texte aller Korpora eingelesen und durchsuchbar gemacht – auch von Korpora anderer Projekte und von Korpora, die zu keinem Projekt mehr gehören («Aus diesem Projekt entfernen» löscht einen Korpus nicht; löschen lässt er sich unter **Korpora → Weitere Korpora → ⋯**). Die Karte **Zustand des Index (alle Korpora)** zählt deshalb alle Korpora zusammen, jeden Text einmal. Die Tabelle **Korpora (alle Projekte)** zeigt oben die Korpora des aktiven Projekts («Dieses Projekt») und darunter die übrigen («Andere Korpora», jeweils mit ihrem Projekt bzw. «in keinem Projekt»).

### Indexieren = Lesen + Einbetten

Indexieren besteht aus zwei Schritten:

1. **Lesen** – Zotivity holt den Text aus der Datei, erkennt die Seitenzahlen und zerlegt den Text in Abschnitte. Ab hier findet die Stichwortsuche den Text.
2. **Einbetten** – das Embedding-Modell rechnet jeden Abschnitt in einen Vektor um, eine Liste von Zahlen, die die Bedeutung abbildet. Erst dann findet die Bedeutungssuche den Abschnitt, auch sprachübergreifend.

Die Vektoren gehören zum jeweiligen Modell. Nach einem Modellwechsel ist deshalb nur Schritt 2 nötig („einbetten“); ein Text, der nur neu gelesen werden muss, bleibt mit seinen bisherigen Vektoren durchsuchbar („zu aktualisieren“).

### Indexieren

**Alle Korpora indexieren** gleicht zuerst die Metadaten mit Zotero ab und liest dann alle neuen und geänderten Texte. Bereits eingelesene Texte werden nicht erneut verarbeitet; geänderte Dateien erkennt Zotivity an ihrer Prüfsumme. **Vollständig abgleichen** lädt alle Metadaten neu (sonst geschieht das automatisch wöchentlich).

Beim Lesen bestimmt Zotivity die **gedruckten Seitenzahlen** aus Kopf- und Fusszeilen (Jahrgang, Jahr und Heftnummer werden dabei herausgefiltert, die Seitenspanne aus Zotero dient als Gegenprobe) und merkt sich, wo innerhalb eines Abschnitts eine neue Seite beginnt. Findet sich keine Zählung, gilt die Quelle als „ohne Seitenzahlen“ (o. S.).

Ganz oben steht immer der **Zustand des Index** über alle Korpora: das aktive Embedding-Modell, Texte, indexiert (mit dem Zusatz „davon … zu aktualisieren“), einzubetten, offen, Probleme und durchsuchbare Abschnitte, dazu wann zuletzt geprüft wurde und wann die nächste automatische Prüfung ansteht. Texte = indexiert + einzubetten + offen + Probleme. Der Knopf sagt, was ein Lauf tut, z. B. **Indexieren: 9 lesen · 44 neu einlesen · 2 einbetten** – ein Lauf erledigt alles auf einmal. Fehlen nur Vektoren, bettet **Nur einbetten** (bzw. **… für … einbetten**) mit der geschätzten Dauer ein, ohne etwas neu zu lesen. Die Tabelle **Korpora** zeigt dieselben Zahlen je Korpus, „zu aktualisieren“ als kleines Symbol neben der Zahl der indexierten Texte; sie wird zusammen mit dem Zustand nachgeladen, auch nach einem Abgleich im Hintergrund. Bei mehr als zehn Korpora scrollt sie in sich, statt die Seite zu verlängern.

Rechts listet **Texte im Korpus** die Texte des gewählten Korpus nach Stand: indexiert, einzubetten, zu aktualisieren, offen und Probleme. Die Liste lädt nach jedem Abgleich mit Zotero und nach jeder Indexierung neu, auch wenn der Abgleich im Hintergrund lief; neu in Zotero aufgenommene Einträge erscheinen so von selbst unter **Offen**. Der Pfeil **Neu laden** oben holt die Liste jederzeit von Hand.

Während eines Laufs zeigt die Karte **Laufende Indexierung** oben einen Fortschrittsring mit Prozent, das Embedding-Modell und die **geschätzte Restzeit** („noch ca. …“). Sie beruht auf dem Tempo dieses Laufs und wird nach den ersten Texten genauer; solange ein Teil noch nicht abschätzbar ist, steht „noch mindestens …“. Darunter folgen „Text … von …“ (wie viele zu lesen und wie viele nur einzubetten sind), der aktuelle Text mit Seiten- und Abschnittsfortschritt, die nächsten Texte dieses Laufs und die zuletzt fertigen Texte. Derselbe Ring mit Prozent und Restzeit steht in der Statusleiste. Drei Zählungen sind zu unterscheiden:

- **in diesem Lauf eingebettet** – Abschnitte, die dieser Lauf verarbeitet hat;
- **… von … Abschnitten aller Korpora durchsuchbar** – alle Abschnitte im Index, die mit dem aktiven Modell durchsuchbar sind, auch aus früheren Läufen; dieselbe Zahl steht in der Statusleiste. Sie ist darum meist grösser als die Zahl dieses Laufs;
- **… von … Abschnitten dieses Texts** (unter dem aktuellen Text) – nur der Fortschritt des Texts, der gerade eingebettet wird.

Wie lange 100 Seiten dauern, zeigt der Modellkatalog unter **Einstellungen → Embedding**. Sie können Zotivity währenddessen weiter benutzen. Ein Abbruch verliert höchstens den laufenden Text; der nächste Lauf macht dort weiter.

### Warteschlange

Starten Sie eine Indexierung, während schon eine läuft – etwa **Indexieren** bei einem Korpus, **Nur einbetten**, **Alle Korpora indexieren** oder über das Rechtsklick-Menü in Zotero –, kommt sie in die **Warteschlange**, statt abgelehnt zu werden. Die Karte **Warteschlange** unter „Laufende Indexierung“ zeigt je Auftrag die Art (Indexieren, Nur einbetten, Fehlerhafte Texte erneut versuchen …), den Korpus und seine Projekte, was dort gerade offen ist, und seit wann der Auftrag wartet.

- Mit den Pfeilen ändern Sie die Reihenfolge; der Papierkorb entfernt einen Auftrag.
- Die Läufe starten nacheinander, sobald der laufende fertig ist. **Abbrechen** beendet nur den laufenden Lauf; danach kommt der nächste an die Reihe.
- Ein Auftrag, der schon wartet, wird nicht doppelt aufgenommen. Die Statusleiste zeigt, wie viele Läufe warten.
- Solange Läufe warten, pausiert die automatische Prüfung. Die Warteschlange gilt bis zum Beenden von Zotivity.

### Nach dem Lauf: Bericht und Verlauf

Ist ein Lauf beendet, meldet Zotivity das Ergebnis – auch wenn Sie gerade in einer anderen Ansicht arbeiten („Anzeigen“ führt zum Index). Die Live-Ansicht weicht dem Bericht **Letzter Lauf**: Ergebnis (fertig, fertig mit Problemen, Etappe beendet, Modell gewechselt, abgebrochen oder Fehler), Zeitpunkt, Dauer, Auslöser (von Hand oder automatisch) und die Kennzahlen. Je nach Ergebnis gibt es **Probleme ansehen**, **Jetzt weitermachen**, **Mit dem neuen Modell weitermachen**, **Fortsetzen** oder **Erneut starten**. Unter **Verarbeitete Texte** stehen alle Texte des Laufs (anklickbar nach Zotero), darunter das Protokoll. Das × blendet den Bericht aus.

Der **Verlauf der Läufe** speichert die letzten Läufe dauerhaft im Index – so sehen Sie auch nach einem Neustart, was etwa nachts in Etappen geschah. Er zeigt die fünf neuesten auf einen Blick, ältere per Scrollen. Ein Klick auf eine Zeile zeigt deren Bericht. Automatische Prüfungen, bei denen nichts zu tun war, erscheinen nicht im Verlauf; sie aktualisieren nur „zuletzt geprüft“.

### Texte eines Korpus

Rechts steht immer der in der Tabelle **Korpora** gewählte Korpus (sein Name oben in der Spalte). Vorgewählt ist der Korpus des aktiven Projekts, dessen Texte zuletzt gelesen oder eingebettet wurden; ein angeklickter Korpus bleibt gewählt, bis Sie das Projekt wechseln. Die Spalte zeigt die Texte dieses Korpus in Gruppen: **In Arbeit** (der Text, der gerade gelesen oder eingebettet wird, mit Fortschritt), **Indexiert** (mit dem aktiven Modell durchsuchbar; mit Titel, Autor/in, Jahr, Seiten und Abschnitten), **Einzubetten** (gelesen, für das aktive Modell noch nicht eingebettet), **Zu aktualisieren** (durchsuchbar, wird beim nächsten Lauf neu gelesen), **Offen** (wird beim nächsten Lauf gelesen; früher gelesene Texte sind mit „früher gelesen, wird neu gelesen“ markiert) und **Probleme** (mit der Fehlermeldung). Während einer Indexierung wird die Spalte laufend aktualisiert („live“); ein Text erscheint erst unter „Indexiert“, wenn er fertig eingebettet ist. Ein Klick auf einen Titel zeigt den Eintrag in Zotero, das PDF-Symbol öffnet die Datei. Das Filterfeld sucht in Titel, Personen und Jahr.

### Texte ohne PDF: Volltexte suchen

Ganz unten in der Spalte steht **Ohne PDF (nur Angaben)**: Einträge des Korpus ohne PDF oder andere lesbare Datei. Im Index stehen sie nur mit Titel und Abstract. **Volltexte suchen** sucht für sie dasselbe wie die Recherche unter **Volltexte**: Zuerst ergänzt Zotivity eine fehlende DOI (über OpenAlex, sonst Crossref oder DataCite) und trägt sie in Zotero ein. Dann lässt es Zotero selbst suchen, wie mit «Volltext finden» – das erreicht Verlagsfassungen über den Hochschulzugang (VPN) und braucht das Zotivity-Plugin. Zuletzt holt es freie Fassungen (OpenAlex – auch andere Fassungen desselben Titels und Seiten in Repositorien –, Semantic Scholar, Europe PMC, arXiv, ERIC) und prüft jede: wirklich eine PDF, Titel oder DOI auf den ersten Seiten. Bezahlschranken und Bot-Schutz werden nicht umgangen.

Gefundene PDFs hängen danach in Zotero am Eintrag. Ein kurzer Abgleich am Ende holt sie nach Zotivity; sie stehen dann unter **Offen** und werden beim nächsten Indexierlauf gelesen. Bei den übrigen Einträgen steht der Grund (etwa «Zotero: nichts gefunden; keine freie Fassung bekannt»). **Nochmals suchen** versucht sie erneut, etwa mit eingeschaltetem VPN oder nachdem Sie in Zotero eine DOI eingetragen haben. Zum Eintragen der DOI und Anhängen der PDFs braucht Zotivity die Schreibfreigabe in Zotero; fehlt sie, fragt Zotero beim ersten Mal nach. Während einer Indexierung ist die Suche nicht möglich. Verlangt eine Quelle eine Bot-Prüfung oder einen Login, steht der Eintrag unter **Selbst holen** (siehe Recherche → Volltexte).

### Dubletten

Liegt dasselbe Werk mehrfach in Zotero – etwa in «Meine Bibliothek» und in einer Gruppe, oder als nicht zusammengeführte Dublette –, verwendet Zotivity je Werk nur eine Kopie. Erkannt wird das an der DOI (Feld DOI oder «DOI: …» im Feld Extra), sonst an Titel, Erstautor/in und Jahr. Kurze Titel wie «Editorial» werden nur über die DOI zusammengefasst, Einträge mit verschiedenen DOIs nie (meist verschiedene Fassungen, z. B. Preprint und Artikel). Steckt derselbe Eintrag in mehreren Sammlungen, ist das keine Dublette – er ist ohnehin nur einmal im Index.

- **Vor dem Indexieren**: Starten Sie einen Lauf von Hand und liegen im Umfang neue Dubletten, fragt Zotivity vorher nach – nie während des Laufs. Je Werk sehen Sie die Kopien mit Bibliothek, Sammlungen und ob ihr Text gelesen ist bzw. Seitenzahlen erkannt sind. Vorgewählt ist die Kopie aus dem Korpus, sofern sie gleichwertig ist; «Für alle: Kopie aus …» wählt eine Bibliothek für alle Werke (ausser die Kopie dort wäre schlechter). «Keine Dublette» verwendet alle Kopien.
- **Die Regel** (für Läufe im Hintergrund und aus Zotero, die nicht fragen): zuerst eine Kopie mit lesbarem Text, dann eine mit Datei, unter gleichwertigen die aus dem Korpus oder der Sammlung des Laufs, dann die mit gelesenem Text und erkannten Seitenzahlen, dann die bevorzugte Bibliothek (**Einstellungen → Index → Dubletten**). Dort lässt sich die Rückfrage auch ausschalten.
- **Wirkung**: Nur die gewählte Kopie wird gelesen und eingebettet. Bei Fragen und im Forschungsstand zählt das Werk als eine Quelle mit einem Auswertungsblatt; Belege, Seiten und Links stammen aus der gewählten Kopie. Das gilt auch in Korpora, die nur eine andere Kopie enthalten – rechts unter «Texte im Korpus» steht dann «Kopie aus …».
- **Nachträglich ändern**: Unter **Index → Dubletten** stehen alle erkannten Werke. **Für einen Korpus neu wählen** öffnet die Auswahl für alle Werke eines Korpus, mit dessen Kopien vorgewählt; erst «Übernehmen» speichert. Eine andere Wahl liest der nächste Lauf ein; bis dahin bleibt die bisherige Kopie in Gebrauch.

### Automatisch, in Etappen und sicher

Diese Einstellungen stehen unter **Einstellungen → Index**; das Zahnrad oben in der Ansicht Index führt direkt dorthin.

- **Im Hintergrund aktualisieren**: Solange Zotero offen ist, prüft Zotivity regelmässig auf neue und geänderte Einträge.
- **Etappen**: höchstens so viele Texte pro Lauf und nur in einem Zeitfenster (z. B. 22:00 bis 07:00). Für grosse Bibliotheken mit Tausenden PDFs ist das die bequemste Art.
- **Texte in einem eigenen Prozess lesen**: Eine defekte PDF, die das Lesen abstürzen lässt oder hängt, wird nach dem Zeitlimit als Fehler markiert – der Lauf geht weiter.
- **Rechner wach halten** verhindert den Ruhezustand während der Indexierung.
- Fällt der Embedding-Dienst kurz aus (z. B. Ollama neu gestartet), wartet Zotivity eine einstellbare Zeit, statt abzubrechen.
- **Sicherung des Index**: nach Indexierläufen höchstens alle 12 Stunden; die zwei neuesten bleiben. Sie liegt im Datenordner, also auf demselben Laufwerk.
- **Alle Daten sichern und importieren:** Einstellungen → Programm & Daten → **Sicherung** (siehe Kapitel Einstellungen).

### Texte ohne Text oder mit Fehler

„Ohne Text“ sind meist Scans ohne Textebene. Abhilfe: unter **Einstellungen → Experten → Einlesen** die Texterkennung (OCR) einschalten oder die PDF mit Texterkennung neu speichern. Danach **Erneut versuchen**. Die Texterkennung ist eingebaut (Tesseract mit Deutsch und Englisch) und braucht rund 2 Sekunden je Seite; ein Buch mit 300 Seiten also etwa 10 Minuten. Für weitere Sprachen (Feld **OCR-Sprachen**, z. B. `deu+fra`) braucht es eine eigene Tesseract-Installation mit diesen Sprachdaten; Zotivity nimmt sie, wenn ihr keine der gewählten Sprachen fehlt (gesucht wird `tesseract.exe` im Suchpfad und unter „Programme\Tesseract-OCR“).

**Scans vor dem Lauf erkennen:** Ist die Texterkennung aus, prüft ein Lauf, den Sie von Hand starten, zuerst die offenen PDFs kurz auf Scans: je Datei eine Stichprobe von Seiten, ohne Texterkennung, höchstens etwa 15 Sekunden; das Ergebnis bleibt je Datei gespeichert. Findet er welche, nennt Zotivity sie mit der Zahl der Seiten und der ungefähren Dauer und bietet **Texterkennung einschalten und indexieren** oder **Ohne Texterkennung indexieren** an. «Künftig nicht mehr fragen» schaltet diese Prüfung ab (wieder einschalten unter **Einstellungen → Experten → Einlesen → Vor dem Indexieren auf Scans prüfen**). Läufe im Hintergrund und aus Zotero fragen nicht. Bleiben nach einem Lauf Texte ohne Text und ist die Texterkennung aus, bietet die Meldung **Texterkennung einschalten und neu lesen** an, ebenso die Gruppe **Probleme** rechts unter «Texte im Korpus» und die Karte **Texte ohne Text oder mit Fehler**. Ist die Texterkennung schon an, heisst der Knopf bei den Problemen **Neu lesen**.

Ein normaler Lauf („Indexieren“) liest Texte ohne Text oder mit Fehler nicht neu, sonst würde jeder Lauf dieselben Dateien erneut versuchen. Bleiben solche Texte im Bereich des Laufs, sagt die Meldung am Ende das („Alle übrigen Texte sind aktuell. Nicht erneut gelesen – mit Fehler oder ohne Text: 16.“) und bietet **Erneut versuchen** an. Weitere Wege:

- **Index → Korpora:** Das Symbol ↻ neben „Indexieren“ erscheint bei einem Korpus mit Problemen und liest nur dessen Problemtexte nochmals.
- **Korpora → „…“ eines Korpus → Fehlerhafte Texte erneut versuchen**.
- Die Karte **Texte ohne Text oder mit Fehler** unter Index: **Erneut versuchen** für alle Korpora.

Nach einem **Update** liest der erste Lauf Texte mit Fehler von selbst einmal neu, denn die neue Version kann den Fehler behoben haben. Texte ohne Text gehören nicht dazu. Scheitert ein Text wieder, bleibt er bis zum nächsten Update stehen.

Die Liste der Probleme führt jeden Anhang einzeln auf. Hat ein Eintrag mehrere Anhänge, kann er trotz eines Problems durchsuchbar sein – die Suche zeigt dann „indexiert“.

### Abbildungen

Unter **Einstellungen → Index → Abbildungen** lassen sich Abbildungen in PDFs nutzen. Beim Einlesen findet Zotivity eingebettete Bilder und gezeichnete Diagramme, die gross genug sind, mit ihrer Bildunterschrift („Abbildung 3 …“, „Fig. 2 …“) und dem Text in der Grafik (Achsen, Legende). Logos, Zierrat und ganze Scan-Seiten zählen nicht. **Beschreiben** lässt ein Sprachmodell (Hilfs- oder Hauptmodell) jede Abbildung in wenigen Sätzen beschreiben – mit dem Bild, wenn das Modell Bilder versteht, sonst nur aus Bildunterschrift und Text; vorher zeigt Zotivity die geschätzten Token. Die Beschreibungen werden mit Seite durchsuchbar und erscheinen unter „Fragen“ als **Abbildung (maschinell beschrieben)**; das Modell zitiert sie nicht wörtlich. Zahlen aus Diagrammen können falsch gelesen sein – im Zweifel die Abbildung im PDF ansehen. Schon eingelesene PDFs durchsucht **In eingelesenen PDFs suchen** (liest nur, bettet den Text nicht neu ein). Die Beschreibungen hängen an der Datei: Wird dieselbe Datei neu eingelesen, bleiben sie und kosten nichts.

**So beginnen** – am besten vor dem ersten Indexieren, dann findet Zotivity die Abbildungen gleich beim Einlesen:

1. Unter **Einstellungen → Sprachmodelle** ein Modell wählen, das Bilder versteht; meist reicht das Hilfsmodell. Das können z. B. Claude, GPT und Gemini, viele OpenAI-kompatible Server und lokal ein Vision-Modell über Ollama (dann bleiben die Bilder auf dem Rechner). Kennt der Server eine **Denktiefe** nicht (manche kennen kein „mittel“, nur „niedrig“, „hoch“ und höher), schickt Zotivity den nächsten erlaubten Wert und bietet den abgelehnten in den Einstellungen nicht mehr an.
2. Unter **Einstellungen → Index → Abbildungen** einschalten und wählen: **Modell** (Hilfs- oder Hauptmodell), **Höchstens je Text** (Vorgabe 40; Abbildungen mit Bildunterschrift zuerst), **Bild mitschicken** (aus: nur Bildunterschrift und Text in der Grafik gehen ans Modell – günstiger, aber ungenauer) und auf Wunsch **Nach jedem Indexieren automatisch beschreiben**.
3. Korpus indexieren. Beschrieben wird automatisch nach dem Lauf oder mit **Beschreiben**. Ist schon indexiert: einschalten und **In eingelesenen PDFs suchen**.

**Kosten:** Je Abbildung rechnet Zotivity mit rund 1700 Input-Token mit Bild (900 ohne) und 150–400 Output-Token; 1000 Abbildungen sind also rund 1,7 Mio. Input-Token. Mit einem lokalen Modell oder einem Hochschulserver ohne Abrechnung kostet das nichts.

Die Zahlen auf der Karte (z. B. „250 Abbildungen in 40 Texten gefunden, 0 beschrieben“) gelten für den **ganzen Index**, also für alle Korpora. Mit **Bereich** wählen Sie einen einzelnen Korpus; Zahlen und **Beschreiben** gelten dann nur für dessen Texte. „In eingelesenen PDFs suchen“ geht immer durch den ganzen Index.

**Nach jedem Indexieren automatisch beschreiben** (aus als Standard): Nach jedem Indexierlauf – von Hand, aus der Warteschlange, im Hintergrund oder aus Zotero – und nach „In eingelesenen PDFs suchen“ beschreibt ein eigener Auftrag die noch offenen Abbildungen, im ganzen Index. Das Indexieren wartet nicht darauf. **Höchstens je Lauf** (Vorgabe 200) begrenzt die Menge; Abbildungen mit Bildunterschrift kommen zuerst, der Rest folgt beim nächsten Lauf. Da keine Rückfrage mit Schätzung erscheint, fallen bei kostenpflichtigen Modellen ohne weitere Bestätigung Kosten an. Fehlt der Schlüssel für das gewählte Modell, steht das im Bericht des Laufs. Gelingt bei einem automatischen Auftrag keine einzige Beschreibung (Modell nicht erreichbar), pausiert das automatische Beschreiben sechs Stunden; „Beschreiben“ von Hand hebt die Pause auf.

**Mit Bild neu beschreiben:** Beschreibungen, die ohne Bild entstanden sind (nur aus Bildunterschrift und Text in der Grafik, z. B. weil „Bild mitschicken“ aus war), zählt die Karte als „davon … ohne Bild“. Der Knopf **Mit Bild neu beschreiben** lässt sie – nach einer Schätzung – mit dem Bild neu beschreiben, im gewählten Bereich. Die bisherige Beschreibung bleibt, bis die neue da ist; nimmt das Modell kein Bild an, bleibt sie ganz. Hinweise „noch nicht beschrieben“ in gespeicherten Antworten unter **Fragen** verschwinden, sobald die Abbildung beschrieben ist.

### Webseiten-Schnappschüsse

Gespeicherte Webseiten (Schnappschüsse, HTML) werden nur indexiert, wenn der Eintrag keine PDF bzw. EPUB hat. Sonst stünde derselbe Text doppelt im Index – samt Menüs und Literaturliste der Verlagsseite – und Antworten zeigten doppelte Fundstellen. Liefert die PDF keinen Text oder wird sie gelöscht, liest Zotivity beim nächsten Indexieren den Schnappschuss.

### Word- und LibreOffice-Dokumente

Neben PDF, EPUB und Webseiten liest Zotivity auch **Word-Dateien (.docx)** und **LibreOffice-Dokumente (.odt)**, die in Zotero als Anhang gespeichert sind: Haupttext mit Überschriften, Listen und Tabellen; Fuss- und Endnoten stehen am Ende ihrer Seite bzw. des Dokuments. Bei Dokumenten mit nachverfolgten Änderungen gilt der aktuelle Stand. Kopf- und Fusszeilen, Kommentare und Verzeichnisse werden nicht gelesen. Das alte Word-Format (.doc) wird nicht unterstützt – in Word mit **Speichern unter → Word-Dokument (.docx)** umwandeln.

**Seitenzahlen:** Word und LibreOffice merken sich beim Speichern, wo die Seiten umbrechen. Diese Angaben übernimmt Zotivity, einschliesslich einer abweichenden ersten Seitenzahl. Es sind die Seiten, wie das Dokument beim letzten Speichern umbrochen war – auf einem anderen Rechner oder mit anderen Schriften können sie leicht abweichen. Fehlen die Angaben (z. B. bei einem Export aus Google Docs), lauten die Belege „o. S.“.

Ein Klick auf einen Beleg zeigt die Textstelle wie gewohnt. Weil Zotero Word-Dateien nicht selbst anzeigt, gibt es statt **PDF öffnen** nur **In Zotero zeigen**; von dort öffnet ein Doppelklick das Dokument.

## Suchen

Die Ansicht **Suchen** ist eine Suchmaschine über die ganze Zotero-Bibliothek – die eigene und alle Gruppen. Sie braucht kein Sprachmodell und ist daher schnell und kostenlos.

### Suchkatalog

Die Suche verwendet einen lokalen Katalog der Metadaten aller Bibliotheken. Beim ersten Öffnen legt Zotivity ihn an (Zotero muss dafür laufen). Danach führt Zotivity ihn selbst nach: Solange Zotero läuft, vergleicht es jede Minute die Versionsnummern der Bibliotheken mit dem Stand beim letzten Abgleich und gleicht bei einer Änderung ab – höchstens alle zwei Minuten und nur das Geänderte, meist in Sekunden; sonst stündlich. Bei Gruppenbibliotheken meldet Zotero keine Versionsnummer; dort fallen neue und gelöschte Einträge sofort auf, geänderte Felder beim stündlichen Abgleich. Die Leiste oben zeigt Umfang und Stand des Katalogs und – solange ein Abgleich aussteht, etwa während einer Indexierung – den Hinweis **Zotero wurde seither geändert** mit **Jetzt abgleichen**. Die Suche funktioniert auch ohne Zotero.

### Einfeld-Suche

Ins grosse Feld schreiben und **Enter** drücken. Gesucht wird in Titel, Personen, Publikation, Schlagwörtern, Abstract und DOI. Es gelten diese Regeln:

- Alle Wörter müssen vorkommen (UND).
- Wörter werden als Wortanfang gesucht: `digit` findet „digital“ und „Digitalisierung“.
- `"genaue Phrase"` in Anführungszeichen sucht die Wortfolge.
- `-wort` schliesst Treffer mit diesem Wort aus.
- `ODER` (oder `OR`) zwischen zwei Wörtern findet Treffer mit einem von beiden, z. B. `Jugend ODER Adoleszenz`.

### Erweiterte Suche

**Erweiterte Suche** öffnet einzelne Felder, die zusätzlich zum grossen Feld gelten:

- **Titel**, **Autor/in, Herausgeber/in**, **Publikation / Zeitschrift / Verlag**, **Schlagwörter**, **Abstract**, **DOI**
- **Volltext (indexierte Texte)** – sucht im Text der indexierten PDFs und zeigt die Fundstelle als Ausschnitt mit Markierung.
- **Jahr** von–bis, **Eintragsart** (z. B. Zeitschriftenartikel, Buch), **Bibliotheken** und **In Sammlung** (inkl. Untersammlungen)
- **nur mit PDF**, **nur indexierte Texte**

**Felder leeren** setzt alles zurück. Die Treffer lassen sich nach Relevanz, Jahr, Titel oder Autor/in sortieren; **Weitere laden** zeigt die nächsten 100.

### Bisherige Suchen

Die Leiste links zeigt alle Suchen, unabhängig vom Projekt, die neueste oben – mit Suchbegriff, weiteren Feldern und Filtern, Trefferzahl und Zeitpunkt. Eine erneut ausgeführte Suche rückt nach oben statt doppelt zu erscheinen. Ein Klick auf eine Suche **füllt die Suchfelder** (bei Bedarf mit geöffneter Erweiterter Suche), sucht aber noch nicht: So lässt sie sich zuerst anpassen; **Suchen** oder **Enter** führt sie aus. Das **×** entfernt eine Suche aus dem Verlauf, der Papierkorb leert den Verlauf des Projekts. Ab sechs Einträgen erscheint ein Filterfeld. Jedes Projekt hat seinen eigenen Verlauf; er wird mit dem Projekt exportiert.

### Treffer

Jeder Treffer zeigt Titel, Personen, Jahr, Eintragsart und Publikation, darunter seine **Fundorte in Zotero**: die Bibliothek (farbig: eigene oder Gruppe) und alle Sammlungen, in denen der Eintrag liegt. Ein Klick auf einen Fundort zeigt den Eintrag in Zotero genau in dieser Sammlung.

- **In Zotero zeigen** – liegt der Eintrag an mehreren Orten, öffnet sich eine Auswahl.
- **PDF-Symbol** – öffnet die PDF in Zotero.
- **Zitat-Symbol (❝)** – kopiert den **Literaturnachweis** im Zitierstil der Einstellungen (Einstellungen → Zotero und Export), mit Formatierung für Word (Kursives bleibt kursiv) und als reiner Text. Die Meldung nennt den Stil. Den Nachweis liefert Zotero; ist Zotero geschlossen, baut Zotivity eine vereinfachte Form nach und sagt das.
- **Korpus-Symbol** – **In Korpus aufnehmen**: Angeboten werden alle Korpora, die des aktiven Projekts zuerst. Gehört ein Korpus zu keinem Projekt, bietet Zotivity danach an, ihn dem aktiven Projekt zuzuordnen. Ist der Eintrag schon enthalten, ist er markiert und lässt sich dort wieder entfernen. **Neuer Korpus aus Auswahl** legt einen Korpus mit genau diesen Einträgen an.
- **⋯** – Kurzbeleg kopieren (z. B. «(Gong/Li 2026)»), DOI-Link oder Zotero-Link kopieren, speichern als Word, BibTeX, RIS oder Markdown, Fragen zu diesem Eintrag, in eine Zotero-Sammlung ablegen.
- Rechts stehen der Indexierstand (indexiert, noch nicht indexiert, ohne Text, ohne PDF) und die Korpora, die den Eintrag schon enthalten; die des aktiven Projekts sind hervorgehoben.

### Auswahl und Sammelaktionen

Mit den Häkchen links wählen Sie Treffer aus: **Shift+Klick** wählt einen Bereich, **Strg+A** alle angezeigten Treffer (ausserhalb der Suchfelder), **Esc** hebt die Auswahl auf. Die Auswahl **bleibt über mehrere Suchen erhalten** – so lassen sich Quellen aus verschiedenen Suchen sammeln; sie gilt je Projekt, bis sie aufgehoben wird. Sobald etwas ausgewählt ist, erscheint über den Treffern eine Leiste, die beim Scrollen oben bleibt. Sie zeigt, wie viele Einträge gewählt sind und wie viele davon aus früheren Suchen stammen, und bietet:

- **Literaturliste kopieren** – alle gewählten Einträge im eingestellten Zitierstil, sortiert wie im Stil.
- **Kurzbelege kopieren** – z. B. «(Gong/Li 2026; Samatha et al. 2025)».
- **Exportieren** – **Word (.docx)** mit Belegen und Literaturverzeichnis als Zotero-Felder (mit dem Zotero-Word-Plugin im Stil änderbar), **BibTeX (.bib)** für LaTeX, **RIS (.ris)** für andere Literaturprogramme, **Markdown (.md)**.
- **In Korpus** – in einen beliebigen Korpus aufnehmen oder einen neuen anlegen. Neu aufgenommene Texte müssen anschliessend indexiert werden; die Meldung bietet dafür **Jetzt indexieren** an.
- **Fragen stellen** – öffnet **Fragen** mit genau diesen Einträgen als Umfang. Sind einige noch nicht indexiert, fragt Zotivity, ob sie zuerst indexiert werden sollen (der Lauf kommt bei Bedarf in die Warteschlange) oder ob nur mit den indexierten gefragt wird.
- **⋯** – **In Zotero-Sammlung ablegen** (bestehende oder neue Sammlung; braucht den Schreibzugriff, siehe Einrichtung). Eine Zotero-Sammlung gehört zu einer Bibliothek: Liegen gewählte Einträge in verschiedenen Bibliotheken, wählen Sie die Bibliothek; Einträge aus den anderen werden übersprungen.
- **Nur Auswahl zeigen** listet alle gewählten Einträge, auch die aus früheren Suchen; **Aufheben** leert die Auswahl.

## Fragen

In **Fragen** stellen Sie Fragen in eigenen Worten. Zotivity sucht die passenden Textstellen in den gewählten Korpora und lässt das Sprachmodell daraus eine Antwort schreiben. Das Modell darf nur verwenden, was in den Textstellen steht; jede Aussage ist mit einer Nummer belegt. Die Liste der Chats zeigt Datum und Uhrzeit der Erstellung, jede Frage im Chat ihre Uhrzeit.

### Was durchsucht wird

Oben wählen Sie die **Wissenskorpora** – mehrere sind möglich. Ohne Auswahl werden alle Korpora des Projekts durchsucht. Aus dem Zotero-Plugin lässt sich auch direkt eine Sammlung oder eine Auswahl von Einträgen befragen; sie erscheint dann als Chip, das × kehrt zu den Korpora zurück.

Daneben wählen Sie **Antwort** oder **Nur Textstellen** (zeigt die gefundenen Textstellen ohne Antwort des Sprachmodells – schnell und kostenlos). Das **Preset** setzt die Such- und Antwortwerte für einen Zweck auf einmal (schnell, ausgewogen, gründlich). Ein Punkt zeigt, dass Werte vom Preset abweichen. Das Regler-Symbol öffnet die **Suchoptionen**: Zahl der Textstellen, höchstens je Text (bis 50), Recherche-Runden und Mehrfachsuche – nur für diese Sitzung. Ändern Sie danach etwas unter Einstellungen → Experten oder wählen ein anderes Preset, gelten die Sitzungswerte nicht mehr: Es gilt, was zuletzt eingestellt wurde.

### Umfang: ganze Texte oder Textstellen

Der Schalter **Umfang** legt fest, wie viel Text das Sprachmodell erhält:

- **Automatisch** (Standard): Bleiben die Texte im Suchbereich zusammen unter der Grenze des Sprachmodells, erhält es die **ganzen Texte** mit Seitenangaben, sonst die passendsten Textstellen. So beantwortet Zotivity eine Frage zu einem Buch oder zu wenigen Artikeln aus dem ganzen Text statt aus wenigen Ausschnitten.
- **Textstellen**: immer Textstellen, mit den Werten aus Preset und Suchoptionen.
- **Ganze Texte**: die ganzen Texte. Passen sie nicht, ist der Knopf ausgegraut; der Hinweis nennt den Grund, z. B. „Zu viel Text: rund 2,1 Mio. Tokens“.
- **In Etappen**: für Texte über der Grenze (höchstens 5 Texte). Zotivity teilt die Texte in Etappen, möglichst an Kapitelanfängen (nummerierte Überschriften wie „4.2 …“, „Kapitel 3“). Je Etappe schreibt ein Modell Notizen zur Frage mit Seitenangaben, dann beantwortet das Hauptmodell die Frage aus allen Notizen. Das ist langsamer und braucht mehr Aufrufe (eine je Etappe, bis zu drei gleichzeitig), ist aber vollständig. Die Notizen stehen eingeklappt unter der Antwort. Ob das Hilfs- oder das Hauptmodell die Notizen schreibt, steht unter Experten („Notizen beim Lesen in Etappen“, Vorgabe Hilfsmodell); eine Etappe ist höchstens 40 000 Tokens lang. Passen die Texte doch ganz, liest Zotivity sie ganz. „Automatisch“ wählt die Etappen nie von selbst, schlägt sie aber in der Planzeile vor („Vollständiger: in Etappen lesen“).

Die Grenze steht je Anbieter unter Einstellungen → Experten → „Ganze Texte unter Fragen“ (Vorgaben: Claude, OpenAI und Gemini 100 000 Tokens, Mistral 50 000, DeepSeek 40 000, Ollama 6 000, kompatible Server 8 000; 0 = nie). Lokale Modelle haben oft nur 8 000–32 000 Tokens Kontext. Die Texte stehen am Anfang der Anfrage; Folgefragen im selben Chat nutzen deshalb den Zwischenspeicher des Anbieters (Prompt-Caching) und kosten deutlich weniger. Ein Chat mit ganzen Texten bleibt dabei. Die Belege lauten im Text [1, S. 64] und werden nach der Antwort zu Nummern; jede führt zur zitierten Seite, und **PDF öffnen** springt dorthin.

Eine Frage aus Zotero (Rechtsklick → Zotivity → Fragen) nutzt „Automatisch“. In **Index → Texte im Korpus** startet das Sprechblasen-Symbol neben einem Text eine Frage zu genau diesem Text (**Diesen Text befragen**).

Bei „Automatisch“ richten sich die Werte für Textstellen nach der Zahl der Texte im Suchbereich:

| Texte | Automatisch |
|---|---|
| 1–3 | ganze Texte, wenn sie passen; sonst keine Grenze je Text, keine Vielfalt-Strafe (MMR 1), Nachbarabschnitte, so viele Stellen, wie ins Kontext-Budget passen |
| 4–30 | mehr Stellen (bis 25), 3–4 je Text |
| 31–200 | 2 je Text, mehr Stellen (bis 40) und mehr Kandidaten, damit möglichst viele Texte vorkommen |
| über 200 | wie oben, dazu der Hinweis, den Suchbereich einzugrenzen |

Werte, die Sie unter Experten bewusst vom Preset abweichend eingestellt haben, und Sitzungswerte bleiben stehen. Wer immer feste Werte will, schaltet unter Experten „„Automatisch“ passt die Werte an die Zahl der Texte an“ aus.

Über dem Eingabefeld zeigt die **Planzeile**, was beim Senden geschieht, z. B. „Ganze Texte · 1 Text · rund 70 000 Tokens“ oder „Automatisch · 25 Textstellen, höchstens 4 je Text · 12 Texte im Suchbereich · angepasst“ (der Tooltip nennt die angepassten Werte). Aktive Sitzungswerte erscheinen dort mit **Zurücksetzen**. Unter jeder Antwort steht die **Grundlage**, z. B. „Grundlage: 18 Textstellen aus 7 von 100 Texten“ oder „Grundlage: ganzer Text“.

### Frageart: Überblick mit einer Karte je Text

Mit der Mehrfachsuche ordnet das Hilfsmodell die Frage ein: **Detail** (inhaltliche Frage, auch ein Vergleich von Begriffen, Definitionen, Theorien oder Positionen), **Überblick** (Frage nach dem Bestand, z. B. welche Texte, Methoden, Stichproben oder Ergebnisse es gibt) oder **Belege** (Suche nach Belegen für eine Aussage). Die Planzeile zeigt die zuletzt erkannte Art; mit **Frageart** lässt sie sich festlegen.

Bei einer Überblicksfrage über mehr als drei Texte erhält das Sprachmodell von jedem Text eine kurze **Karte** und dazu die passendsten **Textstellen** aus den Volltexten (etwa ein Drittel des Umfangs). Die Karte enthält Autor, Jahr, Titel, Art und Ort der Veröffentlichung, Abstract und – wo es eines gibt – das Auswertungsblatt aus einem Forschungsstand. Rund 300 Tokens je Text; 100 Texte sind etwa 30 000 Tokens, und jeder Text kommt vor (die neuesten zuerst, falls das Budget nicht reicht). Die Karten geben den Überblick, die Textstellen Einzelheiten und wörtliche Belege mit Seite; die Grundlage unter der Antwort nennt beides. Braucht eine Frage vor allem Einzelheiten aus wenigen Texten, die Frageart „Detail“ wählen oder einzelne Texte befragen.

### Wie gesucht wird

1. Das Hilfsmodell formuliert mehrere Suchanfragen auf Deutsch und Englisch (**Mehrfachsuche**). Sie stehen aufklappbar über der Antwort.
2. Jede Anfrage sucht nach Bedeutung (Embeddings) und nach Stichworten (BM25); die Ranglisten werden zusammengeführt.
3. Ähnliche Textstellen werden zugunsten von Vielfalt ausgedünnt, höchstens wenige je Text (bei „Automatisch“ abhängig von der Zahl der Texte, siehe oben).
4. Optional prüfen **Recherche-Runden**, ob Aspekte fehlen, und suchen gezielt nach; die **Neusortierung** ordnet die Kandidaten mit dem Hilfsmodell oder einem lokalen Cross-Encoder neu.

### Fragen zu einem bestimmten Text oder einer Abbildung

**Genannter Text:** Steht der Titel eines Texts aus dem Suchbereich in der Frage – ganz oder der Haupttitel vor dem Doppelpunkt, wenn er mindestens fünf Wörter hat –, sucht Zotivity zuerst nur in diesem Text. Seine Textstellen erhalten gut die Hälfte des Umfangs, die übrigen Texte füllen den Rest. Die Grundlage unter der Antwort nennt ihn („zuerst im genannten Text: …“). Kürzere Haupttitel gelten nicht, weil sie oft einfach das Thema der Frage sind. Für eine Frage nur zu diesem Text eignet sich **Diesen Text befragen** (Index → Texte im Korpus).

**Abbildung nach Nummer:** „Beschreibe Abbildung 1 in …“, „Was zeigt Fig. 3?“, „Abb. 2 und 4“: Zotivity sucht die Abbildungen mit dieser Nummer in der Bildunterschrift. Gesucht wird im genannten Text; nennt die Frage keinen, auch über den Nachnamen der Erstautorin bzw. des Erstautors oder den Text der vorigen Frage („Und Abbildung 2?“). Ohne genannten Text nur dann, wenn die Nummer in höchstens zwei Texten des Suchbereichs vorkommt. Gefundene Abbildungen stehen an erster Stelle der Textstellen, dazu der Textabschnitt mit der Bildunterschrift.

- **Beschrieben:** Das Modell erhält die Beschreibung („Abbildung (maschinell beschrieben)“).
- **Noch nicht beschrieben:** Das Modell erhält nur Bildunterschrift und Text in der Grafik („Abbildung (noch nicht beschrieben)“) und sagt das in der Antwort. Darunter erscheint **Abbildung beschreiben und neu antworten**: Zotivity lässt nur diese Abbildung beschreiben (wie unter Einstellungen → Index → Abbildungen eingestellt) und stellt dieselbe Frage nochmals.

Bei **ganzen Texten** folgen auf jeden Text seine beschriebenen Abbildungen als eigener Abschnitt mit Seite.

### Antwort und Belege

Ein Klick auf eine Belegnummer **[n]** zeigt die Textstelle mit Seite; von dort öffnet **PDF öffnen** die Datei an genau dieser Seite, und das Kopier-Symbol kopiert die ganze Textstelle mit dem Beleg im eingestellten Zitierstil (z. B. „(Gong/Li 2026: 2)“ bei FHNW) und dem Eintrag fürs Literaturverzeichnis. Unter der Antwort stehen alle Textstellen; die Balken zeigen ihre **Relevanz** im Vergleich zur besten Textstelle dieser Frage (keine Wahrscheinlichkeit).

Nach der Antwort lassen sich mit den Symbolen rechts unten **kopieren** (Text mit Quellenangaben) und **exportieren** (Word, LaTeX, Markdown). Auch die Liste der Textstellen lässt sich so kopieren und exportieren. Mehr dazu im Kapitel Export.

Folgefragen beziehen sich auf den bisherigen Verlauf. Links stehen die bisherigen Fragen des Projekts; **Neue Frage** beginnt einen neuen Verlauf.

## Recherche

Die **Recherche** (Strg+2) führt eine Literatursuche in Fachdatenbanken von der Fragestellung bis zur ausgewählten Literatur in Zotero. Die Maschine sucht, entfernt Duplikate und schlägt vor – entscheiden tun Sie. Jede Recherche gehört zu einem Projekt; die Ansicht zeigt die Recherchen des aktiven Projekts, die Projektseite ihren Stand. Die Daten liegen in `research.db` im Datenordner. Recherchen ohne Projekt (z. B. nach dem Löschen eines Projekts) stehen unter „Ohne Projekt“ und lassen sich zuordnen. Eine Recherche hat neun Reiter (Alt+1 … Alt+9): Fragestellung, Datenbanken, Suchstrategie, Suche & Import, Pool, Ziel & Ordner, Screening, Übergabe und Volltexte. Alles wird automatisch gespeichert. Die Reiter zeigen den Stand: ein Häkchen bei Erledigtem, beim Pool die Zahl der Treffer, beim Screening die gesichteten. Die Zeile darunter sagt, was als Nächstes zu tun ist; **Weiter** führt zum nächsten Reiter und wird blau, sobald im aktuellen nichts mehr offen ist. Nichts ist gesperrt: Sie können jederzeit zu jedem Reiter wechseln.

### Fragestellung und Datenbanken

Unter **Fragestellung** stehen Fragestellung, Kurzbeschreibung sowie Ein- und Ausschlusskriterien (eine Zeile je Kriterium). Die Ausschlusskriterien wirken dreifach: Sie stehen im Screening und bei den Volltexten als Gründe zur Wahl, sie gehen in die KI-Vorschläge ein und ins Protokoll. Sie filtern nichts automatisch; ein Ausschlussblock in der Suchstrategie entsteht aus ihnen nur, wenn ein Kriterium am Titel eindeutig erkennbar ist. Dazu kommt der **Auswahlprozess** (bis zu drei Reviewende, Vorgehen). Unter **Datenbanken** wählen Sie Disziplinen; die App schlägt passende Datenbanken aus ihrem Katalog vor, mit Zugang, Bedingungen und nötigem Schlüssel. Direkt durchsuchbar sind PubMed, OpenAlex, Europe PMC, ERIC, EconBiz, Semantic Scholar, arXiv, OSF-Preprints und swisscovery. Lizenzierte Datenbanken (PsycInfo, CINAHL, SocINDEX …) laufen über den **RIS-Weg**: dort suchen und exportieren, hier importieren. Die App meldet sich nie bei lizenzierten Datenbanken an und automatisiert keinen Browser.

Schlüssel hinterlegen Sie unter **Einstellungen → Datenbanken**: OpenAlex (seit Februar 2026 nötig), PubMed (10 statt 3 Anfragen pro Sekunde) und Semantic Scholar. Fehlt ein Schlüssel, zeigt der Reiter Datenbanken das an. **Testen** neben einem gespeicherten Schlüssel schickt eine kleine Anfrage an den Dienst und zeigt das Ergebnis: funktioniert, Schlüssel abgelehnt (dann den Schlüssel prüfen), Dienst drosselt gerade (liegt am Dienst, später nochmals) oder keine Verbindung. Der Schlüssel selbst wird nie angezeigt. Drosselt Semantic Scholar trotz Schlüssel, wartet die App länger (10, 20, 40 Sekunden) und versucht es erneut; das Zählen der Treffer holt dort nur die IDs, keine Abstracts. Den Schlüssel der Zotero-Web-API finden Sie unter **Einstellungen → Zotero und Export**; er ist nur nötig, wenn eine Recherche über zotero.org statt über Zotero auf diesem Computer schreibt.

### Suchstrategie, Suche und Import

Die **Suchstrategie** besteht aus Konzeptblöcken (z. B. Population, Phänomen, Kontext, dazu ein Ausschlussblock): innerhalb eines Blocks gilt ODER, zwischen Blöcken UND, Ausschlussblöcke kommen mit NOT dazu. Daraus entstehen rechts die Suchstrings je Datenbank, mit Trefferzahl live; beide Seiten scrollen für sich. **KI-Vorschläge** erscheinen direkt bei den Blöcken: was einem Block noch fehlt, in dessen Karte, neue Blöcke als eigene gestrichelte Karte. × lässt einen Begriff weg, ↻ fordert einen Block neu an, **Übernehmen** oder **Alle übernehmen** macht daraus feste Begriffe. Blöcke sind freiwillig: Fertige Suchstrings lassen sich unter **Suche & Import** einfügen oder als Textdateien laden. Dort sind die Suchstrings versioniert; ein PubMed-String lässt sich in alle gewählten Datenbanken übersetzen (die Übersetzung ist ein Vorschlag – prüfen und zählen). **Alle zählen** und **Alle suchen** laufen über alle direkt durchsuchbaren Quellen; Steht bei einem Suchstring „mit v1 gesucht – neu suchen“, lief die letzte Suche mit einer früheren Version: Erst **Suchen** führt die aktuelle aus; das Kreissymbol holt nur die Trefferzahl. RIS-Dateien zieht man im rechten Fenster in die Drop-Zone und gibt dabei das **Suchdatum** an, den Tag der Suche in der Datenbank. Ebenfalls rechts tragen Sie **weitere Quellen** ein (Referenzlisten, Websites, Register). Jede Suche kommt ins Protokoll, das **Protokoll der Läufe** öffnet ein Fenster.

**Sprache und abgeschnittene Läufe:** Viele Datenbanken liefern nur die relevantesten Treffer (OpenAlex z. B. 200 von 20'838). Was darunter liegt – oft die wenigen deutschsprachigen Arbeiten –, fehlt dann im Pool. Die Tabelle der Suchstrings zeigt das als „200 von 20'838 geholt – nur die relevantesten“, oben steht eine Zusammenfassung mit Vorschlägen. In OpenAlex, PubMed, Europe PMC und swisscovery lässt sich im Suchstring eine **Sprache** setzen; der Knopf **DE** legt eine zweite Anfrage mit derselben Suche an, nur für deutschsprachige Treffer (Name mit „_de“). swisscovery warnt bei sehr kurzen Begriffen wie „KI“ oder „AI“: Sie treffen im ganzen Katalog sehr viel, auch in anderen Bedeutungen. Sind deutschsprachige Datenbanken ohne Schnittstelle gewählt (FIS Bildung, SSOAR, peDOCS) und noch nicht importiert, erklärt ein Hinweis rechts, wie man dort als RIS exportiert.

### Pool und Vorfilter

Der **Pool** enthält alle Treffer ohne Duplikate (DOI, PMID, OpenAlex-ID, Accession Number, Titel) – je Suchstring die Treffer der letzten Suche und dazu die Importe. Er ist auch nach dem Screening die vollständige Liste; der Filter „alle Entscheide“ zeigt deshalb auch die Stände aus dem Screening. Vorfilter und Recall-Check stehen im rechten Fenster. **Mit Zotero abgleichen** markiert, was in der Zielbibliothek schon da ist; sie lässt sich direkt daneben wählen, normalerweise ist es Ihre eigene Bibliothek. Wechselt sie später, bittet der Pool um einen neuen Abgleich. **Vorfilter** markieren nur, sie löschen nie: Eine Ausschlussregel wie „cyberbull*, bully*“ kann Ausnahmebegriffe haben; Treffer mit einem Ausnahmebegriff werden **Grenzfälle** statt ausgeblendet. **Ausgeblendete prüfen** öffnet eine Schnellsichtung mit Mehrfachauswahl. Fehlende Abstracts lädt die App über Crossref, PubMed und Semantic Scholar nach; ohne Abstract erscheint ein Treffer mit „nur Titel“, nie als Ausschluss. Der **Recall-Check** prüft bekannte Schlüsselarbeiten (DOIs) und warnt, wenn eine fehlt oder still ausgeblendet ist.

**Sprachen:** Der Filter **Sprache** zeigt die Sprachen im Pool mit Anzahl („Deutsch (11) · Englisch (3241) · unbekannt (942)“). Er gilt nur für die Liste; **Als Vorfilter: nur …** übernimmt ihn mit einem Klick als Vorfilter, der dann auch im Screening und im KI-Lauf ausblendet. Den Vorfilter **Sprache** bearbeitet der Stift (erlaubte Sprachen wählen); hinzufügen lässt er sich im Menü unten. Treffer ohne Sprachangabe blendet er nie aus.

### Ordner

Unter **Ziel & Ordner** steht das **Ziel in Zotero**: die Zielbibliothek, normalerweise über Zotero auf diesem Computer. Dazu legen Sie bis zu 20 Ordner mit festen Nummern an, je einer Sammlung der Zielbibliothek zugeordnet. Der Reiter steht vor dem Screening, weil dort das Aufnehmen in einen Ordner das Einschliessen ist; die ersten neun haben im Screening die Kürzel 1–9. Sammlungen wählen Sie im Baum wie in Zotivity; neue lassen sich vormerken. In Zotero angelegt wird erst nach Ihrer Bestätigung.

### Screening

Das **Screening** zeigt die Treffer als **Karten** (ein Treffer mit ganzem Abstract) oder als **Liste** (alle offenen auf einmal). Kürzel auf den Karten: **J**/**K** blättern, **1–9** in den Ordner aufnehmen, **X** ausschliessen (mit Grund), **?** unsicher, **G** Grenzfall (mit Begründung; das Kennzeichen bleibt beim Entscheid), **A** KI-Vorschlag übernehmen, **Z** rückgängig. In der Liste haken Sie an, was aufgenommen wird; **Übernehmen …** zeigt die Bilanz und speichert alles als einen Stapel, den **Z** als Ganzes zurücknimmt. Warteschlangen für offene Treffer, Grenzfälle, unsichere und ausgeblendete Treffer. Sind unter Projekt Reviewende eingetragen, wählen Sie oben, wer gerade entscheidet; der Name steht beim Entscheid und im Protokoll. Festgehalten ist je Treffer der Entscheid einer Person: Das ist kein unabhängiges Doppel-Screening, und Protokoll wie Bericht sagen das auch so.

**Reihenfolge und Sprache:** Screening und KI-Vorschläge nehmen die Quellen abwechselnd (eine Karte OpenAlex, eine ERIC, eine swisscovery …) statt in der Reihenfolge des Imports; so trifft auch ein früh angehaltener KI-Lauf alle Quellen. Oben lässt sich eine **Sprache** wählen, etwa um die wenigen deutschsprachigen Treffer zuerst zu sichten; dieselbe Wahl gibt es beim Start der KI-Vorschläge.

### KI-Vorschläge

KI-Vorschläge sind freiwillig: im Screening (passend mit Ordner-Vorschlag, nicht passend, Grenzfall – je mit Kriterium und einem Satz Begründung), für Datenbanken aus der Fragestellung, für Konzeptblöcke, für Unterordner (aus der Fragestellung, den Titeln im Pool und aufgenommener Arbeiten) und für den Bericht. Die Recherche nutzt das Modell der **Vorauswahl im Forschungsstand** (Einstellungen → Experten → Forschungsstand: Hilfs- oder Hauptmodell) mit dessen Denktiefe. Gesendet werden nur Titel, Zeitschrift, Jahr und Abstract der Treffer sowie der Projekttext, nichts aus Zotero und keine Volltexte. Vor jedem Lauf zeigt die App die geschätzten Token und – wenn ein Preis bekannt ist – die Kosten; der Lauf lässt sich anhalten. Der Schalter **KI-Vorschläge** blendet die Vorschläge aus (blind sichten). Ein Vorschlag ersetzt nie den Entscheid; beide stehen im Protokoll.

Damit kein Vorschlag beim falschen Treffer landet, nummeriert Zotivity die Treffer je Stapel und lässt das Modell zur Nummer die ersten Wörter des Titels wiederholen. Passt der Titel nicht zur Nummer, wird die Antwort verworfen; Treffer ohne gültige Antwort fragt Zotivity einmal nach, die übrigen meldet es nach dem Lauf (**Nochmals beurteilen …**). Vorschläge aus früheren Läufen, in denen Antworten fehlten, können vertauscht sein: Die Leiste zeigt sie als **unsicher zugeordnet**; ein Klick darauf lässt sie neu beurteilen.

### Übergabe und Protokoll

Die **Übergabe** zeigt den Plan je Ordner: neue Einträge (Angaben auf Wunsch über Crossref vervollständigt, Schlagwort „litsearch“) und vorhandene, die nur der Sammlung zugeordnet werden. Nach Zotero geschrieben wird nur nach ausdrücklicher Bestätigung; für Zotero auf diesem Computer braucht es die Schreibfreigabe in Zotero. Das **Suchprotokoll** (Markdown, im Stil von PRISMA-S) enthält Quellen, Suchstrings mit Datum und Version, Trefferzahlen, Duplikate, Vorfilter je Regel, Ein- und Ausschlüsse je Grund, KI-Nutzung, Auswahlprozess, Volltextprüfung und die ausgewählte Literatur; dazu CSV-Dateien für Suchen sowie Treffer und Entscheide.

**Ablauf der Auswahl** zeigt die Zahlen des Flussdiagramms nach PRISMA 2020, soweit Zotivity sie kennt, und lässt sich als SVG speichern. Der **Bericht für den Methodenteil** ist ein Entwurf: Ein Sprachmodell formuliert aus den Protokoll-Angaben Quellen, Suche, Kriterien, Auswahlprozess und Ablauf, auf Deutsch oder Englisch. Es erfindet nichts dazu; Fehlendes erscheint als [fehlt: …], und Zahlen, die nicht in den Angaben stehen, meldet Zotivity. Gesendet werden die Protokoll-Angaben, keine Titel und Abstracts der Treffer. Der Bericht ersetzt keinen vollständigen PRISMA-Bericht: Datenextraktion, Risk of Bias und Synthese erfasst die Recherche nicht.

### Volltexte

Nach der Übergabe beschaffen Sie die Volltexte und prüfen sie; PRISMA verlangt dafür eigene Zahlen. Der Schritt ist freiwillig und hält nichts auf: Fehlende PDFs sind der Normalfall. Holen Sie sie in Zotero, etwa mit „Volltext finden“; beim nächsten Öffnen des Reiters steht „vorhanden“ (PDF, EPUB, Word und ODT zählen, Webseiten-Schnappschüsse nicht). Ist Zotero geschlossen, gilt der zuletzt bekannte Stand.

Je Text setzen Sie **Einschliessen**, **Ausschliessen** (mit Grund) oder **Nicht beschaffbar** (mit Grund). Protokoll und Flussdiagramm nennen den aktuellen Stand; was offen ist, zählt dort als noch nicht geprüft. Ohne diesen Schritt weist das Protokoll die Auswahl nur bis zum Titel-/Abstract-Screening aus. Beim Volltext Ausgeschlossene bleiben in Zotero. **Aus Sammlungen nehmen …** nimmt sie nach Rückfrage aus den Sammlungen dieser Recherche und setzt das Schlagwort „litsearch-volltext-ausgeschlossen“; gelöscht wird nichts.

**Volltexte suchen** (Karte rechts) holt fehlende PDFs für Texte, die schon in Zotero stehen – stapelweise, mit Fortschritt und **Anhalten**. Je Text in drei Schritten:

1. **DOI ergänzen:** Fehlt die DOI (bei Treffern aus ERIC fast immer), sucht Zotivity sie über OpenAlex nach Titel und Jahr, sonst über Crossref, zuletzt über DataCite (Repositorien, Berichte), und trägt sie in Zotero ein. Ohne DOI findet auch Zoteros eigene Suche kaum etwas.
2. **Zotero selbst suchen lassen:** wie „Volltext finden“ in Zotero – mit den Regeln je Verlag, dem Hochschulzugang (VPN, Proxy) und Zoteros eigenem Browser. Das braucht das Zotivity-Plugin ab Version 1.3.1 (Einstellungen → Zotero und Export → Plugin speichern, in Zotero neu installieren) und Zotero auf diesem Computer.
3. **Freie Fassungen:** alle offenen Fundstellen bei OpenAlex (auch Repositorien und andere Fassungen desselben Titels, etwa ein Preprint oder eine Fassung im Hochschul-Repositorium), Semantic Scholar, Europe PMC, arXiv und ERIC. Führt eine Fundstelle nur auf eine Seite statt auf die PDF, sucht Zotivity dort den Link zur PDF (auch bei DSpace-Repositorien). ZIP-Dateien werden ausgepackt. Jede PDF wird geprüft – wirklich eine PDF, der Titel (oder die DOI) steht auf den ersten Seiten – und als „Full Text PDF“ mit Quelladresse angehängt. Dateien über 25 MB hängt Zotivity nicht von selbst an; sie erscheinen unter **Selbst holen**.

Bezahlschranken und Bot-Schutz (z. B. „HTTP 403“) umgeht Zotivity nicht. Was nicht gefunden wird, steht je Text mit Grund in der Liste, dazu rechts eine Übersicht nach Verlag (zeigt, wo die Lizenz fehlt). **Nochmals versuchen** sucht die erfolglosen erneut, etwa mit VPN.

**Selbst holen:** Verlangt eine Quelle eine Bot-Prüfung oder einen Login, oder ist die Datei sehr gross, steht der Text rechts in der Karte **Selbst holen**. **Öffnen** öffnet die Seite in Ihrem normalen Browser; dort erledigen Sie Prüfung, Login oder VPN wie gewohnt und laden die PDF herunter. **Download-Ordner beobachten** erkennt danach neue PDFs (auch ZIP) im Download-Ordner, vergleicht Titel und DOI mit den offenen Texten und hängt eine passende Datei in Zotero an. Passt sie zu mehreren, fragt Zotivity nach. Die Beobachtung endet, wenn alle Texte versorgt sind, nach einer Stunde oder mit **Beobachtung anhalten**; Dateien im Ordner werden nie gelöscht oder verschoben. Beides geht nur mit Ihrer Bewilligung: Beim ersten Mal erklärt ein Dialog, was geschieht; ausschalten und einen anderen Ordner wählen können Sie unter **Einstellungen → Zotero und Export → Volltexte selbst holen**. Ohne Zugang hilft die Bibliothek oder die Fernleihe (swisscovery). Die Übergabe ergänzt fehlende DOIs schon beim Anlegen in Zotero (Option „Angaben vorher vervollständigen“).

## Forschungsstand

Der Forschungsstand führt in fünf Schritten zu einem belegten Überblickstext. Jeder Schritt wartet auf Ihre Bestätigung; Sie können jederzeit zu einem früheren Schritt zurück. Jeder Schritt ist gleich aufgebaut: Oben stehen die fünf Schritte, darunter links der eingeklappte **Prompt** (Titel, Forschungsfrage, Korpora, Sprache, Ziel-Länge) und rechts die Knöpfe, mit denen es weitergeht – immer an derselben Stelle.

### 1. Stichworte

Sie geben eine Forschungsfrage ein, wählen die Korpora des Projekts, die Sprache des Textes und die Ziel-Länge. Zotivity schlägt eine **Suchstrategie** vor: viele Suchanfragen auf Deutsch und Englisch, mit Synonymen und Fachbegriffen. Die erste Anfrage ist die Forschungsfrage selbst (Kennzeichen „aus der Frage“); ist die Eingabe lang – mehr als etwa 200 Zeichen oder mit Zeilenumbrüchen –, nimmt Zotivity stattdessen eine Kurzfassung ihres Kerns. Alle Anfragen lassen sich ändern, löschen und ergänzen – wie Suchstrings in Literaturdatenbanken. **Suche starten** sucht mit allen Anfragen und wechselt zum nächsten Schritt. Danach zeigt jede Anfrage, wie viele Texte sie gefunden hat und wie viele nur durch sie; **Suche wiederholen** sucht nach einer Änderung neu (die bisherigen Häkchen gehen dabei verloren).

### 2. Literatur auswählen

Das Hilfsmodell schlägt eine Auswahl vor (vorgeschlagen, vielleicht, ausgeschlossen, jeweils mit Begründung). Sie prüfen die Häkchen. **Als Zotero-Sammlung** legt die Auswahl als Sammlung an; dort ergänzte Einträge holt **Aus Sammlung übernehmen** zurück. **Auswahl bestätigen** schliesst den Schritt ab.

### 3. Auswerten

Jeder Text wird einzeln gelesen – bis zu einer einstellbaren Länge ganz, sonst die zur Frage passenden Teile – und in einem **Auswertungsblatt** festgehalten: Fragestellung, Methode, Stichprobe, Befunde, Grenzen und wörtliche Kernzitate mit Seite. Die Seite eines Kernzitats überlässt Zotivity nicht dem Sprachmodell: Es sucht das Zitat im Text und setzt die gedruckte Seitenzahl (oder „o. S.“). Vorher zeigt Zotivity die gezählten Input-Token, die geschätzten Output- und Denk-Token und – wenn ein Preis bekannt ist – die geschätzten Kosten. Blätter werden wiederverwendet; auf Wunsch speichert Zotivity sie auch als Notiz am Zotero-Eintrag.

Ein Klick auf einen Text mit Häkchen zeigt sein Auswertungsblatt: Kurzbeschreibung, Felder, zentrale Befunde, Kernzitate und Stichworte, dazu Modell, Datum und Grundlage (ganzer Text oder Auszüge). Ein Klick auf die Seite eines Kernzitats öffnet die PDF in Zotero an dieser Stelle. **Blatt neu erstellen** liest nur diesen Text noch einmal und ersetzt das Blatt (und die Notiz in Zotero); ein bereits geschriebener Text bleibt unverändert.

Ein Blatt gilt für alle Forschungsstände. Es merkt sich, aus welcher Fassung des Texts es stammt (Prüfsumme der gelesenen Datei, Zahl der Zeichen). Wurde der Text danach neu eingelesen und hat sich dabei geändert – etwa eine Scan-PDF nach einer Texterkennung –, gilt das Blatt als **veraltet**: Ein neuer Forschungsstand erstellt es neu, in bestehenden steht beim Text „veraltet“ mit dem Hinweis, welche Abschnitte ihn zitieren. Nach **Blatt neu erstellen** diese Abschnitte mit dem Stift neu schreiben. Derselbe Text, nochmals unverändert eingelesen, macht ein Blatt nicht veraltet.

### 4. Schreiben

Aus allen Blättern entsteht eine **thematische Gliederung** (nicht Text für Text). Überschriften, Fokus, Wortzahl und zugeordnete Texte lassen sich anpassen, Abschnitte hinzufügen, verschieben und entfernen. Danach werden die Abschnitte nacheinander geschrieben; jede Aussage wird mit dem Text belegt, aus dem sie stammt. Ist der Text geschrieben, wechselt Zotivity zu **Prüfen** und zeigt ihn dort.

**Länge:** Die Ziel-Länge meint den Text wie im fertigen Dokument: mit Überschriften und ausgeschriebenen Belegen („(Müller et al. 2020, S. 3)“) – Vermerk, Inhaltsverzeichnis, Literaturverzeichnis und der Anhang „Methode der Literatursuche“ kommen dazu (die Wortzählung von Word zählt sie mit). So zählt Zotivity auch in der Gliederung, in der Prüfung und beim Kürzen; die Zahl stimmt mit Word überein, solange der Zitierstil Autor und Jahr nennt (mit einem Nummernstil wird der Text in Word etwas kürzer). Das Sprachmodell schreibt Belege als kurze Platzhalter; Zotivity rechnet seine Vorgabe deshalb um. Die Gliederung verteilt die Ziel-Länge auf die Abschnitte; jeder Abschnitt erhält seine Wortzahl als verbindliche Obergrenze. Sprachmodelle schreiben trotzdem oft länger. Wird ein Abschnitt zu lang, bekommen die folgenden entsprechend weniger Platz (höchstens bis auf 60 % ihrer geplanten Länge). In der Gliederung steht neben jeder Wortzahl, wie viele Wörter tatsächlich geschrieben wurden.

Bricht der Anbieter einen Abschnitt vorzeitig ab – beim Längenlimit (bei Gemini zählen die Denk-Token mit) oder weil die Ausgabe eine längere Passage wörtlich wiedergab (eine Sperre von Gemini) –, schreibt Zotivity ihn sofort ein zweites Mal: mit mehr Platz bzw. mit der Vorgabe, kürzer wörtlich zu zitieren. Einen einzelnen Abschnitt neu schreiben lassen Sie über das Stift-Symbol in der Gliederung; die übrigen Abschnitte bleiben dabei unverändert.

### 5. Prüfen und ausgeben

Die Prüfung zählt Wörter und zitierte Texte, sucht jedes wörtliche Zitat im Originaltext und meldet Belege auf Texte ausserhalb der Auswahl. Nicht gefundene Zitate sind oft nur Silbentrennungen oder Auslassungen – trotzdem vor der Verwendung mit der PDF vergleichen. Die Hinweise sind unter **Hinweise der Prüfung** eingeklappt; die Zeile nennt, was es zu prüfen gibt, ein Klick zeigt die Einzelheiten. Darunter steht der Text.

Sie meldet ausserdem **unvollständige Abschnitte**: vom Anbieter abgebrochen, mit einem Zitat ohne schliessendes Anführungszeichen, mitten im Satz endend oder zusätzlich deutlich kürzer als geplant. **Neu schreiben** neben dem Abschnitt ersetzt nur diesen. Abschnitte, die mehr als 20 % über ihrer geplanten Länge liegen, erscheinen als **zu lange Abschnitte**: **Kürzen** lässt das Sprachmodell einen Abschnitt auf die Länge aus der Gliederung straffen, **Alle kürzen** alle zu langen. Dabei kommt nichts Neues dazu (die Auswertungsblätter werden nicht mitgeschickt); Belege und wörtliche Zitate bleiben unverändert oder fallen weg. Die bisherige Fassung wird ersetzt – lesen Sie den Abschnitt danach. Wird die Antwort nicht kürzer, bleibt der Abschnitt, wie er war. **Erneut prüfen** wiederholt die Prüfung ohne Sprachmodell, etwa nach einer Änderung am Text.

**Korrigierte Belege:** Verschreibt sich das Sprachmodell beim Schlüssel eines Belegs um ein Zeichen (etwa ein fehlendes oder vertauschtes Zeichen) und passt genau ein Text der Auswahl, setzt Zotivity den richtigen Schlüssel ein – in der Gliederung und im Text. Seitenangaben nach einem Strichpunkt („S. 181; 198“) werden zusammengeführt. Die Prüfung nennt solche Korrekturen unter **Belege korrigiert**. Ältere Forschungsstände werden beim Öffnen so korrigiert; Belege, die zu keinem Text passen, bleiben als Hinweis stehen.

**In Zotero gelöschte Texte:** Löschen Sie in Zotero einen Eintrag, den ein Forschungsstand oder eine gespeicherte Antwort zitiert, behält Zotivity dessen Kurzangaben (Titel, Personen, Jahr, DOI). Gibt es vom selben Werk noch eine Kopie – etwa nachdem Sie eine Dublette gelöscht haben –, zeigen die Belege automatisch auf diese; stehen danach zwei gleiche Belege nebeneinander, bleibt einer. Gibt es keine Kopie mehr, bleibt der Beleg lesbar («Autor Jahr» statt «o. A. o. J.»), und die Prüfung meldet ihn. Korrigierte Angaben in Zotero (z. B. Name oder Jahr) erscheinen in den Belegen und im Literaturverzeichnis automatisch; den vom Sprachmodell geschriebenen Fliesstext ändert das nicht.

Ein Klick auf einen Beleg im Text öffnet eine kleine Auswahl: **In Zotero anzeigen** (wählt den Eintrag in Zotero aus) oder **PDF in Zotero öffnen** (an der zitierten Seite). Hat ein Beleg keine Seitenangabe, sucht Zotivity im zitierten Text die Stelle, die der belegten Aussage am nächsten kommt, und öffnet die PDF dort; die Auswahl nennt dann die PDF-Seite. Diese Seite wird nur zum Öffnen verwendet, nicht in den Text geschrieben. Bei mehreren Seiten („S. 1, 9“ oder „12–14“) gilt die erste. Wohin die Belege in Exporten (Markdown, Notiz in Zotero) verlinken, legt **Einstellungen → Zotero und Export → Links der Belege in Exporten** fest. Ausgabe: **Kopieren**, **Exportieren** als Word, LaTeX oder Markdown, oder **Als Notiz in Zotero**. Alle Exporte enthalten am Ende die „Methode der Literatursuche“ mit Korpora, Suchanfragen und Treffern, und dort auch, wann der Forschungsstand erstellt wurde. Die Liste links zeigt Datum und Uhrzeit der Erstellung (im Tooltip auch die letzte Änderung).

## Export nach Word und LaTeX

Antworten, Textstellen und Forschungsstände lassen sich kopieren und exportieren. Belege und Literaturverzeichnis stammen aus Zotero, damit sie dort weiter bearbeitbar bleiben.

### Word (.docx)

Antworten und Forschungsstände haben in Word:

- **nummerierte Überschriften** (1, 1.1, 1.1.1) mit den Formatvorlagen *Überschrift 1–3*. Word nummeriert selbst, also auch Überschriften, die Sie später einfügen.
- ein **Inhaltsverzeichnis** mit Seitenzahlen (Word-Verzeichnis, ab zwei Überschriften).
- die **Seitenzahl** rechts unten auf jeder Seite.
- unter dem Titel gelb unterlegt den Vermerk **„Erstellt mit Zotivity (Modell), Status: nur maschinell, ungeprüft.“** Er nennt das Hauptmodell, das den Text geschrieben hat, bei mehreren alle. Bei Forschungsständen, die vor Version 1.3.7 geschrieben wurden, ist das Modell nicht gespeichert; dort steht das aktuell eingestellte Hauptmodell. Löschen oder ändern Sie den Vermerk, wenn Sie den Text geprüft haben.

Exportierte Textstellen und Literaturlisten schreibt kein Sprachmodell; sie haben nur die Seitenzahlen.

Beim ersten Öffnen fragt Word, ob es die **Felder aktualisieren** soll. Mit **Ja** stimmen die Seitenzahlen im Inhaltsverzeichnis genau; mit **Nein** bleiben geschätzte Zahlen stehen, die um eine Seite abweichen können. Nach dem Speichern in Word fragt es nicht mehr. Wenn sich der Text ändert: ins Inhaltsverzeichnis klicken und **F9** drücken.

Jeder Beleg ist ein **Zotero-Feld**, das Literaturverzeichnis ebenfalls – genau so, als hätten Sie die Belege mit dem Zotero-Plugin für Word eingefügt. Nach dem Öffnen in Word:

1. Im Reiter **Zotero** auf **Refresh** klicken. Zotero formatiert Belege und Literaturverzeichnis im eingestellten Stil.
2. Belege lassen sich wie gewohnt mit **Add/Edit Citation** ändern; **Document Preferences** wechselt den Zitierstil (zu „o. S.“ siehe unten).

Damit das funktioniert, müssen die Einträge in der Zotero-Bibliothek vorhanden sein, mit der Word arbeitet. Einträge aus Gruppen werden über die Gruppe verknüpft. Mit installiertem Zotivity-Plugin sind die Belege immer genau mit den Einträgen verknüpft, auch in einer nicht synchronisierten Bibliothek. Ist Zotero beim Export geschlossen, erzeugt Zotivity die Belege aus den gespeicherten Metadaten; das Feld bleibt mit dem Eintrag verknüpft, das Literaturverzeichnis ist dann schlichter formatiert, bis Sie in Word auf Refresh klicken.

### LaTeX (.tex)

Die .tex-Datei ist sofort übersetzbar: Belege stehen als `\parencite[S.~12]{schluessel}`, die BibTeX-Daten aus Zotero in einer `filecontents`-Umgebung am Anfang. Übersetzen mit pdflatex oder lualatex und **biber**. Die erzeugte `literatur.bib` lässt sich auch in Zotero importieren oder durch die eigene Better-BibTeX-Datei ersetzen.

### Kopieren und Markdown

- **Als Text** kopiert den Text mit Kurzbelegen (Autor, Jahr, Seite) und Literaturverzeichnis.
- **Formatiert für Word** kopiert dasselbe mit Überschriften und Hervorhebungen zum Einfügen in Word, Mail oder andere Programme (ohne Zotero-Felder).
- **Markdown (.md)** speichert eine Textdatei mit Kurzbelegen und Literaturverzeichnis.

Den Zitierstil für Exporte wählen Sie unter **Einstellungen → Zotero und Export** aus den Stilen, die in Zotero installiert sind (neue Stile in Zotero unter *Einstellungen → Zitieren* installieren, dann in Zotivity die Liste aktualisieren). Fussnotenstile werden noch nicht unterstützt. Die Sprache des Literaturverzeichnisses folgt der Sprache der KI-Ausgaben.

### Seitenzahlen und „o. S.“

Belege nennen die **gedruckte Seitenzahl** (aus Kopf- oder Fusszeile), nicht die Seite der PDF-Datei – Gillingham (2019) in *Child Abuse Review* 28: 114–126 wird also mit „S. 114“ belegt, auch wenn die PDF mit Seite 1 beginnt. Der Link in die PDF führt trotzdem an die richtige Stelle. Hat eine Quelle keine Seitenzahlen (Berichte, Webseiten, manche Preprints), steht **„o. S.“** – bei wörtlichen Zitaten, nicht bei jedem sinngemässen Beleg.

Wie „o. S.“ in Word in den Zotero-Beleg kommt, hängt vom Stil ab; die Einstellungen zeigen einen Musterbeleg:

- Setzt der Stil die Seite **ohne** Bezeichnung (z. B. „(Müller 2019: 114)“), kommt „o. S.“ als Seitenangabe in den Beleg – das Trennzeichen setzt der Stil selbst, auch bei „ebd.: o. S.“.
- Setzt der Stil **„S.“** vor die Seite (z. B. APA: „(Müller, 2019, S. 114)“), wäre das „S. o. S.“; dann kommt „, o. S.“ als **Suffix** in den Beleg (in Word im Zotero-Dialog des Belegs sichtbar und änderbar), mit dem Trennzeichen des Stils.

Den Stil später besser in Zotivity ändern und neu exportieren statt in Word: Die Kennzeichnung ist an den gewählten Stil angepasst. Text und Kennzeichnung („o. S.“) lassen sich unter *Kennzeichnung ohne Seitenzahl* ändern oder leeren.

## CSL-Editor

Zitierstile (CSL) legen fest, wie Belege und Literaturverzeichnis aussehen. Im **CSL-Editor** passen Sie einen bestehenden Stil an – etwa den Ihrer Hochschule – und installieren ihn in Zotero. Die Vorschau rechnet mit **citeproc-js**, derselben Software, mit der Zotero Zitate erzeugt: Was Sie sehen, erscheint auch in Word.

> **Erste Version:** Der CSL-Editor befindet sich noch in Entwicklung. Hinweise, Fehlermeldungen und Beiträge sind willkommen – als Issue oder Pull Request auf [GitHub](https://github.com/avibecoder42/Zotivity/issues).

### Stile finden und übernehmen

Links stehen drei Listen: **Eigene** (in Zotivity bearbeitete Stile), **Zotero** (in Zotero installierte Stile) und **zotero.org** (Suche in den rund 10 000 Stilen des Zotero-Stilverzeichnisses, filterbar nach Format). Die Liste von zotero.org wird erst bei einer Suche geladen (einmalig rund 300 KB) und danach nur abgefragt, wenn sie sich geändert hat. Ausserdem lässt sich eine .csl-Datei importieren.

Fremde Stile sehen Sie zuerst nur in der Vorschau. **Als eigenen Stil übernehmen** legt eine Kopie mit eigenem Namen und eigener Kennung an – das Original bleibt unverändert und wird beim Installieren nicht überschrieben. Bei **abhängigen Stilen** (viele Zeitschriftenstile verweisen nur auf einen Elternstil) entsteht eine eigenständige Kopie des Elternstils.

### Bearbeiten in der Vorschau

Die Vorschau zeigt Belege im Text (mit Seitenangabe) und Einträge im Literaturverzeichnis für typische Dokumenttypen: Buch, Sammelbandbeitrag, Zeitschriftenartikel, Artikel mit vier Autor:innen, Zeitungsartikel, Webseite, Hochschulschrift, Bericht und herausgegebenes Buch. Gibt es in Ihrer Bibliothek einen passenden Eintrag, nimmt Zotivity ihn (den vollständigsten; bei Artikeln mit der passenden Zahl Autor:innen, beim herausgegebenen Buch nur mit Herausgeber:innen) – sonst ein erfundenes englisches Beispiel. Einzelne eigene Einträge kommen unten über die Suche dazu. Die Sprache der Vorschau (Begriffe wie „S.“ oder „Hrsg.“) ist wählbar.

**Eintragsarten wählen …** legt fest, welche Arten die Vorschau zeigt: Standardbeispiele lassen sich abwählen, und alle weiteren Arten, die Zotero kennt, kommen dazu – etwa Gerichtsentscheidung, Gesetz, Konferenzbeitrag, Vortrag, Film oder Datensatz. Die Liste und die Namen liefert Zotero selbst (zuletzt gespeicherte Fassung, wenn Zotero nicht läuft). Auch hier kommt das Beispiel aus Ihrer Bibliothek, wo es einen Eintrag dieser Art gibt; der Schalter oben im Fenster lässt stattdessen nur erfundene Beispiele zeigen. Das × an einem Beispiel blendet es aus, **Standardauswahl wiederherstellen** stellt die neun Standardbeispiele wieder her. Die Auswahl gilt für alle Stile. Hat ein Stil für eine Art keine eigene Regel, zeigt die Vorschau, wie er sie allgemein darstellt.

**Sammlung …** zeigt die Einträge einer Zotero-Sammlung (mit Untersammlungen, höchstens 40) als Beispiele – etwa eine Sammlung mit typischen Fällen, an denen Sie einen Stil prüfen. Im Fenster wählen Sie die Sammlung aus Ihren Bibliotheken; **Nur diese Sammlung zeigen** blendet die Eintragsarten aus. Oben steht dann die Sammlung mit der Zahl der Einträge; ihr × hebt die Auswahl wieder auf.

**Klicken Sie auf einen Teil eines Belegs**, etwa auf die Jahreszahl: Rechts erscheinen genau die Eigenschaften dieses Bausteins – Text davor und danach, kursiv, fett, Kapitälchen, Gross-/Kleinschreibung; bei Namen „und“ oder „&“, Reihenfolge, Initialen und ab wie vielen Namen „et al.“ steht; bei Daten die Form; bei Seitenangaben „S.“ oder „Seite“. Die Leiste oben im Panel zeigt den Weg vom Text bzw. Verzeichnis über die Bausteine bis zum angeklickten Teil; ein Klick darauf wählt diese Ebene – etwa die Stelle, an der ein Baustein im Verzeichnis steht. Teile lassen sich verschieben, entfernen oder um ein Feld ergänzen.

**Verschieben:** **Früher** und **Später** tauschen mit dem Nachbarn; am Anfang bzw. Ende einer Gruppe verlässt der Teil die Gruppe. **Ganz nach vorne** und **Ganz nach hinten** setzen ihn an den Anfang bzw. das Ende des Eintrags (genauer: der äussersten Gruppe). Steht der gewählte Teil allein – wie das Jahr im Baustein „date“ –, verschiebt Zotivity die nächsthöhere Ebene: die Stelle des Bausteins im Verzeichnis oder die ganze Bedingung („wenn Buch …, sonst …“), deren Fälle in ihrer Reihenfolge bleiben. Ein Hinweis sagt, was verschoben wird. So steht etwa das Jahr mit einem Klick auf **Ganz nach hinten** am Schluss des Eintrags.

**„et al.“** braucht zwei Zahlen: **„et al.“ ab … Namen** (ab wie vielen Namen gekürzt wird) und **Davon nennen** (wie viele davor stehen bleiben). APA kürzt im Text ab 3 Namen auf den ersten, manche Verzeichnisse ab 6 Namen auf die ersten 3. Unter den Feldern steht ein Beispiel der Einstellung.

Viele Stile verwenden Bausteine (Makros) an mehreren Stellen. Liegt der gewählte Teil in einem solchen Baustein, sagt das Panel, an wie vielen Stellen er wirkt. Oft teilen sich Belege im Text und Literaturverzeichnis einen Baustein, etwa für das Jahr. Dann erscheint **Änderung gilt**: Vorgegeben ist der Teil, in den Sie geklickt haben (**nur im Text** bzw. **nur im Verzeichnis**). Bei der ersten Änderung bekommt dieser Teil eine eigene Kopie des Bausteins (z. B. „date-bibliography“), der andere bleibt unverändert. Mit **in Text und Verzeichnis** wirkt die Änderung in beiden. Nach jeder Änderung sind die betroffenen Beispiele markiert („Die letzte Änderung betrifft 5 von 9 Beispielen“). Ohne Auswahl zeigt das Panel Einstellungen für den ganzen Stil, z. B. „et al.“ in Belegen und Verzeichnis, hängender Einzug oder Seitenbereiche.

### Code und frühere Fassungen

Unter **Code** steht der Stil als XML. Änderungen erscheinen sofort in der Vorschau; Fehler werden mit Zeile und Spalte gemeldet. **Zur Auswahl springen** markiert den in der Vorschau gewählten Baustein im Code. Was die Klick-Bearbeitung nicht abdeckt (z. B. Sortierung, Disambiguierung, neue Bedingungen je Dokumenttyp), lässt sich hier bearbeiten.

**Rückgängig** und **Wiederholen** (Strg+Z) gelten für alle Änderungen. **Speichern** (Strg+S) legt die bisherige Fassung unter **Frühere Fassungen** ab (die letzten 30).

### In Zotero installieren

**In Zotero installieren** übergibt den gespeicherten Stil dem Zotivity-Plugin, das ihn mit der Zotero-eigenen Funktion installiert. Der Stil steht danach sofort in Zotero, im Word-Plugin und in Zotivity (**Einstellungen → Zotero und Export**) zur Wahl. Installieren Sie einen geänderten Stil erneut, ersetzt er die frühere Fassung in Zotero. Ohne aktuelles Plugin speichert Zotivity den Stil als .csl-Datei; in Zotero dann **Einstellungen → Zitieren → „+“** wählen und die Datei öffnen.

## Einstellungen

- **Sprachmodelle** – Anbieter, API-Schlüssel, Haupt- und Hilfsmodell mit Empfehlungen, Denktiefe, Preise, Kosten (Schätzung) und Modell-Infos.
- **Embedding** – Anbieter (eingebaut, Ollama, Cloud), Modellkatalog mit Download und Kurztest, Namenssuche auf Hugging Face, gespeicherte Indizes, Modellvergleich; Laufzeit (CPU-Threads, gleichzeitige Abschnitte, Entladen nach Leerlauf, zentraler Modellkatalog).
- **Index** – automatisch im Hintergrund und in Etappen, Schutz für grosse Bibliotheken (eigener Prozess, Zeitlimit, wach halten, Warten bei Ausfall des Embedding-Dienstes), Dubletten (Rückfrage, bevorzugte Bibliothek), Sicherung des Index.
- **Zotero und Export** – Verbindung, Schreibzugriff, Notizen für Auswertungsblätter, Ziel der Beleg-Links in Exporten des Forschungsstands (PDF-Seite oder Zotero-Eintrag), Zitierstil für Exporte (aus den in Zotero installierten Stilen, mit Musterbeleg), Kennzeichnung ohne Seitenzahl, Zotero-Plugin.
- **Sprache** – Sprache der Oberfläche und der Hilfe; Sprache der KI-Ausgaben (Antworten, Auswertungsblätter, Forschungsstand). „Wie die Frage“ antwortet in der Sprache der Frage. Wörtliche Zitate bleiben immer in der Originalsprache.
- **Darstellung** – System, Hell, Grau oder Dunkel. Die Titelleiste des Programmfensters passt sich an: unter Windows 11 in den Farben der Oberfläche, unter Windows 10 hell oder dunkel.
- **Experten** – Presets sowie alle Such-, Antwort-, Forschungsstand-, Zerlegungs- und Einlesewerte. Geänderte Werte sind markiert und lassen sich einzeln zurücksetzen. Eigene Presets lassen sich als Datei weitergeben.
- **Programm & Daten** – Updates, Kennzahlen des Index, Sicherung aller Daten und Import, Speicherorte (Daten, Einstellungen, Protokolle) und Beenden.

Das Programmfenster passt sich beim ersten Start dem Bildschirm an und merkt sich danach Grösse und Position. Auf sehr breiten Bildschirmen wird der Inhalt höchstens im Format 16:9 dargestellt und mittig angeordnet.

### Updates

Neue Versionen erscheinen auf GitHub. Beim Start fragt Zotivity dort nach der neuesten Version und meldet eine neue einige Sekunden später; **Nach Updates suchen** fragt jederzeit. **Jetzt aktualisieren** lädt den Installer, prüft seine Prüfsumme (SHA-256), beendet Zotivity und startet es nach der Installation neu. Einstellungen, Index, Korpora und Schlüssel bleiben erhalten. **Versionen auf GitHub** öffnet die Seite mit allen Versionen und ihren Änderungen.

Die Abfrage geht an github.com; GitHub sieht dabei die IP-Adresse des Rechners, sonst nichts. Wer das nicht will, wählt das Kontrollkästchen **Beim Start nach Updates suchen** schon bei der Installation ab oder schaltet es hier aus. Ein späteres Update aus dem Programm behält diese Wahl. Die Update-Quelle ist fest und lässt sich nicht ändern – so kann niemand über die Einstellungen einen fremden Installer unterschieben.

### Sicherung und Umzug auf einen neuen Rechner

Unter **Programm & Daten → Sicherung** packt Zotivity alles, was sich nicht aus Zotero wiederherstellen lässt, in eine ZIP-Datei „Zotivity-Sicherung-Datum-Zeit.zip“: Index, Projekte, Korpora, Chats, Forschungsstände, Auswertungsblätter, Recherchen, Kostenverlauf, Einstellungen, eigene Zitierstile und eigene Embedding-Modelle (nur die Angaben, nicht die Modelldateien). API-Schlüssel gehören nie dazu; sie bleiben im Schlüsselspeicher des Betriebssystems.

- **Ordner** wählen, z. B. in switchdrive, OneDrive oder auf einem USB-Stick. **Automatisch** täglich (nach Indexierläufen und kurz nach dem Start) oder wöchentlich, oder **nur von Hand** mit **Jetzt sichern**. Es bleiben die **zwei neuesten**; frühere Sicherungsordner „Zotivity-Sicherung-…“ zählen mit und verschwinden so nach und nach. Andere Dateien im Ordner fasst Zotivity nie an.
- **Speicherplatz:** Vor jeder Sicherung prüft Zotivity den Platz im Ordner (erwartete Grösse plus 10 %, mindestens 200 MB). Reicht er nur ohne die ältere Sicherung, wird diese zuerst gelöscht – die neuere bleibt. Reicht er auch dann nicht, bricht die Sicherung mit „Braucht etwa …, frei sind …“ ab; eine automatische Sicherung wird übersprungen und auf der Startseite gemeldet. Die Karte zeigt die Grösse der letzten Sicherung, den freien Platz und die erwartete Grösse der nächsten. In einem Cloud-Ordner prüft Zotivity nur die Festplatte, nicht das Kontingent in der Cloud.
- **Sicherung importieren …** wählt eine ZIP-Datei (oder einen früheren Sicherungsordner); die Liste der Sicherungen hat dafür auch **Importieren …**. Zotivity zeigt, woher und von wann sie stammt, und warnt: **Alle bisherigen Daten werden ersetzt.** Vorher legt es eine **Sicherheitskopie** der jetzigen Daten im Datenordner an („Vor-Import-….zip“; mit ihr lässt sich der Import rückgängig machen, sie wird nach einer Woche mit der nächsten Sicherung gelöscht). Reicht der Platz dafür nicht, fragt Zotivity ausdrücklich, ob ohne Sicherheitskopie importiert werden soll. Dann prüft es die Sicherung (Prüfsummen, Datenbanken) und startet neu; erst beim Start werden die Dateien ersetzt. Geht dabei etwas schief, bleiben die bisherigen Daten. Eine Sicherung aus einer neueren Version von Zotivity wird abgelehnt – zuerst aktualisieren. Während eine Indexierung oder ein anderer Auftrag läuft, ist der Import gesperrt.
- **Neuer Rechner:** Zotivity und Zotero installieren, Zotero synchronisieren lassen, dann die Sicherung importieren. Eingetragene Ordner (Sicherungsordner, Download-Ordner für „Selbst holen“) sucht Zotivity unter dem neuen Benutzerordner; fehlen sie, gilt der Standard, und der Bericht nach dem Import nennt es. Hat der neue Rechner weniger Kerne, stehen die CPU-Threads wieder auf „automatisch“. Danach fehlen noch: API-Schlüssel (der Bericht nennt die Anbieter), die Modelldatei des eingebauten Embedding-Modells (dasselbe Modell herunterladen, sonst passt der Index nicht), der Zugriff auf Zotero und das Zotero-Plugin – die Einrichtung zeigt, was offen ist. Zotero selbst gehört nicht in die Sicherung: Mit Zotero-Sync gleicht Zotivity die Bibliothek neu ab, ohne die Texte erneut zu lesen. Ohne Zotero-Sync bekommt „Meine Bibliothek“ auf dem neuen Rechner neue Schlüssel – dann passt der Index nicht.
- Für ein einzelnes Projekt gibt es weiterhin den Projekt-Export als `.zoty`-Datei.

## Datenschutz und Daten

- Index, Projekte, Chats und Forschungsstände liegen lokal im Datenordner (Einstellungen → Programm & Daten). Er liegt bewusst nicht in einem synchronisierten Ordner.
- Mit einem lokalen Embedding-Modell (eingebaut oder Ollama) verlassen die Texte den Rechner beim Indexieren nicht. Mit einem Cloud-Embedding gehen alle Textabschnitte an den Anbieter. Die eingebaute Laufzeit nimmt nur Anfragen von Zotivity an (zufälliger Schlüssel, nur 127.0.0.1) und greift nie aufs Netz zu; Hugging Face wird nur für Downloads per Knopf und für die Namenssuche angefragt.
- Beim Fragen und beim Forschungsstand gehen die gefundenen Textstellen bzw. die Texte der Auswahl an den Anbieter des Sprachmodells. Mit Ollama als Sprachmodell bleibt alles lokal.
- **Abbildungen** gehen nur an das Sprachmodell, wenn Sie sie beschreiben lassen („Beschreiben“, „Abbildung beschreiben und neu antworten“) oder „Nach jedem Indexieren automatisch beschreiben“ einschalten: Bildunterschrift, Text der Seite und – für Modelle, die Bilder verstehen – ein Bild der Abbildung.
- **Suchen** arbeitet ganz ohne Sprachmodell.
- Beim Start fragt Zotivity auf GitHub nach einer neuen Version (abschaltbar bei der Installation und unter Einstellungen → Programm & Daten). Dabei geht nur die Anfrage selbst an GitHub, keine Daten aus Zotivity. Das ist die einzige Verbindung, die Zotivity von sich aus aufbaut; die Datenschutzerklärung (PRIVACY.de.md im Repository, auch im Installer) nennt alle.
- API-Schlüssel liegen verschlüsselt im Anmeldeinformationsspeicher des Betriebssystems.
- Eine **Sicherung** (ZIP) enthält Volltextabschnitte, Chats, Forschungsstände und den Kostenverlauf, aber keine Schlüssel. Liegt der Sicherungsordner in einem Cloud-Ordner, gehen diese Daten an den Cloud-Dienst.
- Zotivity verändert Zotero nur mit Schreibzugriff und nur auf Ihren Auftrag: Notizen für Auswertungsblätter, Sammlungen für den Forschungsstand.

### Verlagslizenzen und Training

Viele Texte in Zotero stammen aus lizenzierten Zeitschriften und E-Books. Ob solche Texte an einen KI-Dienst gehen dürfen, regeln die Lizenzverträge der Bibliotheken mit den Verlagen. Meist gilt:

- Erlaubt sind KI-Dienste, die mit den Texten nicht trainieren und sie nicht weitergeben. Einzelne Verlage verlangen, dass der Anbieter das vertraglich zusichert, oder begrenzen die Menge (z. B. IEEE: mehr als 100 Dokumente nur mit Bewilligung).
- Lokal (Ollama, eingebautes Embedding-Modell) oder auf einem Server der eigenen Hochschule ist meist mehr erlaubt.
- Was Sie veröffentlichen, darf lizenzierte Inhalte nur als Zitat enthalten. Open Access unter CC BY ist frei.

Die Regeln unterscheiden sich je Hochschule und Verlag – massgebend ist die Übersicht Ihrer Bibliothek (an der FHNW: Bibliothek FHNW → E-Medien → Hinweise → „Verwendung von lizenzierten Inhalten in generativen KI-Tools“). Zotivity schickt Texte nur an den Anbieter, den Sie einstellen, und gibt keine Rechtsauskunft.

Ob ein Anbieter mit den Daten aus der API trainieren darf, laut seinen Bedingungen (Stand Dezember 2026):

- **Anthropic (Claude):** nein.
- **OpenAI:** nein, ausser Sie willigen ausdrücklich ein.
- **Google Gemini:** In der Gratisstufe (Cloud-Projekt ohne Abrechnung) darf Google Eingaben und Antworten zur Verbesserung seiner Produkte nutzen und von Menschen lesen lassen. Für Nutzende in der Schweiz, im EWR und in Grossbritannien gelten laut Google immer die Bedingungen der bezahlten Dienste, also kein Training.
- **Mistral:** ja, bis Sie es abschalten: admin.mistral.ai → Privacy → „Anonymous improvement data“. Für Vorschau- und Labs-Modelle gilt das Abschalten nicht.
- **DeepSeek:** ja, laut Datenschutzerklärung (Widerspruch per E-Mail an privacy@deepseek.com); die Daten werden in China verarbeitet.
- **OpenAI-kompatible Server:** Es gelten die Bedingungen des Betreibers.

Zotivity zeigt diese Angaben unter Einstellungen → Sprachmodelle beim Anbieter (bei Mistral und DeepSeek als Warnung) und unter Einstellungen → Embedding bei Embedding-Modellen in der Cloud – mit ihnen geht jeder indexierte Text an den Anbieter. Ob ein Schlüssel zu einem Gratis- oder einem bezahlten Konto gehört, sieht Zotivity nicht – im Zweifel die Einstellungen beim Anbieter prüfen.

## Probleme lösen

### Zotero ist nicht erreichbar

Läuft Zotero, und ist die lokale Schnittstelle eingeschaltet (Kapitel Einrichtung)? Die Statusleiste zeigt den Zustand; **Prüfen** unter Einstellungen → Zotero und Export fragt neu ab.

### Schreibzugriff: Es erscheint kein Dialog

Der Dialog von Zotero liegt oft hinter anderen Fenstern. In der Taskleiste auf Zotero klicken. Erscheint nach der Freigabe weiterhin „nicht freigegeben“, die Seite mit **Prüfen** aktualisieren; gilt die Freigabe nur für diese Sitzung, steht das daneben – beim nächsten Mal in Zotero „Entscheidung merken“ wählen.

### Ollama läuft nicht

Ollama von ollama.com installieren und starten, dann unter Einstellungen → Embedding **Erneut prüfen**. Fehlt das Modell, bietet Zotivity den Download an.

### Die eingebaute Laufzeit startet nicht

Meldet Zotivity, dass die Laufzeit oder eine ihrer Dateien fehlt, Zotivity neu installieren. Virenscanner entfernen gelegentlich Programmdateien, die sie nicht kennen (Fehlalarm); dann den Ordner von Zotivity im Virenscanner als vertrauenswürdig eintragen. Bricht das Laden eines Modells ab, steht die Ursache im Protokoll `llama-<Modell>.log` (Einstellungen → Programm & Daten → Protokolle). Bei eigenen Modellen ist oft die Bauweise nicht unterstützt.

### Indexierung ist langsam

Lokale Modelle sind auf Laptops langsam; die Zeit pro 100 Seiten zeigt der Modellkatalog. Möglichkeiten: ein schnelleres Modell aus der Gruppe *Schnell* wählen, in Etappen nachts indexieren, weniger Texte pro Korpus wählen oder ein Cloud-Embedding verwenden. Mit Ollama lässt sich auch eine Grafikkarte nutzen (Einstellungen → Embedding → Ollama → Gerät).

### Antworten finden nichts

Prüfen Sie, ob die gewählten Korpora indexierte Texte haben (Index → Korpora), und ob sie mit dem aktiven Embedding-Modell schon eingebettet sind – nach einem Modellwechsel zeigt ein Hinweis über den Antworten, wie viele Texte erst durchsuchbar sind, mit **Jetzt einbetten** und **Zurück zu …**. Mehrfachsuche und mehr Textstellen (Preset „gründlich“) helfen bei breiten Fragen.

### Knöpfe reagieren nicht

Zeigt eine Ansicht einen Anzeigefehler, **Neu laden** wählen. Hilft das nicht, Zotivity beenden und neu starten. Die Protokolle (Einstellungen → Programm & Daten) helfen bei der Fehlersuche.
