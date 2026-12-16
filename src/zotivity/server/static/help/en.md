# Zotivity – Manual

## Overview

Zotivity (formerly ZotLLM) enables comprehensive scholarly work with your own Zotero library, group libraries included: from searching subject databases through reading and asking about your texts to a checked literature review. It reads the PDFs and other texts, splits them into passages and makes them searchable by meaning and by keyword. Three ways of working build on this:

- **Search** – a fast search engine across all libraries, without any language model: titles, people, years, tags, abstracts and, if you like, the full text.
- **Ask** – questions in your own words; the language model answers only from the passages found, and every statement cites its source and page.
- **Literature review** – a guided process from the search strategy through an evaluation sheet per text to a checked synthesis with bibliography.

**Database search** can come first: a search in subject databases (PubMed, OpenAlex and others), with screening and handover of the selected literature to Zotero collections.

The navigation bar on the left has two parts. At the very top is the **Guide**, below it the views of the active **project** in the order of the workflow: Project, Database search, Corpora, Ask and Literature review – first find new literature, then decide what is read, then work with it. At the bottom are **Search**, **CSL editor**, **Index**, **Help** and **Settings**; they apply to all projects. Above the menu, the project tile shows the active project; click it (or press **Ctrl+P**) to switch projects.

Zotivity is an independent project, not affiliated with Zotero or the Corporation for Digital Scholarship; “Zotero” is their registered trademark.

The status bar at the bottom shows whether Zotero can be reached, which language model answers, which embedding model searches and how many passages are searchable. Running tasks (indexing, synchronisation, literature review) appear on the right with their progress; the × cancels them.

Warning notices (brown background) can be hidden with the × at the top right. Notices about the current state – such as "Zotero cannot be reached" – reappear after the next program start; notices about the index reappear as soon as the situation changes (e.g. another embedding model or new texts).

### The usual workflow

The **Guide**, the top entry of the navigation bar, has two parts: first **Setup** (once per computer, see the chapter Setup), then the **Workflow** for each project, with links into the views and the status in the active project:

1. **Create a project**
2. **Database search** (optional) – if you already have a collection in Zotero, go straight to step 3
3. **Create and index a corpus**
4. **Work with the corpora** – Ask and Literature review

### Keyboard shortcuts

- **Ctrl+1 … Ctrl+5** Project, Database search, Corpora, Ask, Literature review
- **Ctrl+6** Search, **Ctrl+7** CSL editor, **Ctrl+8** Index, **Ctrl+,** Settings, **F1** Help
- **Ctrl+P** switch project
- In database search: **Alt+1 … Alt+9** switches the tab; for screening see the chapter Database search
- In the program window: **Ctrl + mouse wheel**, **pinch** on the touchpad or **Ctrl +/−** zooms the whole interface, **Ctrl+0** resets it
- **Esc** closes menus, previews and dialogs
- In input fields, **Enter** starts the search or sends the question; **Shift+Enter** inserts a new line in the question field.

> If a view ever shows a display error, click **Reload** in the message. The error is written to the log (Settings → Program & data → Logs).

### Side panels

The panels on the left and the panels on the right (Index, Database search) can be resized: drag their edge with the mouse. A double-click on the edge restores the default width; with the edge focused, the arrow keys ← → change the width. The chosen width is remembered. Panels on the right adapt to the screen until you drag them.

### Width and zoom

Reading text and forms keep a readable width and are centred; lists and tables (such as Pool or Search & import) use the full width, up to a limit on very wide screens. In the program window you can zoom the whole interface at the bottom right of the status bar; the value is kept across restarts.

### Closing the program

Closing the window quits Zotivity completely. If indexing, a catalog sync or a literature review is running, Zotivity asks first: if you wish, the job finishes invisibly and the program then quits by itself. With the Zotero plugin, Zotivity starts again invisibly in the background the next time Zotero starts or on a command from Zotero, and ends a few minutes after Zotero.

## Setup

Setup covers only the technical part and happens once per computer: Zotero, language model, embedding model and, if you like, write access, the plugin and keys for databases. On the first start Zotivity opens the **Guide**; its first part is Setup, followed by the workflow. Any step can be skipped and says what it is needed for. After that, Zotivity always reopens the last open project in the view used last, even if Zotero is not running.

The checklist is at the top of the Guide and under **Settings → Setup**. Once everything needed is set up, it is collapsed in the Guide (**Details** expands it). If something is missing later, the status bar or the place that needs it says so; if a language model or embedding model is missing, Setup expands in the Guide and the Guide entry shows a dot. The **Guide** and the **Next step** line on the project page show how the work continues.

### Connecting Zotero

Zotivity reads the library through Zotero's local interface. It has to be switched on once:

1. Open Zotero and choose **Edit → Settings** (macOS: Zotero → Settings).
2. Open the **Advanced** pane.
3. Tick **"Allow other applications on this computer to communicate with Zotero"**.

Zotero must be open while Zotivity synchronises or indexes. Search, Ask and Literature review also work when Zotero is closed – only the links into Zotero need a running Zotero. The Zotero database is never read or changed directly. While Zotero is starting, Zotivity holds back its requests. If Zotero keeps showing “Loading items” for **My Library** and Zotivity reports that the interface does not respond, restart Zotero.

### Language model and API key

Under **Settings → Language models** you choose the provider (Anthropic Claude, OpenAI, Google Gemini, DeepSeek, Mistral, local Ollama or an OpenAI-compatible server) and enter the API key. The key is stored encrypted in the Windows Credential Manager and is never shown in plain text or written to files. With Mistral the server address can be changed: `https://api.eu.mistral.ai` processes in the EU, with a 10% surcharge and not for all models.

There are two roles:

- The **main model** writes answers, outlines and the text of the literature review – a strong model pays off here.
- The **helper model** phrases search queries and pre-selects texts – it may be cheap and fast.

**Reasoning depth** determines how thoroughly the model "thinks" before answering. Higher is better for difficult questions but slower and more expensive. **Test connection** sends a short test request.

### Recommendations, costs and output limit

For each provider, Zotivity shows a **recommended** main and helper model with reasoning depth and a short reason; **Use recommendation** sets both. The recommendations are based on benchmarks (e.g. FACTS Grounding for faithful, source-based writing), the providers' prices and experience with Zotivity, and are checked by hand. If a model is being shut down, Zotivity warns with the date and offers the successor.

**Prices:** Zotivity knows the prices of common models (USD per 1M tokens, also for cache reads) from the **model info** – a file in the Zotivity repository on GitHub that is updated weekly from the public LiteLLM price list. At start-up Zotivity fetches it at most once a day; switch this off or fetch by hand under Settings → Language models → **Prices, limits and recommendations**. Your own prices at the model take precedence, e.g. for a university server or in CHF.

**Cache:** If the same long beginning of a request comes again soon, providers read it more cheaply from the cache. Claude charges more for writing it the first time (1.25 times the input price); Zotivity includes this and lets Claude cache only where it pays off: when writing the literature review (all evaluation sheets for every section) and when asking with whole texts.

**Costs (estimate):** The card under Settings → Language models shows the estimated costs for this session, this week, this month and in total, plus calls and tokens per model (for output, where the provider reports it, the share used for thinking). The status bar shows the costs of the session; a click leads to the card. **Start counting again today** restarts "Total"; nothing is deleted. Costs use the price at the time of the call; if none was known then, today's price (marked with *). All costs are estimates – the provider's bill is what counts. Only numbers are stored, no texts.

**Max. output tokens** (Settings → Expert → Language model) is set to **Automatic**. With all providers, the model's thinking counts towards the output limit: if it is too small, the model uses up the limit thinking and sections stay empty. "Automatic" uses the model's maximum (at most 64,000 tokens, unknown 16,000), learns from recent calls how much it thinks for literature reviews, and lowers the value if a server allows less. A high limit costs nothing extra – you only pay for what the model actually thinks and writes. A fixed number is a hard cap. If a section is missing because thinking used up the limit, the check says so and names what helps.

### Embedding model

The embedding model turns passages into vectors so that texts can be searched by meaning – across languages, too (a German question finds English texts). The default is **Built-in**: Zotivity runs the model itself (with llama.cpp, the same technology Ollama uses), without any additional installation. The texts never leave the computer. **bge-m3** is preselected; like all models it is only downloaded at the push of a button (about 0.6 GB).

You can still choose **Ollama** (if already installed), cloud models (OpenAI, Gemini – faster, but the texts are then sent to the provider), an OpenAI-compatible server and Sentence-Transformers. Each model has its own index (see **Switching the model**); the previous one is kept until you delete it under **Stored indexes**. This card is collapsed and states the number, the space used and the active index; expanded, it shows for each model its size, the dimensions, the number of passages and the space used by the vectors.

### Model catalog: choice, download, short test

For everyday use, **Settings → Embedding → Built-in** shows just two things: the active model and the **Installed models** (downloaded, currently downloading and your own models) with size, time for 100 pages, index and actions. All other models are opened by **Add model …** in a dialog with two tabs: **Catalog** and **Search by name**. If nothing has been downloaded yet, the card suggests the recommended model with a download button. Rarely needed settings – CPU threads, parallelism, unloading and the central model catalog – are collapsed under **Advanced**.

The **Catalog** contains tested models, grouped into *Recommended*, *Fast*, *Alternatives*, *Large* and *Domain-specific models*. Each row shows strengths and the disciplines the model suits particularly well, languages, text length, the score on the multilingual MTEB benchmark, the licence, the download size with memory use, the **time for 100 pages** on this computer and the index size for your library. **Details** (for downloaded models **Details and prefixes**) below the name expands prefixes, pooling, file and measurements; everything starts collapsed.

