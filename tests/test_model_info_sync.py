"""Wöchentlicher Abgleich der Modell-Infos mit LiteLLM (packaging/model_info_sync.py) – mit erfundener Preisliste."""
import importlib.util
import json
from pathlib import Path

import pytest

from zotivity import model_info

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("model_info_sync", ROOT / "packaging" / "model_info_sync.py")
sync = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sync)


def litellm(**over):
    """Erfundene Preisliste im Format von LiteLLM (Preise je Token), dazu Füllmaterial anderer Anbieter."""
    data = {f"azure/gpt-x-{i}": {"litellm_provider": "azure", "mode": "chat", "input_cost_per_token": 1e-6} for i in range(60)}
    data.update({
        "claude-test-1": {"litellm_provider": "anthropic", "mode": "chat", "input_cost_per_token": 3e-6,
                          "output_cost_per_token": 1.5e-5, "cache_read_input_token_cost": 3e-7,
                          "max_output_tokens": 64000, "max_input_tokens": 200000},
        "gemini/gemini-test": {"litellm_provider": "gemini", "mode": "chat", "input_cost_per_token": 1e-6,
                               "output_cost_per_token": 4e-6, "input_cost_per_token_above_200k_tokens": 2e-6,
                               "output_cost_per_token_above_200k_tokens": 8e-6, "max_output_tokens": 65536},
        "gemini/gemini-test-tts": {"litellm_provider": "gemini", "mode": "chat", "input_cost_per_token": 1e-6},
        "vertex_ai/gemini-test": {"litellm_provider": "vertex_ai-language-models", "mode": "chat", "input_cost_per_token": 9e-6},
        "text-embedding-test": {"litellm_provider": "openai", "mode": "embedding", "input_cost_per_token": 2e-8,
                                "max_input_tokens": 8191},
        "mistral/mistral-old": {"litellm_provider": "mistral", "mode": "chat", "input_cost_per_token": 2e-6,
                                "output_cost_per_token": 6e-6, "deprecation_date": "2027-03-01"},
        # von Hand gepflegt in der Datei unten: anderer Preis, fehlende Grenze
        "claude-handmade": {"litellm_provider": "anthropic", "mode": "chat", "input_cost_per_token": 5e-6,
                            "output_cost_per_token": 2.5e-5, "max_output_tokens": 128000},
    })
    data.update(over)
    return data


def info_file(tmp_path, models=None, items=None):
    d = {"schema": 1, "updated": "2026-12-01", "note": "Test",
         "models": models if models is not None else {
             "anthropic/claude-handmade": {"source": "manual", "prices": [{"input": 4.0, "output": 20.0}]}},
         "recommendations": {"updated": "2026-12-01", "basis": "Test", "items": items if items is not None else [
             {"provider": "anthropic", "model": "claude-handmade", "role": "main", "effort": "high"},
             {"provider": "gemini", "model": "gemini-test", "role": "helper", "effort": "medium"}]}}
    p = tmp_path / "model-info.json"
    p.write_text(json.dumps(d), encoding="utf-8")
    return p


def run(tmp_path, data, today, info, monkeypatch):
    src = tmp_path / "litellm.json"
    src.write_text(json.dumps(data), encoding="utf-8")
    out = tmp_path / "out"
    gh = tmp_path / "gh_output.txt"
    gh.write_text("", encoding="utf-8")
    monkeypatch.setenv("GITHUB_OUTPUT", str(gh))
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    assert sync.main(["--litellm", str(src), "--info", str(info), "--out-dir", str(out), "--today", today]) == 0
    outputs = dict(line.split("=", 1) for line in gh.read_text(encoding="utf-8").splitlines())
    return outputs, (out / "report.md").read_text(encoding="utf-8"), (out / "hints.md").read_text(encoding="utf-8")


