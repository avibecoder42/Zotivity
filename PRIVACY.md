# Privacy in Zotivity

As of version 1.3.7, 16 December 2026 · [Deutsch](PRIVACY.de.md)

Zotivity runs on your computer. There is no Zotivity account, no usage statistics, no crash reports and no
advertising. Settings, index, knowledge corpora, chats, literature reviews and searches are kept in Zotivity's data
folder (Windows: `%LOCALAPPDATA%\Zotivity`). API keys are stored encrypted in the operating system's credential
store (Windows: Credential Manager).

For the cost estimate, Zotivity keeps only numbers per call of a language or embedding model in `usage.sqlite3` in
the data folder: time, provider, model, kind of task, effort, number of tokens and estimated costs – no questions,
texts or answers. The file does not leave your computer, except in a backup that you write to a folder of your
choice yourself (see below).

## Connections you choose

These connections are only made when you set up or use the respective feature. The terms and privacy policy of
each service apply to the data you send there.

- **Zotero on this computer:** Zotivity reads your library through Zotero's local API (127.0.0.1). This data does
  not leave your computer.
- **Language models:** If you set up a provider (e.g. Anthropic, OpenAI, Google Gemini, Mistral, DeepSeek or an
  OpenAI-compatible server) and use AI features, your question, the matching passages from your texts and working
  instructions are sent to that provider. With Ollama or the built-in embedding model everything stays on your
  computer. Whether the provider may train on this data is governed by its terms: according to their terms,
  Anthropic and OpenAI do not; Google does in the free tier outside Switzerland, the EEA and the UK; Mistral does
  until you turn it off; DeepSeek does according to its privacy policy (processing in China). Zotivity shows this
  under Settings → Language models. For texts from publishers, your library's licences also apply (help: "Publisher
  licences and training").
- **Literature databases:** When you search, your queries (search terms, DOIs) and a stored key, if any, are sent to
  the databases you selected (e.g. PubMed, OpenAlex, Semantic Scholar, Crossref, Europe PMC, ERIC, EconBiz, arXiv,
  OSF, swisscovery). The "Test" button next to a key sends one small request to the service.
- **Find full texts** (Database search → Full texts, Index → Texts in the corpus → No PDF) and the handover with
  "Complete the details first": title, year and DOI of the texts are sent to OpenAlex, Crossref, DataCite, Semantic Scholar,
  Europe PMC and ERIC; open PDF versions (and the repository pages that link to them) are downloaded from the publisher
  and repository servers they name, which see your IP address. **Fetch yourself** opens a page in your own browser only
  after you allowed it; if you let Zotivity watch your downloads folder, it reads new PDF and ZIP files there on your
  computer only and never deletes or moves them.
- **Zotero web API (api.zotero.org):** only if you store a key for it.
- **Hugging Face:** only when you download or search for an embedding model.
- **Figures:** only if you switch them on under Settings → Index and choose "Describe" (also "Describe the figure and
  answer again" under Ask) or turn on "Describe automatically after each indexing run" – then after every indexing
  run without further confirmation. The caption, text of the page and – for models that understand images – an image
  of the figure are sent to the chosen language model.
- **Citation styles from zotero.org:** only when you fetch a style in the CSL editor.
- **Backup to a folder of your choice:** only if you choose a folder under Settings → Program & data or click
  "Back up now". The ZIP file contains the index (with full-text passages), projects, chats, literature reviews,
  searches, the cost history (`usage.sqlite3`), settings and your own citation styles, plus in its manifest the name
  of the computer, the user folder and the names of the providers for which a key is stored. If the folder is a
  synchronised folder (e.g. switchdrive or OneDrive), that program uploads the backup to its cloud. API keys are
  never in the backup. When you import a backup, Zotivity keeps a safety copy of the previous data in the data
  folder.

## Connections Zotivity makes on its own: update check and model info

At start-up Zotivity asks GitHub whether a new version is available. It downloads the small file
`zotivity-update.json` of the latest release from `github.com/avibecoder42/Zotivity`. Only what every web request
contains is transmitted: your IP address and the identifier "Zotivity/version". No content, names or identifiers
from your library are sent. If you choose "Update now", Zotivity also downloads the setup from GitHub. GitHub's
privacy statement applies.

**To turn it off:**

- during installation: clear the checkbox "Check for updates at start-up";
- later in Zotivity: Settings → Program & data → "Check for updates at start-up".

Without the automatic check you can still use "Check for updates" there at any time.

**Model info:** At most once a day, Zotivity downloads the file `model-info.json` with prices, output limits and model
recommendations from the Zotivity repository (`raw.githubusercontent.com/avibecoder42/Zotivity`) at start-up. Here,
too, only your IP address and the identifier "Zotivity/version" are transmitted. To turn it off: Settings → Language
models → "Check for new model info at startup"; Zotivity then uses the information shipped with the version, and
"Fetch now" gets it by hand when needed.

## Questions

Please open an issue on GitHub: https://github.com/avibecoder42/Zotivity/issues
