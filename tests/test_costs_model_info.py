"""Kosten (Schätzung), Modell-Infos, Protokoll der Aufrufe und «Max. Output-Token: Automatisch» (1.3.5)."""
import json
import time
from datetime import date
from types import SimpleNamespace

import pytest

from zotivity import model_info, pricing, usage_log
from zotivity.llm.base import lower_limit_from_error
from zotivity.rag.review import missing_reasons
from zotivity.settings import LLMSettings, SettingsStore


def llm(prices=None, currency="USD", max_output_tokens=0):
    return SimpleNamespace(prices=prices or {}, price_currency=currency, max_output_tokens=max_output_tokens)


# ------------------------------------------------------------------------------------------------ Modell-Infos
def test_bundled_model_info_is_valid():
    d = model_info.data()
    assert d["updated"] >= "2026-12-03" and model_info.status()["origin"] == "eingebaut"
    assert model_info.facts("anthropic", "claude-sonnet-5-5")["max_output"] == 128000
    rec = model_info.recommended("gemini", "main")
    assert (rec["model"], rec["effort"]) == ("gemini-4-hydrogen", "high") and rec["note"] and rec["note_en"]
    assert model_info.recommended("anthropic", "helper")["model"] == "claude-haiku-5-5"
    assert model_info.deprecation("gemini", "gemini-4-argon") == {"date": "2026-12-15", "replacement": "gemini-4-carbon"}
    assert model_info.recommended("ollama", "main") is None


@pytest.mark.parametrize("bad", [
    {"schema": 2},
    {"schema": 1, "updated": "gestern", "models": {}},
    {"schema": 1, "updated": "2026-12-01", "models": {"ohne-anbieter": {}}},
    {"schema": 1, "updated": "2026-12-01", "models": {"a/b": {"prices": [{"input": "1"}]}}},
    {"schema": 1, "updated": "2026-12-01", "models": {"a/b": {"prices": [{"input": -1.0}]}}},
    {"schema": 1, "updated": "2026-12-01", "models": {"a/b": {"prices": [{"output": 1.0}]}}},
    {"schema": 1, "updated": "2026-12-01", "models": {"a/b": {"max_output": True}}},
    {"schema": 1, "updated": "2026-12-01", "models": {},
     "recommendations": {"items": [{"provider": "a", "model": "b", "role": "chef"}]}},
    {"schema": 1, "updated": "2026-12-01", "models": {},
     "recommendations": {"items": [{"provider": "a", "model": "b", "role": "main", "effort": "turbo"}]}},
])
def test_validate_rejects_bad_files(bad):
    with pytest.raises(ValueError):
        model_info.validate(bad)


def _info(updated, price=1.0, rec_model="m-neu"):
    return {"schema": 1, "updated": updated, "models": {"test/m-neu": {"max_output": 32000, "prices": [{"input": price, "output": 2.0}]}},
            "recommendations": {"updated": updated, "basis": "Test",
                                "items": [{"provider": "anthropic", "model": rec_model, "role": "main", "effort": "high"}]}}


def test_refresh_takes_newer_file_and_keeps_old_on_errors(tmp_path, monkeypatch):
    src = tmp_path / "remote.json"
    monkeypatch.setenv("ZOTIVITY_MODEL_INFO_URL", str(src))
    # Datei fehlt: mitgelieferte Fassung bleibt, die Antwort nennt den Grund
    r = model_info.refresh(force=True)
    assert r["error"] and r["origin"] == "eingebaut"
    # Neuere gültige Datei wird übernommen und zwischengespeichert
    src.write_text(json.dumps(_info("2099-01-01")), encoding="utf-8")
    r = model_info.refresh(force=True)
    assert "error" not in r and r["origin"] == "abgerufen" and r["updated"] == "2099-01-01"
    assert model_info.recommended("anthropic", "main")["model"] == "m-neu"
    assert model_info.max_output("test", "m-neu") == 32000
    # Ohne force höchstens einmal am Tag
    src.write_text(json.dumps(_info("2099-02-01")), encoding="utf-8")
    assert model_info.refresh()["updated"] == "2099-01-01"
    # Ungültige Datei: bisherige Fassung bleibt
    src.write_text('{"schema": 1, "updated": "2099-03-01", "models": {"x": 1}}', encoding="utf-8")
    r = model_info.refresh(force=True)
    assert r["error"] and r["updated"] == "2099-01-01"
    # Nach dem Neustart: der Zwischenspeicher gilt, solange er neuer ist als die mitgelieferte Fassung
    model_info.reset()
    assert model_info.status()["origin"] == "abgerufen" and model_info.data()["updated"] == "2099-01-01"


def test_older_download_does_not_replace_bundled(tmp_path, monkeypatch):
    src = tmp_path / "remote.json"
    src.write_text(json.dumps(_info("2001-01-01")), encoding="utf-8")
    monkeypatch.setenv("ZOTIVITY_MODEL_INFO_URL", str(src))
    r = model_info.refresh(force=True)
    assert r["origin"] == "eingebaut" and r["updated"] >= "2026-12-03"


