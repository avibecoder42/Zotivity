<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/banner-de-dark.png">
    <img src="docs/img/banner-de-light.png" alt="Zotivity – Umfassendes wissenschaftliches Arbeiten mit Zotero. Recherche, belegte Antworten und geprüfte Forschungsstände.">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/avibecoder42/Zotivity/releases/latest"><img src="https://img.shields.io/github/v/release/avibecoder42/Zotivity?label=release&color=4a43c4" alt="Neueste Version"></a>
  <a href="https://github.com/avibecoder42/Zotivity/releases"><img src="https://img.shields.io/github/downloads/avibecoder42/Zotivity/total?color=4a43c4" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/platform-Windows-4a43c4" alt="Plattform: Windows">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/avibecoder42/Zotivity?color=4a43c4" alt="Lizenz: MIT"></a>
  <a href="#vibe-coded"><img src="https://img.shields.io/badge/vibe--coded%20with-Claude-d97757" alt="Vibe-coded mit Claude"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Deutsch</b></p>

**Zotivity** (vormals ZotLLM) ist eine Desktop Applikation, die mit Zotero zusammenarbeitet und **umfassendes
wissenschaftliches Arbeiten** ermöglicht: von der Recherche in Fachdatenbanken und dem Sichten der Treffer über das Lesen und
Befragen der Quellen bis zum geprüften Forschungsstand mit Belegen bis auf die Seite.

Die Arbeit ist in **Projekte** gegliedert, jedes mit eigenen **Wissenskorpora**: Ein Korpus ist eine Auswahl von
Zotero-Sammlungen oder ganzen Bibliotheken, auch aus Gruppen. Zotivity liest die PDFs, Word-Dokumente und weiteren Texte der
Korpora samt Seitenzahlen und indexiert sie auf dem eigenen Rechner. Fragen und Forschungsstände stützen sich dann genau auf
die Texte des Projekts. Die **Anleitung** im Programm führt durch diese Schritte, mit Links und dem Stand im aktiven Projekt.

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/img/feature-research.svg" width="40" height="40" alt=""><br><b>Recherche</b><br>Von der Fragestellung bis zur ausgewählten Literatur in Zotero: Suchstrings für offene Datenbanken, RIS-Import, Pool ohne Duplikate, Screening, Volltexte und ein Flussdiagramm im Stil von PRISMA.</td>
    <td width="50%" valign="top"><img src="docs/img/feature-ask.svg" width="40" height="40" alt=""><br><b>Fragen</b><br>Fragen an die eigenen Texte und ihre Abbildungen, beantwortet nur aus den gefundenen Textstellen. Jeder Beleg öffnet die Textstelle mit Seite.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="docs/img/feature-review.svg" width="40" height="40" alt=""><br><b>Forschungsstand</b><br>Von der Suchstrategie bis zur geprüften Synthese: Jeder Beleg und jedes wörtliche Zitat wird an den PDFs geprüft.</td>
    <td width="50%" valign="top"><img src="docs/img/feature-search.svg" width="40" height="40" alt=""><br><b>Suchen</b><br>Schnelle Suche über die eigene Bibliothek und alle Gruppen, ohne Sprachmodell. Literaturangaben im eigenen Zitierstil kopieren oder eine Auswahl exportieren.</td>
  </tr>
</table>

Die Sprachmodelle sind frei wählbar: **Claude, ChatGPT (OpenAI), Gemini, DeepSeek, Mistral** per API oder lokale Modelle über
**Ollama**. Embedding-Modelle laufen zudem **eingebaut** (llama.cpp), ganz auf dem eigenen Rechner, mit einem geprüften
Modellkatalog. API-Schlüssel liegen verschlüsselt im Schlüsselspeicher des Betriebssystems. Läuft unter Windows; Pfade,
Schlüsselspeicher und Startskripte sind für macOS und Linux angelegt.