def test_convert_maps_providers_prices_and_tiers():
    fresh = sync.convert_all(litellm())
    assert set(fresh) == {"anthropic/claude-test-1", "gemini/gemini-test", "openai/text-embedding-test",
                          "mistral/mistral-old", "anthropic/claude-handmade"}
    c = fresh["anthropic/claude-test-1"]
    assert c == {"source": "litellm", "max_output": 64000, "context": 200000,
                 "prices": [{"input": 3.0, "output": 15.0, "cache_read": 0.3}]}
    assert fresh["gemini/gemini-test"]["prices"][0]["above"] == {"tokens": 200000, "input": 2.0, "output": 8.0}
    assert fresh["openai/text-embedding-test"]["kind"] == "embedding" and "max_output" not in fresh["openai/text-embedding-test"]
    assert fresh["mistral/mistral-old"]["deprecated"] == "2027-03-01"


def test_first_run_then_price_change_then_anomaly(tmp_path, monkeypatch):
    info = info_file(tmp_path)
    out, report, hints = run(tmp_path, litellm(), "2026-12-07", info, monkeypatch)
    assert out["changed"] == "true" and out["anomaly"] == "false" and out["hints"] == "true"
    assert "Erster Abgleich: 4 Modelle" in report
    d = json.loads(info.read_text(encoding="utf-8"))
    model_info.validate(d)
    assert d["updated"] == "2026-12-07"
    hand = d["models"]["anthropic/claude-handmade"]
    assert hand["source"] == "manual" and hand["prices"] == [{"input": 4.0, "output": 20.0}] and hand["max_output"] == 128000
    assert "LiteLLM nennt 5/25 statt 4/20 USD" in hints and "<!-- hint:" in hints
    assert "steht nicht in der Preisliste" not in hints  # beide empfohlenen Modelle stehen drin
    assert d["recommendations"]["items"][0]["model"] == "claude-handmade"  # Empfehlungen bleiben unberührt

    # Gleiche Liste eine Woche später: nichts geändert
    out, report, _ = run(tmp_path, litellm(), "2026-12-14", info, monkeypatch)
    assert out["changed"] == "false"

    # Preis geändert: der alte gilt bis gestern, der neue ab heute; neues Modell eines empfohlenen Anbieters → Hinweis
    data = litellm()
    data["gemini/gemini-test"]["input_cost_per_token"] = 1.5e-6
    data["gemini/gemini-next"] = {"litellm_provider": "gemini", "mode": "chat", "input_cost_per_token": 1e-6, "output_cost_per_token": 2e-6}
    out, report, hints = run(tmp_path, data, "2026-12-21", info, monkeypatch)
    assert out["changed"] == "true" and out["anomaly"] == "false"
    prices = json.loads(info.read_text(encoding="utf-8"))["models"]["gemini/gemini-test"]["prices"]
    assert [(p["input"], p.get("from"), p.get("until")) for p in prices] == [(1.0, None, "2026-12-20"), (1.5, "2026-12-21", None)]
    assert "Preis des empfohlenen Modells `gemini/gemini-test`" in hints and "Neues Modell bei LiteLLM: `gemini/gemini-next`" in hints
    assert "LiteLLM nennt 5/25" in hints  # ohne Zugang zu GitHub: keine Marken bekannt, also wieder dabei

    # Preis zehnmal so hoch: ungewöhnlich → nicht auf main
    data["gemini/gemini-test"]["input_cost_per_token"] = 1.5e-5
    out, report, _ = run(tmp_path, data, "2026-12-28", info, monkeypatch)
    assert out["changed"] == "true" and out["anomaly"] == "true" and "Preis (input) von 1.5 auf 15" in report


def test_many_removed_models_are_an_anomaly(tmp_path, monkeypatch):
    many = {f"gemini/gemini-m{i}": {"litellm_provider": "gemini", "mode": "chat", "input_cost_per_token": 1e-6} for i in range(30)}
    info = info_file(tmp_path, models={}, items=[])
    run(tmp_path, litellm(**many), "2026-12-07", info, monkeypatch)
    out, report, _ = run(tmp_path, litellm(), "2026-12-14", info, monkeypatch)
    assert out["anomaly"] == "true" and "30 von 35 abgeglichenen Modellen" in report


