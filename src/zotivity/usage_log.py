"""Protokoll der Modellaufrufe für die Kostenanzeige (Leiste, Kachel unter Sprachmodelle) und die gelernte Denklänge.

Eine Zeile je Aufruf in ``usage.sqlite3`` im Datenordner – nur Zahlen, keine Texte: Zeit, Anbieter, Modell, Art der
Aufgabe, Denktiefe, Token (Eingabe, Ausgabe, davon Denken, gelesener und geschriebener Cache), Länge des sichtbaren Texts, Abbruchgrund
und die geschätzten Kosten zum Preis von damals (Preis von heute nur, wenn damals keiner bekannt war). Die Datei liegt
bewusst nicht im Index: Ein neu aufgebauter Index soll die Kosten nicht mitnehmen.

Aufgezeichnet wird erst nach ``enable`` (Server); Tests und Werkzeuge bleiben ohne Protokoll.
"""

from __future__ import annotations

import logging
import sqlite3
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date, datetime, timedelta

from zotivity import paths, pricing

log = logging.getLogger(__name__)

SESSION_START = time.time()

_lock = threading.Lock()
_get_llm: Callable | None = None
_path = None

_SCHEMA = """
CREATE TABLE IF NOT EXISTS calls (
    id INTEGER PRIMARY KEY,
    ts REAL NOT NULL,
    provider TEXT NOT NULL,
    model TEXT NOT NULL,
    kind TEXT NOT NULL DEFAULT 'chat',
    task TEXT NOT NULL DEFAULT '',
    effort TEXT NOT NULL DEFAULT '',
    max_tokens INTEGER,
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    thinking_tokens INTEGER,
    cache_read_tokens INTEGER NOT NULL DEFAULT 0,
    cache_write_tokens INTEGER NOT NULL DEFAULT 0,
    visible_chars INTEGER,
    stop TEXT NOT NULL DEFAULT '',
    estimated INTEGER NOT NULL DEFAULT 0,
    cost REAL,
    currency TEXT,
    price_source TEXT
);
CREATE INDEX IF NOT EXISTS calls_ts ON calls(ts);
CREATE INDEX IF NOT EXISTS calls_model ON calls(provider, model, effort, ts);
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
"""


def enable(get_llm: Callable, path=None) -> None:
    """Aufzeichnung einschalten; ``get_llm`` liefert die aktuellen LLM-Einstellungen (für die Preise)."""
    global _get_llm, _path
    _get_llm = get_llm
    _path = path or (paths.data_dir() / "usage.sqlite3")
    with _db() as con:
        con.executescript(_SCHEMA)
        columns = {r["name"] for r in con.execute("PRAGMA table_info(calls)")}
        if "cache_write_tokens" not in columns:  # Dateien vor 1.3.7 (auch aus einer älteren Sicherung)
            con.execute("ALTER TABLE calls ADD COLUMN cache_write_tokens INTEGER NOT NULL DEFAULT 0")


def disable() -> None:
    global _get_llm, _path
    _get_llm, _path = None, None


def enabled() -> bool:
    return _get_llm is not None and _path is not None


@contextmanager
def _db() -> Iterator[sqlite3.Connection]:
    """Verbindung für einen Schritt: übernimmt die Änderungen und schliesst danach (keine offenen Dateien)."""
    _path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(_path), timeout=10)
    con.row_factory = sqlite3.Row
    try:
        with con:
            yield con
    finally:
        con.close()


def _llm():
    try:
        return _get_llm() if _get_llm else None
    except Exception:  # noqa: BLE001
        return None


