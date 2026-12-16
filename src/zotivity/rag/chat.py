"""Fragen an die Bibliothek: Mehrfachsuche, Recherche-Runden, Antwort mit Belegen."""

from __future__ import annotations

import dataclasses
import logging
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

from zotivity import model_info
from zotivity.engine import Engine
from zotivity.catalog import PROVIDERS
from zotivity.index.store import SearchFilter
from zotivity.keystore import get_store
from zotivity.llm import ChatMessage, GenParams, LLMError, UsageMeter, helper_model, main_model, truncation
from zotivity.rag import figref, prompts, stages, wholetext
from zotivity.rag.cards import QUESTION_TYPES, build_cards
from zotivity.rag.plan import WHOLE_TOLERANCE, Plan, make_plan, retrieval_cfg
from zotivity.rag.sources import author_year, build_sources, format_sources
from zotivity.retrieval import Searcher
from zotivity.retrieval.rerank import CrossEncoderReranker, LLMReranker
from zotivity.settings import RetrievalSettings

log = logging.getLogger(__name__)

HISTORY_MESSAGES = 6
CARDS_BUDGET = 30000  # Karten: rund 100 Texte à 300 Tokens
PASSAGES_MIN = 1500  # Überblick: so viele Tokens Textstellen mindestens neben den Karten (sonst ein Drittel)
STAGES_NOT_POSSIBLE = "Lesen in Etappen ist hier nicht möglich; die Antwort stützt sich auf Textstellen."
NO_NOTES = "In keiner Etappe stand etwas zur Frage. Versuche es mit anderen Worten oder mit Textstellen."
# Am Ausgabelimit und (fast) kein sichtbarer Text: Das Denken hat das Limit aufgebraucht (zählt bei allen Anbietern mit)
THINKING_ONLY_CHARS = 200
THINKING_USED_LIMIT = ("Das Sprachmodell hat das ganze Ausgabelimit zum Denken gebraucht und kaum Antwort geschrieben. "
                       "Unter Einstellungen › Experten «Max. Output-Token» auf «Automatisch» stellen oder erhöhen, oder "
                       "die Denktiefe senken.")
WHOLE_NOT_POSSIBLE = "Ganze Texte sind hier nicht möglich; die Antwort stützt sich auf Textstellen."


@dataclass
class AskOptions:
    filters: dict = field(default_factory=dict)
    # Überschreibungen einzelner Experteneinstellungen für diese Frage
    retrieval: dict = field(default_factory=dict)
    provider: str | None = None
    model: str | None = None
    search_only: bool = False
    project_id: int | None = None
    # Umfang: "auto" (ganze Texte, wenn sie passen), "passages" (Textstellen), "whole" (ganze Texte)
    scope: str = "passages"
    # Frageart: "auto" (das Hilfsmodell ordnet ein), "detail", "overview" (Karten je Text), "evidence"
    qtype: str = "auto"


def _retrieval_cfg(engine: Engine, overrides: dict) -> RetrievalSettings:
    return retrieval_cfg(engine.settings, overrides)


def _history_messages(history: list[dict]) -> list[ChatMessage]:
    """Verlauf für das Modell; Antworten aus ganzen Texten in der Fassung des Modells (Belege [1, S. 64])."""
    messages: list[ChatMessage] = []
    for m in history[-HISTORY_MESSAGES:]:
        content = (m.get("meta") or {}).get("raw") or m["content"]
        if content:
            messages.append(ChatMessage(m["role"], content))
    if messages and messages[0].role != "user":
        messages = messages[1:]
    return messages


def missing_key_message(provider: str) -> str | None:
    """Verständliche Meldung, wenn für den eingestellten Anbieter kein Schlüssel vorhanden ist."""
    info = PROVIDERS.get(provider)
    if info is None or not info.needs_key or get_store().get(provider):
        return None
    others = [p.label for p in PROVIDERS.values() if p.needs_key and p.chat and get_store().get(p.id)]
    hint = (f" Gespeichert ist ein Schlüssel für {', '.join(others)} – unter Einstellungen → Sprachmodelle "
            f"diesen Anbieter wählen." if others else " Unter Einstellungen → Sprachmodelle einen Schlüssel eintragen.")
    return f"Für Antworten ist {info.label} eingestellt, aber dafür ist kein API-Schlüssel gespeichert.{hint}"