def test_output_limit_auto_fixed_and_remembered():
    assert model_info.output_limit(llm(max_output_tokens=9000), "anthropic", "claude-opus-5-5") == 9000
    assert model_info.output_limit(llm(), "anthropic", "claude-opus-5-5") == model_info.AUTO_CAP == 64000
    assert model_info.output_limit(llm(), "openai_compatible", "irgendwas") == model_info.AUTO_UNKNOWN == 16000
    # Was der Anbieter in seiner Modell-Liste nennt, gilt vor den Modell-Infos (auch mit „models/“ davor)
    model_info.remember_limits("gemini", {"models/gemini-4-hydrogen": 8192, "kaputt": "x"})
    assert model_info.max_output("gemini", "gemini-4-hydrogen") == 8192
    assert model_info.output_limit(llm(), "gemini", "gemini-4-hydrogen") == 8192
    model_info.reset()
    assert model_info.max_output("gemini", "gemini-4-hydrogen") == 8192  # in model-limits.json gemerkt
    assert model_info.is_auto(llm()) and not model_info.is_auto(llm(max_output_tokens=4000))


# ------------------------------------------------------------------------------------------------ Preise
def test_price_order_own_before_model_info():
    p = pricing.price_for(llm(), "anthropic", "claude-sonnet-5-5")
    assert (p.input, p.output, p.cache_read, p.currency, p.source) == (2.0, 10.0, 0.1, "USD", "modell-infos")
    p = pricing.price_for(llm({"claude-sonnet-5-5": [3, 15]}, "CHF"), "anthropic", "claude-sonnet-5-5")
    assert (p.input, p.output, p.cache_read, p.currency, p.source) == (3.0, 15.0, None, "CHF", "eigene")
    p = pricing.price_for(llm({"claude-sonnet-5-5": [3, 15, 0.3]}), "anthropic", "claude-sonnet-5-5")
    assert p.cache_read == 0.3
    assert pricing.price_for(llm(), "anthropic", "gibt-es-nicht") is None
    assert pricing.price_for(None, "gemini", "models/gemini-4-neon").input == 3.0


def test_price_by_date_and_tier():
    flash = lambda d: pricing.price_for(llm(), "gemini", "gemini-3.8-flash", d)  # noqa: E731
    assert flash(date(2026, 12, 31)).input == 0.75 and flash(date(2027, 1, 1)).input == 1.5
    haiku = pricing.price_for(llm(), "anthropic", "claude-haiku-5-5")
    assert pricing.cost(haiku, 100_000, 1000) == pytest.approx((100_000 * 0.1 + 1000 * 0.5) / 1e6)
    # Über 100 000 Token Eingabe gilt die höhere Stufe; der Cache-Preis folgt dem Verhältnis
    assert pricing.cost(haiku, 200_000, 1000, 100_000) == pytest.approx((100_000 * 0.5 + 100_000 * 0.05 + 1000 * 2.5) / 1e6)


def test_cost_with_and_without_cache_price():
    sonnet = pricing.price_for(llm(), "anthropic", "claude-sonnet-5-5")
    assert pricing.cost(sonnet, 10_000, 2000, 8000) == pytest.approx((2000 * 2 + 8000 * 0.1 + 2000 * 10) / 1e6)
    own = pricing.price_for(llm({"x": [1, 2]}), "openai", "x")
    assert pricing.cost(own, 10_000, 0, 8000) == pytest.approx(10_000 / 1e6)  # ohne Cache-Preis: wie Eingabe
    assert pricing.cost(None, 1, 1) is None


# ------------------------------------------------------------------------------------------------ Einstellungen
def test_settings_migration_and_validation(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"version": 2, "llm": {"max_output_tokens": 16000}}))
    s = SettingsStore(path).get()
    assert s.version == 3 and s.llm.max_output_tokens == 0
    path.write_text(json.dumps({"version": 2, "llm": {"max_output_tokens": 8000}}))
    assert SettingsStore(path).get().llm.max_output_tokens == 8000  # selbst eingetragen: bleibt
    with pytest.raises(ValueError):
        LLMSettings(max_output_tokens=100)
    with pytest.raises(ValueError):
        LLMSettings(prices={"m": [1.0]})
    with pytest.raises(ValueError):
        LLMSettings(prices={"m": [1.0, -2.0]})
    assert LLMSettings(prices={"m": [1.0, 2.0, 0.1]}).prices["m"] == [1.0, 2.0, 0.1]


# ------------------------------------------------------------------------------------------------ Server-Grenzen
@pytest.mark.parametrize("message, current, expected", [
    ("max_tokens: 64000 > 32000, which is the maximum allowed number of output tokens for claude-x", 64000, 32000),
    ("This model's maximum context length is 131072 tokens. However, you requested 64000 output tokens and your "
     "request has 100000 input tokens. max_tokens is too large", 64000, 131072 - 100000 - 64),
    ("The max_output_tokens must be at most 16,384", 64000, 16384),
    ("max_completion_tokens is too large", 64000, 32000),
    ("Invalid API key", 64000, None),
    ("max_tokens: 64000 > 32000", 400, None),
])
def test_lower_limit_from_error(message, current, expected):
    assert lower_limit_from_error(message, current) == expected


