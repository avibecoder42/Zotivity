"""Modell-Infos: Preise, Grenzen, Abschaltdaten und Empfehlungen je Sprachmodell.

Die Datei ``data/model-info.json`` liegt im Repo und wird mit Zotivity ausgeliefert. Ein wöchentlicher Lauf auf GitHub
(``.github/workflows/model-info.yml``) füllt Preise und Grenzen aus der Preisliste von LiteLLM nach; die Empfehlungen
pflegt die Person von Hand. Zotivity holt die neueste Fassung höchstens einmal am Tag von einer festen Adresse im
Zotivity-Repo (abschaltbar unter Einstellungen; für Tests und Demos ``ZOTIVITY_MODEL_INFO_URL``) und nimmt sie nur,
wenn sie sich als Modell-Info-Datei prüfen lässt. Die Werte sind Hinweise: Lehnt ein Anbieter ab, gilt seine Antwort.

Dazu kommen die Grenzen, die die Anbieter selbst nennen (Modell-Listen von Claude und Gemini, ``remember_limits``):
Sie gehen den Werten aus der Datei vor.
"""

from __future__ import annotations

import json
import logging
import os
import threading
import time
from datetime import date
from pathlib import Path

from zotivity import paths

log = logging.getLogger(__name__)

BUNDLED = Path(__file__).resolve().parent / "data" / "model-info.json"
URL = "https://raw.githubusercontent.com/avibecoder42/Zotivity/main/src/zotivity/data/model-info.json"
REFRESH_SECONDS = 24 * 3600
MAX_BYTES = 5 * 1024 * 1024

# «Max. Output-Token» auf «Automatisch» (0): höchstens die Grenze des Modells, nie mehr als AUTO_CAP (Bremse gegen
# Modelle, die sich verrennen); ist die Grenze unbekannt, AUTO_UNKNOWN wie früher der feste Standard
AUTO_CAP = 64000
AUTO_UNKNOWN = 16000

ROLES = ("main", "helper")
EFFORTS = ("", "low", "medium", "high", "xhigh", "max")

_lock = threading.RLock()
_data: dict | None = None
_origin = "eingebaut"
_fetched_at: float | None = None
_limits: dict[str, int] | None = None


def source_url() -> str:
    return os.environ.get("ZOTIVITY_MODEL_INFO_URL", "").strip() or URL


def _cache_file() -> Path:
    return paths.data_dir() / "model-info.json"


def _limits_file() -> Path:
    return paths.data_dir() / "model-limits.json"


# ------------------------------------------------------------------------------------------------ Prüfen
def _number(x, name: str, minimum: float = 0.0) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)) or x < minimum or x > 1e7:
        raise ValueError(f"ungültige Zahl bei {name}")
    return float(x)


def _date(x, name: str) -> str:
    try:
        date.fromisoformat(str(x))
    except ValueError as e:
        raise ValueError(f"ungültiges Datum bei {name}") from e
    return str(x)


def _text(x, name: str, limit: int = 600) -> str:
    if not isinstance(x, str) or len(x) > limit:
        raise ValueError(f"ungültiger Text bei {name}")
    return x


def _price(p: dict, name: str) -> dict:
    if not isinstance(p, dict):
        raise ValueError(f"ungültiger Preis bei {name}")
    out = {}
    for k in ("input", "output", "cache_read", "cache_write"):
        if k in p and p[k] is not None:
            out[k] = _number(p[k], f"{name}.{k}")
    if "input" not in out:
        raise ValueError(f"Preis ohne Eingabe bei {name}")
    for k in ("from", "until"):
        if p.get(k):
            out[k] = _date(p[k], f"{name}.{k}")
    if p.get("above"):
        a = p["above"]
        if not isinstance(a, dict):
            raise ValueError(f"ungültige Stufe bei {name}")
        out["above"] = {"tokens": int(_number(a.get("tokens"), f"{name}.above.tokens", 1))}
        for k in ("input", "output", "cache_read", "cache_write"):
            if a.get(k) is not None:
                out["above"][k] = _number(a[k], f"{name}.above.{k}")
    return out


