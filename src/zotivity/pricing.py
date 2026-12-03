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

    def as_dict(self) -> dict:
        d = {"input": self.input, "output": self.output, "cache_read": self.cache_read, "currency": self.currency,
             "source": self.source}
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
    if isinstance(own, (list, tuple)) and len(own) >= 2 and all(isinstance(x, (int, float)) for x in own[:3]):
        cache = float(own[2]) if len(own) >= 3 else None
        return Price(float(own[0]), float(own[1]), cache, (getattr(llm_cfg, "price_currency", "") or "USD").upper(),
                     "eigene")
    day = day or date.today()
    for p in model_info.prices(provider, model):
        if _valid_on(p, day):
            above = p.get("above") or {}
            return Price(p["input"], p.get("output", 0.0), p.get("cache_read"), "USD", "modell-infos",
                         int(above.get("tokens") or 0), above.get("input"), above.get("output"), above.get("cache_read"))
    return None


def cost(price: Price | None, input_tokens: int, output_tokens: int, cache_read_tokens: int = 0) -> float | None:
    """Geschätzte Kosten eines Aufrufs. ``input_tokens`` enthält gelesenen Cache (so melden es alle Anbieter in
    Zotivity); ohne Cache-Preis zählt gelesener Cache zum Eingabepreis (eher zu hoch)."""
    if price is None:
        return None
    inp, out, cache = price.input, price.output, price.cache_read
    if price.above_tokens and input_tokens > price.above_tokens and price.above_input is not None:
        ratio = (cache / inp) if (cache is not None and inp) else None
        inp = price.above_input
        out = price.above_output if price.above_output is not None else out
        cache = price.above_cache_read if price.above_cache_read is not None else (inp * ratio if ratio is not None else None)
    cached = max(0, min(int(cache_read_tokens or 0), int(input_tokens or 0)))
    regular = max(0, int(input_tokens or 0) - cached)
    total = regular * inp + cached * (cache if cache is not None else inp) + int(output_tokens or 0) * out
    return total / 1e6


def is_local(provider: str) -> bool:
    return provider in LOCAL_PROVIDERS
