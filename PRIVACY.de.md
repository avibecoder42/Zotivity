# Datenschutz bei Zotivity

Stand: Version 1.3.7, 16. Dezember 2026 · [English](PRIVACY.md)

Zotivity läuft auf deinem Computer. Es gibt kein Konto bei Zotivity, keine Nutzungsstatistik, keine Absturzberichte
und keine Werbung. Einstellungen, Index, Wissenskorpora, Chats, Forschungsstände und Recherchen liegen im
Datenordner von Zotivity (Windows: `%LOCALAPPDATA%\Zotivity`). API-Schlüssel liegen verschlüsselt im
Schlüsselspeicher des Betriebssystems (Windows: Anmeldeinformationsverwaltung).

Für die Kostenschätzung hält Zotivity in `usage.sqlite3` im Datenordner je Aufruf eines Sprach- oder
Embedding-Modells nur Zahlen fest: Zeit, Anbieter, Modell, Art der Aufgabe, Denktiefe, Anzahl Token und geschätzte
Kosten – keine Fragen, Texte oder Antworten. Die Datei verlässt den Computer nicht, ausser in einer Sicherung, die du
selbst in einen Ordner deiner Wahl schreibst (siehe unten).

## Verbindungen, die du selbst wählst

Diese Verbindungen entstehen nur, wenn du die jeweilige Funktion einrichtest oder benutzt. Für die Daten beim
jeweiligen Dienst gelten dessen Bedingungen und Datenschutzerklärung.

- **Zotero auf diesem Computer:** Zotivity liest deine Bibliothek über die lokale Schnittstelle von Zotero
  (127.0.0.1). Diese Daten verlassen den Computer nicht.
- **Sprachmodelle:** Wenn du einen Anbieter einrichtest (z. B. Anthropic, OpenAI, Google Gemini, Mistral, DeepSeek
  oder einen OpenAI-kompatiblen Server) und KI-Funktionen nutzt, gehen deine Frage, die passenden Textstellen aus
  deinen Texten und Arbeitsanweisungen an diesen Anbieter. Mit Ollama oder dem eingebauten Embedding-Modell bleibt
  alles auf dem Computer. Ob der Anbieter mit diesen Daten trainieren darf, regeln seine Bedingungen: Anthropic und
  OpenAI tun es laut ihren Bedingungen nicht, Google in der Gratisstufe ausserhalb der Schweiz, des EWR und
  Grossbritanniens schon, Mistral, bis du es abschaltest, DeepSeek laut Datenschutzerklärung (Verarbeitung in
  China). Zotivity zeigt das unter Einstellungen → Sprachmodelle an. Für Texte von Verlagen gelten zudem die
  Lizenzen deiner Bibliothek (Hilfe: «Verlagslizenzen und Training»).
- **Literaturdatenbanken:** Bei einer Recherche gehen deine Suchanfragen (Suchbegriffe, DOIs) und ein allenfalls
  gespeicherter Schlüssel an die gewählten Datenbanken (z. B. PubMed, OpenAlex, Semantic Scholar, Crossref,
  Europe PMC, ERIC, EconBiz, arXiv, OSF, swisscovery). Der Knopf «Testen» bei einem Schlüssel schickt eine kleine
  Probeanfrage an den Dienst.
- **Volltexte suchen** (Recherche → Volltexte, Index → Texte im Korpus → Ohne PDF) und die Übergabe mit «Angaben
  vorher vervollständigen»: Titel, Jahr und DOI der Texte gehen an OpenAlex, Crossref, DataCite, Semantic Scholar,
  Europe PMC und ERIC; freie PDF-Fassungen (und die Seiten von Repositorien, die darauf verweisen) lädt Zotivity von den
  genannten Verlags- und Repositorienservern. Ihr Server sieht dabei deine IP-Adresse. **Selbst holen** öffnet eine
  Seite erst nach deiner Bewilligung in deinem eigenen Browser; lässt du Zotivity den Download-Ordner beobachten, liest
  es neue PDF- und ZIP-Dateien dort nur auf deinem Computer und löscht oder verschiebt sie nie.
- **Zotero-Web-API (api.zotero.org):** nur, wenn du dafür einen Schlüssel speicherst.
- **Hugging Face:** nur, wenn du ein Embedding-Modell herunterlädst oder nach einem suchst.
- **Abbildungen:** nur, wenn du sie unter Einstellungen → Index einschaltest und «Beschreiben» wählst (auch «Abbildung
  beschreiben und neu antworten» unter «Fragen») oder «Nach jedem Indexieren automatisch beschreiben» einschaltest –
  dann nach jedem Indexierlauf ohne weitere Rückfrage. Dabei gehen Bildunterschrift, Text der Seite und – für Modelle,
  die Bilder verstehen – ein Bild der Abbildung an das gewählte Sprachmodell.
- **Zitierstile von zotero.org:** nur, wenn du im CSL-Editor einen Stil holst.
- **Sicherung in einen eigenen Ordner:** nur, wenn du unter Einstellungen → Programm & Daten einen Ordner wählst
  oder «Jetzt sichern» klickst. Die ZIP-Datei enthält Index (mit Volltextabschnitten), Projekte, Chats,
  Forschungsstände, Recherchen, den Kostenverlauf (`usage.sqlite3`), Einstellungen und eigene Zitierstile, dazu im
  Manifest den Namen des Computers, den Benutzerordner und die Namen der Anbieter, für die ein Schlüssel gespeichert
  ist. Liegt der Ordner in einem synchronisierten Ordner (z. B. switchdrive oder OneDrive), lädt dessen Programm die
  Sicherung in seine Cloud. API-Schlüssel sind nie in der Sicherung. Beim Import einer Sicherung legt Zotivity eine
  Sicherheitskopie der bisherigen Daten im Datenordner an.

## Verbindungen, die Zotivity von sich aus aufbaut: Update-Prüfung und Modell-Infos

Beim Start fragt Zotivity bei GitHub nach, ob es eine neue Version gibt. Dazu lädt es die kleine Datei
`zotivity-update.json` des neuesten Releases von `github.com/avibecoder42/Zotivity`. Übertragen wird dabei nur, was
jede Webanfrage enthält: deine IP-Adresse und die Kennung «Zotivity/Version». Es werden keine Inhalte, Namen oder
Kennungen deiner Bibliothek gesendet. Wählst du «Jetzt aktualisieren», lädt Zotivity das Setup ebenfalls von GitHub.
Es gilt die Datenschutzerklärung von GitHub.

**Abschalten:**

- bei der Installation: Kontrollkästchen «Beim Start nach Updates suchen» abwählen;
- später in Zotivity: Einstellungen → Programm & Daten → «Beim Start nach Updates suchen».

Ohne die automatische Prüfung kannst du dort jederzeit selbst «Nach Updates suchen».

**Modell-Infos:** Höchstens einmal am Tag lädt Zotivity beim Start die Datei `model-info.json` mit Preisen,
Ausgabegrenzen und Modell-Empfehlungen aus dem Zotivity-Repository (`raw.githubusercontent.com/avibecoder42/Zotivity`).
Übertragen wird auch hier nur deine IP-Adresse und die Kennung «Zotivity/Version». Abschalten unter Einstellungen →
Sprachmodelle → «Beim Start nach neuen Modell-Infos fragen»; Zotivity nutzt dann die mit der Version gelieferten
Angaben, und «Jetzt abrufen» holt sie bei Bedarf von Hand.

## Fragen

Fragen und Hinweise bitte als Issue auf GitHub: https://github.com/avibecoder42/Zotivity/issues