- **Download** loads the file with a progress bar into the local data folder (never into a cloud folder) and verifies its checksum. You can cancel at any time; **Resume** loads only the rest.
- Afterwards a **short test** (10–60 seconds) measures speed and memory and checks with German and English test questions whether the model finds the right passages. "Estimated" becomes "measured"; the estimates of the other models follow this measurement. Before the first short test they are based on a brief computing test and the values of the reference computer.
- **Use** makes the model the active embedding model. If there is already an index of the same model from Ollama, Zotivity offers to take it over: 24 samples are re-embedded and compared; if the vectors match, there is no need to re-embed the whole library. The result immediately states what the adopted index does not contain – for example texts last indexed with another model – and offers to embed only those.
- **Prefixes** are placed before each text before it is embedded; many models use them to tell search queries from passages. For downloaded models they can be changed in the details (for your own models also the pooling); **Restore default** brings back the tested catalog values. Changed prefixes result in a separate index – the previous one is kept under **Stored indexes**. For the active model, Zotivity then explains what needs embedding, just as after a model switch.
- **⋯** lets you delete the model file, open the model description and discard a cancelled download. The index of a model is deleted separately under **Stored indexes**.
- Models with a selectable **vector length** (e.g. EmbeddingGemma 2) offer shorter vectors in the detail view: smaller index, slightly less accurate.

For most libraries – including the humanities and social sciences with German and English literature – multilingual general-purpose models are the best choice. Domain models mostly exist only in English (e.g. MedEmbed for medicine). Large models like Qwen3-Embedding 4B are the most accurate but very slow without a graphics card. On computers without AVX2 (older or budget processors) the built-in runtime runs as well, only more slowly; the fast models suit them.

The catalog ships with Zotivity and is renewed with every version. Under **Advanced → Central model catalog** you can also enter the address of a central catalog (later the file in the Zotivity GitHub repository): it is loaded at start-up and only used if it is newer.

### Search a model by name

The **Search by name** tab (in the **Add model …** dialog) finds more embedding models in GGUF format on Hugging Face, e.g. "e5", "gte" or "granite-embedding"; a pasted Hugging Face address works too. The results show the architecture (whether llama.cpp can run it as an embedding model), size, licence, downloads and date. **Select** opens the file variants (Q8_0 recommended) and suggests prefixes and pooling from the description of the original model. The model then appears under **Your models**, marked "untested" – the short test after the download shows whether search works with it. Models that require a Hugging Face login are not supported.

### Compare models and a model per project

**Compare models …** (at the stored indexes, once two models have an index) asks two models with an index the same question in a dialog (semantic search only) and shows the results side by side; texts found by both are highlighted. This lets you decide on your own library which model suits it better.

In the **Edit project** dialog a project can get its own embedding model. When the project is opened, Zotivity then switches to this model; each model keeps its own index, and if texts are still missing for that model, Zotivity offers to embed them (see below).

### Switching the model

The vectors of a model only fit that model – that is why each model has its own index. After a switch the texts are **not read again**: the text that was read and its passages are kept; they only need to be **embedded** for the new model (for the term see **Index → Indexing = reading + embedding**). This is much faster than a first indexing run.

- Right after the switch, Zotivity asks once whether to embed the texts now and states the number of texts and passages and the estimated duration. **Embed now** only embeds – nothing is read again and nothing is synchronised with Zotero; **Later** closes the dialog. The same switch is not reported a second time.
- Until then these texts count as **to embed**: they have been read but are not yet searchable with the new model. **Indexed** always means searchable with the active model. Semantic search does not find texts still to embed yet; keyword search does.
- Meanwhile, Ask and Literature review show a notice "With … only … of … texts are searchable" with **Embed now** and **Back to …** (the model with the largest index so far).
- Under **Stored indexes**, **Use** switches back at once to a model whose index exists – including its prefixes.
- New texts added after the switch are read and embedded by the next indexing run as usual; the texts still to embed are handled in the same run.
- **Switching during indexing**: the current run ends after the current batch of passages with the result "model switched". Work already done is kept, and no vector ends up in the index of the wrong model. Runs in the queue use the new model; in the report, **Continue with the new model** resumes the run. While a run is working, **Settings → Embedding** points this out.

### Write access and Zotero plugin

Both are optional.

- **Write access** lets Zotivity save evaluation sheets as notes on items and create collections for the literature review. After **Allow write access**, Zotero asks in a dialog of its own. Choose **"Remember my decision"** there, otherwise the permission only lasts until the next restart. If the dialog is hidden behind other windows, click Zotero in the taskbar.
- The **Zotero plugin** adds the right-click menu "Zotivity" to Zotero (index, ask, literature review for collections and items) and starts Zotivity together with Zotero. Installation: **Settings → Zotero and export → Save plugin**, then in Zotero **Tools → Plugins → gear icon → Install Plugin From File**. The full-text search needs the plugin from version 1.3.1: only then does Zotero search itself. If it is missing or older, Zotivity points this out before the search.
- **Index selected items** (right-click in Zotero) indexes exactly these items, not the other texts of the corpora. If an item is in no knowledge corpus, Zotivity asks where it belongs: choose an existing corpus (the item is added to it), create a **New corpus …** or **Index without a corpus**. Without a corpus an item cannot be chosen in Ask or in the literature review – only in Zotero via right-click → Zotivity → "Ask about selected items …". The message in Zotero names the corpora the items are in. Plugin from version 1.3.6; the setup shows older plugins as outdated.
- **Ask about selected items** (right-click in Zotero) opens Ask with exactly these items. If one of them has no full text in the index, a notice above the input field says so: of these items Zotivity only knows the title and abstract. The notice gives the reason (not indexed yet, PDF without readable text, no PDF in Zotero). **Index now** reads exactly these items – if they belong to no corpus, Zotivity first asks where they go – and also rereads PDFs that could not be read before. **Find full text** searches for items without a PDF as under Index → **No PDF (metadata only)**. As soon as the texts have been read, the notice disappears. If you ask anyway, the answer is marked "Title and abstract only".
## Projects

A project bundles corpora, chats and literature reviews for one undertaking, e.g. a master's thesis or an article. Everything is saved continuously; there is no "Save".

The **Project** view lists all projects on the left, one below the other; **New project** and **Import** are at the top. With many projects, the list scrolls on its own. A click opens a project; it is highlighted and the order stays the same. You can change the order by hand: drag a tile up or down with the mouse (a line shows where it will land; the list scrolls at its edge), or choose **Move up** or **Move down** in the **⋯** menu. New projects are added at the end. On the right is the overview of the active project: its corpora with their indexing status, the latest questions and the literature reviews.

- **New project** creates an empty project (name, description, colour).
- The **⋯** menu on a project tile offers Edit, Move up/down, Export as file, Duplicate, Archive and Delete.
- **Export as file** saves the project as a `.zoty` file (`.zllm` files from earlier versions can still be imported) – with corpus definitions, chats, literature reviews and evaluation sheets, but without the index. Use it to back up a project or move it to another computer. **Import** loads such a file; missing collections are reported.
- Literature reviews take the **PDF pages of their citations** along: on the target computer a citation opens the right page in Zotero even before the texts are indexed there – provided it is the same PDF file. Clicking citations needs neither the index nor an embedding model. Zotivity must however synchronise the libraries with Zotero once, and the items must exist in your own Zotero: for groups, membership is enough; items from "My Library" are only found by the same person on another computer.
- A corpus can belong to several projects. When a project is deleted, corpora that are used elsewhere are kept.

### Archive

**Archive** (the **⋯** menu or the button in the project overview) puts finished projects away without deleting anything: the project disappears from the list and from the project switcher and moves to **Archive** at the bottom of the project column (expandable). A click on an archived project offers **Restore from archive**, **Restore and open**, **Export as file** and **Delete**. Archived projects can only be opened after restoring them. At least one project always stays open.

## Knowledge corpora

A knowledge corpus defines which texts from Zotero are searched. It consists of collections (each with all its subcollections), whole libraries or single items – from your own library and from groups.

### Creating and editing a corpus

1. Choose **Corpora → New corpus** and enter a name.
2. Tick the desired collections in the **Zotero library** list. A ticked collection includes its subcollections; they appear ticked as well.
3. Click **Create corpus** or **Save**.

The collection list scrolls in its own area; the header and the search field stay in place. Your own library and the groups are distinguished by colour: library titles and the headings "My library" and "Groups" carry a coloured bar. The search field filters collections by name; **Expand/collapse all** and **Refresh** are at the top right.

Single items are added to a corpus from the **Search** view (**Add to corpus**). They appear as dashed chips above the collection list.

The **⋯** next to a corpus in the list on the left offers **Remove from this project** (the corpus is kept and then appears under "Other corpora"), **Index** and **Delete corpus …**. Deleting asks in a small dialog; there you can also choose to only remove the corpus from the project instead.

### The figures

Below the selected sources Zotivity shows – even before indexing:

- **Items** – Zotero items in the selection (without notes).
- **Texts (PDF etc.)** – files with text that can be indexed. They split completely into the next four figures: texts = indexed + to embed + open + no text / error.
- **indexed** – searchable with the active embedding model. The addition **of which … to refresh** names indexed texts that the next run reads again, e.g. for more accurate page numbers after an update or because the file has changed; until then they are searchable with their previous text.
- **to embed** – read, but not yet embedded for the active embedding model (after a model switch). The notice below offers **Embed now**.
- **open** – not yet searchable with the active model; the next run reads them. These are new texts, but also texts read before that lack the vectors of the active model and are read again anyway.
- **no text / error** – e.g. scans without a text layer.
- **passages searchable** – passages that can be found with the active embedding model.

For a library that has never been synchronised, "–" is shown together with **Synchronise now**: the synchronisation reads the metadata from Zotero, and the figures appear afterwards.

The buttons below index the corpus, ask questions about it, use it for a literature review or show its texts in the index.

## Index

The **Index** view applies to all projects. This is where the texts of all corpora are read and made searchable – including corpora of other projects and corpora that no longer belong to any project ("Remove from this project" does not delete a corpus; you can delete it under **Corpora → More corpora → ⋯**). The **Index status (all corpora)** card therefore counts all corpora together, each text once. The **Corpora (all projects)** table shows the corpora of the active project at the top ("This project") and the others below ("Other corpora", each with its project or "in no project").

### Indexing = reading + embedding

Indexing consists of two steps:

1. **Reading** – Zotivity extracts the text from the file, recognises the page numbers and splits the text into passages. From here on, keyword search finds the text.
2. **Embedding** – the embedding model turns each passage into a vector, a list of numbers representing its meaning. Only then does semantic search find the passage, across languages too.

The vectors belong to their model. After a model switch only step 2 is needed ("to embed"); a text that only needs to be read again stays searchable with its previous vectors ("to refresh").

### Indexing