def validate(data: object) -> dict:
    """Eine Modell-Info-Datei streng prüfen: nur bekannte Felder, Zahlen und kurze Texte. Wirft ValueError."""
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise ValueError("keine Modell-Info-Datei (schema 1)")
    out = {"schema": 1, "updated": _date(data.get("updated"), "updated"), "note": _text(data.get("note", ""), "note", 2000),
           "models": {}, "recommendations": {"updated": "", "basis": "", "basis_en": "", "items": []}}
    models = data.get("models")
    if not isinstance(models, dict) or len(models) > 20000:
        raise ValueError("ungültige Modell-Liste")
    for key, m in models.items():
        if not isinstance(key, str) or "/" not in key or len(key) > 200 or not isinstance(m, dict):
            raise ValueError(f"ungültiger Eintrag {key!r}")
        e: dict = {"source": _text(m.get("source", "litellm"), f"{key}.source", 20)}
        for k in ("max_output", "context"):
            if m.get(k) is not None:
                e[k] = int(_number(m[k], f"{key}.{k}", 1))
        if m.get("kind") is not None:
            e["kind"] = _text(m["kind"], f"{key}.kind", 20)
        if m.get("deprecated"):
            e["deprecated"] = _date(m["deprecated"], f"{key}.deprecated")
        if m.get("replacement"):
            e["replacement"] = _text(m["replacement"], f"{key}.replacement", 200)
        prices = m.get("prices") or []
        if not isinstance(prices, list) or len(prices) > 10:
            raise ValueError(f"ungültige Preise bei {key}")
        e["prices"] = [_price(p, key) for p in prices]
        out["models"][key] = e
    rec = data.get("recommendations") or {}
    if not isinstance(rec, dict):
        raise ValueError("ungültige Empfehlungen")
    out["recommendations"]["updated"] = _date(rec["updated"], "recommendations.updated") if rec.get("updated") else ""
    out["recommendations"]["basis"] = _text(rec.get("basis", ""), "recommendations.basis", 1000)
    out["recommendations"]["basis_en"] = _text(rec.get("basis_en", ""), "recommendations.basis_en", 1000)
    items = rec.get("items") or []
    if not isinstance(items, list) or len(items) > 200:
        raise ValueError("ungültige Empfehlungen")
    for i, it in enumerate(items):
        if not isinstance(it, dict) or it.get("role") not in ROLES or it.get("effort", "") not in EFFORTS:
            raise ValueError(f"ungültige Empfehlung {i}")
        out["recommendations"]["items"].append({
            "provider": _text(it.get("provider"), f"items[{i}].provider", 40),
            "model": _text(it.get("model"), f"items[{i}].model", 200),
            "role": it["role"], "effort": it.get("effort", ""),
            "note": _text(it.get("note", ""), f"items[{i}].note"),
            "note_en": _text(it.get("note_en", ""), f"items[{i}].note_en")})
    return out


# ------------------------------------------------------------------------------------------------ Laden
def _read_json(path: Path) -> dict | None:
    try:
        return validate(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as e:
        if path.exists():
            log.warning("Modell-Infos in %s nicht lesbar: %s", path, e)
        return None


def _load() -> dict:
    """Die neuere von eingebauter und zuletzt abgerufener Fassung (nach dem Datum „updated“)."""
    global _data, _origin, _fetched_at
    with _lock:
        if _data is not None:
            return _data
        bundled = _read_json(BUNDLED) or {"schema": 1, "updated": "2000-01-01", "note": "", "models": {},
                                          "recommendations": {"updated": "", "basis": "", "basis_en": "", "items": []}}
        cached = _read_json(_cache_file())
        _data, _origin = bundled, "eingebaut"
        if cached and cached["updated"] >= bundled["updated"]:
            _data, _origin = cached, "abgerufen"
            try:
                _fetched_at = _cache_file().stat().st_mtime
            except OSError:
                _fetched_at = None
        return _data


def reset() -> None:
    """Für Tests: alles neu laden."""
    global _data, _limits, _fetched_at, _origin
    with _lock:
        _data, _limits, _fetched_at, _origin = None, None, None, "eingebaut"


def data() -> dict:
    return _load()


def refresh(force: bool = False) -> dict:
    """Die neueste Fassung holen – höchstens einmal am Tag (force: sofort). Nie mit Fehler: Bei Problemen bleibt die
    bisherige Fassung, und die Antwort nennt den Grund."""
    global _data, _origin, _fetched_at
    from zotivity import updates  # read_source: nur HTTPS oder Datei

    _load()
    cache = _cache_file()
    try:
        if not force and cache.exists() and time.time() - cache.stat().st_mtime < REFRESH_SECONDS:
            return status()
    except OSError:
        pass
    try:
        raw = updates.read_source(source_url(), MAX_BYTES)
        new = validate(json.loads(raw.decode("utf-8-sig")))
    except Exception as e:  # noqa: BLE001 - Netz, Format: bisherige Fassung behalten
        log.info("Modell-Infos nicht abgerufen: %s", e)
        return {**status(), "error": str(e)[:300]}
    with _lock:
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            tmp = cache.with_suffix(".tmp")
            tmp.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, cache)
        except OSError as e:
            log.warning("Modell-Infos nicht gespeichert: %s", e)
        if new["updated"] >= (_data or {}).get("updated", ""):
            _data, _origin = new, "abgerufen"
        _fetched_at = time.time()
    return status()


