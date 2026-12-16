"""Gemeinsame Schnittstelle für alle LLM-Anbieter."""

from __future__ import annotations

import json
import re
import threading
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass, field, replace


class LLMError(RuntimeError):
    def __init__(self, message: str, kind: str = "error"):
        super().__init__(message)
        self.kind = kind  # auth, model, rate_limit, context, refusal, connection, error


@dataclass
class ChatMessage:
    role: str  # "user" | "assistant"
    content: str
    images: list[bytes] = field(default_factory=list)  # PNG-Daten (z. B. PDF-Seiten mit Grafiken)


@dataclass
class GenParams:
    max_tokens: int = 4096
    temperature: float | None = None
    effort: str = ""  # low | medium | high | xhigh | max | "" (Modellstandard)
    json_mode: bool = False
    # JSON-Schema für die Antwort (nur mit json_mode): Anbieter, die es können, halten es strikt ein; die übrigen
    # ignorieren es – wer es braucht, beschreibt es dann im Auftrag (so die Recherche, research_adapters.py)
    json_schema: dict | None = None
    # Zwischenspeicher des Anbieters (Prompt-Caching): "system" = den System-Prompt zwischenspeichern, weil er in den
    # nächsten Minuten wieder genau so kommt (Auswertungsblätter beim Schreiben der Abschnitte, ganze Texte bei
    # Folgefragen). Sonst nichts: Claude verrechnet das Schreiben mit dem 1,25-Fachen des Eingabepreises.
    cache: str = ""


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0  # in den Zwischenspeicher geschrieben (in input_tokens enthalten; nur Claude meldet es)
    requests: int = 0
    # davon fürs Denken (in output_tokens enthalten); None: der Anbieter meldet es nicht getrennt (Claude)
    thinking_tokens: int | None = None

    def add(self, other: Usage) -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.cache_read_tokens += other.cache_read_tokens
        self.cache_write_tokens += other.cache_write_tokens
        self.requests += other.requests
        if other.thinking_tokens is not None:
            self.thinking_tokens = (self.thinking_tokens or 0) + other.thinking_tokens

    def as_dict(self) -> dict:
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cache_read_tokens": self.cache_read_tokens,
            "cache_write_tokens": self.cache_write_tokens,
            "requests": self.requests,
        }


@dataclass
class StreamEvent:
    type: str  # "text" | "done"
    text: str = ""
    usage: Usage | None = None
    stop_reason: str = ""
    model: str = ""


@dataclass
class Completion:
    text: str
    usage: Usage
    stop_reason: str = ""
    model: str = ""


def truncation(stop_reason: str) -> str:
    """Hat das Modell vorzeitig aufgehört? "length": Ausgabelimit erreicht (bei Gemini zählen Denk-Token mit);
    "recitation": der Anbieter hat abgebrochen, weil die Ausgabe eine längere Passage wörtlich wiedergab (Gemini);
    "" sonst. Die Anbieter melden das unterschiedlich (Gross-/Kleinschreibung, eigene Namen)."""
    s = (stop_reason or "").lower()
    if s in ("length", "max_tokens", "model_length", "model_context_window_exceeded"):
        return "length"
    if s == "recitation":
        return "recitation"
    return ""


# Zusatz für einen zweiten Versuch, wenn der Anbieter wegen wörtlicher Wiedergabe abgebrochen hat
RECITATION_HINT = ("Wichtig: Ein erster Versuch brach ab, weil die Ausgabe eine längere Passage wörtlich wiedergab. "
                   "Wörtliche Zitate höchstens ein Satz, besser ein kurzer Teilsatz; alles Übrige in eigenen Worten.")


def retry_after_truncation(kind: str, params: GenParams, prompt: str, max_tokens_cap: int = 16000) -> tuple[GenParams, str]:
    """Parameter und Auftrag für einen zweiten Versuch: mehr Platz bzw. kürzere wörtliche Zitate. Weniger Platz als
    beim ersten Versuch gibt es nie (auch wenn die Obergrenze kleiner ist)."""
    if kind == "length":
        more = min(max_tokens_cap, max(params.max_tokens * 2, 8000))
        return replace(params, max_tokens=max(params.max_tokens, more)), prompt
    return params, f"{prompt}\n\n{RECITATION_HINT}"


_OUTPUT_LIMIT_WORDS = ("max_tokens", "max_output_tokens", "maxoutputtokens", "max_completion_tokens", "output tokens",
                       "completion tokens")