# ------------------------------------------------------------------------------------------------ Protokoll
@pytest.fixture
def ulog(tmp_path):
    settings = {"llm": llm()}
    usage_log.enable(lambda: settings["llm"], tmp_path / "usage.sqlite3")
    yield settings
    usage_log.disable()


def test_usage_log_costs_periods_and_since(ulog):
    usage_log.record("anthropic", "claude-sonnet-5-5", task="Fragen", effort="high", input_tokens=10_000,
                     output_tokens=2000, cache_read_tokens=8000, thinking_tokens=None, visible_chars=6000)
    usage_log.record("ollama", "qwen", input_tokens=500, output_tokens=100)
    usage_log.record("openai_compatible", "eigenes", input_tokens=1000, output_tokens=100)
    cost = (2000 * 2 + 8000 * 0.1 + 2000 * 10) / 1e6
    s = usage_log.summary()
    for period in ("session", "week", "month", "total"):
        assert s["periods"][period]["cost"]["USD"] == pytest.approx(cost)
        assert s["periods"][period]["requests"] == 3 and s["periods"][period]["unpriced_requests"] == 1
    cats = {m["model"]: m["category"] for m in s["models"]}
    assert cats == {"claude-sonnet-5-5": "priced", "qwen": "local", "eigenes": "no_price"}
    sc = usage_log.session_costs()
    assert sc["cost"]["USD"] == pytest.approx(cost) and [m["model"] for m in sc["models"]] == ["claude-sonnet-5-5"]
    # Später eingetragener Preis: alte Aufrufe ohne Preis werden nachgerechnet und so markiert
    ulog["llm"] = llm({"eigenes": [1.0, 1.0]})
    s = usage_log.summary()
    m = next(x for x in s["models"] if x["model"] == "eigenes")
    assert m["category"] == "priced" and m["later"] and m["cost"]["USD"] == pytest.approx(1100 / 1e6)
    # «Ab heute neu zählen»: Gesamt beginnt neu, Sitzung bleibt; «Alles zeigen» hebt das wieder auf
    time.sleep(0.01)
    usage_log.set_since(time.time())
    s = usage_log.summary()
    assert s["periods"]["total"]["requests"] == 0 and s["periods"]["session"]["requests"] == 3 and s["since"]
    usage_log.set_since(None)
    assert usage_log.summary()["periods"]["total"]["requests"] == 3


def test_usage_log_keeps_price_of_then(ulog):
    usage_log.record("anthropic", "claude-sonnet-5-5", input_tokens=1_000_000, output_tokens=0)
    ulog["llm"] = llm({"claude-sonnet-5-5": [9.0, 9.0]})
    assert usage_log.summary()["periods"]["total"]["cost"]["USD"] == pytest.approx(2.0)


def test_learned_thinking(ulog):
    assert usage_log.learned_thinking("gemini", "g", "high", "Forschungsstand") is None
    usage_log.record("gemini", "g", task="Forschungsstand: Schreiben", effort="high", output_tokens=9000,
                     thinking_tokens=7000, visible_chars=8000)
    usage_log.record("gemini", "g", task="Forschungsstand: Schreiben", effort="high", output_tokens=12000,
                     thinking_tokens=None, visible_chars=8000)  # ohne Meldung: Ausgabe minus sichtbarer Text
    usage_log.record("gemini", "g", task="Fragen", effort="high", output_tokens=60000, thinking_tokens=59000)
    usage_log.record("gemini", "g", task="Forschungsstand: Schreiben", effort="low", output_tokens=3000, thinking_tokens=500)
    assert usage_log.learned_thinking("gemini", "g", "high", "Forschungsstand") == int(10000 * 1.2)
    assert usage_log.learned_thinking("gemini", "g", "low", "Forschungsstand") == 600


def test_usage_log_disabled_records_nothing(tmp_path):
    usage_log.record("anthropic", "claude-sonnet-5-5", input_tokens=1, output_tokens=1)
    assert usage_log.summary() == {"enabled": False} and usage_log.learned_thinking("a", "b", "") is None


# ------------------------------------------------------------------------------------------------ Forschungsstand
def test_missing_reasons():
    state = {"outline": {"sections": [{"heading": "A"}, {"heading": "B"}, {"heading": "C"}]},
             "sections": [{"heading": "A", "text": "", "stopped": "length"}, {"heading": "B", "text": "", "stopped": "recitation"}]}
    assert missing_reasons(state, 0) == ["stopped:length", "thinking"]
    assert missing_reasons(state, 1) == ["stopped:recitation"]
    assert missing_reasons(state, 2) == []