**Index all corpora** first synchronises the metadata with Zotero and then reads all new and changed texts. Texts already read are not processed again; Zotivity recognises changed files by their checksum. **Full synchronisation** reloads all metadata (otherwise this happens automatically once a week).

While reading, Zotivity determines the **printed page numbers** from headers and footers (volume, year and issue numbers are filtered out, the page range from Zotero serves as a cross-check) and remembers where a new page begins inside a section. If no numbering can be found, the source counts as "without page numbers" (n.p., German "o. S.").

At the top there is always the **Index status** across all corpora: the active embedding model, texts, indexed (with the addition "of which … to refresh"), to embed, open, problems and searchable passages, plus when the last check took place and when the next automatic check is due. Texts = indexed + to embed + open + problems. The button states what a run does, e.g. **Index: read 9 · re-read 44 · embed 2** – one run does everything at once. If only vectors are missing, **Embed only** (or **Embed … for …**) embeds them with the estimated duration, without reading anything again. The **Corpora** table shows the same figures per corpus, "to refresh" as a small symbol next to the number of indexed texts; it is reloaded together with the status, also after a synchronisation in the background. With more than ten corpora it scrolls within itself instead of making the page longer.

On the right, **Texts in the corpus** lists the texts of the selected corpus by state: indexed, to embed, to refresh, open and problems. The list reloads after every synchronisation with Zotero and after every indexing run, also when the synchronisation ran in the background; items newly added in Zotero thus appear under **Open** by themselves. The **Reload** arrow at the top fetches the list by hand at any time.

During a run, the **Running indexing** card shows a progress ring with percentage at the top, the embedding model and the **estimated remaining time** ("approx. … left"). It is based on the speed of this run and becomes more accurate after the first texts; while part of it cannot be estimated yet, it reads "at least … left". Below follow "Text … of …" (how many to read and how many only to embed), the current text with page and passage progress, the next texts in this run and the texts finished last. The same ring with percentage and remaining time appears in the status bar. Three counts must be distinguished:

- **embedded in this run** – passages this run has processed;
- **… of … passages searchable across all corpora** – all passages in the index that are searchable with the active model, including earlier runs; the same number appears in the status bar. It is therefore usually larger than the count of this run;
- **… of … passages of this text** (below the current text) – only the progress of the text currently being embedded.

How long 100 pages take is shown by the model catalog under **Settings → Embedding**. You can keep using Zotivity meanwhile. Cancelling loses at most the current text; the next run continues from there.

### Queue

If you start indexing while another run is already working – e.g. **Index** for a corpus, **Embed only**, **Index all corpora** or via the context menu in Zotero – it is added to the **queue** instead of being refused. The **Queue** card below "Running indexing" shows for each task its kind (index, embed only, retry texts with problems …), the corpus and its projects, what is currently open there, and how long the task has been waiting.

- The arrows change the order; the bin removes a task.
- The runs start one after another once the current one has finished. **Cancel** only stops the current run; then the next one starts.
- A task that is already waiting is not added twice. The status bar shows how many runs are waiting.
- While runs are waiting, the automatic check pauses. The queue lasts until Zotivity is closed.

### After the run: report and history

When a run has finished, Zotivity reports the result – even if you are working in another view ("Show" leads to the index). The live view gives way to the **Last run** report: result (done, done with problems, stage finished, model switched, cancelled or error), time, duration, trigger (manual or automatic) and the key figures. Depending on the result there is **View problems**, **Continue now**, **Continue with the new model**, **Resume** or **Start again**. **Processed texts** lists all texts of the run (clickable to Zotero), followed by the log. The × hides the report.

The **History of runs** keeps the last runs permanently in the index – so even after a restart you can see what happened, e.g. at night in stages. It shows the five newest at a glance, older ones by scrolling. Clicking a row shows its report. Automatic checks with nothing to do do not appear in the history; they only update "last checked".

### Texts of a corpus

The right column always shows the corpus selected in the **Corpora** table (its name at the top of the column). Preselected is the corpus of the active project whose texts were most recently read or embedded; a corpus you click stays selected until you switch projects. The column shows the texts of this corpus in groups: **In progress** (the text currently being read or embedded, with its progress), **Indexed** (searchable with the active model; with title, author, year, pages and passages), **To embed** (read, not yet embedded for the active model), **To refresh** (searchable, will be read again in the next run), **Open** (will be read in the next run; texts read before are marked "read before, will be read again") and **Problems** (with the error message). During indexing the column is updated continuously ("live"); a text only appears under "Indexed" once it is fully embedded. Clicking a title shows the item in Zotero; the PDF icon opens the file. The filter field searches title, people and year.

### Texts without a PDF: find full texts

At the bottom of the column, **No PDF (metadata only)** lists the items of the corpus without a PDF or other readable file. In the index they only appear with title and abstract. **Find full texts** searches for them in the same way as **Full texts** in Research: first Zotivity adds a missing DOI (via OpenAlex, otherwise Crossref or DataCite) and enters it in Zotero. Then it lets Zotero search itself, as with "Find Full Text" – this reaches publisher versions through your institution's access (VPN) and needs the Zotivity plugin. Finally it fetches open versions (OpenAlex – including other versions of the same title and repository pages –, Semantic Scholar, Europe PMC, arXiv, ERIC) and checks each one: really a PDF, title or DOI on the first pages. Paywalls and bot protection are not circumvented.

PDFs found are then attached to the item in Zotero. A short synchronisation at the end brings them into Zotivity; they then appear under **Open** and are read in the next indexing run. The other items show the reason (e.g. "Zotero: nothing found; no open version known"). **Search again** tries them once more, for example with VPN switched on or after you entered a DOI in Zotero. To enter DOIs and attach PDFs, Zotivity needs write access in Zotero; if it is missing, Zotero asks the first time. The search is not possible during indexing. If a source asks for a bot check or a login, the item is listed under **Fetch yourself** (see Research → Full texts).

### Duplicates

If the same work exists more than once in Zotero – e.g. in "My library" and in a group, or as a duplicate that was not merged – Zotivity uses only one copy per work. It is detected by DOI (DOI field or "DOI: …" in the Extra field), otherwise by title, first author and year. Short titles like "Editorial" are only grouped by DOI, items with different DOIs never (usually different versions, e.g. preprint and article). If the same item is in several collections, that is not a duplicate – it is in the index only once anyway.

- **Before indexing**: when you start a run by hand and there are new duplicates in its scope, Zotivity asks beforehand – never during the run. For each work you see the copies with library, collections and whether their text has been read and page numbers detected. The copy from the corpus is preselected if it is equally good; "For all: Copy from …" picks one library for all works (unless the copy there would be worse). "Not a duplicate" uses all copies.
- **The rule** (for background runs and runs started from Zotero, which do not ask): first a copy with readable text, then one with a file; among equally good copies the one from the corpus or collection of the run, then the one with text already read and detected page numbers, then the preferred library (**Settings → Index → Duplicates**). The question can also be switched off there.
- **Effect**: only the chosen copy is read and embedded. In questions and literature reviews the work counts as one source with one evaluation sheet; citations, pages and links come from the chosen copy. This also applies in corpora that only contain another copy – on the right under "Texts in the corpus" it then says "copy from …".
- **Changing it later**: **Index → Duplicates** lists all detected works. **Choose again for a corpus** opens the selection for all works of a corpus, with its copies preselected; only "Apply" saves. The next run reads a newly chosen copy; until then the previous copy stays in use.

### Automatic, in stages and safe

These settings are under **Settings → Index**; the gear at the top of the Index view leads straight there.

- **Update in the background**: while Zotero is open, Zotivity regularly checks for new and changed items.
- **Stages**: at most a given number of texts per run and only within a time window (e.g. 22:00 to 07:00). For large libraries with thousands of PDFs this is the most convenient way.
- **Read texts in a separate process**: a broken PDF that crashes or hangs the reader is marked as an error after the time limit – the run continues.
- **Keep the computer awake** prevents sleep mode during indexing.
- If the embedding service is briefly unavailable (e.g. Ollama restarted), Zotivity waits for a configurable time instead of aborting.
- **Index backup**: after indexing runs, at most every 12 hours; the two newest are kept. It is stored in the data folder, i.e. on the same drive.
- **Back up and import all data:** Settings → Program & data → **Backup** (see the Settings chapter).

### Texts without text or with errors

"No text" usually means scans without a text layer. Remedy: enable text recognition (OCR) under **Settings → Expert → Reading** or save the PDF again with text recognition. Then click **Try again**. Text recognition is built in (Tesseract with German and English) and takes about 2 seconds per page, so roughly 10 minutes for a 300-page book. For other languages (field **OCR languages**, e.g. `deu+fra`) you need your own Tesseract installation with that language data; Zotivity uses it if it has all the chosen languages (it looks for `tesseract.exe` on the path and under "Program Files\Tesseract-OCR").

**Recognising scans before the run:** if text recognition is off, a run you start by hand first checks the open PDFs for scans: a sample of pages per file, without text recognition, at most about 15 seconds; the result is kept per file. If it finds any, Zotivity lists them with the number of pages and the approximate duration and offers **Switch on text recognition and index** or **Index without text recognition**. "Do not ask again" switches this check off (switch it on again under **Settings → Expert → Reading → Check for scans before indexing**). Runs in the background and from Zotero do not ask. If texts without text remain after a run and text recognition is off, the message offers **Switch on text recognition and read again**, as do the **Problems** group on the right under "Texts in the corpus" and the card **Texts without text or with errors**. If text recognition is already on, the button for problems is called **Read again**.

A normal run ("Index") does not read texts without text or with errors again – otherwise every run would retry the same files. If such texts remain in the scope of the run, the message at the end says so ("All other texts are up to date. Not read again – with errors or without text: 16.") and offers **Try again**. Other ways:

- **Index → corpora:** the ↻ icon next to "Index" appears for a corpus with problems and reads only its problem texts again.
- **Corpora → "…" of a corpus → Try texts with errors again**.
- The card **Texts without text or with errors** under Index: **Try again** for all corpora.

After an **update**, the first run reads texts with errors again once by itself, as the new version may have fixed the error. Texts without text are not included. If a text fails again, it stays until the next update.

The list of problems shows each attachment separately. An item with several attachments can be searchable despite a problem – the search then shows "indexed".

### Figures