def record(provider: str, model: str, *, kind: str = "chat", task: str = "", effort: str = "", max_tokens: int | None = None,
           input_tokens: int = 0, output_tokens: int = 0, thinking_tokens: int | None = None, cache_read_tokens: int = 0,
           cache_write_tokens: int = 0, visible_chars: int | None = None, stop: str = "", estimated: bool = False) -> None:
    """Einen Aufruf festhalten. Nie mit Fehler: Das Protokoll darf keinen Aufruf scheitern lassen."""
    if not enabled():
        return
    try:
        cost = currency = source = None
        if not pricing.is_local(provider):
            price = pricing.price_for(_llm(), provider, model)
            if price:
                cost = pricing.cost(price, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens)
                currency, source = price.currency, price.source
        with _lock, _db() as con:
            con.execute(
                "INSERT INTO calls (ts, provider, model, kind, task, effort, max_tokens, input_tokens, output_tokens, "
                "thinking_tokens, cache_read_tokens, cache_write_tokens, visible_chars, stop, estimated, cost, currency, "
                "price_source) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (time.time(), provider or "", model or "", kind, task or "", effort or "", max_tokens,
                 int(input_tokens or 0), int(output_tokens or 0), thinking_tokens, int(cache_read_tokens or 0),
                 int(cache_write_tokens or 0), visible_chars, stop or "", int(bool(estimated)), cost, currency, source))
    except Exception as e:  # noqa: BLE001
        log.warning("Aufruf nicht protokolliert: %s", e)


# ------------------------------------------------------------------------------------------------ Zeiträume
def get_since() -> float | None:
    if not enabled():
        return None
    with _db() as con:
        row = con.execute("SELECT value FROM meta WHERE key='since'").fetchone()
    return float(row["value"]) if row and row["value"] else None


def set_since(ts: float | None) -> None:
    """«Ab heute neu zählen» (ts) bzw. «Alles zeigen» (None) – gelöscht wird nichts."""
    if not enabled():
        return
    with _lock, _db() as con:
        if ts is None:
            con.execute("DELETE FROM meta WHERE key='since'")
        else:
            con.execute("INSERT OR REPLACE INTO meta (key, value) VALUES ('since', ?)", (str(float(ts)),))


def _period_starts(now: datetime | None = None) -> dict[str, float]:
    now = now or datetime.now()
    today = datetime(now.year, now.month, now.day)
    week = today - timedelta(days=today.weekday())
    month = datetime(now.year, now.month, 1)
    return {"week": week.timestamp(), "month": month.timestamp()}


def _row_cost(r, llm) -> tuple[float | None, str | None, bool]:
    """Kosten einer Zeile: gespeichert (Preis von damals) oder – wenn damals kein Preis bekannt war – mit dem Preis von
    heute nachgerechnet (later=True)."""
    if r["cost"] is not None:
        return r["cost"], r["currency"], False
    if pricing.is_local(r["provider"]):
        return None, None, False
    day = date.fromtimestamp(r["ts"])
    price = pricing.price_for(llm, r["provider"], r["model"], day)
    if not price:
        return None, None, False
    return (pricing.cost(price, r["input_tokens"], r["output_tokens"], r["cache_read_tokens"], r["cache_write_tokens"]),
            price.currency, True)


def _empty() -> dict:
    return {"requests": 0, "input_tokens": 0, "output_tokens": 0, "thinking_tokens": 0, "cache_read_tokens": 0,
            "cache_write_tokens": 0, "cost": {}, "later": False, "unpriced_requests": 0}


def _add(acc: dict, r, c: float | None, cur: str | None, later: bool) -> None:
    acc["requests"] += 1
    acc["input_tokens"] += r["input_tokens"]
    acc["output_tokens"] += r["output_tokens"]
    acc["thinking_tokens"] += r["thinking_tokens"] or 0
    acc["cache_read_tokens"] += r["cache_read_tokens"] or 0
    acc["cache_write_tokens"] += r["cache_write_tokens"] or 0
    if c is not None and cur:
        acc["cost"][cur] = acc["cost"].get(cur, 0.0) + c
        acc["later"] = acc["later"] or later
    elif not pricing.is_local(r["provider"]):
        acc["unpriced_requests"] += 1


def _category(provider: str, has_cost: bool) -> str:
    if pricing.is_local(provider):
        return "local"
    return "priced" if has_cost else "no_price"