def generate_queries(model, question: str, history: list[dict], n: int, effort: str) -> tuple[list[str], str]:
    """Suchanfragen und Frageart (detail, overview, evidence; "" wenn nicht erkannt) vom Hilfsmodell."""
    hist = ""
    if history:
        lines = [f"{m['role']}: {m['content'][:500]}" for m in history[-4:]]
        hist = "Bisheriger Gesprächsverlauf:\n" + "\n".join(lines) + "\n\n"
    data = model.complete_json(
        prompts.QUERY_SYSTEM,
        prompts.QUERY_PROMPT.format(history=hist, question=question, n=n),
        GenParams(max_tokens=3000, effort=effort),
    )
    queries = [q.strip() for q in (data or {}).get("queries", []) if isinstance(q, str) and q.strip()]
    qtype = str((data or {}).get("type") or "").strip().lower()
    return queries[:n], (qtype if qtype in QUESTION_TYPES else "")


class ChatService:
    def __init__(self, engine: Engine):
        self.engine = engine
        self.searcher = Searcher(engine)

    def _reranker(self, cfg: RetrievalSettings, meter: UsageMeter):
        if cfg.rerank == "llm":
            llm_cfg = self.engine.settings.llm
            return LLMReranker(helper_model(llm_cfg, meter), effort=llm_cfg.helper_effort)
        if cfg.rerank == "cross_encoder":
            return CrossEncoderReranker(cfg.rerank_model)
        return None

    def _focus_sources(self, focus: figref.Focus, queries: list[str], f: SearchFilter, cfg: RetrievalSettings,
                       hits: list, reranker, question: str) -> list:
        """Textstellen, wenn die Frage einen Text nennt oder nach einer Abbildung fragt: gefragte Abbildungen zuerst,
        dann Textstellen aus dem genannten Text (eigene Suche nur dort, bis gut die Hälfte des Budgets), dann die
        übrigen Treffer."""
        store = self.engine.store
        budget = cfg.context_token_budget
        first = figref.figure_sources(store, focus.figures, set())
        rest = hits
        if focus.named:
            named = set(focus.named)
            only = dataclasses.replace(f, item_keys=[f"{lib}:{key}" for lib, key in focus.named])
            cfg_named = cfg.model_copy(update={"top_k": max(cfg.top_k, 30), "max_chunks_per_doc": 50,
                                               "mmr_lambda": 1.0, "neighbor_chunks": max(cfg.neighbor_chunks, 1)})
            try:
                named_hits = self.searcher.search(queries, only, cfg_named, reranker=reranker, rerank_query=question)
            except Exception as e:  # noqa: BLE001 - dann wie bisher
                log.warning("Suche im genannten Text fehlgeschlagen: %s", e)
                named_hits = []
            first += build_sources(store, named_hits, cfg_named.neighbor_chunks, int(budget * figref.NAMED_SHARE))
            rest = [h for h in hits if (h.chunk["lib"], h.chunk["item_key"]) not in named]
        return figref.combine(first, build_sources(store, rest, cfg.neighbor_chunks, budget), budget)

    def ask(self, question: str, chat_id: int | None = None, options: AskOptions | None = None) -> Iterator[dict]:
        """Erzeugt Ereignisse für die Oberfläche (Server-Sent Events)."""
        options = options or AskOptions()
        settings = self.engine.settings
        llm_cfg = settings.llm.model_copy()
        if options.provider and options.model:
            llm_cfg.provider, llm_cfg.model = options.provider, options.model
        meter = UsageMeter(task="Fragen")
        store = self.engine.store
        f = self.engine.make_filter(options.filters)
        plan = make_plan(self.engine, f, options.scope, options.retrieval, llm_cfg.provider, options.search_only)
        cfg = plan.cfg

        if chat_id is None:
            chat_id = store.create_chat(question[:200], project_id=options.project_id)
            yield {"type": "chat", "chat_id": chat_id}
        history = [m for m in store.chat_messages(chat_id) if m["role"] in ("user", "assistant")]
        store.add_chat_message(chat_id, "user", question, meta={"filters": options.filters, "scope": plan.requested})
        yield {"type": "plan", "plan": plan.as_dict()}

        # Fehlt der Schlüssel für das eingestellte Modell, früh und verständlich melden (Suche läuft trotzdem)
        setup_problem = None
        if not options.search_only:
            setup_problem = missing_key_message(llm_cfg.provider)

        if plan.requested == "whole" and plan.mode != "whole" and plan.reason in ("too_large", "off", "empty"):
            yield {"type": "warning", "text": WHOLE_NOT_POSSIBLE}
        if plan.requested == "stages" and plan.mode == "passages" and plan.stages_reason not in ("", "search_only"):
            yield {"type": "warning", "text": STAGES_NOT_POSSIBLE}
        # Genannter Text, gefragte Abbildung („Beschreibe Abbildung 1 in …“)
        try:
            focus = figref.focus(store, question, history, [(d.lib, d.item_key) for d in plan.docs])
        except Exception as e:  # noqa: BLE001 - dann ohne
            log.warning("Abbildungen/genannter Text nicht bestimmt: %s", e)
            focus = figref.Focus()
        figures_open = focus.open_figures(store) if settings.figures.enabled else []
        extra = {"figures_open": figures_open} if figures_open else {}
        if plan.without_text:  # ausgewählte Einträge ohne gelesenen Text: von ihnen nur Titel und Abstract
            extra["without_text"] = {"n": len(plan.without_text), "of": plan.selected}
            yield {"type": "without_text", **extra["without_text"]}
        if plan.mode == "whole":
            done = yield from self._ask_whole(question, chat_id, history, plan, llm_cfg, meter, setup_problem, extra)
            if done:
                return
        if plan.mode == "stages":
            done = yield from self._ask_stages(question, chat_id, history, plan, llm_cfg, meter, setup_problem, extra)
            if done:
                return

        # 1. Suchanfragen (das Hilfsmodell ordnet dabei die Frage ein)
        queries = [question]
        qtype = options.qtype if options.qtype in QUESTION_TYPES else ""
        detected = ""
        helper = None
        try:
            helper_ok = missing_key_message(llm_cfg.helper_provider or llm_cfg.provider) is None
            if not options.search_only and helper_ok and (cfg.multi_query or history or cfg.research_rounds):
                helper = helper_model(llm_cfg, meter)
            if helper is not None and (cfg.multi_query or history):
                yield {"type": "status", "text": "Formuliere Suchanfragen …"}
                generated, detected = generate_queries(helper, question, history,
                                                       cfg.n_queries if cfg.multi_query else 1, llm_cfg.helper_effort)
                queries = ([question] if not history else []) + generated or [question]
                yield {"type": "queries", "queries": queries}
        except LLMError as e:
            yield {"type": "warning", "text": f"Mehrfachsuche nicht möglich ({e}); suche nur mit der Frage."}

        if not qtype:
            qtype = detected or "detail"
        if not options.search_only:
            yield {"type": "qtype", "qtype": qtype, "detected": detected, "chosen": options.qtype or "auto"}
        cards_mode = qtype == "overview" and plan.n_docs > 3 and not options.search_only

        n_cards = 0
        if cards_mode:  # Überblick: von jedem Text eine Karte, dazu die passendsten Textstellen aus den Volltexten
            yield {"type": "status", "text": "Lege eine Karte je Text an …"}
            cap = max(plan.limit, 4000)
            passage_budget = min(cfg.context_token_budget, max(PASSAGES_MIN, min(CARDS_BUDGET, cap) // 3))
            card_budget = min(max(cfg.context_token_budget, CARDS_BUDGET), cap - passage_budget)
            sources = build_cards(self.engine, plan.docs, card_budget)
            n_cards = len(sources)
            yield {"type": "status", "text": "Durchsuche die Volltexte …"}
            try:
                hits = self.searcher.search(queries, f, cfg, reranker=self._reranker(cfg, meter), rerank_query=question)
                passages = [p for p in build_sources(store, hits, cfg.neighbor_chunks, passage_budget)
                            if p.kind != "abstract"]  # Abstracts stehen schon auf den Karten
            except Exception as e:  # noqa: BLE001 - dann wenigstens die Karten
                yield {"type": "warning", "text": f"Keine Textstellen gefunden ({e}); die Antwort stützt sich auf die Karten."}
                passages = []
            for i, p in enumerate(passages):
                p.n = n_cards + i + 1
                if p.relevance:
                    p.relevance["of"] = len(passages)
            sources = sources + passages
        else:
            # 2. Suche (+ Recherche-Runden)
            yield {"type": "status", "text": "Durchsuche die Bibliothek …"}
            reranker = self._reranker(cfg, meter) if not options.search_only else None
            try:
                hits = self.searcher.search(queries, f, cfg, reranker=reranker, rerank_query=question)
            except Exception as e:  # noqa: BLE001
                yield {"type": "error", "message": f"Suche fehlgeschlagen: {e}"}
                return

            for round_no in range(cfg.research_rounds if helper else 0):
                yield {"type": "status", "text": f"Recherche-Runde {round_no + 1}: prüfe Lücken …"}
                found = "\n".join(
                    f"- {h.item.get('creator_summary', '')} {h.item.get('year') or ''}: {h.chunk['text'][:220]}"
                    for h in hits[:20]
                )
                try:
                    data = helper.complete_json(
                        prompts.QUERY_SYSTEM,
                        prompts.RESEARCH_PROMPT.format(question=question, queries="; ".join(queries), found=found,
                                                       n=max(2, cfg.n_queries // 2)),
                        GenParams(max_tokens=3000, effort=llm_cfg.helper_effort),
                    )
                except LLMError as e:
                    yield {"type": "warning", "text": f"Recherche-Runde abgebrochen: {e}"}
                    break
                new = [q for q in (data or {}).get("queries", []) if isinstance(q, str) and q.strip()]
                if (data or {}).get("sufficient") or not new:
                    break
                queries += new
                yield {"type": "queries", "queries": queries, "missing": (data or {}).get("missing", "")}
                hits = self.searcher.search(queries, f, cfg, reranker=reranker, rerank_query=question)

            if focus.named or focus.figures:
                if focus.named:
                    yield {"type": "status", "text": "Durchsuche den genannten Text …"}
                sources = self._focus_sources(focus, queries, f, cfg, hits, reranker, question)
            else:
                sources = build_sources(store, hits, cfg.neighbor_chunks, cfg.context_token_budget)
        source_dicts = [s.as_dict() for s in sources]
        yield {"type": "sources", "sources": source_dicts}
        basis = {"mode": "passages", "passages": len(sources), "docs": len({(s.lib, s.item_key) for s in sources}),
                 "scope_docs": plan.n_docs, "qtype": qtype}
        if cards_mode:
            passages_only = sources[n_cards:]
            basis = {"mode": "cards", "cards": n_cards, "passages": len(passages_only),
                     "passage_docs": len({(s.lib, s.item_key) for s in passages_only}), "scope_docs": plan.n_docs,
                     "qtype": qtype}
        elif focus.named:  # „zuerst im genannten Text: Ornelas et al. 2025“
            heads = store.items(focus.named)
            basis["named"] = [author_year(heads[k]) for k in focus.named if k in heads]

        if options.search_only:
            msg_id = store.add_chat_message(chat_id, "assistant", "", sources=source_dicts,
                                            meta={"search_only": True, "queries": queries, "basis": basis, **extra})
            yield {"type": "done", "chat_id": chat_id, "message_id": msg_id, "usage": meter.usage.as_dict(),
                   "basis": basis, **extra}
            return
        if not sources:
            text = ("Zu dieser Frage habe ich in den indexierten Texten nichts gefunden. "
                    "Prüfe den gewählten Wissenskorpus und ob seine Texte indexiert sind.")
            store.add_chat_message(chat_id, "assistant", text, sources=[], meta={"queries": queries, **extra})
            yield {"type": "delta", "text": text}
            yield {"type": "done", "chat_id": chat_id, "usage": meter.usage.as_dict()}
            return
        if setup_problem:
            store.add_chat_message(chat_id, "assistant", "", sources=source_dicts,
                                   meta={"queries": queries, "error": setup_problem})
            yield {"type": "error", "message": setup_problem, "kind": "setup"}
            return

        # 3. Antwort
        yield {"type": "status", "text": f"Schreibe Antwort mit {llm_cfg.model} …"}
        system = (prompts.CARDS_SYSTEM if cards_mode else prompts.ANSWER_SYSTEM).format(
            language=prompts.language_rule(settings.output_language))
        messages = _history_messages(history)
        if cards_mode:
            context = f"Karten der Texte im Suchbereich ({n_cards} von {plan.n_docs}):\n\n{format_sources(sources[:n_cards])}"
            if len(sources) > n_cards:
                context += f"\n\n---\n\nPassende Textstellen aus den Volltexten:\n\n{format_sources(sources[n_cards:])}"
        else:
            context = f"Textstellen aus der Bibliothek:\n\n{format_sources(sources)}"
        messages.append(ChatMessage("user", f"{context}\n\n---\n\nFrage: {question}"))
        params = GenParams(max_tokens=model_info.output_limit(llm_cfg, llm_cfg.provider, llm_cfg.model),
                           temperature=llm_cfg.temperature, effort=llm_cfg.effort)
        parts: list[str] = []
        served = [llm_cfg.model]
        try:
            yield from self._stream_answer(main_model(llm_cfg, meter), system, messages, params, parts, served)
        except LLMError as e:
            if parts:
                store.add_chat_message(chat_id, "assistant", "".join(parts), sources=source_dicts,
                                       meta={"queries": queries, "error": str(e)})
            yield {"type": "error", "message": str(e), "kind": e.kind}
            return
        answer = "".join(parts)
        msg_id = store.add_chat_message(
            chat_id, "assistant", answer, sources=source_dicts,
            meta={"queries": queries, "model": served[0], "usage": meter.usage.as_dict(), "basis": basis, **extra},
        )
        yield {"type": "done", "chat_id": chat_id, "message_id": msg_id, "model": served[0],
               "usage": meter.usage.as_dict(), "basis": basis, **extra}

    def _stream_answer(self, model, system: str, messages: list[ChatMessage], params: GenParams, parts: list[str],
                       served: list[str]) -> Iterator[dict]:
        """Antwort des Hauptmodells streamen (Text in parts, Modellname in served[0])."""
        for ev in model.stream(system, messages, params):
            if ev.type == "text":
                parts.append(ev.text)
                yield {"type": "delta", "text": ev.text}
            elif ev.type == "done":
                served[0] = ev.model or served[0]
                cut = truncation(ev.stop_reason)  # Gemini meldet „MAX_TOKENS“ bzw. „RECITATION“
                if cut == "length" and len("".join(parts).strip()) < THINKING_ONLY_CHARS:
                    yield {"type": "warning", "text": THINKING_USED_LIMIT}
                elif cut == "length":
                    yield {"type": "warning", "text": "Antwort wurde wegen der Längenbegrenzung abgeschnitten."}
                elif cut == "recitation":
                    yield {"type": "warning", "text": "Die Antwort brach ab, weil sie eine längere Passage wörtlich "
                           "wiedergab (Sperre des Anbieters). Nochmals fragen, z. B. mit der Bitte um kürzere Zitate."}

    def _ask_whole(self, question: str, chat_id: int, history: list[dict], plan: Plan, llm_cfg, meter: UsageMeter,
                   setup_problem: str | None, extra: dict | None = None):
        """Antwort aus ganzen Texten. Rückgabe False: die Texte sind doch zu lang – weiter mit Textstellen."""
        store = self.engine.store
        yield {"type": "status", "text": "Lese die ganzen Texte …"}
        texts = wholetext.load_texts(self.engine, [(d.lib, d.item_key) for d in plan.docs])
        tokens = sum(w.tokens for w in texts)
        if not texts or tokens > plan.limit * WHOLE_TOLERANCE:
            yield {"type": "warning", "text": WHOLE_NOT_POSSIBLE}
            plan.mode = "passages"
            return False
        basis = {"mode": "whole", "texts": [w.as_dict() for w in texts], "tokens": tokens, "scope_docs": plan.n_docs}
        if setup_problem:
            store.add_chat_message(chat_id, "assistant", "", sources=[],
                                   meta={"mode": "whole", "basis": basis, "error": setup_problem})
            yield {"type": "error", "message": setup_problem, "kind": "setup"}
            return True
        system = prompts.WHOLE_SYSTEM.format(language=prompts.language_rule(self.engine.settings.output_language),
                                             texts=wholetext.format_texts(texts))
        yield from self._answer_from_texts(question, chat_id, history, system, texts, basis,
                                           {"mode": "whole", **(extra or {})}, llm_cfg, meter)
        return True

    def _answer_from_texts(self, question: str, chat_id: int, history: list[dict], system: str, texts: list,
                           basis: dict, meta: dict, llm_cfg, meter: UsageMeter) -> Iterator[dict]:
        """Antwort mit Belegen [1, S. 64] auf ganze Texte (bzw. Notizen dazu) → Quellen je Text und Seite."""
        store = self.engine.store
        yield {"type": "status", "text": f"Schreibe Antwort mit {llm_cfg.model} …"}
        messages = _history_messages(history)
        messages.append(ChatMessage("user", question))
        # Die Texte stehen im System-Prompt: zwischenspeichern, Folgefragen im selben Chat lesen sie günstig
        params = GenParams(max_tokens=model_info.output_limit(llm_cfg, llm_cfg.provider, llm_cfg.model),
                           temperature=llm_cfg.temperature, effort=llm_cfg.effort, cache="system")
        parts: list[str] = []
        served = [llm_cfg.model]
        try:
            yield from self._stream_answer(main_model(llm_cfg, meter), system, messages, params, parts, served)
        except LLMError as e:
            if parts:
                raw = "".join(parts)
                text, sources = wholetext.resolve_citations(raw, texts, store)
                store.add_chat_message(chat_id, "assistant", text, sources=wholetext.source_dicts(sources),
                                       meta={**meta, "raw": raw, "basis": basis, "error": str(e)})
            yield {"type": "error", "message": str(e), "kind": e.kind}
            return
        raw = "".join(parts)
        text, sources = wholetext.resolve_citations(raw, texts, store)
        dicts = wholetext.source_dicts(sources)
        yield {"type": "sources", "sources": dicts}
        yield {"type": "rewrite", "text": text}
        msg_id = store.add_chat_message(
            chat_id, "assistant", text, sources=dicts,
            meta={**meta, "raw": raw, "model": served[0], "usage": meter.usage.as_dict(), "basis": basis})
        yield {"type": "done", "chat_id": chat_id, "message_id": msg_id, "model": served[0],
               "usage": meter.usage.as_dict(), "basis": basis, "stages": meta.get("stages"),
               **{k: meta[k] for k in ("figures_open", "without_text") if meta.get(k)}}

    def _ask_stages(self, question: str, chat_id: int, history: list[dict], plan: Plan, llm_cfg, meter: UsageMeter,
                    setup_problem: str | None, extra: dict | None = None):
        """Lesen in Etappen: Notizen je Etappe (parallel), dann die Antwort aus den Notizen. Rückgabe False: weiter
        mit Textstellen."""
        store = self.engine.store
        settings = self.engine.settings
        yield {"type": "status", "text": "Lese die ganzen Texte …"}
        texts = wholetext.load_texts(self.engine, [(d.lib, d.item_key) for d in plan.docs])
        parts = stages.split_stages(texts, plan.stage_tokens) if texts else []
        if not parts or len(parts) > stages.MAX_STAGES:
            yield {"type": "warning", "text": STAGES_NOT_POSSIBLE}
            plan.mode = "passages"
            return False
        helper = plan.stage_model == "helper"
        problem = setup_problem or (missing_key_message(llm_cfg.helper_provider or llm_cfg.provider) if helper else None)
        basis = {"mode": "stages", "texts": [w.as_dict() for w in texts], "tokens": sum(w.tokens for w in texts),
                 "stages": len(parts), "with_notes": 0, "scope_docs": plan.n_docs}
        if problem:
            store.add_chat_message(chat_id, "assistant", "", sources=[],
                                   meta={"mode": "stages", "basis": basis, "error": problem})
            yield {"type": "error", "message": problem, "kind": "setup"}
            return True
        reader = helper_model(llm_cfg, meter) if helper else main_model(llm_cfg, meter)
        effort = llm_cfg.helper_effort if helper else llm_cfg.effort
        language = prompts.language_rule(settings.output_language)
        by_n = {w.n: w for w in texts}

        def read(s: stages.Stage) -> str:
            w = by_n[s.text_n]
            system = prompts.STAGE_SYSTEM.format(i=s.index, n=s.total, t=w.n, citation=w.citation, title=w.title,
                                                 pages=f" ({s.pages})" if s.pages else "", language=language,
                                                 text=s.text)
            return reader.complete(system, [ChatMessage("user", f"Frage: {question}")],
                                   GenParams(max_tokens=4000, effort=effort, cache="system")).text

        notes: dict[int, str] = {}
        failed: list[str] = []
        yield {"type": "status", "text": f"Lese {len(parts)} Etappen …"}
        ex = ThreadPoolExecutor(max_workers=settings.review.parallel_requests)
        futures = {ex.submit(read, s): s for s in parts}
        try:
            for done_n, fut in enumerate(as_completed(futures), start=1):
                s = futures[fut]
                try:
                    notes[s.index] = fut.result()
                except LLMError as e:
                    failed.append(str(e))
                    yield {"type": "warning", "text": f"Etappe {s.index} nicht gelesen: {e}"}
                yield {"type": "status", "text": f"Etappen gelesen: {done_n} von {len(parts)} …"}
        finally:
            for fut in futures:
                fut.cancel()
            ex.shutdown(wait=False)
        stage_meta = [{"index": s.index, "text": s.text_n, "pages": s.pages, "headings": s.headings[:3],
                       "notes": notes.get(s.index, "")} for s in parts]
        basis["with_notes"] = sum(1 for s in parts if stages.has_notes(notes.get(s.index, "")))
        if len(failed) == len(parts):
            store.add_chat_message(chat_id, "assistant", "", sources=[],
                                   meta={"mode": "stages", "basis": basis, "error": failed[0]})
            yield {"type": "error", "message": failed[0]}
            return True
        notes_text = stages.format_notes(texts, parts, notes)
        if not notes_text:
            msg_id = store.add_chat_message(chat_id, "assistant", NO_NOTES, sources=[],
                                            meta={"mode": "stages", "basis": basis, "stages": stage_meta, **(extra or {})})
            yield {"type": "delta", "text": NO_NOTES}
            yield {"type": "done", "chat_id": chat_id, "message_id": msg_id, "usage": meter.usage.as_dict(),
                   "basis": basis, "stages": stage_meta, **(extra or {})}
            return True
        system = prompts.STAGES_ANSWER_SYSTEM.format(
            texts="; ".join(f"[{w.n}] {w.citation}: {w.title}" for w in texts), language=language, notes=notes_text)
        yield from self._answer_from_texts(question, chat_id, history, system, texts, basis,
                                           {"mode": "stages", "stages": stage_meta, **(extra or {})}, llm_cfg, meter)
        return True