Under **Settings → Index → Figures** you can use figures in PDFs. While reading, Zotivity finds embedded images and drawn charts that are large enough, with their caption ("Figure 3 …", "Abbildung 2 …") and the text in the chart (axes, legend). Logos, decoration and whole scanned pages do not count. **Describe** has a language model (helper or main model) describe each figure in a few sentences – with the image if the model understands images, otherwise from caption and text only; Zotivity shows the estimated tokens first. The descriptions become searchable with their page and appear under Ask as **Figure (machine-described)**; the model does not quote them verbatim. Numbers in charts may be misread – if in doubt, look at the figure in the PDF. **Search already read PDFs** searches PDFs read earlier (reads only, does not re-embed the text). Descriptions belong to the file: reading the same file again keeps them at no cost.

**Getting started** – best before the first indexing run, so Zotivity finds the figures while reading:

1. Under **Settings → Language models** choose a model that understands images; the helper model is usually enough. Examples are Claude, GPT and Gemini, many OpenAI-compatible servers and, locally, a vision model via Ollama (then the images stay on your computer). If the server does not know a **reasoning depth** (some have no "medium", only "low", "high" and above), Zotivity sends the next allowed value and no longer offers the rejected one in the settings.
2. Under **Settings → Index → Figures** switch them on and choose: **Model** (helper or main model), **Maximum per text** (default 40; figures with a caption first), **Send the image** (off: only caption and text in the chart go to the model – cheaper but less accurate) and, if you like, **Describe automatically after each indexing run**.
3. Index the corpus. Figures are described automatically after the run or with **Describe**. Already indexed: switch on and **Search already read PDFs**.

**Costs:** per figure Zotivity reckons with about 1700 input tokens with the image (900 without) and 150–400 output tokens; 1000 figures are about 1.7 million input tokens. With a local model or a university server without billing this costs nothing.

The numbers on the card (e.g. "250 figures found in 40 texts, 0 described") cover the **whole index**, i.e. all corpora. With **Scope** you pick a single corpus; the numbers and **Describe** then cover only its texts. "Search already read PDFs" always covers the whole index.

**Describe automatically after each indexing run** (off by default): after each indexing run – by hand, from the queue, in the background or from Zotero – and after "Search already read PDFs", a separate task describes the figures still open, across the whole index. Indexing does not wait for it. **At most per run** (default 200) limits the amount; figures with a caption come first, the rest follows with the next run. As no confirmation with an estimate is shown, paid models charge without further confirmation. If the key for the chosen model is missing, the run report says so. If an automatic task produces no description at all (model not reachable), automatic describing pauses for six hours; describing by hand lifts the pause.

**Re-describe with image:** descriptions made without an image (only from the caption and the text in the chart, e.g. because "Send the image" was off) are counted on the card as "… of them without an image". The button **Re-describe with image** has them described again with the image – after an estimate – within the chosen scope. The previous description stays until the new one is there; if the model does not accept images, it stays as it is. Notes "not described yet" in saved answers under **Ask** disappear as soon as the figure is described.

### Web page snapshots

Saved web pages (snapshots, HTML) are only indexed if the item has no PDF or EPUB. Otherwise the same text would be in the index twice – including the menus and reference list of the publisher's page – and answers would show duplicate passages. If the PDF yields no text or is deleted, Zotivity reads the snapshot at the next indexing run.

### Word and LibreOffice documents

Besides PDF, EPUB and web pages, Zotivity also reads **Word files (.docx)** and **LibreOffice documents (.odt)** stored as attachments in Zotero: the main text with headings, lists and tables; footnotes and endnotes follow at the end of their page or of the document. For documents with tracked changes, the current state counts. Headers and footers, comments and indexes are not read. The old Word format (.doc) is not supported – convert it in Word with **Save as → Word Document (.docx)**.

**Page numbers:** Word and LibreOffice record where the pages break when a document is saved. Zotivity uses this, including a different first page number. These are the pages as the document was laid out when last saved – on another computer or with other fonts they may differ slightly. Without this information (e.g. a Google Docs export), citations read "o. S." (n.p.).

Clicking a citation shows the passage as usual. Because Zotero does not display Word files itself, there is **Show in Zotero** instead of **Open PDF**; from there, a double-click opens the document.

## Search

The **Search** view is a search engine for the whole Zotero library – your own and all groups. It needs no language model and is therefore fast and free.

### Search catalogue

The search uses a local catalogue of the metadata of all libraries. Zotivity creates it when the view is opened for the first time (Zotero must be running). Afterwards Zotivity keeps it up to date by itself: while Zotero is running, it compares the version numbers of the libraries with the state at the last synchronisation every minute and synchronises when something has changed – at most every two minutes and only what changed, usually within seconds; otherwise hourly. Group libraries report no version number in Zotero; there, new and deleted items are noticed immediately and changed fields at the hourly synchronisation. The bar at the top shows the size and date of the catalogue and – while a synchronisation is pending, e.g. during indexing – the notice **Zotero has changed since** with **Synchronise now**. The search also works without Zotero.

### Single-field search

Type into the large field and press **Enter**. Title, people, publication, tags, abstract and DOI are searched. These rules apply:

- All words must occur (AND).
- Words are matched as word beginnings: `digit` finds "digital" and "digitisation".
- `"exact phrase"` in quotation marks searches for the word sequence.
- `-word` excludes hits containing that word.
- `OR` (or the German `ODER`) between two words finds hits with either, e.g. `youth OR adolescence`.

### Advanced search

**Advanced search** opens individual fields that apply in addition to the large field:

- **Title**, **Author, editor**, **Publication / journal / publisher**, **Tags**, **Abstract**, **DOI**
- **Full text (indexed texts)** – searches the text of the indexed PDFs and shows the passage found as a highlighted excerpt.
- **Year** from–to, **Item type** (e.g. journal article, book), **Libraries** and **In collection** (including subcollections)
- **only with PDF**, **only indexed texts**

**Clear fields** resets everything. Results can be sorted by relevance, year, title or author; **Load more** shows the next 100.

### Previous searches

The panel on the left lists all searches, regardless of the project, newest first – with the search term, further fields and filters, number of results and time. A search that is run again moves to the top instead of appearing twice. A click on a search **fills the search fields** (opening the advanced search if needed) but does not search yet, so you can adjust it first; **Search** or **Enter** runs it. The **×** removes a search from the history, the bin clears the project's history. From six entries on, a filter field appears. Each project has its own history; it is exported with the project.

### Results

Each result shows title, people, year, item type and publication, and below that its **locations in Zotero**: the library (coloured: your own or a group) and all collections containing the item. Clicking a location shows the item in Zotero in exactly that collection.

- **Show in Zotero** – if the item is in several places, a selection opens.
- **PDF icon** – opens the PDF in Zotero.
- **Quote icon (❝)** – copies the **reference** in the citation style from the settings (Settings → Zotero and export), formatted for Word (italics stay italic) and as plain text. The message names the style. Zotero provides the reference; if Zotero is closed, Zotivity builds a simplified form and says so.
- **Corpus icon** – **Add to corpus**: all corpora are offered, those of the active project first. If a corpus belongs to no project, Zotivity then offers to assign it to the active project. If the item is already included it is marked and can be removed there. **New corpus from selection** creates a corpus with exactly these items.
- **⋯** – copy the in-text citation (e.g. "(Gong/Li 2026)"), copy the DOI link or Zotero link, save as Word, BibTeX, RIS or Markdown, ask about this item, file in a Zotero collection.
- On the right are the indexing status (indexed, not yet indexed, no text, no PDF) and the corpora that already contain the item; those of the active project are highlighted.

### Selection and bulk actions

Use the checkboxes on the left to select results: **Shift+click** selects a range, **Ctrl+A** all results shown (outside the search fields), **Esc** clears the selection. The selection **is kept across several searches** – so you can collect sources from different searches; it applies per project until cleared. As soon as something is selected, a bar appears above the results and stays at the top while scrolling. It shows how many items are selected and how many of them come from earlier searches, and offers:

- **Copy reference list** – all selected items in the chosen citation style, sorted as in the style.
- **Copy in-text citations** – e.g. "(Gong/Li 2026; Samatha et al. 2025)".
- **Export** – **Word (.docx)** with citations and bibliography as Zotero fields (style can be changed with the Zotero Word plugin), **BibTeX (.bib)** for LaTeX, **RIS (.ris)** for other reference managers, **Markdown (.md)**.
- **To corpus** – add to any corpus or create a new one. Newly added texts must be indexed afterwards; the message offers **Index now** for this.
- **Ask questions** – opens **Ask** with exactly these items as scope. If some are not indexed yet, Zotivity asks whether to index them first (the run goes into the queue if needed) or to ask with the indexed ones only.
- **⋯** – **File in a Zotero collection** (existing or new collection; requires write access, see setup). A Zotero collection belongs to one library: if the selected items are in different libraries, you choose the library; items from the others are skipped.
- **Show selection only** lists all selected items, including those from earlier searches; **Clear** empties the selection.

## Ask

In **Ask** you put questions in your own words. Zotivity looks for matching passages in the selected corpora and has the language model write an answer from them. The model may only use what the passages say; every statement carries a number as citation. The list of chats shows the date and time of creation, each question in the chat its time.

### What is searched

At the top you choose the **knowledge corpora** – several are possible. Without a selection, all corpora of the project are searched. From the Zotero plugin you can also ask directly about a collection or a selection of items; it then appears as a chip, and the × returns to the corpora.

Next to it you choose **Answer** or **Passages only** (shows the passages found without an answer from the language model – fast and free). The **preset** sets the search and answer values for a purpose all at once (fast, balanced, thorough). A dot indicates that values differ from the preset. The slider icon opens the **search options**: number of passages, maximum per text (up to 50), research rounds and multi-query – for this session only. If you then change something under Settings → Expert or choose another preset, the session values no longer apply: what was set last wins.

### Scope: whole texts or passages

The **Scope** switch decides how much text the language model gets:

- **Automatic** (default): if the texts in scope stay below the language model's limit together, it gets the **whole texts** with page marks, otherwise the best-matching passages. A question about a book or a few articles is thus answered from the whole text instead of a few excerpts.
- **Passages**: always passages, with the values from the preset and the search options.
- **Whole texts**: the whole texts. If they do not fit, the button is greyed out and the hint gives the reason, e.g. "Too much text: about 2.1 million tokens".
- **In stages**: for texts above the limit (at most 5 texts). Zotivity splits the texts into stages, at chapter starts where possible (numbered headings such as "4.2 …", "Chapter 3"). For each stage a model writes notes on the question with page numbers, then the main model answers the question from all notes. This is slower and needs more requests (one per stage, up to three at a time), but it is complete. The notes are listed, collapsed, below the answer. Whether the helper or the main model writes the notes is set under Expert ("Notes when reading in stages", default helper model); a stage is at most 40,000 tokens long. If the texts fit after all, Zotivity reads them whole. "Automatic" never chooses stages by itself, but the plan line suggests them ("More complete: read in stages").

The limit per provider is under Settings → Expert → "Whole texts under Ask" (defaults: Claude, OpenAI and Gemini 100,000 tokens, Mistral 50,000, DeepSeek 40,000, Ollama 6,000, compatible servers 8,000; 0 = never). Local models often have only 8,000–32,000 tokens of context. The texts come first in the request, so follow-up questions in the same chat use the provider's cache (prompt caching) and cost much less. A chat with whole texts stays with them. Citations read [1, p. 64] in the text and become numbers after the answer; each leads to the cited page, and **Open PDF** jumps there.

A question from Zotero (right-click → Zotivity → Ask) uses "Automatic". In **Index → Texts in the corpus**, the speech-bubble icon next to a text starts a question about exactly this text (**Ask this text**).

With "Automatic", the values for passages follow the number of texts in scope:

| Texts | Automatic |
|---|---|
| 1–3 | whole texts if they fit; otherwise no limit per text, no diversity penalty (MMR 1), neighbouring sections, as many passages as fit the context budget |
| 4–30 | more passages (up to 25), 3–4 per text |
| 31–200 | 2 per text, more passages (up to 40) and more candidates, so that as many texts as possible appear |
| over 200 | as above, plus a hint to narrow the scope |

Values you have deliberately set differently from the preset under Expert, and session values, stay as they are. If you always want fixed values, switch off "“Automatic” adjusts the values to the number of texts" under Expert.

Above the input field, the **plan line** shows what happens when you send, e.g. "Whole texts · 1 text · about 70,000 tokens" or "Automatic · 25 passages, at most 4 per text · 12 texts in scope · adjusted" (the tooltip lists the adjusted values). Active session values appear there with **Reset**. Below each answer, the **Basis** line says what the answer rests on, e.g. "Basis: 18 passages from 7 of 100 texts" or "Basis: whole text".

### Question type: overview with one card per text

Together with the multi-query search, the helper model classifies the question: **Detail** (a question about content, including a comparison of concepts, definitions, theories or positions), **Overview** (a question about the texts as a whole, e.g. which texts, methods, samples or results there are) or **Evidence** (looking for evidence for a statement). The plan line shows the type detected last; **Question type** lets you set it.

For an overview question about more than three texts, the language model gets a short **card** per text plus the best matching **passages** from the full texts (about a third of the volume). The card contains author, year, title, type and venue, abstract and – where one exists – the evaluation sheet from a literature review. About 300 tokens per text; 100 texts are about 30,000 tokens, and every text appears (newest first if the budget runs out). The cards give the overview, the passages details and verbatim evidence with page; the basis below the answer names both. If a question mainly needs details from a few texts, choose the question type "Detail" or ask single texts.

### How the search works

1. The helper model phrases several search queries in German and English (**multi-query**). They can be expanded above the answer.
2. Each query searches by meaning (embeddings) and by keyword (BM25); the rankings are merged.
3. Similar passages are thinned out in favour of variety, with at most a few per text (with "Automatic" depending on the number of texts, see above).
4. Optionally, **research rounds** check whether aspects are missing and search specifically for them; **re-ranking** reorders the candidates with the helper model or a local cross-encoder.

### Questions about a particular text or figure

**Named text:** If the question contains the title of a text in the search scope – the full title, or the main title before the colon if it has at least five words – Zotivity first searches that text alone. Its passages get a little over half of the budget; the other texts fill the rest. The basis below the answer names it ("first from the text you named: …"). Shorter main titles do not count, as they are often simply the topic of the question. For a question about this text only, use **Ask this text** (Index → Texts in the corpus).

**Figure by number:** "Describe Figure 1 in …", "What does Fig. 3 show?", "Abb. 2 and 4": Zotivity looks for the figures with that number in their caption – in the named text; if the question names none, also via the first author's last name or the text of the previous question ("And Figure 2?"). Without a named text only if the number occurs in at most two texts of the search scope. Figures found come first among the passages, together with the passage containing the caption.

- **Described:** the model gets the description ("Figure (machine-described)").
- **Not described yet:** the model gets only the caption and the text in the chart ("Figure (not described yet)") and says so in the answer. Below it, **Describe the figure and answer again** has only this figure described (as set under Settings → Index → Figures) and asks the same question again.

With **whole texts**, each text is followed by its described figures as a separate section with their page.

### Answer and citations

Clicking a citation number **[n]** shows the passage with its page; from there, **Open PDF** opens the file at exactly that page, and the copy icon copies the whole passage with the citation in the selected citation style (e.g. "(Gong/Li 2026: 2)" with FHNW) and the bibliography entry. All passages are listed below the answer; the bars show their **relevance** compared with the best passage for this question (not a probability).

After the answer, the icons at the bottom right **copy** it (text with references) or **export** it (Word, LaTeX, Markdown). The list of passages can be copied and exported in the same way. See the chapter Export for details.

Follow-up questions refer to the conversation so far. The project's previous questions are listed on the left; **New question** starts a new conversation.

## Database search

**Database search** (Ctrl+2) takes a search in subject databases from the research question to the selected literature in Zotero. The machine searches, removes duplicates and suggests – you decide. Every database search belongs to a project; the view shows the searches of the active project, the project page their status. The data is stored in `research.db` in the data folder. Searches without a project (e.g. after a project was deleted) are listed under “Without project” and can be assigned. A database search has nine tabs (Alt+1 … Alt+9): Research question, Databases, Search strategy, Search & import, Pool, Target & folders, Screening, Handover and Full texts. Everything is saved automatically. The header shows where the project stands, e.g.The tabs show the status: a tick when done, the number of records for the pool, the screened ones for screening. The line below says what to do next; **Next** leads to the next tab and turns blue once nothing is open in the current one. Nothing is locked: you can switch to any tab at any time.

### Research question and databases

**Research question** holds the research question, a short description and the inclusion and exclusion criteria (one line per criterion). The exclusion criteria work in three ways: they are offered as reasons in screening and for full texts, they feed into the AI suggestions, and they go into the log. They filter nothing automatically; an exclusion block in the search strategy arises from them only if a criterion is clearly recognisable in the title. Also here is the **selection process** (up to three reviewers, procedure). Under **Databases** you choose disciplines; the app suggests matching databases from its catalog, with access, terms of use and the key needed. Directly searchable are PubMed, OpenAlex, Europe PMC, ERIC, EconBiz, Semantic Scholar, arXiv, OSF Preprints and swisscovery. Licensed databases (PsycInfo, CINAHL, SocINDEX …) use the **RIS route**: search and export there, import here. The app never logs in to licensed databases and does not automate a browser.

You store keys under **Settings → Databases**: OpenAlex (required since February 2026), PubMed (10 instead of 3 requests per second) and Semantic Scholar. The Databases tab shows when a key is missing. **Test** next to a stored key sends one small request to the service and shows the result: works, key rejected (check the key), service is throttling (due to the service, try again later) or no connection. The key itself is never shown. If Semantic Scholar throttles despite a key, the app waits longer (10, 20, 40 seconds) and tries again; counting hits there fetches only IDs, no abstracts. The key for the Zotero web API is under **Settings → Zotero and export**; it is only needed if a database search writes through zotero.org instead of Zotero on this computer.

### Search strategy, search and import

The **search strategy** consists of concept blocks (e.g. population, phenomenon, context, plus an exclusion block): within a block OR applies, between blocks AND, exclusion blocks are added with NOT. From them come the search strings per database on the right, with live hit counts; both sides scroll on their own. **AI suggestions** appear directly with the blocks: what a block still lacks in its card, new blocks as a dashed card of their own. × drops a term, ↻ requests a block again, **Adopt** or **Adopt all** turns them into firm terms. Blocks are optional: ready-made search strings can be pasted under **Search & import** or loaded as text files. There, search strings are versioned; a PubMed string can be translated into all selected databases (the translation is a suggestion – check and count). **Count all** and **Search all** run over all directly searchable sources; If a search string says “searched with v1 – search again”, the last search ran with an earlier version: only **Search** runs the current one; the circle icon only fetches the hit count. RIS files are dropped into the drop zone in the panel on the right, together with the **search date**, the day of the search in the database. Also on the right you enter **other sources** (reference lists, websites, registers). Every search is logged; **Log of runs** opens a window.

**Language and cut-off runs:** many databases only return the most relevant hits (OpenAlex e.g. 200 of 20,838). Whatever ranks below – often the few German-language studies – is then missing from the pool. The table of search strings shows this as "200 of 20,838 fetched – only the most relevant", with a summary and suggestions at the top. In OpenAlex, PubMed, Europe PMC and swisscovery a **language** can be set in the search string; the button **DE** adds a second query with the same search, German hits only (name with "_de"). swisscovery warns about very short terms such as "KI" or "AI": they match a lot across the whole catalogue, also in other meanings. If German-language databases without an interface are chosen (FIS Bildung, SSOAR, peDOCS) and not imported yet, a note on the right explains how to export RIS there.

### Pool and prefilters

The **pool** holds all records without duplicates (DOI, PMID, OpenAlex ID, accession number, title) – per search string the records of the latest search, plus the imports. It remains the complete list after screening, so the filter “all decisions” also shows the decisions from screening. Prefilters and the recall check are in the panel on the right. **Check against Zotero** marks what is already in the target library; you can choose it right next to the button, normally your own library. If it changes later, the pool asks for a new check. **Prefilters** only mark, they never delete: an exclusion rule such as "cyberbull*, bully*" can have exception terms; records with an exception term become **borderline cases** instead of being hidden. **Review hidden records** opens a quick review with multiple selection. Missing abstracts are fetched via Crossref, PubMed and Semantic Scholar; without an abstract a record appears as "title only", never as an exclusion. The **recall check** tests known key papers (DOIs) and warns if one is missing or silently hidden.