def lower_limit_from_error(message: str, current: int) -> int | None:
    """Lehnt ein Anbieter die Grösse der Ausgabe ab, ein kleinerer Wert für einen zweiten Versuch – sonst None.
    Nutzt die Zahlen der Meldung: Kontextlänge minus Eingabe (z. B. vLLM: „maximum context length is 131072 tokens
    and your request has 100000 input tokens“) oder die erlaubte Grenze („at most 16384“); sonst die Hälfte."""
    msg = (message or "").lower().replace(",", "").replace("'", "").replace("’", "")
    if not any(w in msg for w in _OUTPUT_LIMIT_WORDS) or current <= 512:
        return None
    if not any(w in msg for w in ("too large", "exceed", "at most", "maximum", "less than or equal", "context",
                                  "must be", "range", "limit")):
        return None
    ctx = re.search(r"maximum context length is (\d+)", msg)
    inp = re.search(r"(\d+) (?:input|prompt) tokens", msg)
    if ctx and inp:
        room = int(ctx.group(1)) - int(inp.group(1)) - 64
        return room if 256 <= room < current else None
    allowed = [int(n) for n in re.findall(r"\d{3,7}", msg) if 256 <= int(n) < current]
    if allowed:
        return max(allowed)
    return max(256, current // 2)


class UsageMeter:
    """Thread-sicherer Zähler für Token-Verbrauch (pro Auftrag). ``task`` nennt die Aufgabe im Protokoll der Aufrufe
    (usage_log), z. B. den Titel des Auftrags."""

    def __init__(self, task: str = ""):
        self._lock = threading.Lock()
        self.usage = Usage()
        self.task = task

    def add(self, u: Usage | None) -> None:
        if u:
            with self._lock:
                self.usage.add(u)


class ChatModel(ABC):
    provider: str = ""

    def __init__(self, model: str, meter: UsageMeter | None = None):
        self.model = model
        self.meter = meter

    @abstractmethod
    def _stream(self, system: str, messages: list[ChatMessage], params: GenParams) -> Iterator[StreamEvent]:
        ...

    def list_models(self) -> list[str]:
        return []

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.model}"

    def stream(self, system: str, messages: list[ChatMessage], params: GenParams) -> Iterator[StreamEvent]:
        chars = 0
        for ev in self._stream(system, messages, params):
            if ev.type == "text":
                chars += len(ev.text)
            elif ev.type == "done":
                if self.meter:
                    self.meter.add(ev.usage)
                self._record(ev, params, chars)
            yield ev

    def _record(self, ev: StreamEvent, params: GenParams, chars: int) -> None:
        """Den Aufruf ins Protokoll (Kosten, gelernte Denklänge) – nur Zahlen."""
        from zotivity import usage_log

        u = ev.usage or Usage()
        usage_log.record(self.provider, self.model, kind="chat", task=self.meter.task if self.meter else "",
                         effort=params.effort, max_tokens=params.max_tokens, input_tokens=u.input_tokens,
                         output_tokens=u.output_tokens, thinking_tokens=u.thinking_tokens,
                         cache_read_tokens=u.cache_read_tokens, cache_write_tokens=u.cache_write_tokens,
                         visible_chars=chars, stop=ev.stop_reason)

    def complete(self, system: str, messages: list[ChatMessage], params: GenParams) -> Completion:
        parts: list[str] = []
        usage, stop, model = Usage(), "", self.model
        for ev in self.stream(system, messages, params):
            if ev.type == "text":
                parts.append(ev.text)
            elif ev.type == "done":
                usage = ev.usage or usage
                stop = ev.stop_reason
                model = ev.model or model
        return Completion(text="".join(parts), usage=usage, stop_reason=stop, model=model)

    def complete_json(self, system: str, prompt: str, params: GenParams | None = None) -> object:
        """Antwort als JSON; ein zweiter Versuch mit Korrekturhinweis bei ungültigem JSON."""
        params = params or GenParams()
        params = replace(params, json_mode=True)
        messages = [ChatMessage("user", prompt)]
        c = self.complete(system, messages, params)
        kind = truncation(c.stop_reason)
        if kind:  # abgebrochen (unvollständiges JSON): einmal neu – mit mehr Platz bzw. kürzeren wörtlichen Zitaten
            retry, prompt = retry_after_truncation(kind, params, prompt, max(16000, params.max_tokens))
            if kind != "length" or retry.max_tokens > params.max_tokens:  # gleicher Platz brächte nichts
                params = retry
                messages = [ChatMessage("user", prompt)]
                c = self.complete(system, messages, params)
        text = c.text
        try:
            return parse_json(text)
        except ValueError:
            messages += [
                ChatMessage("assistant", text or "(leer)"),
                ChatMessage("user", "Das war kein gültiges JSON. Antworte ausschliesslich mit dem JSON-Objekt, ohne Erklärungen."),
            ]
            return parse_json(self.complete(system, messages, params).text)

    def test(self) -> dict:
        c = self.complete("", [ChatMessage("user", "Antworte nur mit: OK")], GenParams(max_tokens=2000))
        return {"ok": True, "reply": c.text.strip()[:100], "model": c.model or self.model}


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_json(text: str) -> object:
    text = (text or "").strip()
    text = _FENCE.sub("", text).strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    # erstes vollständiges JSON-Objekt/-Array heraussuchen
    for opener, closer in (("{", "}"), ("[", "]")):
        start = text.find(opener)
        end = text.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except ValueError:
                continue
    raise ValueError("Antwort enthält kein gültiges JSON")