def status() -> dict:
    d = _load()
    return {"updated": d.get("updated"), "origin": _origin, "fetched_at": _fetched_at,
            "recommendations_updated": d["recommendations"].get("updated"), "url": source_url()}


# ------------------------------------------------------------------------------------------------ Abfragen
def facts(provider: str, model: str) -> dict | None:
    if not provider or not model:
        return None
    models = _load()["models"]
    m = model.removeprefix("models/")
    return models.get(f"{provider}/{m}")


def prices(provider: str, model: str) -> list[dict]:
    f = facts(provider, model)
    return list(f.get("prices") or []) if f else []


def deprecation(provider: str, model: str) -> dict | None:
    f = facts(provider, model)
    if f and f.get("deprecated"):
        return {"date": f["deprecated"], "replacement": f.get("replacement", "")}
    return None


def recommendations() -> dict:
    return _load()["recommendations"]


def recommended(provider: str, role: str) -> dict | None:
    for it in recommendations()["items"]:
        if it["provider"] == provider and it["role"] == role:
            return it
    return None


def recommendation_for(provider: str, model: str) -> list[dict]:
    return [it for it in recommendations()["items"] if it["provider"] == provider and it["model"] == model]


# ---------------------------------------------------------------------------------- Grenzen der Ausgabe
def _load_limits() -> dict[str, int]:
    global _limits
    with _lock:
        if _limits is None:
            try:
                raw = json.loads(_limits_file().read_text(encoding="utf-8"))
                _limits = {str(k): int(v) for k, v in raw.items() if isinstance(v, int) and v > 0}
            except (OSError, ValueError):
                _limits = {}
        return _limits


def remember_limits(provider: str, limits: dict[str, int]) -> None:
    """Grenzen der Ausgabe, die der Anbieter in seiner Modell-Liste nennt (Claude, Gemini), merken."""
    clean = {f"{provider}/{m.removeprefix('models/')}": int(v) for m, v in (limits or {}).items()
             if isinstance(v, int) and v > 0}
    if not clean:
        return
    with _lock:
        cur = _load_limits()
        if all(cur.get(k) == v for k, v in clean.items()):
            return
        cur.update(clean)
        try:
            f = _limits_file()
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(cur, indent=1), encoding="utf-8")
        except OSError as e:
            log.warning("Grenzen der Modelle nicht gespeichert: %s", e)


def max_output(provider: str, model: str) -> int | None:
    """Höchste Ausgabe des Modells: zuerst, was der Anbieter selbst nennt, dann die Modell-Infos."""
    if not provider or not model:
        return None
    m = model.removeprefix("models/")
    known = _load_limits().get(f"{provider}/{m}")
    if known:
        return known
    f = facts(provider, m)
    return int(f["max_output"]) if f and f.get("max_output") else None


def output_limit(llm_cfg, provider: str, model: str) -> int:
    """Grösse der Ausgabe für einen Aufruf: die Zahl unter Experten («Max. Output-Token»), oder bei «Automatisch» (0)
    die Grenze des Modells, höchstens AUTO_CAP; unbekannt: AUTO_UNKNOWN."""
    fixed = int(getattr(llm_cfg, "max_output_tokens", 0) or 0)
    if fixed > 0:
        return fixed
    m = max_output(provider, model)
    return min(m, AUTO_CAP) if m else AUTO_UNKNOWN


def is_auto(llm_cfg) -> bool:
    return not int(getattr(llm_cfg, "max_output_tokens", 0) or 0)