**Languages:** the **Language** filter lists the languages in the pool with counts ("German (11) · English (3241) · unknown (942)"). It only applies to the list; **As prefilter: only …** turns it into a prefilter with one click, which then also hides records in screening and in the AI run. The pencil edits the **language** prefilter (choose the allowed languages); the menu below adds one. Records without a language are never hidden.

### Folders

**Target & folders** holds the **target in Zotero**: the target library, normally through Zotero on this computer. You also create up to 20 folders with fixed numbers, each mapped to a collection of the target library. The tab comes before screening because including a record there means putting it into a folder; the first nine have the shortcuts 1–9 in screening. You choose collections in the tree as elsewhere in Zotivity; new ones can be marked for creation. Nothing is created in Zotero before you confirm.

### Screening

**Screening** shows the records as **cards** (one record with the full abstract) or as a **list** (all open ones at once). Shortcuts on the cards: **J**/**K** browse, **1–9** include into the folder, **X** exclude (with reason), **?** unsure, **G** borderline case (with reason; the flag stays with the decision), **A** accept the AI suggestion, **Z** undo. In the list you tick what is included; **Apply …** shows the balance and saves everything as one batch, which **Z** undoes as a whole. Queues for open records, borderline cases, unsure and hidden records. If reviewers are entered under Project, you choose at the top who is deciding; the name is kept with the decision and in the log. Each record holds one person's decision: this is not independent double screening, and the log and the report say so.

**Order and language:** screening and AI suggestions take the sources in turn (one card from OpenAlex, one from ERIC, one from swisscovery …) instead of in import order, so an AI run stopped early still covers all sources. At the top a **language** can be chosen, e.g. to screen the few German-language records first; the same choice is offered when starting AI suggestions.

### AI suggestions

AI suggestions are optional: in screening (relevant with a folder suggestion, not relevant, borderline case – each with the criterion and a one-sentence reason), for databases from the research question, for concept blocks, for subfolders (from the research question, the titles in the pool and those of included works) and for the report. Database search uses the model of the **pre-selection in literature reviews** (Settings → Expert → Literature review: helper or main model) with its reasoning depth. Only title, journal, year and abstract of the records plus the project text are sent – nothing from Zotero and no full texts. Before each run the app shows the estimated tokens and – if a price is known – the costs; a run can be stopped. The **AI suggestions** switch hides the suggestions (blind screening). A suggestion never replaces the decision; both are logged.

So that no suggestion ends up on the wrong record, Zotivity numbers the records in each batch and has the model repeat the first words of the title with each number. If the title does not fit the number, the answer is discarded; Zotivity asks once more for records without a valid answer and reports the rest after the run (**Assess again …**). Suggestions from earlier runs in which answers were missing may be mixed up: the bar shows them as **uncertain matches**; a click has them assessed again.

### Handover and log

**Handover** shows the plan per folder: new items (details optionally completed via Crossref, tag "litsearch") and existing ones that are only added to the collection. Writing to Zotero happens only after explicit confirmation; for Zotero on this computer, write permission in Zotero is needed. The **search log** (Markdown, in the style of PRISMA-S) contains sources, search strings with date and version, hit counts, duplicates, prefilters per rule, inclusions and exclusions per reason, AI usage, selection process, full-text assessment and the selected literature; plus CSV files for searches and for records and decisions.

**Selection flow** shows the numbers of the PRISMA 2020 flow diagram as far as Zotivity knows them and can be saved as SVG. The **report for the methods section** is a draft: a language model phrases sources, search, criteria, selection process and flow from the log data, in German or English. It adds nothing of its own; anything missing appears as [fehlt: …] (missing), and Zotivity reports numbers that are not in the data. The log data is sent, not the titles and abstracts of the records. The report does not replace a complete PRISMA report: database search does not cover data extraction, risk of bias or synthesis.

### Full texts

After the handover you obtain the full texts and assess them; PRISMA asks for separate numbers on this. The step is optional and holds nothing up: missing PDFs are the normal case. Get them in Zotero, e.g. with “Find Full Text”; the next time you open the tab it says “available” (PDF, EPUB, Word and ODT count, web snapshots do not). If Zotero is closed, the last known status applies.

For each text you set **Include**, **Exclude** (with reason) or **Not retrievable** (with reason). The log and the flow diagram state the current status; anything open counts as not yet assessed. Without this step the log documents the selection only up to title/abstract screening. Items excluded at full text stay in Zotero. **Take out of collections …** removes them from the collections of this search after confirmation and adds the tag “litsearch-volltext-ausgeschlossen”; nothing is deleted.

**Find full texts** (card on the right) fetches missing PDFs for texts already in Zotero – in batches, with progress and **Stop**. For each text in three steps:

1. **Add the DOI:** if it is missing (almost always for records from ERIC), Zotivity looks it up via OpenAlex by title and year, otherwise via Crossref, finally via DataCite (repositories, reports), and writes it to Zotero. Without a DOI even Zotero's own search finds little.
2. **Let Zotero search itself:** like "Find Full Text" in Zotero – with its rules per publisher, your institution's access (VPN, proxy) and Zotero's own browser. This needs the Zotivity plugin from version 1.3.1 (Settings → Zotero and export → Save plugin, install it again in Zotero) and Zotero on this computer.
3. **Open versions:** all open locations at OpenAlex (repositories and other versions of the same title included, such as a preprint or a copy in a university repository), Semantic Scholar, Europe PMC, arXiv and ERIC. If a location only leads to a web page instead of the PDF, Zotivity looks for the PDF link there (DSpace repositories included). ZIP files are unpacked. Every PDF is checked – really a PDF, the title (or DOI) on the first pages – and attached as "Full Text PDF" with its source address. Zotivity does not attach files over 25 MB by itself; they are listed under **Fetch yourself**.

Zotivity does not circumvent paywalls or bot protection (e.g. "HTTP 403"). What is not found is listed per text with the reason, plus an overview by publisher on the right (shows where a licence is missing). **Try again** searches the unsuccessful ones again, e.g. with VPN.

**Fetch yourself:** if a source asks for a bot check or a login, or the file is very large, the text is listed in the **Fetch yourself** card on the right. **Open** opens the page in your normal browser; there you complete the check, login or VPN as usual and download the PDF. **Watch downloads folder** then recognises new PDFs (ZIP included) in the downloads folder, compares title and DOI with the open texts and attaches a matching file in Zotero. If it fits several, Zotivity asks. Watching ends when all texts are covered, after one hour or with **Stop watching**; files in the folder are never deleted or moved. Both only work with your permission: the first time, a dialog explains what happens; you can switch it off and choose another folder under **Settings → Zotero and export → Fetch full texts yourself**. Without access, the library or interlibrary loan (swisscovery) can help. The handover already adds missing DOIs when creating the items in Zotero (option "Complete the details first").

## Literature review

The literature review leads in five steps to a fully referenced overview text. Each step waits for your confirmation; you can go back to an earlier step at any time. Every step has the same layout: the five steps at the top, below them the collapsed **Prompt** on the left (title, research question, corpora, language, target length) and on the right the buttons that take you further – always in the same place.

### 1. Keywords

You enter a research question, choose the project corpora, the language of the text and the target length. Zotivity proposes a **search strategy**: many search queries in German and English, with synonyms and technical terms. The first query is the research question itself (marked "from the question"); if the input is long – more than about 200 characters or with line breaks – Zotivity uses a short version of its core instead. All queries can be changed, deleted and added to – like search strings in literature databases. **Start search** searches with all queries and moves on to the next step. Afterwards, each query shows how many texts it found and how many only it found; **Repeat search** searches again after a change (the previous ticks are lost).

### 2. Select literature

The helper model proposes a selection (suggested, maybe, excluded, each with a reason). You check the ticks. **As Zotero collection** creates the selection as a collection; items added there are brought back with **Take over from collection**. **Confirm selection** completes the step.

### 3. Evaluate

Each text is read individually – in full up to an adjustable length, otherwise the parts relevant to the question – and recorded in an **evaluation sheet**: research question, method, sample, findings, limitations and verbatim key quotations with page. Zotivity does not leave the page of a key quotation to the language model: it looks the quotation up in the text and sets the printed page number (or "o. S."). Beforehand, Zotivity shows the counted input tokens, the estimated output and reasoning tokens and – if a price is known – the estimated costs. Sheets are reused; if you like, Zotivity also saves them as a note on the Zotero item.

Clicking a ticked text shows its evaluation sheet: short description, fields, key findings, key quotations and keywords, plus model, date and basis (full text or excerpts). Clicking the page of a key quotation opens the PDF in Zotero at that point. **Recreate sheet** reads only this text again and replaces the sheet (and the note in Zotero); text that has already been written stays unchanged.

A sheet serves all literature reviews. It remembers which version of the text it was made from (checksum of the file read, number of characters). If the text was read again later and changed – for instance a scanned PDF after text recognition – the sheet counts as **outdated**: a new literature review recreates it, and existing ones show "outdated" next to the text together with the sections that cite it. After **Recreate sheet**, rewrite those sections with the pencil. The same text read again unchanged does not make a sheet outdated.

### 4. Write

A **thematic outline** (not text by text) is created from all sheets. Headings, focus, word count and assigned texts can be adjusted, and sections can be added, moved and removed. The sections are then written one after the other; every statement is referenced to the text it comes from. Once the text is written, Zotivity switches to **Check** and shows it there.

**Length:** the target length refers to the text as in the finished document: with headings and citations written out ("(Müller et al. 2020, p. 3)") – the notice, the table of contents, the bibliography and the "Literature search method" appendix come on top (Word's word count includes them). Zotivity counts the same way in the outline, the check and when shortening; the number matches Word as long as the citation style names author and year (with a numeric style the text is somewhat shorter in Word). The language model writes citations as short placeholders, so Zotivity converts its target. The outline distributes the target length across the sections; each section gets its word count as a binding upper limit. Language models still often write more. If a section runs long, the following ones get correspondingly less room (down to at most 60 % of their planned length). In the outline, each word count is followed by the number of words actually written.

If the provider stops a section early – at the length limit (with Gemini, reasoning tokens count towards it) or because the output reproduced a longer passage verbatim (a Gemini block) – Zotivity writes it a second time right away: with more room or with the instruction to quote verbatim more briefly. To rewrite a single section, use the pencil icon in the outline; the other sections stay unchanged.

### 5. Check and output

The check counts words and cited texts, looks up every verbatim quotation in the original text and reports citations of texts outside the selection. Quotations not found are often only hyphenation or omissions – still compare them with the PDF before use. The findings are collapsed under **Check findings**; the line says what there is to check, a click shows the details. The text follows below.

It also reports **incomplete sections**: stopped by the provider, with a quotation lacking its closing quotation mark, ending mid-sentence or, in addition, much shorter than planned. **Rewrite** next to the section replaces only that section. Sections more than 20 % over their planned length appear as **sections that are too long**: **Shorten** has the language model tighten a section to the length from the outline, **Shorten all** does this for all of them. Nothing new is added (the evaluation sheets are not sent along); citations and verbatim quotations stay unchanged or are dropped. The current version is replaced – read the section afterwards. If the answer is not shorter, the section stays as it was. **Check again** repeats the check without a language model, e.g. after a change to the text.

**Corrected citations:** if the language model misspells a citation key by one character (e.g. a missing or swapped character) and exactly one text of the selection fits, Zotivity puts in the right key – in the outline and in the text. Page numbers after a semicolon ("p. 181; 198") are merged. The check lists such corrections under **citations corrected**. Older literature reviews are corrected like this when opened; citations that fit no text remain as a finding.

**Texts deleted in Zotero:** if you delete an item in Zotero that a literature review or a saved answer cites, Zotivity keeps its short details (title, people, year, DOI). If another copy of the same work still exists – e.g. after you deleted a duplicate – the citations point to it automatically; if two identical citations then stand side by side, one remains. If no copy is left, the citation stays readable ("Author Year" instead of "n.a. n.d.") and the check reports it. Corrections made in Zotero (e.g. a name or year) appear in the citations and the bibliography automatically; they do not change the running text written by the language model.

A click on a citation in the text opens a small choice: **Show in Zotero** (selects the item in Zotero) or **Open PDF in Zotero** (at the cited page). If a citation has no page, Zotivity looks in the cited text for the passage closest to the cited statement and opens the PDF there; the choice then names the PDF page. That page is only used for opening, not written into the text. With several pages ("p. 1, 9" or "12–14") the first one counts. Where citations link to in exports (Markdown, note in Zotero) is set under **Settings → Zotero and export → Citation links in exports**. Output: **Copy**, **Export** as Word, LaTeX or Markdown, or **As note in Zotero**. All exports end with the "Literature search method" listing corpora, search queries and hits, including when the literature review was created. The list on the left shows the date and time of creation (the tooltip also the last change).

## Export to Word and LaTeX

Answers, passages and literature reviews can be copied and exported. Citations and bibliography come from Zotero so that they remain editable there.

### Word (.docx)

In Word, answers and literature reviews have:

- **numbered headings** (1, 1.1, 1.1.1) using the styles *Heading 1–3*. Word does the numbering, so headings you add later are numbered too.
- a **table of contents** with page numbers (a Word table of contents, from two headings on).
- the **page number** at the bottom right of every page.
- below the title, highlighted in yellow, the notice **"Created with Zotivity (model), status: machine-generated only, not reviewed."** (in the language of the document). It names the main model that wrote the text, or all of them if there were several. For literature reviews written before version 1.3.7 the model was not saved; they name the main model currently set. Delete or change the notice once you have checked the text.

Exported passages and reference lists are not written by a language model; they only have the page numbers.

When you open the file for the first time, Word asks whether to **update the fields**. With **Yes** the page numbers in the table of contents are exact; with **No** estimated numbers remain, which can be off by one page. Once the file has been saved in Word, it no longer asks. If the text changes, click into the table of contents and press **F9**.

Each citation is a **Zotero field**, and so is the bibliography – exactly as if you had inserted the citations with the Zotero plugin for Word. After opening the file in Word:

1. Click **Refresh** on the **Zotero** tab. Zotero formats the citations and bibliography in the selected style.
2. Citations can be changed as usual with **Add/Edit Citation**; **Document Preferences** switches the citation style (for "o. S." see below).

For this to work, the items must be present in the Zotero library Word works with. Items from groups are linked via the group. With the Zotivity plugin installed, citations are always linked exactly to the items, even in an unsynchronised library. If Zotero is closed during the export, Zotivity creates the citations from the stored metadata; the bibliography is then formatted more simply until you click Refresh in Word.

### LaTeX (.tex)

The .tex file compiles straight away: citations appear as `\parencite[p.~12]{key}`, the BibTeX data from Zotero sits in a `filecontents` environment at the top. Compile with pdflatex or lualatex and **biber**. The resulting `literatur.bib` can also be imported into Zotero or replaced with your own Better BibTeX file.

### Copying and Markdown

- **As text** copies the text with short citations (author, year, page) and the bibliography.
- **Formatted for Word** copies the same with headings and emphasis for pasting into Word, e-mail or other programs (without Zotero fields).
- **Markdown (.md)** saves a text file with short citations and bibliography.

Choose the citation style for exports under **Settings → Zotero and export** from the styles installed in Zotero (install new styles in Zotero under *Settings → Cite*, then refresh the list in Zotivity). Footnote styles are not supported yet. The language of the bibliography follows the language of the AI output.

### Page numbers and "o. S."

Citations give the **printed page number** (from the header or footer), not the page of the PDF file – Gillingham (2019) in *Child Abuse Review* 28: 114–126 is cited with "p. 114", even if the PDF starts with page 1. The link into the PDF still leads to the right place. If a source has no page numbers (reports, web pages, some preprints), the citation says **"o. S."** (German for n.p.) – for verbatim quotations, not for every paraphrase.

How "o. S." goes into the Zotero citation in Word depends on the style; the settings show a sample citation:

- If the style prints the page **without** a label (e.g. "(Müller 2019: 114)"), "o. S." becomes the page locator – the style sets the separator itself, also with "ibid.: o. S.".
- If the style puts **"p."** before the page (e.g. APA: "(Müller, 2019, p. 114)"), that would give "p. o. S."; then ", o. S." goes into the citation as a **suffix** (visible and editable in Word in the Zotero dialog of the citation), with the style's separator.

Better change the style in Zotivity later and export again rather than in Word: the marker is adapted to the chosen style. The marker text ("o. S.") can be changed or cleared under *Marker for missing page numbers*.

## CSL editor

Citation styles (CSL) define how citations and the bibliography look. In the **CSL editor** you adapt an existing style – for example your university's – and install it in Zotero. The preview uses **citeproc-js**, the same software Zotero uses to create citations: what you see is what appears in Word.

> **First version:** the CSL editor is still in development. Feedback, bug reports and contributions are welcome – as an issue or pull request on [GitHub](https://github.com/avibecoder42/Zotivity/issues).

### Finding and adopting styles

On the left are three lists: **Mine** (styles edited in Zotivity), **Zotero** (styles installed in Zotero) and **zotero.org** (search across the roughly 10,000 styles of the Zotero Style Repository, filterable by format). The zotero.org list is only loaded when you search (about 300 KB once) and afterwards only fetched again when it has changed. You can also import a .csl file.

Other styles are shown in the preview first. **Use as my own style** creates a copy with its own name and ID – the original stays unchanged and is not overwritten when installing. For **dependent styles** (many journal styles only point to a parent style), an independent copy of the parent style is created.

### Editing in the preview

The preview shows in-text citations (with a page reference) and bibliography entries for typical document types: book, book chapter, journal article, article with four authors, newspaper article, web page, thesis, report and edited book. If your library has a matching item, Zotivity uses it (the most complete one; for articles with the matching number of authors, for the edited book with editors only) – otherwise a made-up English example. Add single items of your own below via the search. The preview language (terms such as "p." or "ed.") can be chosen.

**Choose item types …** sets which types the preview shows: default examples can be deselected, and every other type Zotero knows can be added – e.g. case, statute, conference paper, presentation, film or dataset. The list and the names come from Zotero itself (the last saved version when Zotero is not running). Here too the example comes from your library where it has an item of that type; the switch at the top of the window shows made-up examples only instead. The × on an example hides it, **Restore default selection** brings back the nine default examples. The selection applies to all styles. If a style has no rule of its own for a type, the preview shows how it formats it in general.

**Collection …** shows the items of a Zotero collection (with subcollections, at most 40) as examples – e.g. a collection of typical cases to check a style against. In the window you choose the collection from your libraries; **Show only this collection** hides the item types. The collection and its number of items then appear at the top; its × removes the selection again.

**Click a part of a citation**, for example the year: the panel on the right shows exactly that part's properties – text before and after, italic, bold, small caps, capitalisation; for names "and" or "&", order, initials and from how many names "et al." is used; for dates the form; for page references "p." or "page". The bar at the top of the panel shows the path from the text or bibliography via the macros to the clicked part; clicking selects that level – e.g. the place where a macro sits in the bibliography. Parts can be moved, removed or followed by a new field.

**Moving:** **Earlier** and **Later** swap with the neighbour; at the start or end of a group, the part leaves the group. **To the start** and **To the end** put it at the start or end of the entry (more precisely: of the outermost group). If the selected part stands alone – like the year in the "date" macro – Zotivity moves the next level up: the place of the macro in the bibliography or the whole condition ("if book …, else …"), whose cases keep their order. A note says what is moved. So one click on **To the end** puts the year at the end of the entry.

**"et al."** needs two numbers: **"et al." from … names** (from how many names the list is shortened) and **Of these, show** (how many remain before it). APA shortens in-text citations from 3 names to the first one, some bibliographies from 6 names to the first 3. Below the fields an example of the setting is shown.

Many styles use macros in several places. If the selected part is inside such a macro, the panel says in how many places it applies. In-text citations and bibliography often share a macro, e.g. for the year. Then **Change applies** appears: the default is the part you clicked (**only in text** or **only in bibliography**). With the first change, this part gets its own copy of the macro (e.g. "date-bibliography"); the other stays unchanged. With **in text and bibliography** the change applies to both. After each change the affected examples are marked ("The last change affects 5 of 9 examples"). Without a selection the panel shows settings for the whole style, e.g. "et al." in citations and bibliography, hanging indent or page ranges.

### Code and earlier versions

**Code** shows the style as XML. Changes appear in the preview immediately; errors are reported with line and column. **Go to selection** highlights the part selected in the preview. Whatever clicking does not cover (e.g. sorting, disambiguation, new conditions per document type) can be edited here.

**Undo** and **Redo** (Ctrl+Z) apply to all changes. **Save** (Ctrl+S) keeps the previous version under **Earlier versions** (the last 30).

### Installing in Zotero

**Install in Zotero** hands the saved style to the Zotivity plugin, which installs it with Zotero's own function. The style is then immediately available in Zotero, in the Word plugin and in Zotivity (**Settings → Zotero and export**). Installing a changed style again replaces the earlier version in Zotero. Without a current plugin, Zotivity saves the style as a .csl file; in Zotero, choose **Settings → Cite → "+"** and open the file.

## Settings

- **Language models** – provider, API key, main and helper model with recommendations, reasoning depth, prices, costs (estimate) and model info.
- **Embedding** – provider (built-in, Ollama, cloud), model catalog with download and short test, name search on Hugging Face, stored indexes, model comparison; runtime (CPU threads, concurrent passages, unloading when idle, central model catalog).
- **Index** – automatic in the background and in stages, protection for large libraries (separate process, time limit, keep awake, waiting when the embedding service is unavailable), duplicates (question, preferred library), index backup.
- **Zotero and export** – connection, write access, notes for evaluation sheets, target of citation links in literature review exports (PDF page or Zotero item), citation style for exports (from the styles installed in Zotero, with a sample citation), marker for missing page numbers, Zotero plugin.
- **Language** – language of the interface and the help; language of the AI output (answers, evaluation sheets, literature review). "Like the question" answers in the language of the question. Verbatim quotations always stay in the original language.
- **Appearance** – System, Light, Grey or Dark. The title bar of the program window follows: in the colours of the interface on Windows 11, light or dark on Windows 10.
- **Expert** – presets and all search, answer, literature review, splitting and reading values. Changed values are marked and can be reset individually. Your own presets can be shared as files.
- **Program & data** – updates, index figures, backup of all data and import, storage locations (data, settings, logs) and Quit.

On first start the program window adapts to the screen and afterwards remembers its size and position. On very wide screens the content is shown at most in 16:9 format and centred.

### Updates

New versions are published on GitHub. At start-up Zotivity asks there for the latest version and reports a new one a few seconds later; **Check for updates** asks at any time. **Update now** downloads the installer, checks its checksum (SHA-256), quits Zotivity and restarts it after installation. Settings, index, corpora and keys are kept. **Versions on GitHub** opens the page with all versions and their changes.

The request goes to github.com; GitHub sees the computer's IP address, nothing else. If you do not want this, clear the checkbox **Check for updates at start-up** during installation or switch it off here. A later update from within the program keeps this choice. The update source is fixed and cannot be changed – so nobody can slip in a foreign installer through the settings.

### Backup and moving to a new computer

Under **Program & data → Backup** Zotivity packs everything that cannot be restored from Zotero into one ZIP file "Zotivity-Sicherung-date-time.zip": index, projects, corpora, chats, literature reviews, evaluation sheets, database searches, cost history, settings, your own citation styles and your own embedding models (only their details, not the model files). API keys are never included; they stay in the operating system's credential store.

- Choose a **folder**, e.g. in switchdrive, OneDrive or on a USB stick. **Automatically** daily (after indexing runs and shortly after start-up) or weekly, or **manually only** with **Back up now**. The **two newest** are kept; earlier backup folders "Zotivity-Sicherung-…" count too and disappear one by one. Zotivity never touches other files in the folder.
- **Disk space:** before every backup Zotivity checks the space in the folder (expected size plus 10 %, at least 200 MB). If it is only enough without the older backup, that one is deleted first – the newer one stays. If it is not enough even then, the backup stops with "needs about …, … free"; an automatic backup is skipped and reported on the start page. The card shows the size of the last backup, the free space and the expected size of the next one. In a cloud folder Zotivity only checks the disk, not the cloud quota.
- **Import backup …** chooses a ZIP file (or an earlier backup folder); the list of backups also has **Import …**. Zotivity shows where and when it was made and warns: **all current data will be replaced.** First it saves a **safety copy** of the current data in the data folder ("Vor-Import-….zip"; it can undo the import and is deleted with the next backup after a week). If there is not enough space for it, Zotivity asks explicitly whether to import without a safety copy. Then it checks the backup (checksums, databases) and restarts; the files are only replaced at start-up. If something goes wrong, the current data stays. A backup from a newer version of Zotivity is rejected – update first. While indexing or another task is running, the import is locked.
- **New computer:** install Zotivity and Zotero, let Zotero sync, then import the backup. Zotivity looks for configured folders (backup folder, download folder for "Fetch yourself") under the new user folder; if they are missing, the default applies and the report after the import says so. If the new computer has fewer cores, the CPU threads are set back to "automatic". Still missing afterwards: API keys (the report names the providers), the model file of the built-in embedding model (download the same model, otherwise the index does not fit), access to Zotero and the Zotero plugin – the setup shows what is open. Zotero itself is not part of the backup: with Zotero sync, Zotivity re-syncs the library without reading the texts again. Without Zotero sync, "My Library" gets new keys on the new computer – then the index does not fit.
- For a single project there is still the project export as a `.zoty` file.

## Privacy and data

- Index, projects, chats and literature reviews are stored locally in the data folder (Settings → Program & data). It deliberately does not sit in a synchronised folder.
- With a local embedding model (built-in or Ollama), the texts do not leave the computer during indexing. With a cloud embedding, all passages are sent to the provider. The built-in runtime only accepts requests from Zotivity (random key, 127.0.0.1 only) and never accesses the network; Hugging Face is only contacted for downloads at the push of a button and for the name search.
- When asking and for the literature review, the passages found or the texts of the selection are sent to the provider of the language model. With Ollama as language model everything stays local.
- **Figures** go to the language model only if you have them described ("Describe", "Describe the figure and answer again") or turn on "Describe automatically after each indexing run": the caption, the text of the page and – for models that understand images – an image of the figure.
- **Search** works entirely without a language model.
- At start-up Zotivity asks GitHub for a new version (can be switched off during installation and under Settings → Program & data). Only the request itself goes to GitHub, no data from Zotivity. This is the only connection Zotivity makes on its own; the privacy policy (PRIVACY.md in the repository, also shown by the installer) lists them all.
- API keys are stored encrypted in the operating system's credential store.
- A **backup** (ZIP) contains full-text passages, chats, literature reviews and the cost history, but no keys. If the backup folder is in a cloud folder, this data goes to the cloud service.
- Zotivity changes Zotero only with write access and only on your instruction: notes for evaluation sheets, collections for the literature review.

### Publisher licences and training

Many texts in Zotero come from licensed journals and e-books. Whether such texts may be sent to an AI service is governed by the libraries' licence agreements with the publishers. Usually:

- AI services that do not train on the texts and do not pass them on are allowed. Some publishers require the provider to guarantee this by contract, or limit the amount (e.g. IEEE: more than 100 documents only with approval).
- Locally (Ollama, built-in embedding model) or on a server of your own university, more is usually allowed.
- What you publish may contain licensed content only as a quotation. Open access under CC BY is free.

The rules differ by university and publisher – your library's overview is authoritative (at FHNW: FHNW Library → E-media → Notes → "Use of licensed content in generative AI tools"). Zotivity sends texts only to the provider you set, and gives no legal advice.

Whether a provider may train on data from the API, according to its terms (as of December 2026):

- **Anthropic (Claude):** no.
- **OpenAI:** no, unless you explicitly opt in.
- **Google Gemini:** In the free tier (Cloud project without billing), Google may use inputs and responses to improve its products and have people read them. For users in Switzerland, the EEA and the UK, according to Google the paid-services terms always apply, i.e. no training.
- **Mistral:** yes, until you turn it off: admin.mistral.ai → Privacy → "Anonymous improvement data". Turning it off does not apply to preview and Labs models.
- **DeepSeek:** yes, according to its privacy policy (object by email to privacy@deepseek.com); the data is processed in China.
- **OpenAI-compatible servers:** the operator's terms apply.

Zotivity shows this under Settings → Language models at the provider (as a warning for Mistral and DeepSeek) and under Settings → Embedding for cloud embedding models – with them every indexed text goes to the provider. Zotivity cannot tell whether a key belongs to a free or a paid account – if in doubt, check the settings at the provider.

## Troubleshooting

### Zotero cannot be reached

Is Zotero running, and is the local interface switched on (chapter Setup)? The status bar shows the state; **Check** under Settings → Zotero and export queries it again.

### Write access: no dialog appears

Zotero's dialog is often hidden behind other windows. Click Zotero in the taskbar. If "not allowed" is still shown after granting access, refresh with **Check**; if the permission only applies to this session, this is noted next to it – next time choose "Remember my decision" in Zotero.

### Ollama is not running

Install and start Ollama from ollama.com, then click **Check again** under Settings → Embedding. If the model is missing, Zotivity offers to download it.

### The built-in runtime does not start

If Zotivity reports that the runtime or one of its files is missing, reinstall Zotivity. Virus scanners occasionally remove program files they do not know (false alarm); in that case add the Zotivity folder as trusted in the virus scanner. If loading a model fails, the cause is in the log `llama-<model>.log` (Settings → Program & data → Logs). For your own models the architecture is often not supported.

### Indexing is slow

Local models are slow on laptops; the model catalog shows the time per 100 pages. Options: choose a faster model from the *Fast* group, index in stages at night, choose fewer texts per corpus or use a cloud embedding. With Ollama a graphics card can be used as well (Settings → Embedding → Ollama → Device).

### Answers find nothing

Check whether the selected corpora have indexed texts (Index → Corpora) and whether they are already embedded with the active embedding model – after a model switch a notice above the answers shows how many texts are searchable so far, with **Embed now** and **Back to …**. Multi-query and more passages (preset "thorough") help with broad questions.

### Buttons do not respond

If a view shows a display error, choose **Reload**. If that does not help, quit and restart Zotivity. The logs (Settings → Program & data) help with troubleshooting.
