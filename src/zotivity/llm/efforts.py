"""Denktiefe je Server und Modell: welche Werte ein OpenAI-kompatibler Server ablehnt und welche er kennt.

Lehnt ein Server einen Wert ab (der FH-Server z. B. „medium“; erlaubt sind dort low, high, xhigh, max), schickt
Zotivity den nächstgelegenen erlaubten (medium → high, sonst tiefer) statt den Parameter ganz wegzulassen, und merkt
es sich je Server und Modell. Gespeichert wird im Index (``configure``), damit es auch nach einem Neustart gilt und die
Einstellungen nur noch die Werte anbieten, die der Server kennt. Kennt ein Server den Parameter gar nicht, lässt ihn
der Anschluss weiterhin weg (``OpenAIChat._dropped``).
"""

from __future__ import annotations

import json
import re
import threading
from collections.abc import Callable

LEVELS = ("minimal", "low", "medium", "high", "xhigh", "max")

_lock = threading.Lock()
_data: dict[str, dict] = {}  # Schlüssel → {"rejected": [...], "allowed": [...] oder None}
_save: Callable[[str], None] | None = None


def key(base_url: str | None, model: str) -> str:
    return f"{(base_url or '').rstrip('/')}|{model}"


def configure(load: Callable[[], str | None], save: Callable[[str], None]) -> None:
    """Gemerktes laden und künftig speichern (der Dienst gibt dafür den Index an)."""
    global _save
    try:
        loaded = json.loads(load() or "{}")
    except (ValueError, TypeError):
        loaded = {}
    with _lock:
        _data.clear()
        _data.update({k: v for k, v in loaded.items() if isinstance(v, dict)})
        _save = save


def reset() -> None:
    """Alles vergessen, nichts speichern (für Tests)."""
    global _save
    with _lock:
        _data.clear()
        _save = None


def info(k: str) -> dict:
    with _lock:
        d = _data.get(k) or {}
        return {"rejected": list(d.get("rejected") or []), "allowed": d.get("allowed")}


def choose(k: str, effort: str) -> str | None:
    """Wert, der tatsächlich gesendet wird: effort selbst, sonst der nächstgelegene erlaubte (zuerst höher, dann
    tiefer). None: Der Server nimmt keinen der bekannten Werte an – dann bleibt der Parameter weg."""
    with _lock:
        d = _data.get(k)
        if not d or effort not in LEVELS:
            return effort
        rejected, allowed = set(d.get("rejected") or []), d.get("allowed")

    def ok(v: str) -> bool:
        return v not in rejected and (allowed is None or v in allowed)

    if ok(effort):
        return effort
    i = LEVELS.index(effort)
    return next((v for v in (*LEVELS[i + 1:], *reversed(LEVELS[:i])) if ok(v)), None)


def named_levels(message: str) -> list[str]:
    """Werte der Denktiefe, die eine Fehlermeldung nennt („must be low, high, xhigh, max“). Wortgrenzen, damit
    „max_tokens“ nicht als „max“ und „xhigh“ nicht als „high“ zählt."""
    text = message.lower()
    return [v for v in LEVELS if re.search(rf"(?<![\w-]){v}(?![\w-])", text)]


def reject(k: str, effort: str, message: str) -> bool:
    """Der Server hat ``reasoning_effort`` abgelehnt. True, wenn es am Wert lag (die Meldung nennt ihn oder die
    erlaubten Werte) – dann ist er gemerkt, und der nächste Versuch nimmt einen anderen. False: Der Server kennt den
    Parameter wohl gar nicht."""
    named = named_levels(message)
    if not named:
        return False
    others = [v for v in named if v != effort]
    with _lock:
        d = _data.setdefault(k, {"rejected": [], "allowed": None})
        if effort not in d["rejected"]:
            d["rejected"].append(effort)
        if others:  # die Meldung zählt die erlaubten Werte auf
            d["allowed"] = others
        raw = json.dumps(_data, ensure_ascii=False)
        save = _save
    if save:
        try:
            save(raw)
        except Exception:  # noqa: BLE001 - gemerkt ist es trotzdem, bis zum nächsten Neustart
            pass
    return True
