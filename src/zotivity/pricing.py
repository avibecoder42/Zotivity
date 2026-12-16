"""Preise und Kosten der Sprachmodelle – immer eine Schätzung; massgebend ist die Abrechnung beim Anbieter.

Quellen in dieser Reihenfolge: selbst eingetragen unter Einstellungen › Sprachmodelle (``llm.prices``: Eingabe,
Ausgabe und wahlweise gelesener Cache je 1 Mio. Token, in ``llm.price_currency``), dann die Modell-Infos
(``model_info``, USD). Lokale Modelle (eingebaut, Ollama) kosten nichts; selbst betriebene Server haben keinen Preis,
solange keiner eingetragen ist.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from zotivity import model_info

LOCAL_PROVIDERS = ("builtin", "ollama")
# Schreiben in den Zwischenspeicher (5 Minuten) im Verhältnis zum Eingabepreis, wo die Modell-Infos keinen eigenen Preis
# nennen. Nur Anthropic verrechnet das Schreiben zusätzlich; OpenAI und Gemini melden und verrechnen es nicht.
CACHE_WRITE_FACTOR = {"anthropic": 1.25}


@dataclass(frozen=True)
class Price:
    input: float
    output: float
    cache_read: float | None
    currency: str
    source: str  # "eigene" | "modell-infos"
    above_tokens: int = 0
    above_input: float | None = None
    above_output: float | None = None
    above_cache_read: float | None = None
    cache_write: float | None = None  # None: Schreiben in den Cache kostet wie Eingabe
    above_cache_write: float | None = None

    def as_dict(self) -> dict:
        d = {"input": self.input, "output": self.output, "cache_read": self.cache_read, "currency": self.currency,
             "source": self.source}
        if self.cache_write is not None:
            d["cache_write"] = self.cache_write
        if self.above_tokens:
            d["above"] = {"tokens": self.above_tokens, "input": self.above_input, "output": self.above_output}
        return d


def _valid_on(p: dict, day: date) -> bool:
    iso = day.isoformat()
    return (not p.get("from") or p["from"] <= iso) and (not p.get("until") or iso <= p["until"])


def price_for(llm_cfg, provider: str, model: str, day: date | None = None) -> Price | None:
    """Preis eines Modells am Tag ``day`` (Standard heute) oder None, wenn keiner bekannt ist."""
    if not model:
        return None
    own = (getattr(llm_cfg, "prices", None) or {}).get(model) if llm_cfg is not None else None
    factor = CACHE_WRITE_FACTOR.get(provider)

    def write(explicit, base):
        if explicit is not None:
            return explicit
        return base * factor if factor is not None and base is not None else None

    if isinstance(own, (list, tuple)) and len(own) >= 2 and all(isinstance(x, (int, float)) for x in own[:3]):
        cache = float(own[2]) if len(own) >= 3 else None
        return Price(float(own[0]), float(own[1]), cache, (getattr(llm_cfg, "price_currency", "") or "USD").upper(),
                     "eigene", cache_write=write(None, float(own[0])))
    day = day or date.today()
    for p in model_info.prices(provider, model):
        if _valid_on(p, day):
            above = p.get("above") or {}
            return Price(p["input"], p.get("output", 0.0), p.get("cache_read"), "USD", "modell-infos",
                         int(above.get("tokens") or 0), above.get("input"), above.get("output"), above.get("cache_read"),
                         write(p.get("cache_write"), p["input"]), write(above.get("cache_write"), above.get("input")))
    return None


def cost(price: Price | None, input_tokens: int, output_tokens: int, cache_read_tokens: int = 0,
         cache_write_tokens: int = 0) -> float | None:
    """Geschätzte Kosten eines Aufrufs. ``input_tokens`` enthält gelesenen und geschriebenen Cache (so melden es alle
    Anbieter in Zotivity); ohne Cache-Preis zählt gelesener Cache zum Eingabepreis (eher zu hoch), geschriebener wie
    Eingabe, wenn der Anbieter das Schreiben nicht zusätzlich verrechnet."""
    if price is None:
        return None
    inp, out, cache, write = price.input, price.output, price.cache_read, price.cache_write
    if price.above_tokens and input_tokens > price.above_tokens and price.above_input is not None:
        ratio = (cache / inp) if (cache is not None and inp) else None
        write_ratio = (write / inp) if (write is not None and inp) else None
        inp = price.above_input
        out = price.above_output if price.above_output is not None else out
        cache = price.above_cache_read if price.above_cache_read is not None else (inp * ratio if ratio is not None else None)
        write = (price.above_cache_write if price.above_cache_write is not None
                 else (inp * write_ratio if write_ratio is not None else None))
    total_in = int(input_tokens or 0)
    cached = max(0, min(int(cache_read_tokens or 0), total_in))
    written = max(0, min(int(cache_write_tokens or 0), total_in - cached))
    regular = total_in - cached - written
    total = (regular * inp + cached * (cache if cache is not None else inp) + written * (write if write is not None else inp)
             + int(output_tokens or 0) * out)
    return total / 1e6


def is_local(provider: str) -> bool:
    return provider in LOCAL_PROVIDERS
