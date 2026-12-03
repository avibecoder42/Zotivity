"""Modell-Infos (src/zotivity/data/model-info.json) mit der öffentlichen Preisliste von LiteLLM abgleichen.

Läuft wöchentlich in .github/workflows/model-info.yml, von Hand mit

    python packaging/model_info_sync.py [--litellm DATEI_ODER_URL] [--out-dir ORDNER] [--dry-run]

- Übernimmt Preise (USD je 1 Mio. Token), Ausgabegrenzen, Kontextlänge und Abschaltdaten der Anbieter, die Zotivity
  kennt. Einträge mit "source": "manual" bleiben, wie sie sind; nur fehlende Grenzen werden ergänzt, Abweichungen
  kommen als Hinweis.
- Preisänderung: Der alte Preis gilt bis gestern, der neue ab heute (für Kosten, die später nachgerechnet werden).
- Schutz: Preis mehr als dreimal so hoch oder tief, viele Modelle weg oder Datei viel kleiner → "anomaly": Der Lauf
  legt die Änderung dann auf den Zweig model-info-review und öffnet ein Issue, statt sie auf main zu übernehmen. Ein
  ungültiges Ergebnis bricht ab (der Lauf schlägt fehl, GitHub meldet das per Mail).
- Hinweise zu den Empfehlungen (Modell abgeschaltet oder verschwunden, Preis geändert, neue Modelle, abweichender
  Handpreis) → hints.md. Jeder Hinweis trägt eine Marke; was in einem Issue «Modell-Empfehlungen prüfen» schon steht,
  wird nicht wiederholt. Die Empfehlungen selbst ändert nur ein Mensch.

Ausgaben für GitHub Actions in $GITHUB_OUTPUT: changed, anomaly, hints, date. Nur die Standardbibliothek und
zotivity.model_info (für die Prüfung, dieselbe wie in der App).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INFO = ROOT / "src" / "zotivity" / "data" / "model-info.json"
sys.path.insert(0, str(ROOT / "src"))

from zotivity.model_info import validate  # noqa: E402

LITELLM_URL = "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"
MAX_DOWNLOAD = 30 * 1024 * 1024
# litellm_provider → Anbieter in Zotivity (Google AI Studio heisst bei LiteLLM „gemini“; Vertex, Azure usw. nicht)
PROVIDERS = {"anthropic": "anthropic", "gemini": "gemini", "mistral": "mistral", "openai": "openai", "deepseek": "deepseek"}
MODES = {"chat": "", "responses": "", "embedding": "embedding"}
SKIP_WORDS = ("realtime", "audio", "tts", "transcribe", "search", "image", "dall-e", "whisper", "moderation",
              "computer-use", "live", "robotics")
MAX_FACTOR = 3.0          # Preis mehr als dreimal so hoch oder tief
MAX_REMOVED = 20          # so viele Modelle auf einmal weg
MAX_REMOVED_SHARE = 0.10  # oder dieser Anteil der bisher abgeglichenen
MIN_SIZE_SHARE = 0.70     # Datei kleiner als dieser Anteil der bisherigen
KEEP_PRICES = 6           # so viele Preise je Modell (mit Zeitraum) bleiben
HINT_TITLE = "Modell-Empfehlungen prüfen"


# ------------------------------------------------------------------------------------------------ LiteLLM lesen
def read_litellm(source: str) -> dict:
    if source.startswith("https://"):
        req = urllib.request.Request(source, headers={"User-Agent": "Zotivity-model-info-sync"})
        with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - nur HTTPS
            raw = resp.read(MAX_DOWNLOAD + 1)
        if len(raw) > MAX_DOWNLOAD:
            raise SystemExit("Preisliste von LiteLLM ist unerwartet gross")
    else:
        raw = Path(source).read_bytes()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict) or len(data) < 50:
        raise SystemExit("Preisliste von LiteLLM ist unerwartet klein oder kein Objekt")
    return data


def _per_million(v) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
        return None
    return round(float(v) * 1e6, 6)


def _tier(e: dict) -> dict | None:
    """Höhere Preisstufe ab einer Eingabelänge („…_above_200k_tokens“); Zotivity kennt eine Stufe: die kleinste."""
    found: dict[int, dict] = {}
    for k, v in e.items():
        m = re.fullmatch(r"(input_cost_per_token|output_cost_per_token|cache_read_input_token_cost)_above_(\d+)k_tokens", k)
        price = _per_million(v)
        if m and price is not None:
            name = {"input_cost_per_token": "input", "output_cost_per_token": "output",
                    "cache_read_input_token_cost": "cache_read"}[m.group(1)]
            found.setdefault(int(m.group(2)) * 1000, {})[name] = price
    for tokens in sorted(found):
        if "input" in found[tokens]:
            return {"tokens": tokens, **found[tokens]}
    return None


def convert(key: str, e: dict) -> tuple[str, dict] | None:
    """Ein Eintrag von LiteLLM als Eintrag der Modell-Infos, oder None (anderer Anbieter, andere Art, ohne Angaben)."""
    if not isinstance(e, dict):
        return None
    lp = e.get("litellm_provider")
    provider = PROVIDERS.get(lp) if isinstance(lp, str) else None
    mode = e.get("mode")
    if not provider or mode not in MODES:
        return None
    name = key[len(lp) + 1:] if key.startswith(f"{lp}/") else key
    if not name or "/" in name or ":" in name or len(name) > 120 or any(w in name.lower() for w in SKIP_WORDS):
        return None
    out: dict = {"source": "litellm"}
    if MODES[mode]:
        out["kind"] = MODES[mode]
    mo, mi = e.get("max_output_tokens"), e.get("max_input_tokens")
    if isinstance(mo, int) and not isinstance(mo, bool) and 0 < mo <= 10_000_000 and not MODES[mode]:
        out["max_output"] = mo
    if isinstance(mi, int) and not isinstance(mi, bool) and 0 < mi <= 10_000_000:
        out["context"] = mi
    dep = e.get("deprecation_date")
    if isinstance(dep, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", dep):
        out["deprecated"] = dep
    price = {}
    for src, dst in (("input_cost_per_token", "input"), ("output_cost_per_token", "output"),
                     ("cache_read_input_token_cost", "cache_read")):
        v = _per_million(e.get(src))
        if v is not None:
            price[dst] = v
    if "input" in price:
        tier = _tier(e)
        if tier:
            price["above"] = tier
        out["prices"] = [price]
    if "prices" not in out and "max_output" not in out:
        return None
    return f"{provider}/{name}", out


def convert_all(raw: dict) -> dict[str, dict]:
    fresh: dict[str, dict] = {}
    for key, e in raw.items():
        r = convert(key, e)
        if not r:
            continue
        k, v = r
        if k in fresh:  # doppelt (mit und ohne Präfix): fehlende Angaben ergänzen
            for field, value in v.items():
                fresh[k].setdefault(field, value)
        else:
            fresh[k] = v
    return fresh


# ------------------------------------------------------------------------------------------------ Abgleichen
def _valid_on(p: dict, day: date) -> bool:
    iso = day.isoformat()
    return (not p.get("from") or p["from"] <= iso) and (not p.get("until") or iso <= p["until"])


def _current(prices: list[dict], day: date) -> dict | None:
    return next((p for p in prices if _valid_on(p, day)), None)


def _core(p: dict) -> dict:
    return {k: v for k, v in p.items() if k not in ("from", "until")}


def _same(a: dict, b: dict) -> bool:
    ca, cb = _core(a), _core(b)
    if set(ca) != set(cb):
        return False
    for k in ca:
        if isinstance(ca[k], dict):
            if not _same(ca[k], cb[k]):
                return False
        elif abs(float(ca[k]) - float(cb[k])) > 1e-9:
            return False
    return True


def _differs(mine: dict, theirs: dict) -> bool:
    """Widerspricht LiteLLM dem von Hand gepflegten Preis? Zählt nur, was beide nennen: Fehlt bei LiteLLM die
    Preisstufe oder bei uns der Cache-Preis, ist das kein Widerspruch. Keine Ausgabe = 0 (Einbettungen)."""
    for k in ("input", "output", "cache_read"):
        a, b = mine.get(k), theirs.get(k)
        if k == "output":
            a, b = a or 0, b or 0
        elif a is None or b is None:
            continue
        if abs(float(a) - float(b)) > 1e-9:
            return True
    ta, tb = mine.get("above"), theirs.get("above")
    return bool(ta and tb and not _same(ta, tb))


def _with_cache(p: dict, cache: float) -> dict:
    head = {k: p[k] for k in ("input", "output") if k in p}
    return {**head, "cache_read": cache, **{k: v for k, v in p.items() if k not in head}}


def _fmt(p: dict | None) -> str:
    if not p:
        return "–"
    s = f"{p.get('input', 0):g}/{p.get('output', 0):g}"
    s += f" (Cache {p['cache_read']:g})" if p.get("cache_read") is not None else ""
    t = p.get("above")
    return s + (f", ab {t['tokens'] // 1000}k Token {t.get('input', 0):g}/{t.get('output', 0):g}" if t else "")


class Report:
    def __init__(self):
        self.added: list[str] = []
        self.removed: list[str] = []
        self.changed: list[str] = []
        self.price_changes: dict[str, tuple[dict, dict]] = {}
        self.filled: list[str] = []
        self.anomalies: list[str] = []
        self.hints: list[str] = []


def merge_prices(key: str, old: list[dict], new: dict, today: date, rep: Report) -> list[dict]:
    """Neuer Preis ab heute, der bisherige gilt bis gestern; gleicher Preis: alles bleibt."""
    cur = _current(old, today)
    if cur and _same(cur, new):
        return old
    if cur:
        for f in ("input", "output"):
            a, b = cur.get(f), new.get(f)
            if a and b and (b / a > MAX_FACTOR or a / b > MAX_FACTOR):
                rep.anomalies.append(f"{key}: Preis ({f}) von {a:g} auf {b:g} USD je 1 Mio. Token")
        rep.price_changes[key] = (cur, new)
    rest = [p for p in old if p is not cur]
    if cur and cur.get("from") != today.isoformat():
        rest.append({**cur, "until": (today - timedelta(days=1)).isoformat()})
    added = {**new, "from": today.isoformat()} if (old or cur) else dict(new)
    return (rest + [added])[-KEEP_PRICES:]


def merge(old: dict, fresh: dict[str, dict], today: date) -> tuple[dict, Report]:
    rep = Report()
    old_models: dict[str, dict] = old["models"]
    models: dict[str, dict] = {}
    for key, m in old_models.items():
        f = fresh.get(key)
        if m.get("source") == "manual":
            new = dict(m)
            if f:
                for k in ("max_output", "context"):
                    if k not in new and k in f:
                        new[k] = f[k]
                        rep.filled.append(f"{key}: {k} = {f[k]}")
                mine, theirs = _current(m.get("prices") or [], today), (f.get("prices") or [None])[0]
                if mine and theirs and _differs(mine, theirs):
                    rep.hints.append(f"`{key}` (von Hand gepflegt): LiteLLM nennt {_fmt(theirs)} statt {_fmt(mine)} USD.")
                elif mine and theirs and mine.get("cache_read") is None and theirs.get("cache_read") is not None:
                    new["prices"] = [_with_cache(p, theirs["cache_read"]) if p is mine else p for p in m["prices"]]
                    rep.filled.append(f"{key}: cache_read = {theirs['cache_read']:g}")
                if f.get("deprecated") and f["deprecated"] != m.get("deprecated"):
                    rep.hints.append(f"`{key}` (von Hand gepflegt): LiteLLM nennt als Abschaltdatum {f['deprecated']}.")
            models[key] = new
            continue
        if f is None:
            rep.removed.append(key)
            continue
        new = {k: v for k, v in f.items() if k != "prices"}
        new_price = (f.get("prices") or [None])[0]
        new["prices"] = merge_prices(key, m.get("prices") or [], new_price, today, rep) if new_price else (m.get("prices") or [])
        if new != m:
            rep.changed.append(key)
        models[key] = new
    for key, f in fresh.items():
        if key not in old_models:
            models[key] = f
            rep.added.append(key)
    result = {"schema": 1, "updated": old["updated"], "note": old.get("note", ""),
              "models": dict(sorted(models.items())), "recommendations": old["recommendations"]}
    before = sum(1 for m in old_models.values() if m.get("source") != "manual")
    if len(rep.removed) > MAX_REMOVED or (before >= 20 and len(rep.removed) > before * MAX_REMOVED_SHARE):
        rep.anomalies.append(f"{len(rep.removed)} von {before} abgeglichenen Modellen sind bei LiteLLM nicht mehr zu finden")
    return result, rep


def recommendation_hints(result: dict, fresh: dict[str, dict], rep: Report, first_run: bool, today: date) -> None:
    items = result["recommendations"].get("items") or []
    for it in items:
        key = f"{it['provider']}/{it['model']}"
        m = result["models"].get(key) or {}
        dep = m.get("deprecated") or (fresh.get(key) or {}).get("deprecated")
        if dep:
            rep.hints.append(f"Empfohlenes Modell `{key}` ({it['role']}) wird am {dep} abgeschaltet – Empfehlung ersetzen.")
        if key not in fresh:
            rep.hints.append(f"Empfohlenes Modell `{key}` ({it['role']}) steht nicht in der Preisliste von LiteLLM.")
        if key in rep.price_changes:
            a, b = rep.price_changes[key]
            rep.hints.append(f"Preis des empfohlenen Modells `{key}`: {_fmt(a)} → {_fmt(b)} USD.")
    if not first_run:
        watched = {it["provider"] for it in items}
        for key in rep.added:
            if key.split("/", 1)[0] in watched and not result["models"][key].get("kind"):
                rep.hints.append(f"Neues Modell bei LiteLLM: `{key}` – als Empfehlung prüfen?")


# ------------------------------------------------------------------------------------------------ Schreiben
def render(d: dict) -> str:
    """Eine Zeile je Modell, damit Änderungen im Verlauf lesbar bleiben."""
    def one(x) -> str:
        return json.dumps(x, ensure_ascii=False, separators=(", ", ": "))
    models = ",\n".join(f"    {one(k)}: {one(v)}" for k, v in d["models"].items())
    rec = json.dumps(d["recommendations"], ensure_ascii=False, indent=2).replace("\n", "\n  ")
    return ("{\n"
            f'  "schema": 1,\n  "updated": {one(d["updated"])},\n  "note": {one(d.get("note", ""))},\n'
            f'  "models": {{\n{models}\n  }},\n'
            f'  "recommendations": {rec}\n'
            "}\n")


def hint_id(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


def seen_hint_ids() -> set[str]:
    """Marken der Hinweise in Issues «Modell-Empfehlungen prüfen» (offen und geschlossen). Ohne Zugang: keine."""
    token, repo = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return set()

    def get(path: str):
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}{path}", headers={
            "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Zotivity-model-info-sync"})
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - nur HTTPS
            return json.loads(resp.read())

    texts = []
    for issue in get("/issues?state=all&per_page=100"):
        if HINT_TITLE in (issue.get("title") or "") and not issue.get("pull_request"):
            texts.append(issue.get("body") or "")
            texts += [c.get("body") or "" for c in get(f"/issues/{issue['number']}/comments?per_page=100")]
    return set(re.findall(r"<!-- hint:([0-9a-f]{10}) -->", "\n".join(texts)))


def report_text(rep: Report, today: date, first_run: bool) -> str:
    lines = [f"Abgleich der Modell-Infos mit LiteLLM vom {today.isoformat()}", ""]
    if first_run:
        lines.append(f"Erster Abgleich: {len(rep.added)} Modelle übernommen.")
    else:
        lines += [f"- neu: {len(rep.added)}", f"- geändert: {len(rep.changed)}", f"- entfernt: {len(rep.removed)}"]
    if rep.anomalies:
        lines += ["", "**Ungewöhnlich – darum nicht auf main übernommen** (Zweig `model-info-review`):", ""]
        lines += [f"- {a}" for a in rep.anomalies]
        lines += ["", "Prüfen und, wenn alles stimmt, den Zweig `model-info-review` in `main` übernehmen."]
    for title, items in (("Entfernt", rep.removed), ("Preise geändert", [f"{k}: {_fmt(a)} → {_fmt(b)}" for k, (a, b) in rep.price_changes.items()]),
                         ("Ergänzt (von Hand gepflegte Einträge: Grenzen, Cache-Preis)", rep.filled)):
        if items:
            lines += ["", f"{title}:", ""] + [f"- {x}" for x in items[:200]]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--litellm", default=LITELLM_URL, help="Preisliste von LiteLLM (HTTPS-Adresse oder Datei)")
    ap.add_argument("--info", default=str(INFO), help="model-info.json")
    ap.add_argument("--out-dir", default="", help="Ordner für report.md und hints.md")
    ap.add_argument("--today", default="", help="Datum (für Tests)")
    ap.add_argument("--dry-run", action="store_true", help="nichts schreiben")
    args = ap.parse_args(argv)

    today = date.fromisoformat(args.today) if args.today else date.today()
    info_path = Path(args.info)
    old_text = info_path.read_text(encoding="utf-8")
    old = validate(json.loads(old_text))
    fresh = convert_all(read_litellm(args.litellm))
    first_run = not any(m.get("source") != "manual" for m in old["models"].values())
    result, rep = merge(old, fresh, today)
    recommendation_hints(result, fresh, rep, first_run, today)

    changed = result["models"] != old["models"]
    if changed:
        result["updated"] = max(today.isoformat(), old["updated"])
    try:
        result = validate(result)
    except ValueError as e:
        raise SystemExit(f"Ergebnis ungültig, nichts geändert: {e}") from e
    new_text = render(result)
    if changed and len(new_text) < len(old_text) * MIN_SIZE_SHARE:
        rep.anomalies.append(f"Datei schrumpft von {len(old_text)} auf {len(new_text)} Zeichen")

    seen = seen_hint_ids() if rep.hints else set()
    hints = [h for h in dict.fromkeys(rep.hints) if hint_id(h) not in seen]
    report = report_text(rep, today, first_run)
    hint_md = ("Hinweise aus dem wöchentlichen Abgleich der Modell-Infos. Die Empfehlungen ändert nur ein Mensch: in "
               "`src/zotivity/data/model-info.json` unter `recommendations` (mit `updated`).\n\n"
               + "\n".join(f"- {h} <!-- hint:{hint_id(h)} -->" for h in hints) + "\n")
    print(report)
    if hints:
        print(hint_md)
    if not args.dry_run:
        if changed:
            info_path.write_text(new_text, encoding="utf-8", newline="\n")
        if args.out_dir:
            out = Path(args.out_dir)
            out.mkdir(parents=True, exist_ok=True)
            (out / "report.md").write_text(report, encoding="utf-8")
            (out / "hints.md").write_text(hint_md, encoding="utf-8")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\nanomaly={'true' if rep.anomalies else 'false'}\n"
                    f"hints={'true' if hints else 'false'}\ndate={today.isoformat()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