Dazu kommt ein **CSL-Editor**: Zitierstil auf zotero.org suchen, per Klick auf die Vorschau anpassen und direkt in
Zotero installieren. Er ist eine erste Version und noch in Entwicklung – Hinweise und Beiträge sind willkommen
([Issues](https://github.com/avibecoder42/Zotivity/issues)).

Neu in 1.1: **Recherche**, der Schritt vor dem Forschungsstand, mit freiwilligen KI-Vorschlägen; entscheiden tust du.
Siehe [Recherche](#recherche).

Neu in 1.2: **Mistral** als Sprachmodell; die Recherche zeigt den Stand und den nächsten Schritt; **Suchen** gilt für alle
Projekte.

Neu in 1.3: **Abbildungen** – Bilder und Diagramme in den PDFs werden beim Einlesen gefunden und von einem
Sprachmodell beschrieben (mit dem Bild, wenn es Bilder versteht); fragen z. B. «Beschreibe Abbildung 1 in …». Ein
neuer PDF-Leser (PDFium) liest Text und Seitenzahlen; Texte mit Fehler lassen sich je Korpus erneut versuchen. Siehe
[Erste Schritte](#erste-schritte).

<p align="center"><img src="docs/screenshots/de/ask.png" alt="Fragen: Antwort mit nummerierten Belegen und der zitierten Textstelle"></p>
<p align="center"><sub>Antworten mit Belegen; ein Klick zeigt die Textstelle mit Seite. Demo-Bibliothek mit erfundenen Quellen.</sub></p>

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/screenshots/de/review.png" alt="Forschungsstand: Prüfschritt mit Kennzahlen und dem belegten Text"><br><sub>Forschungsstand: Jeder Beleg und jedes Zitat wird an den Quellen geprüft</sub></td>
    <td width="50%" valign="top"><img src="docs/screenshots/de/search.png" alt="Suchen: Treffer mit drei ausgewählten Einträgen und der Auswahlleiste"><br><sub>Suchen ohne Sprachmodell, mit Auswahl zum Kopieren, Exportieren oder Befragen</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="docs/screenshots/de/research-strategy.png" alt="Recherche: Konzeptblöcke mit KI-Vorschlägen und Suchstrings je Datenbank"><br><sub>Recherche: Konzeptblöcke mit KI-Vorschlägen, Suchstrings und Trefferzahlen je Datenbank</sub></td>
    <td width="50%" valign="top"><img src="docs/screenshots/de/guide.png" alt="Anleitung: die vier Schritte mit Links und dem Stand im aktiven Projekt"><br><sub>Die Anleitung: vier Schritte mit Links und dem Stand im aktiven Projekt</sub></td>
  </tr>
</table>

<a name="vibe-coded"></a>

> **Vibe-coded.** Zotivity wurde von **Claude** geschrieben (dem KI-Modell von Anthropic, in Claude Code) – das
> Programm, das Zotero-Plugin, die Installationsskripte, die Tests und die Dokumentation. Initiiert hat das Projekt
> [avibecoder](https://github.com/avibecoder42): avibecoder hat festgelegt, was entsteht, jede Version im Forschungsalltag getestet und über
> jeden nächsten Schritt entschieden; von Hand geschrieben wurde kein Code. Bitte den Code in diesem Bewusstsein lesen:
> Er ist umfangreich getestet (rund 490 automatische Tests), aber nicht Zeile für Zeile von einer Entwicklerin oder
> einem Entwickler geprüft.

> **Als Werkzeug nutzen, nicht als Ersatz für die eigene wissenschaftliche Arbeit.** Siehe
> [Werkzeug statt Ersatz – die Gefahr des Deskilling](#werkzeug-statt-ersatz--die-gefahr-des-deskilling).

Zotivity ist ein unabhängiges Projekt und steht in keiner Verbindung zu Zotero oder der Corporation for Digital
Scholarship. Zotero ist eine eingetragene Marke der Corporation for Digital Scholarship.

---

## Werkzeug statt Ersatz – die Gefahr des Deskilling

Zotivity kann suchen, zusammenfassen und Entwürfe schreiben. Genau deshalb kann es die Fähigkeiten schwächen, von
denen wissenschaftliche Arbeit lebt: genau lesen, Befunde gewichten, eine Argumentation aufbauen und in eigenen Worten
schreiben. Je mehr davon man abgibt, desto weniger übt man es.

- **Die wissenschaftliche Arbeit nicht abgeben.** Antworten und Forschungsstände sind Entwürfe aus gefundenen
  Textstellen – keine fertigen Texte. Erzeugten Text nicht als eigene Arbeit einreichen. Die Regeln der eigenen
  Hochschule zum KI-Einsatz beachten und offenlegen, wofür das Werkzeug verwendet wurde.
- **Die Quellen lesen.** Jeder Beleg führt zur Originalstelle (ein Klick öffnet die PDF auf der Seite). Prüfen, ob die
  Aussage dort wirklich steht und richtig wiedergegeben ist: Zusammenhang, Einschränkungen, Stichprobe, Grenzen.
- **Kritisch gegenprüfen.** Zotivity prüft wörtliche Zitate gegen den PDF-Text – nicht aber sinngemässe Wiedergaben,
  Deutungen oder die Gewichtung von Studien. Sprachmodelle ordnen falsch zu, verallgemeinern zu stark und lassen
  widersprechende Befunde weg. Die Grundlage ist auf die eigene Bibliothek beschränkt und auf das, was die Suche findet.
- **Das Denken selbst behalten.** Fragestellung, Gliederung und Argumentation selbst entwickeln. Das Werkzeug nutzen,
  um Material zu finden, die eigene Lektüre gegenzuprüfen und Übersehenes zu entdecken – und seine Entwürfe mit den
  eigenen vergleichen.

---

## Aufbau

```
Zotero 10 (lokale API)  ←→  Zotivity-Dienst (Python, 127.0.0.1:23120)   ←→  LLM nach Wahl
  + schlankes Plugin           – Text + Seitenzahlen aus PDF/EPUB/HTML/Word   Claude · GPT · Gemini
    (Rechtsklick, Autostart)   – Zerlegung, Literaturverzeichnisse erkennen   DeepSeek · Mistral · lokal (Ollama)
                               – Embedding: eingebaut (llama.cpp), Ollama, OpenAI …
                               – Abbildungen in PDFs: vom LLM beschrieben
Browser / Programmfenster ←→   – SQLite-Index: Volltextsuche + Vektoren
                               – Notizen & Sammlungen zurück nach Zotero
Claude Desktop (MCP) ←→        – MCP-Server
```

- **Kein direkter Zugriff auf `zotero.sqlite`.** Alles läuft über die lokale API von Zotero (Zotero 10 schreibt
  seine Datenbank im WAL-Modus; direkte Leser können unvollständige Daten sehen).
- **Index liegt lokal** (`%LOCALAPPDATA%\Zotivity`), nicht im synchronisierten Zotero-Ordner.
- **Das Plugin bleibt schlank** (Menüs, Autostart). Zotero ändert bei Hauptversionen oft Plugin-Schnittstellen;
  die eigentliche Arbeit macht deshalb der externe Dienst.

## Installation (Windows)

1. `Zotivity-Setup-<Version>.exe` unter [Releases](https://github.com/avibecoder42/Zotivity/releases) herunterladen und
   ausführen (Installation pro Benutzer, keine Adminrechte nötig; ist bereits eine Version installiert, fragt das Setup
   nach Update, Reparatur oder Rückstufung). Das Installationsprogramm wird von GitHub Actions aus dem veröffentlichten
   Quellcode gebaut; jedes Release enthält eine `.sha256`-Datei zur Kontrolle. Es ist **noch nicht signiert**, deshalb
   warnt Windows SmartScreen («Unbekannter Herausgeber»): *Weitere Informationen → Trotzdem ausführen*. Fehlt diese
   Möglichkeit (z. B. auf verwalteten Geschäfts-PCs), die heruntergeladene Datei mit rechter Maustaste → *Eigenschaften*
   → *Zulassen* ankreuzen → *OK* und erneut starten.
2. Zotivity aus dem Startmenü öffnen. Der erste Start führt zur *Anleitung*: zuerst die Einrichtung, darunter der Arbeitsablauf.

Embedding-Modelle führt Zotivity selbst aus (llama.cpp ist im Installationsprogramm enthalten); die Modelle selbst
werden erst in den Einstellungen per Knopf heruntergeladen. Optional: [Ollama](https://ollama.com) für lokale
Sprachmodelle. Benötigt wird die Microsoft-Edge-WebView2-Laufzeit (in Windows 10/11 enthalten; das Setup warnt, falls
sie fehlt).

**Verhalten des Programms:** Ein zweiter Start holt das offene Fenster nach vorne. Wird beim Schliessen noch indexiert,
fragt Zotivity, ob im Hintergrund weitergearbeitet werden soll. Startet das Zotero-Plugin Zotivity, läuft es ohne
Fenster im Hintergrund und endet einige Minuten nach Zotero; «Zotivity öffnen» in Zotero zeigt das Fenster.
Beenden jederzeit unter *Einstellungen → Programm & Daten*.

**Updates:** Zotivity fragt beim Start auf GitHub nach der neuesten Version (Datei `zotivity-update.json` im neuesten
Release; abschaltbar unter *Einstellungen → Programm & Daten*). GitHub sieht dabei die IP-Adresse, sonst nichts. Auf
Bestätigung lädt Zotivity den Installer, kontrolliert die SHA-256-Prüfsumme, installiert unbeaufsichtigt und startet
neu. Einstellungen, Index, Korpora und Schlüssel bleiben erhalten (auch bei der Deinstallation). Die Update-Quelle ist
fest; nur für Tests nennt die Umgebungsvariable `ZOTIVITY_UPDATE_URL` eine andere.

**Installer bauen:** `.\packaging\build.ps1` (Tests → Symbole → PyInstaller → Selbsttest der EXE inkl. Fenster →
Inno Setup 6 → Update-Manifest). Mit `-UpdateBaseUrl https://…` steht die Download-Adresse im Manifest.
Releases baut GitHub Actions ([`release.yml`](.github/workflows/release.yml)), sobald ein Versions-Tag `v*` hochgeladen
wird; die Release-Notes sind der Abschnitt der Version im [Changelog](CHANGELOG.md) plus
[`packaging/release-footer.md`](packaging/release-footer.md).

Entwicklung ohne Installer: `install.bat`, dann `start.bat` (Browser) bzw. `.venv\Scripts\zotivity-app.exe` (Fenster).
macOS/Linux: `./install.sh`, danach `./start.sh`.

## Zotero vorbereiten

1. **Lokale API aktivieren:** Zotero → Einstellungen → Erweitert →
   «Anderen Anwendungen auf diesem Computer erlauben, mit Zotero zu kommunizieren».
2. **Plugin installieren (optional, empfohlen):** In Zotivity unter *Einstellungen → Zotero und Export → Plugin
   speichern*, dann in Zotero *Werkzeuge → Plugins → Zahnrad → Plugin aus Datei installieren …*.
   Das Plugin bringt Rechtsklick-Menüs («Sammlung indexieren», «Fragen zu ausgewählten Einträgen»,
   «Auswertungsblätter erstellen») und startet den Dienst automatisch mit Zotero, sobald er einmal lief.
   Neue Plugin-Versionen werden durch erneutes Installieren der `.xpi` eingespielt (Zotero akzeptiert nur
   HTTPS-Update-Adressen, der lokale Dienst spricht aber nur HTTP). Die Einrichtungs-Checkliste meldet ein veraltetes
   Plugin.
3. **Schreibzugriff freigeben (für Notizen und Sammlungen):** *Einstellungen → Zotero und Export → Schreibzugriff
   freigeben*. Zotero zeigt eine Rückfrage – «Entscheidung merken» wählen, sonst gilt die Freigabe nur bis zum
   nächsten Neustart. **Der Dialog kann hinter anderen Fenstern liegen**; Zotivity versucht ihn nach vorne zu holen,
   sonst in der Taskleiste auf Zotero klicken.

## Projekte

Ein **Projekt** bündelt Wissenskorpora, Chats und Forschungsstände. Der Umschalter oben in der linken Leiste (Strg+P)
zeigt das aktive Projekt; *Projekt*, *Recherche*, *Korpora*, *Fragen* und *Forschungsstand* beziehen sich darauf. *Suchen*, *CSL-Editor*, *Index* und
*Einstellungen* gelten für alle Projekte.

- **Korpora werden geteilt:** Ein Korpus kann in mehreren Projekten vorkommen; der Index ist gemeinsam, jeder Text wird
  nur einmal eingebettet.
- **Speichern geschieht laufend.** «Als Datei speichern» exportiert ein Projekt als `.zoty` (Korpus-Definitionen, Chats,
  Forschungsstände, Auswertungsblätter – ohne Index und ohne Schlüssel); «Projekt importieren» lädt es
  wieder, auch auf einem anderen Rechner.
- **Reihenfolge und Archiv:** Projektkacheln lassen sich ziehen; abgeschlossene Projekte lassen sich archivieren (nichts
  wird gelöscht) und jederzeit zurückholen.

## Erste Schritte

Der erste Start führt zur **Anleitung**, dem obersten Eintrag der Navigationsleiste. Sie hat zwei Teile: zuerst die
**Einrichtung** – das Technische, einmal je Computer, jeder Schritt lässt sich überspringen –, dann den **Arbeitsablauf**:
Projekt anlegen, Recherche (optional), Korpus anlegen und indexieren, mit den Korpora arbeiten – mit Links und dem Stand
im aktiven Projekt. Ist alles eingerichtet, ist die Einrichtung eingeklappt; sie steht auch unter Einstellungen. Danach
öffnet Zotivity das zuletzt offene Projekt in der zuletzt benutzten Ansicht. Alle Seitenleisten lassen sich in
der Breite ziehen (Doppelklick: Standardbreite), und im Programmfenster lässt sich die ganze Oberfläche zoomen.

1. **Sprachmodelle** (*Einstellungen → Sprachmodelle*): Anbieter wählen, Schlüssel speichern. Ist für den eingestellten
   Anbieter kein Schlüssel da, stellt Zotivity automatisch auf einen Anbieter mit Schlüssel um. «Verbindung testen»
   prüft Schlüssel und Modell.
2. **Embedding-Modell** (*Einstellungen → Embedding*): Standard ist *Eingebaut* mit `bge-m3`. Der Modellkatalog zeigt
   geprüfte Modelle mit Stärken, Fächern, Zeit pro 100 Seiten auf diesem Rechner und Speicherbedarf; **Herunterladen**
   lädt eines (fortsetzbar, mit Prüfsumme), ein Kurztest misst danach Tempo und Suchqualität. Weitere GGUF-Modelle
   lassen sich auf Hugging Face nach Namen suchen. Ein bestehender Ollama-Index desselben Modells wird nach einer
   Stichprobe übernommen statt neu berechnet.
3. **Wissenskorpora** (*Korpora*): Abbild der eigenen Bibliothek und aller Gruppen mit Sammlungen und Untersammlungen.
   Sammlungen oder ganze Bibliotheken anhaken, Korpus benennen, speichern. Indexiert wird genau die Vereinigung aller
   Korpora.
4. **Index:** aktueller Text, Fortschritt, Restzeit, nächste und zuletzt verarbeitete Texte, Probleme (z. B. Scans ohne
   Text). Eine **Warteschlange** nimmt weitere Läufe auf, solange einer läuft. Wahlweise automatisch im Hintergrund.
5. **Fragen:** Antwort mit anklickbaren Belegen `[3]` (Vorschau mit «PDF öffnen (S. x)» und «In Zotero zeigen»);
   die Textstellen stehen darunter, jeweils mit **Relevanz**. «Nur Textstellen» sucht ohne LLM. Passen die Texte im
   Suchbereich ins Sprachmodell, erhält es die **ganzen Texte** mit Seitenangaben (Umfang «Automatisch», «Textstellen»,
   «Ganze Texte»; «Diesen Text befragen» im Korpus). Sonst passt «Automatisch» die Suche an die Zahl der Texte an;
   Überblicksfragen erhalten eine Karte je Text. Lange Texte lassen sich «In Etappen» kapitelweise lesen. Eine
   Planzeile zeigt vor dem Senden, wie viel Text verwendet wird. Nennt die Frage einen Titel, sucht Zotivity zuerst in
   diesem Text; «Beschreibe Abbildung 1 in …» findet die Abbildung über ihre Nummer.
6. **Abbildungen** (optional, Einstellungen → Index): Bilder und Diagramme in PDFs werden beim Einlesen gefunden und von
   einem Sprachmodell beschrieben – von Hand, je Korpus oder nach jedem Indexieren automatisch. Die Beschreibungen sind
   durchsuchbar und als «maschinell beschrieben» gekennzeichnet.

Tastatur: Strg+1–5 Ansichten des Projekts, Strg+6 Suchen, Strg+7 CSL-Editor, Strg+8 Index, Strg+, Einstellungen, F1 Hilfe, Strg+P Projekt wechseln.
Darstellung: System, Hell, Grau, Dunkel (die Titelleiste des Fensters passt sich an).

### Suchen (ohne Sprachmodell)

*Suchen* durchsucht die eigene Bibliothek und alle Gruppen – schnell, kostenlos, auch ohne laufendes Zotero. Grundlage
ist ein lokaler Katalog der Metadaten aller Bibliotheken, der Änderungen in Zotero selbst nachführt.

- **Einfeld:** Titel, Personen, Publikation, Schlagwörter, Abstract, DOI. Wörter UND-verknüpft und als Wortanfang
  (`digit` → «digital»), `"genaue Phrase"`, `-ausschliessen`, `ODER`/`OR`.
- **Mehrfeld:** einzelne Felder, Volltext der indexierten Texte (mit Fundstelle), Jahr von–bis, Eintragsart,
  Bibliotheken, Sammlung inkl. Untersammlungen, «nur mit PDF», «nur indexierte Texte».
- **Treffer** zeigen ihren Ort in Zotero, den Indexierstand und die Korpora, in denen sie schon sind.
  Aktionen: in Zotero zeigen, PDF öffnen, **Literaturnachweis kopieren** (im eingestellten Zitierstil, formatiert für
  Word), in Korpus aufnehmen und weitere im Menü ⋯.
- **Auswahl** (bleibt über mehrere Suchen erhalten; Shift+Klick, Strg+A, Esc): Literaturliste und Kurzbelege kopieren,
  Export als Word (Zotero-Felder), BibTeX, RIS oder Markdown, in Korpus aufnehmen, **Fragen stellen** zu genau diesen
  Einträgen, in eine Zotero-Sammlung ablegen.

### Export nach Word und LaTeX

Antworten, Textstellen und Forschungsstände lassen sich kopieren (als Text oder formatiert für Word) und speichern:

- **Word (.docx):** Belege und Literaturverzeichnis sind **Zotero-Felder** (`ADDIN ZOTERO_ITEM CSL_CITATION` /
  `ZOTERO_BIBL`) samt Dokumenteinstellungen – im Zotero-Reiter von Word «Refresh» klicken, danach wie selbst
  eingefügte Belege bearbeiten und den Stil wechseln.
- **LaTeX (.tex):** `\parencite[S.~12]{…}` und die BibTeX-Daten aus Zotero in `filecontents` – eine Datei, direkt mit
  pdflatex/lualatex und biber übersetzbar.
- **Markdown (.md).** Zitierstil: *Einstellungen → Zotero und Export* – alle in Zotero installierten Stile.
- **Seitenzahlen:** Belege nennen die gedruckte Seite (Kopf-/Fusszeile, Gegenprobe mit dem Zotero-Feld «Seiten»), nicht
  die Dateiseite; Quellen ohne Seitenzahlen «o. S.», je nach Stil gesetzt.

### Sprache und Hilfe

Oberfläche und Hilfe gibt es auf Deutsch und Englisch (*Einstellungen → Sprache*), getrennt davon die Sprache der
KI-Ausgaben. Weitere Sprachen: Wörterbuch `server/static/js/i18n/<code>.js` (Schlüssel sind die deutschen Texte),
Meldungen des Dienstes `zotivity/locales/<code>.py`, Handbuch `server/static/help/<code>.md`. Die **Hilfe** (F1) ist
ein Handbuch mit Inhaltsverzeichnis und Volltextsuche.

### Wie lange dauert das Indexieren?

Gemessen auf einem Referenz-Laptop (Ryzen 7 5800U, 16 GB): `bge-m3` eingebaut oder über Ollama ≈ 400–470 Tokens/s,
also rund 3 Minuten pro 100 Seiten. Der Modellkatalog zeigt diese Zeit für jedes Modell – von unter einer Minute
(Granite 97M) bis rund 30 Minuten (Qwen3-Embedding 4B) pro 100 Seiten. Eine Bibliothek mit ≈ 3000 PDFs bräuchte lokal
grob 30–40 Stunden, im Hintergrund über mehrere Abende verteilbar und jederzeit fortsetzbar. Alternativen:
sammlungsweise indexieren, ein kleineres Modell aus der Gruppe *Schnell* oder Cloud-Embeddings (schnell, aber alle
Texte gehen an den Anbieter).

Indexieren besteht aus *Lesen* (Text, Seitenzahlen, Abschnitte) und *Einbetten* (das Embedding-Modell rechnet jeden
Abschnitt in einen Vektor um). Ein Modellwechsel verwirft nichts: Jedes Modell hat einen eigenen Vektorraum, die Texte
werden nicht neu gelesen, nur für das neue Modell eingebettet.

### Grosse Bibliotheken

- Jeder Text wird sofort gespeichert; ein Absturz oder Abbruch verliert höchstens den laufenden Text.
- Texte werden in einem eigenen Prozess mit Zeitlimit gelesen – eine defekte PDF wird als Fehler markiert, die
  Indexierung läuft weiter.
- **Texte mit Fehler** liest nicht jeder Lauf neu; der Lauf sagt, wie viele offen sind, und bietet **Erneut
  versuchen** an (je Korpus auch über ↻ in der Korpusliste unter Index). Nach einem Update werden sie einmal von
  selbst neu gelesen. Scans ohne Text: Texterkennung (OCR) mit Tesseract, im Windows-Installer enthalten (Deutsch,
  Englisch).
- Kurze Ausfälle des Embedding-Dienstes werden überbrückt; der Rechner bleibt wach; der Speicherplatz wird geprüft.
- Hintergrundmodus in Etappen (Zeitfenster, Höchstzahl Texte pro Lauf), Sicherungen des Index, Warteschlange.
- **Dubletten:** Dasselbe Werk in mehreren Bibliotheken wird an der DOI bzw. an Titel, Erstautor/in und Jahr erkannt;
  nur eine Kopie wird gelesen und verwendet. Vor einem Lauf von Hand fragt Zotivity, welche.
- Belege auf in Zotero gelöschte Einträge werden auf eine verbleibende Kopie desselben Werks umgestellt.

## Recherche

Die Ansicht **Recherche** (Strg+2) führt eine Literatursuche von der Fragestellung bis zur ausgewählten Literatur in
Zotero. Jede Recherche gehört zu einem Zotivity-Projekt (die Projektseite zeigt ihren Stand); die Daten liegen in `research.db` im Datenordner.

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/screenshots/de/research-pool.png" alt="Pool: Treffer als Liste, Vorfilter und Recall-Check im rechten Fenster"><br><sub>Pool: Die Liste nutzt die Breite, Vorfilter und Recall-Check stehen rechts</sub></td>
    <td width="50%" valign="top"><img src="docs/screenshots/de/research-fulltext.png" alt="Volltexte: Stand je Text"><br><sub>Volltexte: Stand je Text; fehlende PDFs halten nichts auf</sub></td>
  </tr>
</table>

<p align="center"><img src="docs/screenshots/de/research-flow.png" alt="Übergabe: Ablauf der Auswahl als Diagramm" width="70%"></p>

| Reiter | Was geschieht |
|---|---|
| Fragestellung | Fragestellung, Kurzbeschreibung, Ein- und Ausschlusskriterien, bis zu drei Reviewende |
| Datenbanken | Disziplinen wählen; die App schlägt Datenbanken aus ihrem Katalog vor (Zugang, Bedingungen, Schlüssel) |
| Suchstrategie | Konzeptblöcke → Suchstrings je Datenbank, mit Trefferzahl live |
| Suche & Import | versionierte Suchstrings; Suche in PubMed, OpenAlex, Europe PMC, ERIC, EconBiz, Semantic Scholar, arXiv, OSF-Preprints und swisscovery; RIS-Import aus Ovid, EBSCO oder Web of Science |
| Pool | Treffer ohne Duplikate (DOI, PMID, OpenAlex-ID, Titel), Abgleich mit der Zotero-Zielbibliothek, Vorfilter, Grenzfälle, fehlende Abstracts nachladen, Recall-Check mit Schlüsselarbeiten |
| Ziel & Ordner | Zielbibliothek in Zotero; Ordner 1–20 (Kürzel 1–9), je einer Zotero-Sammlung zugeordnet |
| Screening | Karten (J/K blättern, 1–9 Ordner, X ausschliessen, ? unsicher, G Grenzfall, A KI-Vorschlag übernehmen, Z rückgängig) oder Liste mit Sammel-Übernahme |
| Übergabe | Plan je Ordner, dann nach Zotero – nur nach ausdrücklicher Bestätigung; Flussdiagramm und Suchprotokoll als Markdown/CSV im Stil von PRISMA-S; auf Wunsch ein KI-Entwurf für den Methodenteil |
| Volltexte | freiwillig: Stand je Text (fehlt noch, vorhanden, nicht beschaffbar, eingeschlossen, ausgeschlossen mit Grund); fehlende PDFs halten nichts auf; **Volltexte suchen** ergänzt fehlende DOIs, lässt Zotero suchen (Hochschulzugang) und hängt geprüfte freie Fassungen an |

- **Stand und nächster Schritt:** Die Reiter zeigen, was erledigt ist (ein Häkchen, Zahlen bei Pool und Screening), die Zeile
  darunter sagt, was als Nächstes zu tun ist. **Weiter** wird blau, sobald im aktuellen Reiter nichts mehr offen ist; gesperrt ist nichts.
- **Nichts verschwindet still:** Vorfilter markieren nur; Treffer mit einem Ausnahmebegriff werden Grenzfälle,
  Ausgeblendete lassen sich prüfen und zurückholen.
- **KI-Vorschläge sind freiwillig** (Screening, Datenbanken, Konzeptblöcke, Unterordner) und nutzen das Modell der
  Vorauswahl im Forschungsstand (*Einstellungen → Experten → Forschungsstand*: Hilfs- oder Hauptmodell). Gesendet
  werden nur Titel, Zeitschrift, Jahr und Abstract sowie der Projekttext; vor jedem Lauf zeigt die App die geschätzten
  Token und – wenn ein Preis bekannt ist – die Kosten. Entschieden wird von Hand; Vorschlag und Entscheid stehen beide
  im Protokoll.
- **Datenbanken nur auf legalem Weg:** offizielle Schnittstellen, von der Hochschule freigeschaltete Zugänge oder
  RIS-Export von Hand – keine Browser-Automatisierung.
- **PRISMA:** Die Recherche erfasst Suche und Auswahl. Datenextraktion, Risk of Bias und Synthese erfasst sie nicht, und je
  Treffer ist der Entscheid einer Person festgehalten (kein unabhängiges Doppel-Screening). Das Protokoll sagt das auch so.
- **Zotero:** lokal über die API von Zotero (Schreibfreigabe wie im übrigen Zotivity) oder, mit Schlüssel, über die Zotero-Web-API.
  Schlüssel für die Web-API und die Datenbanken liegen im Schlüsselspeicher und werden in den Einstellungen
  eingetragen: der Schlüssel für die Zotero-Web-API unter *Einstellungen → Zotero und Export*, die Schlüssel der
  Datenbanken (`openalex` – bei OpenAlex seit Februar 2026 nötig –, `ncbi`, `semanticscholar`) unter
  *Einstellungen → Datenbanken*, wo **Testen** jeden prüft.

## Forschungsstand

Für Fragen wie «Erarbeite den Forschungsstand zu … in 4000 Wörtern» reicht eine einfache Suche nicht. Der Modus
arbeitet in fünf Schritten:

1. **Stichworte:** Das Hilfsmodell schlägt Suchanfragen vor (Deutsch/Englisch, Synonyme, Fachbegriffe), die man
   prüft, ändert, ergänzt oder löscht – wie Suchstrings in Literaturdatenbanken. Treffer werden je Dokument gezählt; je
   Anfrage sieht man, wie viele Texte sie gefunden hat und wie viele *nur* sie.
2. **Literatur auswählen:** Das Hilfsmodell schlägt eine Auswahl mit Begründung vor; man prüft sie selbst, auf Wunsch
   als Zotero-Sammlung.
3. **Einzeln auswerten:** Für jeden Text entsteht ein Auswertungsblatt (Fragestellung, Theorie, Methode, Stichprobe,
   Land, Befunde, Grenzen, Kernzitate mit Seitenzahl) – gespeichert im Index und als Notiz am Zotero-Eintrag. Vor dem
   Start stehen Input-, Output- und Denk-Token und – wenn ein Preis bekannt ist – die geschätzten Kosten.
4. **Synthese:** Gliederung (bearbeitbar), dann abschnittsweises Schreiben mit Belegen `[@SCHLÜSSEL, S. x]`.
5. **Kontrolle:** Jeder Beleg wird gegen die ausgewählten Texte geprüft, wörtliche Zitate gegen den Originaltext;
   abgebrochene Abschnitte werden erkannt und lassen sich neu schreiben. Ausgabe als Markdown, Word, LaTeX oder Notiz in
   Zotero, mit einem Anhang zur Methode der Literatursuche (Korpora, Suchanfragen, Treffer).

Das Ergebnis ist ein belegter **Entwurf** auf Basis *deiner* Bibliothek; Gewichtung, kritische Einordnung und der
endgültige Text bleiben deine Arbeit (siehe [die Gefahr des Deskilling](#werkzeug-statt-ersatz--die-gefahr-des-deskilling)).

## Datenschutz und Sicherheit

- **API-Schlüssel** liegen im Schlüsselspeicher des Systems: Windows-Anmeldeinformationsverwaltung (DPAPI, an das
  Benutzerkonto gebunden), macOS-Schlüsselbund, Linux Secret Service. Sie erscheinen nie in Dateien, Logs oder der
  Oberfläche (nur maskiert). Ohne sicheren Speicher werden sie nicht gespeichert; dann Umgebungsvariablen nutzen
  (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `DEEPSEEK_API_KEY`, `MISTRAL_API_KEY`).
- **Der Dienst lauscht nur auf 127.0.0.1**, prüft den Host gegen DNS-Rebinding und verlangt für schreibende Anfragen
  einen eigenen Header (Schutz gegen CSRF).
- **Was das Gerät verlässt:** Bei Cloud-LLMs die gefundenen Textstellen (beim Forschungsstand die Texte der
  ausgewählten Dokumente); bei Cloud-Embeddings alle indexierten Texte. Mit eingebautem Embedding (oder Ollama) und
  Ollama als LLM bleibt alles lokal. Hugging Face wird nur für Downloads per Knopf und die Namenssuche angefragt.
  Die Recherche sendet Suchstrings an die gewählten Datenbanken und für KI-Vorschläge Titel und Abstracts der Treffer
  sowie den Projekttext an das Sprachmodell.
- **Die Update-Prüfung und die Modell-Infos** sind die einzigen Verbindungen, die Zotivity von sich aus aufbaut:
  Beim Start holt es die kleine Datei `zotivity-update.json` des neuesten Releases von GitHub und höchstens einmal am
  Tag `model-info.json` (Preise, Ausgabegrenzen, Modell-Empfehlungen) aus diesem Repository. Die Update-Prüfung lässt
  sich bei der Installation (Kontrollkästchen «Beim Start nach Updates suchen») oder unter Einstellungen → Programm &
  Daten abschalten, die Modell-Infos unter Einstellungen → Sprachmodelle. Einzelheiten:
  [Datenschutzerklärung](PRIVACY.de.md).
- **Kosten (Schätzung)** rechnet Zotivity auf dem Computer aus den Token, die die Anbieter melden; `usage.sqlite3` im
  Datenordner hält je Aufruf nur Zahlen fest (Zeit, Modell, Token, geschätzte Kosten), keine Texte.
- **Training und Verlagslizenzen:** Anthropic und OpenAI trainieren laut ihren Bedingungen nicht mit API-Daten;
  Google darf es in der Gratisstufe (nicht für Nutzende in der Schweiz, im EWR und in Grossbritannien), Mistral, bis
  du es abschaltest, DeepSeek laut Datenschutzerklärung. Zotivity zeigt das beim Anbieter an. Lizenzierte Texte von
  Verlagen dürfen oft nur an Dienste gehen, die nicht mit ihnen trainieren – massgebend sind die Regeln deiner
  Bibliothek (Hilfe: «Verlagslizenzen und Training»).
- **Sicherungen** bleiben auf dem Computer, ausser du wählst unter Einstellungen → Programm & Daten einen Ordner
  (z. B. switchdrive): Dann kommt eine ZIP-Datei mit Index, Recherchen, Kostenverlauf, Einstellungen und eigenen
  Zitierstilen dorthin (die zwei neuesten bleiben), API-Schlüssel nie. Dieselbe Seite importiert eine solche Datei,
  etwa auf einem neuen Computer.
- **Abbildungen** (optional): Bildunterschrift, Text der Seite und – für Modelle, die Bilder verstehen – ein Bild
  der Abbildung gehen nur an das gewählte Sprachmodell, wenn du «Beschreiben» wählst (auch «Abbildung beschreiben und
  neu antworten» unter «Fragen») oder «Nach jedem Indexieren automatisch beschreiben» einschaltest.
- **Downloads** von Modellen sind mit Commit und SHA-256 festgelegt; die eingebaute Laufzeit nimmt nur Anfragen mit dem
  zufälligen Schlüssel von Zotivity an.

## Kommandozeile

```
.venv\Scripts\python -m zotivity serve --open          Dienst + Oberfläche
.venv\Scripts\python -m zotivity status                Zustand
.venv\Scripts\python -m zotivity keys set anthropic    Schlüssel verdeckt eingeben
.venv\Scripts\python -m zotivity index --collection users/0:ABCD1234
.venv\Scripts\python -m zotivity search "Chatbots Jugendliche"
.venv\Scripts\python -m zotivity ask "Was schreiben meine Quellen über …?"
.venv\Scripts\python -m zotivity mcp                    MCP-Server (stdio)
```

Die installierte `Zotivity.exe` versteht dieselben Befehle (`Zotivity.exe mcp`, `… status`, `… index`).

## Claude Desktop (MCP)

In `claude_desktop_config.json`:

```json
{ "mcpServers": { "zotivity": {
    "command": "C:\\Users\\<name>\\AppData\\Local\\Programs\\Zotivity\\Zotivity.exe",
    "args": ["mcp"] } } }
```

Werkzeuge: `search_library`, `list_collections`, `get_item`, `get_sheet` – Claude kann mehrfach mit eigenen Begriffen
suchen und mit Seitenzahl und Zotero-Link zitieren.

## Fehlerbehebung

- **«Lokale API aus»:** Option in Zotero aktivieren (siehe oben); Zotero muss laufen.
- **«Die Erweiterung konnte nicht installiert werden …»:** Zotero zeigt diese Sammelmeldung bei jedem
  Installationsfehler – aktuelle `.xpi` unter *Einstellungen → Zotero und Export* neu speichern und installieren.
- **Embedding-Fehler «noch nicht heruntergeladen»:** Unter *Einstellungen → Embedding* das Modell herunterladen. Bei
  Ollama: `ollama pull bge-m3`.
- **Eingebaute Laufzeit startet nicht:** Fehlt eine Programmdatei (z. B. von einem Virenscanner entfernt), Zotivity
  neu installieren. Ladefehler eines Modells stehen in `Logs\llama-<Modell>.log`.
- **Dokumente «ohne Text»:** Scans ohne Textebene. Texterkennung über *Einstellungen → Experten → Einlesen → OCR*
  (Tesseract ist eingebaut, mit Deutsch und Englisch; für weitere Sprachen eine eigene Tesseract-Installation) oder die
  PDFs vorher mit OCR versehen.
- **Texte mit Fehler:** *Erneut versuchen* in der Meldung am Ende eines Laufs, ↻ neben *Indexieren* in der
  Korpusliste oder die Karte *Texte ohne Text oder mit Fehler* unter Index. Nach einem Update werden sie einmal neu
  gelesen.
- **Abbildungen ohne Bild beschrieben:** Das gewählte Modell muss Bilder verstehen (*Einstellungen → Index →
  Abbildungen*, *Bild mitschicken*). Eine Denktiefe wählen, die der Server kennt (manche kennen kein «mittel»).
- **Logs:** `%LOCALAPPDATA%\Zotivity\Logs\zotivity.log`.
- **Zotero-Datenordner in einem Cloud-Ordner** (OneDrive, Dropbox …): Zotero rät davon ab, weil das die Datenbank
  beschädigen kann; besser die Zotero-eigene Synchronisation verwenden. Zotivity ist davon nicht betroffen (liest nur
  über die API).

## Entwicklung

```
uv pip install --python .venv\Scripts\python.exe -e ".[dev]"
.venv\Scripts\python -m pytest
```

Die Tests laufen ohne Zotero, ohne Modell-Downloads und ohne API-Kosten: Sie simulieren die lokale Zotero-10-API
(inklusive Schreibrechte), erzeugen PDFs, ersetzen LLMs durch Attrappen und `llama-server` durch
`tests/fake_llama_server.py`. Für die eingebaute Laufzeit beim Entwickeln einmal `python packaging/fetch_llama.py`
ausführen.

```
src/zotivity/
  zotero/      Client für die lokale API (Lesen, Schreiben, Autorisierung)
  extract/     PDF- (PDFium), EPUB-, HTML-, Word-, ODT-Text mit Seitenzahlen, OCR über Tesseract, Abbildungen,
               Chunking, Literaturverzeichnis-Erkennung
  embeddings/  eingebaut (llama.cpp: Laufzeit, Katalog, Download, Kurztest, Namenssuche), Ollama, OpenAI, Gemini, …
  llm/         Anthropic, OpenAI/DeepSeek/Mistral/Ollama, Gemini – gemeinsame Schnittstelle
  index/       SQLite (FTS5 + Vektoren je Embedding-Raum), Indexierer, Dubletten
  retrieval/   Hybride Suche (RRF), MMR, Reranking
  rag/         Fragen, Forschungsstand, Quellen
  research/    Recherche: Datenbanken, Suchstrings, Pool, Screening, Übergabe nach Zotero (/api/research/…);
               kennt Zotivity nicht – research_adapters.py verbindet (Zotero-Client, Schlüsselspeicher, Sprachmodelle)
  server/      FastAPI + Oberfläche (static/: js, css, help/<Sprache>.md)
  plugin/      Zotero-Plugin (wird vom Dienst als .xpi ausgeliefert)
  locales/     Meldungen des Dienstes je Sprache
```

Änderungen je Version: [CHANGELOG.md](CHANGELOG.md) (auf Englisch).

## Lizenz

[MIT](LICENSE). Ohne Gewähr – siehe Lizenztext.