def test_hand_prices_only_hint_on_real_contradictions(tmp_path, monkeypatch):
    """Erster echter Lauf (03.12.2026): sechs Hinweise ohne Widerspruch – Preisstufe nur bei uns, Ausgabe 0 statt keine,
    Cache-Preis nur bei LiteLLM. Jetzt: kein Hinweis, der fehlende Cache-Preis wird ergänzt."""
    data = litellm(**{
        "claude-tiered": {"litellm_provider": "anthropic", "mode": "chat", "input_cost_per_token": 1e-7,
                          "output_cost_per_token": 5e-7, "cache_read_input_token_cost": 1e-8},
        "gemini/gemini-nocache": {"litellm_provider": "gemini", "mode": "chat", "input_cost_per_token": 7.5e-7,
                                  "output_cost_per_token": 3.75e-6, "cache_read_input_token_cost": 7.5e-8},
        "text-embedding-hand": {"litellm_provider": "openai", "mode": "embedding", "input_cost_per_token": 2e-8,
                                "output_cost_per_token": 0},
    })
    info = info_file(tmp_path, models={
        "anthropic/claude-handmade": {"source": "manual", "prices": [{"input": 4.0, "output": 20.0}]},
        "anthropic/claude-tiered": {"source": "manual", "prices": [
            {"input": 0.1, "output": 0.5, "cache_read": 0.01, "above": {"tokens": 100000, "input": 0.5, "output": 2.5}}]},
        "gemini/gemini-nocache": {"source": "manual", "prices": [{"input": 0.75, "output": 3.75}]},
        "openai/text-embedding-hand": {"source": "manual", "kind": "embedding", "prices": [{"input": 0.02}]}})
    out, report, hints = run(tmp_path, data, "2026-12-07", info, monkeypatch)
    for quiet in ("claude-tiered", "gemini-nocache", "text-embedding-hand"):
        assert quiet not in hints
    assert "LiteLLM nennt 5/25 statt 4/20 USD" in hints  # echter Widerspruch bleibt
    assert "gemini/gemini-nocache: cache_read = 0.075" in report
    d = json.loads(info.read_text(encoding="utf-8"))
    model_info.validate(d)
    assert d["models"]["gemini/gemini-nocache"]["prices"] == [{"input": 0.75, "output": 3.75, "cache_read": 0.075}]
    assert d["models"]["anthropic/claude-tiered"]["prices"][0]["above"]["tokens"] == 100000

    # Stufe bei beiden, aber verschieden → Hinweis mit der Stufe im Text
    data["claude-tiered"]["input_cost_per_token_above_100k_tokens"] = 6e-7
    data["claude-tiered"]["output_cost_per_token_above_100k_tokens"] = 2.5e-6
    _, _, hints = run(tmp_path, data, "2026-12-14", info, monkeypatch)
    assert "ab 100k Token 0.6/2.5 statt 0.1/0.5 (Cache 0.01), ab 100k Token 0.5/2.5 USD" in hints


def test_seen_hints_are_not_repeated(tmp_path, monkeypatch):
    info = info_file(tmp_path)
    fresh = sync.convert_all(litellm())
    old = model_info.validate(json.loads(info.read_text(encoding="utf-8")))
    _, rep = sync.merge(old, fresh, sync.date(2026, 12, 7))
    ids = {sync.hint_id(h) for h in rep.hints}
    monkeypatch.setattr(sync, "seen_hint_ids", lambda: ids)
    out, _, hints = run(tmp_path, litellm(), "2026-12-07", info, monkeypatch)
    assert out["hints"] == "false" and "<!-- hint:" not in hints


def test_invalid_result_aborts(tmp_path, monkeypatch):
    info = info_file(tmp_path)
    monkeypatch.setattr(sync, "validate", lambda d: (_ for _ in ()).throw(ValueError("kaputt")) if d.get("updated") == "2026-12-07" else model_info.validate(d))
    with pytest.raises(SystemExit):
        run(tmp_path, litellm(), "2026-12-07", info, monkeypatch)
    assert json.loads(info.read_text(encoding="utf-8"))["updated"] == "2026-12-01"