def summary(all_rows: bool = False) -> dict:
    """Kosten je Zeitraum (Sitzung, diese Woche ab Montag, dieser Monat, gesamt seit dem Startpunkt) und je Modell."""
    if not enabled():
        return {"enabled": False}
    llm = _llm()
    since = None if all_rows else get_since()
    starts = {"session": SESSION_START, **_period_starts()}
    lower = min([v for v in starts.values()] + ([since] if since else [0.0]))
    with _db() as con:
        rows = con.execute("SELECT * FROM calls WHERE ts >= ? ORDER BY ts", (0.0 if not since else min(lower, since),)).fetchall()
        first = con.execute("SELECT MIN(ts) AS t FROM calls").fetchone()["t"]
    periods = {k: _empty() for k in ("session", "week", "month", "total")}
    models: dict[tuple, dict] = {}
    for r in rows:
        c, cur, later = _row_cost(r, llm)
        for name, start in starts.items():
            if r["ts"] >= start:
                _add(periods[name], r, c, cur, later)
        if since and r["ts"] < since:
            continue
        _add(periods["total"], r, c, cur, later)
        key = (r["provider"], r["model"], r["kind"])
        m = models.setdefault(key, {"provider": r["provider"], "model": r["model"], "kind": r["kind"], **_empty()})
        _add(m, r, c, cur, later)
    model_list = []
    for m in models.values():
        m["category"] = _category(m["provider"], bool(m["cost"]))
        model_list.append(m)
    model_list.sort(key=lambda m: (-sum(m["cost"].values()), -m["requests"]))
    return {"enabled": True, "periods": periods, "models": model_list, "since": since, "first": first,
            "session_start": SESSION_START}


def session_costs() -> dict:
    """Für die Leiste: Kosten seit dem Start von Zotivity, je Währung und je Modell (nur Modelle mit Preis)."""
    if not enabled():
        return {"cost": {}, "models": []}
    llm = _llm()
    with _db() as con:
        rows = con.execute("SELECT * FROM calls WHERE ts >= ?", (SESSION_START,)).fetchall()
    total: dict[str, float] = {}
    per: dict[str, dict] = {}
    later = False
    for r in rows:
        c, cur, lat = _row_cost(r, llm)
        if c is None or not cur:
            continue
        later = later or lat
        total[cur] = total.get(cur, 0.0) + c
        p = per.setdefault(f"{r['provider']}/{r['model']}", {"model": r["model"], "provider": r["provider"],
                                                               "cost": {}, "requests": 0})
        p["cost"][cur] = p["cost"].get(cur, 0.0) + c
        p["requests"] += 1
    return {"cost": total, "models": sorted(per.values(), key=lambda p: -sum(p["cost"].values())), "later": later}


# ------------------------------------------------------------------------------------------- gelernte Denklänge
def learned_thinking(provider: str, model: str, effort: str, task_prefix: str = "", n: int = 5) -> int | None:
    """Wie viele Token das Modell bei dieser Denktiefe zuletzt fürs Denken brauchte: das Grösste der letzten ``n``
    Aufrufe (gemeldet oder Ausgabe minus sichtbarer Text), plus 20 % Reserve. None ohne Daten."""
    if not enabled():
        return None
    try:
        with _db() as con:
            rows = con.execute(
                "SELECT output_tokens, thinking_tokens, visible_chars FROM calls WHERE provider=? AND model=? AND "
                "effort=? AND kind='chat' AND task LIKE ? ORDER BY ts DESC LIMIT ?",
                (provider, model, effort or "", f"{task_prefix}%", n)).fetchall()
    except sqlite3.Error:
        return None
    need = []
    for r in rows:
        if r["thinking_tokens"] is not None:
            need.append(r["thinking_tokens"])
        elif r["visible_chars"] is not None:
            need.append(max(0, r["output_tokens"] - r["visible_chars"] // 4))
    return int(max(need) * 1.2) if need else None
